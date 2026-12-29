/* The charts of the pages that answer a question. Each number comes from tools/make_answers.py, by way of D.answers. */
const TINTS = ['var(--stain)', '#c2410c'], STEPS = ['normal', 'grade 4', 'below 4', 'upper arm or thigh too'];
const round = (x, places = 0) => Number(x.toFixed(places)).toLocaleString('en', { maximumFractionDigits: places });

/* Which results are worse in people who have had it for longer: one row for each test, and beside them the people behind the chosen one. */
function overTime(asked) {
  const tests = D.answers.time, groups = uniq(tests.map(t => t.group)), panel = make('div', { cls: 'behind', 'aria-live': 'polite' }), rows = make('div', { cls: 'tests' });
  let chosen = tests.find(t => t.key === asked.get('test')) || tests[0], change = asked.get('change');
  const here = () => `#/over-time?test=${chosen.key}` + (change ? `&change=${encodeURIComponent(change)}` : '');
  const line = ([value, low, high], k) => [make('i', { cls: 'reach', style: `left:${low}%;width:${high - low}%;background:${TINTS[k]}` }), make('i', { cls: 'at' + (k ? ' hollow' : ''), style: `left:${value}%;--tint:${TINTS[k]}` })];
  const row = t => { const b = make('button', { type: 'button', 'data-test': t.key, 'aria-label': `${t.name}, ${t.scale}. People from different families: ${t.apart[0]} of 100 pairs, 95% range ${t.apart[1]} to ${t.apart[2]}. People with the same gene change: ${t.same[0]}, ${t.same[1]} to ${t.same[2]}.`, on: { click: () => { chosen = t; show(true); } } },
    make('span', { cls: 'test' }, t.name, make('small', {}, t.scale)), make('span', { cls: 'track' }, make('span', {}, line(t.apart, 0)), make('span', {}, line(t.same, 1))), make('span', { cls: 'scored' }, make('b', {}, t.apart[0]), make('span', {}, t.same[0]))); return b; };
  const axis = () => make('div', { cls: 'axis', 'aria-hidden': 'true' }, make('span'), make('span', {}, [['0', 'never'], ['50', 'no difference'], ['100', 'always']].map(([v, words]) => make('i', { style: `left:${v}%` }, words, make('br'), v))), make('span', {}));
  rows.append(axis(), ...groups.flatMap(g => [make('h3', {}, g), ...tests.filter(t => t.group === g).map(row)]));
  const show = moved => {
    for (const b of rows.querySelectorAll('button')) b.setAttribute('aria-pressed', b.dataset.test === chosen.key);
    panel.replaceChildren(...theirs(chosen, change, c => { change = c; show(true); }, () => location.href.split('#')[0] + here())); if (narrow()) rows.querySelector(`[data-test="${chosen.key}"]`).after(panel); else if (panel.parentNode !== both) both.append(panel);
    if (moved) history.replaceState(history.state, '', here());
  };
  const both = make('div', { cls: 'over' }, rows, panel); show();
  return make('figure', { cls: 'live' }, make('figcaption', {}, 'Does the person who has had it longer have the worse result?', make('span', {}, 'Take two people, one of whom has had the disease for longer. The dot says how often, in 100 such pairs, that person’s result is the worse one. At 50 the years make no difference. Choose a test to see the people behind it.')),
    make('p', { cls: 'key' }, make('span', {}, make('i', { style: 'background:var(--stain)' }), 'people from different families'), make('span', {}, make('i', { style: `border:2.5px solid ${TINTS[1]}` }), 'people with the same gene change, related or not'), make('span', {}, 'The line is the 95% range')), both,
    make('p', { cls: 'small' }, link(`${D.repo}/raw/main/summaries/figures/over-time.svg`, 'Download this chart (SVG)'), make('span', { cls: 'soft' }, ' Free to use with credit.')));
}

