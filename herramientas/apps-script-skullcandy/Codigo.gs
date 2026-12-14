/**
 * Skullcandy · Datos SEO (Apps Script)
 * ======================================================================
 * Proyecto SEPARADO del hub de Juntoz. Vive en la Google Sheet
 * «Skullcandy · Datos SEO» y baja, con el permiso de la cuenta que lo
 * autoriza (la de La Curacao / EFE):
 *   - Search Console: totales por día, búsquedas y páginas por mes
 *     (16 meses = incluye el año pasado), búsqueda × página de los últimos
 *     28 días y de los mismos 28 días del año pasado.
 *   - GA4: sesiones, interacción, compras e ingresos por canal y día;
 *     páginas de entrada orgánicas por mes; visitas desde asistentes de IA.
 *   - Indexación (semanal): estado en Google de cada URL del sitemap.
 * Cada corrida deja además un resumen en Drive (skullcandy_seo_datos.json)
 * que el agente lee con el conector de Google Drive de claude.ai.
 *
 * Solo lectura: no cambia nada en Search Console, GA4 ni en la web.
 *
 * Propiedades del script (Configuración del proyecto → Propiedades):
 *   GSC_SITE     https://skullcandy.com.pe/   (tal como aparece en Search Console)
 *   GA4_PROP     el número de la propiedad de GA4 (Administrar → Detalles de la propiedad)
 *   MARCA_REGEX  opcional, por defecto: skull|skul|scull
 *   CARPETA_ID   opcional: carpeta de Drive para el JSON (si falta, crea «Skullcandy SEO (agente)»)
 *
 * Instalación paso a paso: README.md de esta carpeta (versión simple: GUIA-FACIL.md).
 */

const TZ = 'America/Lima';
const P = PropertiesService.getScriptProperties();
const GSC_API = 'https://searchconsole.googleapis.com/webmasters/v3/sites/';
const INSPECT_API = 'https://searchconsole.googleapis.com/v1/urlInspection/index:inspect';
const ARCHIVO_JSON = 'skullcandy_seo_datos.json';
const IA_REGEX = 'chatgpt|openai|perplexity|gemini|bard|copilot|claude\\.ai|you\\.com';

/* ------------------------------------------------------------------ *
 * Menú y activadores
 * ------------------------------------------------------------------ */
function onOpen() {
  SpreadsheetApp.getUi().createMenu('SEO Skullcandy')
    .addItem('1 · Carga inicial (16 meses)', 'cargaInicial')
    .addItem('2 · Actualizar ahora', 'actualizar')
    .addItem('3 · Revisar indexación', 'indexacion')
    .addItem('4 · Instalar activadores', 'instalarActivadores')
    .addItem('Probar accesos', 'probarAccesos')
    .addToUi();
}

/** Diario 6-7 am (Lima): actualizar. Lunes 5-6 am: indexación. */
function instalarActivadores() {
  ScriptApp.getProjectTriggers().forEach(t => ScriptApp.deleteTrigger(t));
  ScriptApp.newTrigger('actualizar').timeBased().everyDays(1).atHour(6).inTimezone(TZ).create();
  ScriptApp.newTrigger('indexacion').timeBased().onWeekDay(ScriptApp.WeekDay.MONDAY).atHour(5).inTimezone(TZ).create();
  log('Activadores', 'Diario 6 am (actualizar) y lunes 5 am (indexación)');
}

/** Comprueba que la cuenta vea Search Console y GA4 antes de cargar. */
function probarAccesos() {
  const site = req('GSC_SITE'), prop = req('GA4_PROP');
  const hoy = fmt(new Date()), hace7 = fmt(dias(-7));
  const g = gscQuery({ startDate: hace7, endDate: hoy, dimensions: ['date'], rowLimit: 10 });
  const a = ga4({ desde: hace7, hasta: hoy, dims: ['date'], mets: ['sessions'] });
  const msg = `Search Console OK (${g.length} días con datos en ${site}). GA4 OK (${a.length} días, propiedad ${prop}).`;
  log('Accesos', msg);
  try { SpreadsheetApp.getUi().alert(msg); } catch (e) { }
}

/* ------------------------------------------------------------------ *
 * Corridas
 * ------------------------------------------------------------------ */
