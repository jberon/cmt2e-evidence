/* Make your own chart. What can be chosen, and the value of each person, come from tools/answer_chart.py, by way of D.answers.chart. The address keeps every
   choice, so a chart can be sent as a link: #/chart?show=onset&by=protein_change&pick=N98S&only=zygosity:homozygous&without=PMC8830812
   Each person counts once. examples/any-chart.py works out the same numbers from the link, with other tools. */
const CHART = D.answers.chart, LISTED = new Map(CHART.variables.map(v => [v.key, v])), HUES = ['#1d5fb4', '#c2410c'], INK = '#16222e';
const ordered = v => v.kind === 'number' || v.kind === 'steps', lower = s => /^.[A-Z]/.test(s) ? s : s.charAt(0).toLowerCase() + s.slice(1);

// ---- what was chosen
/* What is compared by: one of the list, or the years that go with the day of the result that is shown. */
function measure(key, shown) {
  if (LISTED.has(key)) return LISTED.get(key);
  const clock = Object.hasOwn(CHART.clocks, key) && CHART.clocks[key]; return clock && shown.clock ? { ...clock, key, kind: 'number', unit: 'years', values: clock.values[shown.clock] } : null;
}

/* The two sides of a chart: the values, and the rows that they stand in. A sign or a kind that is compared by a number becomes the rows. */
function sides(state) {
  const S = LISTED.get(state.show), B = state.by === 'none' ? null : measure(state.by, S); return B && !ordered(S) && ordered(B) ? { V: B, R: S } : { V: S, R: B };
}
/* The groups of which one can be picked. In a cloud of dots they are the gene changes. */
const groupsOf = R => !R ? null : R.kind === 'number' ? LISTED.get('protein_change') : R;
/* Whether the two results of a person are from days too many years apart to be set against each other. The examination, the nerve tests and walking each have a day of their own. */
const farOf = (V, R) => { const [a, b] = [V, R].map(v => v?.clock && CHART.clocks.age.values[v.clock]); return i => !!a && !!b && a[i] !== null && b[i] !== null && Math.abs(a[i] - b[i]) > CHART.days; };

/* The choices in an address, and the names in it that are not in the lists. */
function readChart(asked) {
  const strange = [], known = (key, fits, other) => { const v = asked.get(key); if (v === null || v === '') return other; if (fits(v)) return v; strange.push(v); return other; };
  if (![...asked.keys()].some(k => ['show', 'by', 'pick', 'only', 'without'].includes(k))) asked = new URLSearchParams(CHART.starts[0][1]);
  const state = { show: known('show', v => LISTED.has(v) && !['protein_change', 'paper'].includes(v), 'onset') };
  state.by = known('by', v => v === 'none' || (v !== state.show && measure(v, LISTED.get(state.show))), state.show === 'onset' ? 'protein_change' : 'none');
  state.only = known('only', v => { const [key, value] = v.split(':'); return CHART.only.includes(key) && LISTED.get(key).states.some(s => s[0] === value); }, '');
  state.without = uniq((asked.get('without') || '').split(',').filter(Boolean)).filter(id => LISTED.get('paper').states.some(s => s[0] === id) || (strange.push(id), false));
  const groups = groupsOf(sides(state).R); state.pick = known('pick', v => groups?.states.some(s => s[0] === v), null); return { state: settled(state), strange };
}

/* Choices that go together: the years need a result with a day, and where there are only two groups, one of them is always picked. */
function settled(state) {
  if (state.by === state.show || (state.by !== 'none' && !measure(state.by, LISTED.get(state.show)))) state.by = 'none';
  const { R } = sides(state), groups = groupsOf(R); if (!groups?.states.some(s => s[0] === state.pick)) state.pick = null;
  if (!state.pick && groups?.states.length === 2) state.pick = groups.states[0][0];
  return state;
}
/* The address of a chart with one gene change picked out: of the age when it began or, where nobody with that change has one, of the speed of a nerve in the arm. */
const chartOf = change => { const v = LISTED.get('protein_change'), k = v.states.findIndex(s => s[0] === change), show = k >= 0 && CHART.variables.find(s => ['onset', 'median_motor_velocity_m_s'].includes(s.key) && s.values.some((x, i) => x !== null && v.values[i] === k)); return show ? `#/chart?show=${show.key}&by=protein_change&pick=${encodeURIComponent(change)}` : null; };
const addressOf = ({ show, by, pick, only, without }) => '#/chart?' + Object.entries({ show, by, pick, only, without: without.join() }).filter(([, v]) => v).map(([k, v]) => `${k}=${encodeURIComponent(v).replace(/%3A/g, ':').replace(/%2C/g, ',')}`).join('&');

// ---- the numbers
/* Every two people are compared: a has more of what they are compared by (x) than b. Has a more of the result (y) as well? 1 when it is so, 0 when less, a half when both are alike.
   People from different families, and every two families weigh the same, whether they hold two people or twenty. With weigh = 'people' every two people weigh the same, and with
   'kin' too, and there relatives are compared as well. alike() can leave pairs out. The answer is a number of 100 pairs with its 95% range. For that, the people of one family may be as alike as copies, so families are counted in place of
   people. V(t) is the spread of the number when the true share is t: for one group against another the formula of Hanley and McNeil, and the range holds every t from which the number
   seen is no more than 1.96 spreads away (Newcombe 2006, method 5). Where the families differ more than V says, it is raised to what they show. The same as ranged() in tools/answering.py. */
const Z = 1.959963984540054;
function ofPairs(people, alike, weigh) {
  const n = people.length, kin = weigh === 'kin', place = new Map(), home = people.map(p => { if (!place.has(p.family)) place.set(p.family, place.size); return place.get(p.family); }), F = place.size, U = kin ? n : F, unit = kin ? people.map((_, i) => i) : home;
  const every = f => { for (let i = 0; i < n; i++) for (let j = i + 1; j < n; j++) if ((kin || home[i] !== home[j]) && (!alike || alike(people[i], people[j]))) f(i, j, Math.min(home[i], home[j]) * F + Math.max(home[i], home[j])); };
  const seen = new Uint32Array(F * F), own = new Float64Array(n), two = new Float64Array(U * U), told = new Float64Array(F), more = new Float64Array(F); let all = 0, up = 0, same = 0; if (!weigh) every((i, j, k) => { seen[k]++; });
  every((i, j, k) => {
    if (people[i].x === people[j].x) return;
    const [a, b] = people[i].x > people[j].x ? [i, j] : [j, i], p = people[a], q = people[b], w = weigh ? 1 : 1 / seen[k], says = p.y === q.y ? .5 : +(p.y > q.y); all += w; up += w * says; if (says === .5) same += w;
    own[a] += w; own[b] -= w; two[Math.min(unit[a], unit[b]) * U + Math.max(unit[a], unit[b])] += w; for (const f of home[a] === home[b] ? [home[a]] : [home[a], home[b]]) { told[f] += w; more[f] += w * says; }
  });
  const e = up / all, sides = [1, -1].map(s => { const by = new Float64Array(U), who = new Set(); own.forEach((w, i) => { if (w * s / all > 1e-12) { by[unit[i]] += w * s / all; who.add(home[i]); } }); return { by, families: who.size }; });
  const families = sides.map(s => s.families), k = told.filter(w => w).length, about = { e: all ? 100 * e : null, same: all ? 100 * same / all : null, families, taking: k }; if (Math.min(...families) < CHART.least || k < 2 * CHART.least) return { few: true, ...about };
  const squares = list => list.reduce((run, v) => run + v * v, 0), A = squares(two) / all ** 2, B = Math.max(0, (squares(sides[0].by) + squares(sides[1].by)) / 2 - A), V = t => t * (1 - t) * (A + B * ((1 - t) / (2 - t) + t / (1 + t)));
  const raised = V(e) > 1e-15 ? Math.max(1, k / (k - 1) * squares(more.map((v, f) => (v - e * told[f]) / all)) / V(e)) : 1, lowest = e => { let low = 0, high = e; for (let i = 0; i < 60; i++) { const t = (low + high) / 2; if (t + Z * Math.sqrt(raised * V(t)) < e) low = t; else high = t; } return high; };
  return { ...about, of: [e, lowest(e), 1 - lowest(1 - e)].map(v => 100 * v) };
}

/* How many have one value, such as a sign, in the group and among the others, and how many more that is in 100 people, with Newcombe's range (1998). Everyone counts, and relatives count
   together: behind each share stand as many as if every family were one person, or fewer where one family is much larger than the others. */
function ofPeople(people, value) {
  const sides = [1, 0].map(x => {
    const some = people.filter(p => p.x === x), sizes = [...group(some, p => p.family).values()].map(home => home.length), yes = some.filter(p => p.y === value).length, m = some.length ** 2 / sum(sizes, k => k * k), p = yes / some.length;
    const middle = p + Z * Z / (2 * m), half = Z * Math.sqrt(p * (1 - p) / m + Z * Z / (4 * m * m)), all = 1 + Z * Z / m; return { yes, all: some.length, families: sizes.length, p, low: (middle - half) / all, high: (middle + half) / all };
  });
  const [mine, others] = sides, families = sides.map(s => s.families), gap = mine.p - others.p, about = { e: mine.all && others.all ? 100 * gap : null, families, counts: [mine.yes, mine.all, others.yes, others.all] };
  if (Math.min(...families) < CHART.least || uniq(people.map(p => p.family)).length < 2 * CHART.least) return { few: true, ...about };
  return { ...about, of: [gap, gap - Math.hypot(mine.p - mine.low, others.high - others.p), gap + Math.hypot(mine.high - mine.p, others.p - others.low)].map(v => 100 * v) };
}

