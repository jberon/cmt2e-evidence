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

/* When people start to need help walking: the share who do, by years since it began, and below it every person whose years are known. */
const GAIT = { 'without an aid': ['#c9d8e8', '#6f8fb0', 'walks without an aid'], 'with braces': ['#8fb9e3', '#4f7fae', 'walks with braces, no other aid'], 'with an aid': ['#4a8fd4', '#4a8fd4', 'with a cane, crutches or a walker'], wheelchair: ['#123a6b', '#123a6b', 'depends on a wheelchair, or in bed'], 'walks, aid not stated': ['#fff', '#7c8995', 'walks, aid not stated'] };
const NEEDS = { aid: ['#4a8fd4', 'aid or wheelchair', 'an aid'], wheelchair: ['#123a6b', 'wheelchair', 'wheelchair'] };

function helpWalking(asked) {
  const W = D.answers.walking, largest = paper(W.main).name, holder = make('div', { 'aria-live': 'polite' }); let who = asked.get('who') === 'all' ? 'all' : 'main';
  const here = () => '#/help-walking' + (who === 'all' ? '?who=all' : ''), some = () => W.people.filter(([id]) => who === 'all' || PERSON(id).paper === W.main);
  const button = (key, words) => make('button', { type: 'button', 'aria-pressed': String(who === key), on: { click: () => { who = key; show(true); } } }, words);
  const show = moved => {
    const g = W.groups[who], after = need => { const [h, low, high] = g[need].half; return `after ${h} years (95% range ${low} to ${high})`; };
    holder.replaceChildren(make('div', { cls: 'whose', role: 'group', 'aria-label': 'Who is counted' }, button('main', `The largest study, ${largest}`), button('all', 'All papers here that say it')),
      make('div', { cls: 'scroll' }, walks(some(), g)),
      make('p', { cls: 'small' }, make('strong', {}, `By the curve, half of these people use an aid ${after('aid')}, and depend on a wheelchair ${after('wheelchair')}. `),
        who === 'main' ? `The study says for each of its ${g.aid.people} patients how they walk, but not who wears braces.` : `Braces do not count as an aid here. The first number comes from ${g.aid.people} people and the second from ${g.wheelchair.people}, because some papers say that a person walks, but not whether with an aid. A line runs back to when the aid or the wheelchair began, where the paper says so.`, ' Choose a dot to open the record.'),
      make('div', { cls: 'actions' }, make('button', { type: 'button', on: { click: () => save('cmt2e-help-walking.csv', [['record_id', 'change', 'family_key', 'paper', 'years_since_it_began', 'how_they_walk', 'aid_or_wheelchair_since', 'in_the_curves'], ...some().map(([id, state, now, , words, other]) => [id, PERSON(id).change, PERSON(id).analysis.family_key, paper(PERSON(id).paper).name, now, state, words, other ? 'no, shows itself mainly in another way' : state === 'walks, aid not stated' ? 'for the wheelchair only' : 'yes'])]) } }, 'Download these numbers (CSV)'), copyButton('Copy a link to this view', () => location.href.split('#')[0] + here())));
    if (moved) { history.replaceState(history.state, '', here()); holder.querySelector('[aria-pressed=true]').focus(); }
  };
  show();
  return make('figure', { cls: 'live' }, make('figcaption', {}, 'How many use an aid or depend on a wheelchair, by years since the disease began', make('span', {}, 'Above is the share of people, with the 95% range. Below, each dot is one person on the day that the paper describes.')),
    holder, make('p', { cls: 'small' }, link(`${D.repo}/raw/main/summaries/figures/help-walking.svg`, 'Download the chart of the largest study (SVG)'), make('span', { cls: 'soft' }, ' Free to use with credit.')));
}

