// Draws docs/preview.png, the picture shown when somebody shares the link.
// Needs Node with Playwright. Run it by hand after the main chart has changed: node tools/page/preview.js
const { chromium } = require('playwright'), path = require('path'), { pathToFileURL } = require('url');
(async () => {
  const docs = path.join(__dirname, '..', '..', 'docs');
  const browser = await chromium.launch(), page = await browser.newPage({ viewport: { width: 1200, height: 630 } });
  await page.goto(pathToFileURL(path.join(docs, 'index.html')).href);
  await page.evaluate(() => {
    const chart = document.querySelector('main figure svg');
    document.body.innerHTML = '<div class="shared"><h1>CMT2E evidence</h1><p>Published people with NEFL changes, in one place: what was found, what was measured, and the paper behind every value</p></div>';
    document.querySelector('.shared').append(chart);
    document.head.insertAdjacentHTML('beforeend', `<style>
      body { margin: 0; background: #fff; overflow: hidden; }
      .shared { width: 1200px; height: 630px; box-sizing: border-box; padding: 32px 56px 0; border-top: 14px solid #1d5fb4; }
      .shared h1 { font-size: 68px; line-height: 1; margin: 0 0 14px; letter-spacing: -.02em; }
      .shared p { font-size: 28px; line-height: 1.26; margin: 0 0 12px; max-width: 950px; color: #3f4d59; }
      .shared svg { width: 1088px; height: auto; display: block; }
    </style>`);
  });
  await page.evaluate(() => document.fonts.ready);
  await page.screenshot({ path: path.join(docs, 'preview.png') });
  await browser.close();
})();
