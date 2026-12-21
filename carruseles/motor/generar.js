#!/usr/bin/env node
/*
 * Generador de carruseles para Instagram (1080 × 1350, formato 4:5).
 *
 * Uso:
 *   node carruseles/motor/generar.js carruseles/<carpeta>/carrusel.md
 *   node carruseles/motor/generar.js carruseles/<carpeta>/carrusel.md --revisar   (solo revisa, no genera)
 *
 * Lee un archivo .md con las láminas, revisa el gancho y el texto (checklist viral)
 * y exporta una imagen PNG por lámina en <carpeta>/salida/.
 */
const fs = require('fs');
const path = require('path');

const MOTOR = __dirname;
const ANCHO = 1080, ALTO = 1350;

// ---------- lectura del archivo .md ----------
function leer(archivo) {
  const crudo = fs.readFileSync(archivo, 'utf8').replace(/\r/g, '');
  let meta = {}, cuerpo = crudo;
  const fm = crudo.match(/^---\n([\s\S]*?)\n---\n?/);
  if (fm) { meta = campos(fm[1]); cuerpo = crudo.slice(fm[0].length); }
  const laminas = [];
  let copy = '';
  for (const bloque of cuerpo.split(/^===\s*/m).slice(1)) {
    const salto = bloque.indexOf('\n');
    const tipo = (salto < 0 ? bloque : bloque.slice(0, salto)).trim().toLowerCase();
    const resto = salto < 0 ? '' : bloque.slice(salto + 1);
    if (tipo === 'copy') { copy = resto.trim(); continue; }
    const l = campos(resto);
    l.tipo = tipo;
    laminas.push(l);
  }
  return { meta, laminas, copy };
}

// "clave: valor" por línea; las líneas "- algo" forman la lista "items";
// una línea sin clave se suma al campo anterior (párrafos largos).
function campos(texto) {
  const o = { items: [] };
  let ultima = null;
  for (const linea of texto.split('\n')) {
    if (!linea.trim() || linea.trim().startsWith('//')) continue;
    const item = linea.match(/^\s*-\s+(.*)$/);
    if (item) { o.items.push(item[1].trim()); ultima = null; continue; }
    const kv = linea.match(/^([a-záéíóúñ_]+):\s*(.*)$/i);
    if (kv) { ultima = kv[1].toLowerCase(); o[ultima] = kv[2].trim(); continue; }
    if (ultima) o[ultima] += '\n' + linea.trim();
  }
  return o;
}

// ---------- formato de texto ----------
// **negrita** → oro rosa · *cursiva* → serif cursiva · ==resaltado== → marcador lila · salto de línea → <br>
function fmt(t = '') {
  return String(t)
    .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
    .replace(/==(.+?)==/g, '<mark>$1</mark>')
    .replace(/\*\*(.+?)\*\*/g, '<b>$1</b>')
    .replace(/\*(.+?)\*/g, '<em>$1</em>')
    .replace(/\n/g, '<br>');
}
const sinFormato = t => String(t || '').replace(/[*=]/g, '');
const palabras = t => sinFormato(t).split(/\s+/).filter(Boolean).length;

// ---------- revisión (checklist viral, tono «sin miedo y con ciencia») ----------
const ALARMA = [
  'muerte', 'morir', 'mueres', 'muere', 'mata', 'matar', 'asesino', 'peligro', 'peligroso', 'letal',
  'fatal', 'urgente', 'alerta', 'terrible', 'grave', 'nunca más', 'cuidado', 'te puede dar',
  'súbita', 'súbito', 'miedo a', 'aterrador', 'secreto', 'te están ocultando', 'nadie te dice',
];
function revisar({ meta, laminas }) {
  const avisos = [], ok = [];
  const n = laminas.length;
  if (n < 5 || n > 10) avisos.push(`Tiene ${n} láminas: lo ideal son 6–10 (Instagram permite hasta 20, pero la retención cae).`);
  else ok.push(`${n} láminas (rango ideal 6–10).`);

  const portada = laminas[0];
  if (!portada || portada.tipo !== 'portada') avisos.push('La primera lámina debería ser de tipo «portada».');
  else {
    const p = palabras(portada.titulo);
    if (p > 9) avisos.push(`El gancho de la portada tiene ${p} palabras: intenta dejarlo en 9 o menos.`);
    else ok.push(`Gancho corto (${p} palabras).`);
    if (!/[¿?]|\d|tu |tus |te /i.test(sinFormato(portada.titulo + ' ' + (portada.subtitulo || ''))))
      avisos.push('El gancho no habla en segunda persona («tu», «te») ni plantea una pregunta o un número concreto: suelen retener más.');
    if (!portada.insignia) avisos.push('Añade «insignia:» en la portada (p. ej., «Desliza y te explico») para invitar a deslizar.');
  }

  if (laminas[1] && /^(cierre|portada)$/.test(laminas[1].tipo))
    avisos.push('La lámina 2 debe empezar a cumplir la promesa del gancho (es la que Instagram vuelve a mostrar a quien no deslizó).');

  laminas.forEach((l, i) => {
    const todo = [l.titulo, l.texto, l.subtitulo, l.mito, l.realidad, l.nota, ...(l.items || [])].join(' ');
    for (const w of ALARMA) {
      if (new RegExp(`(^|[^a-záéíóúñ])${w}([^a-záéíóúñ]|$)`, 'i').test(sinFormato(todo)))
        avisos.push(`Lámina ${i + 1}: la palabra «${w}» puede sonar alarmista. ¿Hay una forma más calmada de decirlo?`);
    }
    const p = palabras(todo);
    if (l.tipo !== 'portada' && p > 50) avisos.push(`Lámina ${i + 1}: ${p} palabras. En carrusel, más de ~45 se salta: divide o recorta.`);
  });

  const cierre = laminas[n - 1];
  if (!cierre || cierre.tipo !== 'cierre') avisos.push('La última lámina debería ser de tipo «cierre», con una acción clara.');
  else {
    if (!cierre.accion) avisos.push('El cierre no tiene «accion:». Pide UNA acción principal: guardar, enviar o comentar.');
    if (cierre.palabra) ok.push(`Llamado a comentar con palabra clave: «${cierre.palabra}».`);
    if (/envía|comparte|manda/i.test(cierre.accion || '')) ok.push('Pide envíos (la señal que más alcance da en Instagram).');
    else avisos.push('Considera pedir que lo envíen a alguien concreto («envíaselo a quien se toma la tensión»): los envíos son la señal que más alcance da.');
  }
  if (!meta.foto) avisos.push('No hay «foto:» en el encabezado: tu cara en la portada y en el cierre genera confianza y seguidores.');
  return { avisos, ok };
}

