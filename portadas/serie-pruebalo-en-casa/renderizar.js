// Renderiza cada portada HTML de esta carpeta a PNG 1080x1920.
const { chromium } = require('playwright');
const fs = require('fs'); const path = require('path');
(async () => {
  const b = await chromium.launch();
  const pg = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  for (const f of fs.readdirSync(__dirname).filter(f => f.endsWith('.html'))) {
    await pg.goto('file://' + path.join(__dirname, f), { waitUntil: 'networkidle' });
    await pg.waitForTimeout(700);
    await pg.screenshot({ path: path.join(__dirname, 'portada-' + f.replace('.html', '.png')) });
    console.log('png', f);
  }
  await b.close();
})();
