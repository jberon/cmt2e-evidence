/* What the page Explore the people (#/explore) shows for many choices made at random, as the page works it out. For tools/compare_explorer.py.
   node tools/page/explored.js folder [views] [seed]     Needs Playwright. Writes groups.json, and one line of JSON for each view and for each comparison. */
const { chromium } = require('playwright'), fs = require('fs'), path = require('path');
const [folder, views = '2000', seed = '1'] = process.argv.slice(2), PARTS = 4;

/* Runs in the page. */
function every([part, views, seed]) {
  let s = seed * 1000 + part; const rnd = () => { s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }, one = list => list[Math.floor(rnd() * list.length)];
  const { ways, order, colored } = explorer, ids = D.explore.ids, signs = ways.get('sign').states.map(x => x[0]), idsOf = some => [...some].map(i => ids[i]).sort();
  const groups = part ? null : Object.fromEntries(order.map(key => { const w = ways.get(key); return [key, { states: w.states.map(x => x[0]), holds: w.holds.map(idsOf), ...(w.lacks ? { lacks: w.lacks.map(idsOf) } : {}) }]; })), seen = [], beside = [];
  for (let n = 0; n < views; n++) {
    let steps = [], people = ids.map((_, i) => i);
    for (let k = one([0, 1, 1, 2, 2, 2, 3, 3, 4]); k > 0; k--) {
      const key = one(order), w = ways.get(key), not = !w.open && rnd() < .25, some = w.states.map((_, j) => j).filter(j => people.some(i => (not && w.lacks ? w.lacks : w.holds)[j].has(i))); if (!some.length) continue;
      for (let times = w.both ? 1 : one([1, 1, 1, 2, 3]); times > 0; times--) {
        const j = rnd() < .9 ? one(some) : Math.floor(rnd() * w.states.length); if (steps.some(x => x.w === w && x.not === not && x.at.includes(j))) continue; const same = !w.both && steps.find(x => x.w === w && x.not === not); if (same) same.at.push(j); else steps.push({ w, at: [j], not }); }
      people = explorer.sorted({ steps, by: 'change', color: 'none', as: 'dots' }).people;
    }
    const chosen = { steps, by: one(order), color: one([...colored, one(signs), 'none']), as: one(['dots', 'shares', 'table']) }, address = explorer.address(chosen), { state, strange } = explorer.read(new URLSearchParams(address.split('?')[1] || '')), m = explorer.sorted(state);
    if (strange.length || explorer.address(state) !== address) throw Error(`the address ${address} does not come back as it was`);
    const cols = m.tone ? [...m.tone.groups.map((_, k) => k), m.tone.groups.length] : [];
    seen.push({ address, steps: m.steps.map(x => ({ key: x.w.key, at: x.at.map(k => x.w.states[k][0]), not: x.not, before: x.before, n: x.n, out: x.out, silent: x.silent })), by: m.w.key, color: state.color, people: m.people.map(i => ids[i]).sort(), families: m.families, papers: m.papers.map(([id, some]) => [id, some.length]), own: !!m.own, others: m.others.length, unsure: m.unsure.length,
      rows: m.rows.map(r => ({ value: r.value, yes: r.yes.length, no: r.no.length, of: r.of, theirs: r.theirs, ofThem: r.ofThem, cells: cols.map(k => explorer.cellOf(m, r, k)) })), rest: m.rest.length, csv: explorer.numbers(m).length - 1 });
    if (state.steps.length && m.people.length > 3 && beside.length < 24) {
      const kept = r => ({ ...(r.few ? { few: true } : { of: r.of }), families: r.families, ...(r.without ? { without: r.without } : {}), ...(r.counts ? { counts: r.counts } : { same: r.same, e: r.e }) }), checked = (c, name) => [[name || 'main', kept(c.main)], ...c.checks.map(r => [(name ? name + ", " : "") + r.by, kept(r)])];
      const some = explorer.setsApart(m), v = some.length ? one(some).v : null; if (!v) continue; const w = explorer.beside(state.steps, v);
      beside.push({ address, steps: seen.at(-1).steps, show: v.key, people: m.people.map(i => ids[i]), kind: w.kind || null, results: !w.kind ? {} : Object.fromEntries(w.kind === 'shares' ? w.each.flatMap(x => checked(x, x.key)) : checked(w)) });
    }
  }
  return { groups, seen, beside };
}

(async () => {
  const browser = await chromium.launch(); let all = 0, more = 0; fs.mkdirSync(folder, { recursive: true });
  await Promise.all([...Array(PARTS).keys()].map(async part => {
    const page = await browser.newPage(); page.on('pageerror', e => { throw e; }); await page.goto('file://' + path.resolve(__dirname, '../../docs/index.html'));
    const { groups, seen, beside } = await page.evaluate(every, [part, Math.ceil(views / PARTS), Number(seed)]), lines = list => list.map(x => JSON.stringify(x)).join('\n') + '\n'; all += seen.length; more += beside.length;
    if (groups) fs.writeFileSync(path.join(folder, 'groups.json'), JSON.stringify(groups)); fs.writeFileSync(path.join(folder, `views-${part}.jsonl`), lines(seen)); fs.writeFileSync(path.join(folder, `beside-${part}.jsonl`), lines(beside));
  }));
  await browser.close(); console.log(`${all} views, ${more} comparisons`);
})();