/* The same for a sign or a kind among pairs who are alike in something. One of the two has it and the other has not, or they are the same. So of 100 pairs, those in which only the one from
   the group has it, less those in which only the other one has it, are how many more have it in 100 people. Everyone counts, so every two people weigh the same. */
function ofAlike(people, value, alike) {
  const r = ofPairs(people.map(p => ({ ...p, y: +(p.y === value) })), alike, 'people'), turned = v => 2 * v - 100; return { ...r, e: r.e === null ? null : turned(r.e), ...(r.of ? { of: r.of.map(turned) } : {}) };
}

const whole = v => Math.round(v);
/* 1 when the whole range, as it is printed, lies above no difference (still), -1 when it lies below, and 0 when the result is not clear. */
const sideOf = (r, still) => !r.of ? 0 : +(whole(r.of[1]) > still) - +(whole(r.of[2]) < still);
/* What becomes of a clear result in a check of it. It counts as not seen there only when the check has enough people to rule out the first number. */
function fate(check, main, still) {
  const s = sideOf(main, still), now = sideOf(check, still); if (check.few) return 'few'; if (now) return now === s ? 'stays' : 'turns'; if (check.of[1] <= main.e && main.e <= check.of[2]) return 'unsure';
  return leftOf(check, main, still) < nearly(still) ? 'goes' : 'shrinks';
}

/* What is left of a clear result, from how far it still goes the same way: nothing goes beyond this when nobody is left to compare. */
const leftOf = (r, main, still) => r.e === null ? -Infinity : Number(((r.e - still) * sideOf(main, still)).toFixed(9)), nearly = still => CHART.near * (still ? 1 : 2);
/* How much hangs on the paper, or the gene change, that was left out. 0: nothing, the result is still clear. 1: too few are left to tell, but they go the same way. 2: the result is no
   longer clear, or too few are left and they do not show it. 3: it is not seen. 4: nobody is left to compare. */
function hangs(r, main, still) {
  if (r.e === null) return 4; const f = fate(r, main, still); return f === 'few' ? leftOf(r, main, still) < nearly(still) ? 2 : 1 : f === 'stays' ? 0 : f === 'goes' || f === 'turns' ? 3 : 2;
}
/* A clear result once more without one paper, or one gene change: the one on which most hangs, and among those the one without which the least is left. again() leaves one out. */
function withoutOne(names, main, still, again) {
  if (!sideOf(main, still) || names.length < 2) return null;
  const tried = names.map(name => { const r = again(name); return { without: name, ...r, hangs: hangs(r, main, still) }; }); return tried.reduce((a, b) => b.hangs > a.hangs || (b.hangs === a.hangs && leftOf(b, main, still) < leftOf(a, main, still)) ? b : a);
}

const halfway = list => { const s = [...list].sort((a, b) => a - b), n = s.length; return n ? (s[(n - 1) >> 1] + s[n >> 1]) / 2 : null; };

/* Everything that a chart rests on: the people, the rows, and the comparison with its checks. */
function work(state) {
  const { V, R } = sides(state), groups = groupsOf(R), cloud = R?.kind === 'number', [key, value] = state.only.split(':'), only = key && LISTED.get(key), since = V.clock ? CHART.clocks.years.values[V.clock] : null, far = farOf(V, R);
  const among = CHART.ids.map((_, i) => i).filter(i => (!only || only.states[only.values[i]]?.[0] === value) && !state.without.includes(PERSON(CHART.ids[i]).paper)), both = among.filter(i => V.values[i] !== null && (!R || R.values[i] !== null)), who = i => { const p = PERSON(CHART.ids[i]); return { i, id: p.id, family: p.analysis.family_key, change: p.change, paper: p.paper, years: since && since[i] }; };
  const people = both.filter(i => !far(i)).map(i => ({ ...who(i), value: V.values[i], row: R ? R.values[i] : 0, of: groups ? groups.values[i] : null, ring: !!V.rings?.includes(i), ringed: !!(cloud && R.rings?.includes(i)), none: !!V.absent?.includes(i), left: !!(cloud && R.absent?.includes(i)) }));
  const picked = groups && state.pick ? groups.states.findIndex(s => s[0] === state.pick) : -1, most = by => [...group(people.filter(p => p[by]), p => p[by])].sort((a, b) => b[1].length - a[1].length || (a[0] < b[0] ? -1 : 1));
  const out = { state, V, R, groups, cloud, chosen: among, among: among.length, far: both.length - people.length, people, picked, families: uniq(people.map(p => p.family)).length, papers: most('paper'), still: 50 }; if (!R) return out;
  const order = ordered(V) && ordered(R) && (cloud || picked < 0); if (!order && picked < 0) return out;
  const kind = order ? 'order' : V.kind === 'yes' ? 'share' : V.kind === 'kinds' ? 'shares' : 'group', x = row => order ? row : +(row === picked), xy = people.map(p => ({ ...p, x: x(p.row), y: p.value })), papers = most('paper').map(([id]) => id);
  const same = (a, b) => a.paper === b.paper, about = (a, b) => a.years !== null && b.years !== null && Math.abs(a.years - b.years) <= CHART.within, alike = (a, b) => !!a.change && a.change === b.change, ofGene = !order && CHART.gene.includes(R.key) && R.key !== 'protein_change';
  /* where the paper says nothing of a sign, once more as if that meant no. Of people who are only drawn in a family tree the papers say nothing at all, so they are left out */
  const silent = kind === 'share' ? V : !order && R.kind === 'yes' ? R : null, quiet = () => among.filter(i => !far(i) && !CHART.drawn.includes(i) && (silent === V ? R : V).values[i] !== null).map(i => ({ ...who(i), x: x(silent === R ? R.values[i] ?? 1 : R.values[i]), y: silent === V ? V.values[i] ?? 1 : V.values[i] }));
  const homes = new Set(people.map(p => p.family)), kindred = new Map(Object.entries(CHART.shared).flatMap(([id, some]) => { const here = some.filter(f => homes.has(f)); return here.length > 2 ? here.map(f => [f, id]) : []; }));   // three or more families of one paper that probably have one ancestor
  /* The comparison and its checks: only pairs who are alike in something, silence taken as a no, families with one likely ancestor counted as one, without one paper and, where the people with the same change are all on one side, without one
     gene change. again() makes the comparison with other people, and only() with those pairs. */
  const compared = (still, again, only) => {
    const main = again(xy), checks = {
      paper: papers.length > 1 && R.key !== 'paper' && only(same), years: V.clock && !['years', 'age', 'onset', 'onset_group'].includes(R.key) && only(about), kin: order && ofPairs(xy, alike, 'kin'), change: !order && ![V, R].some(v => CHART.gene.includes(v.key)) && only(alike),
      silence: !main.few && silent && again(quiet()), ancestor: !main.few && kindred.size && again(xy.map(p => kindred.has(p.family) ? { ...p, family: kindred.get(p.family) } : p)), one: R.key !== 'paper' && withoutOne(papers, main, still, id => again(xy.filter(p => p.paper !== id))), gene: ofGene && withoutOne(most('change').map(([c]) => c), main, still, c => again(xy.filter(p => p.change !== c))) };
    return { still, main, checks: Object.entries(checks).filter(([, r]) => r).map(([by, r]) => ({ by, ...r })) };
  }, ofKind = k => compared(0, some => ofPeople(some, k), pairs => ofAlike(xy, k, pairs));
  return Object.assign(out, { kind }, kind === 'share' ? ofKind(0) : kind === 'shares' ? { still: 0, main: ofPeople(xy, 0), each: V.states.map(([key, name, words], k) => ({ key, name, words, ...ofKind(k) })).filter(s => s.main.counts[0] + s.main.counts[2]) }
    : compared(50, some => ofPairs(some), pairs => ofPairs(xy, pairs)));
}

// ---- the drawing
/* The rows from top to bottom. Gene changes and papers stand in the order of their middle value, and those with one or two people share the last row. On the front page all but the picked one do. */
function rowsOf({ V, R, people, picked, least = 3 }) {
  if (!R) return [{ name: '', some: people }];
  const all = R.states.map(([, name], k) => ({ k, name, some: people.filter(p => p.row === k) })).filter(row => row.some.length); if (!['protein_change', 'paper'].includes(R.key)) return all;
  const worth = row => ordered(V) ? halfway(row.some.map(p => p.value)) : -row.some.length, rest = all.filter(row => row.some.length < least && row.k !== picked), own = rest.length > 1 ? all.filter(row => !rest.includes(row)) : all;
  own.sort((a, b) => worth(a) - worth(b) || b.some.length - a.some.length || (a.name < b.name ? -1 : 1)); return rest.length > 1 ? [...own, { name: `${rest.length} other ${R.key === 'paper' ? 'papers' : 'changes'}`, some: rest.flatMap(row => row.some) }] : own;
}

