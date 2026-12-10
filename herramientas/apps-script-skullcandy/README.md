# Skullcandy · Datos SEO (Apps Script)

Baja todos los días los datos reales de **Search Console** y **GA4** de skullcandy.com.pe a una Google Sheet, y deja un resumen (`skullcandy_seo_datos.json`) en Drive para que el agente lo lea. Solo lectura: no cambia nada en Google ni en la web. Proyecto **separado** del hub de Juntoz.

| Pestaña | Qué tiene |
|---|---|
| `gsc_dia` | Clics, impresiones, CTR y posición por día (16 meses) |
| `gsc_consultas_mes` | Cada búsqueda por mes, marcada *marca* / *sin marca* (16 meses: incluye el año pasado) |
| `gsc_paginas_mes` | Cada página por mes |
| `gsc_busqueda_pagina_28d` | Búsqueda × página, últimos 28 días y los mismos 28 días del año pasado |
| `ga4_canales_dia` | Sesiones, interacción, carrito, compras e ingresos por canal y día |
| `ga4_paginas_organicas_mes` | Páginas de entrada desde Google orgánico, por mes |
| `ga4_visitas_ia_dia` | Visitas desde ChatGPT, Perplexity, Gemini, Copilot, Claude |
| `indexacion` | Estado en Google de cada URL del sitemap (lunes) |
| `log` | Qué corrió y si hubo errores |

> Versión paso a paso para cualquiera: `GUIA-FACIL.md`.

## Instalar (una vez, ~15 minutos)

Hacerlo con la **cuenta de Google de La Curacao / EFE**, la que ve Search Console y GA4 de Skullcandy.

1. **Crear la Sheet**: en Drive, *Nuevo → Hojas de cálculo*. Nombre: `Skullcandy · Datos SEO`.
2. **Abrir el editor**: en la Sheet, *Extensiones → Apps Script*. Nombre del proyecto: `Skullcandy Datos SEO`.
3. **Pegar el código**: borrar lo que haya en `Código.gs` y pegar todo `Codigo.gs` de esta carpeta. Guardar.
4. **Manifiesto**: *Configuración del proyecto* (engranaje) → marcar *Mostrar el archivo de manifiesto "appsscript.json"*. Volver al editor, abrir `appsscript.json`, reemplazar todo por el de esta carpeta. Guardar. Esto activa el servicio de GA4 y los permisos.
5. **Propiedades del script**: *Configuración del proyecto → Propiedades del script → Agregar*:
   - `GSC_SITE` = `https://skullcandy.com.pe/` (exactamente como aparece la propiedad en Search Console, con la barra final)
   - `GA4_PROP` = el número de la propiedad de GA4 de Skullcandy
6. **Probar**: recargar la Sheet. Aparece el menú **SEO Skullcandy**. Elegir *Probar accesos*. Google pide permisos la primera vez: *Revisar permisos → elegir la cuenta → Avanzado → Ir a Skullcandy Datos SEO → Permitir*. Debe salir "Search Console OK… GA4 OK…".
7. **Carga inicial**: menú *1 · Carga inicial (16 meses)*. Tarda unos minutos. Revisar la pestaña `log`: todo en *OK*.
8. **Activadores**: menú *4 · Instalar activadores* (diario 6 am y lunes 5 am, hora de Lima).
9. **Indexación** (opcional la primera vez): menú *3 · Revisar indexación*.

Al terminar hay una carpeta **Skullcandy SEO (agente)** en el Drive de esa cuenta con `skullcandy_seo_datos.json`.

## Cómo lo lee el agente

El agente no tiene correo de Google: **compartirle la Sheet no basta**, no tiene con qué abrirla. Lo que hace de "dar acceso" es el **conector de Google Drive** de claude.ai:

1. Entrar a https://claude.ai/customize/connectors → **Google Drive** → **Conectar**.
2. Iniciar sesión con una cuenta que vea la carpeta *Skullcandy SEO (agente)*: la misma de LC/EFE, o la de Elias si se le comparte la carpeta.
3. Empezar una **sesión nueva** de Claude Code (los conectores se cargan al iniciar la sesión).

Con eso el agente lee el JSON y la Sheet cada vez que corre. No hay claves que guardar.

## Si algo falla

| Mensaje en `log` | Qué hacer |
|---|---|
| `Falta GSC_SITE` / `Falta GA4_PROP` | Paso 5 |
| `403 … API has not been used in project … or it is disabled` | Asignar al script un proyecto propio de Google Cloud con la API de Search Console y la de Analytics Data y la de Google Drive habilitadas: `GUIA-FACIL.md`, Parte 4b |
| `Permiso denegado al habilitar APIs: drive` | Habilitar **Google Drive API** en el proyecto de Google Cloud del script |
| `Search Console respondió 403` (otro mensaje) | La cuenta no tiene acceso a esa propiedad, o `GSC_SITE` no coincide exacto (con/sin `www`, barra final) |
| `Search Console respondió 400` | Revisar `GSC_SITE` |
| Error de GA4 `PERMISSION_DENIED` | La cuenta no ve esa propiedad de GA4, o el número está mal |
| `Exceeded maximum execution time` | Volver a correr *Carga inicial*: retoma y reemplaza lo que ya había |

Cambios de código: editar aquí (repo SEO), pegar de nuevo en el editor y correr *Actualizar ahora*. El ID de GA4 vive solo en Propiedades del script, nunca en este repo.
