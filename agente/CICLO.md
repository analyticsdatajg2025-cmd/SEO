# Ciclo semanal del agente SEO · Skullcandy

Instrucciones que sigue el agente cada lunes (tarea programada). Panel: https://claude.ai/artifact/Aq9rmVL6sMC4iNPuRScyTw. Reglas de fondo: `docs/10` (§5b cero invención, §5c plantilla de blog, §17 fases, §18 automático) y `CLAUDE.md`.

## Encargos desde el panel (cola)
- En la pestaña Tareas, el panel muestra «Blogs que proponen los datos» con las mismas reglas que `agente_ciclo.py` (temas + intenciones cruzadas). Nadie escribe palabras clave: el botón «Encargar a ChatGPT» crea un borrador con `fase: "en_cola"`, `estado: "en_cola"`, la búsqueda objetivo, las relacionadas, el objetivo y el porqué, y despierta la tarea programada del agente (su identificador está en `config/agente.tarea_encargos` del panel, no en el repo) con el texto **«ENCARGO DEL PANEL»**.
- Si la ejecución trae «ENCARGO DEL PANEL»: **no** correr el ciclo semanal; solo preparar los borradores en cola (§3 a §4b, usando su `busqueda_objetivo`, `busquedas_relacionadas`, `tema`/`intencion` y `fases.datos`) y guardarlos **sobre el mismo documento** con `fase: "revision"`, `estado: "en_revision"`. Luego ESTADO.md y commit.
- En el ciclo de los lunes, la cola va primero; después el selector elige los nuevos (`blogs_por_ciclo`).
- Blogs de la intención «precios»: el brief lleva `"permite_precios": true` y `"fecha_precios"`, y cada producto su `precio_publicado` (del banco). Solo esos precios, con fecha; nunca descuentos. `verificar_blog.py` compara cada monto.
- El aviso desde el panel puede no llegar (2-dic-2026: el disparo quedó registrado pero no despertó la sesión). Al tomar un encargo, escribir `progreso` {paso, texto, en} en el documento para que el panel muestre el avance; el panel avisa si pasan 30 min sin avance.
- Si Codex no tiene sesión: el encargo queda en cola con `nota_agente: "Codex sin sesión: Elias debe hacer codex login --device-auth"`.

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

## 3. Fase 2 · Guion (Claude)
- Por cada blog, un **brief** con: búsqueda objetivo y relacionadas (con impresiones y puesto), objetivo, datos de Search Console, por qué e impacto; las **fichas reales** de los productos que entran (`banco_imagenes.py` trae características y descripción); las páginas de la tienda que aplican (categorías, políticas); avisos de datos dudosos (peso y medidas mal cargados, cifras que se contradicen).
- Guion dentro del brief: título tentativo, ángulo (para quién y qué decide), 4-6 secciones como preguntas reales con los datos que usa cada una, FAQ y **hasta 2 imágenes** (id, rol, producto del banco, escena). Productos con stock y enlazados en el texto (`agente/ESTANDAR-IMAGENES.md`).
- Si `autoaprobar_guion` es `true`, el guion queda aprobado por «agente (automático)». Si es `false`, se guarda con `fase: "guion"` y se para ese blog.

## 4. Fase 3 · Texto e imágenes (ChatGPT, con Codex)
- `python3 herramientas/codex_blog.py <brief.json> <scratchpad>/blogs/<id>` (unos 10-15 min por blog; se pueden correr 2-3 en paralelo).
  1. Codex lee el brief y escribe el texto (`blog.json`): título, meta, H1, cuerpo, FAQ, pendientes y, por cada imagen del guion, la escena final ajustada al párrafo donde va, alt y nombre de archivo.
  2. Con esa escena genera cada imagen usando la **foto oficial** del producto (`codex_imagen.generar`) y deja la hoja de comparación.
  3. Las imágenes quedan en el HTML con su dirección final en Magento (`/media/wysiwyg/blog/<archivo>.webp`).
- Si Codex no tiene sesión (`codex login status`), el blog se para en esta fase y se anota en la bitácora: «Codex sin sesión; Elias debe hacer `codex login --device-auth`».

## 4b. Fase 4 · SEO y verificación (Claude)
- `python3 herramientas/verificar_blog.py <carpeta>`: título y meta (largo y búsqueda), primer párrafo, H2 como preguntas, relacionadas, enlaces solo a skullcandy.com.pe y al brief, productos nombrados sin enlace, alt de imágenes, FAQ ≤ 50 palabras, precios, y **cada cifra contra las fichas**.
- Claude corrige las fallas en `blog.json` (sin agregar datos que no estén en el brief) y anota cada corrección. Mira las hojas de comparación de las imágenes (§4 del estándar) y descarta o regenera las que fallen.
- Subir los `.webp` al panel (`Artifact` con `asset: true`), armar el documento con `python3 herramientas/blog_a_panel.py <carpeta> assets.json mejoras.json` y guardarlo en `borradores` con `fase: "revision"`, `estado: "en_revision"`.

## 4c. Fases 5 y 6 · Revisión humana y publicación
- Kevin o Elias lo leen en el panel (cada imagen junto a su foto oficial y «Cómo se hizo»), editan si hace falta y aprueban.
- Publicar (humano, mientras no haya acceso a Magento): subir las imágenes a la carpeta `wysiwyg/blog` con el nombre indicado, pegar el HTML («Copiar HTML para Magento») y «Marcar publicado» con la URL.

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