/* How wide words are on a chart, and the same words on as many lines as they need. */
const PEN = document.createElement('canvas').getContext('2d'), widthOf = (words, weight = 400) => { PEN.font = `${weight} 13px Atkinson, Helvetica, Arial, sans-serif`; return PEN.measureText(words).width; };
const wrapped = (words, width, weight) => words.split(' ').reduce((lines, word) => { const last = lines.at(-1); if (last && widthOf(`${last} ${word}`, weight) <= width) lines[lines.length - 1] = `${last} ${word}`; else lines.push(word); return lines; }, []);
const unitOf = v => v.unit && v.key !== 'years' ? `, ${v.unit}` : '', worseOf = v => !v.worse ? '' : v.worse > 0 ? 'higher is worse' : 'lower is worse', near = (a, b) => a.family < b.family ? -1 : a.family > b.family ? 1 : 0;
/* A result in words: "12 m/s", "no response", "grade 4". Of someone (p), the age when it began as the paper gives it, such as "0 to 1 years". */
const inWords = (v, value, none, p) => v.states ? v.states[value][1].toLowerCase() : none ? 'no response' : v.key === 'onset' && p && uniq(range(PERSON(p.id))).length > 1 ? range(PERSON(p.id)).map(x => round(x, 1)).join(' to ') + ' years' : `${round(value, 1)}${v.unit ? ' ' + (round(value, 1) === '1' ? v.unit.replace(/s$/, '') : v.unit) : ''}`;
const tipOf = (w, p) => { const who = p.change || 'Change not named', group = w.R && !w.cloud && !['protein_change', 'paper'].includes(w.R.key) ? `, ${w.R.states[p.row][2]}` : ''; return [who + group, `${w.V.name}: ${inWords(w.V, p.value, p.none, p)}`, w.cloud && `${w.R.name}: ${inWords(w.R, p.row, p.left, p)}`, paper(p.paper).name].filter(Boolean).join('. '); };
const spot = (add, w, p, cx, cy, r) => add('circle', { cx: cx.toFixed(1), cy: cy.toFixed(1), ...dotOrRing(r, HUES[+(w.picked >= 0 && p.of === w.picked)], p.ring || p.ringed), 'data-go': `person/${p.id}`, 'data-home': p.family, 'data-tip': tipOf(w, p) });
const tickOf = (most, marks) => [.5, 1, 2, 5, 10, 20, 50].find(s => most / s <= marks) || 100;

const SPLIT = { Demyelinating: 'Demyeli- nating', Intermediate: 'Inter- mediate', Wheelchair: 'Wheel- chair' }, fitting = (words, width) => words.split(' ').map(word => widthOf(word) > width && SPLIT[word] || word).join(' ');   // where a word may be broken in a narrow column

/* One row for each group and one dot for each person, along a scale or in columns of steps or kinds. */
function inRows(w, W) {
  const { V, people, picked } = w, small = W < 560, r = small ? 4 : 5, step = 2 * r + 1, rows = rowsOf(w), named = !!w.R, along = V.kind === 'number', kinds = named && !['protein_change', 'paper'].includes(w.R.key), headed = kinds && (along || !small), L = small || !named ? 0 : 150, R = small || !named ? 0 : along && people.some(p => p.none) ? 128 : 92, wide = W - L - R;
  const heap = (some, x, per) => some.sort(near).map((p, k) => ({ p, x: x + r + k % per * step, line: Math.floor(k / per) })), centred = placed => { const lines = placed.map(o => o.line), low = Math.min(0, ...lines), high = Math.max(0, ...lines); return { lines: high - low + 1, placed: placed.map(o => ({ ...o, line: o.line - (low + high) / 2 })) }; };
  const zone = along && people.some(p => p.none) ? (small ? 74 : 92) : 0, most = Math.max(...people.map(p => p.value)), size = tickOf(most, small ? 6 : 9), top = Math.max(1, Math.ceil(most / size)) * size, X = v => L + zone + r + v / top * (wide - zone - 2 * r - 1);
  const states = along ? [] : V.states.map(([, name], k) => ({ k, name, x: L + k * wide / V.states.length })), column = wide / (states.length || 1), heads = states.map(s => wrapped(fitting(s.name, column - 10), column - 10)), titled = !along && named ? 19 : 0, called = headed ? wrapped(w.R.name, along ? W : L - 10) : [], T = along ? (headed ? 22 : 2) : 10 + 15 * Math.max(called.length, ...heads.map(h => h.length + titled / 15));
  const laid = rows.map(row => {
    const parts = along ? [centred(heap(row.some.filter(p => p.none), L + 4, Math.floor((zone - 14) / step) || 1)), centred(row.some.filter(p => !p.none).sort((a, b) => a.value - b.value || near(a, b)).reduce((placed, p) => { const x = X(p.value); let line = 0; while (placed.some(o => o.line === line && x - o.x < step)) line = line > 0 ? -line : 1 - line; placed.push({ p, x, line }); return placed; }, []))]
      : states.map(s => centred(heap(row.some.filter(p => p.value === s.k), s.x + 32, Math.max(2, Math.floor((column - 42) / step)))));
    const lines = Math.max(...parts.map(part => part.lines)), label = !named ? [] : small ? wrapped(kinds && !headed ? `${w.R.name}: ${lower(row.name)}` : row.name, W - 18, 700) : wrapped(row.name, L - 26, 700), m = along && row.some.length > 2 ? halfway(row.some.map(p => p.value)) : null, silent = m === 0 && zone > 0, said = m === null ? null : silent ? 'middle: no response' : `middle ${round(m, 1)}`;
    const counts = many(row.some.length, 'person', 'people'), beside = [counts, said].filter(Boolean).join(', '), apart = small && named && widthOf(label.at(-1), 700) + widthOf(beside) + 30 > W, above = small && named ? 4 + 15 * (label.length + apart) : 0; return { ...row, parts, label, m, silent, said, counts, beside, apart, above, high: Math.max(named && !small ? 38 : 22, lines * step + 12) + above };
  });
  const end = laid.reduce((y, row) => y + row.high, T), scale = along ? wrapped([V.name + unitOf(V), worseOf(V)].filter(Boolean).join(', '), W - R) : [], { svg, add } = draw(W, end + (along ? 29 + 15 * scale.length : 2), describe(w)), text = (x, y, words, a = {}) => add('text', { x, y, ...a }, words), marks = along ? Array.from({ length: Math.round(top / size) + 1 }, (_, k) => k * size) : [];
  for (const v of marks) { add('line', { x1: X(v), x2: X(v), y1: T, y2: end, class: 'rule' }); text(X(v), end + 18, round(v, 1), { 'text-anchor': v === top && !R ? 'end' : 'middle' }); }
  if (along) { if (zone) text(L + 4, end + 18, small ? 'no resp.' : 'no response'); scale.forEach((words, n) => text(W - R, end + 37 + 15 * n, words, { 'text-anchor': 'end' })); }
  called.forEach((words, n) => text(0, 13 + 15 * n, words)); if (titled) text(states[0].x + 10, 13, V.name);   // what the rows and the columns stand for
  states.forEach((s, k) => heads[k].forEach((words, n) => text(s.x + 10, titled + 13 + 15 * n, words, { class: 'ink' })));
  let y = T;
  for (const row of laid) {
    const { label, m, silent, said } = row, mine = row.k === picked && picked >= 0, middle = row.above + y + (row.high - row.above) / 2, pick = row.k === undefined ? {} : { 'data-pick': row.k };
    if (named) {
      add('line', { x1: 0, x2: W, y1: y, y2: y, class: 'rule' }); const bold = { class: 'ink', style: `font-weight:${mine ? 700 : 500}`, ...pick };
      if (mine) add('circle', { cx: 5, cy: small ? y + 13 : middle - 7.5 * (label.length - 1), r: 5, fill: HUES[1] });
      label.forEach((words, n) => text(mine ? 16 : 0, small ? y + 17.5 + 15 * n : middle + 4.5 + 15 * (n - (label.length - 1) / 2), words, bold));
      if (small) text(W, y + 2.5 + 15 * (label.length + row.apart), row.beside, { 'text-anchor': 'end' }); else { if (said) text(W, middle - 3, said, { 'text-anchor': 'end', class: 'ink', style: 'font-weight:600' }); text(W, middle + (said ? 13 : 4.5), row.counts, { 'text-anchor': 'end' }); }
    }
    states.forEach((s, k) => { const n = row.parts[k].placed.length; text(s.x + 27, middle + 4.5, n, { 'text-anchor': 'end', ...(n ? { class: 'ink', style: 'font-weight:600' } : { opacity: .6 }) }); });
    for (const { placed } of row.parts) for (const { p, x, line } of placed) spot(add, w, p, x, middle + line * step, r);
    if (m !== null && !silent) add('line', { x1: X(m), x2: X(m), y1: y + row.above + 3, y2: y + row.high - 3, stroke: INK, 'stroke-width': 2.5, 'stroke-linecap': 'round', 'pointer-events': 'none' });
    y += row.high;
  }
  if (named || along) add('line', { x1: 0, x2: W, y1: end, y2: end, class: 'rule' }); return svg;
}

