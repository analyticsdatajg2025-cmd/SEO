"""Fase 4 (parte mecánica): arreglos SEO seguros sobre blog.json, sin tocar hechos. Anota cada arreglo en "mejoras_seo".

Uso:
    python3 herramientas/pulir_blog.py salida/          # modifica salida/blog.json en el lugar

Arreglos:
- Quita enlaces dentro de H2/H3 (el enlace va en el párrafo; el subtítulo queda limpio).
- FAQ en texto plano (el marcado FAQPage no lleva HTML); los PENDIENTE quedan como texto «PENDIENTE: …».
- Quita párrafos vacíos y marcadores [[IMG:…]] sueltos.
- Deja la tabla con <thead> si la primera fila son encabezados.
"""
import sys, os, json, re


def main():
    ruta = os.path.join(sys.argv[1], "blog.json")
    b = json.load(open(ruta))
    c, mej = b["cuerpo_html"], list(b.get("mejoras_seo", []))

    def sin_enlaces(m):
        return re.sub(r"</?a\b[^>]*>", "", m.group(0))
    c2 = re.sub(r"<h([23])[^>]*>.*?</h\1>", sin_enlaces, c, flags=re.S)
    if c2 != c:
        mej.append("Quité los enlaces de los subtítulos H2/H3 (los enlaces quedan en los párrafos)")
        c = c2
    c2 = re.sub(r"<p>\s*(\[\[IMG:[^\]]*\]\])?\s*</p>", "", c)
    if c2 != c:
        mej.append("Quité párrafos vacíos o marcadores de imagen sin usar")
        c = c2
    if "<table" in c and "<thead" not in c:
        c2 = re.sub(r"<table>\s*<tr>(\s*<th.*?</tr>)", r"<table><thead><tr>\1</thead><tbody>", c, count=1, flags=re.S)
        if c2 != c:
            c2 = c2.replace("</table>", "</tbody></table>", 1)
            mej.append("Tabla con encabezado (<thead>) para que se lea como comparación")
            c = c2
    faq_cambio = False
    for f in b.get("faq", []):
        a = f.get("a", "")
        plano = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", a)).strip()
        if plano != a:
            f["a"] = plano
            faq_cambio = True
    if faq_cambio:
        mej.append("Respuestas de preguntas frecuentes en texto plano para el marcado FAQPage de Google")
    b["cuerpo_html"] = c
    b["mejoras_seo"] = mej
    json.dump(b, open(ruta, "w"), ensure_ascii=False, indent=1)
    print(json.dumps(mej, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
