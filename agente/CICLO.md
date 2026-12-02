# Ciclo semanal del agente SEO · Skullcandy

Instrucciones que sigue el agente cada lunes (tarea programada). Panel: https://claude.ai/artifact/Aq9rmVL6sMC4iNPuRScyTw. Reglas de fondo: `docs/10` (§5b cero invención, §5c plantilla de blog, §17 fases, §18 automático) y `CLAUDE.md`.

## 0. Antes de empezar
- Leer `config/agente` (modo, `autoaprobar_guion`, `blogs_por_ciclo`, `ajustes_por_ciclo`) y `datos/resumen` (fecha de los datos).
- Si los datos tienen **más de 8 días**, seguir igual, pero dejarlo dicho en la bitácora («datos del …; subir el Excel nuevo»).
- Si `modo` no es `automatico`, no hacer nada y registrar el motivo.

## 1. Fase 1 · Datos: decidir qué atacar (sin IA)
1. Exportar del panel `datos/gsc_28d` y la colección `borradores` (`ArtifactData list/get` con `out_dir`).
2. Correr `python3 herramientas/agente_ciclo.py gsc_28d.json borradores/ --blogs N --ajustes M`.
3. Los «elegidos» son el plan. No se agregan temas a mano; si un tema elegido no tiene datos de catálogo suficientes, se registra como descartado con el motivo.

## 2. Refrescar el catálogo
- Para cada tema elegido, leer las fichas de los modelos involucrados en skullcandy.com.pe (descripción, características, disponibilidad, foto) y actualizar la colección `catalogo` con la fecha de lectura.
- Comparar descripción vs características: toda contradicción va al ticket `tec-fichas` y como PENDIENTE en el texto.
- Subir al panel (assets) las fotos de producto que se usen, para la vista previa.
- Refrescar el **banco de imágenes** (`python3 herramientas/banco_imagenes.py --descargar <scratchpad>/refs`) y actualizar `banco_imagenes` si cambió algo (fichas nuevas, agotados, fotos). Estándar: `agente/ESTANDAR-IMAGENES.md`.

## 3. Fase 2 · Guion
- Por cada blog: título (≤ 60, con la búsqueda), para quién, 4-6 secciones como preguntas reales (de las búsquedas relacionadas), qué dato usa cada sección, FAQ, hasta 2 imágenes de ambientación con prompt (sin logos, sin texto, sin marcas, sin productos ni personas reconocibles) y pendientes.
- **Imágenes con Codex** (suscripción ChatGPT del dueño, no API), según `agente/ESTANDAR-IMAGENES.md`:
  - Con producto (lo normal): `python3 herramientas/codex_imagen.py "<escena>" <scratchpad>/imgs/<slug>-<n> --producto <slug-de-la-ficha>`. El producto debe estar enlazado en el blog y con stock.
  - Ambientación (sin audífonos): el mismo comando sin `--producto`.
  - Mirar la hoja `-comparacion.jpg` (Read) y aplicar el control del §4 del estándar. Si falla, regenerar hasta 2 veces; luego, foto oficial.
  - Subir el `.webp` al panel (`Artifact` con `asset: true`) y guardar en `fases.guion.imagenes_ia[n]` los campos del §5 del estándar (tipo, producto, alt, archivo_sugerido, preview, asset_id, qa…).
  Si Codex no tiene sesión (`codex login status`), seguir sin imágenes y anotarlo en la bitácora: «Codex sin sesión; Elias debe hacer `codex login --device-auth`».
- Si `autoaprobar_guion` es `true`: marcar el guion como aprobado por «agente (automático)» y seguir. Si es `false`: guardar con `fase: "guion"` y parar ese blog (el humano lo aprueba en el panel).

## 4. Fase 3 · Redacción y afinación SEO
- Redactar siguiendo el guion y la plantilla (§5c): respuesta directa en el primer párrafo, H2 como preguntas, tabla si compara, enlaces a fichas y categorías, fotos del catálogo, FAQ.
- Afinar: búsqueda en título, meta, primer párrafo y un H2; relacionadas naturales; largos; FAQ ≤ 50 palabras.
- Verificar: cada cifra y característica está en el catálogo o en Search Console; si no, PENDIENTE. Registrar en `fases.seo.mejoras` lo que se ajustó.
- Guardar con `fase: "revision"`, `origen: "agente"`, objetivo, por qué, impacto (estimación con supuesto), fuentes, imágenes.

## 5. Ajustes de ficha o página
- Título (≤ 60) y meta (70-155) con datos de la ficha; `antes` con lo que hay hoy; nivel `auto`. Pendientes si la ficha se contradice.

## 6. Bitácora y cierre
- Escribir `ciclos/<AAAA-Www>`: datos usados, regla, elegidos (con tarea creada), descartados con motivo, hallazgos.
- Actualizar `config/agente`: `ultimo_ciclo`, `proximo_ciclo` (lunes siguiente).
- Actualizar `ESTADO.md` y hacer commit en el repo SEO.
- Avisar en una línea qué se creó.

## Límites
- No publicar nada en Magento (no hay acceso); solo dejar listo en el panel. La imagen IA va a Magento cuando un humano la sube a la biblioteca de medios y pega su dirección en el panel.
- Codex solo genera imágenes (y, si se pide, borradores de texto). El texto final lo verifica Claude contra catálogo y Search Console: cero invención.
- No tocar tareas que un humano ya aprobó, rechazó o editó, salvo para agregar pendientes.
- Ritmo: `blogs_por_ciclo` (hoy 2, arranque gradual) y `ajustes_por_ciclo` (hoy 3). Antes de un Cyber con fecha en `config.fechas`, subir a 4-5 blogs (docs/10 §5).