/* One dot for each person, one result against another. A nerve without a response stands beside or below the scale. Dots that would hide each other are moved apart: along a scale only as far as needed to see them both. */
function inCloud(w, W) {
  const { V, R, people } = w, small = W < 560, r = small ? 4 : 5, gap = 2 * r + 1, stepped = V.kind === 'steps', upward = wrapped(V.name + unitOf(V), W), worse = worseOf(V), below = !!worse && widthOf(upward.at(-1)) + widthOf(worse) + 14 > W, along = wrapped(R.name + unitOf(R), W);
  const L = stepped ? (small ? 82 : 98) : 40, T = 13 + 15 * (upward.length + below), B = 31 + 15 * along.length, H = (small ? 266 : 366) + T + B, left = people.some(p => p.left) ? (small ? 44 : 56) : 0,
    silent = people.filter(p => p.none && p.left), across_ = Math.floor((left - 8) / gap), low = !stepped && people.some(p => p.none) ? Math.max(44, 10 + gap * Math.ceil(silent.length / across_)) : 0;   // the corner has room for everyone without a response in both
  const scale = (list, marks) => { const most = Math.max(...list), size = tickOf(most, marks); return { size, top: Math.max(1, Math.ceil(most / size)) * size }; }, x = scale(people.map(p => p.row), small ? 5 : 9), y = stepped ? { size: 1, top: V.states.length - 1 } : scale(people.map(p => p.value), 8);
  const X = v => L + left + r + v / x.top * (W - L - left - 2 * r - 6), base = H - B - low, Y = v => stepped ? base - 34 - v / y.top * (base - T - 62) : base - r - v / y.top * (base - T - 2 * r), { svg, add } = draw(W, H, describe(w)), text = (x, y, words, a = {}) => add('text', { x, y, ...a }, words);
  for (let v = 0; v <= y.top + 1e-9; v += y.size) { add('line', { x1: L, x2: W, y1: Y(v), y2: Y(v), class: 'rule' }); if (!stepped) text(L - 8, Y(v) + 4.5, round(v, 1), { 'text-anchor': 'end' }); else wrapped(V.states[v][1], L - 8).forEach((words, n, all) => text(L - 10, Y(v) + 4.5 + 15 * (n - (all.length - 1) / 2), words, { 'text-anchor': 'end' })); }
  for (let v = 0; v <= x.top + 1e-9; v += x.size) { add('line', { x1: X(v), x2: X(v), y1: T, y2: H - B, class: 'rule' }); text(X(v), H - B + 19, round(v, 1), { 'text-anchor': 'middle' }); }
  add('line', { x1: L, x2: W, y1: H - B, y2: H - B, class: 'axis' }); if (low) { add('line', { x1: L, x2: W, y1: base + 4, y2: base + 4, class: 'axis' }); text(L - 8, base + 22, 'no', { 'text-anchor': 'end' }); text(L - 8, base + 35, 'resp.', { 'text-anchor': 'end' }); }
  if (left) { add('line', { x1: L + left - 3, x2: L + left - 3, y1: T, y2: H - B, class: 'axis' }); text(L + left / 2, H - B + 19, small ? 'none' : 'no resp.', { 'text-anchor': 'middle' }); }
  upward.forEach((words, n) => text(0, 13 + 15 * n, words, { class: 'ink' })); if (worse) text(W, 13 + 15 * (upward.length - 1 + below), worse, { 'text-anchor': 'end' }); along.forEach((words, n) => text(W, H - 5 - 15 * (along.length - 1 - n), words, { class: 'ink', 'text-anchor': 'end' }));
  const placed = [], steps = [...Array(21).keys()].map(k => (k % 2 ? -1 : 1) * Math.ceil(k / 2) * gap / 2), round_ = [...Array(7).keys()].flatMap(far => [...Array(far ? 8 : 1).keys()].map(k => [far * 1.2 * r * Math.cos(k * Math.PI / 4), far * 1.2 * r * Math.sin(k * Math.PI / 4)]));
  /* where a dot may go, the nearest place first. On a step, a dot stays in the row of that step */
  const reach = stepped ? (base - T - 62) / Math.max(1, y.top) / 2 - r : 0, places = p => p.none && p.left ? silent.map((_, k) => [(k % across_ - (Math.min(across_, silent.length) - 1) / 2) * gap, (Math.floor(k / across_) - (Math.ceil(silent.length / across_) - 1) / 2) * gap])
    : p.left ? steps.flatMap(dy => steps.map(dx => [dx, dy])).filter(([dx, dy]) => Math.abs(dx) <= left / 2 - r && (!stepped || Math.abs(dy) <= reach)) : p.none && !stepped ? steps.flatMap(dx => steps.map(dy => [dx, dy])).filter(([, dy]) => Math.abs(dy) <= low / 2 - r)
      : stepped ? [0, -.5, .5, -1, 1, -1.5, 1.5, -2, 2].flatMap(dx => steps.filter(dy => Math.abs(dy) <= reach).map(dy => [dx * gap, dy])) : round_;
  for (const p of [...people].sort((a, b) => a.row - b.row || a.value - b.value || near(a, b))) {
    const cx = p.left ? L + left / 2 : X(p.row), cy = p.none ? base + 4 + low / 2 : Y(p.value), room = p.left || p.none || stepped ? gap - 2 : 1.1 * r, spots = places(p), clear = ([dx, dy]) => Math.min(...placed.map(q => Math.hypot(q.x - cx - dx, q.y - cy - dy))), [dx, dy] = spots.find(s => clear(s) >= room) || spots.reduce((a, b) => clear(b) > clear(a) ? b : a); placed.push({ p, x: cx + dx, y: cy + dy });
  }
  for (const { p, x, y } of placed.sort((a, b) => (a.p.of === w.picked) - (b.p.of === w.picked))) spot(add, w, p, x, y, r);
  return svg;
}
const drawing = (w, W) => w.cloud ? inCloud(w, W) : inRows(w, W);

// ---- the words
const ofMany = words => words.replace(/^who is /, 'who are ').replace(/^who walks /, 'who walk ');   // the words of a group, for more than one person
const onlyOf = ({ state }) => { const [key, value] = state.only.split(':'); return key && ofMany(LISTED.get(key).states.find(s => s[0] === value)[2]); };
const titleOf = w => { const S = LISTED.get(w.state.show), B = w.state.by === 'none' ? null : measure(w.state.by, S), only = onlyOf(w); return S.name + (B ? `, by ${lower(B.name)}` : '') + (only && `. Only people ${only}`); };
const counted = w => `${many(w.people.length, 'person', 'people')} from ${many(w.families, 'family', 'families')}, in ${many(w.papers.length, 'paper')}`, describe = w => `${titleOf(w)}. ${counted(w)}.`;
const strong = words => make('strong', {}, words), across = (of, turn) => turn ? [100 - of[0], 100 - of[2], 100 - of[1]] : of, wordOf = w => w.kind === 'order' ? 'link' : 'difference';
const points = v => { const n = whole(v); return n ? `${Math.abs(n)} ${n < 0 ? 'fewer' : 'more'}` : '0'; }, spanOf = of => `95% range ${points(of[1])} to ${points(of[2])}`;
/* The picked group, everyone else, and the two of them as they stand after "people". */
const ownOf = w => w.picked >= 0 && !w.cloud ? w.groups.states[w.picked][2] : '', isTwo = w => w.groups?.states.length === 2, restOf = w => isTwo(w) ? w.groups.states[1 - w.picked][2] : w.cloud ? 'other changes' : 'everyone else', othersOf = w => isTwo(w) ? ofMany(restOf(w)) : 'others';

/* What the dots and lines stand for. */
function keyOf(w) {
  const rings = uniq([w.people.some(p => p.ring) && w.V.ring, w.people.some(p => p.ringed) && w.R.ring].filter(Boolean)), bar = !w.cloud && w.V.kind === 'number' && rowsOf(w).some(row => row.some.length > 2);
  const inside = w.picked >= 0 && w.people.some(p => p.of === w.picked), outside = inside && w.people.some(p => p.of !== w.picked);
  return [...(inside ? [['dot', HUES[1], ofMany(w.groups.states[w.picked][2])]] : []), ...(outside ? [['dot', HUES[0], ofMany(restOf(w))]] : []), ...(rings.length ? [['ring', HUES[0], rings.join(', or ')]] : []), ...(bar ? [['bar', INK, 'the middle value']] : [])];
}

/* The middle value of some people, and of the picked group beside the others. */
const middleOf = ({ V }, some) => { const m = halfway(some.map(p => p.value)); return inWords(V, m, m === 0 && some.some(p => p.none)); };
const middles = w => { const [mine, rest] = [true, false].map(own => w.people.filter(p => (p.row === w.picked) === own)); return `The middle value is ${middleOf(w, mine)} for those ${ofMany(ownOf(w))}, and ${middleOf(w, rest)} for ${isTwo(w) ? 'those ' : 'the '}${othersOf(w)}. `; };

/* The answer in a few sentences, as the parts of a paragraph. */
function finding(w) {
  const { V, R, main, people, picked } = w, own = ownOf(w), others = othersOf(w), middle = some => middleOf(w, some);
  if (!people.length) return [R ? 'No paper here gives both for the same person. Choose something else.' : 'Nobody here has this. Choose something else.'];
  if (!w.kind) {
    if (R && uniq(people.map(p => p.row)).length === 1) return ['Everyone in this chart is in the same group, so there is nothing to compare.'];
    if (V.kind !== 'number') return [R && !w.cloud ? 'Pick a group under the chart to compare it with everyone else.' : 'The numbers in the chart say how many people.'];
    if (!R) { const s = people.map(p => p.value).sort((a, b) => a - b), q = f => { const k = f * (s.length - 1), i = Math.floor(k); return s[i] + (k - i) * ((s[i + 1] ?? s[i]) - s[i]); }; return ['The middle value is ', strong(middle(people)), `, and half of these people lie between ${round(q(.25), 1)} and ${round(q(.75), 1)}.`]; }
    const rows = rowsOf(w).filter(row => row.k !== undefined && row.some.length > 2).map(row => [halfway(row.some.map(p => p.value)), row.name]).sort((a, b) => a[0] - b[0]);
    return [rows.length > 1 && rows[0][0] < rows.at(-1)[0] ? `The middle value goes from ${round(rows[0][0], 1)} (${rows[0][1]}) to ${round(rows.at(-1)[0], 1)} (${rows.at(-1)[1]}). ` : '', 'Pick a group under the chart to compare it with everyone else.'];
  }
  if (main.few) return tooFew(w, own, others);
  if (w.kind === 'shares') return [`How many of the ${main.counts[1]} people ${ofMany(own)}, and of the ${main.counts[3]} ${others}, are of each kind:`];
  if (w.kind === 'share') { const [a, all, b, rest] = main.counts; return [strong(verdict(w) + ' '), strong(`${a} of ${all}`), ` people ${ofMany(own)} have ${V.noun}, and `, strong(`${b} of ${rest}`), ` ${others}. In 100 people like these that would be ${whole(main.e) ? points(main.e) : '0 more'} (${spanOf(main.of)}).`]; }
  const turn = main.e < 50, [e, low, high] = across(main.of, turn).map(whole), says = turn ? V.less : V.more, range = `(95% range ${low} to ${high}, and 50 would be no difference). `, sentence = [];
  const [mine, rest] = [true, false].map(own => people.filter(p => (p.row === picked) === own)), apart = w.kind === 'group' && (halfway(mine.map(p => p.value)) - halfway(rest.map(p => p.value))) * (e === 50 ? 0 : main.e - 50);
  const pair = w.kind === 'order' ? `Take two people from different families, one of whom ${R.more}. ` : `Take one person ${own} and one ${isTwo(w) ? restOf(w) : 'of the others'}, from different families. `, who = w.kind === 'order' ? 'that person' : `the one ${own}`;
  if (whole(main.same) < 5) sentence.push('In ', strong(`${e} of 100`), ` such pairs, ${who} ${says} `, range);
  else { const ahead = whole(across(main.of, turn)[0] - main.same / 2), same = whole(main.same); sentence.push('In ', strong(`${ahead} of 100`), ` such pairs, ${who} ${says}. In ${100 - ahead - same} it is the other way round, and in ${same} both are alike. With those counted as half, that is `, strong(`${e} of 100`), ` ${range}`); }
  return [strong(verdict(w)), ' ', pair, ...sentence, w.kind === 'group' && V.kind === 'number' && middles(w) + (apart < 0 ? 'The two can point different ways, because in the pairs every family weighs the same. ' : ''), w.cloud && picked >= 0 && people.some(p => p.of === picked) && `This is about everyone in the chart, not only those ${ofMany(w.groups.states[picked][2])}.`].filter(Boolean);
}

