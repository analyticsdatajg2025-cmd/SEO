# 11 · Arquitectura en Cloudflare, costo de la IA y escalado a La Curacao y EFE

Última revisión: **1 dic 2026**. Estado: **propuesta** (Elias: "se subirá a Cloudflare, todavía no"). Etiquetas: `ESTIMACIÓN` (con supuesto al lado), `HIPÓTESIS`, `SIN DATO`.

## 1. Cuánto cuesta la IA

**Hoy (piloto en claude.ai)**: el panel y el agente corren con la cuenta de Claude de quien los usa (plan de suscripción). No hay factura por token aparte. El chat del editor usa la cuenta de quien lo abre y pide permiso la primera vez. No hay forma de ver aquí el consumo exacto por blog.

**En Cloudflare (con la API de Claude, pago por uso)**. Precios de la API de Anthropic, tabla de nov-2026: Claude Sonnet 5.5 USD 2 por millón de tokens de entrada y USD 10 de salida; Claude Opus 5.5 USD 4 / USD 20.

| Tarea | Tokens por vez (`ESTIMACIÓN`) | Sonnet 5.5 | Opus 5.5 |
|---|---|---|---|
| Blog nuevo: reglas + búsquedas + fichas (~15 K entrada) y borrador con FAQ y fuentes (~4.5 K salida), incluida una pasada de verificación | ~15 K / ~4.5 K | ~USD 0.08 | ~USD 0.15 |
| Ajuste de título y meta | ~5 K / ~1 K | ~USD 0.02 | ~USD 0.04 |
| Análisis semanal (600 búsquedas × 2 periodos, territorios, oportunidades) | ~25 K / ~2 K | ~USD 0.07 | ~USD 0.14 |
| Un pedido en el chat del editor | ~12 K / ~3 K | ~USD 0.05 | ~USD 0.11 |

**Skullcandy al mes** (supuesto: 4 blogs y 6 ajustes por semana, 1 análisis semanal, ~20 pedidos de chat por semana): **~USD 5-10/mes con Sonnet 5.5 y ~USD 10-20/mes con Opus 5.5** (`ESTIMACIÓN`). La caché de prompts (reglas y datos que se repiten) baja el costo de entrada de lo repetido; el número real se mide.

**La Curacao y EFE** (~99 K URLs cada una, catálogo de ~17 K SKU): más tareas y más datos por análisis. `ESTIMACIÓN` gruesa: 5-10 veces Skullcandy, **~USD 50-150/mes por tienda**, a confirmar midiendo.

**Cómo se mide de verdad**: cada respuesta de la API trae los tokens usados (`usage`). El servidor los guarda por tienda y por tarea, y el panel muestra **costo por blog** y **costo del mes** en Medición. Con un tope de gasto por tienda (ver §2).

## 2. Cómo quedaría en Cloudflare

**La IA no se carga en la web.** El navegador nunca tiene la clave de la IA ni de Magento. La web habla con un servidor propio (Worker) y ese servidor habla con Claude, Google y Magento.

```
Navegador (panel)  ──►  Cloudflare Access (login con Google del equipo)
        │
        ▼
Cloudflare Pages (el panel, mismo HTML de hoy)
        │  /api/...
        ▼
Worker (API)  ──►  D1 (base de datos: tiendas, tareas, oportunidades, métricas, costos)
   │   │   │       R2 (fotos, exportes)
   │   │   └──►  AI Gateway ──► API de Claude   (registro de costo, caché, tope por tienda)
   │   └──────►  Google Search Console API y GA4 Data API (cuenta de servicio)
   └──────────►  Magento REST (token por tienda, solo lo aprobado, solo su store view)

Cron Triggers (diario y lunes) ──► Workflow del agente:
   leer datos → detectar oportunidades → generar borradores → verificar (cero invención) → guardar en D1
```

