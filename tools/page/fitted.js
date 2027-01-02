/* What the page How many people on record would fit a study? (#/fit) works out for many choices made at random. For tools/compare_fit.py.
   node tools/page/fitted.js folder [views] [seed]     Needs Playwright. Writes one line of JSON for each view. PAGE names another index.html. */
const { chromium } = require('playwright'), fs = require('fs'), path = require('path');
const [folder, views = '3000', seed = '1'] = process.argv.slice(2), page_ = process.env.PAGE || path.resolve(__dirname, '../../docs/index.html');

/* Runs in the page. */
function every([views, seed]) {
  let s = seed; const rnd = () => { s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }, one = list => list[Math.floor(rnd() * list.length)], out = [];
  const changes = [...new Set(fit.PEOPLE.map(w => w.change))].filter(c => D.changes[c]), most = ['N98S', 'E396K', 'T88P', 'I384F', 'P440L', 'one-copy', 'both-copies'], measures = [...fit.MEASURES.keys()];
  for (let n = 0; n < views; n++) {
    const from = rnd() < .35 ? Math.floor(rnd() * 60) : null, chosen = { change: rnd() < .4 ? '' : one(rnd() < .6 ? most : changes), measure: one(measures), from, to: rnd() < .35 ? (from ?? 0) + Math.floor(rnd() * 40) : null, walks: one(['', '', '', 'yes', 'alone']), clinvar: rnd() < .2 };
    const address = fit.address(chosen), { state, strange } = fit.read(new URLSearchParams(address.split('?')[1])); if (strange.length || fit.address(state) !== address) throw Error(`the address ${address} does not come back as it was`);
    const a = fit.counted(state), ids = some => some.map(x => (x.w || x).id).sort(), rest = a.have.filter(x => x.w.paper !== a.papers[0]?.[0]), [kind, head, words] = fit.judged(a), text = words.map(w => w.textContent ?? w).join('');
    out.push({ address, steps: a.steps.map(({ c, n, out, silent }) => [c.key, n, out, silent]), fitting: ids(a.fitting), maybe: ids(a.maybe), values: a.have.map(({ w, v }) => [w.id, v.age, v.number]).sort((p, q) => p[0] < q[0] ? -1 : 1), perhaps: ids(a.perhaps), families: a.families, papers: a.papers.map(([id, some]) => [id, some.length]),
      middle: a.middle, range: a.range, again: ids(a.again), without_most: [rest.length, new Set(rest.map(x => x.w.family)).size], published: a.measure.visits.size, kind, head, text, found: a.have.length ? fit.found(a) : '', steps_named: a.measure.steps });
  }
  return out;
}

(async () => {
  const browser = await chromium.launch(), page = await browser.newPage(); await page.route(/^https?:/, r => r.abort()); page.on('pageerror', e => { throw e; }); await page.goto('file://' + page_);
  const all = await page.evaluate(every, [Number(views), Number(seed)]); await browser.close(); fs.mkdirSync(folder, { recursive: true }); fs.writeFileSync(path.join(folder, 'fitted.jsonl'), all.map(x => JSON.stringify(x)).join('\n') + '\n'); console.log(`${all.length} views`);
})();
