/* Every chart that can be made on the web page (#/chart), with its numbers as the page works them out, one line of JSON for each. For tools/compare_charts.py.
   node tools/page/charts.js folder [choices]     Needs Playwright. choices: a list with one round for each part of it, such as
   [{"only":["sex:female","zygosity:heterozygous"]},{"except":["country:South Korea"],"without":["PMC8830812"]},{"against":true}]     against: each group beside the next two, and not beside everyone else */
const { chromium } = require('playwright'), fs = require('fs'), path = require('path');
const [folder, choices = '[{}]'] = process.argv.slice(2), PARTS = 4;

/* Runs in the page: what is shown x what it is compared by x the group that is picked (x the group that it is set against). */
function every([part, parts, rounds]) {
  const out = [], shows = CHART.variables.filter(canShow), bys = ['none', ...Object.keys(CHART.clocks), ...CHART.variables.filter(canCompare).map(v => v.key)]; let n = 0;
  const kept = r => ({ ...(r.few ? { few: true } : { of: r.of }), families: r.families, ...(r.without ? { without: r.without } : {}), ...(r.counts ? { counts: r.counts } : { same: r.same, e: r.e }) }), checked = (c, name) => [[name || 'main', kept(c.main)], ...c.checks.map(r => [(name ? name + ', ' : '') + r.by, kept(r)])];
  for (const { only = [], except = [] } of rounds) for (const text of [...only, ...except]) if (!choiceOf(text)) throw Error(`the page does not know the choice ${text}`);
  for (const { only = [], except = [], without = [], against = false } of rounds) for (const S of shows) for (const by of bys) {
    if (by === S.key || (by !== 'none' && !measure(by, S)) || n++ % parts !== part) continue;
    const { R } = sides({ show: S.key, by }), groups = groupsOf(R), picks = !groups || R.kind === 'number' ? [null] : [...(groups.states.length > 2 ? [null] : []), ...groups.states.map(s => s[0])];
    const rest = { only, except, without }, here = against && groups && R.kind !== 'number' && groups.states.length > 2 ? uniq(gathered({ show: S.key, by, pick: null, against: null, ...rest }).people.map(p => p.of)).sort((a, b) => a - b).map(k => groups.states[k][0]) : [];
    const two = against ? here.flatMap((pick, k) => uniq([1, 2].map(n => here[(k + n) % here.length])).filter(other => other !== pick).map(other => [pick, other])) : picks.map(pick => [pick, null]);
    for (const [pick, other] of two) {
      const w = work({ show: S.key, by, pick, against: other, ...rest }); if (pick !== null && !w.people.some(p => p.of === w.picked)) continue;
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
