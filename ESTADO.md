# ESTADO · SEO Grupo EFE

## Objetivo
Un solo repo con todo el conocimiento SEO del grupo, orientado a **más ganancia neta para los accionistas en menos de 3 meses, solo con SEO**. Equipo: Kevin (sr.) y Carolina (practicante). Dueño: Elias.

## Hecho
- 2026-10-16: repo creado y unificado. Fuentes consolidadas: fichas de negocio por retail y por sitio (16-oct), dos audios de Elias (modelo de negocio), cifras del grupo (`MKT-SISTEMA`), definiciones de métricas (`dashboard-martech-efe`), catálogos de los repos de feeds, revisión pública de 9 sitios (aquí y en la sesión "SEO"), plan SEO Cyber de la sesión "SEO" (como insumo), listas de apps en Play/App Store, pronóstico ENFEN de El Niño.
- 2026-10-16: docs 01-07, `CLAUDE.md`, `LEEME.md`, grafo `grafo/ecosistema-seo.html`.
- 2026-10-16: requerimiento trasladado a la sesión "SEO" (`session_01Wmsu7Y3z7NFsmPgQchK5fU`) pidiendo que devuelva la data que tenga; pendiente su respuesta.

- 2026-10-16 (v2): incorporadas las consideraciones de Elias: Efectibank como prioridad 360 (`docs/08`, con cifras públicas de la Memoria 2025 y PCR jun-26), plata neta por negocio con los márgenes dados y margen de mercado para Efectibank (`docs/03 §1b`), roadmap por mes con horas, dependencias, bloqueos y resultados observables (`docs/04`), capacidad real del equipo (Josh Kevin, Carol, Rolando y Ronald, Claude Pro), herramientas sin licencias y su impacto operativo, ventanas de riesgo Cyber y plazos de indexación (`docs/09`), restricciones de los malls (`docs/02 §2`). Sin porcentajes definitivos de dedicación ni promesas de ingresos.

- 2026-10-16 (v3): corregidas las bases de la tabla de plata neta (solo web vs empresa completa; Motocorp por debajo de LC y EFE en total), Efectibank marcado como negocio que sí vende en digital (cuentas y créditos vía pauta), y nuevos pedidos B13 (venta de piso por marca) y B14 (pauta digital de Efectibank por objetivo).

- 2026-11-24: **Agente SEO con IA, piloto Skullcandy** (`docs/10`). Elias: periodo de exploración; acceso admin a GSC y GA4; el equipo puede tocar blog, fichas y textos de categorías; la home y lo visible no; aprueba Kevin; respetar el plan de `docs/04`. Auditoría pública de skullcandy.com.pe con `herramientas/auditar_sitio.py`: 143 URLs en el sitemap, ~65 ajenas o de prueba. De paso, auditoría del blog de La Curacao (105 artículos, fuera del sitemap; `docs/02 §1`).

- 2026-11-24 (2): decisiones de Elias para el agente: **3-4 blogs por semana**, 4-5 (o diario) en las semanas previas a Cyber; **cero invención** (todo con dato y fuente); blogs pensados para Google y para búsquedas con IA; ver y editar en un panel. Agregados a `docs/10`: ritmo con arranque gradual, regla de cero invención (§5b), plantilla de blog SEO + IA (§5c), panel + tarea programada como recomendación (§6), cómo hacer los exportes (§8b) y qué medir antes y después (§9).

- 2026-11-25: **panel del agente publicado** (privado): https://claude.ai/artifact/Aq9rmVL6sMC4iNPuRScyTw (fuente `panel/agente-seo-skullcandy.html`). Pestañas: blogs nuevos, ajustes y técnico, calendario, medición; editor con vista previa en Google, chequeo automático, fuentes, aprobar/pedir cambios/rechazar y copiar HTML para Magento. Cargados los tickets S1-S9 (58 páginas ajenas claras + 8 dudosas) y la línea base parcial. Falta: compartirlo con Kevin, los exportes de GSC/GA4 y programar el ciclo semanal.

- 2026-11-25 (2): requisitos para que el agente lea GSC/GA4 sin descargas (BigQuery) y publique en Magento con un "go" (token de integración con permisos mínimos, solo store view Skullcandy, staging, caché): `docs/10 §10`, pregunta AG7. Hoy el agente no tiene acceso a GSC, GA4 ni Magento.

- 2026-11-25 (3): objetivo final del agente y decisiones de Elias (`docs/10 §11`): autonomía por niveles (automático para títulos/metas/FAQ/fechas de campaña; aprobación de Kevin para blogs, textos largos y técnico); investigación de demanda global; sin herramientas de pago pero solo data real; calendario comercial con ~1 mes de aviso. Panel: pestaña Radar y nivel por propuesta.