| Pieza | Para qué | Reemplaza a |
|---|---|---|
| **Pages** | Publicar el panel | El artifact de claude.ai |
| **Access** | Que solo entre el equipo, con su cuenta de Google | Compartir el artifact |
| **Workers** | API del panel; llamadas a Claude, Google y Magento con las claves guardadas como secretos | Las llamadas que hoy hace la sesión de Claude |
| **D1** | Base de datos con `tienda_id` en cada registro | La base del artifact (mismo modelo de datos: borradores, radar, territorios, métricas, config) |
| **R2** | Fotos y archivos | Los assets del artifact |
| **Cron Triggers + Workflows** | Correr el ciclo solo (datos cada día, agente cada lunes), paso a paso y con reintentos | Apps Script + la sesión manual |
| **AI Gateway** | Ver cuánto gasta cada tienda, cachear respuestas, poner topes | — |
| **Cuenta de servicio de Google** | Leer Search Console y GA4 sin la cuenta de nadie | El Apps Script con la cuenta de LC/EFE |

Costo de Cloudflare: el plan pagado de Workers (desde ~USD 5/mes) cubre este volumen. `ESTIMACIÓN`: confirmar con la página de precios al momento de contratar.

### 2b. El agente de blogs por fases en Cloudflare
El mismo flujo del panel (`docs/10 §17`), pero corriendo en un **Workflow** de Cloudflare: cada fase es un paso con reintentos y su resultado queda en D1. Datos → Guion → (espera la aprobación del humano en el panel) → Redacción → Afinación SEO → Imágenes → Revisión humana. El catálogo se refresca leyendo las fichas del sitio en cada ciclo.

**Imágenes con IA**: Claude no genera imágenes. En el paso «Imágenes» el Worker manda el prompt del guion a un modelo de imágenes y guarda el resultado en R2; el humano lo ve en el panel y, al aprobar, el Worker lo sube a la biblioteca de medios de Magento. Opciones: modelos de texto a imagen de **Workers AI** (dentro de Cloudflare, más simple) o un proveedor externo por API elegido por Marketing (calidad y licencia de uso comercial a revisar). Reglas fijas en el prompt: sin logotipos, sin texto, sin marcas, sin productos de marca ni personas reconocibles; solo ambientación. Costo por imagen: `SIN DATO` (depende del proveedor; confirmar en su página de precios).

**Workers AI** (modelos abiertos que corren en Cloudflare) sirve para tareas simples y baratas, como clasificar búsquedas en marca o sin marca. Para escribir blogs en español con cero invención conviene Claude.

Alternativa para el ciclo del agente: **Claude Managed Agents** (Anthropic aloja el agente y lo corre con horario). En ese caso Cloudflare solo guarda el panel y los datos.

## 3. Escalar a La Curacao y EFE
- **Una sola base de código, varias tiendas.** Cada registro lleva `tienda_id`. Una tabla `tiendas` guarda lo propio de cada una: propiedad de Search Console, propiedad de GA4, código de store view de Magento, palabras de marca (para separar marca de genérico), márgenes, tono y reglas.
- **Selector de tienda** arriba del panel; cada equipo ve la suya; Elias ve todas.
- **Topes de gasto y ritmo por tienda** (AI Gateway + configuración): Skullcandy 3-4 blogs por semana; La Curacao y EFE según capacidad de revisión.
- **Lo que cambia en tiendas grandes**: el análisis trabaja por categoría (no por las 99 K URLs a la vez); el sitemap e indexación se revisan por muestras y por grupos de URL; la limpieza técnica (sitemap con productos sin stock, canonical) pesa más que en Skullcandy.
- **Magento compartido**: cada tienda escribe solo en su store view; nada global.

## 4. Camino propuesto
1. **Ahora**: piloto en el panel de claude.ai con Skullcandy (datos reales, tareas, blogs, chat). Medir 6-8 semanas.
2. **Si funciona**: pasar a Cloudflare con el mismo modelo de datos (se exporta la base del artifact a D1). Cuenta de servicio de Google, API de Claude con AI Gateway, token de Magento.
3. **Después**: sumar La Curacao y EFE como nuevas filas en `tiendas`.

Pendiente para decidir antes del paso 2: quién paga la API de Claude y con qué tope mensual; cuenta de Cloudflare de la empresa; si TI permite la cuenta de servicio en Search Console y GA4 y el token de Magento.
