const { chromium } = require('playwright'), path = require('path');
(async () => { const b = await chromium.launch(), g = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await g.goto('file://' + path.join(__dirname, 'historia.html')); await g.evaluate(() => document.fonts.ready); await g.waitForTimeout(400);
  await g.screenshot({ path: path.join(__dirname, 'historia-anuncio.png') }); await b.close(); })();
