# ESTADO · SEO Grupo EFE

## Objetivo
Un solo repo con todo el conocimiento SEO del grupo, orientado a **más ganancia neta para los accionistas en menos de 3 meses, solo con SEO**. Equipo: Kevin (sr.) y Carolina (practicante). Dueño: Elias.

## Hecho
- 2026-10-16: repo creado y unificado. Fuentes consolidadas: fichas de negocio por retail y por sitio (16-oct), dos audios de Elias (modelo de negocio), cifras del grupo (`MKT-SISTEMA`), definiciones de métricas (`dashboard-martech-efe`), catálogos de los repos de feeds, revisión pública de 9 sitios (aquí y en la sesión "SEO"), plan SEO Cyber de la sesión "SEO" (como insumo), listas de apps en Play/App Store, pronóstico ENFEN de El Niño.
- 2026-10-16: docs 01-07, `CLAUDE.md`, `LEEME.md`, grafo `grafo/ecosistema-seo.html`.
- 2026-10-16: requerimiento trasladado a la sesión "SEO" (`session_01Wmsu7Y3z7NFsmPgQchK5fU`) pidiendo que devuelva la data que tenga; pendiente su respuesta.

- 2026-10-16 (v2): incorporadas las consideraciones de Elias: Efectibank como prioridad 360 (`docs/08`, con cifras públicas de la Memoria 2025 y PCR jun-26), plata neta por negocio con los márgenes dados y margen de mercado para Efectibank (`docs/03 §1b`), roadmap por mes con horas, dependencias, bloqueos y resultados observables (`docs/04`), capacidad real del equipo (Josh Kevin, Carol, Rolando y Ronald, Claude Pro), herramientas sin licencias y su impacto operativo, ventanas de riesgo Cyber y plazos de indexación (`docs/09`), restricciones de los malls (`docs/02 §2`). Sin porcentajes definitivos de dedicación ni promesas de ingresos.