/** Una vez: trae los 16 meses de Search Console y lo que haya en GA4. */
function cargaInicial() {
  const meses = listaMeses(16);
  correr('GSC día', () => gscDia(meses[0].desde, fmt(dias(-1))));
  correr('GSC meses', () => meses.forEach(m => gscMes(m)));
  correr('GSC 28 días', gsc28);
  correr('GA4 canales', () => ga4Canales(meses[0].desde, fmt(dias(-1))));
  correr('GA4 páginas', () => meses.forEach(m => ga4PaginasMes(m)));
  correr('GA4 IA', () => ga4Ia(meses[0].desde, fmt(dias(-1))));
  correr('JSON', exportarJson);
}

/** Diario: refresca lo reciente (GSC demora ~3 días en cerrar los datos). */
function actualizar() {
  const meses = listaMeses(2);
  correr('GSC día', () => gscDia(fmt(dias(-12)), fmt(dias(-1))));
  correr('GSC meses', () => meses.forEach(m => gscMes(m)));
  correr('GSC 28 días', gsc28);
  correr('GA4 canales', () => ga4Canales(fmt(dias(-12)), fmt(dias(-1))));
  correr('GA4 páginas', () => meses.forEach(m => ga4PaginasMes(m)));
  correr('GA4 IA', () => ga4Ia(fmt(dias(-12)), fmt(dias(-1))));
  correr('JSON', exportarJson);
}

/* ------------------------------------------------------------------ *
 * Search Console
 * ------------------------------------------------------------------ */
function gscDia(desde, hasta) {
  const filas = gscQuery({ startDate: desde, endDate: hasta, dimensions: ['date'], rowLimit: 25000 })
    .map(r => [r.keys[0], r.clicks, r.impressions, r.ctr, r.position]);
  upsert('gsc_dia', ['fecha', 'clics', 'impresiones', 'ctr', 'posicion'], filas, f => f[0] >= desde && f[0] <= hasta);
}

function gscMes(m) {
  const marca = new RegExp(P.getProperty('MARCA_REGEX') || 'skull|skul|scull', 'i');
  const q = gscQuery({ startDate: m.desde, endDate: m.hasta, dimensions: ['query'], rowLimit: 25000 }, true)
    .map(r => [m.mes, r.keys[0], marca.test(r.keys[0]) ? 'marca' : 'sin marca', r.clicks, r.impressions, r.ctr, r.position]);
  upsert('gsc_consultas_mes', ['mes', 'busqueda', 'tipo', 'clics', 'impresiones', 'ctr', 'posicion'], q, f => f[0] === m.mes);
  const p = gscQuery({ startDate: m.desde, endDate: m.hasta, dimensions: ['page'], rowLimit: 25000 }, true)
    .map(r => [m.mes, r.keys[0], r.clicks, r.impressions, r.ctr, r.position]);
  upsert('gsc_paginas_mes', ['mes', 'pagina', 'clics', 'impresiones', 'ctr', 'posicion'], p, f => f[0] === m.mes);
}

/** Búsqueda × página: últimos 28 días cerrados y los mismos 28 días del año pasado. */
function gsc28() {
  const fin = dias(-3), ini = dias(-30);
  const finAP = new Date(fin), iniAP = new Date(ini);
  finAP.setFullYear(finAP.getFullYear() - 1); iniAP.setFullYear(iniAP.getFullYear() - 1);
  const head = ['periodo', 'desde', 'hasta', 'busqueda', 'pagina', 'clics', 'impresiones', 'ctr', 'posicion'];
  const filas = [];
  [['actual', ini, fin], ['anio_pasado', iniAP, finAP]].forEach(([per, a, b]) => {
    gscQuery({ startDate: fmt(a), endDate: fmt(b), dimensions: ['query', 'page'], rowLimit: 25000 }, true)
      .forEach(r => filas.push([per, fmt(a), fmt(b), r.keys[0], r.keys[1], r.clicks, r.impressions, r.ctr, r.position]));
  });
  reemplazar('gsc_busqueda_pagina_28d', head, filas);
}

/** Pide a Search Analytics, paginando de a 25 000 filas si hace falta. */
function gscQuery(body, paginar) {
  const url = GSC_API + encodeURIComponent(req('GSC_SITE')) + '/searchAnalytics/query';
  const todo = [];
  let start = 0;
  do {
    const b = Object.assign({ type: 'web', dataState: 'final', startRow: start }, body);
    const res = fetchJson(url, b);
    const rows = res.rows || [];
    rows.forEach(r => todo.push(r));
    if (!paginar || rows.length < (b.rowLimit || 1000)) break;
    start += rows.length;
  } while (start < 200000);
  return todo;
}