/* Why there is no comparison. */
function tooFew(w, own, others) {
  const needs = `A comparison needs at least ${2 * CHART.least} families, with ${CHART.least} or more on each side.`;
  if (w.kind === 'order') return [strong('Too few to compare. '), w.main.taking < 2 * CHART.least ? `${w.main.taking ? `Only ${many(w.main.taking, 'family', 'families')} here can be set against each other` : 'No two families here can be set against each other'}. That takes at least ${2 * CHART.least}.` : `Nearly all families here are alike in ${lower(w.R.name)}, so there is too little to compare.`];
  const [a, b] = [true, false].map(mine => uniq(w.people.filter(p => (p.row === w.picked) === mine).map(p => p.family)).length);
  return !a ? [`Nobody ${own} is in this chart.`] : !b ? ['Everyone in this chart is in that group, so there is nobody to compare them with.'] : [strong('Too few to compare. '), `People ${ofMany(own)} come from ${many(a, 'family', 'families')} here, and ${isTwo(w) ? 'people ' : 'the '}${others} from ${b}. ${needs}`];
}

/* The same comparison once more: the name of the check, where that is, and what could be behind a difference that is not seen there. */
const CHECKS = {
  paper: ['Only pairs from the same paper', 'inside single papers', 'how each paper chose and tested its patients'], years: ['Only pairs who have had it about as long', 'among people who have had it about as long', 'the years that they have had it'],
  change: ['Only pairs with the same gene change', 'among people with the same gene change', 'the gene changes'], kin: ['People with the same gene change, related or not', 'among people with the same gene change', 'the gene changes'],
  silence: ['Where the papers say nothing, taken as “no”', 'where silence is taken as “no”', 'what the papers leave out'],
  ancestor: ['Families with one likely ancestor, counted as one', 'when families with one likely ancestor count as one', 'what these families have in common'],
};
const LEFT_OUT = { one: ['paper', v => paper(v).name], gene: ['gene change', v => v] }, listing = (some, last = 'and') => some.length > 1 ? `${some.slice(0, -1).join(', ')} ${last} ${some.at(-1)}` : some[0];

/* The answer in a few words, for the chart or for one of its kinds (c). What is not seen in one of the checks is not called clear, and what rests on one paper or one gene change, or was not
   confirmed inside single papers, is said to do so. */
const lostIn = ({ main, still, checks }) => sideOf(main, still) ? uniq(checks.filter(c => !LEFT_OUT[c.by] && ['goes', 'turns'].includes(fate(c, main, still))).map(c => CHECKS[c.by][1])) : [];
function verdict(w, c = w) {
  const { main, still, checks } = c, word = wordOf(w), lost = lostIn(c); if (!sideOf(main, still)) return `No clear ${word}.`; if (lost.length) return `A ${word}, but it is not seen ${listing(lost, 'or')}.`;
  const alone = w.papers.length === 1, rests = [...(alone ? [['paper', 4]] : []), ...checks.filter(k => k.hangs).map(k => [LEFT_OUT[k.by][0], k.hangs])], unseen = checks.some(k => k.by === 'paper' && fate(k, main, still) !== 'stays');
  const on = (some, how) => some.length > 0 && `${how} on one ${some.map(([thing]) => thing).join(' and one ')}`, but = [[on(rests.filter(r => r[1] > 2), 'rests'), on(rests.filter(r => r[1] < 3), 'may rest')].filter(Boolean).join(' and '), unseen && 'is not confirmed inside single papers'].filter(Boolean); return `A clear ${word}${but.length ? `, but it ${but.join(', and it ')}` : ''}.`;
}

/* What is left of a clear result without the one paper, or the one gene change, on which most of it hangs. */
function carried(check, word) {
  const [thing, called] = LEFT_OUT[check.by], name = called(check.without);
  return [`No single ${thing} carries the ${word}: without ${name}, which matters most, it is still clear.`, `Without ${name} too few are left to compare, though they go the same way. So the ${word} may rest on that one ${thing}.`,
    `Without ${name} ${check.few ? `too few are left to compare, and they do not show the ${word}` : `the ${word} is no longer clear`}. So it may rest on that one ${thing}.`, `Without ${name} the ${word} is not seen, so it rests on that one ${thing}.`, `Without ${name} nobody is left to compare, so the ${word} rests on that one ${thing}.`][check.hangs];
}

/* What the checks say. Each line comes with whether it sets a limit to the answer: those lines go along with the picture. */
function held(w, c = w) {
  const { main, still, checks } = c, word = wordOf(w), out = [], where = { stays: [], unsure: [], few: [] }; if (!checks || main.few) return out;
  for (const check of checks) {
    if (LEFT_OUT[check.by]) { out.push([carried(check, word), check.hangs > 0]); continue; }
    const [, inside, why] = CHECKS[check.by], Inside = cap(inside), now = sideOf(check, still), f = fate(check, main, still);
    if (!sideOf(main, still)) { if (now) out.push([`${Inside} there is a clear ${word}${whole(main.e) === still || now === Math.sign(main.e - still) ? '' : ', the other way round'}, so ${why} may ${check.by === 'silence' ? 'decide the answer' : 'hide it in the whole'}.`, true]); }
    else if (f === 'few' && check.by === 'paper') out.push([`${check.e === null ? 'No paper has' : 'Too few papers have'} ${w.kind === 'order' ? 'enough people to compare' : 'people of both groups, from different families'}. So the ${word} can also come from ${why}.`, true]);
    else if (where[f]) where[f].push(inside);
    else out.push([`${Inside} ${f === 'goes' ? `the ${word} is not seen, so it may` : f === 'turns' ? 'it is clearly the other way round, so in the whole it may' : 'it is smaller and no longer clear, so part of it may'} come from ${why}.`, true]);
  }
  const { stays, unsure, few } = where; if (unsure.length) out.unshift([`${cap(listing(unsure))} it cannot be told: the range is wide enough for the same ${word}, and for none.`, true]);
  if (stays.length) out.unshift([`The ${word} is still there ${listing(stays)}.`, false]); if (few.length) out.push([`Too few are left to check it ${listing(few)}.`, false]); return out;
}

const telling = w => w.each.filter(s => sideOf(s.main, 0) || held(w, s).length);   // the kinds that are clearly more or less common, in everyone or in a check

/* The lines that set a limit to the answer, for the picture. For kinds, each line once, with the kinds that it is about. */
function limitsOf(w) {
  const limits = c => held(w, c).filter(([, limit]) => limit).map(([words]) => words); if (w.kind !== 'shares' || w.main.few) return limits(w);
  return [...group(telling(w).flatMap(s => limits(s).map(words => [words, s.name])), l => l[0])].map(([words, some]) => `${listing(some.map(l => l[1]))}: ${lower(words)}`);
}

const OTHERWISE = { 'hereditary spastic paraplegia': 'spastic paraplegia', 'neuromuscular disease': 'a disease of muscle and nerve' };   // how the change shows itself in these people, in plain words

