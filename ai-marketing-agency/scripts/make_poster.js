// Renders docs/src/poster.html → docs/deliverables/12_Poster_A3.pdf and .png
const path = require('path');
const { chromium } = require('playwright');
(async () => {
  const root = path.resolve(__dirname, '..');
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1123, height: 1587 }, deviceScaleFactor: 2 });
  await p.goto('file://' + path.join(root, 'docs/src/poster.html'));
  await p.waitForLoadState('networkidle');
  await p.pdf({ path: path.join(root, 'docs/deliverables/12_Poster_A3.pdf'), format: 'A3', printBackground: true });
  await p.screenshot({ path: path.join(root, 'docs/deliverables/12_Poster_A3.png'), fullPage: false });
  await b.close();
})();