/* ------------------------------------------------------------------ *
 * GA4 (servicio avanzado Analytics Data)
 * ------------------------------------------------------------------ */
function ga4Canales(desde, hasta) {
  const filas = ga4({ desde, hasta, dims: ['date', 'sessionDefaultChannelGroup'],
    mets: ['sessions', 'engagedSessions', 'totalUsers', 'addToCarts', 'ecommercePurchases', 'purchaseRevenue'] })
    .map(r => [fechaGA(r[0]), r[1], +r[2], +r[3], +r[4], +r[5], +r[6], +r[7]]);
  upsert('ga4_canales_dia', ['fecha', 'canal', 'sesiones', 'sesiones_interaccion', 'usuarios', 'agregar_carrito', 'compras', 'ingresos'],
    filas, f => f[0] >= desde && f[0] <= hasta);
}

function ga4PaginasMes(m) {
  const filas = ga4({ desde: m.desde, hasta: m.hasta, dims: ['landingPage'],
    mets: ['sessions', 'engagedSessions', 'addToCarts', 'ecommercePurchases', 'purchaseRevenue'],
    filtro: filtroTexto('sessionDefaultChannelGroup', 'Organic Search', 'EXACT') })
    .map(r => [m.mes, r[0], +r[1], +r[2], +r[3], +r[4], +r[5]]);
  upsert('ga4_paginas_organicas_mes', ['mes', 'pagina_entrada', 'sesiones', 'sesiones_interaccion', 'agregar_carrito', 'compras', 'ingresos'],
    filas, f => f[0] === m.mes);
}

function ga4Ia(desde, hasta) {
  const filas = ga4({ desde, hasta, dims: ['date', 'sessionSource'],
    mets: ['sessions', 'engagedSessions', 'ecommercePurchases', 'purchaseRevenue'],
    filtro: filtroTexto('sessionSource', IA_REGEX, 'PARTIAL_REGEXP') })
    .map(r => [fechaGA(r[0]), r[1], +r[2], +r[3], +r[4], +r[5]]);
  upsert('ga4_visitas_ia_dia', ['fecha', 'fuente', 'sesiones', 'sesiones_interaccion', 'compras', 'ingresos'],
    filas, f => f[0] >= desde && f[0] <= hasta);
}

function ga4(o) {
  const prop = 'properties/' + req('GA4_PROP');
  const out = [];
  let offset = 0;
  while (true) {
    const pedido = AnalyticsData.newRunReportRequest();
    const rango = AnalyticsData.newDateRange(); rango.startDate = o.desde; rango.endDate = o.hasta;
    pedido.dateRanges = [rango];
    pedido.dimensions = o.dims.map(n => { const d = AnalyticsData.newDimension(); d.name = n; return d; });
    pedido.metrics = o.mets.map(n => { const m = AnalyticsData.newMetric(); m.name = n; return m; });
    if (o.filtro) pedido.dimensionFilter = o.filtro;
    pedido.limit = 100000; pedido.offset = offset;
    const rep = AnalyticsData.Properties.runReport(pedido, prop);
    const rows = rep.rows || [];
    rows.forEach(r => out.push(r.dimensionValues.map(v => v.value).concat(r.metricValues.map(v => v.value))));
    offset += rows.length;
    if (!rows.length || offset >= (rep.rowCount || 0)) break;
  }
  return out;
}

function filtroTexto(campo, valor, tipo) {
  const sf = AnalyticsData.newStringFilter(); sf.value = valor; sf.matchType = tipo; sf.caseSensitive = false;
  const f = AnalyticsData.newFilter(); f.fieldName = campo; f.stringFilter = sf;
  const e = AnalyticsData.newFilterExpression(); e.filter = f;
  return e;
}

/* ------------------------------------------------------------------ *
 * Indexación (URL Inspection API, cupo 2 000 por día)
 * ------------------------------------------------------------------ */