/* Everything that a careful reader would want to know before relying on this chart. Each note is what it says, in parts, and whether it goes along with the picture; set() changes the choices. */
function watch(w, set) {
  const { state, V, R, people, picked } = w, notes = [], keys = [state.show, state.by].map(k => k === 'cmtns_any' ? 'cmtns' : k), button = (words, change) => make('button', { type: 'button', cls: 'inline', on: { click: () => set(change) } }, words), known = w.kind && !w.main.few, own = ownOf(w), pairs = w.kind === 'order' || w.kind === 'group';
  const together = CHART.together.find(([a, some]) => (a === state.show && some.includes(state.by)) || (a === state.by && some.includes(state.show))) || CHART.together.find(([a, some]) => (a === keys[0] && some.includes(keys[1])) || (a === keys[1] && some.includes(keys[0])));
  if (together) notes.push({ say: [strong('These two go together by the way they are made. '), together[2]], goes: true });
  const parts = own && known ? [[people.filter(p => p.row === picked), `people ${ofMany(own)}`], [people.filter(p => p.row !== picked), isTwo(w) ? `people ${othersOf(w)}` : 'others']] : [[people, 'people in this chart']];
  const large = parts.map(([some, who]) => { const [id, most] = [...group(some, p => p.paper)].sort((a, b) => b[1].length - a[1].length)[0] || []; return id && R?.key !== 'paper' && some.length > 3 && most.length * 2 >= some.length && [id, most.length === some.length ? `All ${some.length} ${who}` : `${most.length} of the ${some.length} ${who}`]; }).filter(Boolean);
  for (const [id, some] of group(large, l => l[0])) notes.push({ say: [strong(`${some.map((l, k) => k ? l[1].replace('All', 'all') : l[1]).join(' and ')} are from one paper, `), cite(id), strong('.'), ' ', w.papers.length > 1 ? button('Leave it out', { without: [...state.without, id] }) : 'It cannot say what other places would find.'], goes: true });
  for (const [some, who] of parts) {
    const home = [...group(some, p => p.family).values()].sort((a, b) => b.length - a.length)[0]; if (home?.length > 3 && home.length * 3 >= some.length && home.length < some.length) notes.push({ say: [`${home.length} of the ${some.length} ${who} are one family. `, !known ? '' : pairs ? 'Every two families weigh the same, so its size does not decide the result.' : 'Everyone counts here, so a large family can decide the result.'], goes: known && !pairs });
  }
  const homes = new Set(people.map(p => p.family)); for (const [id, families] of Object.entries(CHART.shared)) { const n = families.filter(f => homes.has(f)).length; if (known && n > 2) notes.push({ say: [`${n} of the families in this chart, all from `, cite(id), ', probably have an ancestor in common. In the main result they count as separate families.'], goes: true }); }
  if (own && known && V.clock) { const [a, b] = [true, false].map(mine => halfway(people.filter(p => (p.row === picked) === mine && p.years !== null).map(p => p.years))); if (a !== null && b !== null && Math.abs(a - b) >= CHART.within) notes.push({ say: [strong(`They have not had it equally long. `), `At the middle, those ${ofMany(own)} had had it for ${many(Math.round(a), 'year')}, and the others for ${Math.round(b)}.`], goes: true }); }
  /* people in whom the change shows itself mainly in another way than as a nerve disease. The age when it began is then of that, and so is the start of their years */
  const dated = [state.show, state.by].some(k => ['onset', 'onset_group'].includes(k)), apart = people.filter(p => LISTED.get('illness').values[p.i]), other = apart.map(p => PERSON(p.id).analysis.disease).map(d => OTHERWISE[d] || d), timed = state.by === 'years' || (known && V.clock && state.by !== 'age' && apart.some(p => p.years !== null));
  if (other.length > 2 && ![state.by, state.show].includes('illness') && !state.only.startsWith('illness')) {
    const which = [...group(other, of => of)].sort((a, b) => b[1].length - a[1].length), one = which.length === 1; notes.push({ say: [`In ${other.length} of these people the change shows itself mainly ${one ? `as ${which[0][0]}` : `in another way: ${listing(which.map(([of, some]) => `as ${of} in ${some.length}`))}`}. ${dated ? 'The age is when that began. ' : timed ? 'Their years are counted from when that began. ' : ''}`, button('Show only people described mainly with a nerve disease', { only: 'illness:nerve' })], goes: true });
  }
  /* a sign that the paper of someone here blames on another gene, and tests without the age, which a chart of speeds leans on */
  const blamed = people.filter(p => [state.show, state.by].includes(PERSON(p.id).elsewhere?.[0])); if (blamed.length) notes.push({ say: [`In ${blamed.length} of these people the paper puts the ${lower(LISTED.get(PERSON(blamed[0].id).elsewhere[0]).name)} down to a change in another gene (${uniq(blamed.map(p => PERSON(p.id).elsewhere[1])).join(', ')}).`], goes: true });
  const ageless = people.filter(p => (p.ring && V.ring === CHART.ageless) || (p.ringed && R.ring === CHART.ageless)).length; const rings = people.filter(p => p.ring || p.ringed).length; if (ageless) notes.push({ say: [`For ${ageless} of the ${people.length} people the paper gives no age at the nerve test. They are ${rings === ageless ? 'the rings' : `${ageless} of the ${rings} rings`}. It matters because nerves are still speeding up in small children.`], goes: true });
  if ([V, R].some(v => v?.kind === 'yes')) notes.push({ say: [D.notes.silence], goes: true });
  const at = new Set(people.map(p => p.i)), twice = people.filter(p => CHART.repeats[p.i]?.some(i => at.has(i))).length; if (known && twice) notes.push({ say: [`Up to ${many(twice, 'person', 'people')} may be in this chart twice, because two papers may describe the same person.`] });
  if (known) notes.push({ say: ['What goes together need not be cause and effect, and papers often describe the more severe or unusual cases.'] });
  const looked = sum([...LOOKED.values()], n => n); if (looked > 4 && known) notes.push({ say: [`You have looked at ${looked} comparisons. Where nothing is going on, about ${CHART.chance} in 100 still look clear, by chance.`] });
  return notes;
}
const LOOKED = new Map();   // the charts seen since the page was opened, and how many comparisons each of them makes

/* The table of the kinds, such as the types of nerve disease, in words: the ones that are more or less common, each with how it holds up. */
const clearKinds = w => w.each.filter(s => sideOf(s.main, 0));
function kindsInWords(w) {
  const own = ofMany(ownOf(w)), others = othersOf(w), [, all, , rest] = w.main.counts, some = clearKinds(w);
  return some.length ? some.map(s => `${s.name}: ${lower(verdict(w, s))} ${s.main.counts[0]} of ${all} people ${own}, and ${s.main.counts[2]} of ${rest} ${others}. In 100 people like these that would be ${points(s.main.e)} (${spanOf(s.main.of)}).`).join(' ') : `None of these kinds is clearly more or less common in the ${all} people ${own} than in the ${rest} ${others}.`;
}

// ---- the picture to download
/* The chart with its title, what it rests on, the answer, what limits it and the credit, as one drawing that stands on its own. */
function picture(w) {
  const W = 960, pad = 28, wide = W - 2 * pad, { svg, add } = draw(W, 100, describe(w)), text = (x, y, words, size, a = {}) => add('text', { x, y, style: `font-size:${size}px;${a.bold ? 'font-weight:700;' : ''}`, class: a.soft ? '' : 'ink' }, words); let y = 14;
  const back = add('rect', { x: 0, y: 0, width: W, height: 100, fill: '#fff' }), write = (words, size, a = {}) => { for (const line of wrapped(words, wide * 13 / size, a.bold ? 700 : 400)) { y += size * 1.35; text(pad, y, line, size, a); } }, soft = words => { y += 3; write(words, 13.5, { soft: true }); };
  write(titleOf(w), 23, { bold: true }); y += 3; write(`${counted(w)}. Each dot is one person.${w.state.without.length ? ` Left out: ${w.state.without.map(id => paper(id).name).join(', ')}.` : ''}`, 15, { soft: true });
  const key = keyOf(w); if (key.length) {
    y += 24; let x = pad;
    for (const [shape, colour, words] of key) {
      const long = widthOf(words) * 14.5 / 13; if (x > pad && x + 18 + long > W - pad) { x = pad; y += 22; }
      if (shape === 'bar') add('line', { x1: x + 6, x2: x + 6, y1: y - 12, y2: y + 2, stroke: colour, 'stroke-width': 2.5, 'stroke-linecap': 'round' }); else add('circle', { cx: x + 6, cy: y - 5, ...dotOrRing(6, colour, shape === 'ring') }); text(x + 18, y, words, 14.5); x += 44 + long;
    }
  }
  const inner = drawing(w, wide), box = add('g', { transform: `translate(${pad} ${y += 18})` }); box.append(...inner.childNodes); y += Number(inner.getAttribute('viewBox').split(' ')[3]) + 8;
  const wordsOf = parts => make('p', {}, ...parts.filter(x => x?.tagName !== 'BUTTON')).textContent.trim(), limits = limitsOf(w); if (w.kind) write(w.kind === 'shares' && !w.main.few ? kindsInWords(w) : wordsOf(finding(w)), 15.5); y += 4;
  if (limits.length) soft(limits.join(' ')); for (const note of watch(w, () => {}).filter(note => note.goes)) soft(wordsOf(note.say));
  y += 10; write(`${w.kind && !w.main.few ? 'What goes together need not be cause and effect, and papers often describe the more severe or unusual cases. ' : ''}Read from published papers by AI. CMT2E evidence, version ${D.version}, free to use with credit (CC BY 4.0). ${D.site}`, 13, { soft: true }); y += 20;
  back.setAttribute('height', y); svg.setAttribute('viewBox', `0 0 ${W} ${y.toFixed(0)}`); svg.setAttribute('width', W); svg.setAttribute('height', y.toFixed(0));
  for (const el of svg.querySelectorAll('*')) for (const a of ['data-go', 'data-tip', 'data-home', 'data-pick', 'pointer-events']) el.removeAttribute(a);
  const letters = [...document.styleSheets].flatMap(s => [...s.cssRules]).filter(r => r instanceof CSSFontFaceRule).map(r => r.cssText).join(''), look = document.createElementNS('http://www.w3.org/2000/svg', 'style');
  look.textContent = `${letters}text{font-family:Atkinson,Helvetica,Arial,sans-serif;font-size:13px;fill:#53616e}.ink{fill:${INK}}.rule{stroke:#e4eaf0;stroke-width:1}.axis{stroke:#9aa8b5;stroke-width:1}`; svg.prepend(look); return svg;
}

