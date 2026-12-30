/* The charts of the pages that answer a question. Each number comes from tools/make_answers.py, by way of D.answers. */
const TINTS = ['var(--stain)', '#c2410c'], STEPS = ['normal', 'grade 4', 'below 4', 'upper arm or thigh too'];
const round = (x, places = 0) => Number(x.toFixed(places)).toLocaleString('en', { maximumFractionDigits: places });

/* Draws a part of the page again without taking the place away from someone who uses the keyboard: the button that does the same gets the focus back, or else another one. */
function redrawn(root, draw, other) {
  const named = b => b.dataset.key || b.getAttribute('aria-label') || b.textContent, was = document.activeElement, words = root.contains(was) ? named(was) : null; draw();
  if (words !== null && !was.isConnected) ([...root.querySelectorAll('button')].find(b => named(b) === words) || other())?.focus({ preventScroll: true });
}
/* The scale above the lines: what its two ends and its middle mean, and the number there. */
const scaleOf = marks => make('div', { cls: 'axis', 'aria-hidden': 'true' }, make('span'), make('span', {}, marks.map(([words, number], k) => make('i', { style: `left:${50 * k}%` }, make('span', { cls: k === 1 ? null : 'end' }, words), make('br'), number))), make('span'));

/* Which results are worse in people who have had it for longer: one row for each test, and beside them the people behind the chosen one. */
function overTime(asked) {
  const tests = D.answers.time, groups = uniq(tests.map(t => t.group)), panel = make('div', { cls: 'behind', 'aria-live': 'polite' }), rows = make('div', { cls: 'tests' });
  let chosen = tests.find(t => t.key === asked.get('test')) || tests[0], change = asked.get('change');
  const here = () => `#/over-time?test=${chosen.key}` + (change ? `&change=${encodeURIComponent(change)}` : '');
  const line = ([value, low, high], k) => [make('i', { cls: 'reach', style: `left:${low}%;width:${high - low}%;background:${TINTS[k]}` }), make('i', { cls: 'at' + (k ? ' hollow' : ''), style: `left:${value}%;--tint:${TINTS[k]}` })];
  const row = t => { const b = make('button', { type: 'button', 'data-test': t.key, 'aria-label': `${t.name}, ${t.scale}. People from different families: ${t.apart[0]} of 100 pairs, 95% range ${t.apart[1]} to ${t.apart[2]}. People with the same gene change: ${t.same[0]}, ${t.same[1]} to ${t.same[2]}.`, on: { click: () => { chosen = t; show(true); } } },
    make('span', { cls: 'test' }, t.name, make('small', {}, t.scale)), make('span', { cls: 'track' }, make('span', {}, line(t.apart, 0)), make('span', {}, line(t.same, 1))), make('span', { cls: 'scored' }, make('b', {}, t.apart[0]), make('span', {}, t.same[0]))); return b; };
  rows.append(scaleOf([['never', 0], ['no difference', 50], ['always', 100]]), ...groups.flatMap(g => [make('h3', {}, g), ...tests.filter(t => t.group === g).map(row)]));
  const show = moved => {
    for (const b of rows.querySelectorAll('button')) b.setAttribute('aria-pressed', b.dataset.test === chosen.key);
    panel.replaceChildren(...theirs(chosen, change, c => { change = c; redrawn(panel, () => show(true), () => panel.querySelector('[aria-pressed=true]')); }, () => onSite(here()))); if (narrow()) rows.querySelector(`[data-test="${chosen.key}"]`).after(panel); else if (panel.parentNode !== both) both.append(panel);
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
    make('div', { cls: 'actions' }, make('button', { type: 'button', on: { click: () => save(`cmt2e-over-time-${t.key}.csv`, [['record_id', 'change', 'family_key', 'paper', 'years_since_it_began', t.key], ...spots.map(s => [s.id, s.change, s.home, paper(PERSON(s.id).paper).name, round(s.years, 2), step ? STEPS[s.value] : s.value])]) } }, 'Download these numbers (CSV)'), copyButton('Copy a link to this view', address)),
    make('p', { cls: 'small' }, link(`#/chart?show=${t.key}&by=years${picked ? `&pick=${encodeURIComponent(picked)}` : ''}`, 'Make your own chart'), ' of this test, by gene change, sex or anything else that is known.')];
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
      make('div', { cls: 'actions' }, make('button', { type: 'button', on: { click: () => save('cmt2e-help-walking.csv', [['record_id', 'change', 'family_key', 'paper', 'years_since_it_began', 'how_they_walk', 'aid_or_wheelchair_since', 'in_the_curves'], ...some().map(([id, state, now, , words, other]) => [id, PERSON(id).change, PERSON(id).analysis.family_key, paper(PERSON(id).paper).name, now, state, words, other ? 'no, shows itself mainly in another way' : state === 'walks, aid not stated' ? 'for the wheelchair only' : 'yes'])]) } }, 'Download these numbers (CSV)'), copyButton('Copy a link to this view', () => onSite(here()))));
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