// ---------- plantillas de cada tipo de lámina ----------
const T = {
  portada: (l, m) => `
    ${l.sticker ? `<div class="sticker">${fmt(l.sticker)}</div>` : ''}
    <h1 class="gancho">${fmt(l.titulo)}</h1>
    ${l.subtitulo ? `<p class="sub">${fmt(l.subtitulo)}</p>` : ''}
    ${m.foto ? `<div class="foto-portada"><img src="${m.fotoUrl}"></div>` : ''}
    ${m.foto ? `<svg class="flecha" viewBox="0 0 240 150"><path d="M10 125 C 80 130, 150 110, 215 60" fill="none" stroke="#C2806F" stroke-width="5" stroke-dasharray="4 14" stroke-linecap="round"/><path d="M188 58 L220 55 L212 86" fill="none" stroke="#C2806F" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/></svg>` : ''}
    ${l.insignia ? `<div class="insignia">${fmt(l.insignia)}</div>` : ''}`,

  idea: l => `
    ${l.etiqueta ? `<div class="etiqueta">${fmt(l.etiqueta)}</div>` : ''}
    <h2>${fmt(l.titulo)}</h2>
    ${l.texto ? `<p class="texto">${fmt(l.texto)}</p>` : ''}
    ${l.nota ? `<div class="nota">${fmt(l.nota)}</div>` : ''}`,

  lista: l => `
    ${l.etiqueta ? `<div class="etiqueta">${fmt(l.etiqueta)}</div>` : ''}
    <h2>${fmt(l.titulo)}</h2>
    <ul class="lista ${l.estilo === 'numeros' ? 'num' : ''}">${l.items.map((it, i) =>
      `<li><span class="vineta">${l.estilo === 'numeros' ? i + 1 : '✓'}</span><span>${fmt(it)}</span></li>`).join('')}</ul>
    ${l.nota ? `<div class="nota">${fmt(l.nota)}</div>` : ''}`,

  comparar: l => {
    const col = (s, cls) => {
      const [cab, sub, txt] = (s || '').split('|').map(x => x.trim());
      return `<div class="col ${cls}"><div class="cab">${fmt(cab)}</div><div class="colsub">${fmt(sub || '')}</div><div class="coltxt">${fmt(txt || '')}</div></div>`;
    };
    return `
    ${l.etiqueta ? `<div class="etiqueta">${fmt(l.etiqueta)}</div>` : ''}
    <h2>${fmt(l.titulo)}</h2>
    <div class="comparar">${col(l.izq, 'a')}${col(l.der, 'b')}</div>
    ${l.nota ? `<div class="nota">${fmt(l.nota)}</div>` : ''}`;
  },

  dato: l => `
    ${l.etiqueta ? `<div class="etiqueta">${fmt(l.etiqueta)}</div>` : ''}
    <div class="numero">${fmt(l.numero)}</div>
    <h2 class="centro">${fmt(l.titulo)}</h2>
    ${l.texto ? `<p class="texto centro">${fmt(l.texto)}</p>` : ''}
    ${l.fuente ? `<div class="fuente">Fuente: ${fmt(l.fuente)}</div>` : ''}`,

  mito: l => `
    ${l.etiqueta ? `<div class="etiqueta">${fmt(l.etiqueta)}</div>` : ''}
    <div class="tarjeta mito"><div class="sello">Mito</div><p>${fmt(l.mito)}</p></div>
    <div class="tarjeta realidad"><div class="sello">Realidad</div><p>${fmt(l.realidad)}</p></div>
    ${l.nota ? `<div class="nota">${fmt(l.nota)}</div>` : ''}`,

  cierre: (l, m) => `
    ${m.foto ? `<div class="foto-cierre"><img src="${m.fotoUrl}"></div>` : ''}
    <h2 class="centro">${fmt(l.titulo)}</h2>
    ${l.texto ? `<p class="texto centro">${fmt(l.texto)}</p>` : ''}
    ${l.accion ? `<div class="acciones">${l.accion.split('|').map(a => `<div class="accion">${fmt(a.trim())}</div>`).join('')}</div>` : ''}
    ${l.palabra ? `<div class="palabra">Comenta <b>${fmt(l.palabra)}</b></div>` : ''}
    <div class="firma">${fmt(m.firma || 'Sin miedo y con ciencia')}</div>`,
};

