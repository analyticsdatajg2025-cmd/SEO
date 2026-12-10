"""Fase 3 del agente con Codex (suscripción ChatGPT): redacción del blog + imágenes coherentes con el texto.

Flujo nuevo (docs/10 §20):
  1 Datos (Search Console, agente_ciclo.py)  →  2 Guion (Claude, desde datos y banco de imágenes)
  3 Redacción + imágenes (ESTE SCRIPT: Codex escribe el texto y, con lo que escribió, genera las imágenes
    usando la foto oficial de cada producto)  →  4 Optimización SEO y verificación (Claude, verificar_blog.py)
  5 Revisión humana en el panel  →  6 Publicación en Magento (humano, hasta que haya acceso)

Uso:
    python3 herramientas/codex_blog.py brief.json salida/ [--sin-imagenes] [--timeout 900]

brief.json (lo arma el agente):
    {"id", "busqueda_objetivo", "relacionadas": [{"q","impr","pos"}], "objetivo": {...}, "datos": {...}, "temporada",
     "guion": {"titulo_tentativo","angulo","secciones":[{"h2","puntos":[],"datos":[]}],"faq":[],
               "imagenes":[{"id":"img1","rol","producto":"slug de ficha o vacío","escena"}],"enlaces":[url]},
     "productos": [fichas de banco_imagenes.py con atributos y descripción], "paginas": [{"nombre","url","texto"}]}

Salida: salida/blog.json (texto final con las figuras ya puestas), salida/img1.webp…, hojas de comparación.
"""
import sys, os, json, re, argparse, subprocess, shutil, html as H

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from codex_imagen import generar  # noqa: E402

MEDIA = "https://skullcandy.com.pe/media/wysiwyg/blog/"  # carpeta prevista en la biblioteca de medios de Magento

PROMPT_TEXTO = """Eres el redactor SEO del blog de Skullcandy Perú (skullcandy.com.pe). Lee el archivo brief.json de este directorio:
trae la búsqueda objetivo, sus datos reales de Search Console, el objetivo, el GUION aprobado, las fichas reales de los
productos (características y descripción tal como están en la web) y páginas de la tienda (políticas, categorías).

Escribe el blog siguiendo el GUION y guarda el resultado en ./blog.json (UTF-8) con este esquema exacto:
{"titulo": "≤ 60 caracteres, empieza con la búsqueda objetivo o muy cerca",
 "meta": "entre 120 y 155 caracteres, con la búsqueda objetivo y una razón para hacer clic",
 "h1": "título visible del artículo",
 "slug": "url-corta-con-guiones",
 "cuerpo_html": "...",
 "faq": [{"q": "pregunta real", "a": "respuesta de 50 palabras o menos"}],
 "imagenes": [{"id": "img1", "escena": "escena final, coherente con el párrafo donde va", "alt": "producto exacto + escena", "pie": "pie de foto corto", "archivo": "skullcandy-producto-escena.webp"}],
 "pendientes": ["dato que falta y quién lo debe dar"],
 "fuentes": ["URLs de skullcandy.com.pe que usaste"]}

REGLAS OBLIGATORIAS
1. CERO INVENCIÓN. Toda característica, cifra, horas de batería, garantía, resistencia, compatibilidad o condición de compra
   debe estar LITERALMENTE en brief.json. Si el guion pide un dato que no está, escribe
   <span class="pend">PENDIENTE: qué falta</span> y agrégalo a "pendientes". No uses tu conocimiento externo de los productos.
2. Si una ficha se contradice (p. ej., dos duraciones de batería distintas), no elijas: márcalo PENDIENTE.
3. Precios: solo si brief.json trae "permite_precios": true (blogs de la intención «precios»). Entonces usa ÚNICAMENTE el
   campo precio_publicado de cada producto, siempre como «S/ X (precio publicado en skullcandy.com.pe el <fecha_precios>)»,
   en una tabla, y aclara que puede cambiar por campañas. Nunca descuentos ni precios tachados. Si no hay "permite_precios",
   no pongas precios ni descuentos. No prometas stock.
4. Enlaces: solo a URLs de skullcandy.com.pe que estén en brief.json. Enlaza cada producto que nombres a su ficha.
5. Estructura: primer párrafo responde directo en 25-70 palabras e incluye la búsqueda objetivo; cada sección del guion es un <h2>
   formulado como pregunta; usa <h3>, listas y una <table> si comparas modelos; cierre corto que lleve a la categoría o ficha.
6. Usa las búsquedas relacionadas de forma natural (sin repetirlas a la fuerza). Español peruano, claro, cercano, sin relleno.
7. HTML permitido en cuerpo_html: h2, h3, p, ul, ol, li, strong, em, a, table, thead, tbody, tr, th, td, span class="pend".
   Sin h1, sin estilos, sin scripts, sin imágenes.
8. Imágenes: el guion trae imágenes (id, producto, escena). Coloca cada una donde mejor acompañe al texto escribiendo un párrafo
   que contenga solo [[IMG:id]] (por ejemplo <p>[[IMG:img1]]</p>); la de rol "encabezado" va justo después del primer párrafo.
   En "imagenes" devuelve la escena final ajustada a lo que escribiste (mismo producto del guion; sin texto ni personas reconocibles),
   el alt y el nombre de archivo.
9. Extensión: entre 700 y 1.200 palabras en cuerpo_html.
No hagas nada más que escribir ./blog.json."""