function indexacion() {
  correr('Indexación', () => {
    const site = req('GSC_SITE');
    const urls = urlsSitemap(site).slice(0, 500);
    const token = ScriptApp.getOAuthToken();
    const filas = [];
    for (let i = 0; i < urls.length; i += 20) {
      const lote = urls.slice(i, i + 20);
      const resp = UrlFetchApp.fetchAll(lote.map(u => ({
        url: INSPECT_API, method: 'post', contentType: 'application/json', muteHttpExceptions: true,
        headers: { Authorization: 'Bearer ' + token },
        payload: JSON.stringify({ inspectionUrl: u, siteUrl: site, languageCode: 'es' })
      })));
      resp.forEach((r, k) => {
        let x = {};
        try { x = JSON.parse(r.getContentText()); } catch (e) { }
        const s = (x.inspectionResult && x.inspectionResult.indexStatusResult) || {};
        filas.push([fmt(new Date()), lote[k], s.verdict || ('error ' + r.getResponseCode()), s.coverageState || '', s.indexingState || '',
          s.robotsTxtState || '', s.lastCrawlTime || '', s.googleCanonical || '', s.userCanonical || '']);
      });
      Utilities.sleep(2500); // cupo de la API: 600 inspecciones por minuto
    }
    reemplazar('indexacion', ['revisado', 'url', 'veredicto', 'estado', 'indexacion', 'robots', 'ultimo_rastreo', 'canonical_google', 'canonical_declarado'], filas);
  });
  correr('JSON', exportarJson);
}

/** URLs del sitemap declarado en robots.txt (sigue índices de sitemaps). */
function urlsSitemap(site) {
  const base = site.replace(/\/$/, '');
  const robots = UrlFetchApp.fetch(base + '/robots.txt', { muteHttpExceptions: true }).getContentText();
  const mapas = (robots.match(/Sitemap\s*:\s*(\S+)/gi) || []).map(l => l.replace(/Sitemap\s*:\s*/i, '').trim());
  const urls = [];
  const leer = (u, nivel) => {
    const x = UrlFetchApp.fetch(u, { muteHttpExceptions: true }).getContentText();
    const locs = (x.match(/<loc>([^<]+)<\/loc>/g) || []).map(l => l.replace(/<\/?loc>/g, '').trim());
    locs.forEach(l => { if (/\.xml$/i.test(l) && nivel < 2) leer(l, nivel + 1); else urls.push(l); });
  };
  (mapas.length ? mapas : [base + '/sitemap.xml']).forEach(m => leer(m, 0));
  return Array.from(new Set(urls));
}

/* ------------------------------------------------------------------ *
 * Resumen JSON para el agente (Drive)
 * ------------------------------------------------------------------ */
function exportarJson() {
  const tab = (n) => hojaObjetos(n);
  const top = (rows, key, n) => {
    const porMes = {};
    rows.forEach(r => (porMes[r.mes] = porMes[r.mes] || []).push(r));
    return Object.keys(porMes).sort().reduce((acc, m) => acc.concat(porMes[m].sort((a, b) => b[key] - a[key]).slice(0, n)), []);
  };
  const datos = {
    generado: new Date().toISOString(),
    sitio: req('GSC_SITE'),
    nota: 'Datos reales de Search Console y GA4. Solo lectura. Consultas por mes: top 500 por impresiones; el detalle completo está en la Sheet.',
    gsc: {
      dia: tab('gsc_dia'),
      consultas_mes: top(tab('gsc_consultas_mes'), 'impresiones', 500),
      paginas_mes: top(tab('gsc_paginas_mes'), 'impresiones', 300),
      busqueda_pagina_28d: tab('gsc_busqueda_pagina_28d').sort((a, b) => b.impresiones - a.impresiones).slice(0, 3000)
    },
    ga4: {
      canales_dia: tab('ga4_canales_dia'),
      paginas_organicas_mes: top(tab('ga4_paginas_organicas_mes'), 'sesiones', 300),
      visitas_ia_dia: tab('ga4_visitas_ia_dia')
    },
    indexacion: tab('indexacion')
  };
  const contenido = JSON.stringify(datos);
  const carpeta = carpetaJson();
  const archivos = carpeta.getFilesByName(ARCHIVO_JSON);
  if (archivos.hasNext()) archivos.next().setContent(contenido);
  else carpeta.createFile(ARCHIVO_JSON, contenido, MimeType.PLAIN_TEXT);
  log('JSON', `${ARCHIVO_JSON} actualizado (${Math.round(contenido.length / 1024)} KB)`);
}

function carpetaJson() {
  const id = P.getProperty('CARPETA_ID');
  if (id) return DriveApp.getFolderById(id);
  const it = DriveApp.getFoldersByName('Skullcandy SEO (agente)');
  const c = it.hasNext() ? it.next() : DriveApp.createFolder('Skullcandy SEO (agente)');
  P.setProperty('CARPETA_ID', c.getId());
  return c;
}