function keep(name, file) { const a = make('a', { href: URL.createObjectURL(file), download: name }); document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 5000); }
async function savePicture(w, png) {
  const svg = picture(w), file = new Blob([new XMLSerializer().serializeToString(svg)], { type: 'image/svg+xml' }); if (!png) { keep('cmt2e-chart.svg', file); return; }
  const image = new Image(), from = URL.createObjectURL(file), much = 2.5, canvas = make('canvas', { width: svg.getAttribute('width') * much, height: svg.getAttribute('height') * much }); image.src = from; await image.decode(); await new Promise(go => setTimeout(go, 120));   // the letters are read after the picture
  canvas.getContext('2d').drawImage(image, 0, 0, canvas.width, canvas.height); URL.revokeObjectURL(from); canvas.toBlob(blob => keep('cmt2e-chart.png', blob), 'image/png');
}

// ---- the page
const DAY = { exam: 'examination', nerve: 'nerve_test', walk: 'walking' };
/* The people of a chart with their numbers, for a file. */
function numbersOf({ V, R, people, picked }) {
  const plainly = (v, i) => v.states ? v.states[v.values[i]][0] : v.values[i], head = v => v.key === 'onset' ? 'age_when_it_began_middle' : v.key, days = uniq([V, R].map(v => v?.clock).filter(Boolean)), { age, years } = CHART.clocks;
  return [['record_id', 'change', 'family_key', 'source_id', 'paper', head(V), ...(R ? [head(R)] : []), ...(picked >= 0 ? ['in_the_picked_group'] : []), ...days.flatMap(d => [`age_at_${DAY[d]}`, `years_since_it_began_at_${DAY[d]}`]), 'note'],
    ...people.map(p => [p.id, p.change, p.family, p.paper, paper(p.paper).name, p.none ? 'no response' : plainly(V, p.i), ...(R ? [p.left ? 'no response' : plainly(R, p.i)] : []), ...(picked >= 0 ? [p.of === picked ? 'yes' : 'no'] : []), ...days.flatMap(d => [age.values[d][p.i], years.values[d][p.i]]), [p.ring && V.ring, p.ringed && R.ring].filter(Boolean).join('; ')])];
}

function ownChart(asked) {
  const { state, strange } = readChart(asked), chart = make('div', { cls: 'scroll' }), title = make('figcaption'), key = make('p', { cls: 'key' }), picks = make('div', { cls: 'off-paper' }), said = make('div', { cls: 'said-of' }), command = make('pre'); let w, wide;
  const PARTS = ['Who they are', 'Time', 'When it began', 'Severity', 'Nerve tests', 'Signs'], room = () => { const all = Math.min(1240, document.documentElement.clientWidth) - (narrow() ? 32 : 48); return all > 1000 ? all - 412 : all; };
  const both = make('div', { cls: 'both' }), set = change => { Object.assign(state, change); settled(state); redrawn(both, () => show(true), () => said.querySelector('button') || picks.querySelector('button')); };
  const menu = (words, name, change) => { const box = make('select', { 'data-choice': name, on: { change: () => set(change(box.value)) } }); return [box, make('label', {}, words, box)]; };
  const [showBox, showLabel] = menu('Show', 'show', show => ({ show })), [byBox, byLabel] = menu('Compare by', 'by', by => ({ by })), [onlyBox, onlyLabel] = menu('Only people', 'only', only => ({ only }));
  const fill = (box, parts, value) => { box.replaceChildren(...parts.map(([part, options]) => { const all = options.map(([v, words, off]) => make('option', { value: v, disabled: off }, words)); return part ? make('optgroup', { label: part }, all) : all; }).flat()); box.value = value; }, sized = (words, n) => `${words}, ${many(n, 'person', 'people')}`;
  /* A part that is filled when it is opened, and again when the chart changes. */
  const folded = (name, fill) => { const head = make('summary'), box = make('div'), part = make('details', { on: { toggle: () => box.replaceChildren(...(part.open ? fill() : [])) } }, head, box); return { part, renew: () => { head.textContent = name(); box.replaceChildren(...(part.open ? fill() : [])); } }; };
  const col = (v, value, none) => [v.name, p => inWords(v, p[value], p[none], p), { sort: p => p[value] }];
  const everyone = folded(() => `The ${many(w.people.length, 'person', 'people')} in this chart`, () => [grid([['Person', p => link(at('person', p.id), p.id)], ['Gene change', p => p.change && link(at('change', p.change), p.change)], col(w.V, 'value', 'none'), ...(w.R && w.R.key !== 'protein_change' && w.R.key !== 'paper' ? [col(w.R, 'row', 'left')] : []), ['Paper', p => cite(p.paper)]], [...w.people].sort((a, b) => a.row - b.row || a.value - b.value), { trim: true, go: p => 'person/' + p.id, label: '' })]);
  const behind = folded(() => `The ${many(w.papers.length, 'paper')} behind this chart`, () => [make('ul', { cls: 'columns' }, w.papers.map(([id, some]) => make('li', {}, cite(id), `, ${many(some.length, 'person', 'people')} `, w.papers.length > 1 && make('button', { type: 'button', cls: 'inline', 'aria-label': `Leave out ${paper(id).name}`, on: { click: () => set({ without: [...state.without, id] }) } }, 'Leave out'))))]);
  const lists = () => {
    const S = LISTED.get(state.show), have = (v, also) => { const far = also ? farOf(also, v) : () => false; return w.chosen.filter(i => v.values[i] !== null && (!also || also.values[i] !== null) && !far(i)).length; }, by = (list, f) => PARTS.map(part => [part, list.filter(v => v.part === part).map(f)]).filter(([, some]) => some.length);
    fill(showBox, by(CHART.variables.filter(v => !['protein_change', 'paper'].includes(v.key)), v => [v.key, sized(v.name, have(v))]), state.show);
    fill(byBox, [['', [['none', 'Nothing: everyone together']]], ...by([...CHART.variables, ...Object.keys(CHART.clocks).map(k => ({ ...(measure(k, S) || { ...CHART.clocks[k], key: k }), part: 'Time' }))], v => { const n = v.values?.length ? have(v, S) : 0; return [v.key, sized(v.name, n), v.key === S.key || !n]; })], state.by);
    fill(onlyBox, [['', [['', sized('Everyone', CHART.ids.length)]]], ...CHART.only.map(k => { const v = LISTED.get(k), n = v.states.map((_, s) => v.values.filter(x => x === s).length); return [v.name, v.states.map(([s, words], i) => [`${k}:${s}`, sized(words, n[i]), n[i] < 3]).filter((o, i) => !o[2] || state.only === o[0] || v.states.length < 5)]; })], state.only);
  };
  const show = moved => {
    w = work(state); wide = room(); lists(); if (w.kind && !w.main.few) LOOKED.set(addressOf(state), w.each ? w.each.length : 1);
    const { groups, people } = w, own = groups ? groups.states.map(([k, name], n) => [k, name, people.filter(p => p.of === n).length]).filter(([k, , n]) => n > (groups.states.length > 5 ? 2 : 0) || k === state.pick).sort((a, b) => groups.states.length > 5 ? b[2] - a[2] : 0) : [], rest = w.among - people.length - w.far, answer = finding(w), notes = people.length ? watch(w, set) : [];
    const about = [`${counted(w)}. `, w.cloud && w.picked >= 0 && !people.some(p => p.of === w.picked) && `Nobody ${groups.states[w.picked][2]} is among them. `, rest > 0 && `For the other ${rest} of the ${w.among} people ${state.only || state.without.length ? 'chosen' : 'with signs of the disease'}, the papers do not say, or not in a way that can be compared. `, w.far > 0 && `${many(w.far, 'person is', 'people are')} left out, because the two results are from days more than ${CHART.days} years apart. `, 'Each dot is one person. '];
    title.replaceChildren(titleOf(w), make('span', {}, ...(people.length ? [about.filter(Boolean).join(''), make('span', { cls: 'off-paper' }, 'Choose a dot to open the record. The same people stand in the list below.')] : [answer[0]])));
    key.replaceChildren(...keyOf(w).map(([shape, colour, words]) => make('span', {}, make('i', { cls: shape, style: shape === 'dot' ? `background:${colour}` : shape === 'ring' ? `border:2px solid ${colour}` : `background:${colour}` }), words)));
    chart.replaceChildren(...(people.length ? [drawing(w, wide)] : []));
    picks.replaceChildren(...(own.length > 1 || state.pick ? [make('p', { cls: 'small' }, w.cloud ? 'Pick out one gene change' : 'Compare one group with everyone else'), make('div', { cls: 'whose', role: 'group', 'aria-label': 'Pick out one group' }, groups.states.length > 2 && make('button', { type: 'button', 'aria-pressed': String(!state.pick), on: { click: () => set({ pick: null }) } }, 'None'), own.map(([k, name, n]) => make('button', { type: 'button', 'data-key': `pick ${k}`, 'aria-pressed': String(k === state.pick), on: { click: () => set({ pick: k }) } }, `${name} (${n})`)))] : []));
    said.replaceChildren(...(strange.length && !moved ? [make('p', { cls: 'wrong' }, `The link names ${listing(strange.map(v => `“${v.slice(0, 40)}”`))}, which cannot be used here.`)] : []),
      ...(state.without.length ? [make('p', { cls: 'small' }, 'Left out: ', state.without.map((id, i) => [i ? ', ' : '', cite(id), ' ', make('button', { type: 'button', cls: 'inline', 'aria-label': `Put ${paper(id).name} back`, on: { click: () => set({ without: state.without.filter(x => x !== id) }) } }, 'Put it back')]))] : []),
      ...(people.length ? [make('h2', {}, 'What it shows'), make('p', { cls: 'answer' }, ...answer)] : []), ...(w.kind && !w.main.few ? [w.kind === 'shares' && kindsOf(w), make('p', { cls: 'small' }, 'The 95% range, or 95% confidence interval, says how far the number could move if other families had been seen.')].filter(Boolean) : []),
      ...holdsUp(w),
      ...(notes.length ? [make('h2', {}, 'What to watch for'), make('ul', {}, notes.map(note => make('li', {}, note.say)))] : []));
    command.textContent = `python3 any-chart.py "${onSite(addressOf(state))}"`;
    everyone.renew(); behind.renew(); both.dataset.papers = w.papers.map(([id]) => id).join(' ');
    if (moved) { history.replaceState(history.state, '', addressOf(state)); say(`${titleOf(w)}. ${counted(w)}. ${w.kind === 'shares' && !w.main.few ? kindsInWords(w) : people.length ? said.querySelector('.answer').textContent : answer[0]}`); }
  };
  chart.addEventListener('click', e => { const mark = e.target.closest('[data-pick]'); if (mark) set({ pick: w.groups.states[mark.dataset.pick][0] }); });
  chart.addEventListener('pointerover', e => { const home = e.target.dataset?.home; for (const dot of chart.querySelectorAll('[data-home]')) dot.classList.toggle('kin', !!home && dot.dataset.home === home); });
  const again = () => { if (!chart.isConnected) { removeEventListener('resize', again); return; } if (Math.abs(room() - wide) > 6) show(false); }; addEventListener('resize', again);
  const stop = words => !words || /[.?!]$/.test(words) ? words || '' : words + '.', cited = () => [CITE(), ...w.papers.map(([id]) => { const p = paper(id); return [stop(p.name), stop(p.title), stop([p.journal, p.year].filter(Boolean).join(' ')), p.doi ? `https://doi.org/${p.doi}` : p.url].filter(Boolean).join(' '); })].join('\n');
  show(false); if (!document.fonts.check('13px Atkinson')) document.fonts.load('13px Atkinson').then(() => { if (chart.isConnected) show(false); });   // the lines are broken by how wide the letters are
  both.append(make('div', {}, title, key, chart, picks), said, make('div', {},
    make('div', { cls: 'actions' }, make('button', { type: 'button', on: { click: () => savePicture(w, true) } }, 'Picture for slides (PNG)'), make('button', { type: 'button', on: { click: () => savePicture(w, false) } }, 'Picture (SVG)'),
      make('button', { type: 'button', on: { click: () => save('cmt2e-chart.csv', numbersOf(w)) } }, 'Numbers (CSV)'), copyButton('Copy a link to this chart', () => onSite(addressOf(state))), copyButton('Copy the sources', cited)),
    everyone.part, behind.part, make('details', {}, make('summary', {}, 'Work out the numbers yourself'),
      make('p', {}, 'This program reads the public file and works out the numbers of this chart with other tools: ', link(`${D.repo}/blob/main/examples/any-chart.py`, 'any-chart.py'), '. It needs Python 3 with pandas and numpy.'), command, copyButton('Copy the command', () => command.textContent))));
  const start = ([words, to]) => make('li', {}, make('a', { href: '#/chart?' + to, on: { click: e => { if (e.ctrlKey || e.metaKey || e.shiftKey) return; e.preventDefault(); set(readChart(new URLSearchParams(to)).state); } } }, words));
  return make('figure', { cls: 'live mine' }, make('ul', { cls: 'chips', 'aria-label': 'Questions to start from' }, CHART.starts.map(start)), make('div', { cls: 'tools filters' }, showLabel, byLabel, onlyLabel), both);
}

