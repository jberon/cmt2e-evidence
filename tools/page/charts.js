/* Every chart that can be made on the web page (#/chart), with its numbers as the page works them out, one line of JSON for each. For tools/compare_charts.py.
   node tools/page/charts.js folder [choices]     choices: a list such as [{"only":"sex:female"},{"without":["PMC8830812"]}], one round for each. Needs Playwright. */
const { chromium } = require('playwright'), fs = require('fs'), path = require('path');
const [folder, choices = '[{}]'] = process.argv.slice(2), PARTS = 4;

/* Runs in the page: what is shown x what it is compared by x the group that is picked. */
function every([part, parts, rounds]) {
  const out = [], shows = CHART.variables.filter(v => !['protein_change', 'paper'].includes(v.key)), bys = ['none', ...Object.keys(CHART.clocks), ...CHART.variables.map(v => v.key)]; let n = 0;
  const kept = r => ({ ...(r.few ? { few: true } : { of: r.of }), families: r.families, ...(r.without ? { without: r.without } : {}), ...(r.counts ? { counts: r.counts } : { same: r.same, e: r.e }) }), checked = (c, name) => [[name || 'main', kept(c.main)], ...c.checks.map(r => [(name ? name + ', ' : '') + r.by, kept(r)])];
  for (const { only = '', without = [] } of rounds) for (const S of shows) for (const by of bys) {
    if (by === S.key || (by !== 'none' && !measure(by, S)) || n++ % parts !== part) continue;
    const { R } = sides({ show: S.key, by }), groups = groupsOf(R), picks = !groups || R.kind === 'number' ? [null] : [...(groups.states.length > 2 ? [null] : []), ...groups.states.map(s => s[0])];
    for (const pick of picks) {
      const w = work({ show: S.key, by, pick, only, without }); if (pick !== null && !w.people.some(p => p.of === w.picked)) continue;
      out.push({ address: addressOf(w.state), people: w.people.length, families: w.families, papers: w.papers.length, kind: w.kind || null,
        results: !w.kind ? {} : Object.fromEntries(w.kind === 'shares' ? w.each.flatMap(s => checked(s, s.key)) : checked(w)) });
    }
  }
  return out;
}

(async () => {
  const browser = await chromium.launch(); let all = 0; fs.mkdirSync(folder, { recursive: true });
  await Promise.all([...Array(PARTS).keys()].map(async part => {
    const page = await browser.newPage(); page.on('pageerror', e => { throw e; }); await page.goto('file://' + path.resolve(__dirname, '../../docs/index.html'));
    const got = await page.evaluate(every, [part, PARTS, JSON.parse(choices)]); all += got.length; fs.writeFileSync(path.join(folder, `charts-${part}.jsonl`), got.map(x => JSON.stringify(x)).join('\n') + '\n');
  }));
  await browser.close(); console.log(`${all} charts`);
})();
