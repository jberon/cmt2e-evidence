// Draws docs/preview.png, the picture shown when somebody shares the link. It holds no numbers, so new data does not make it old.
// Needs Node with Playwright. Run it by hand after the start page has changed: node tools/page/preview.js
const { chromium } = require('playwright'), path = require('path'), { pathToFileURL } = require('url');
(async () => {
  const docs = path.join(__dirname, '..', '..', 'docs');
  const browser = await chromium.launch(), page = await browser.newPage({ viewport: { width: 1200, height: 630 } });
  await page.goto(pathToFileURL(path.join(docs, 'index.html')).href);
  await page.evaluate(async () => {
    const words = document.querySelector('h1').textContent;
    document.body.innerHTML = '<div class="shared"><div><b>CMT2E evidence</b><h1></h1><p>For researchers and doctors</p></div><img src="video/first-picture.jpg" alt=""></div>';
    document.querySelector('h1').textContent = words;
    document.head.insertAdjacentHTML('beforeend', `<style>
      body { margin: 0; overflow: hidden; }
      .shared { width: 1200px; height: 630px; box-sizing: border-box; padding: 0 0 0 64px; background: #1d5fb4; color: #fff; display: flex; align-items: center; justify-content: space-between; }
      .shared div { width: 740px; }
      .shared b { font-size: 30px; }
      .shared h1 { font-size: 69px; line-height: 1.06; margin: 22px 0 26px; letter-spacing: -.022em; max-width: none; }
      .shared p { font-size: 30px; margin: 0; }
      .shared img { width: 330px; height: 630px; object-fit: cover; object-position: 78% 50%; }
    </style>`);
    await document.fonts.ready; await document.querySelector('img').decode();
  });
  await page.screenshot({ path: path.join(docs, 'preview.png') });
  await browser.close();
})();
