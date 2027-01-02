/* How many people on record would fit a study. The address keeps every choice, so an answer can be sent as a link: #/fit?change=N98S&measure=feet&from=5&to=17&walks=yes&clinvar=yes.
   Everyone with signs of the disease counts once. A condition keeps the people whose papers say that they fit. Those of whom the papers do not say it are counted apart.
   The values come from tools/fit.py, by way of D.fit. examples/who-would-fit.py works out the same once more, and tools/compare_fit.py sets the two side by side. Nothing that is chosen here is sent anywhere. */
const fit = (() => {
  const PEOPLE = D.fit.people.map(([id, ages, walks, clinvar, copies]) => ({ id, ages, walks, clinvar, copies, change: PERSON(id).change === 'NR' ? '' : PERSON(id).change, family: PERSON(id).analysis.family_key, paper: PERSON(id).paper }));
  const MEASURES = new Map(D.fit.measures.map(m => [m.key, { ...m, visits: new Map(Object.entries(m.visits).map(([id, some]) => [id, some.map(([age, own, number, words, printed, part, k]) => ({ age, own, number, words, printed, part, k }))])) }]));
  const ROUGH = 6, PLACED = 9, LATER = 1;   // so many families before their lowest and highest value hold the middle of all such families in 95 of 100 samples, and before something narrower does. Only from PLACED on does this page name the middle of the families. LATER: years between two tests that say something about change
  const COPIES = { 'one-copy': ['one', 'One copy changed', 'with one copy of the gene changed'], 'both-copies': ['both', 'Both copies changed', 'with both copies of the gene changed'] }, ALONE = ['without an aid', 'with braces'], HELPED = ['with an aid', 'aid not stated'];
  const WALKS = { yes: ['Walks, with or without help', 'who walk with or without help'], alone: ['Walks without an aid (braces allowed)', 'who walk without an aid (braces allowed)'] };
  const COUNTS = [...group(PEOPLE, w => w.change)].filter(([c]) => D.changes[c]).map(([c, some]) => [c, some.length]).sort((a, b) => b[1] - a[1] || D.changes[a[0]].codon - D.changes[b[0]].codon || (a[0] < b[0] ? -1 : 1));
  const START = { change: '', measure: 'feet', from: null, to: null, walks: '', clinvar: false }, FIRST = { ...START, change: 'N98S' };   // FIRST is what the page shows before anyone has chosen

  // ---- the choices, and the address that keeps them
  const ageIn = text => /^\d{1,3}$/.test(text) && Number(text) <= 120 ? Number(text) : null;
  function read(asked) {
    const some = [...asked].filter(([k, v]) => v && k !== 'at'), strange = [], state = some.length ? { ...START } : { ...FIRST };
    for (const [key, value] of some) {
      if (key === 'change' && (COPIES[value] || COUNTS.some(([c]) => c === value))) state.change = value; else if (key === 'measure' && MEASURES.has(value)) state.measure = value; else if (['from', 'to'].includes(key) && ageIn(value) !== null) state[key] = ageIn(value);
      else if (key === 'walks' && WALKS[value]) state.walks = value; else if (key === 'clinvar' && value === 'yes') state.clinvar = true; else strange.push(value);
    }
    return { state, strange };
  }
  const address = s => { const all = new URLSearchParams(); if (s.change) all.append('change', s.change); all.append('measure', s.measure); for (const k of ['from', 'to']) if (s[k] !== null) all.append(k, s[k]); if (s.walks) all.append('walks', s.walks); if (s.clinvar) all.append('clinvar', 'yes'); return '#/fit?' + all; };

  // ---- who fits
  const visitsOf = (s, w) => MEASURES.get(s.measure).visits.get(w.id) || [], within = (s, age) => (s.from === null || age >= s.from) && (s.to === null || age < s.to + 1), aged = s => s.from !== null || s.to !== null;
  const ages = s => s.from === null ? `up to ${s.to} years old` : s.to === null ? `${s.from} years or older` : s.from === s.to ? `${s.from} years old` : `${s.from} to ${s.to} years old`;
  /* What a study may ask for. fits: true, false, or null where the papers do not say. */
  const CONDITIONS = [
    { key: 'change', on: s => s.change, off: { change: '' }, fits: (s, w) => COPIES[s.change] ? w.copies && w.copies === COPIES[s.change][0] : w.change === s.change, words: s => COPIES[s.change] ? COPIES[s.change][2] : `with ${s.change}`, others: s => COPIES[s.change] ? 'have it otherwise' : 'have another change', lifted: 'With any change' },
    { key: 'clinvar', on: s => s.clinvar, off: { clinvar: false }, fits: (_, w) => w.clinvar === null ? null : w.clinvar === 1, words: () => 'whose change ClinVar calls pathogenic or likely so', others: () => 'have a change that ClinVar does not call that', lifted: 'Whatever ClinVar says' },
    { key: 'age', on: aged, off: { from: null, to: null }, fits: (s, w) => w.ages.length ? w.ages.some(a => within(s, a)) : null, words: ages, others: () => 'were not', lifted: 'At any age' },
    { key: 'walks', on: s => s.walks, off: { walks: '' }, fits: (s, w) => w.walks === null || (s.walks === 'alone' && w.walks === 'aid not stated') ? null : ALONE.includes(w.walks) || (s.walks === 'yes' && HELPED.includes(w.walks)), words: s => WALKS[s.walks][1], others: () => 'do not', lifted: 'However they walk' },
  ];
  const asks = s => CONDITIONS.filter(c => c.on(s)), whom = s => asks(s).map(c => c.words(s)).join(', ');
  /* The value that counts: the first one from an age that the study takes. loose: also one without an age, for someone who may fit. The age of an event, such as the first steps, is not an age at a test, so it is not held against the ages of the study. */
  const valueOf = (s, w, loose = false) => visitsOf(s, w).find(v => !aged(s) || MEASURES.get(s.measure).event || (v.age === null ? loose : within(s, v.age))) || null;
  const familiesIn = some => uniq(some.map(x => (x.w || x).family)).length, papersIn = some => [...group(some, x => x.w.paper)].sort((a, b) => b[1].length - a[1].length || (a[0] < b[0] ? -1 : 1));
  /* The range that holds the middle of all such families in at least 95 of 100 samples: as many values are left out at each end as that allows. null where not even the lowest and the highest do. */
  function rangeOf(sorted) {
    const n = sorted.length; let k = 0, below = 0, ways = 1; while (k < n && 2 * (below + ways) / 2 ** n <= .05) { below += ways; k++; ways = ways * (n - k + 1) / k; }
    return k ? [sorted[k - 1], sorted[n - k]] : null;
  }
  function counted(s) {
    let now = PEOPLE; const on = asks(s), steps = on.map(c => { const said = now.map(w => c.fits(s, w)); now = now.filter((_, k) => said[k] === true); return { c, n: now.length, out: said.filter(x => x === false).length, silent: said.filter(x => x === null || x === undefined || x === '').length }; });
    const maybe = PEOPLE.filter(w => { const said = on.map(c => c.fits(s, w)); return said.every(x => x !== false) && said.some(x => x !== true); }), have = now.map(w => ({ w, v: valueOf(s, w) })).filter(x => x.v), perhaps = maybe.map(w => ({ w, v: valueOf(s, w, true) })).filter(x => x.v);
    const told = have.filter(x => x.v.number !== null), middles = [...group(told, x => x.w.family)].map(([, some]) => halfway(some.map(x => x.v.number))).sort((a, b) => a - b), again = have.filter(({ w }) => { const all = visitsOf(s, w).map(v => v.age).filter(a => a !== null); return all.length > 1 && Math.max(...all) - Math.min(...all) >= LATER; });
    return { state: s, measure: MEASURES.get(s.measure), steps, fitting: now, maybe, have, perhaps, families: familiesIn(have), papers: papersIn(have), middles, middle: middles.length ? halfway(middles) : null, range: rangeOf(middles), again };
  }

  // ---- in words
  const plainly = n => String(Number(n.toPrecision(3))), isNerve = m => m.measure === 'nerves';
  const valueIn = (m, n) => m.steps ? Number.isInteger(n) ? m.steps[n][1] : `between ${m.steps[Math.floor(n)][1]} and ${m.steps[Math.ceil(n)][1]}` : isNerve(m) && n === 0 ? 'no response' : plainly(n), withUnit = (m, n) => valueIn(m, n) + (m.steps || (isNerve(m) && n === 0) || !m.unit ? '' : ` ${m.unit}`);
  const span = (m, a, z) => a === z ? withUnit(m, a) : `${valueIn(m, a)} to ${withUnit(m, z)}`, people = n => many(n, 'person', 'people'), houses = n => many(n, 'family', 'families');
  /* The same in a sentence, where words stand in quotation marks. The ends of a range that fall between two steps go to the next one outside. */
  const inText = (m, n) => !m.steps ? (isNerve(m) && n === 0 ? '“no response”' : withUnit(m, n)) : Number.isInteger(n) ? `“${m.steps[n][1]}”` : `between ${inText(m, Math.floor(n))} and ${inText(m, Math.ceil(n))}`, ends = (m, [a, z]) => m.steps ? [Math.floor(a), Math.ceil(z)] : [a, z];
  /* What was found in a few words: each value where there are few, and else the lowest, the highest and, from nine families on, the middle. */
  function results(a) {
    const m = a.measure, all = a.have.map(x => x.v), n = all.map(v => v.number).filter(x => x !== null).sort((x, y) => x - y); if (!n.length) return uniq(all.map(v => v.words)).join('; ');
    if (m.steps) return m.steps.map(([, words], k) => [words, n.filter(x => x === k).length]).filter(x => x[1]).map(([words, k]) => `${k} ${words.replace(/^grade/, 'at grade')}`).join(', ');
    const none = isNerve(m) ? n.filter(x => x === 0).length : 0, some = n.slice(none); if (n.length <= 5) return [none && (none > 1 ? `${none} without a response` : 'no response'), some.map(plainly).join(', ') + (some.length && m.unit ? ` ${m.unit}` : '')].filter(Boolean).join(', ');
    return `${span(m, n[0], n.at(-1))}${a.range && a.families >= PLACED ? `, middle${/^\d/.test(valueIn(m, a.middle)) ? '' : ':'} ${valueIn(m, a.middle)}` : ''}`;
  }
  const titled = a => `${a.measure.name}: ${a.steps.length ? `people ${whom(a.state)}` : 'everyone with signs of the disease'}`;
  /* How many people and families are left without the paper that has the most of them. */
  const withoutMost = a => { const some = a.have.filter(x => x.w.paper !== a.papers[0]?.[0]); return { n: some.length, families: familiesIn(some) }; };
  /* How much the number of families can carry. The words for it are the same everywhere on this page. */
  function judged(a) {
    const { measure: m, families: f, have } = a;
    if (!m.visits.size) return ['none', 'No paper gives this for anyone with an NEFL change.', /^Nothing\. /.test(m.near) ? [...withLinks(m.near.slice(9)), '.'] : m.near && m.near !== 'Nothing' ? ['What comes nearest: ', ...withLinks(m.near), '.'] : ['No paper here mentions it.']];
    if (!have.length) return ['none', a.fitting.length ? 'Nobody who fits has a published value.' : 'Nobody on record fits.', [`This measure is published for ${people(m.visits.size)} here. ${a.steps.length > 1 ? 'Below you see who comes back when one condition goes.' : 'None of them fits what you chose.'}`]];
    if (f === 1) return ['few', 'Too few to mean anything.', [have.length > 1 ? `${have.length > 2 ? `All ${have.length}` : 'Both'} people belong to one family, and one family says nothing about the others.` : 'One person says nothing about the others.']];
    if (f < ROUGH) return ['few', 'Too few to mean anything.', [`Families count here and not people, because relatives are alike. Even if these ${spelled(f)} families had been picked by chance from all who fit, the span from the lowest to the highest would miss the middle of them all one time in ${2 ** (f - 1)}. Read each value by itself.`]];
    const not = 'But they were not: papers tend to describe severe and unusual cases.'; if (!a.range) return ['few', 'Too few to compare.', ['These results are words and not numbers.']];
    const [low, high] = ends(m, a.range), same = low === high, range = m.steps && !same ? `${inText(m, low)} to ${inText(m, high)}` : m.steps ? inText(m, low) : span(m, low, high);   // so alike that the range is one value
    if (f < PLACED) return ['rough', 'A rough picture, no more.', [same ? `All ${spelled(f)} families gave the same: ${range}. If they had been picked by chance from all who fit, the middle of them all would be the same (95% range). ${not}` : `If these ${spelled(f)} families had been picked by chance from all who fit, the middle of them all would lie somewhere from ${range} (95% range), which is the whole span that was seen. ${not}`]];
    const middle = `The middle of the ${f} families is ${inText(m, a.middle)}. If they had been picked by chance from all who fit, the middle of them all would ${same ? 'be the same' : `lie between ${m.steps || (isNerve(m) && low === 0) ? inText(m, low) : valueIn(m, low)} and ${inText(m, high)}`} (95% range). ${not}`, [most, some] = a.papers[0], left = withoutMost(a);
    if (left.families < ROUGH) return ['rough', 'This depends on one paper.', left.n ? [`${middle} ${some.length} of the ${have.length} people are from `, cite(most), `. Without it, ${houses(left.families).replace(/^\d/, d => spelled(Number(d)))} ${left.families === 1 ? 'is' : 'are'} left, too few to say where the middle lies.`] : [`${middle} All ${have.length} people are from `, cite(most), ', so this describes the patients of that paper. Whether others are alike is not known.']];
    return ['placed', 'Enough for a first estimate. Not enough to plan a trial.', [`${middle}${some.length * 2 > have.length ? ' More than half of these people are from one paper, so this says most about its patients.' : ''} A trial also has to know how much people change in a year.`]];
  }
  const spelled = n => ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine'][n] || String(n);
  /* Links in the words that come from Python, such as [Nghia 2025](https://...). */
  const withLinks = words => words.split(/(\[[^\]]*\]\([^)]*\))/).map(x => { const at = x.match(/^\[([^\]]*)\]\(([^)]*)\)$/); return at ? link(at[2], at[1]) : x; }).filter(Boolean);

  // ---- the picture
  /* One dot for each person: the age at the test, and the value. Rings are the others with this measure. A line leads from the first test of someone to the later ones. */
  function drawing(a, W) {
    const m = a.measure, BLUE = '#1d5fb4', small = W < 560, r = small ? 4 : 5, gap = 2 * r + 1, stepped = !!m.steps, chosen = new Set(a.have.map(x => x.w)), all = [...a.have.map(x => ({ ...x, mine: true })), ...PEOPLE.filter(w => !chosen.has(w) && m.visits.has(w.id)).map(w => ({ w, v: m.visits.get(w.id)[0], mine: false }))].filter(x => x.v.number !== null);
    const lost = all.some(x => x.v.age === null) ? (small ? 52 : 84) : 0, silent = isNerve(m) && all.some(x => x.v.number === 0), most = m.top ?? Math.max(...all.flatMap(x => visitsOf(a.state, x.w).map(v => v.number))), size = stepped ? 1 : { 36: 6, 28: 4, 44: 4, 8: 1 }[m.top] || tickOf(most, small ? 7 : 8), top = stepped ? m.steps.length - 1 : m.top || Math.max(1, Math.ceil(most / size - 1e-9)) * size;
    const L = stepped ? (small ? 84 : 106) : silent ? (small ? 46 : 62) : 40, T = 30, B = 46, H = small ? 330 : 380, low = silent ? 46 : 0, base = H - B - low, end = W - lost - 8, X = age => age === null ? W - lost / 2 : L + r + 3 + Math.min(age, 80) / 80 * (end - L - 2 * r - 6), Y = n => silent && n === 0 ? base + 4 + low / 2 : stepped ? base - 26 - n / top * (base - T - 52) : base - r - n / top * (base - T - 2 * r);
    const { svg, add } = draw(W, H, `${titled(a)}. ${people(a.have.length)} from ${houses(a.families)}.`), text = (x, y, words, o = {}) => add('text', { x, y, ...o }, words), marks = Array.from({ length: Math.round(top / size) + 1 }, (_, k) => k * size);
    if (a.range && a.families >= ROUGH) { const [one, two] = a.range.map(Y), deep = stepped ? 14 : 3; add('rect', { x: L, y: Math.min(one, two) - deep, width: end - L, height: Math.abs(one - two) + 2 * deep, fill: BLUE, opacity: .1 }); }
    for (const n of marks) { add('line', { x1: L, x2: W, y1: Y(n) + (silent && n === 0 ? base - r - Y(0) : 0), y2: Y(n) + (silent && n === 0 ? base - r - Y(0) : 0), class: 'rule' }); if (stepped) wrapped(m.steps[n][0], L - 8).forEach((words, k, every) => text(L - 10, Y(n) + 4.5 + 15 * (k - (every.length - 1) / 2), words, { 'text-anchor': 'end' })); else if (!(silent && n === 0)) text(L - 8, Y(n) + 4.5, plainly(n), { 'text-anchor': 'end' }); }
    if (silent) { add('line', { x1: L, x2: W, y1: base + 3, y2: base + 3, class: 'axis' }); text(L - 8, base + 21, 'No', { 'text-anchor': 'end' }); text(L - 8, base + 35, small ? 'resp.' : 'response', { 'text-anchor': 'end' }); }
    for (const age of small ? [0, 20, 40, 60, 80] : [0, 10, 20, 30, 40, 50, 60, 70, 80]) { add('line', { x1: X(age), x2: X(age), y1: T, y2: H - B, class: 'rule' }); text(X(age), H - B + 18, age, { 'text-anchor': 'middle' }); }
    add('line', { x1: L, x2: W, y1: H - B, y2: H - B, class: 'axis' }); text(end, H - 8, 'Age at the test, in years', { class: 'ink', 'text-anchor': 'end' }); if (lost) { add('line', { x1: end + 4, x2: end + 4, y1: T, y2: H - B, class: 'axis' }); text(W - lost / 2, H - B + 18, small ? 'no age' : 'age not given', { 'text-anchor': 'middle' }); }
    text(0, 14, [stepped ? 'Weakness' : isNerve(m) ? `Response in ${m.unit}` : /^[a-z]+$/.test(m.unit) ? cap(m.unit) : `In ${m.unit}`, m.worse ? (m.worse > 0 ? 'higher is worse' : 'lower is worse') : ''].filter(Boolean).join(', '), { class: 'ink' });
    const placed = [], sides = [0, 1, -1, 2, -2, 3, -3, 4, -4, 5, -5, 6, -6], tries = x => x.v.number === 0 && silent ? sides.slice(0, 5).flatMap(k => [0, 1, -1].map(l => [l * gap, k * gap / 2])) : stepped ? sides.map(k => [0, k * gap / 2]) : sides.slice(0, 5).flatMap(k => sides.slice(0, 5).map(l => [k * gap / 2, l * gap / 2])).sort((p, q) => Math.hypot(...p) - Math.hypot(...q));
    for (const x of all.sort((p, q) => q.mine - p.mine || (p.v.age ?? 999) - (q.v.age ?? 999) || p.v.number - q.v.number || (p.w.id < q.w.id ? -1 : 1))) {
      const cx = X(x.v.age), cy = Y(x.v.number), some = x.v.age === null ? tries(x).flatMap(([dx, dy]) => [0, gap, -gap, 2 * gap, -2 * gap].slice(0, small ? 3 : 5).map(far => [dx + far, dy])) : tries(x), clear = ([dx, dy]) => Math.min(99, ...placed.map(q => Math.hypot(q.x - cx - dx, q.y - cy - dy))), [dx, dy] = some.find(s => clear(s) >= gap - 2) || some.reduce((p, q) => clear(q) > clear(p) ? q : p); placed.push({ ...x, x: cx + dx, y: cy + dy });
    }
    const who = ({ w }, v) => `${w.change || 'Change not named'}${v.age === null ? '' : `, ${v.age < 2 ? `${Math.round(v.age * 12)} months` : `${plainly(v.age)} years`}`}: ${v.words}. ${paper(w.paper).name}`, dot = (x, v, cx, cy, big) => add('circle', { cx: cx.toFixed(1), cy: cy.toFixed(1), ...dotOrRing(big, x.mine ? BLUE : '#8c9baa', !x.mine), 'data-go': `person/${x.w.id}`, 'data-tip': who(x, v) });
    for (const x of placed.filter(x => x.mine)) { const later = visitsOf(a.state, x.w).filter(v => v !== x.v && v.age !== null && v.number !== null && x.v.age !== null && v.age > x.v.age); if (!later.length) continue; add('path', { d: `M${x.x.toFixed(1)} ${x.y.toFixed(1)}` + later.map(v => `L${X(v.age).toFixed(1)} ${Y(v.number).toFixed(1)}`).join(''), fill: 'none', stroke: BLUE, 'stroke-width': 1.5, opacity: .65 }); for (const v of later) dot(x, v, X(v.age), Y(v.number), r - 1.5); }
    for (const x of placed.sort((p, q) => p.mine - q.mine)) dot(x, x.v, x.x, x.y, r);
    if (a.range && a.families >= PLACED) { const y = Y(a.middle); add('line', { x1: L, x2: end, y1: y, y2: y, stroke: BLUE, 'stroke-width': 1.5, 'stroke-dasharray': '5 4', 'pointer-events': 'none' }); text(end - 5, y - 6, 'middle', { class: 'ink', 'text-anchor': 'end' }); }
    return svg;
  }

  // ---- the page
  const TURNED = 'The first age is higher than the last one. Turn them around.';
  const TRIES = [['N98S and the neuropathy score', 'change=N98S&measure=cmtns'], ['E396K and strength in the foot', 'change=E396K&measure=feet'], ['Children and the ulnar nerve', 'measure=ulnar-cmap&to=17'], ['Adults who walk, second version of the score', 'measure=cmtns2&from=18&walks=yes'], ['T88P and strength in the foot', 'change=T88P&measure=feet'], ['Both copies changed and the median nerve', 'change=both-copies&measure=median-cmap']];
  function page(_, asked) {
    const { state: first, strange } = read(asked), box = make('div', { cls: 'fits' }), out = make('div', { cls: 'found' }); let state = first, typed = false, a;
    const go = (change, age = false) => {   // ages are changed in small steps: only the first step is a new place to go back to
      const next = { ...state, ...change }, to = address(next); if (to === address(state) && location.hash.includes('?')) return;
      addressIs(to, !(age && typed)); typed = age; state = next; set(); show(true);
    };
    const pick = (key, label, groups, f) => make('label', {}, make('span', {}, label), make('select', { 'data-at': key, on: { change: e => f(e.target.value) } }, groups.map(([head, some]) => { const list = some.map(([v, words]) => make('option', { value: v }, words)); return head ? make('optgroup', { label: head }, list) : list; })));
    const years_ = (key, label) => make('input', { type: 'number', min: 0, max: 120, step: 1, inputmode: 'numeric', 'data-at': key, 'aria-label': label, on: { change: e => { if (e.target.reportValidity()) go({ [key]: e.target.value === '' ? null : Number(e.target.value) }, true); } } });   // the browser itself says what is wrong with -3 or 5.5
    const form = make('form', { cls: 'wanted', on: { submit: e => e.preventDefault() } },
      pick('change', 'Gene change', [['', [['', `Any change (${PEOPLE.length})`]]], [`By the copies of the gene (not stated for ${PEOPLE.filter(w => !w.copies).length})`, Object.entries(COPIES).map(([k, [one, name]]) => [k, `${name} (${PEOPLE.filter(w => w.copies === one).length})`])], ['One gene change', COUNTS.map(([c, n]) => [c, `${c} (${n})`])]], v => go({ change: v })),
      pick('measure', 'Measure', [...group([...MEASURES.values()], m => m.group)].map(([g, some]) => [g, some.map(m => [m.key, `${m.name} (${m.visits.size || 'nobody'})`])]), v => go({ measure: v })),
      make('button', { type: 'button', cls: 'unfold', 'aria-expanded': String(aged(first) || !!first.walks || first.clinvar), on: { click: e => e.target.setAttribute('aria-expanded', e.target.getAttribute('aria-expanded') === 'false') } }, 'Age, walking and ClinVar'),   // only on a phone, where the answer would else begin below the first screen
      make('div', { cls: 'folded' }, make('fieldset', {}, make('legend', {}, 'Age at the test'), make('span', {}, years_('from', 'Youngest age, in years'), ' to ', years_('to', 'Oldest age, in years'), ' years')),
        pick('walks', 'Walking', [['', [['', 'Any'], ...Object.entries(WALKS).map(([k, [name]]) => [k, name])]]], v => go({ walks: v })),
        make('label', { cls: 'tick' }, make('input', { type: 'checkbox', 'data-at': 'clinvar', on: { change: e => go({ clinvar: e.target.checked }) } }), ' Only changes that ClinVar calls pathogenic or likely so')));
    const set = () => { for (const k of ['change', 'measure', 'walks']) form.querySelector(`[data-at=${k}]`).value = state[k]; for (const k of ['from', 'to']) form.querySelector(`[data-at=${k}]`).value = state[k] ?? ''; form.querySelector('[data-at=clinvar]').checked = state.clinvar; };
    const button = (words, f, more = {}) => make('button', { type: 'button', cls: 'inline', on: { click: () => { f(); form.scrollIntoView({ block: 'nearest', behavior: 'instant' }); } }, ...more }, words);

    /* Everyone who fits, family by family. A full dot has a published value, a ring has none. */
    const dots = () => { const has = new Set(a.have.map(x => x.w)), all = [...group(a.fitting, w => w.family)].sort((p, q) => q[1].filter(w => has.has(w)).length - p[1].filter(w => has.has(w)).length || q[1].length - p[1].length || (p[0] < q[0] ? -1 : 1));
      return a.fitting.length > 0 && a.measure.visits.size > 0 && make('p', { cls: 'kins', role: 'img', 'aria-label': `${people(a.have.length)} with a value and ${a.fitting.length - a.have.length} without, in ${houses(all.length)}` }, all.map(([, some]) => make('span', {}, some.sort((p, q) => has.has(q) - has.has(p)).map(w => make('i', { cls: has.has(w) ? null : 'unfilled', 'data-tip': `${w.change || 'Change not named'}, ${paper(w.paper).name}${has.has(w) ? '' : '. No published value'}`, 'data-go': `person/${w.id}` })))), make('span', { cls: 'meant' }, a.have.length < a.fitting.length ? 'Each frame is a family, each dot a person. A ring has no published value.' : 'Each frame is a family, each dot a person.')); };
    const resting = () => {
      const ages_ = a.have.map(x => x.v.age), told = ages_.filter(x => x !== null), lost = ages_.length - told.length, [most] = a.papers, left = withoutMost(a), { event } = a.measure, silent = isNerve(a.measure) && a.have.filter(x => x.v.number === 0).length;
      return [
        ['Papers', a.papers.length === 1 ? [a.have.length > 1 ? 'All from one, ' : '', cite(most[0])] : [`${cap(spelled(a.papers.length))} papers. ${most[1].length} of the ${a.have.length} people are from `, cite(most[0]), `. Without it, ${people(left.n)} from ${houses(left.families)}`]],
        [event ? 'Age when it happened' : 'Age at the test', [told.length ? Math.min(...told) === Math.max(...told) ? old(told[0]) : `${old(Math.min(...told)).replace(/ years$/, '')} to ${old(Math.max(...told))}, middle ${old(halfway(told)).replace(/ years$/, '')}` : 'Not given', lost && told.length ? `. Not given for ${lost}` : '']],
        !event && ['Tested again a year or more later', a.again.length ? `${people(a.again.length)} from ${houses(familiesIn(a.again))}` : 'Nobody. How fast this changes is not on record for them'],
        silent > 0 && ['No response', `${silent} of ${a.have.length}. This test cannot show ${silent === 1 ? 'that one' : 'them'} getting worse`]].filter(Boolean);
    };
    const facts = () => a.have.length > 0 && make('dl', { cls: 'told' }, resting().map(([name, what]) => make('div', {}, make('dt', {}, name), make('dd', {}, what))));
    const unsaid = () => a.maybe.length > 0 && a.measure.visits.size > 0 && `${a.maybe.length} more may fit: the papers do not say. ${a.perhaps.length ? `${a.perhaps.length} of them ${a.perhaps.length === 1 ? 'has' : 'have'} a value.` : 'None of them has a value.'}`;
    /* What the signs in the chart stand for. */
    const legend = () => [['dot', '#1d5fb4', 'Fits'], a.measure.visits.size > a.have.length && ['ring', '#8c9baa', a.perhaps.length ? 'Has this measure, and does not fit or may not' : 'Has this measure, does not fit'], a.again.length > 0 && ['line', '#1d5fb4', 'Leads to later tests'], a.range && ['band', '#1d5fb4', '95% range for the middle']].filter(Boolean);
    const picture = () => { const [, head, words] = judged(a), answer = `${head} ${plainWords(words)}`; return onSheet({ label: titled(a), title: titled(a), under: `${plainWords(tally())} Each dot is one person, at the first age that fits.`, key: legend(), inner: drawing(a, SHEET), answer, limits: [...(a.have.length ? resting().filter(([name]) => name !== 'Papers' || !answer.includes(paper(a.papers[0][0]).name)).map(([name, what]) => `${name === 'Papers' && a.papers.length > 1 ? '' : `${name}: `}${plainWords(what)}.`) : []), unsaid()].filter(Boolean), beware: /unusual cases/.test(answer) ? '' : 'These are people described in papers, and severe or unusual cases are described more often. ' }); };
    const old = n => n < 2 ? `${Math.round(n * 12)} months` : `${plainly(n)} years`;
    const tally = () => a.measure.visits.size && a.fitting.length ? [make('b', {}, String(a.have.length)), a.fitting.length === 1 ? ' of the one person who fits' : ` of the ${a.fitting.length} people ${a.steps.length ? 'who fit' : 'with signs of the disease'}`, `${a.have.length === 1 || a.fitting.length === 1 ? ' has' : ' have'} a published value.`, a.have.length > 1 && ` They belong to ${houses(a.families)}.`] : [make('b', {}, '0'), ' people'];
    const verdict_ = () => { const [kind, head, words] = judged(a); return make('section', { cls: `judged ${kind}` }, make('p', { cls: 'tally' }, tally()), make('h2', {}, head), make('p', {}, words), unsaid() && make('p', { cls: 'small' }, unsaid())); };

    /* From everyone to the people with a value, and who comes back when one condition goes. */
    const steps = () => {
      const line = (n, words, more) => make('li', {}, make('p', {}, make('b', {}, String(n)), make('span', {}, words)), make('i', { style: `width:${n / PEOPLE.length * 100}%` }), make('small', {}, more)), all = [line(PEOPLE.length, 'have signs of the disease', 'Everyone counted here')];
      for (const { c, n, out: no, silent } of a.steps) { const freed = counted({ ...state, ...c.off }); all.push(line(n, c.words(state), [[no && `${no} ${c.others(state)}`, silent && `of ${silent} the papers do not say`].filter(Boolean).join(', ') || 'Nobody is left out', a.measure.visits.size > 0 && make('span', { cls: 'freed' }, button(c.lifted, () => go(c.off)), freed.have.length ? `: ${people(freed.have.length)} with a value, from ${houses(freed.families)}` : ': still nobody with a value')])); }
      all.push(line(a.have.length, 'have a published value', `${a.measure.name}. ${a.have.length === a.fitting.length ? 'All of them have one' : `${a.fitting.length - a.have.length} ${a.fitting.length - a.have.length === 1 ? 'has' : 'have'} none`}`)); return make('ol', { cls: 'sieve' }, all);
    };
    const one = () => grid([!D.changes[state.change] && ['Gene change', x => x.w.change ? link(at('change', x.w.change), x.w.change) : 'not named', { sort: x => x.w.change }], [a.measure.event ? 'Age when it happened' : 'Age at the test', x => x.v.age === null ? '' : old(x.v.age), { n: true, sort: x => x.v.age ?? '' }],
      ['Value', x => { const [place, to] = spots(x.w.id, x.v.part)[x.v.k]; return make('a', { cls: 'sourced', href: to, title: `In the paper: ${place}` }, x.v.words); }, { sort: x => x.v.number ?? '' }], ['As printed', x => x.v.printed], ['Later', x => visitsOf(state, x.w).filter(v => v !== x.v && v.age !== null && v.age > (x.v.age ?? 999)).map(v => `${v.words} at ${plainly(v.age)}`).join(', ')],
      ['Walks', x => x.w.walks], ['Person', x => link(at('person', x.w.id), x.w.id), { cls: 'whole' }], ['Paper', x => cite(x.w.paper), { sort: x => paper(x.w.paper).name }]].filter(Boolean), [...a.have].sort((p, q) => (p.v.age ?? 999) - (q.v.age ?? 999) || (p.w.id < q.w.id ? -1 : 1)), { trim: true, filter: false, count: false, label: '' });
    /* The same people with the other measures, and the same measure with the other gene changes. Each row can be chosen. */
    const beside = (head, rows) => make('div', { cls: 'scroll' }, make('table', { cls: 'tallies' }, make('thead', {}, make('tr', {}, make('th', { scope: 'col' }, head), make('th', { scope: 'col', cls: 'n' }, 'People'), make('th', { scope: 'col', cls: 'n' }, 'Families'), make('th', { scope: 'col' }, 'What was found'))),
      make('tbody', {}, rows.map(({ name, b, to, here }) => make('tr', { cls: [here && 'on', b.families < ROUGH && 'thin'].filter(Boolean).join(' ') || null }, make('th', { scope: 'row' }, here ? name : button(name, () => go(to))), make('td', { cls: 'n' }, String(b.have.length)), make('td', { cls: 'n' }, String(b.families)), make('td', {}, results(b)))))));
    const others = () => {
      const list = [...MEASURES.values()].map(m => ({ name: m.name, b: counted({ ...state, measure: m.key }), to: { measure: m.key }, here: m.key === state.measure })), some = list.filter(x => x.b.have.length), none = list.filter(x => !x.b.have.length);
      const changes = COUNTS.map(([c]) => ({ name: c, b: counted({ ...state, change: c }), to: { change: c }, here: c === state.change })).filter(x => x.b.have.length).sort((p, q) => q.b.families - p.b.families || q.b.have.length - p.b.have.length);
      return [make('h2', { id: 'other-measures' }, state.change || a.steps.length ? 'The same people, other measures' : 'Everyone, every measure'), some.length ? beside('Measure', some) : make('p', {}, 'No measure has a value for anyone who fits.'), none.length > 0 && some.length > 0 && make('p', { cls: 'small' }, `Nobody who fits has a value for: ${none.map(x => x.name).join('; ')}.`),
        changes.length > 0 && make('h2', { id: 'other-changes' }, 'The same measure, by gene change'), changes.length > 0 && beside('Gene change', changes), make('p', { cls: 'small' }, `Gray: fewer than ${spelled(ROUGH)} families.`)];
    };
    const reading = () => make('details', { cls: 'reading' }, make('summary', {}, 'How to read this page'), [
      ['Who is here', ['People described in papers. They are not waiting for a study, and nobody can be found or reached through this page.', 'Who ends up in a paper is not chance. Severe and unusual cases are described more often, and one clinic can fill most of a table. So a range that is right for families picked by chance says less here.',
        `${cap(spelled(PEOPLE.filter(w => PERSON(w.id).repeat === 'maybe').length))} of the ${PEOPLE.length} people may be the same as someone in another paper. They are counted until that is known.`]],
      ['Who fits', ['A condition keeps the people whose papers say that they fit. Where a paper does not say it, the person is counted apart, as someone who may fit. So is someone of whom a paper only says that they walk, where a study wants people who walk without an aid.',
        'Someone fits an age when a paper tested or examined them at that age. “17 years” takes everyone up to the 18th birthday.', 'How someone walks is what the papers said last. It can be later than the test.', `ClinVar was read on ${D.clinvarRead}.`]],
      ['What counts as a value', ['The first one from an age that fits. Where the paper does not give the age at the test, the age at the examination stands for it. An event, such as the first steps, counts whatever ages you choose.',
        'Strength is one step for each person, and the weakest muscle of the hand or foot decides. The last step means that muscles of the upper arm or thigh are weak as well.',
        'A nerve that gave no response counts as zero. Where a paper says that no nerve of feeling answered, that counts for each of them. Of two sides the mean counts, of a range its middle, and “>6” counts as 6. One paper, Kulsirichawaroj 2024, prints no units for its nerve results, and the usual ones are taken.',
        'The neuropathy score in “any version”, and the examination score, take every version together. The second version was changed in places, so its points are not quite the same.',
        ['Results that papers print only for a group are not here. They are on the page ', link('#/baseline?at=measured-in-a-group-only', 'Is there a baseline for a trial?'), ', which also says what counts as a value.']]],
      ['How far the numbers carry', ['Relatives are alike, so each family counts once in the middle and in the ranges, with the middle value of its members. From six families on, the lowest and the highest hold the true middle in at least 95 of 100 samples. From nine on, a narrower range does, and only then does this page name a middle.']],
      ['What you choose', ['It stays in your browser and in the address. It is not sent or counted.']],
    ].map(([head, all]) => [make('h3', {}, head), make('ul', {}, all.map(words => make('li', {}, words)))]));
    const numbers = () => [['record_id', 'change', 'family_key', 'source_id', 'paper', 'measure', 'age_years', 'age_is_of', 'value', 'value_number', 'as_printed', 'walking', 'place_in_the_paper', 'link', 'dataset_version', 'this_view'], ...a.have.map(({ w, v }) => [w.id, w.change, w.family, w.paper, paper(w.paper).name, a.measure.name, v.age, v.age === null ? '' : a.measure.event ? 'the event' : v.own ? 'the test' : 'the examination', v.words, v.number, v.printed, w.walks, ...spots(w.id, v.part)[v.k], D.version, onSite(address(state))])];

    function show(moved) {
      a = counted(state); const wrong = state.from !== null && state.to !== null && state.from > state.to, drawn = !a.measure.event && a.have.some(x => x.v.number !== null);
      out.replaceChildren(...[strange.length > 0 && !moved && make('p', { cls: 'wrong' }, `The link names ${listing(strange.slice(0, 3).map(v => `“${v.slice(0, 40)}”`))}, which cannot be used here.`), wrong ? make('p', { cls: 'wrong' }, TURNED) : [make('p', { cls: 'note on-paper' }, `${titled(a)}.`), verdict_(), dots(), facts(),
        drawn && make('figure', {}, make('figcaption', {}, a.measure.name, make('span', {}, a.steps.length ? `People ${whom(state)}` : 'Everyone with signs of the disease')), make('p', { cls: 'key' }, legend().map(([shape, color, words]) => make('span', {}, make('i', shape === 'line' ? { cls: 'later' } : shape === 'band' ? { cls: 'band' } : { style: shape === 'dot' ? `background:${color}` : `border:2px solid ${color}` }), words))), drawing(a, Math.max(300, Math.min(box.clientWidth || main.clientWidth || 900, 900)))),
        a.have.length > 0 && make('div', { cls: 'actions' }, drawn && [make('button', { type: 'button', on: { click: () => keepPicture(picture(), 'cmt2e-fit', true) } }, 'Picture for slides (PNG)'), make('button', { type: 'button', on: { click: () => keepPicture(picture(), 'cmt2e-fit', false) } }, 'Picture (SVG)')], make('button', { type: 'button', on: { click: () => save('cmt2e-fit.csv', numbers()) } }, 'Numbers (CSV)'), copyButton('Copy a link to this view', () => onSite(address(state))), copyButton('Copy the sources', () => sourcesOf(a.papers.map(([id]) => id)))),
        make('h2', { id: 'steps' }, 'From everyone to these people'), steps(), a.have.length > 0 && make('details', { open: a.have.length <= 12 }, make('summary', {}, a.have.length === 1 ? 'The person with a value' : `The ${a.have.length} people with a value, one by one`), one()), ...others()], reading()].flat(9).filter(Boolean)); sideways(out);
      if (moved) say(wrong ? TURNED : `${titled(a)}. ${judged(a)[1]} ${people(a.have.length)} from ${houses(a.families)}.`);
    }
    box.append(form, make('p', { cls: 'tries' }, 'Try', TRIES.map(([words, query]) => button(words, () => go(read(new URLSearchParams(query)).state)))), out); set(); setTimeout(() => { if (box.isConnected) show(false); }); show(false);
    return [make('h1', {}, 'How many people on record would fit a study?'), make('p', { cls: 'lead' }, 'Choose a gene change and a measure. You see how many people described in papers would fit, how many of them have a published value, and when that is too few to learn from. Nobody can be found or reached through this page.'), box];
  }
  /* Whether the list of gene changes has this one, and anyone with it has a value. */
  const has = change => COUNTS.some(([c]) => c === change) && PEOPLE.some(w => w.change === change && [...MEASURES.values()].some(m => m.visits.has(w.id)));
  /* On paper the rules are part of the page. */
  addEventListener('beforeprint', () => { for (const d of document.querySelectorAll('.reading:not([open])')) { d.open = true; d.dataset.paper = ''; } });
  addEventListener('afterprint', () => { for (const d of document.querySelectorAll('[data-paper]')) { d.open = false; delete d.dataset.paper; } });
  return { page, read, address, counted, has, START, valueOf, judged, found: results, drawing, titled, MEASURES, PEOPLE };
})();
