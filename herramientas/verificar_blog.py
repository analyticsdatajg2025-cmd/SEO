"""Fase 4 del agente: verificación SEO y de cero invención de un blog generado (blog.json + brief.json).

No reescribe nada: lista lo que pasa (ok), lo que conviene mirar (aviso) y lo que hay que corregir (falla).
Claude corrige las fallas antes de mandar el blog a revisión humana.

Uso:
    python3 herramientas/verificar_blog.py salida/            # lee salida/blog.json y salida/brief.json
"""
import sys, os, json, re, unicodedata

MEDIA = "https://skullcandy.com.pe/media/wysiwyg/blog/"


def norm(t):
    return unicodedata.normalize("NFD", str(t or "").lower()).encode("ascii", "ignore").decode()


def texto(html):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html or "")).strip()


def contiene(t, q):
    """La búsqueda está en el texto (sin tildes; acepta todas sus palabras de 3+ letras en cualquier orden)."""
    nt, nq = norm(t), norm(q)
    if nq in nt:
        return True
    toks = [w for w in re.findall(r"[a-z0-9]+", nq) if len(w) >= 3]
    return bool(toks) and all(w in nt for w in toks)


def main():
    carpeta = sys.argv[1]
    b = json.load(open(os.path.join(carpeta, "blog.json")))
    br = json.load(open(os.path.join(carpeta, "brief.json")))
    q = br["busqueda_objetivo"]
    R = []
    add = lambda nivel, msg: R.append({"nivel": nivel, "msg": msg})
    tit, meta, cuerpo = b.get("titulo", ""), b.get("meta", ""), b.get("cuerpo_html", "")
    # título y meta
    add("ok" if len(tit) <= 60 else "falla", f"Título {len(tit)}/60: {tit}")
    add("ok" if contiene(tit, q) else "falla", f"Título con la búsqueda «{q}»")
    add("ok" if 120 <= len(meta) <= 155 else ("aviso" if 70 <= len(meta) <= 160 else "falla"), f"Meta {len(meta)} caracteres (ideal 120-155)")
    add("ok" if contiene(meta, q) else "aviso", "Meta con la búsqueda")
    # estructura
    ps = re.findall(r"<p>(.*?)</p>", cuerpo, re.S)
    p1 = texto(ps[0]) if ps else ""
    add("ok" if contiene(p1, q) else "falla", "Primer párrafo con la búsqueda")
    n1 = len(p1.split())
    add("ok" if 25 <= n1 <= 70 else "aviso", f"Primer párrafo de {n1} palabras (ideal 25-70, respuesta directa)")
    h2 = [texto(x) for x in re.findall(r"<h2[^>]*>(.*?)</h2>", cuerpo, re.S)]
    add("ok" if 4 <= len(h2) <= 7 else "aviso", f"{len(h2)} secciones H2 (ideal 4-6)")
    rel = [r["q"] if isinstance(r, dict) else r for r in br.get("relacionadas", [])]
    add("ok" if any(contiene(h, q) or any(contiene(h, r) for r in rel) for h in h2) else "aviso", "Algún H2 con la búsqueda o una relacionada")
    add("ok" if all(h.endswith("?") for h in h2) else "aviso", "H2 formulados como preguntas")
    nw = len(texto(cuerpo).split())
    add("ok" if 700 <= nw <= 1300 else "aviso", f"{nw} palabras (ideal 700-1.200)")
    usadas = [r for r in rel if contiene(texto(cuerpo) + " " + tit + " " + meta, r)]
    add("ok" if len(usadas) >= min(2, len(rel)) else "aviso", f"Relacionadas presentes: {len(usadas)}/{len(rel)}")
    if re.search(r"<h1|<script|style=", cuerpo, re.I):
        add("falla", "HTML no permitido (h1, script o estilos)")
    # enlaces
    permitidas = {norm(p.get("url")) for p in br.get("productos", []) + br.get("paginas", [])} | {norm(u) for u in br.get("guion", {}).get("enlaces", [])}
    permitidas |= {norm(v.get("url")) for p in br.get("productos", []) for v in p.get("otras_variantes_de_color", [])}
    hrefs = re.findall(r'href="([^"]+)"', cuerpo)
    ajenos = [h for h in hrefs if not re.match(r"https://(www\.)?skullcandy\.com\.pe/", h)]
    add("ok" if not ajenos else "falla", f"Enlaces externos: {ajenos or 'ninguno'}")
    fuera = [h for h in hrefs if norm(h) not in permitidas and h not in ajenos]
    add("ok" if not fuera else "aviso", f"Enlaces a URLs que no están en el brief: {fuera or 'ninguno'}")
    add("ok" if len(set(hrefs)) >= 3 else "aviso", f"{len(set(hrefs))} enlaces internos distintos")
    # productos nombrados sin enlace
    for p in br.get("productos", []):
        base = re.sub(r"\b(black|bone|white|negro|glacier|primer|plasma|pink|flame|matcha|orange|glow|true|by bose)\b", "", norm(p["nombre"])).strip()
        base = re.sub(r"\s+", " ", base)
        if base and base in norm(texto(cuerpo)) and norm(p["url"]) not in {norm(h) for h in hrefs}:
            add("aviso", f"Se nombra «{p['nombre']}» y no se enlaza su ficha (o se enlaza otra variante)")
    # imágenes
    figs = re.findall(r'<img src="([^"]+)" alt="([^"]*)"', cuerpo)
    add("ok" if figs else "aviso", f"{len(figs)} imágenes en el texto")
    for src, alt in figs:
        add("ok" if alt.strip() else "falla", f"Alt de {src.rsplit('/', 1)[-1]}: {alt or 'VACÍO'}")
        if not src.startswith(MEDIA) and "/media/catalog/product/" not in src:
            add("aviso", f"Imagen fuera de la carpeta prevista: {src}")
    for im in b.get("imagenes", []):
        if im.get("error"):
            add("falla", f"Imagen {im['id']} no se generó: {im['error'][:120]}")
    # FAQ
    faq = b.get("faq", [])
    add("ok" if 3 <= len(faq) <= 6 else "aviso", f"{len(faq)} preguntas frecuentes")
    for f in faq:
        n = len(texto(f.get("a")).split())
        if n > 50:
            add("aviso", f"Respuesta FAQ de {n} palabras: {f.get('q')}")
    # cero invención: cifras y precios
    corpus = norm(" ".join([" ".join(p.get("atributos", [])) + " " + p.get("descripcion", "") + " " + p.get("nombre", "") for p in br.get("productos", [])]
                           + [p.get("texto", "") for p in br.get("paginas", [])] + [json.dumps(br.get("datos", {}), ensure_ascii=False)]))
    corpus = re.sub(r"(\d),(\d)", r"\1.\2", corpus)
    todo = texto(cuerpo) + " " + " ".join(texto(f.get("a")) + " " + f.get("q", "") for f in faq) + " " + tit + " " + meta
    if br.get("permite_precios"):
        precios = {str(p.get("precio_publicado")) for p in br.get("productos", []) if p.get("precio_publicado")}
        for m in re.findall(r"S/\s?(\d+(?:[.,]\d+)?)", todo):
            v = m.replace(",", ".").rstrip("0").rstrip(".") if "." in m.replace(",", ".") else m
            add("ok" if v in precios else "falla", f"Precio S/ {m} {'coincide' if v in precios else 'NO coincide'} con un precio publicado del brief")
        if re.search(r"descuento|% dto|precio anterior|tachado", todo, re.I):
            add("falla", "Menciona descuentos o precios tachados")
        if br.get("fecha_precios") and br["fecha_precios"] not in todo and "publicado" not in norm(todo):
            add("aviso", "Los precios no dicen la fecha en que se leyeron")
    elif re.search(r"S/\s?\d|\bsoles\b|descuento|% dto|oferta", todo, re.I):
        add("falla", "Menciona precios, descuentos u ofertas")
    todo = re.sub(r"(\d),(\d)", r"\1.\2", todo)
    cifras = set(re.findall(r"\b(\d+(?:[.,]\d+)?)\s*(horas|h\b|años|año|meses|mm|mah|metros|m\b|%|hz|khz|db)", norm(todo)))
    cifras |= {(c, "") for c in re.findall(r"\b(ip[x]?\d{1,2})\b", norm(todo))}
    cifras |= {(c, "") for c in re.findall(r"bluetooth\s*(\d\.\d)", norm(todo))}
    for num, uni in sorted(cifras):
        ok = re.search(r"(?<![\d.])" + re.escape(num) + r"(?![\d])", corpus) is not None
        add("ok" if ok else "falla", f"Cifra «{num} {uni}».strip() {'está' if ok else 'NO está'} en las fichas o páginas del brief".replace("».strip()", "»"))
    pend = re.findall(r'<span class="pend">(.*?)</span>', cuerpo)
    if pend:
        add("aviso", f"{len(pend)} PENDIENTES en el texto: " + " | ".join(texto(x)[:80] for x in pend))
    res = {"fallas": sum(r["nivel"] == "falla" for r in R), "avisos": sum(r["nivel"] == "aviso" for r in R), "detalle": R}
    print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