- 2026-11-25 (4): comparación con el año pasado en radar, territorios y medición (importante, no determinante); **campo de batalla** en el Radar (mapa demanda × posición con cuadrantes Atacar/Defender/Explorar/Asegurado, 8 territorios iniciales sin cifras); pasos para que el agente lea GSC y GA4 solo vía BigQuery (`docs/10 §12`). Falta el ID del proyecto de Google Cloud.

- 2026-11-30: sin BigQuery → **Apps Script propio** para Search Console y GA4 de Skullcandy (`herramientas/apps-script-skullcandy/`, `docs/10 §13`): diario, 16 meses, búsqueda × página contra el año pasado, visitas desde IA, indexación semanal y resumen JSON en Drive. El agente lo lee con el conector de Google Drive.

- 2026-11-30 (2): panel con pestaña **Datos**: se sube el Excel de la Sheet o el JSON del Apps Script y el panel calcula 28 días vs año pasado, clics por mes vs año anterior, búsquedas, páginas, GA4 orgánico, visitas IA e indexación; llena el campo de batalla, el radar (con acción sugerida por reglas) y la medición (`docs/10 §14`). Cloudflare: para más adelante.

- 2026-12-01: **primer ciclo del agente con datos reales** de Skullcandy y **rediseño del panel** (Inicio con «Qué hacer esta semana», Tareas, Oportunidades con marca separada y filtro de ruido). Lote: 2 blogs, 4 ajustes, 2 tickets técnicos nuevos; hallazgos: −48% impresiones vs nov-25, 96% de clics de marca, CTR 6.4% en «skullcandy», fichas y políticas que se contradicen (`docs/10 §15`, `docs/01`, `docs/02`).

- 2026-12-01 (2): blogs con **objetivo** ligado a oportunidades, **fotos reales del catálogo** y **chat con la IA** en el editor (`docs/10 §16`). Propuesta de **Cloudflare**, costo estimado de la IA (~USD 5-10/mes Skullcandy con Sonnet 5.5) y escalado a LC/EFE (`docs/11`).

- 2026-12-01 (3): **agente de blogs por fases** en el panel (1 Datos → 2 Guion con aprobación → 3 Redacción y afinación SEO → 4 Revisión humana), catálogo real en el panel para la IA, imágenes de ambientación con IA sin logos (prompt + subida) y fotos de catálogo para productos (`docs/10 §17`, `docs/11 §2b`).

- 2026-12-01 (4): **agente automático**: elige solo qué atacar (`herramientas/agente_ciclo.py`), pasa por las fases y deja bitácora; tarea programada cada lunes 7:43 Lima (`agente/CICLO.md`). Primer ciclo: blogs de inalámbricos y ANC, ajustes de Smokin Buds, Dime y Hesh; catálogo con 20 fichas (`docs/10 §18`).

- 2026-12-02: **Codex como practicante de imágenes** con la suscripción ChatGPT de Elias (no API): Codex CLI + plugin `openai/codex-plugin-cc`, ayudante `herramientas/codex_imagen.py`, paso en `agente/CICLO.md`. Primera imagen (Navidad, sin logos) en el blog de inalámbricos del panel (`docs/10 §19`). Se descartó `gpt_blog.py` (API).
- 2026-12-02 (2): **estándar de imágenes con productos reales** (`agente/ESTANDAR-IMAGENES.md`): banco de fotos oficiales de las 46 fichas (`herramientas/banco_imagenes.py`, colección `banco_imagenes`, pestaña Datos); Codex usa la foto oficial como referencia y el agente compara antes de aprobar; el panel muestra cada imagen junto a su foto oficial. Blog de inalámbricos con 2 imágenes fieles (Dime 3 Bone, Rail ANC); se descartó la genérica.
- 2026-12-02 (3): **metodología nueva de blogs** (`docs/10 §20`): guion (Claude) → texto + imágenes (ChatGPT/Codex) → SEO y verificación (Claude) → revisión → publicación. Se borraron los 5 blogs anteriores (respaldo fuera del repo) y se regeneraron con el flujo nuevo. Herramientas `codex_blog.py`, `verificar_blog.py`, `blog_a_panel.py`; panel con 6 fases y tarjeta «Cómo se hizo».
- 2026-12-02 (4): **crear blogs sin palabras clave**: el panel propone los blogs desde los datos (temas + intenciones cruzadas, mismas reglas en `agente_ciclo.py`), «Encargar a ChatGPT» los deja en cola y despierta al agente; vista «En preparación». Precios permitidos solo en blogs de precios, con fecha y verificados. Primera propuesta: «skullcandy precio».
- 2026-12-02 (5): primer blog **encargado desde el panel**: «Skullcandy precio en Perú: cuánto cuestan los audífonos» (intención precios, 1.287 impresiones). 45 precios verificados contra fichas (2-dic-2026), 2 imágenes con producto real, 3 PENDIENTES de fichas sin tipo. El aviso del panel al agente no llegó (disparo registrado, sin ejecución): se procesó a mano; el panel ahora muestra el avance real y avisa a los 30 min.
- 2026-12-07: **ciclo semanal W50** (automático). Datos del 28-nov (9 días: falta subir el Excel nuevo). 0 blogs nuevos (todos los temas con 300+ impresiones ya tienen blog); 3 ajustes de título y meta: Push Play Active, Sesh ANC Active, EcoBuds Glacier (fichas leídas hoy, catálogo refrescado). Bitácora `ciclos/2026-W50`. Los 6 blogs de la semana pasada siguen sin revisar.
- 2026-12-14: **ciclo semanal W51** (automático). Datos del 28-nov (16 días). 0 blogs; 3 ajustes de título y meta: Rail ANC, Jib USB-C, Mochila Plain (últimos temas libres con estos datos). Hallazgos al ticket de fichas: meta genérica del sitio en Mochila y Jib Black, batería declarada en un audífono con cable, «mochila skullcandy» cae en el pack, URL con filtros indexada. Bitácora `ciclos/2026-W51`.

