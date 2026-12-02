"""Banco de imágenes oficiales de producto (skullcandy.com.pe), para que las imágenes IA usen el producto real.

Lee el sitemap, entra a cada ficha y saca nombre, SKU, precio publicado, disponibilidad y la galería
oficial (Magento: "full" + "isMain"). Solo lectura del sitio público. Las fotos NO se guardan en el repo:
el índice va al panel (colección banco_imagenes) y las fotos se bajan al momento con --descargar.

Uso:
    python3 herramientas/banco_imagenes.py > banco.json                       # índice de todos los productos
    python3 herramientas/banco_imagenes.py --descargar carpeta/ > banco.json  # + foto principal de cada uno
    python3 herramientas/banco_imagenes.py --solo dime-3-true-black-s2dcw-r740 --descargar carpeta/ --todas

Estándar (agente/ESTANDAR-IMAGENES.md): la referencia de un producto es su foto principal (fondo blanco, sin textos).
Las otras fotos de la galería suelen traer textos e infografías: no se usan como referencia.
"""
import sys, os, re, json, html, argparse, urllib.request, datetime

SITIO = "https://skullcandy.com.pe"
SITEMAP = "https://www.skullcandy.com.pe/media/sitemap/sitemap_skullcandy.xml"
UA = {"User-Agent": "Mozilla/5.0 (banco-imagenes-seo; solo lectura)"}


def leer(url, binario=False):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40) as r:
        b = r.read()
    return b if binario else b.decode("utf-8", "ignore")


def texto(t):
    try:
        t = json.loads('"%s"' % t)
    except ValueError:
        pass
    return re.sub(r"\s+", " ", html.unescape(t)).replace("\\", "\"").strip()


def limpio(t):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t))).strip()


def ficha(url):
    h = leer(url)
    fulls = [u.replace("\\/", "/").split("?")[0] for u in re.findall(r'"full":"([^"]+)"', h)]
    if not fulls or '"sku":"' not in h:
        return None  # no es ficha de producto (categoría, CMS…)
    mains = re.findall(r'"isMain":(true|false)', h)
    vistos, fotos = set(), []
    for k, u in enumerate(fulls):
        if u in vistos:
            continue
        vistos.add(u)
        fotos.append({"src": u, "principal": k < len(mains) and mains[k] == "true"})
    if not any(f["principal"] for f in fotos):
        fotos[0]["principal"] = True
    nombre = re.search(r'"caption":"([^"]*)"', h) or re.search(r'<meta property="og:title" content="([^"]*)"', h)
    sku = re.search(r'"sku":"([^"]*)"', h)
    precio = re.search(r'product:price:amount" content="([^"]*)"', h)
    disp = re.search(r'"availability":"[^"]*?(InStock|OutOfStock)"', h)
    specs = []
    t = re.search(r'id="product-attribute-specs-table".*?</table>', h, re.S)
    if t:
        for th, td in re.findall(r'<th[^>]*>(.*?)</th>\s*<td[^>]*>(.*?)</td>', t.group(0), re.S):
            specs.append(f"{limpio(th)}: {limpio(td)}")
    desc = ""
    dm = re.search(r'product attribute description[^>]*>(.*?)(?:<div class="product info detailed|id="additional-attributes-wrapper"|</section>)', h, re.S)
    if dm:
        desc = limpio(re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", dm.group(1), flags=re.S))[:2500]
    return {"slug": url.rstrip("/").split("/")[-1].removesuffix(".html"), "url": url,
            "atributos": specs, "descripcion": desc,
            "nombre": texto(nombre.group(1)) if nombre else None,
            "pack": bool(re.search(r"_b$|\+", url.rstrip("/").split("/")[-1].removesuffix(".html") + (nombre.group(1) if nombre else ""), re.I)),
            "sku": sku.group(1) if sku else None, "precio_publicado": precio.group(1) if precio else None,
            "disponibilidad": disp.group(1) if disp else None,
            "referencia": next(f["src"] for f in fotos if f["principal"]), "fotos": fotos,
            "leido": datetime.date.today().isoformat(), "fuente": "ficha pública skullcandy.com.pe"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--solo", nargs="*", help="slugs o URLs de fichas (por defecto, todas las del sitemap)")
    ap.add_argument("--descargar", help="carpeta donde bajar la foto de referencia de cada producto")
    ap.add_argument("--todas", action="store_true", help="con --descargar, baja toda la galería")
    a = ap.parse_args()
    if a.solo:
        urls = [u if u.startswith("http") else f"{SITIO}/{u}.html" for u in a.solo]
    else:
        locs = re.findall(r"<loc>([^<]+\.html)</loc>", leer(SITEMAP))
        urls = sorted({u.replace("://www.", "://") for u in locs})
    salida, errores = [], []
    for u in urls:
        try:
            f = ficha(u)
        except Exception as e:
            errores.append({"url": u, "error": str(e)[:200]}); continue
        if not f:
            continue
        if a.descargar:
            os.makedirs(a.descargar, exist_ok=True)
            for k, foto in enumerate(f["fotos"] if a.todas else [x for x in f["fotos"] if x["principal"]]):
                ruta = os.path.join(a.descargar, f"{f['slug']}_{k + 1}.jpg" if a.todas else f"{f['slug']}.jpg")
                if not os.path.exists(ruta):
                    open(ruta, "wb").write(leer(foto["src"], binario=True))
                foto["local"] = ruta
        salida.append(f)
    json.dump({"generado": datetime.datetime.now().isoformat(timespec="seconds"), "productos": salida, "errores": errores},
              sys.stdout, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
