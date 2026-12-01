"""Paso 1 del ciclo semanal del agente: decidir QUÉ atacar, con reglas fijas.

Lee las búsquedas de Search Console (documento datos/gsc_28d del panel) y las
tareas existentes (colección borradores), agrupa las búsquedas por tema, calcula
un puntaje y propone la acción de cada tema: blog nuevo, ajuste de título/meta
o nada (ya cubierto). Solo lectura; no escribe en ningún lado.

Uso (con los documentos exportados del panel a JSON):
    python3 herramientas/agente_ciclo.py gsc_28d.json carpeta_borradores/ [--blogs 3] [--ajustes 3]

Reglas (docs/10 §18):
- Tema = modelo o línea (crusher, dime, smokin, lentes…) o intención genérica
  (inalámbricos/bluetooth, gamer, deporte, cancelación de ruido); el resto es «marca general».
- Puntaje = impresiones del tema × factor de puesto × (1 + crecimiento contra el año pasado / 2).
  Factor de puesto: puesto 4-20 → entre 0.6 y 1.0 (más lejos del top, más margen);
  puesto 1-3 con CTR < 10% → 0.5 (se gana con título y meta); 1-3 con buen CTR → 0.2; > 20 → 0.4.
- Acción: tema genérico (inalámbricos, gamer, deporte, ANC, lentes) con puesto > 3 → blog; modelo con
  ficha propia → ajuste de ficha (título, meta, texto), salvo búsquedas comparativas → blog;
  marca general → ajuste de página.
- Se descartan temas ya cubiertos por una tarea activa (misma búsqueda objetivo o relacionada).
- Mínimo 300 impresiones en 28 días para entrar.
"""
import sys, os, json, re, glob, unicodedata, argparse

MARCA = re.compile(r"skull|skul|scull|s?c?hool ?candy|scool ?candy", re.I)
MODELOS = ["crusher", "dime", "smokin", "method", "hesh", "push", "sesh", "ecobuds", "rail", "icon", "riff", "jib", "aviator", "plyr", "indy", "venue", "lentes", "mochila"]
INTENCIONES = [
    ("inalambricos", r"inalambric|bluetooth|wireless|true wireless|tws"),
    ("gamer", r"gamer|gaming|jugar|ps5|xbox"),
    ("deporte", r"deport|correr|gym|running|sport"),
    ("cancelacion de ruido", r"cancelacion|anc\b|noise"),
]
GENERICOS = {k for k, _ in INTENCIONES}


def norm(t):
    return unicodedata.normalize("NFD", str(t).lower()).encode("ascii", "ignore").decode()


def tema(q):
    n = norm(q)
    for m in MODELOS:
        if re.search(r"\b" + m, n):
            return m
    for k, rx in INTENCIONES:
        if re.search(rx, n):
            return k
    return "marca general" if MARCA.search(q) else "otros"


def factor(pos, ctr):
    if pos is None:
        return 0.3
    if pos <= 3:
        return 0.5 if ctr < 10 else 0.2
    if pos <= 20:
        return min(1.0, 0.6 + (pos - 3) / 17 * 0.4)
    return 0.4


def cargar_borradores(carpeta):
    activos = []
    for f in glob.glob(os.path.join(carpeta, "*.json")):
        d = json.load(open(f))
        d = d.get("data", d)
        if d.get("estado") in ("publicado", "rechazado"):
            continue
        qs = [d.get("busqueda_objetivo")] + list(d.get("busquedas_relacionadas") or [])
        activos.append({"id": os.path.basename(f)[:-5], "busquedas": {norm(q) for q in qs if q}})
    return activos


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("gsc28")
    ap.add_argument("borradores")
    ap.add_argument("--blogs", type=int, default=3)
    ap.add_argument("--ajustes", type=int, default=3)
    a = ap.parse_args()
    g = json.load(open(a.gsc28))
    g = g.get("data", g)
    prev = {r[0]: r for r in g.get("anio_pasado", [])}
    temas = {}
    for q, clics, impr, pos, pag in g.get("actual", []):
        t = tema(q)
        o = temas.setdefault(t, {"tema": t, "busquedas": [], "impr": 0, "clics": 0, "posw": 0, "prev": 0, "paginas": {}})
        o["busquedas"].append({"q": q, "impr": impr, "clics": clics, "pos": pos, "pagina": pag, "prev": prev.get(q, [None, 0, 0])[2]})
        o["impr"] += impr; o["clics"] += clics; o["posw"] += (pos or 0) * impr; o["prev"] += prev.get(q, [None, 0, 0])[2]
        o["paginas"][pag] = o["paginas"].get(pag, 0) + impr
    activos = cargar_borradores(a.borradores)
    salida = []
    for t, o in temas.items():
        if t == "otros" or o["impr"] < 300:
            continue
        pos = o["posw"] / o["impr"] if o["impr"] else None
        ctr = o["clics"] / o["impr"] * 100 if o["impr"] else 0
        crec = (o["impr"] - o["prev"]) / o["prev"] if o["prev"] else 0
        score = o["impr"] * factor(pos, ctr) * (1 + max(-0.5, min(crec, 2)) / 2)
        bus = sorted(o["busquedas"], key=lambda x: -x["impr"])
        pagina = max(o["paginas"], key=o["paginas"].get)
        es_ficha = pagina.endswith(".html") and not re.search(r"/(auriculares|headphones|lentes-y-mochilas|accesorios)", pagina)
        cubierto = [x["id"] for x in activos if any(norm(b["q"]) in x["busquedas"] for b in bus[:5])]
        if t in GENERICOS or t == "lentes":
            accion = "blog" if pos and pos > 3 else "ajuste"
        elif t == "marca general":
            accion = "ajuste"
        else:
            comparativo = any(re.search(r"\bvs\b|\bo\b|mejor|compar", norm(x["q"])) or sum(1 for m in MODELOS if m in norm(x["q"])) > 1 for x in bus[:10])
            accion = "blog" if (comparativo or not es_ficha) else "ajuste"
        salida.append({"tema": t, "accion": accion, "puntaje": round(score), "impresiones": o["impr"], "clics": o["clics"],
                       "posicion": round(pos, 1) if pos else None, "ctr": round(ctr, 1), "impresiones_anio_pasado": o["prev"],
                       "crecimiento": round(crec * 100) if o["prev"] else None, "pagina_principal": pagina,
                       "busqueda_objetivo": bus[0]["q"], "relacionadas": [b["q"] for b in bus[1:6]], "cubierto_por": cubierto})
    salida.sort(key=lambda x: -x["puntaje"])
    libres = [x for x in salida if not x["cubierto_por"]]
    elegidos = [x for x in libres if x["accion"] == "blog"][: a.blogs] + [x for x in libres if x["accion"] == "ajuste"][: a.ajustes]
    json.dump({"elegidos": elegidos, "todos": salida}, sys.stdout, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