function walks(people, curves) {
  const small = innerWidth < 560, W = small ? 350 : Math.max(620, Math.min(1060, document.documentElement.clientWidth - 88)), L = small ? 62 : 126, R = small ? 8 : 16, T = 14, tall = small ? 170 : 230, r = small ? 4 : 5, step = small ? 9 : 11, wide = small || people.some(p => p[2] > 60) ? 75 : 60, pt = small ? 7 : 10;
  const X = v => L + v / wide * (W - L - R), Y = v => T + tall - v / 100 * tall, gap = (2 * r + 1) / (W - L - R) * wide, changeOf = ([id]) => PERSON(id).change;
  const lane = (name, some) => {
    const placed = []; for (const p of [...some].sort((a, b) => a[2] - b[2])) { let k = 0; while (placed.some(([a, b, at]) => p[3] - gap < b && a < p[2] + gap && at === k)) k = k > 0 ? -k : 1 - k; placed.push([p[3], p[2], k, p]); }
    const lanes = placed.map(x => x[2]), top = Math.min(...lanes), low = Math.max(...lanes); return { name, placed, high: (small ? 20 : 24) + step * (low - top), middle: (low + top) / 2 };
  };
  const byChange = some => [...group(some, changeOf)].sort((a, b) => b[1].length - a[1].length || (a[0] < b[0] ? -1 : 1)), counted = people.filter(p => !p[5]), apart = people.filter(p => p[5]);
  const large = byChange(counted).filter(([c, some]) => c && some.length > 3), named = new Set(large.map(([c]) => c)), others = counted.filter(p => !named.has(changeOf(p)));
  const rows = [...large, [`${uniq(others.map(changeOf)).length} other${small ? 's' : ' changes'}`, others]].map(x => lane(...x));
  if (apart.length) rows.push({ note: small ? 'Mainly another form, not in the curves:' : 'Not in the curves: here the change shows itself mainly in another way that also affects walking.', placed: [], high: 34 }, ...byChange(apart).map(x => lane(...x)));
  const key = []; let x = 0, line = 0; for (const [state, [fill, edge, words]] of Object.entries(GAIT)) if (people.some(p => p[1] === state)) { const wide = 18 + 6.9 * words.length; if (x && (small || x + wide > W)) { x = 0; line++; } key.push([x, line, fill, edge, words]); x += wide + 26; }
  const start = T + tall + (small ? 85 : 78) + 19 * line, end = start + rows.reduce((sum, x) => sum + x.high, 0), H = end + 44;
  const { svg, add } = draw(W, H, `The share of people who use an aid or depend on a wheelchair, by years since the disease began, and how each of ${people.length} people walks.`), text = (x, y, words, a = {}) => add('text', { x, y, ...a }, words);
  for (const v of [0, 25, 50, 75, 100]) { add('line', { x1: L, x2: W - R, y1: Y(v), y2: Y(v), class: 'rule' }); text(L - pt, Y(v) + 4.5, v + '%', { 'text-anchor': 'end' }); }
  const [high, low] = ['aid', 'wheelchair'].map(need => Y(curves[need].curve.at(-1)[1])), apartBy = Math.max(0, 18 - (low - high)) / 2;   // the two names never touch
  for (const [need, [ink, long, short]] of Object.entries(NEEDS)) {
    const c = curves[need].curve, path = (some, k) => some.map(p => `${X(p[0]).toFixed(1)} ${Y(p[k]).toFixed(1)}`).join(' L');
    add('path', { d: `M${path(c, 2)} L${path([...c].reverse(), 3)} Z`, fill: ink, opacity: .14 }); add('path', { d: 'M' + path(c, 1), fill: 'none', stroke: ink, 'stroke-width': 2.5 });
    text(X(50) + pt, need === 'aid' ? high + 5 - apartBy : low + 5 + apartBy, W < 800 ? short : long, { class: 'ink', style: 'font-weight:650' });
  }
  for (const y of [T + tall + 18, end + 18]) for (let v = 0; v < wide; v += 10) if (!small || v % 20 === 0) text(X(v), y, v, { 'text-anchor': 'middle' });
  text(W - R, end + 38, 'years since the disease began', { 'text-anchor': 'end' });
  for (const [x, line, fill, edge, words] of key) { const y = T + tall + (small ? 48 : 50) + 19 * line; add('circle', { cx: x + 6, cy: y, r: 5, fill, stroke: edge, 'stroke-width': 1.5 }); text(x + 18, y + 4.5, words); }
  let y = start;
  for (const { name, note, placed, high, middle } of rows) {
    add('line', { x1: 0, x2: W - R, y1: y, y2: y, class: 'rule' }); if (note) text(0, y + 22, note); else text(L - pt, y + high / 2 + 4.5, name, { class: 'ink', 'text-anchor': 'end' });
    for (const [begun, now, k, [id, state, , , since]] of placed) {
      const at = y + high / 2 + step * (k - middle), [fill, edge, words] = GAIT[state], p = PERSON(id); if (begun < now) add('line', { x1: X(begun), x2: X(now), y1: at, y2: at, stroke: edge, 'stroke-width': 2.5, 'stroke-linecap': 'round' });
      add('circle', { cx: X(now), cy: at, r, fill, stroke: edge, 'stroke-width': 1.5, 'data-go': `person/${id}`, 'data-tip': `${p.change || 'change not named'}, ${round(now)} years after it began${p.analysis.walking_age_years ? `, aged ${p.analysis.walking_age_years}` : ''}: ${words}${since ? `. Since when, in the words of the paper: “${since}”` : ''}. ${paper(p.paper).name}` });
    }
    y += high;
  }
  add('line', { x1: 0, x2: W - R, y1: y, y2: y, class: 'rule' }); return svg;
}

const LIVE = { 'over-time': overTime, 'help-walking': helpWalking };
