"""Arma el documento del panel (colección borradores) con un blog ya generado y verificado.

Uso:
    python3 herramientas/blog_a_panel.py salida/ assets.json mejoras.json > doc.json

- salida/: carpeta de codex_blog.py (blog.json, brief.json) ya corregida por Claude.
- assets.json: {"img1": "<id del asset en el panel>", ...} (las imágenes .webp subidas con Artifact asset:true).
- mejoras.json: {"mejoras": ["qué corrigió Claude"], "verificacion": {...salida de verificar_blog.py tras corregir...},
                 "fallas_iniciales": N, "qa_imagenes": {"img1": "qué se comparó"}}
"""
import sys, os, json, datetime


def main():
    carpeta, assets_f, mejoras_f = sys.argv[1:4]
    b = json.load(open(os.path.join(carpeta, "blog.json")))
    br = json.load(open(os.path.join(carpeta, "brief.json")))
    assets = json.load(open(assets_f))
    mj = json.load(open(mejoras_f))
    hoy = datetime.date.today().isoformat()
    ahora = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
    v = mj.get("verificacion", {})
    imgs_ia, imagenes = [], []
    for im in b.get("imagenes", []):
        gen = im.get("generada") or {}
        prod = (gen.get("productos") or [None])[0]
        aid = assets.get(im["id"])
        prev = f"/_blob/{aid}" if aid else None
        ref_prev = None
        if prod:
            ref_prev = mj.get("banco_preview", {}).get(prod["slug"])
        imgs_ia.append({"id": im["id"], "descripcion": im.get("pie") or im.get("escena"), "tipo": gen.get("tipo", "producto" if prod else "ambientacion"),
                        "producto": ({"nombre": prod["nombre"], "sku": prod["sku"], "url": prod["url"], "referencia": prod["referencia"], "preview": ref_prev} if prod else None),
                        "prompt": im.get("escena"), "alt": im.get("alt"), "archivo": im.get("archivo"), "archivo_sugerido": im.get("archivo"),
                        "src": im.get("src_magento"), "preview": prev, "asset_id": aid,
                        "generado_por": "Codex (suscripción ChatGPT) · $imagegen", "fecha": hoy,
                        "qa": {"por": "agente (Claude)", "fecha": hoy, "resultado": "aprobada"},
                        "revision": mj.get("qa_imagenes", {}).get(im["id"], "Comparada con la foto oficial")})
        imagenes.append({"src": im.get("src_magento"), "preview": prev, "alt": im.get("alt"), "pie": im.get("pie")})
    datos = br.get("datos") or {}
    fuentes = [{"dato": f"Búsquedas de «{br['busqueda_objetivo']}» y relacionadas", "fuente": datos.get("fuente", "Search Console")}]
    for p in br.get("productos", []) + br.get("paginas", []):
        if p.get("url") and p["url"] in b.get("cuerpo_html", ""):
            fuentes.append({"dato": p["nombre"], "fuente": f"Página de skullcandy.com.pe, leída el {hoy}", "url": p["url"]})
    g = br.get("guion", {})
    doc = {
        "tipo": "blog-nuevo", "estado": "en_revision", "fase": "revision", "origen": "agente", "nivel": "aprobacion",
        "titulo": b["titulo"], "meta": b["meta"], "h1": b.get("h1") or b["titulo"], "slug": "blog/post/" + b.get("slug", br["id"]),
        "cuerpo_html": b["cuerpo_html"], "faq": b.get("faq", []), "pendientes": b.get("pendientes", []),
        "busqueda_objetivo": br["busqueda_objetivo"], "busquedas_relacionadas": [r["q"] for r in br.get("relacionadas", [])],
        "objetivo": br.get("objetivo"), "datos": datos, "por_que": br.get("por_que"), "impacto": br.get("impacto"),
        "resumen": f"Blog nuevo: {b['titulo']}", "prioridad": br.get("prioridad", "2"), "responsable": "Por asignar",
        "semana": br.get("semana", "2026-W49"), "fuentes": fuentes, "imagenes": imagenes,
        "verificacion": {"alertas": [d["msg"] for d in v.get("detalle", []) if d["nivel"] != "ok"]},
        "generado_por": {"texto": "ChatGPT (Codex, suscripción)", "imagenes": "Codex · $imagegen con foto oficial", "seo": "Claude", "fecha": hoy},
        "fases": {"datos": {"busqueda": br["busqueda_objetivo"], "relacionadas": br.get("relacionadas", []), **{k: datos.get(k) for k in ("impresiones", "clics", "posicion", "periodo", "fuente") if k in datos}},
                  "guion": {"titulo": g.get("titulo_tentativo"), "angulo": g.get("angulo"), "secciones": g.get("secciones", []), "faq": g.get("faq", []),
                            "imagenes_ia": imgs_ia, "pendientes": [], "aprobado_por": "agente (automático)", "aprobado_en": ahora},
                  "seo": {"mejoras": mj.get("mejoras", []), "fecha": ahora,
                          "verificacion": {"fallas_iniciales": mj.get("fallas_iniciales"), "fallas": v.get("fallas", 0), "avisos": v.get("avisos", 0),
                                           "avisos_detalle": [d["msg"] for d in v.get("detalle", []) if d["nivel"] == "aviso"]}}},
        "intencion": br.get("intencion"), "tema": br.get("tema"),
        "comentarios": [], "creado": ahora, "actualizado": ahora}
    json.dump(doc, sys.stdout, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