/* The people behind one test: years since it began against the result. The buttons pick out everyone with one gene change. */
function theirs(t, change, pick, address) {
  const small = innerWidth < 560, W = small ? 350 : 600, H = small ? 330 : 440, step = t.unit === 'steps', L = step ? 82 : small ? 34 : 44, B = 44, T = 28, R = 12, most = Math.max(...t.points.map(p => p[1])), wide = Math.ceil(most / 10) * 10;
  const values = t.points.map(p => p[2]), size = step ? 1 : [1, 2, 4, 5, 10].find(s => Math.max(...values) / s <= 8), top = step ? 3 : Math.ceil(Math.max(...values) / size) * size;
  const X = v => L + v / wide * (W - L - R), Y = v => H - B - (step ? (v + .35) / 3.7 : v / top) * (H - B - T);
  const { svg, add } = draw(W, H, `${t.name}, ${t.scale}, against the years since the disease began, for ${t.points.length} people.`);
  for (let v = 0; v <= top; v += size) { add('line', { x1: L, x2: W - R, y1: Y(v), y2: Y(v), class: 'rule' }); add('text', { x: L - 8, y: Y(v) + 4.5, 'text-anchor': 'end' }, step ? ['normal', 'grade 4', 'below 4', t.key.includes('arm') ? 'upper arm' : 'thigh'][v] : v); }
  for (let v = 0; v <= wide; v += 10) add('text', { x: X(v), y: H - B + 20, 'text-anchor': 'middle' }, v);
  add('line', { x1: L, x2: W - R, y1: H - B, y2: H - B, class: 'axis' }); add('text', { x: W - R, y: H - 4, 'text-anchor': 'end' }, 'years since the disease began');
  add('text', { x: 0, y: 12, class: 'ink' }, step ? `${t.name}, how far the weakness goes` : `${t.name}, ${t.unit}`); add('text', { x: W - R, y: 12, 'text-anchor': 'end' }, step ? 'higher is weaker' : t.worse > 0 ? 'higher is worse' : 'lower is worse');
  const placed = [], spots = t.points.map(([id, years, value]) => { let dy = 0; const x = X(years); if (step) for (let k = 0; placed.some(([a, b]) => Math.hypot(a - x, b - Y(value) - dy) < 10.5); k++) dy = (k % 2 ? -1 : 1) * Math.ceil((k + 1) / 2) * 5.5; placed.push([x, Y(value) + dy]); return { id, years, value, x, y: Y(value) + dy, change: PERSON(id).change, home: PERSON(id).analysis.family_key }; });
  const shared = [...group(spots.filter(s => s.change), s => s.change)].filter(([, some]) => some.length > 3).sort((a, b) => b[1].length - a[1].length), picked = shared.some(([c]) => c === change) ? change : null;
  for (const s of spots.sort((a, b) => (a.change === picked) - (b.change === picked))) add('circle', { cx: s.x, cy: s.y, r: 5, fill: !picked ? 'var(--stain)' : s.change === picked ? TINTS[1] : '#b8c4cf', class: 'dot', 'data-go': `person/${s.id}`, 'data-tip': `${s.change || 'change not named'}, ${round(s.years, 1)} years after it began: ${step ? STEPS[s.value] : s.value === 0 && t.worse < 0 ? 'no response' : `${round(s.value, 1)} ${t.unit}`}. ${paper(PERSON(s.id).paper).name}` });
  const [a, k] = [t.apart, t.same], of = spots.filter(s => s.change === picked), button = (c, words) => make('button', { type: 'button', 'aria-pressed': String(c === picked), on: { click: () => pick(c) } }, words);
  return [make('div', { cls: 'scroll' }, svg), make('p', { cls: 'small' }, make('strong', {}, `${many(t.points.length, 'person', 'people')} from ${t.families} families. `), picked ? `${of.length} of them, from ${many(uniq(of.map(s => s.home)).length, 'family', 'families')}, carry ${picked}. ` : '', 'Each dot is one person. Choose a dot to open the record.'),
    make('div', { cls: 'whose', role: 'group', 'aria-label': 'Pick out one gene change' }, button(null, 'All changes'), ...shared.map(([c, some]) => button(c, `${c} (${some.length})`))),
    make('p', { cls: 'small' }, `In people from different families, the one who has had it longer has the worse result in ${a[0]} of 100 pairs (95% range ${a[1]} to ${a[2]}). Among people with the same gene change, related or not: ${k[0]} (${k[1]} to ${k[2]}), from ${t.pairs} pairs.`),
    make('div', { cls: 'actions' }, make('button', { type: 'button', on: { click: () => save(`cmt2e-over-time-${t.key}.csv`, [['record_id', 'change', 'family_key', 'paper', 'years_since_it_began', t.key], ...spots.map(s => [s.id, s.change, s.home, paper(PERSON(s.id).paper).name, round(s.years, 2), step ? STEPS[s.value] : s.value])]) } }, 'Download these numbers (CSV)'), copyButton('Copy a link to this view', address))];
}

const LIVE = { 'over-time': overTime };
