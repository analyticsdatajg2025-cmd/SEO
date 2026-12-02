"""Imágenes de ambientación para los blogs con Codex (suscripción de ChatGPT, no API).

El agente (Claude) arma el guion con su prompt de imagen; este script se lo pasa a
Codex con la skill $imagegen y deja la imagen en PNG y en WebP liviano para web.
Claude revisa después la imagen (sin logos, sin texto, sin marcas) antes de subirla al panel.

Requisitos (una vez por contenedor; el login vive en ~/.codex y se pierde si el contenedor se reinicia):
    npm i -g @openai/codex
    codex login --device-auth        # el dueño de la cuenta ChatGPT pone el código en el navegador
    codex login status               # debe decir «Logged in using ChatGPT»

Uso:
    python3 herramientas/codex_imagen.py "escena en español o inglés" salida/nombre [--formato 16:9]

Salida: salida/nombre.png, salida/nombre.webp y un JSON en stdout con rutas, tamaño y el prompt usado.
"""
import sys, os, json, subprocess, argparse, shutil

REGLAS = ("Reglas estrictas: fotografía editorial realista, sin logotipos, sin texto, sin letras, sin marcas de agua, "
          "sin marcas, sin productos de marca reconocibles, sin personas reconocibles. Si aparecen audífonos, que sean genéricos.")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("escena")
    ap.add_argument("salida", help="ruta sin extensión, p. ej. imgs/navidad-inalambricos")
    ap.add_argument("--formato", default="16:9")
    ap.add_argument("--timeout", type=int, default=580)
    a = ap.parse_args()
    if not shutil.which("codex"):
        raise SystemExit("Falta Codex CLI: npm i -g @openai/codex && codex login --device-auth")
    st = subprocess.run(["codex", "login", "status"], capture_output=True, text=True)
    if "ChatGPT" not in (st.stdout + st.stderr):
        raise SystemExit("Codex no tiene sesión de ChatGPT: correr codex login --device-auth")
    carpeta, nombre = os.path.split(os.path.abspath(a.salida))
    os.makedirs(carpeta, exist_ok=True)
    png = nombre + ".png"
    prompt = (f"$imagegen Genera UNA imagen horizontal ({a.formato}) para el encabezado de un blog. Escena: {a.escena}. "
              f"{REGLAS} Guarda el archivo final como ./{png} en este directorio. No hagas nada más.")
    r = subprocess.run(["codex", "exec", "--skip-git-repo-check", "--sandbox", "workspace-write", "-C", carpeta, prompt],
                       capture_output=True, text=True, timeout=a.timeout)
    ruta_png = os.path.join(carpeta, png)
    if r.returncode != 0 or not os.path.exists(ruta_png):
        raise SystemExit(f"Codex no dejó la imagen (código {r.returncode}):\n{(r.stderr or r.stdout)[-1500:]}")
    salida = {"png": ruta_png, "prompt": prompt, "generado_por": "Codex (suscripción ChatGPT) · $imagegen"}
    try:
        from PIL import Image
        im = Image.open(ruta_png)
        salida["tamano"] = list(im.size)
        ruta_webp = os.path.join(carpeta, nombre + ".webp")
        im.convert("RGB").save(ruta_webp, "WEBP", quality=82)
        salida["webp"] = ruta_webp
    except ImportError:
        salida["aviso"] = "Sin Pillow: no se generó WebP"
    print(json.dumps(salida, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