/* How many people may have CMT2E: the estimate and what has been found, and beside them the same estimate for one place, with numbers that can be changed. */
const FIRST_PLACE = 'United States', REACHED = 20, WORLD = 'World';
const about = n => n < 10 ? n.toFixed(0) : Number(n.toPrecision(2)).toLocaleString('en');
const inThe = place => place === WORLD ? 'in the world' : (/^(United|European|Netherlands|Czech|Philippines)/.test(place) ? 'in the ' : 'in ') + place;
const BOXES = { cmt: ['People with CMT, in 100,000', 1000], share: ['With an NEFL change, % of those', 100], reach: ['A study could reach, % of them', 100] };

function howMany(asked) {
  const M = D.answers.many, places = new Map(M.places.map(([name, region, people, least]) => [name, { people, least, region: region || 'Europe', lent: !region }])), base = () => M.regions[places.get(now.place).region];
  const read = (key, text) => { const typed = String(text ?? '').replace(/[%\s]/g, ''), words = /^[1-9]\d{0,2}(,\d{3})+$/.test(typed) ? typed.replaceAll(',', '') : typed.replace(',', '.'), v = Number(words); return !words ? null : v >= 0 && v <= BOXES[key][1] ? v : NaN; };   // 1,000 is a thousand, and 1,5 is 1.5
  const linked = key => { const v = read(key, asked.get(key)); return Number.isNaN(v) ? null : v; }, wrong = new Set();
  const now = { place: places.has(asked.get('place')) ? asked.get('place') : FIRST_PLACE, cmt: linked('cmt'), share: linked('share'), change: M.changes.some(([c]) => c === asked.get('change')) ? asked.get('change') : '', reach: linked('reach') ?? REACHED };
  const strange = ['place', 'change'].map(key => asked.get(key)).filter((v, i) => v && v !== [now.place, now.change][i]).map(v => `“${v.slice(0, 40)}”`);
  const here = () => { const q = new URLSearchParams(Object.entries({ place: now.place === FIRST_PLACE ? null : now.place, cmt: now.cmt, share: now.share, change: now.change || null, reach: now.reach === REACHED ? null : now.reach }).filter(([, v]) => v !== null)); return '#/how-many' + (String(q) ? '?' + q : ''); };
  const usual = { cmt: () => Number(base().middle.toFixed(1)), share: () => Number(base().share[0].toFixed(2)), reach: () => REACHED };
  const field = key => { const box = make('input', { type: 'text', inputmode: 'decimal', autocomplete: 'off', on: { input: () => { const v = read(key, box.value); wrong[Number.isNaN(v) ? 'add' : 'delete'](key); box.setAttribute('aria-invalid', wrong.has(key)); if (!wrong.has(key)) now[key] = v === null || v === usual[key]() ? (key === 'reach' ? REACHED : null) : v; show(true); }, change: () => wrong.has(key) || fill() } }); return [box, make('label', {}, BOXES[key][0], box)]; };
  const choose = (key, words, options) => { const box = make('select', { on: { change: () => { now[key] = box.value; fill(); show(true); } } }, options.map(([v, text]) => make('option', { value: v }, text))); return [box, make('label', {}, words, box)]; };
  const first = [WORLD, 'European Union'], names = [...first, ...[...places.keys()].filter(p => !first.includes(p)).sort((a, b) => a.localeCompare(b, 'en'))];
  const [where, whereLabel] = choose('place', 'Place', names.map(p => [p, p === WORLD ? 'The whole world' : p])), [cmt, cmtLabel] = field('cmt'), [share, shareLabel] = field('share'), [change, changeLabel] = choose('change', 'Gene change', [['', 'Any'], ...M.changes.map(([c]) => [c, c])]), [reach, reachLabel] = field('reach'), boxes = { cmt, share, reach };
  const fill = () => { where.value = now.place; change.value = now.change; wrong.clear(); for (const [key, box] of Object.entries(boxes)) { box.value = now[key] ?? usual[key](); box.setAttribute('aria-invalid', false); } };
  const said = make('div', { 'aria-live': 'polite' }), from = make('p', { cls: 'small soft' }), few = n => n < 1 ? 'fewer than one' : about(n), between = (a, b) => few(a) === few(b) ? few(a) : a < 1 ? `up to ${about(b)}` : `${about(a)} to ${about(b)}`;
  const show = moved => {
    if (wrong.size) { said.replaceChildren(...[...wrong].map(key => make('p', { cls: 'wrong' }, `“${BOXES[key][0]}” takes a number from 0 to ${BOXES[key][1].toLocaleString('en')}.`))); return; }
    const p = places.get(now.place), r = base(), own = now.cmt !== null || now.share !== null, millions = p.people / 1e6, [n, low, high] = (own ? [(now.cmt ?? r.middle) * (now.share ?? r.share[0]) / 10] : r.rate).map(v => v * millions), reached = v => v * now.reach / 100;
    const known = p.least > n, [size, least, most] = [n, low, high].map(v => own ? v : Math.max(v, p.least));   // where more people were found than the numbers give, the found ones count
    const alone = !own && M.alone.find(([c]) => c === now.place), parts = now.change && M.changes.find(([c]) => c === now.change).slice(1).map(v => v / 100);
    said.replaceChildren(...(strange.length && !moved ? [make('p', { cls: 'wrong' }, `The link names ${strange.join(' and ')}, which ${strange.length > 1 ? 'are' : 'is'} not in the lists here.`)] : []),
      make('p', { cls: 'total' }, known && !own ? `At least ${p.least} people` : n < 1 ? 'Fewer than one person' : `About ${about(n)} ${about(n) === '1' ? 'person' : 'people'}`, make('span', {}, ` ${inThe(now.place)}`)),
      make('p', {}, own ? 'This is for the numbers you chose, so there is no range. ' : known ? `That many have been found already. The numbers of ${p.region} would give about ${about(n)}, and anything from ${about(low)} to ${about(high)} fits them. ` : `Anything from ${about(low)} to ${about(high)} fits these numbers${first.includes(now.place) ? '' : ', and a single country can lie outside that'}. `, alone ? `With only the counts made there, it would be about ${about(alone[1] * millions)}. ` : '',
        known && !own ? '' : p.least ? `At least ${p.least === 1 ? 'one person has' : `${p.least} people have`} been found already${known ? ', which is more than your numbers give' : !own && p.least > low ? ', so the real number can hardly be lower than that' : ''}.` : 'The papers here have nobody from there.'),
      make('p', {}, `A study that reached ${now.reach}% of them would have ${reached(size) < 1 ? 'fewer than one person' : `about ${about(reached(size))}`}.`, parts && ` With ${now.change} there would be ${between(...parts.map(v => v * size))} in all, and ${between(...parts.map(v => reached(v * size)))} in the study.${own ? '' : ` With the doubt about the total as well, it could be ${least * parts[0] < 1 ? '' : 'anything from '}${between(least * parts[0], most * parts[1])} in all.`} The share of ${now.change} comes from the families and people here and in a review of 2017, and one country can differ a lot.`));
    from.replaceChildren(now.place === WORLD ? 'These are the numbers of East Asia for the places there and those of Europe for every other place, weighted by how many people live there. '
      : `${p.lent ? `We found no count of both ${inThe(now.place)}, so the numbers of Europe stand in. ` : `These are the numbers of ${p.region} as a whole. `}${usual.cmt()} is ${r.cmt.length === 2 ? `halfway between the only two counts of CMT in ${p.region}, ${r.cmt.join(' and ')}` : `the middle one of ${r.cmt.length} counts of CMT in ${p.region}, which go from ${round(r.cmt[0], 1)} to ${round(r.cmt.at(-1), 1)}`}. ${usual.share()}% stands for ${r.found} of ${r.tested.toLocaleString('en')} tested there, and ${round(r.share[1], 2)}% to ${round(r.share[2], 2)}% would fit too. `, 'Put in your own numbers if you have better ones. What a study could reach is only a guess to start from.');
    if (moved) history.replaceState(history.state, '', here());
  };
  fill(); show();
  const every = () => [['place', 'inhabitants', 'people_with_cmt2e', 'low', 'high', 'already_found_at_least', 'worked_out_with_the_numbers_of'], ...names.map(name => { const p = places.get(name); return [name, p.people, ...M.regions[p.region].rate.map(v => (v * p.people / 1e6).toFixed(1)), p.least, p.region === WORLD ? 'Europe and East Asia' : p.region]; })];
  return make('figure', { cls: 'live' }, make('figcaption', {}, 'People with CMT2E in every million inhabitants', make('span', {}, 'Worked out from how many people have CMT and how many of those tested have an NEFL change, and compared with how many have been found.')),
    make('div', { cls: 'over' }, make('div', {}, inMillion(M), M.beside.map(words => make('p', { cls: 'small soft' }, words)), make('p', { cls: 'small' }, link(`${D.repo}/raw/main/summaries/figures/how-many.svg`, 'Download this chart (SVG)'), make('span', { cls: 'soft' }, ' Free to use with credit.'))),
      make('section', { cls: 'reckon', 'aria-label': 'Work it out for one place' }, make('h2', {}, 'Work it out for one place'), make('div', { cls: 'tools' }, whereLabel, cmtLabel, shareLabel, changeLabel, reachLabel), said, from,
        make('div', { cls: 'actions' }, copyButton('Copy a link to this estimate', () => onSite(here())), make('button', { type: 'button', on: { click: () => { Object.assign(now, { place: FIRST_PLACE, cmt: null, share: null, change: '', reach: REACHED }); fill(); show(true); } } }, 'Start again'), make('button', { type: 'button', on: { click: () => save('cmt2e-how-many.csv', every()) } }, 'Every place (CSV)')))));
}

