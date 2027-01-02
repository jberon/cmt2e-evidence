/* Opens every kind of page at the width of a phone, a tablet and a laptop, and fails when one is empty, has an error or is wider than the screen, or when the arrow keys do not reach every mark of its charts. On the laptop it also follows every mark of a
   chart that leads somewhere, and every link to a part of a page, and fails when the page or the part is not there, or the list is empty. Run it before a version goes out.
   node tools/page/open_pages.js [every] [file]     every: each gene change and each person, in place of one in nine. file: another copy of docs/index.html. Needs Playwright. */
const { chromium } = require('playwright'), path = require('path');
const asked = process.argv.slice(2), every = asked.includes('every'), file = asked.find(a => a !== 'every') || path.join(__dirname, '../../docs/index.html');

/* Runs in the page: the addresses to open. */
function addresses(every) {
  const some = list => list.filter((_, i) => every || i % 9 === 0);
  return ['/', ...[...document.querySelectorAll('header a, #foot a')].map(a => a.getAttribute('href')).filter(to => to.startsWith('#/')).map(to => to.slice(1)), '/over-time', '/help-walking', '/explore?change=N98S&by=sign&as=shares', '/explore?change=N98S&change=E396K&by=sign&color=change&as=table', '/explore?sign=Hearing%20impairment&by=onset', '/tried?at=protect-the-nerve-fibers', '/baseline?at=measured-in-a-group-only', '/fit?change=N98S&measure=feet&from=5&to=17&walks=yes&clinvar=yes', '/fit?measure=ulnar-cmap&to=17', '/fit?change=T88P&measure=cmtns', '/fit?change=both-copies&measure=median-cmap', '/fit?measure=loss', '/fit?measure=fom', '/how-many', '/chart', '/chart?show=onset&by=protein_change&pick=N98S', '/chart?show=onset&by=protein_change&pick=N98S&against=E396K', '/chart?show=hearing_loss&by=sex&only=zygosity:heterozygous,onset_group:under%202&except=country:South%20Korea', '/chart?show=neuropathy_group&by=clinvar_class',
    '/check', '/check?quick=1', '/check?list=N98S', '/search?q=N98S', '/search?q=no%20tremor', '/search?q=zzz', '/people?q=hearing', '/compare?a=N98S&b=E396K', '/compare?a=N98S&b=P8R&c=E396K&d=T88P', '/search?q=Is%20hearing%20loss%20more%20common%20with%20N98S%3F', '/no-such-page', ...some(SEEN).map(c => '/change/' + encodeURIComponent(c.name)), ...some(COUNTED).map(p => '/person/' + p.id)];
}
/* Runs in the page: one address, and what is wrong with the page that comes. */
async function opened([address, wait]) {
  document.querySelector('main').replaceChildren(); location.hash = '#' + address; await new Promise(done => setTimeout(done, wait));
  const main = document.querySelector('main'), wrong = []; if (!main.querySelector('h1')?.textContent) wrong.push('no title'); if (main.textContent.length < 40) wrong.push('empty'); if (main.querySelector('p.wrong')) wrong.push('the address is not understood');
  if (document.documentElement.scrollWidth > innerWidth + 1) wrong.push('wider than the screen'); return wrong;
}
/* Runs in the page: where the marks of its charts lead, and its links to a part of a page. */
const leads = () => [...[...document.querySelectorAll('main [data-go]')].map(mark => target(mark.dataset.go)), ...[...document.querySelectorAll('main a[href^="#/"]')].map(a => a.getAttribute('href')).filter(to => /[?&]at=/.test(to))];
/* Runs in the page: whether the keyboard gets to each chart, and the arrow keys from its first mark to all the others. */
function unreached() {
  return [...document.querySelectorAll('main svg, main .sorted, main .kins')].filter(box => box.getClientRects().length && !box.closest('a, button') && box.querySelector(MARKS)).some(box => {
    const rows = rowsIn(box), seen = new Set(), next = [rows[0][0][0].el]; while (next.length) { const at = next.pop(); if (at && !seen.has(at)) { seen.add(at); next.push(...['ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown'].map(key => stepIn(rows, at, key))); } }
    return box.getAttribute('tabindex') !== '0' || seen.size < rows.flat(2).length;
  }) ? ['the keyboard does not reach every mark of a chart'] : [];
}
/* Runs in the page that such an address led to: what is missing. */
function missing(address) {
  const main = document.querySelector('main'), at = new URLSearchParams(address.split('?')[1]).get('at'), wrong = [];
  if (!address.startsWith('#/') || /^(That page does not exist|No such )/.test(main.querySelector('h1')?.textContent)) wrong.push('no such page');
  if (at && !document.getElementById(at)) wrong.push('no such part'); if (/^#\/(people|changes|groups|papers|models)\?(?!at=)/.test(address) && !main.querySelector('tbody tr')) wrong.push('an empty list'); return wrong;
}

(async () => {
  const browser = await chromium.launch(); let wrong = 0;
  await Promise.all([390, 760, 1280].map(async width => {
    const page = await browser.newPage({ viewport: { width, height: 844 } }), errors = []; let n = 0; page.on('pageerror', e => errors.push(e.message)); await page.route(/^https?:/, r => r.abort());
    await page.goto('file://' + path.resolve(file)); if (!await page.evaluate(() => document.querySelector('main h1'))) { wrong++; console.log(`${width} px, the first page: empty`, ...errors); }
    const lead = new Map();
    for (const address of new Set(await page.evaluate(addresses, every))) {
      errors.length = 0; n++; const found = [...await page.evaluate(opened, [address, 60]), ...await page.evaluate(unreached), ...errors]; if (found.length) { wrong++; console.log(`${width} px, ${address}: ${found.join(', ')}`); }
      if (width === 1280) for (const to of await page.evaluate(leads)) if (!lead.has(to)) lead.set(to, address);
    }
    for (const [to, from] of lead) { errors.length = 0; n++; const found = [...await page.evaluate(opened, [to.slice(1), 12]), ...await page.evaluate(missing, to), ...errors]; if (found.length) { wrong++; console.log(`${to}, which ${from} leads to: ${found.join(', ')}`); } }
    console.log(`${width} px: ${n} pages opened${lead.size ? `, ${lead.size} of them from charts and links to a part` : ''}`);
  }));
  await browser.close(); if (wrong) { console.log(`${wrong} are wrong`); process.exit(1); } console.log('all of them open');
})();