/* On the front page: the first question of the list with its real chart, and the way to make one's own. */
function chartToTry() {
  const [[question, choices], ...others] = CHART.starts, to = '#/chart?' + choices, w = { ...work(readChart(new URLSearchParams(choices)).state), least: Infinity }, box = make('a', { href: to, 'aria-label': `${question} Open this chart` });
  const room = () => { const all = Math.min(1240, document.documentElement.clientWidth) - 48; return narrow() ? all + 16 : matchMedia('(min-width: 62.5em)').matches ? Math.round((all - 64) * .58) : all - 48; }, drawn = () => { wide = room(); const svg = drawing(w, wide); svg.style.maxWidth = `${wide * 1.3}px`; for (const dot of svg.querySelectorAll('[data-go]')) dot.removeAttribute('data-go'); box.replaceChildren(svg); }; let wide;
  const again = () => { if (!box.isConnected) removeEventListener('resize', again); else if (Math.abs(room() - wide) > 6) drawn(); }; addEventListener('resize', again); drawn();
  if (!document.fonts.check('13px Atkinson')) document.fonts.load('13px Atkinson').then(() => { if (box.isConnected) drawn(); });
  return make('section', { cls: 'try' }, make('div', {}, make('h2', {}, 'Make your own chart'),
      make('p', {}, 'Choose what to show and what to compare it by. You get the chart, how sure the difference is, and the papers behind it. Save it for your slides, or send the link.'),
      make('p', {}, make('a', { cls: 'button main', href: '#/chart' }, 'Make a chart')), make('p', { cls: 'small soft' }, 'Or start from a question:'),
      make('ul', { cls: 'chips' }, [others[2], others[6], others[5]].map(([words, to]) => make('li', {}, link('#/chart?' + to, words))))),
    make('figure', { cls: 'live mine' }, make('figcaption', {}, link(to, question), make('span', {}, `${w.people.length} of the ${w.among} people ${onlyOf(w)}, the ones whose papers give an age that can be compared. Each dot is one person${w.people.some(p => p.ring) ? ', and a ring an age given only as a range' : ''}.`)), box,
      make('p', {}, strong(verdict(w)), ' ', middles(w), link(to, 'See each change, and how sure this is'), '.')));
}

/* How many are of each kind in the picked group and among the others. */
function kindsOf(w) {
  const { groups, picked } = w, firm = s => sideOf(s.main, 0) && !lostIn(s).length, cell = s => make('tr', {}, make('th', { scope: 'row' }, s.name), make('td', {}, s.main.counts[0]), make('td', {}, s.main.counts[2]), make('td', {}, (firm(s) ? strong : String)(whole(s.main.e) ? points(s.main.e) : '0 more'), make('small', {}, `${points(s.main.of[1])} to ${points(s.main.of[2])}`)));
  return make('div', {}, make('table', { cls: 'shares' }, make('thead', {}, make('tr', {}, ['', groups.states[picked][1], isTwo(w) ? groups.states[1 - picked][1] : 'Others', 'In 100 people'].map(words => make('th', {}, words)))), make('tbody', {}, w.each.map(cell))),
    make('p', { cls: 'small' }, w.each.some(firm) ? 'Below each number is its 95% range. The difference is clear where the number is bold.' : w.each.some(s => sideOf(s.main, 0)) ? 'Below each number is its 95% range. Where the range leaves out 0, the difference does not hold in every check below, so none is clear.' : 'Below each number is its 95% range. None of the differences is clear.'));
}

/* Whether the answer holds up: the checks as a picture and in words. For kinds, one part for each that has something to tell, to be opened. */
function holdsUp(w) {
  const parts = c => { const lines = held(w, c); return [c.checks.length > 0 && tracks(w, c), lines.length > 0 && make('ul', {}, lines.map(([words]) => make('li', {}, words)))].filter(Boolean); };
  const all = !w.kind || w.main.few ? [] : w.kind !== 'shares' ? parts(w) : telling(w).map(s => make('details', {}, make('summary', {}, `${s.name}: ${lower(verdict(w, s)).replace(/\.$/, '')}`), ...parts(s))); return all.length ? [make('h2', {}, 'Does it hold up?'), ...all] : [];
}

/* The result and its checks, one line each: a dot for the number and a bar for its range. In pairs from 0 to 100, or in 100 people from 100 fewer to 100 more. */
function tracks(w, { main, still, checks }) {
  const pairs = still === 50, turn = pairs && main.e < 50, at = v => pairs ? v : 50 + v / 2, shown = v => pairs || !whole(v) ? whole(v) : `${v < 0 ? '−' : '+'}${Math.abs(whole(v))}`;
  const row = (name, r, k) => { const [e, low, high] = r.of ? across(r.of, turn) : []; return make('div', { cls: 'check' }, make('span', { cls: 'test' }, name, '\u2002', make('small', {}, w.kind === 'order' ? `${r.taking} families` : `${r.families[0]} and ${r.families[1]} families`)), make('span', { cls: 'track', 'aria-hidden': 'true' }, make('span', {}, r.of && [make('i', { cls: 'reach', style: `left:${at(low)}%;width:${at(high) - at(low)}%;background:${HUES[0]}` }), make('i', { cls: 'at' + (k ? ' hollow' : ''), style: `left:${at(e)}%;--tint:${HUES[0]}` })])), make('span', { cls: 'scored' }, make('b', {}, r.of ? shown(e) : 'too few'), r.of && make('small', {}, make('span', { cls: 'unseen' }, '95% range '), `${shown(low)} to ${shown(high)}`))); };
  const named = c => LEFT_OUT[c.by] ? `Without ${LEFT_OUT[c.by][1](c.without)}, the ${LEFT_OUT[c.by][0]} that matters most` : CHECKS[c.by][0];
  return make('div', { cls: 'tests checks' }, scaleOf(pairs ? [['never', 0], ['no difference', 50], ['always', 100]] : [['fewer', '−100'], ['no difference', 0], ['more', '+100']]), row('Everyone in the chart', main, 0), ...checks.map(c => row(named(c), c, 1)));
}
