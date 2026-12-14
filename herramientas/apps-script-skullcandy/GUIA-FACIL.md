# Guía fácil: bajar los datos de Skullcandy y subirlos al panel

Tiempo: ~20 minutos la primera vez; después, 2 minutos por semana.
Necesitas: Chrome, la **cuenta de Google de La Curacao / EFE** (la que entra a Search Console y GA4 de Skullcandy) y los dos archivos `Codigo.gs` y `appsscript.json` de esta carpeta.

## Parte 1 · Crear la hoja (una sola vez)
1. Entra a **drive.google.com**.
2. Mira la foto de perfil arriba a la derecha: tiene que ser la **cuenta de LC/EFE**. Si no, clic en la foto → elige esa cuenta.
3. Clic en **+ Nuevo** (arriba a la izquierda) → **Hojas de cálculo de Google** → **Hoja de cálculo en blanco**.
4. Arriba, donde dice *Hoja de cálculo sin título*, clic y escribe **Skullcandy · Datos SEO**. Enter.

## Parte 2 · Pegar el código (una sola vez)
5. En el menú de la hoja: **Extensiones → Apps Script**. Se abre otra pestaña.
6. Arriba a la izquierda dice *Proyecto sin título*: clic, escribe **Skullcandy Datos SEO** → **Cambiar nombre**.
7. Verás el archivo **Código.gs** con un texto corto (`function myFunction`). Clic dentro del texto, **Ctrl + A** y **Suprimir**: queda vacío.
8. Abre el archivo **Codigo.gs** que te pasé, copia todo (**Ctrl + A**, **Ctrl + C**) y pégalo en el editor (**Ctrl + V**).
9. Guarda: **Ctrl + S** (o el ícono del disquete).
10. En la barra izquierda, clic en el **engranaje** (*Configuración del proyecto*).
11. Marca la casilla **Mostrar el archivo de manifiesto "appsscript.json" en el editor**.
12. En la barra izquierda, clic en **< >** (*Editor*). Ahora aparece **appsscript.json** en la lista de archivos: ábrelo.
13. **Ctrl + A**, **Suprimir**, y pega todo el contenido del archivo **appsscript.json** que te pasé. **Ctrl + S**.

## Parte 3 · Poner los datos de la cuenta (una sola vez)
14. Abre **search.google.com/search-console** en otra pestaña. Arriba a la izquierda está el selector de propiedad: copia **exactamente** lo que dice para Skullcandy (por ejemplo `https://skullcandy.com.pe/`, con la barra final; fíjate si tiene `www` o no).
15. Vuelve a Apps Script → **engranaje** → baja hasta **Propiedades del script** → **Agregar propiedad del script**:
    - Propiedad: `GSC_SITE` · Valor: lo que copiaste en el paso 14.
16. **Agregar propiedad del script** otra vez:
    - Propiedad: `GA4_PROP` · Valor: el número de la propiedad de GA4 de Skullcandy (solo números).
17. Clic en **Guardar propiedades del script**.

## Parte 4 · Dar permisos y cargar los datos (una sola vez)
18. Vuelve a la pestaña de la **hoja** y recárgala (**F5**). Espera unos segundos: aparece un menú nuevo, **SEO Skullcandy**, a la derecha de *Ayuda*.
19. **SEO Skullcandy → Probar accesos**.
20. Sale *Se requiere autorización* → **Continuar** → elige la **cuenta de LC/EFE**.
21. Sale *Google no verificó esta app*. Es normal: el script es tuyo. Clic en **Configuración avanzada** → **Ir a Skullcandy Datos SEO (no seguro)** → **Permitir**.
22. Si no pasa nada, vuelve a hacer **SEO Skullcandy → Probar accesos**. Debe salir un mensaje: *Search Console OK (… días…) GA4 OK (… días…)*. Si sale error, mira la tabla del final.
23. **SEO Skullcandy → 1 · Carga inicial (16 meses)**. Arriba aparece *Ejecutando secuencia de comandos*. **No cierres la pestaña** hasta que desaparezca (2 a 6 minutos). Abajo van apareciendo pestañas nuevas (`gsc_dia`, `gsc_consultas_mes`…).
24. Abre la pestaña **log** (abajo): todas las líneas deben decir **OK**.
25. **SEO Skullcandy → 3 · Revisar indexación** (unos minutos más).
26. **SEO Skullcandy → 4 · Instalar activadores**. Desde ahora la hoja se actualiza sola cada día a las 6 am y la indexación cada lunes.

## Parte 4b · Solo si sale *API has not been used in project … or it is disabled*
El script usa un proyecto interno de Google que no tiene activada la API de Search Console. Se le asigna un proyecto propio (gratis, sin tarjeta):

A. Primero prueba lo rápido: abre el enlace que trae el mensaje de error (con la cuenta de LC/EFE) y clic en **Habilitar**. Si funciona, espera 2 minutos y vuelve a *Probar accesos*. Si dice que no tienes permiso, sigue con B.