- 2026-10-16 (v3): corregidas las bases de la tabla de plata neta (solo web vs empresa completa; Motocorp por debajo de LC y EFE en total), Efectibank marcado como negocio que sí vende en digital (cuentas y créditos vía pauta), y nuevos pedidos B13 (venta de piso por marca) y B14 (pauta digital de Efectibank por objetivo).
- 2026-12-02: PLP Gamer de La Curacao (`/estilo-de-vida/gamer.html`, categoría 528, store `lacuracao_b2c_store`, tema `Grupoefe/lco`): redactados texto lateral y acordeón de preguntas frecuentes en `contenidos/lacuracao/gamer/`. Enlaces validados (200) y formato probado inyectando los bloques en la PLP real con navegador (14 px, debajo de filtros, acordeón abre). **No publicado**: falta token de API de Magento y la ubicación (widget) solo se configura desde el admin.
- 2026-12-04: PLP Gamer La Curacao guardada en Magento: bloques CMS `seo_sidebar_gamer_lc` (3482) y `seo_pie_gamer_lc` (3485), y widgets del mismo nombre en la categoría 528 (`sidebar.additional` y `page.bottom.container`, tema Lco, store view La Curacao). **Aún no se ve en la PLP pública: falta refrescar la caché de Magento (el usuario usado no tiene permiso de caché).**
- 2026-12-04: blog `/blog/post/laptops-en-oferta-por-navidad` (post 1355): widget principal corregido a 4 productos (había un SKU repetido), CSS de ancho, y un widget de 4 productos debajo de cada tabla comparativa. Verificado en público (escritorio y móvil).
- 2026-12-04: mismo blog (post 1355): en "¿Qué laptop elegir según tu carrera o uso?" se añadió una lista de productos con enlace bajo cada carrera (8 listas). Verificado en público.
- 2026-12-04: PLP Ventiladores La Curacao (categoría 276): en el bloque CMS `faqs_ventiladores` (1579) se quitó la sección duplicada "Preguntas frecuentes sobre ventiladores" (6 preguntas) y su marcado FAQPage; el otro texto enriquecido se mantiene. Verificado en público.
- 2026-12-07: PLP Laptops Gamer La Curacao (`/tecnologia/gaming/laptops-gamer.html`, categoría 1512, vista La Curacao): título, descripción y palabras clave actualizados; bloque CMS `cat_laptopgamer_lc` (3101) reemplazado por el texto SEO con tabla y 8 preguntas frecuentes de `contenidos/lacuracao/laptops-gamer/bloque-seo-faq.html` (contenido entregado por Elias). Enlaces validados (200). Verificado en público, escritorio y móvil.
- 2026-12-14: PLP Ventiladores Tiendas EFE (`efe.com.pe/electrohogar/climatizacion/ventiladores.html`, categoría 276, vista `efe B2C Store View`, tema Grupoefe Theme): creado bloque CMS `seo_pie_ventiladores_efe` (3488) y widget del mismo nombre en `page.bottom.container`, con el texto y 8 preguntas frecuentes de `contenidos/efe/ventiladores/bloque-pie-faq.html` (contenido entregado por Elias). Enlaces validados (200). Visible en público desde el 2026-12-15 (la caché se refrescó sola); probado en navegador, escritorio y móvil. No aparece en La Curacao.
- 2026-12-14: la PLP Gamer de La Curacao ya muestra en público los bloques guardados el 2026-12-04 (la caché se refrescó).
- 2026-12-15: PLP Lavadoras La Curacao (`/electrohogar/lavado/lavadoras.html`, categoría 399, vista La Curacao): título, descripción y palabras clave actualizados con el texto entregado por Elias. Verificado en público; Tiendas EFE sin cambios.
- 2026-12-15: misma PLP: en el bloque CMS `faqs_lavadoras` (1588) se reemplazó el JSON-LD anterior por el entregado por Elias (Organization, WebSite, CollectionPage, BreadcrumbList, ItemList de 5 lavadoras, FAQPage con las 8 preguntas visibles). Enlaces validados (200). Verificado en público: JSON válido y un solo FAQPage.
- 2026-12-15: PLP Laptops Gamer Tiendas EFE (`efe.com.pe/tecnologia/gaming/laptops-gamer.html`, categoría 1512, vista EFE): bloque CMS 3104 (identificador `cat_laptopgamer_efe`, título ahora `faqs-laptops-gamer-efe`) reemplazado por el texto con tabla y 9 preguntas de `contenidos/efe/laptops-gamer/bloque-pie-faq.html` (contenido de Elias). Enlaces validados (200). Probado en navegador con URL con parámetro (escritorio y móvil). La URL sin parámetros quedó un rato en caché sin el texto; se purgó al guardar la categoría con los metadatos nuevos (título, descripción y palabras clave entregados por Elias, solo vista EFE). Verificado en público: texto SEO y metadatos; La Curacao sin cambios.
- 2026-12-15, aprendizaje: los widgets CMS de este Magento apuntan al bloque por **identificador**, no por id. Cambiar el identificador de un bloque en uso lo saca de la página y la versión vacía queda en la caché de página. Para la convención de nombres `faqs-<categoría>` pedida por Elias: en bloques existentes cambiar solo el título; el identificador nuevo solo en bloques y widgets nuevos.
- 2026-12-15: PLP Ventiladores Tiendas EFE (categoría 276, vista EFE): título, descripción y palabras clave actualizados con el texto entregado por Elias. Verificado en público; La Curacao sin cambios.
- 2026-12-15: blog Tiendas EFE: publicado el post 1358 `/blog/post/aire-acondicionado-portatil` (solo vista EFE, categoría del blog "línea blanca"), con el artículo, la imagen y el texto corto entregados por Elias; contenido en `contenidos/efe/blog/aire-acondicionado-portatil.html`. Se quitó el H1 del cuerpo porque la plantilla ya pone el título como H1. Enlaces e imágenes validados (200); los 6 precios del artículo coinciden con las fichas de efe.com.pe al 2026-12-15. Verificado en público, escritorio y móvil.
- 2026-12-15, aprendizaje: el blog (Mageplaza) de este Magento **no tiene campos de meta título, meta descripción ni palabras clave** por post. El `<title>` sale del nombre del post + " - Blog" y la meta descripción es la genérica de la tienda; el texto corto solo alimenta `og:description`. Cambiarlo requiere desarrollo de TI.

## Pendiente (orden)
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
`CLAUDE.md` (reglas) · `docs/01` (cifras) · `docs/02` (diagnóstico) · `docs/03` (pesos) · `docs/04` (plan) · `docs/05` (El Niño) · `docs/06` (faltante y preguntas) · `docs/07` (inventario de repos) · `grafo/ecosistema-seo.html` (grafo).