def codex_texto(carpeta, timeout):
    if not shutil.which("codex"):
        raise SystemExit("Falta Codex CLI: npm i -g @openai/codex && codex login --device-auth")
    r = subprocess.run(["codex", "exec", "--skip-git-repo-check", "--sandbox", "workspace-write", "-C", carpeta, PROMPT_TEXTO],
                       capture_output=True, text=True, timeout=timeout, stdin=subprocess.DEVNULL)
    open(os.path.join(carpeta, "codex-texto.log"), "w").write((r.stdout or "") + "\n--- stderr ---\n" + (r.stderr or ""))
    ruta = os.path.join(carpeta, "blog.json")
    if r.returncode != 0 or not os.path.exists(ruta):
        raise SystemExit(f"Codex no dejó blog.json (código {r.returncode}). Ver {carpeta}/codex-texto.log")
    m = re.search(r"tokens used\s*\n?\s*([\d,\.]+)", r.stdout + r.stderr)
    return json.load(open(ruta)), (m.group(1) if m else None)


def figura(src, alt, pie):
    return (f'<figure><img src="{H.escape(src)}" alt="{H.escape(alt)}" loading="lazy">'
            f'<figcaption>{H.escape(pie)}</figcaption></figure>')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("brief")
    ap.add_argument("salida")
    ap.add_argument("--sin-imagenes", action="store_true")
    ap.add_argument("--timeout", type=int, default=900)
    a = ap.parse_args()
    salida = os.path.abspath(a.salida)
    os.makedirs(salida, exist_ok=True)
    brief = json.load(open(a.brief))
    json.dump(brief, open(os.path.join(salida, "brief.json"), "w"), ensure_ascii=False, indent=1)
    blog, tokens = codex_texto(salida, a.timeout)
    guion_imgs = {g["id"]: g for g in brief.get("guion", {}).get("imagenes", [])}
    imgs = []
    for im in blog.get("imagenes", []):
        g = guion_imgs.get(im.get("id"))
        if not g:
            continue
        archivo = re.sub(r"[^a-z0-9\-\.]", "", (im.get("archivo") or f"{brief['id']}-{im['id']}.webp").lower())
        if not archivo.endswith(".webp"):
            archivo = archivo.rsplit(".", 1)[0] + ".webp"
        d = {"id": im["id"], "rol": g.get("rol"), "escena": im.get("escena") or g.get("escena"), "alt": im.get("alt", ""),
             "pie": im.get("pie", ""), "archivo": archivo, "src_magento": MEDIA + archivo,
             "producto_slug": g.get("producto") or None}
        if not a.sin_imagenes:
            try:
                d["generada"] = generar(d["escena"], os.path.join(salida, im["id"]), [g["producto"]] if g.get("producto") else [])
            except SystemExit as e:
                d["error"] = str(e)[:500]
        imgs.append(d)
    cuerpo = blog.get("cuerpo_html", "")
    for d in imgs:
        cuerpo = re.sub(r"<p>\s*\[\[IMG:%s\]\]\s*</p>" % re.escape(d["id"]), figura(d["src_magento"], d["alt"], d["pie"]), cuerpo)
    cuerpo = re.sub(r"<p>\s*\[\[IMG:[^\]]+\]\]\s*</p>", "", cuerpo)  # marcadores sin imagen
    blog["cuerpo_html"] = cuerpo
    blog["imagenes"] = imgs
    blog["generado_por"] = {"texto": "Codex (suscripción ChatGPT)", "tokens_texto": tokens, "imagenes": "Codex · $imagegen"}
    json.dump(blog, open(os.path.join(salida, "blog.json"), "w"), ensure_ascii=False, indent=1)
    print(json.dumps({"titulo": blog.get("titulo"), "palabras": len(re.sub(r"<[^>]+>", " ", cuerpo).split()),
                      "imagenes": [{k: d.get(k) for k in ("id", "archivo", "error")} | {"ok": "generada" in d} for d in imgs],
                      "pendientes": blog.get("pendientes"), "tokens_texto": tokens}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