function html({ meta, laminas }) {
  const css = fs.readFileSync(path.join(MOTOR, 'estilo.css'), 'utf8');
  const n = laminas.length;
  const cuerpo = laminas.map((l, i) => {
    const plantilla = T[l.tipo];
    if (!plantilla) throw new Error(`Lámina ${i + 1}: tipo «${l.tipo}» desconocido. Usa: ${Object.keys(T).join(', ')}.`);
    const ultima = i === n - 1;
    return `<section class="lamina t-${l.tipo}">
      <div class="deco d1"></div><div class="deco d2"></div>
      <header><span class="serie">${fmt(meta.serie || '')}</span><span class="pill">${i + 1}/${n}</span></header>
      <main>${plantilla(l, meta)}</main>
      <footer>
        <div class="progreso"><i style="width:${((i + 1) / n) * 100}%"></i></div>
        <div class="pie"><span>${fmt(meta.autora || 'DRA. JAHZEEL VALERO · CARDIÓLOGA')}</span>${ultima ? '' : '<span class="desliza">Desliza →</span>'}</div>
      </footer>
    </section>`;
  }).join('\n');
  return `<!DOCTYPE html><html lang="es"><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,600;0,700;1,600;1,700&family=Cinzel:wght@500;700&family=Poppins:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>${css}</style></head><body>${cuerpo}</body></html>`;
}

// ---------- programa ----------
async function main() {
  const args = process.argv.slice(2);
  const archivo = args.find(a => !a.startsWith('--'));
  if (!archivo) { console.log('Uso: node carruseles/motor/generar.js <carrusel.md> [--revisar]'); process.exit(1); }
  const carpeta = path.dirname(path.resolve(archivo));
  const datos = leer(archivo);
  if (datos.meta.foto) {
    const f = path.resolve(carpeta, datos.meta.foto);
    if (!fs.existsSync(f)) throw new Error(`No encuentro la foto: ${f}`);
    datos.meta.fotoUrl = 'file://' + f;
  }

  const { avisos, ok } = revisar(datos);
  console.log('\n✅ Bien:'); ok.forEach(o => console.log('   · ' + o));
  console.log(avisos.length ? '\n⚠️  Para revisar:' : '\n✨ Sin avisos.');
  avisos.forEach(a => console.log('   · ' + a));
  if (args.includes('--revisar')) return;

  const salida = path.join(carpeta, 'salida');
  fs.rmSync(salida, { recursive: true, force: true });
  fs.mkdirSync(salida, { recursive: true });
  const paginaHtml = path.join(salida, 'carrusel.html');
  fs.writeFileSync(paginaHtml, html(datos));
  if (datos.copy) fs.writeFileSync(path.join(salida, 'copy.txt'), datos.copy + '\n');

  const { chromium } = require('playwright');
  const navegador = await chromium.launch();
  const pagina = await navegador.newPage({ viewport: { width: ANCHO, height: ALTO }, deviceScaleFactor: 1 });
  await pagina.goto('file://' + paginaHtml, { waitUntil: 'networkidle' });
  await pagina.evaluate(() => document.fonts.ready);
  const secciones = await pagina.$$('section.lamina');
  for (let i = 0; i < secciones.length; i++) {
    const nombre = `lamina-${String(i + 1).padStart(2, '0')}.png`;
    await secciones[i].screenshot({ path: path.join(salida, nombre) });
  }
  // Hoja de contacto: todas las láminas en miniatura, para revisar el conjunto de un vistazo.
  const z = 0.3, col = Math.min(5, secciones.length), anchoHoja = Math.round(col * ANCHO * z + 20 * (col + 1));
  await pagina.addStyleTag({ content: `body{display:flex;flex-wrap:wrap;gap:20px;padding:20px;width:${anchoHoja}px;background:#E9DFE4} section.lamina{flex:none;zoom:${z}}` });
  await pagina.setViewportSize({ width: anchoHoja, height: 800 });
  const cuerpo = await pagina.$('body');
  await cuerpo.screenshot({ path: path.join(salida, 'vista-general.png'), scale: 'css' });
  await navegador.close();
  console.log(`\n🖼️  ${secciones.length} láminas en ${path.relative(process.cwd(), salida)}/`);
}

main().catch(e => { console.error('❌ ' + e.message); process.exit(1); });