function inMillion(M) {
  const small = innerWidth < 560 || (innerWidth > 760 && innerWidth < 1080), regions = Object.entries(M.regions).filter(([c]) => c !== WORLD), perMillion = ([c, n]) => 1e6 * n / M.places.find(([name]) => name === c)[2], own = v => v.toFixed(1);
  const W = small ? 350 : 540, L = small ? 104 : 118, R = small ? 100 : 112, most = Math.ceil(Math.max(...regions.map(([, r]) => r.rate[2]), ...M.alone.map(([, v]) => v), ...M.found.map(perMillion))), step = small ? 1 : .5, high = small ? 24 : 25, X = v => L + v / most * (W - L - R);
  const blocks = [['Worked out, with its range', regions.map(([c, r]) => ({ c, v: r.rate, words: own(r.rate[0]), more: `${own(r.rate[1])} to ${own(r.rate[2])}`, tip: `${c}: ${round(r.middle, 1)} of 100,000 people have CMT (${r.cmt.length === 2 ? 'halfway between the only two counts' : `the middle one of ${r.cmt.length} counts`}), and ${r.found} of ${r.tested.toLocaleString('en')} tested had an NEFL change. Together that is ${own(r.rate[0])} in a million, from ${own(r.rate[1])} to ${own(r.rate[2])}.` }))],
    ['The same with one country’s own counts', M.alone.map(([c, v, some, k, n]) => ({ c, v: [v], words: own(v), tip: `${c}: ${some.map(x => round(x, 1)).join(', ')} of 100,000 people have CMT, and ${k} of ${n.toLocaleString('en')} tested had an NEFL change. Together that is ${own(v)} in a million.` }))],
    ['Already found, where that is ten or more', M.found.map(([c, n, how, source]) => ({ c, bar: perMillion([c, n]), words: own(perMillion([c, n])), more: `${n} people`, go: how === 'one by one' ? `people?country=${encodeURIComponent(c)}` : `${how === 'in a group' ? 'groups' : 'papers'}?find=${encodeURIComponent(paper(source).name)}`, tip: `${c}: at least ${n} people, ${how === 'one by one' ? 'described one by one' : how === 'in a group' ? `counted in a group by ${paper(source).name}` : `counted in the abstract of ${paper(source).name}, a paper that could not be used`}. That is ${own(perMillion([c, n]))} in a million.` }))]];
  const end = blocks.reduce((y, [, rows]) => y + 38 + high * rows.length, 6), { svg, add } = draw(W, end + 44, `People with CMT2E in every million inhabitants. ${blocks.map(([title, rows]) => `${title}: ${rows.map(r => `${r.c} ${r.words}${r.more ? ` (${r.more})` : ''}`).join(', ')}`).join('. ')}.`), text = (x, y, words, a = {}) => add('text', { x, y, ...a }, words);
  for (let v = 0; v <= most; v += step) text(X(v), end + 18, v, { 'text-anchor': 'middle' });
  text(X(1), end + 37, 'one person in a million', { 'text-anchor': 'middle', class: 'ink' });
  let y = 6;
  for (const [title, rows] of blocks) {
    text(0, y + 23, title, { class: 'ink', style: 'font-weight:650' }); y += 38;
    for (let v = 0; v <= most; v += step) add('line', { x1: X(v), x2: X(v), y1: y - 2, y2: y + high * rows.length, class: v === 1 ? 'limit' : 'rule' });
    for (const r of rows) {
      const at = y + high / 2, tip = { 'data-tip': r.tip, ...(r.go ? { 'data-go': r.go } : {}) }; text(L - 12, at + 4.5, r.c, { class: 'ink', 'text-anchor': 'end', ...(r.go ? tip : {}) });
      if (r.bar) add('rect', { x: L, y: at - 6, width: Math.max(2, X(r.bar) - L), height: 12, fill: TINTS[1], opacity: .85, ...tip });
      else { if (r.v.length > 1) add('line', { x1: X(r.v[1]), x2: X(r.v[2]), y1: at, y2: at, stroke: 'var(--stain)', 'stroke-width': 4, 'stroke-linecap': 'round', opacity: .35, ...tip }); add('circle', { cx: X(r.v[0]), cy: at, r: r.v.length > 1 ? 7 : 5, fill: r.v.length > 1 ? 'var(--stain)' : 'var(--paper)', stroke: 'var(--stain)', 'stroke-width': 2, ...tip }); }
      text(W - (small ? 70 : 72), at + 4.5, r.words, { class: 'ink', 'text-anchor': 'end' }); if (r.more) text(W, at + 4.5, r.more, { 'text-anchor': 'end' }); y += high;
    }
  }
  return alive(svg);
}

const LIVE = { 'over-time': overTime, 'help-walking': helpWalking, 'how-many': howMany, chart: asked => ownChart(asked) };
