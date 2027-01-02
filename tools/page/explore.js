/* Explore the people: keep some of them, step by step, and arrange them by anything that the papers say. The address keeps every choice, so a view can be sent as a link:
   #/explore?change=N98S&sign=hearing_loss&by=sign&color=onset&as=shares. A choice has the same name as on the page People. no-change=T88P keeps everyone but them, and not=tremor the people who are said not to have it.
   Each person counts once. The groups come from tools/explorer.py, by way of D.explore, and the signs from the records. tools/compare_explorer.py counts the same once more. */
const explorer = (() => {
  const X = D.explore, PEOPLE = X.ids.map(PERSON), AT = new Map(X.ids.map((id, i) => [id, i])), EVERY = PEOPLE.map((_, i) => i), WAYS = new Map();
  const noun = k => k === 'romberg_sign' ? 'a positive Romberg test' : LISTED.get(k)?.noun || low(GROUPED[k] || k), setOf = f => new Set(EVERY.filter(f));
  /* One way to arrange people. states: for each group its name in the address, its name, and the words for who is in it. holds: who is in each. lacks: for a sign, who is said not to have it. told: of whom the papers say anything.
     both: one more choice narrows, where it widens for the other ways. open: where the papers say nothing, it may still be so. sized: the largest group first.
     vague: groups that are not exact, such as those who walk, without a word on help. may: for each group, who of them could belong to it, so that for these the papers do not say. */
  for (const w of X.ways) {
    const holds = w.states.map((_, k) => setOf(i => w.many ? w.values[i]?.includes(k) : w.values[i] === k)), vague = new Map(w.vague || []);
    WAYS.set(w.key, { ...w, single: !w.many, holds, vague, may: w.states.map((_, k) => new Set([...vague].flatMap(([v, some]) => some.includes(k) ? [...holds[v]] : []))), told: setOf(i => w.values[i] !== null) });
  }
  for (const [key, name, list] of [['sign', 'Signs', D.mainSigns], ['term', 'Every sign, in standard terms (HPO)', SIGNS.map(([t]) => [t, t])]])
    WAYS.set(key, { key, name, part: 'Signs', sign: true, both: true, sized: true, silent: 'The papers name none of these', states: list.map(([k, label]) => OWN_WORDS[k] ? [k, label, ...OWN_WORDS[k].map(words => 'who ' + words)] : [k, label, 'with ' + noun(k), 'said not to have ' + noun(k)]),
      holds: list.map(([k]) => setOf(i => hasSign(PEOPLE[i], k))), lacks: list.map(([k]) => setOf(i => lacksSign(PEOPLE[i], k))) });
  const ORDER = 'change sign onset walks type has region kind copies came clinvar sex country term knee ankle examined years ill illness disease hands feet score help lab paper'.split(' '), FIRST = ORDER.slice(0, 6), FEW = 5;   // FEW: under so many people there is no share

  // ---- colors
  const BLUES = [['#84b9f3', '#3f7fd0'], ['#3f8ae0'], ['#1c5ab0'], ['#092a5a']], UNTOLD = ['#e3e8ed', '#b0bbc6'], ramp = n => n === 3 ? [BLUES[0], BLUES[2], BLUES[3]] : BLUES.slice(0, n), JERKS = [BLUES[3], BLUES[1], ['#d5e2f0', '#6f8fb0'], ['#b4530a']];
  const TONES = { onset: [...ramp(4).reverse(), ['#b9c6d3', '#6d7c8b']], examined: ramp(4), years: ramp(4), score: ramp(3), hands: ramp(4), feet: ramp(4), knee: JERKS, ankle: JERKS, ill: [['#1d5fb4'], ['#1f7d5c'], UNTOLD], walks: [['#c9d8e8', '#6f8fb0'], ['#8fb9e3', '#4f7fae'], ['#4a8fd4'], ['#123a6b'], ['#f3e3b8', '#9a8040']] };
  const MOST = 5, HUED = [...SIDES, '#8a6d00'], COLORED = ORDER.filter(k => WAYS.get(k).single), FEWER = COLORED.filter(k => WAYS.get(k).states.length > MOST), here = (w, people) => w.states.map((_, k) => k).filter(k => people.some(i => w.holds[k].has(i)));
  /* The color of each person. A sign has two, for those who have it and those who are said not to. Of gene changes, papers and names of the disease there are too many, unless the people here have no more than five of them (MOST). */
  function colors(key, people) {
    const w = WAYS.get(key), k = w ? -1 : WAYS.get('sign').states.findIndex(s => s[0] === key); if (key === 'none' || (!w && k < 0)) return null;
    if (!w) { const S = WAYS.get('sign'), [, name, has, not] = S.states[k]; return { name, values: ['yes', 'no'], groups: [[cap(has), SIDES[0]], [cap(not), SIDES[1]]], of: i => S.holds[k].has(i) ? 0 : S.lacks[k].has(i) ? 1 : 2 }; }
    const some = FEWER.includes(key) ? here(w, people) : w.states.map((_, n) => n), tones = TONES[key] || HUED.map(c => [c]); if (some.length > MOST) return null;
    return { name: w.name, values: some.map(n => w.states[n][0]), groups: some.map((k, n) => [w.states[k][1], ...tones[n]]), of: i => w.told.has(i) ? some.indexOf(w.values[i]) : some.length };
  }

  // ---- the choices, and the address that keeps them
  /* One more group in the steps. Where nobody can be in two groups, such as two gene changes, it is added to the step that is there already. */
  const withOne = (steps, w, k, not = false) => { const own = !w.both && steps.find(s => s.w === w && s.not === not); return own ? steps.map(s => s === own && !s.at.includes(k) ? { ...s, at: [...s.at, k] } : s) : steps.some(s => s.w === w && s.not === not && s.at[0] === k) ? steps : [...steps, { w, at: [k], not }]; };
  const without = (steps, w, k) => steps.flatMap(s => s.w !== w || s.not || !s.at.includes(k) ? [s] : s.at.length > 1 ? [{ ...s, at: s.at.filter(x => x !== k) }] : []);
  function read(asked) {
    const strange = [], state = { steps: [], by: 'change', color: 'onset', as: 'dots' };
    for (const [key, value] of asked) {
      if (!value || key === 'at') continue;
      if (['by', 'color', 'as'].includes(key)) { if (key === 'by' ? WAYS.has(value) : key === 'color' ? value === 'none' || COLORED.includes(value) || GROUPED[value] : ['dots', 'shares', 'table'].includes(value)) state[key] = value; else strange.push(value); continue; }
      const not = key === 'not' || key.startsWith('no-'), name = key === 'not' || key === 'also' ? 'sign' : key.replace(/^no-/, ''), found = (name === 'sign' ? ['sign', 'term'] : [name]).map(n => WAYS.get(n)).map(w => w && { w, k: w.states.findIndex(s => s[0] === value) }).find(x => x && x.k >= 0);
      if (!found || (not && found.w.open)) strange.push(value); else state.steps = withOne(state.steps, found.w, found.k, not);
    }
    return { state, strange };
  }
  /* The same people as on the page People, where every filter there has a step here. */
  const from = filters => { const { state, strange } = read(Object.entries(filters).filter(([, v]) => v).map(([k, v]) => k === 'denovo' ? ['came', v] : [k, v])); return strange.length ? null : address({ ...state, by: 'sign' }); };
  function address({ steps, by, color, as }) {
    const all = new URLSearchParams(); for (const { w, at, not } of steps) for (const k of at) all.append(w.sign ? not ? 'not' : 'sign' : (not ? 'no-' : '') + w.key, w.states[k][0]);
    if (by !== 'change') all.append('by', by); if (color !== 'onset') all.append('color', color); if (as !== 'dots') all.append('as', as); const words = all.toString(); return '#/explore' + (words && '?' + words);
  }

  // ---- who is where
  /* Whether someone stays in a step: true, false, or null where the papers do not say. */
  const says = ({ w, at, not }, i) => {
    if (w.sign) return w.holds[at[0]].has(i) ? !not : w.lacks[at[0]].has(i) ? not : null;
    const here = at.some(k => w.holds[k].has(i)); return !w.told.has(i) || (!here && (w.open || at.some(k => w.may[k].has(i)))) ? null : here !== not;
  };
  /* Everyone beside a group: who stays in every step, who is said not to fit in one of them (beyond), and of whom the papers do not say it (unsure). Only the second are fair to compare with. */
  const split = steps => { const all = EVERY.map(i => steps.map(s => says(s, i))), some = f => EVERY.filter(i => f(all[i])); return { within: some(x => x.every(y => y)), beyond: some(x => x.includes(false)), unsure: some(x => x.includes(null) && !x.includes(false)) }; };
  const familiesOf = people => uniq(people.map(i => PEOPLE[i].analysis.family_key)).length, papersOf = people => [...group(people, i => PEOPLE[i].paper)].sort((a, b) => b[1].length - a[1].length || (a[0] < b[0] ? -1 : 1));
  /* Everything that a view shows, from its choices. The page, the picture, the files and the tests all take it from here. */
  function sorted(state) {
    let now = EVERY; const steps = state.steps.map(step => { const before = now, said = before.map(i => says(step, i)); now = before.filter((_, n) => said[n]); return { ...step, before: before.length, n: now.length, out: said.filter(x => x === false).length, silent: said.filter(x => x === null).length }; });
    const people = now, w = WAYS.get(state.by), own = w.both ? null : steps.find(s => s.w === w && !s.not), around = steps.filter(s => s !== own), { within: shown, beyond: others, unsure } = split(around), tone = colors(state.color, shown);   // where the people are arranged by what one step chose, the other groups stay in sight, and the chosen one is marked
    const of = (k, some) => w.sign ? some.filter(i => w.holds[k].has(i) || w.lacks[k].has(i)).length : w.open ? some.length : some.filter(i => w.told.has(i) && !w.may[k].has(i)).length, order = some => [...some].sort((a, b) => (tone ? tone.of(a) - tone.of(b) : 0) || (PEOPLE[a].analysis.family_key < PEOPLE[b].analysis.family_key ? -1 : PEOPLE[a].analysis.family_key > PEOPLE[b].analysis.family_key ? 1 : a - b));
    let rows = w.states.map(([value, name, words, not], k) => ({ k, value, name, words, not, yes: order(shown.filter(i => w.holds[k].has(i))), no: w.sign ? order(shown.filter(i => w.lacks[k].has(i))) : [], of: of(k, shown), theirs: others.filter(i => w.holds[k].has(i)).length, ofThem: of(k, others), vague: !!w.vague?.has(k), on: state.steps.some(s => s.w === w && !s.not && s.at.includes(k)) }));
    if (w.sized) rows = rows.filter(r => r.yes.length + r.no.length).sort((a, b) => b.yes.length - a.yes.length || b.no.length - a.no.length || a.k - b.k);
    return { state, steps, people, w, own, around, shown, others, unsure, tone, rows, rest: order(shown.filter(i => !w.holds.some(h => h.has(i)) && !w.lacks?.some(h => h.has(i)))), families: familiesOf(people), papers: papersOf(people) };
  }

  /* How many people of a row have one color (k), or any (null). Of a sign also how many there are whose papers speak of it. */
  const cellOf = ({ tone, w }, r, k) => { const inside = i => k === null || Math.min(tone.of(i), tone.groups.length) === k, yes = r.yes.filter(inside).length; return [yes, w.sign && !r.quiet ? yes + r.no.filter(inside).length : r.yes.length]; };

  // ---- in words
  const plural = (words, n) => n === 1 ? words : words.replace(/^((?:all but those )?who )(is|has|walks)\b/, (_, a, b) => a + { is: 'are', has: 'have', walks: 'walk' }[b]).replace(', or is in bed', ', or are in bed').replace('the paper says', 'the papers say');
  /* “with N98S or E396K”: the words that several groups begin with are said once. */
  const anyOf = list => { const parts = list.map(w => w.split(' ')); let n = 0; while (list.length > 1 && parts.every(p => p.length > n + 1 && p[n] === parts[0][n])) n++; return [...parts[0].slice(0, n), listing(parts.map(p => p.slice(n).join(' ')), 'or')].join(' '); };
  const wordsOf = ({ w, at, not }, n = 2) => plural((not && !w.sign ? 'all but those ' : '') + anyOf(at.map(k => w.states[k][w.sign && not ? 3 : 2])), not && !w.sign ? 2 : n);
  /* “ with N98S and with hearing loss, all but those from Mul 2020”. */
  const whom = (steps, n) => { const turned = s => s.not && !s.w.sign, last = s => turned(s) ? 2 : /^(with|from) /.test(wordsOf(s, n)) ? 0 : 1, all = [...steps].sort((a, b) => last(a) - last(b)); return all.map((s, k) => (turned(s) ? ', ' : k ? ' and ' : ' ') + wordsOf(s, n)).join(''); };
  const BY = { sign: 'sign', term: 'sign, in standard terms', ill: 'whether they have signs of the disease', onset: 'the age when it began', has: 'what was measured', help: 'the help they have had', score: 'CMT neuropathy score', clinvar: 'class in ClinVar' }, by = w => BY[w.key] || low(w.name);
  const HUE = { copies: 'how many copies are changed', came: 'whether the change is new or inherited', ill: BY.ill, illness: 'what the paper mainly describes', walks: 'how they walk', onset: BY.onset }, hue = key => WAYS.has(key) ? HUE[key] || 'the ' + by(WAYS.get(key)) : plural(WAYS.get('sign').states.find(s => s[0] === key)[2].replace(/^with /, 'who has '), 1);
  const titleOf = (m, steps = m.around, n = m.shown.length) => `${many(n, 'person', 'people')}${whom(steps, n)}, by ${by(m.w)}`;
  /* What is known of the people who do not belong to a group: “are said not to have hearing loss”. */
  const beyondSay = ([s, ...more], n = 2) => { const is = n === 1 ? 'is' : 'are'; if (more.length || !s.w.sign) return `${is} said not to fit`; const words = s.w.states[s.at[0]][s.not ? 2 : 3]; return words.startsWith('who ') ? words.slice(4) : s.not ? words.replace(/^with /, n === 1 ? 'has ' : 'have ') : `${is} ${words}`; };
  const bySign = steps => steps.length === 1 && !!steps[0].w.sign, beyondName = (steps, unsure) => !unsure ? 'Everyone else' : !bySign(steps) ? 'The others' : cap(steps[0].w.states[steps[0].at[0]][steps[0].not ? 2 : 3].replace(/^who /, ''));
  const whoIs = i => { const p = PEOPLE[i], a = p.analysis, age = began(p); return [D.changes[p.change] ? p.change : 'Change not named', [age && `began at ${age}`, a.age_at_exam_years && `examined at ${a.age_at_exam_years}`, a.walking && (a.walking === 'aid not stated' ? 'walks' : a.walking === 'wheelchair or bed' ? 'in a wheelchair or in bed' : `walks ${a.walking}`)].filter(Boolean).join(', '), paper(p.paper).name].filter(Boolean).join('; '); };
  /* Whom a step left behind. */
  const leftBehind = ({ w, at, not, out, silent }) => {
    const own = w.sign && OWN_WORDS[w.states[at[0]][0]], those = !out ? '' : own ? `${out} ${own[not ? 0 : 1]}.` : w.sign ? `${out} ${not ? out === 1 ? 'has it' : 'have it' : out === 1 ? 'is said not to have it' : 'are said not to have it'}.` : `${out} ${out === 1 ? 'other' : 'others'}.`;
    return [those, silent && (w.open ? `For the other ${silent} the papers name no such help.` : w.key === 'clinvar' ? `${silent} could not be looked up.` : w.gene ? `For ${silent} the paper does not name the change.` : `For ${silent} the papers do not say.`)].filter(Boolean).join(' ');
  };
  /* What makes a group weaker than its number looks. */
  function careful({ steps, people, families, papers }) {
    const n = people.length, notes = [], [[id, most] = [0, []]] = papers, kin = [...group(people, i => PEOPLE[i].analysis.family_key).values()].sort((a, b) => b.length - a.length)[0]; if (!steps.length || !n) return notes;
    if (n < FEW || families < 3) notes.push(`${n === 1 ? 'This is one person' : `These are only ${n} people from ${many(families, 'family', 'families')}`}. That is too few to speak of a pattern.`);
    if (papers.length === 1 && n > 1) notes.push(`All ${n} are from one paper, ${paper(id).name}.`); else if (n >= FEW && most.length > n / 2) notes.push(`${most.length} of the ${n} are from one paper, ${paper(id).name}.`);
    if (n >= FEW && families > 1 && kin.length > n / 2) notes.push(`${kin.length} of the ${n} are relatives.`);
    const twice = people.filter(i => PEOPLE[i].repeat === 'maybe').length, trees = people.filter(i => treeOnly(PEOPLE[i])).length, some = x => x === n ? `all ${n}` : `${x} of the ${n}`; if (twice) notes.push(n === 1 ? 'Another paper may describe the same person.' : `For ${some(twice)}, another paper may describe the same person.`);
    if (trees) notes.push(n === 1 ? 'This person is known only from a family tree.' : `${cap(some(trees))} ${trees === 1 ? 'is' : 'are'} known only from a family tree.`); return notes;
  }
  const figureOf = m => m.own ? { steps: m.around, people: m.shown, families: familiesOf(m.shown), papers: papersOf(m.shown) } : m;   // the people in the picture: where one group is marked, the others are in it too

  // ---- these people beside the others
  /* The others are those who are said not to fit. Someone of whom the papers do not say it may well fit, so to count that person with the others would only show which papers looked.
     The engine of the chart page knows its groups by name, so this one gets a name for as long as it is asked about. These people are blue there and the others gray, as in the bars. */
  const OTHERS = '#8b98a5', among = (steps, f) => {
    const { within, beyond, unsure } = split(steps), side = new Map([...within.map(i => [i, 0]), ...beyond.map(i => [i, 1])]), hues = HUES.splice(0, 2, OTHERS, SIDES[0]); LISTED.set('chosen', { key: 'chosen', part: 'Who they are', name: 'Group', kind: 'kinds', states: [['yes', 'These people', 'in this group'], ['no', beyondName(steps, unsure.length), 'outside it']], values: CHART.ids.map(id => side.get(AT.get(id)) ?? null) });
    try { return f(); } finally { LISTED.delete('chosen'); HUES.splice(0, 2, ...hues); }
  };
  /* Every result that the chart page can show, compared between these people and the others, all of them with signs of the disease. What the group was chosen by is left out, and so is what goes along with it because of the way it is made. */
  function setsApart({ steps }) {
    const keys = steps.flatMap(({ w, at }) => w.sign ? [w.states[at[0]][0], ...(X.tied[w.states[at[0]][0]] || [])] : [w.of, ...({ disease: ['illness', 'neuropathy_group'] }[w.key] || [])]).filter(Boolean), gene = steps.some(s => s.w.gene);
    const near = CHART.variables.filter(v => canShow(v) && v.key !== 'onset_group' && !keys.some(k => k === v.key || madeTogether(k, v.key)) && !(gene && CHART.gene.includes(v.key)));
    return among(steps, () => near.flatMap(v => weighed(work(chosenBy(v)), v).filter(x => v.key !== 'inheritance_group' || x.c.name === 'Recessive')).sort(clearFirst));   // whether a change is new stands in “New or inherited” already, of more people
  }
  const chosenBy = v => ({ show: v.key, by: 'chosen', pick: 'yes', against: null, only: [], except: [], without: [] });

  // ---- the picture, to save
  /* The columns of the table, one for each color, and what stands in a cell: the words, and how dark it is. A cell is shaded by its share of the row, or for a sign by the share of those who have it, where the papers say so of five people or more. */
  const columnsOf = ({ tone, shown }) => tone ? [...tone.groups.map(([name], k) => [name, k]), ...(shown.some(i => tone.of(i) >= tone.groups.length) ? [['Not told', tone.groups.length]] : [])] : [];
  const inCell = (m, r, k) => { const [yes, of] = cellOf(m, r, k), ofSign = m.w.sign && !r.quiet; return [ofSign ? of ? `${yes} of ${of}` : '—' : String(yes), k !== null && yes && of >= FEW && !(m.w.sign && r.quiet) ? yes / of * .42 : 0]; };
  /* It shows what is on the page: dots, bars or the table. The row that was chosen is marked, and the dots of the others are paler. */
  function picture(m) {
    const W = 960, pad = 28, left = 236, { svg, add } = draw(W, 100, titleOf(m)), text = (x, y, words, size, a = {}) => add('text', { x, y, style: `font-size:${size}px;${a.bold ? 'font-weight:700;' : ''}`, class: a.soft ? '' : 'ink', ...(a.end || a.middle ? { 'text-anchor': a.end ? 'end' : 'middle' } : {}) }, words); let y = 14, pale = false;
    const back = add('rect', { x: 0, y: 0, width: W, height: 100, fill: '#fff' }), write = (words, size, a = {}) => { for (const line of wrapped(words, (W - 2 * pad) * 13 / size, a.bold ? 700 : 400)) { y += size * 1.35; text(pad, y, line, size, a); } }, { as, color } = m.state, shares = as === 'shares', inTable = as === 'table', { tone, w, own } = m;
    const dot = (x, y, [fill, edge = fill], ring) => add('circle', { cx: x, cy: y, r: ring ? 4.8 : 5.6, fill: ring ? '#fff' : fill, stroke: edge, 'stroke-width': ring ? 2.2 : 1, ...(pale ? { opacity: .4 } : {}) });
    write(titleOf(m), 23, { bold: true }); y += 3; write(under(m), 15, { soft: true }); y += inTable ? 8 : 24; let x = pad;
    if (!inTable) for (const [words, tones, ring] of legend(m)) { const long = widthOf(words) * 14.5 / 13; if (x > pad && x + 18 + long > W - pad) { x = pad; y += 22; } dot(x + 6, y - 5, tones, ring); text(x + 18, y, words, 14.5); x += 44 + long; }
    y += 12; const from = pad + left + (shares ? 92 : 46), fit = Math.floor((W - pad - from - 92) / 14.5), full = W - pad - from - 14, cols = inTable ? columnsOf(m) : [], wide = (W - 2 * pad - left) / (cols.length + 2), edge = c => pad + left + (c + 1) * wide - 8;
    if (shares) { y += 12; for (const at of [0, .5, 1]) text(from + full * at, y, `${at * 100}%`, 12, { soft: true, middle: true }); y += 6; }
    if (inTable) {
      const heads = ['People', ...cols.map(c => c[0]), 'Families'].map(words => wrapped(words, (wide - 14) * 13 / 12.5)), most = Math.max(...heads.map(h => h.length)); if (tone) { y += 8; text(pad + left + wide * (1 + cols.length / 2), y, cap(hue(color).replace(/^the /, '')), 12.5, { soft: true, middle: true }); y += 4; }
      heads.forEach((lines, c) => lines.forEach((line, k) => text(edge(c), y + 15 + (k + most - lines.length) * 16, line, 12.5, { soft: true, end: true }))); y += most * 16 + 8;
    }
    for (const r of [...m.rows.filter(r => (r.yes.length + r.no.length || !w.sized) && !(shares && r.vague)), ...(m.rest.length && !shares ? [{ name: quiet(w), yes: m.rest, no: [], quiet: true }] : [])]) {
      const lines = wrapped(r.name, left - 10), dots = [...r.yes.map(i => [i, false]), ...r.no.map(i => [i, true])], high = Math.max(lines.length * 17, inTable ? 17 : shares ? m.others.length ? 26 : 16 : Math.ceil(dots.length / fit) * 15) + 9; pale = own && !r.on;
      if (r.on) { add('rect', { x: pad - 12, y, width: W - 2 * pad + 24, height: high, fill: '#e3eefa' }); add('rect', { x: pad - 12, y, width: 4, height: high, fill: SIDES[0] }); } add('line', { x1: pad, x2: W - pad, y1: y, y2: y, class: 'rule' });
      if (inTable) [null, ...cols.map(c => c[1])].forEach((k, c) => { const [words, dark] = inCell(m, r, k); if (dark) add('rect', { x: pad + left + c * wide + 1, y: y + 1, width: wide - 2, height: high - 2, fill: '#1d5fb4', 'fill-opacity': dark.toFixed(2) }); text(edge(c), y + 18, words, 14, { end: true, bold: k === null }); });
      lines.forEach((line, k) => text(pad, y + 17 + k * 17, line, 14.5, { soft: r.quiet }));
      if (inTable) text(edge(cols.length + 1), y + 18, String(familiesOf(r.yes)), 14, { end: true, soft: true });
      else if (shares) {
        for (const at of [0, .5, 1]) add('line', { x1: from + full * at, x2: from + full * at, y1: y, y2: y + high, class: 'rule' });
        bars(m, r).forEach(([n, of, fill], k) => { if (of >= FEW && n) add('rect', { x: from, y: y + 7 + k * 12, width: full * n / of, height: 9, rx: 2, fill }); else if (of < FEW) text(from + 6, y + 16 + k * 12, 'too few for a bar', 12, { soft: true }); text(from - 12, y + 16 + k * 13, `${n} of ${of}`, 13, { end: true, soft: k > 0 }); });
      } else {
        text(from - 14, y + 17, String(r.yes.length), 14.5, { end: true, bold: true }); dots.forEach(([i, ring], k) => dot(from + 6 + (k % fit) * 14.5, y + 12 + Math.floor(k / fit) * 15, tone ? tone.groups[tone.of(i)]?.slice(1) || UNTOLD : [SIDES[0]], ring));
        if (dots.length) text(from + ((dots.length - 1) % fit) * 14.5 + 21, y + 17 + Math.floor((dots.length - 1) / fit) * 15, asideOf(m, r), 12.5, { soft: true });
      }
      y += high;
    }
    y += 6; for (const note of careful(figureOf(m))) write(note, 13.5, { soft: true }); y += 6;
    const signs = !(as !== 'dots' && w.sign) && (w.sign || m.steps.some(s => s.w.sign) || GROUPED[color]); write(`${signs ? 'Papers mostly name a sign when it is there. They' : 'Papers'} often describe the more severe or unusual cases. Read from published papers by AI. CMT2E evidence, version ${D.version}, free to use with credit (CC BY 4.0). ${D.site}`, 13, { soft: true }); y += 20;
    back.setAttribute('height', y); svg.setAttribute('viewBox', `0 0 ${W} ${y.toFixed(0)}`); svg.setAttribute('width', W); svg.setAttribute('height', y.toFixed(0)); return finished(svg);
  }
  const quiet = w => w.silent || (w.gene ? 'The change is not named' : 'The papers do not say');   // the row of the people of whom they say nothing
  /* What the two bars of a row stand for: how many, of how many, and the color. */
  const bars = (m, r) => [[r.yes.length, r.of, SIDES[0]], ...(m.others.length ? [[r.theirs, r.ofThem, OTHERS]] : [])];
  const asideOf = (m, r) => m.w.sign && !r.quiet ? r.no.length ? `${r.no.length} without` : '' : r.yes.length ? many(familiesOf(r.yes), 'family', 'families') : '';
  /* The legend: words, colors, and whether it is a ring. */
  const legend = m => {
    const { tone, shown, others, around, w, state } = m; if (state.as === 'shares') return [[!around.length ? 'Everyone here' : shown.length === 1 ? 'This person' : `These ${shown.length} people`, [SIDES[0]]], ...(others.length ? [[`${beyondName(around, m.unsure.length)} (${others.length})`, [OTHERS]]] : [])];
    const colored = tone ? [...tone.groups, ['Not told', ...UNTOLD]].map(([name, ...tones], k) => [shown.filter(i => tone.of(i) === k).length, name, tones]).filter(x => x[0]).map(([n, name, tones]) => [`${name} (${n})`, tones]) : [];
    return [...colored, ...(w.sign && state.as === 'dots' ? [['A ring: said not to have the sign', ['#7f8fa0'], true]] : [])];
  };
  const under = m => {
    const { w, state, shown, tone, own, people, unsure, others } = m, shares = state.as === 'shares', well = others.filter(i => illOf(PEOPLE[i]) !== 'yes').length, inTable = state.as === 'table', uses = (...keys) => keys.includes(w.key) || (!shares && keys.includes(state.color)), plain = !tone && state.color !== 'none' && !shares && `To ${inTable ? 'have a column for each' : 'color them by'} ${low(WAYS.get(state.color).name)}, keep up to ${MOST} first.`, colored = tone ? `, and its color shows ${hue(state.color)}` : '';
    const dated = ['onset', 'years'].includes(w.key) ? shown.filter(i => w.told.has(i)) : [], elsewise = dated.filter(i => otherIllness(PEOPLE[i])), which = [...group(elsewise, i => otherIllness(PEOPLE[i]))].sort((a, b) => b[1].length - a[1].length);   // in whom something else began then, and not the nerve disease alone
    return [`From ${many(familiesOf(shown), 'family', 'families')}, in ${many(papersOf(shown).length, 'paper')}.`, own && `Marked: ${people.length === 1 ? 'the one' : `the ${people.length}`} ${wordsOf(own, people.length)}.`,
      shares ? `Each bar is a share of the people whose papers say.${w.open ? ' Here silence is counted as a no, so more may have had it.' : ''}` : inTable ? w.sign ? 'Each cell tells how many have the sign, of those whose papers speak of it.' : 'Each cell is a number of people.' : `Each dot is one person${colored}.${w.single || shown.length < 2 ? '' : ' Someone can stand in several rows.'}`,
      plain, w.sign && (state.as === 'dots' ? 'Where the papers say nothing of a sign, a person is not in its row.' : 'Papers mostly name a sign when it is there, so this does not show how common a sign is.'), shares && unsure.length >= FEW && `Of ${unsure.length} other people the papers do not say whether they fit, so they are in no bar.`, shares && well > 0 && `${well} of the others ${well === 1 ? 'has' : 'have'} no signs of the disease, or it is not known.`,
      which.length > 0 && `In ${elsewise.length} of the ${dated.length}, what began was described as ${which.length > 1 ? 'something else, mostly ' : ''}${which[0][0]}.`, uses('score') && 'The score has two versions that are not quite the same scale, and both are counted here.',
      uses('examined', 'years') && 'Each person was seen at one age, so this does not show how someone changes with the years.'].filter(Boolean).join(' ');
  };
  const numbers = m => [['arranged_by', 'group', 'name', ...(m.own ? ['chosen'] : []), 'people', 'said_not_to', 'of_whom_the_papers_say', 'families', ...(m.tone ? m.tone.groups.map(g => `color: ${g[0]}`) : []), ...(m.others.length ? ['others', 'of_others_the_papers_say'] : []), 'record_ids', 'dataset_version', 'view'],
    ...m.rows.map(r => [m.w.key, r.value, r.name, ...(m.own ? [r.on ? 'yes' : 'no'] : []), r.yes.length, m.w.sign ? r.no.length : '', r.of, familiesOf(r.yes), ...(m.tone ? m.tone.groups.map((_, k) => r.yes.filter(i => m.tone.of(i) === k).length) : []), ...(m.others.length ? [r.theirs, r.ofThem] : []), r.yes.map(i => X.ids[i]).join('; '), D.version, onSite(address(m.state))])];

  // ---- the page
  const STARTS = [['What do people with N98S have?', 'change=N98S&by=sign'], ['How do N98S and E396K differ?', 'change=N98S&change=E396K&by=sign&color=change&as=table'], ['Which gene changes begin before age 2?', 'onset=under+2'], ['Which signs come with hearing loss?', 'sign=hearing_loss&by=sign'],
    ['How do people walk, early and late?', 'by=years&color=walks'], ['Who has had braces, an aid or surgery?', 'by=help'], ['For how many people is each result known?', 'by=has&color=none'], ['Whose gene change has no laboratory study?', 'lab=none']];
  function page(_, asked) {
    const { state: first, strange } = read(asked), box = make('div', { cls: 'explore' }), calm = matchMedia('(prefers-reduced-motion: reduce)'), fine = matchMedia('(pointer: fine)'); let state = first, every = false, m;
    /* A new choice. A step, or another arrangement, can be taken back with the Back button of the browser. Colors and the view just change the address. */
    const go = change => {
      const next = { ...state, ...change }, to = address(next); if (to === address(state)) return; if ('by' in change) every = false;
      addressIs(to, next.by !== state.by || address({ ...next, by: 'change' }) !== address({ ...next, steps: state.steps, by: 'change' }));
      state = next; show(true);
    };
    const button = (at, words, f, more) => make('button', { type: 'button', 'data-at': at, on: f && { click: f }, ...more }, words), toggle = (steps, k) => {
      go({ steps: m.rows.find(r => r.k === k).on ? without(steps, m.w, k) : withOne(steps, m.w, k) }); if (narrow()) box.querySelector('.sieve li:last-child').scrollIntoView({ block: 'start', behavior: calm.matches ? 'instant' : 'smooth' });   // on a phone the steps are out of sight by now
    };

    const sieve = () => make('ol', { cls: 'sieve' }, [{ n: EVERY.length }, ...m.steps].map((s, k) => make('li', {}, make('p', {}, make('b', {}, String(s.n)), make('span', {}, s.w ? wordsOf(s, s.n) : many(s.n, 'person', 'people').replace(/^\S+ /, ''))), make('i', { style: `width:${s.n / EVERY.length * 100}%` }), make('small', {}, s.w ? leftBehind(s) : 'Everyone here'),
      !s.w && m.steps.length > 0 && make('span', { cls: 'turns' }, button('again', 'Start again', () => go(read([]).state))),
      s.w && make('span', { cls: 'turns' }, !s.w.open && button(`turn ${k}`, s.w.sign ? OWN_WORDS[s.w.states[s.at[0]][0]] ? 'The others instead' : s.not ? 'Those with it' : 'Those without it' : s.not ? 'Only these' : 'All but these', () => go({ steps: state.steps.map((x, j) => j === k - 1 ? { ...x, not: !x.not } : x) })), button(`drop ${k}`, 'Remove', () => go({ steps: state.steps.filter((_, j) => j !== k - 1) }), { 'aria-label': `Remove: ${wordsOf(s)}` })))));
    const starts = () => make('div', { cls: 'starts' }, make('p', {}, 'Or start with a question'), make('ul', { cls: 'chips' }, STARTS.map(([words, query]) => make('li', {}, make('a', { href: '#/explore?' + query, on: { click: e => { if (e.ctrlKey || e.metaKey || e.shiftKey) return; e.preventDefault(); go(read(new URLSearchParams(query)).state); } } }, words)))));

    const menu = (at, label, groups, value, f, cls) => { const one = ([v, words, off]) => make('option', { value: v, disabled: off }, words), s = make('select', { 'data-at': at, 'aria-label': label ? null : 'More ways to arrange them', on: { change: e => f(e.target.value) } }, groups.map(([head, some]) => head ? make('optgroup', { label: head }, some.map(one)) : some.map(one))); s.value = value; return make('label', { cls }, label, s); };
    const controls = () => {
      const has = w => w.sign ? m.people.some(i => w.holds.some(h => h.has(i))) : m.people.some(i => w.told.has(i)), small = narrow(), of = (keys, list) => [...group(keys.map(k => WAYS.get(k)), w => w.part)].map(([part, ways]) => [part, ways.map(list)]), name = w => [w.key, w.name, !has(w) && w.key !== state.by];
      const signs = WAYS.get('sign').states.map(([k, words]) => [k, words]), more = ORDER.filter(k => small || !FIRST.includes(k));
      return make('div', { cls: 'arrange' },
        make('div', { cls: 'by' }, !small && make('span', { id: 'by-what' }, 'Arrange by'), !small && make('div', { cls: 'whose', role: 'group', 'aria-labelledby': 'by-what' }, FIRST.map(k => button(`by ${k}`, { onset: 'Age when it began' }[k] || WAYS.get(k).name, () => go({ by: k }), { 'aria-pressed': String(state.by === k) }))),
          menu('by', small ? 'Arrange by' : '', [...(small ? [] : [['', [['', 'More ways', true]]]]), ...of(more, name)], more.includes(state.by) ? state.by : '', v => go({ by: v }), !small && more.includes(state.by) ? 'chosen' : null)),
        state.as !== 'shares' && menu('color', state.as === 'table' ? 'Columns' : 'Color by', [['', [['none', 'Nothing']]], ...of(COLORED, w => { const many_ = FEWER.includes(w.key) && here(w, m.shown).length > MOST; return [w.key, many_ ? `${w.name} (keep up to ${MOST} first)` : w.name, many_ && state.color !== w.key]; }), ['One sign', signs]], state.color, v => go({ color: v })),
        make('div', { cls: 'by' }, make('span', { id: 'as-what' }, 'Show'), make('div', { cls: 'whose', role: 'group', 'aria-labelledby': 'as-what' }, [['dots', 'Each person'], ['shares', 'Shares'], ['table', 'Table']].map(([k, words]) => button(`as ${k}`, words, () => go({ as: k }), { 'aria-pressed': String(state.as === k) })))));
    };

    const toneOf = i => m.tone ? m.tone.groups[m.tone.of(i)]?.slice(1) || UNTOLD : [SIDES[0]], dot = (i, ring) => { const [fill, edge = fill] = toneOf(i); return make('i', { 'data-p': i, cls: ring ? 'ring' : null, style: `--c:${fill};--e:${edge}` }); };
    const row = r => {
      const aside = asideOf(m, r), said = m.w.sign ? `${many(r.yes.length, 'person has', 'people have')} it${r.no.length ? `, ${r.no.length} ${r.no.length === 1 ? 'is' : 'are'} said not to` : ''}` : `${many(r.yes.length, 'person', 'people')}${r.yes.length ? ` from ${many(familiesOf(r.yes), 'family', 'families')}` : ''}`;
      return make('li', { cls: [r.quiet && 'quiet', r.on ? 'on' : m.own && 'faded'].filter(Boolean).join(' ') || null, 'data-k': r.quiet ? null : r.k },
        r.quiet ? make('span', { cls: 'rowname' }, r.name) : button(`row ${r.value}`, r.name, null, { cls: 'rowname', 'aria-pressed': String(r.on), disabled: !r.yes.length && !r.on, 'aria-label': `${r.name}: ${said}. ${r.on ? 'Take these away again' : 'Keep these people'}` }),
        ...(state.as === 'shares' ? [make('p', {}, bars(m, r).map(([n, of], k) => make('span', { cls: k ? 'soft' : null }, `${n} of ${of}`, k === 1 && make('span', { cls: 'unseen' }, ' of everyone else')))), make('div', { cls: 'bars' }, bars(m, r).map(([n, of, fill]) => of >= FEW ? make('i', { style: `width:${n / of * 100}%;background:${fill}` }) : make('small', {}, 'Too few for a bar')))]
          : [make('b', {}, String(r.yes.length)), make('div', { cls: 'people' }, r.yes.map(i => dot(i)), r.no.length > 0 && make('span', {}, r.no.map(i => dot(i, true))), aside && make('small', {}, aside))]));
    };
    const rows = () => {
      const shares = state.as === 'shares', all = m.rows.filter(r => !(shares && r.vague)), rest = m.rest.length && !shares ? [{ name: quiet(m.w), yes: m.rest, no: [], quiet: true }] : [], cut = all.length > 15 && !every, list = cut ? all.filter((r, n) => n < 12 || r.on) : all, left = all.length - list.length;
      return [state.as === 'table' ? table([...list, ...rest]) : make('ul', { cls: shares ? 'sorted shares' : 'sorted', on: { click: choose, pointerover: point, pointerout: point } }, shares && make('li', { cls: 'scale', 'aria-hidden': 'true' }, make('div', {}, ['0%', '50%', '100%'].map(x => make('span', {}, x)))), [...list, ...rest].map(row)), left > 0 && make('p', {}, button('every', `Show the other ${left}`, () => { every = true; show(true); }), make('span', { cls: 'on-paper' }, `${left} more are on the page.`))];
    };
    /* The same as a table, with a column for each color. */
    const table = list => {
      const { tone, w } = m, cols = columnsOf(m), cell = (r, k) => { const [words, dark] = inCell(m, r, k); return make('td', { cls: 'n', style: dark ? `background:rgba(29,95,180,${dark.toFixed(2)})` : null }, words); };
      return make('div', { cls: 'scroll', on: { click: choose } }, make('table', { cls: 'cross' }, make('thead', {}, tone && make('tr', { cls: 'above' }, make('td', { colspan: 2 }), make('th', { scope: 'colgroup', colspan: cols.length }, cap(hue(m.state.color).replace(/^the /, ''))), make('td')), make('tr', {}, make('th', { scope: 'col' }, cap(by(w))), make('th', { scope: 'col', cls: 'n' }, 'People'), cols.map(([name]) => make('th', { scope: 'col', cls: 'n' }, make('span', {}, name))), make('th', { scope: 'col', cls: 'n' }, 'Families'))),
        make('tbody', {}, list.map(r => make('tr', { 'data-k': r.quiet ? null : r.k, cls: r.on ? 'on' : null }, make('th', { scope: 'row' }, r.quiet ? r.name : button(`row ${r.value}`, r.name, null, { cls: 'inline', 'aria-pressed': String(r.on), disabled: !r.yes.length && !r.on })), cell(r, null), cols.map(([, k]) => cell(r, k)), make('td', { cls: 'n' }, String(familiesOf(r.yes))))))));
    };
    const choose = e => {
      const mark = e.target.closest('i[data-p]'); if (mark && (fine.matches || !e.detail)) { location.hash = at('person', X.ids[mark.dataset.p]); return; }
      const line = e.target.closest('[data-k]'), r = line && m.rows.find(r => r.k === Number(line.dataset.k)); if (r && (r.yes.length || r.on) && !getSelection().toString()) toggle(state.steps, r.k);
    };
    /* The same person in the other rows, and the relatives, stand out while someone points at a dot. */
    const point = e => {
      if (e.isTrusted && onKeys()) return; const mark = e.type === 'pointerover' && e.target.closest('i[data-p]'), i = mark ? Number(mark.dataset.p) : -1; if (mark) mark.dataset.tip = `${whoIs(i)}. ${e.isTrusted ? 'Click to open' : 'Enter opens it'}.`;
      for (const d of e.currentTarget.querySelectorAll('i[data-p]')) { const j = Number(d.dataset.p); d.classList.toggle('same', j === i); d.classList.toggle('kin', i >= 0 && j !== i && PEOPLE[j].analysis.family_key === PEOPLE[i].analysis.family_key); }
    };

    const figure = () => make('figure', {}, make('figcaption', {}, titleOf(m), make('span', {}, under(m))), state.as !== 'table' && make('p', { cls: 'key' }, legend(m).map(([words, [fill, edge = fill], ring]) => make('span', {}, make('i', { style: ring ? `border:2px solid ${fill}` : `background:${fill};border-color:${edge}` }), words))), ...rows(), [state.by, state.color].includes('walks') && [state.by, state.as === 'shares' ? '' : state.color].some(k => ['examined', 'years'].includes(k)) && make('p', { cls: 'small' }, 'This is how they walked on the day they were seen. Some needed help long before: ', link('#/help-walking', 'when people start to need help walking'), '.'));
    const actions = () => make('div', { cls: 'actions' }, button('png', 'Picture for slides (PNG)', () => keepPicture(picture(m), 'cmt2e-people', true)), button('svg', 'Picture (SVG)', () => keepPicture(picture(m), 'cmt2e-people', false)), button('csv', 'Numbers (CSV)', () => save('cmt2e-groups.csv', numbers(m))),
      copyButton('Copy a link to this view', () => onSite(address(state))), copyButton('Copy the sources', () => sourcesOf(m.papers.map(([id]) => id))));

    /* The list of what is clearly different in these people. It takes the longest, so it comes after the rest is there. */
    const apart = () => {
      const part = make('section', { cls: 'apart' }, make('h2', {}, `What sets ${m.people.length === 1 ? 'this person' : `these ${m.people.length} people`} apart`)), now = state; setTimeout(() => { if (part.isConnected && now === state) part.append(...clearly()); }, 30); return part;
    };
    const clearly = () => {
      const some = setsApart(m), clear = [...group(some.filter(x => x.side && x.weight < 5), x => x.v)], lost = uniq(some.filter(x => x.weight === 5).map(x => x.v.name)), rest = some.filter(x => !x.side).length, { beyond, unsure } = split(m.steps), is = (people, ill) => people.filter(i => illOf(PEOPLE[i]) === ill).length, others = is(beyond, 'yes'), silent = is(unsure, 'yes');
      if (!some.length && silent && !others) return [make('p', {}, 'There is nobody to compare them with: of the others, the papers do not say whether they fit.')];
      if (!some.length) return [make('p', {}, `Too few families for a fair comparison. It takes at least ${CHART.least} on each side whose papers report the same test or sign.${silent ? ` With signs of the disease, only ${many(others, 'person', 'people')} ${beyondSay(m.steps, others)}.` : ''}`)];
      const out = [silent && `${silent} more with signs, of whom the papers do not say${bySign(m.steps) ? '' : ' whether they fit'}`, is(m.people, 'not known') && `${is(m.people, 'not known')} of this group whose health is not known`, is(m.people, 'no') && `${is(m.people, 'no')} of this group without signs of the disease`].filter(Boolean);
      const line = ([v, mine]) => make('li', {}, make('details', { on: { toggle: e => { const d = e.target; if (d.open && !d.lastChild.childNodes.length) d.lastChild.append(...shownFor(v, d.clientWidth)); } } }, make('summary', {}, make('span', {}, v.name), make('span', {}, mine.map(x => make('span', {}, inLine(x)))), make('small', {}, uniq(mine.map(limitOf)).join(', '))), make('div')));
      const first = clear.length === 7 ? 7 : 6, list = make('ul', { cls: 'others' }, clear.slice(0, first).map(line)), more = clear.slice(first), pair = m.steps.length === 1 && m.steps[0].w.gene && m.steps[0].w.single && !m.steps[0].not ? m.steps[0].at.map(k => m.steps[0].w.states[k][0]).filter(n => COMPARED.some(c => c.name === n)) : [];
      return [make('p', {}, `Compared with the ${silent && bySign(m.steps) ? `${others} people with signs of the disease who ${beyondSay(m.steps)}` : `other ${others} people who have signs of the disease`}. ${out.length ? `Left out: ${listing(out)}. ` : ''}${clear.length ? 'In a pair, one is from this group and the other is not, and they are not related. Open a line to see its chart, and how well it holds.' : 'Nothing is clearly different.'}`), pair.length > 1 && pair.length < 5 && make('p', {}, `To compare ${listing(pair)} with each other, `, link(comparing(pair), 'see them side by side'), '.'), clear.length > 0 && list, more.length > 0 && make('p', {}, button('apart', `Show the other ${more.length}`, e => { list.append(...more.map(line)); e.target.parentNode.remove(); })),
        lost.length > 0 && make('p', { cls: 'small' }, `Different at first sight, but not in every check: ${lost.map(lower).join(', ')}.`),
        make('p', { cls: 'small' }, `${many(some.length, 'comparison')} ${some.length > 1 ? 'were' : 'was'} made for this list. By chance alone, about ${CHART.chance} in 100 would look clear. ${rest && clear.length ? `In ${rest} no clear difference is seen. ` : ''}So take each as a question to test. What goes together need not be cause and effect.`)].filter(Boolean);
    };
    const shownFor = (v, width) => among(m.steps, () => { const w = work(chosenBy(v)); return [make('p', { cls: 'key' }, keyOf(w).map(([shape, color, words]) => make('span', {}, make('i', { cls: shape, style: `${shape === 'ring' ? 'border:2px solid ' : 'background:'}${color}` }), words))), drawing(w, Math.max(300, Math.min(width, 900))), make('p', {}, ...finding(w).filter(x => x?.tagName !== 'BUTTON')), ...holdsUp(w)].filter(Boolean); });

    const listed = () => {
      const people = [...m.people].map(i => PEOPLE[i]).sort((a, b) => codon(a) - codon(b) || a.change.localeCompare(b.change) || a.id.localeCompare(b.id)), n = people.length; if (!n) return null;
      return make('details', { on: { toggle: e => { const d = e.target; if (!d.open || d.childNodes.length > 1) return; d.append(make('div', { cls: 'tools' }, make('button', { type: 'button', on: { click: () => save('cmt2e-people.csv', peopleCsv(people)) } }, 'Download these people (CSV)')),
        ...(narrow() ? peopleBlocks(people, true) : [grid([['Change', p => D.changes[p.change] ? link(at('change', p.change), p.change) : 'not named', { sort: codon }], ...PERSON_COLUMNS], people, { trim: true, go: p => 'person/' + p.id, filter: false, count: false, label: 'These people' }), COLUMNS_NOTE()])); sideways(d); } } }, make('summary', {}, n === 1 ? 'This person in full' : `These ${n} people, one by one`));
    };
    const reading = () => make('details', {}, make('summary', {}, 'How to read this page'), make('ul', {},
      make('li', {}, `Everyone counts once. For ${EVERY.filter(i => PEOPLE[i].repeat === 'maybe').length} of the ${EVERY.length}, another paper may describe the same person. Each is still counted, and a note says how many there are in a group.`), make('li', {}, 'A step keeps the people whose papers say that they fit. Those whose papers say nothing are left out, and their number stands below the step. A group is compared only with people who are said not to fit.'),
      make('li', {}, D.notes.silence), make('li', {}, 'The age when seen is the age at the examination. Where a paper does not give it, it is the age on the day when the paper tells how someone walks, or of the nerve test.'), make('li', {}, 'People of one family share genes, so ten relatives tell less than ten people from ten families. That is why families are counted too.'),
      make('li', {}, 'Point at a dot to see who it is. The same person stands out in the other rows, and so do the relatives. On a computer, a click opens the record.'), make('li', {}, 'To compare two groups, or to see how one result goes with another, ', link('#/chart', 'make a chart'), '.')));

    function show(moved) {
      const old = moved && !calm.matches ? [...box.querySelectorAll('i[data-p]')] : [], from = new Map(); if (old.length < 400) for (const d of old) if (!from.has(d.dataset.p)) from.set(d.dataset.p, d.getBoundingClientRect());
      const held = box.contains(document.activeElement) ? document.activeElement.dataset.at : null, y = box.querySelector('.arrange')?.getBoundingClientRect().top; m = sorted(state);
      box.replaceChildren(...[strange.length > 0 && !moved && make('p', { cls: 'wrong' }, `The link names ${listing([...strange.slice(0, 3).map(v => `“${v.slice(0, 40)}”`), ...(strange.length > 3 ? [`${strange.length - 3} more`] : [])])}, which cannot be used here.`), make('div', { cls: 'outset' }, sieve(), !m.steps.length && starts()), controls(),
        m.people.length ? figure() : make('p', { cls: 'note' }, 'Nobody here fits all of that. Take one step away to see more.'), m.people.length > 0 && careful(m).length > 0 && make('p', { cls: 'note' }, careful(m).join(' ')), m.people.length > 0 && actions(), m.steps.length > 0 && m.people.length > 0 && apart(), listed(), reading()].filter(Boolean));
      box.dataset.papers = m.steps.length ? m.papers.map(([id]) => id).join(' ') : ''; if (!moved) return;
      if (held) (box.querySelector(`[data-at="${CSS.escape(held)}"]:not(:disabled)`) || box.querySelector('[data-at^="drop"]:last-of-type, .starts a'))?.focus({ preventScroll: true });
      const top = box.querySelector('.arrange').getBoundingClientRect().top; if (y < 0) scrollBy({ top: top - y, behavior: 'instant' });
      const fresh = [...box.querySelectorAll('i[data-p]')]; if (from.size && fresh.length < 400) for (const d of fresh) { const a = from.get(d.dataset.p), b = d.getBoundingClientRect(); if (a && (a.left !== b.left || a.top !== b.top)) d.animate([{ transform: `translate(${a.left - b.left}px,${a.top - b.top}px)` }, { transform: 'none' }], { duration: 420, easing: 'cubic-bezier(.2,.7,.2,1)' }); }
      say(`${titleOf(m, m.steps, m.people.length)}. ${many(m.families, 'family', 'families')}.`);
    }
    show(false); return [make('h1', {}, 'Explore the people'), make('p', { cls: 'lead' }, 'Every dot is one person from a published paper. Choose a row to keep only those people, then arrange them by something else.'), box];
  }
  return { page, read, address, from, sorted, setsApart, split, beside: (steps, v) => among(steps, () => work(chosenBy(v))), cellOf, picture, numbers, ways: WAYS, order: ORDER, colored: COLORED };
})();