## Pendiente (orden)
000. **Revisar en el panel los 6 blogs «En revisión»** (Kevin o Elias) y subir el Excel nuevo de Search Console: sin eso el agente no encuentra temas nuevos ni hay nada que medir.
00. **Codex**: la sesión de ChatGPT vive en el contenedor; si se reinicia, Elias repite `codex login --device-auth` (el ciclo del lunes lo avisa en la bitácora).
0. **Datos del agente**: Elias instala el Apps Script (`herramientas/apps-script-skullcandy/README.md`) con la cuenta de LC/EFE, corre la carga inicial y sube el Excel o el JSON a la pestaña Datos del panel (o lo adjunta en el chat). Conectar Google Drive es opcional para automatizar.
0b. **Piloto agente Skullcandy** (`docs/10 §7-8`): Elias sube los exportes de GSC y GA4 (paso a paso en `docs/10 §8b`); armar el panel y la tarea programada semanal (`docs/10 §6`); Kevin valida ritmo; ticket TI S1-S4/S8; lote 1 de títulos y metas. Preguntas AG1-AG6 en `docs/06 §D`.
1. **Elias**: responder las preguntas de `docs/06`, dar los accesos A1-A8 y pedir a Efectibank los datos EF1-EF9 (`docs/08 §5`). Sin GSC y Ads por término no se confirma ni se mide nada.
1b. **Elias**: entregar las cifras verificadas de agosto 2026 vs PY y el registro de cambios SEO (B11) para la referencia histórica; decidir el presupuesto de herramientas (`docs/09 §2b`).
2. **Evaluar con Elias** los pesos (`docs/03`) y el plan (`docs/04`): qué entra antes de Cyber Wow (congelar 72 h antes, ~30-oct) y qué después.
3. Guardar en Drive (no en el repo) las fichas `.docx`, audios y `analisis-marcas-seo.html` de la sesión "SEO"; enlazarlos en `docs/01`.
4. Kevin: línea base GSC/GA4 por grupo de URL; rastreo acotado; cruce sitemap ↔ feed.
5. Carolina: inventario de landings Cyber y cupones; exporte GBP + maestro de tiendas; reseñas de apps.
6. Decidir qué hacer con los repos vacíos (SEO-LOCAL, SEO-Landing, BI-REPO, Contenido-Repo) y con el PR #38 "panel SEO" de MKT-SISTEMA.

## Decisiones / cuidado con
- Este repo usa **nombres reales** (privado). `MKT-SISTEMA` no los permite: no copiar texto de aquí hacia allá sin convertir a fichas.
- Las cifras de `docs/01` son redondeadas y con fuente; las estimaciones de dinero en `docs/04` llevan su supuesto al lado. **No presentar estimaciones como proyecciones.**
- No tocar pauta ni redirigir URLs durante Cyber Wow; cambios de configuración de Magento (canonical) solo con staging y plan de reversión.
- `SEO-repo-efe` no es un repo de SEO: es el feed de catálogo de EFE para Meta/TikTok en producción. No tocarlo.

## Archivos clave
`CLAUDE.md` (reglas) · `docs/01` (cifras) · `docs/02` (diagnóstico) · `docs/03` (pesos) · `docs/04` (plan) · `docs/05` (El Niño) · `docs/06` (faltante y preguntas) · `docs/07` (inventario de repos) · `docs/10` (agente SEO con IA, piloto Skullcandy) · `herramientas/auditar_sitio.py` · `grafo/ecosistema-seo.html` (grafo).
