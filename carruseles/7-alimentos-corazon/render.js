// Toma la captura PNG 1080x1350 de cada lámina en html/.
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
(async () => {
  const dir = __dirname, b = await chromium.launch();
  const pg = await b.newPage({ viewport: { width: 1080, height: 1350 } });
  for (const f of fs.readdirSync(path.join(dir, 'html')).sort()) {
    await pg.goto('file://' + path.join(dir, 'html', f));
    await pg.evaluate(() => document.fonts.ready); await pg.waitForTimeout(700);
    const n = f.match(/\d+/)[0];
    await pg.screenshot({ path: path.join(dir, 'png', `Lamina ${n}.png`) });
  }
  await b.close();
})();
