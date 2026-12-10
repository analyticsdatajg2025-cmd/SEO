# Estándar de imágenes IA · blogs Skullcandy

Decisión de Elias (2-dic-2026): las imágenes se generan con IA (Codex, suscripción ChatGPT), pero **si sale un producto, tiene que ser un producto real de skullcandy.com.pe y verse igual a su foto oficial**. Nada de audífonos genéricos.

## 1. Dos tipos de imagen, y solo dos
| Tipo | Cuándo | Regla |
|---|---|---|
| **Producto en escena** (por defecto) | El blog habla de productos (casi siempre) | Codex recibe la **foto oficial** del producto (banco de imágenes) y lo pone en la escena **idéntico**. |
| **Ambientación** | La sección no trata de un producto (p. ej., temporada, cuidado, regalo en general) | La escena **no tiene audífonos ni electrónicos**. Si hace falta un audífono, pasa a ser «producto en escena». |

## 2. El banco de imágenes oficiales
- Fuente: la **foto principal** de cada ficha de skullcandy.com.pe (fondo blanco, sin textos). Las otras fotos de la galería traen textos e infografías: no sirven de referencia.
- Dónde vive: colección `banco_imagenes` del panel (un documento por ficha: nombre, SKU, URL, precio publicado, disponibilidad, foto de referencia, galería, fecha de lectura) y la pestaña **Datos → Banco de imágenes**. Las fotos **no** se guardan en el repo.
- Cómo se arma: `python3 herramientas/banco_imagenes.py --descargar <carpeta>` (lee el sitemap y cada ficha). Se refresca **al empezar cada ciclo** (o al momento con `--solo <slug>`), porque el catálogo cambia.
- Cada color es una ficha con su SKU (Dime 3 Black ≠ Dime 3 Bone). Se usa **la variante exacta**, nunca «un Dime 3».
- **Packs** (p. ej., Smokin Buds + Lentes) no se usan como referencia: se piden los productos por separado.

## 3. Reglas para elegir el producto
1. El producto de la imagen debe estar **enlazado en el texto del blog** (si se usa otra variante de color, se enlaza esa también).
2. Preferir productos **con stock** (`disponibilidad: InStock`). Un producto agotado no va de protagonista.
3. Máximo **3 productos** por imagen; lo ideal es 1 protagonista.
4. El producto debe ser **coherente con el tema** del blog (inalámbricos → true wireless; deporte → Push/Sesh Active; gamer → PLYR, etc.).

## 4. Control antes de aprobar (lo hace el agente, siempre)
`codex_imagen.py` deja una **hoja de comparación** (foto oficial | imagen generada). El agente la mira y aprueba solo si se cumple todo:
- [ ] Mismo **modelo**: forma del estuche, de los audífonos o de la diadema; misma cantidad de piezas.
- [ ] Mismo **color** de la variante (una luz cálida puede entibiar el tono; un color distinto, no).
- [ ] **Logo de calavera** en el mismo lugar; ningún logo inventado ni deformado.
- [ ] Detalles: correas, luces, botones y bordes translúcidos donde corresponden.
- [ ] Ningún texto, letra, número, precio ni otra marca; ninguna persona reconocible.
- [ ] La escena tiene sentido para la búsqueda y la temporada.

Si falla: se regenera hasta **2 veces** ajustando el prompt. Si vuelve a fallar: se usa la **foto oficial** tal cual (o una composición: fondo IA + foto oficial recortada) y se anota en la bitácora.

En el panel, cada imagen se ve **al lado de su foto oficial** con el resultado del control, para que Kevin o Elias lo confirmen al revisar el blog.

## 5. Formato y SEO
- Encabezado: horizontal 16:9 (Codex entrega 1664×936). Imagen dentro del texto: 16:9 o 4:3.
- Web: **WebP**, menos de ~300 KB (las pruebas pesan ~120 KB).
- **Texto alternativo**: producto exacto + escena (p. ej., «Audífonos Skullcandy Dime 3 Bone en una caja de regalo de Navidad»).
- **Nombre de archivo** descriptivo para Magento: `skullcandy-<producto>-<escena>.webp`.
- Se guarda en `fases.guion.imagenes_ia[n]`: `tipo`, `producto` {nombre, sku, url, referencia, preview}, `prompt`, `alt`, `archivo_sugerido`, `preview`, `asset_id`, `generado_por`, `fecha`, `qa` {por, fecha, resultado}, `revision` (qué se comparó).

## 6. Escenas por temporada (punto de partida)
| Temporada | Escena base |
|---|---|
| Navidad | caja de regalo, luces cálidas desenfocadas, madera, pino |
| Cyber | escritorio moderno, luz fría, sensación de oferta sin textos ni carteles |
| Verano | playa o piscina, luz de mediodía; lentes de sol de la marca |
| Regreso a clases | mochila y cuaderno, escritorio de estudio |
| Deporte | gimnasio o pista para correr, manos sin rostro, gotas de sudor |
| Gamer | escritorio con luces RGB, consola o PC sin marcas visibles |

## 7. Lo que nunca se hace
- Audífonos genéricos o de otra marca.
- Inventar colores, modelos o accesorios que la ficha no tiene.
- Poner textos, precios, descuentos o sellos sobre la imagen (eso va en el HTML).
- Usar fotos de terceros o de bancos de imágenes externos.