B. **Crear el proyecto**
1. Entra a **console.cloud.google.com** con la cuenta de LC/EFE. Si es la primera vez, acepta los términos.
2. Arriba, junto al logo, clic en el selector de proyectos → **Proyecto nuevo** → nombre **skullcandy-seo** → **Crear**. Espera y selecciónalo.
3. Menú (☰) → **APIs y servicios → Biblioteca**. Busca **Google Search Console API** → **Habilitar**.
4. Vuelve a la Biblioteca y habilita también **Google Analytics Data API** y **Google Drive API** (esta última la usa el script para guardar el resumen en Drive).
5. Menú → **APIs y servicios → Pantalla de consentimiento de OAuth** (puede llamarse *Google Auth Platform*) → **Comenzar**:
   - Nombre de la app: **Skullcandy Datos SEO**. Correo de asistencia: la cuenta de LC/EFE.
   - Público: **Interno** si la cuenta es de un dominio de la empresa; **Externo** si es @gmail.com.
   - Correo de contacto: el mismo. Acepta y **Crear**.
   - Si elegiste **Externo**: en **Público → Usuarios de prueba → Add users**, agrega la cuenta de LC/EFE y guarda. Con eso ya funciona (en modo prueba Google pide volver a autorizar cada 7 días).
   - Para dejarlo permanente: **Información de la marca** → Página principal `https://skullcandy.com.pe/`, Política de Privacidad `https://skullcandy.com.pe/politica-privacidad`, Condiciones `https://skullcandy.com.pe/terminos-y-condiciones`, Dominios autorizados `skullcandy.com.pe` → **Guardar**. Luego **Público → Publicar app → Confirmar**. Sin logotipo (si se sube uno, Google exige verificación). Si Google rechaza el dominio, quedarse en prueba y hacer *Probar accesos* cada semana antes de descargar.
6. Menú → **Descripción general** (o *Panel* / *Inicio*): copia el **Número del proyecto** (solo números).

C. **Conectar el script a ese proyecto**
7. En Apps Script → **engranaje** → sección **Proyecto de Google Cloud Platform (GCP)** → **Cambiar proyecto** → pega el número → **Establecer proyecto**.
8. Vuelve a la hoja → **SEO Skullcandy → Probar accesos** → acepta los permisos otra vez (sale el mismo aviso de "app no verificada": **Configuración avanzada → Ir a… → Permitir**).
9. Si sale *Search Console OK… GA4 OK…*, sigue con el paso 23.

## Parte 5 · Descargar y subir al panel (cada semana)
27. En la hoja: **Archivo → Descargar → Microsoft Excel (.xlsx)**. Se guarda en tu carpeta **Descargas** como *Skullcandy · Datos SEO.xlsx*.
28. Abre el panel: https://claude.ai/artifact/Aq9rmVL6sMC4iNPuRScyTw
29. Clic en la pestaña **Datos**.
30. Arrastra el Excel al recuadro **Subir datos** (o clic en **Elegir archivo** → *Descargas* → el Excel → **Abrir**).
31. Espera: el recuadro va diciendo *Guardando…*. Al final sale **Datos cargados: X búsquedas, Y días**.
32. Revisa **Datos**, **Radar** (campo de batalla) y **Medición**.

Atajo: en vez de los pasos 28-31, puedes adjuntar el Excel en el chat con Claude y él lo carga.

## Si algo sale mal
| Lo que ves | Qué hacer |
|---|---|
| No aparece el menú *SEO Skullcandy* | Recarga la hoja (F5) y espera 10 segundos. Revisa que guardaste el código (paso 9). |
| `Falta GSC_SITE` o `Falta GA4_PROP` | Repite los pasos 15-17. |
| `Search Console respondió 403` … *API has not been used in project … or it is disabled* | El proyecto interno del script no tiene activada la API. Sigue la **Parte 4b** (proyecto propio de Google Cloud). |
| `Search Console respondió 403` (otro mensaje) | La cuenta no ve esa propiedad, o `GSC_SITE` no es idéntico (con/sin `www`, barra final). Repite el paso 14. |
| `Search Console respondió 400` | Revisa `GSC_SITE`: debe empezar con `https://`. |
| Error de GA4 `PERMISSION_DENIED` | La cuenta no ve esa propiedad de GA4, o el número está mal. |
| *Search Console OK (0 días…)* | La propiedad existe pero no coincide: revisa `www` en el paso 14. |
| `Permiso denegado al habilitar APIs: drive` | En el proyecto de Google Cloud: **APIs y servicios → Biblioteca → Google Drive API → Habilitar**. Esperar 2 minutos y volver a correr. |
| `Exceeded maximum execution time` en *log* | Vuelve a correr **1 · Carga inicial**: retoma sin duplicar. |
| El panel dice *El archivo no tiene las pestañas del Apps Script* | Subiste otro archivo, o la carga inicial no terminó. Revisa la pestaña *log* y vuelve a descargar. |
