/* Goes through the page that shows one person at a time (docs/review.html) as a visitor would: every list, every person, every answer, and the file at the end. It fails when a screen has an error, is empty or is
   wider than the display, or when an answer is lost or changed on its way. What the screens say, and the file, go to FOLDER, where compare_review.py compares them with the data.
   node tools/page/open_review.js FOLDER [file]     file: another copy of docs/review.html. Needs Playwright. */
const { chromium } = require('playwright'), fs = require('fs'), path = require('path');
const folder = process.argv[2], file = 'file://' + path.resolve(process.argv[3] || path.join(__dirname, '../../docs/review.html')); if (!folder) { console.log('Name a folder for what the screens say.'); process.exit(2); }
let wrong = 0; const must = (fine, ...words) => { if (!fine) { wrong++; console.log('WRONG:', ...words); } };

/* Runs in the page: one address, and what its screen says. */
async function seen(address) {
  location.hash = address; await new Promise(done => setTimeout(done, 0)); const main = document.querySelector('main'), words = x => x ? x.textContent.replace(/\s+/g, ' ').trim() : '';
  return { address, title: words(main.querySelector('h1')), wide: document.documentElement.scrollWidth > innerWidth + 1, early: [...main.querySelectorAll('[hidden]')].filter(x => getComputedStyle(x).display !== 'none').map(words), text: words(main).length, way: words(document.getElementById('way')), buttons: [...main.querySelectorAll('.which a')].map(a => [words(a), a.getAttribute('href')]),
    people: [...main.querySelectorAll('.all a')].map(a => a.getAttribute('href')), first: [...main.querySelectorAll('.who strong')].map(words), links: [...main.querySelectorAll('.who a')].map(a => a.href),
    lines: [...main.querySelectorAll('.checklist tbody tr')].map(tr => { const [th, says, ours] = tr.children, place = says.querySelector('a'), copy = says.cloneNode(true); copy.querySelectorAll('a').forEach(a => a.remove());
      return { n: +words(th).replace(/\D/g, ''), says: words(copy), marked: [...says.querySelectorAll('mark')].map(words), place: words(place), link: place ? place.href : '', ours: words(ours.querySelector('.ours')), why: words(ours.querySelector('.soft')) }; }) };
}

async function everyScreen(browser, width) {
  const page = await browser.newPage({ viewport: { width, height: 844 } }), errors = []; page.on('pageerror', e => errors.push(e.message)); await page.route(/^https?:/, r => r.abort()); await page.goto(file);
  const lists = await page.evaluate(() => ({ names: ['', FIRST, ALL, ...CHANGES.keys(), ...PAPERS.keys()].map(name => name && address({ name })), people: PEOPLE.map(p => address({ name: ALL }, p.id)) })), out = [];
  for (const at of [...lists.names, ...lists.names.filter(Boolean).flatMap(x => [x + '/people', x + '/end', x + '?only=judged', x + '/people?only=judged']), ...lists.people, ...(width > 900 ? lists.people.map(x => x + '?only=judged') : []), '#no-such-list', '#N98S/nobody', '#%E0%A4%A']) {
    errors.length = 0; const s = await page.evaluate(seen, at); out.push(s);
    must(!errors.length && s.title && s.text > 20 && !s.wide && !s.early.length, `${width} px, ${at}:`, ...errors, s.title ? '' : 'no title', s.wide ? 'wider than the display' : '', s.early.length ? `shows what it should hide: ${s.early}` : '');
    must(s.lines.every(l => l.n && l.says && l.ours && (l.link.startsWith('https://') ? l.place : /^This paper does not say so/.test(l.says))), `${width} px, ${at}: a line without words, without a place, or empty`);
  }
  await page.close(); return out;
}

