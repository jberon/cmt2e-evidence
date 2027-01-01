/* Opens every kind of page at the width of a phone, a tablet and a laptop, and fails when one is empty, has an error or is wider than the screen. Run it before a version goes out.
   node tools/page/open_pages.js [every] [file]     every: each gene change and each person, in place of one in nine. file: another copy of docs/index.html. Needs Playwright. */
const { chromium } = require('playwright'), path = require('path');
const asked = process.argv.slice(2), every = asked.includes('every'), file = asked.find(a => a !== 'every') || path.join(__dirname, '../../docs/index.html');

/* Runs in the page: the addresses to open. */
function addresses(every) {
  const some = list => list.filter((_, i) => every || i % 9 === 0);
  return ['/', ...[...document.querySelectorAll('header a, #foot a')].map(a => a.getAttribute('href')).filter(to => to.startsWith('#/')).map(to => to.slice(1)), '/over-time', '/help-walking', '/how-many', '/chart', '/chart?show=onset&by=protein_change&pick=N98S', '/chart?show=onset&by=protein_change&pick=N98S&against=E396K', '/chart?show=hearing_loss&by=sex&only=zygosity:heterozygous,onset_group:under%202&except=country:South%20Korea', '/chart?show=neuropathy_group&by=clinvar_class',
    '/check', '/check?quick=1', '/check?list=N98S', '/search/N98S', '/search/no%20tremor', '/search/zzz', '/people?q=hearing', '/compare?a=N98S&b=E396K', '/compare?a=N98S&b=P8R&c=E396K&d=T88P', '/search/Is%20hearing%20loss%20more%20common%20with%20N98S%3F', '/no-such-page', ...some(SEEN).map(c => '/change/' + encodeURIComponent(c.name)), ...some(COUNTED).map(p => '/person/' + p.id)];
}
/* Runs in the page: one address, and what is wrong with the page that comes. */
async function opened(address) {
  document.querySelector('main').replaceChildren(); location.hash = '#' + address; await new Promise(done => setTimeout(done, 60));
  const main = document.querySelector('main'), wrong = []; if (!main.querySelector('h1')?.textContent) wrong.push('no title'); if (main.textContent.length < 40) wrong.push('empty');
  if (document.documentElement.scrollWidth > innerWidth + 1) wrong.push('wider than the screen'); return wrong;
}

(async () => {
  const browser = await chromium.launch(); let wrong = 0;
  await Promise.all([390, 760, 1280].map(async width => {
    const page = await browser.newPage({ viewport: { width, height: 844 } }), errors = []; let n = 0; page.on('pageerror', e => errors.push(e.message)); await page.route(/^https?:/, r => r.abort());
    await page.goto('file://' + path.resolve(file)); if (!await page.evaluate(() => document.querySelector('main h1'))) { wrong++; console.log(`${width} px, the first page: empty`, ...errors); }
    for (const address of new Set(await page.evaluate(addresses, every))) { errors.length = 0; n++; const found = [...await page.evaluate(opened, address), ...errors]; if (found.length) { wrong++; console.log(`${width} px, ${address}: ${found.join(', ')}`); } }
    console.log(`${width} px: ${n} pages opened`);
  }));
  await browser.close(); if (wrong) { console.log(`${wrong} are wrong`); process.exit(1); } console.log('all of them open');
})();
