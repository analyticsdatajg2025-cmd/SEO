"""Imágenes IA para los blogs con Codex (suscripción de ChatGPT, no API), siguiendo agente/ESTANDAR-IMAGENES.md.

Dos tipos:
- CON PRODUCTO (--producto): Codex recibe la foto oficial del producto (banco de imágenes, ficha de
  skullcandy.com.pe) como referencia y debe reproducirlo idéntico (forma, color, logo, estuche).
  Además se arma una hoja de comparación (referencia | generada) para que el agente apruebe o rechace.
- AMBIENTACIÓN (sin --producto): escena sin audífonos ni productos. Nunca audífonos genéricos.

Requisitos (una vez por contenedor; el login vive en ~/.codex y se pierde si el contenedor se reinicia):
    npm i -g @openai/codex
    codex login --device-auth        # el dueño de la cuenta ChatGPT pone el código en el navegador

Uso:
    python3 herramientas/codex_imagen.py "escena" salida/nombre --producto dime-3-bone-orange-glow-s2dcw-r951
    python3 herramientas/codex_imagen.py "escena" salida/nombre --producto slug1 slug2      # hasta 3 productos
    python3 herramientas/codex_imagen.py "escena sin productos" salida/nombre               # ambientación

--producto acepta el slug de la ficha (como en la colección banco_imagenes) o su URL. La foto se baja al momento.
Salida: nombre.png, nombre.webp, nombre-comparacion.jpg (si hay producto) y un JSON en stdout.
"""
import sys, os, json, subprocess, argparse, shutil, urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from banco_imagenes import ficha, leer, SITIO  # noqa: E402

REGLAS = ("Reglas estrictas: fotografía editorial realista, luz natural coherente con la escena. Sin texto, sin letras, "
          "sin números, sin marcas de agua, sin precios, sin logotipos inventados, sin otras marcas, sin personas reconocibles "
          "(manos sin rostro se permiten).")
FIDELIDAD = ("Las imágenes adjuntas son las fotos OFICIALES de los productos: {nombres}. Cada producto debe verse IDÉNTICO a su "
             "foto: misma forma, mismas proporciones, mismo color exacto, mismos detalles (botones, luces, correas, estuche) y el "
             "mismo logo de calavera Skullcandy en el mismo lugar y tamaño. No cambies el color, no inventes otro modelo, no "
             "agregues ni quites piezas, no agregues texto sobre el producto. El producto es el protagonista, bien iluminado y nítido.")
AMBIENTACION = "La escena NO debe tener audífonos, parlantes ni ningún producto electrónico: es solo ambientación."


def comparar(refs, generada, destino):
    from PIL import Image
    H = 520
    ims = [Image.open(r).convert("RGB") for r in refs] + [Image.open(generada).convert("RGB")]
    ims = [im.resize((int(im.width * H / im.height), H)) for im in ims]
    hoja = Image.new("RGB", (sum(im.width for im in ims) + 20 * (len(ims) - 1), H), "white")
    x = 0
    for im in ims:
        hoja.paste(im, (x, 0)); x += im.width + 20
    hoja.save(destino, quality=85)


def generar(escena, salida, productos_slugs=(), formato="16:9", timeout=580):
    """Genera una imagen con Codex. productos_slugs: slugs o URLs de ficha (máx. 3). Devuelve un dict con rutas y datos."""
    if len(productos_slugs) > 3:
        raise SystemExit("Máximo 3 productos por imagen (estándar).")
    if not shutil.which("codex"):
        raise SystemExit("Falta Codex CLI: npm i -g @openai/codex && codex login --device-auth")
    st = subprocess.run(["codex", "login", "status"], capture_output=True, text=True)
    if "ChatGPT" not in (st.stdout + st.stderr):
        raise SystemExit("Codex no tiene sesión de ChatGPT: correr codex login --device-auth")
    carpeta, nombre = os.path.split(os.path.abspath(salida))
    os.makedirs(carpeta, exist_ok=True)
    productos, refs = [], []
    for p in productos_slugs:
        url = p if p.startswith("http") else f"{SITIO}/{p}.html"
        f = ficha(url)
        if not f:
            raise SystemExit(f"No es una ficha de producto: {url}")
        if f.get("pack"):
            raise SystemExit(f"{f['nombre']} es un pack: pedir cada producto por separado.")
        ruta = os.path.join(carpeta, f"ref-{f['slug']}.jpg")
        open(ruta, "wb").write(leer(f["referencia"], binario=True))
        refs.append(ruta)
        productos.append({k: f[k] for k in ("slug", "nombre", "sku", "url", "referencia", "disponibilidad")})
    png = nombre + ".png"
    if productos:
        nombres = "; ".join(f"{os.path.basename(r)} = {p['nombre']} (SKU {p['sku']})" for r, p in zip(refs, productos))
        reglas = FIDELIDAD.format(nombres=nombres) + " " + REGLAS
    else:
        reglas = AMBIENTACION + " " + REGLAS
    prompt = (f"$imagegen Genera UNA imagen horizontal ({formato}) para un blog de Skullcandy Perú. "
              f"Escena: {escena}. {reglas} Guarda el archivo final como ./{png} en este directorio. No hagas nada más.")
    cmd = ["codex", "exec", "--skip-git-repo-check", "--sandbox", "workspace-write", "-C", carpeta, prompt]
    for r in refs:  # -i va al final: si va antes, se come el prompt como si fuera otra imagen
        cmd += ["-i", r]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, stdin=subprocess.DEVNULL)
    ruta_png = os.path.join(carpeta, png)
    if r.returncode != 0 or not os.path.exists(ruta_png):
        raise SystemExit(f"Codex no dejó la imagen (código {r.returncode}):\n{(r.stderr or r.stdout)[-1500:]}")
    salida_d = {"png": ruta_png, "tipo": "producto" if productos else "ambientacion", "productos": productos,
                "prompt": prompt, "generado_por": "Codex (suscripción ChatGPT) · $imagegen",
                "pendiente": "El agente debe mirar la hoja de comparación y aprobar o rechazar (agente/ESTANDAR-IMAGENES.md §4)."}
    try:
        from PIL import Image
        im = Image.open(ruta_png)
        salida_d["tamano"] = list(im.size)
        ruta_webp = os.path.join(carpeta, nombre + ".webp")
        im.convert("RGB").save(ruta_webp, "WEBP", quality=82)
        salida_d["webp"] = ruta_webp
        if refs:
            salida_d["comparacion"] = os.path.join(carpeta, nombre + "-comparacion.jpg")
            comparar(refs, ruta_png, salida_d["comparacion"])
    except ImportError:
        salida_d["aviso"] = "Sin Pillow: no se generó WebP ni hoja de comparación"
    return salida_d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("escena")
    ap.add_argument("salida", help="ruta sin extensión, p. ej. imgs/navidad-dime-3")
    ap.add_argument("--producto", nargs="*", default=[], help="slug(s) o URL(s) de ficha; máximo 3")
    ap.add_argument("--formato", default="16:9")
    ap.add_argument("--timeout", type=int, default=580)
    a = ap.parse_args()
    print(json.dumps(generar(a.escena, a.salida, a.producto, a.formato, a.timeout), ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
