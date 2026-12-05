// Renders index.html to a 16:9 PDF (and optional PNG previews) with headless Chromium.
// Usage: node build-pdf.js [out.pdf] [previewDir]
const { chromium } = require('playwright');
const path = require('path');

(async () => {
  const out = process.argv[2] || path.join(__dirname, 'Patagonia-CSR-Case-Study.pdf');
  const previewDir = process.argv[3];
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
  await page.goto('file://' + path.join(__dirname, 'index.html'));
  await page.waitForFunction(() => document.documentElement.dataset.ready === '1');
  await page.evaluate(() => document.fonts.ready);

  if (previewDir) {
    const slides = await page.$$('.slide');
    for (let i = 0; i < slides.length; i++) {
      await slides[i].screenshot({ path: path.join(previewDir, `slide-${String(i + 1).padStart(2, '0')}.png`) });
    }
  }

  await page.emulateMedia({ media: 'print' });
  await page.pdf({ path: out, width: '1920px', height: '1080px', printBackground: true, preferCSSPageSize: true });
  await browser.close();
  console.log('PDF written to', out);
})();