/* ------------------------------------------------------------------ *
 * Hojas
 * ------------------------------------------------------------------ */
function hoja(nombre, head) {
  const ss = SpreadsheetApp.getActive();
  let sh = ss.getSheetByName(nombre);
  if (!sh) { sh = ss.insertSheet(nombre); }
  if (head && sh.getLastRow() === 0) { sh.appendRow(head); sh.setFrozenRows(1); }
  return sh;
}

/** Borra las filas que cumplen `quitar` y agrega las nuevas (fechas y meses como texto). */
function upsert(nombre, head, nuevas, quitar) {
  const sh = hoja(nombre, head);
  const n = sh.getLastRow();
  const viejas = n > 1 ? sh.getRange(2, 1, n - 1, head.length).getValues()
    .map(f => { f[0] = f[0] instanceof Date ? (head[0] === 'mes' ? Utilities.formatDate(f[0], TZ, 'yyyy-MM') : fmt(f[0])) : String(f[0]); return f; }) : [];
  const quedan = viejas.filter(f => !quitar(f));
  const todas = quedan.concat(nuevas.map(f => f.map(v => v === undefined ? '' : v)));
  todas.sort((a, b) => String(a[0]).localeCompare(String(b[0])));
  if (n > 1) sh.getRange(2, 1, n - 1, head.length).clearContent();
  if (todas.length) {
    sh.getRange(2, 1, todas.length, 1).setNumberFormat('@');
    sh.getRange(2, 1, todas.length, head.length).setValues(todas);
  }
}

function reemplazar(nombre, head, filas) {
  const sh = hoja(nombre, head);
  sh.clearContents(); sh.appendRow(head); sh.setFrozenRows(1);
  if (filas.length) sh.getRange(2, 1, filas.length, head.length).setValues(filas);
}

function hojaObjetos(nombre) {
  const sh = SpreadsheetApp.getActive().getSheetByName(nombre);
  if (!sh || sh.getLastRow() < 2) return [];
  const v = sh.getDataRange().getValues();
  const head = v[0];
  return v.slice(1).map(f => head.reduce((o, h, i) => { o[h] = f[i] instanceof Date ? fmt(f[i]) : f[i]; return o; }, {}));
}

/* ------------------------------------------------------------------ *
 * Utilidades
 * ------------------------------------------------------------------ */
function fetchJson(url, body) {
  const r = UrlFetchApp.fetch(url, {
    method: 'post', contentType: 'application/json', muteHttpExceptions: true,
    headers: { Authorization: 'Bearer ' + ScriptApp.getOAuthToken() }, payload: JSON.stringify(body)
  });
  const code = r.getResponseCode(), txt = r.getContentText();
  if (code >= 300) throw new Error(`Search Console respondió ${code}: ${txt.slice(0, 300)}`);
  return JSON.parse(txt);
}

/** Meses calendario completos hacia atrás, incluido el actual (hasta ayer). */
function listaMeses(n) {
  const out = [], hoy = new Date();
  for (let k = n - 1; k >= 0; k--) {
    const ini = new Date(hoy.getFullYear(), hoy.getMonth() - k, 1);
    const fin = new Date(hoy.getFullYear(), hoy.getMonth() - k + 1, 0);
    const ayer = dias(-1);
    out.push({ mes: Utilities.formatDate(ini, TZ, 'yyyy-MM'), desde: fmt(ini), hasta: fmt(fin > ayer ? ayer : fin) });
  }
  return out.filter(m => m.desde <= m.hasta);
}

function correr(nombre, fn) {
  try { fn(); log(nombre, 'OK'); }
  catch (e) { log(nombre, 'ERROR: ' + (e && e.message ? e.message : e)); }
}

function log(fuente, msg) {
  const sh = hoja('log', ['fecha', 'paso', 'mensaje']);
  sh.appendRow([Utilities.formatDate(new Date(), TZ, 'yyyy-MM-dd HH:mm'), fuente, msg]);
  if (sh.getLastRow() > 600) sh.deleteRows(2, 100);
}

function req(k) {
  const v = P.getProperty(k);
  if (!v) throw new Error(`Falta ${k} en Propiedades del script`);
  return v.trim();
}
function dias(n) { return new Date(Date.now() + n * 864e5); }
function fmt(d) { return Utilities.formatDate(d, TZ, 'yyyy-MM-dd'); }
function fechaGA(s) { return s.slice(0, 4) + '-' + s.slice(4, 6) + '-' + s.slice(6, 8); }