/* One visit: marks lines in every way there is, takes some back, and hands the file in. */
async function visit(browser) {
  const context = await browser.newContext({ viewport: { width: 1280, height: 900 }, permissions: ['clipboard-read', 'clipboard-write'], acceptDownloads: true }), page = await context.newPage(), errors = []; context.setDefaultTimeout(5000); page.on('pageerror', e => errors.push(e.message)); await context.route(/^https?:/, r => r.abort());
  const button = words => page.locator('main button:visible, main .actions a:visible', { hasText: words }).first(), told = () => page.textContent('#way .soft'), at = () => page.evaluate(() => location.hash), pause = () => page.waitForTimeout(430);
  const answers = () => page.evaluate(() => given().map(x => [x.card, x.line.n, x.value, x.note, !!markedWith(x.kind)])), names = () => page.evaluate(() => shown(listOf('N98S')).map(p => [p.id, p.lines.length]));
  await page.goto(file); const people = await names(), [one, two, three] = people; await page.click('.which .main'); must(await at() === `#N98S/${one[0]}`, 'the first button leads to', await at()); must(await page.evaluate(() => document.activeElement.tagName) === 'H1', 'the name of the person does not have the focus');
  must(!await page.isVisible('main button:has-text("Take that back")'), 'there is something to take back before anything was answered');
  // by hand: right, wrong with words, can't tell, and one that is taken back
  await page.click('#line-1 .right'); await page.click('#line-2 .wrong'); await page.fill('#line-2 textarea', 'It says "4/5", not 5,5\nand more'); await page.click('#line-3 .unsure'); must(await page.getAttribute('#line-3 textarea', 'placeholder') === 'What is unclear?' && await page.getAttribute('#line-2 textarea', 'placeholder') === 'What should it say?', 'the box asks for something else'); await page.click('#line-4 .wrong'); await page.fill('#line-4 textarea', 'typed by mistake'); await page.click('#line-4 .right');
  await page.click('#line-5 .wrong'); await pause(); await page.waitForTimeout(150); await page.click('#line-5 .wrong'); must(/^4 of/.test(await told()), 'after four answers the bar says', await told()); must(!await page.isVisible('#line-1 textarea') && await page.isVisible('#line-2 textarea'), 'the box for words stands beside the wrong lines');
  // the rest with one button, a double click, and taking it back: what was answered by hand stays
  await button(/^The other/).dblclick(); must(await at() === `#N98S/${one[0]}`, 'a double click goes on to the next person'); must((await answers()).length === one[1], 'the button answers', (await answers()).length, 'of', one[1]);
  await page.click('#line-6 .unsure'); await button('Take that back').click(); must((await answers()).length === 5, 'after taking back', (await answers()).length, 'answers stay, and not 5'); await button(/^The other/).click(); await pause();
  await page.fill('.wide-field textarea', 'The paper also names a cousin'); await button('Next person').click(); must(await at() === `#N98S/${two[0]}`, 'the next person is', await at()); must(await page.evaluate(() => scrollY) === 0, 'the next person does not begin at the top');
  await button(/^All \d+ lines are right/).click(); await pause(); await button('Next person').click(); await button('Leave them open').click(); await page.goBack(); must(await at() === `#N98S/${three[0]}`, 'the way back leads to', await at()); await button('Back to the person before').click(); must(await at() === `#N98S/${two[0]}`, 'the person before is', await at());
  // another tab sees the same and can change it
  const other = await context.newPage(); await other.goto(file + `#N98S/${two[0]}`); must(await other.isChecked('#line-1 .right input'), 'a second tab does not show the answers'); await other.click('#line-1 .wrong'); await page.waitForTimeout(80); must(await page.isChecked('#line-1 .wrong input'), 'the first tab does not follow the second'); await other.close();
  // the whole address and the other screens
  await page.click('#way a:has-text("All people")'); must(/^Cakar|done/.test(await page.textContent('.all li:first-child')) && /done, 1 wrong, 2 unclear$/.test(await page.textContent('.all li:first-child')), 'the list of people says', await page.textContent('.all li:first-child'));
  await page.goto(file); await page.reload(); must(/^Go on with/.test(await page.textContent('.which .main')), 'the first screen does not offer to go on'); await page.click('.which .main'); must(await at() === `#N98S/${three[0]}`, 'going on leads to', await at());
  await page.click('#way a:has-text("Your answers")'); await page.fill('.wide-field textarea', 'a neurologist, for a test'); const [saved] = await Promise.all([page.waitForEvent('download'), button('Save my answers').click()]); await saved.saveAs(path.join(folder, 'cmt2e-my-answers.csv')); must(saved.suggestedFilename() === 'cmt2e-my-answers.csv', 'the file is called', saved.suggestedFilename());
  await button('Copy them for an email').click(); await page.waitForTimeout(60); fs.writeFileSync(path.join(folder, 'copied.txt'), await page.evaluate(() => navigator.clipboard.readText())); const all = await answers(), ends = await page.textContent('main .lead');
  must(all.filter(x => x[4]).length === one[1] - 5 + two[1] - 1 && ends.includes(`(${one[1] - 5 + two[1] - 1} of them with the button for the rest)`), 'the button for the rest gave', all.filter(x => x[4]).length, 'answers, and the last screen says', ends);
  must(await page.getAttribute('.off a', 'href') === `#N98S/${one[0]}`, 'the last screen leads to', await page.getAttribute('.off a', 'href'));
  must(all.length === one[1] + two[1] && ends.includes(`finished 2 of ${people.length} people`) && ends.includes('2 wrong, and 2 where you could not tell'), 'the last screen says', ends); fs.writeFileSync(path.join(folder, 'clicked.json'), JSON.stringify({ answers: all, missing: [[one[0], 'The paper also names a cousin']], who: 'a neurologist, for a test' }));
  // addresses that name somebody who is not there, and a list of a name that nobody would want to read
  for (const [to, says] of [['#N98S/nobody', /nobody called “nobody” in this list/], ['#N98S/PMC8830812-3', /is not in the list below. Open this person/], ['#PMC4994270/x', /nobody called “x”/], ['#' + 'x'.repeat(300), /no list for “x{40}…” here/]]) {
    await page.evaluate(x => { location.hash = x; }, to); await page.waitForTimeout(40); const note = (await page.textContent('main .note').catch(() => '')).replace(/\s+/g, ' '); must(says.test(note), to.slice(0, 30), 'says', note.slice(0, 120)); }
  await page.evaluate(() => { location.hash = '#N98S/end'; }); await page.waitForTimeout(40);
  // for the next person: it asks first
  await button('Start with an empty list').click(); await button('Keep them').click(); must((await answers()).length === all.length, 'keeping them loses answers'); await button('Start with an empty list').click(); await button('Delete them').click(); must(!(await answers()).length && await page.textContent('h1') === 'You have not answered anything yet', 'the list is not empty'); must(await page.evaluate(() => Object.values(localStorage).every(x => x === '{}' || !/[a-z]{3}/i.test(x.replace(/PMC\d+-\d+|N98S|everyone/g, '')))), 'something stays in the browser');
  must(!errors.length, 'errors during the visit:', ...errors); await context.close();

  // a browser that keeps nothing says so, works all the same, and asks before the page is closed
  const closed = await browser.newPage(); closed.on('pageerror', e => must(false, 'without storage:', e.message)); await closed.route(/^https?:/, r => r.abort()); await closed.addInitScript(() => { Storage.prototype.setItem = () => { throw new Error('full'); }; Storage.prototype.getItem = () => { throw new Error('closed'); }; });
  await closed.goto(file + `#N98S/${one[0]}`); await closed.click('#line-1 .right'); must(/does not keep/.test(await closed.textContent('.note:visible').catch(() => '')), 'a browser that keeps nothing does not say so'); await closed.click('#line-2 .wrong'); must(/^2 of/.test(await closed.textContent('#way .soft')), 'without storage the bar says', await closed.textContent('#way .soft'));
  let warned = false; closed.on('dialog', d => { warned = true; d.accept(); }); await closed.goto('about:blank').catch(() => {}); must(warned, 'it does not ask before the page is left'); await closed.close();
}

(async () => {
  fs.mkdirSync(folder, { recursive: true }); const browser = await chromium.launch(), [wide, narrow] = await Promise.all([everyScreen(browser, 1280), everyScreen(browser, 390), visit(browser)]);
  const on = new Map(wide.map(s => [s.address, JSON.stringify(s.lines)])); must(narrow.every(s => on.get(s.address) === JSON.stringify(s.lines)), 'a phone shows other lines than a computer'); fs.writeFileSync(path.join(folder, 'seen.json'), JSON.stringify(wide)); await browser.close();
  console.log(`${wide.length} screens on a computer, ${narrow.length} on a phone, and one visit from the first line to the file: ${wrong ? `${wrong} WRONG` : 'all as they should be'}`); process.exit(wrong ? 1 : 0);
})();
