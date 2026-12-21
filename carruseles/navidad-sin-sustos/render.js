// Exporta las 10 láminas a laminas/01.png … 10.png (1080x1350)
const { chromium } = require('playwright'), path = require('path');
(async () => {
  const b = await chromium.launch(), g = await b.newPage({ viewport: { width: 1080, height: 1350 } });
  await g.goto('file://' + path.join(__dirname, 'carrusel.html'));
  await g.evaluate(() => document.fonts.ready); await g.waitForTimeout(500);
  console.log('desbordes:', await g.evaluate(() => [...document.querySelectorAll('.cont')].map((c, i) => [i + 2, c.scrollHeight - c.clientHeight, c.scrollWidth - c.clientWidth]).filter(a => a[1] > 0 || a[2] > 0)));
  let i = 1; for (const s of await g.$$('.s')) await s.screenshot({ path: path.join(__dirname, 'laminas', String(i++).padStart(2, '0') + '.png') });
  await b.close();
})();
