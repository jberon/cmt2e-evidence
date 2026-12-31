/* Checking the dataset against the papers. The quick check asks for one fact at a time, with the words of the paper beside it, and is for anyone. A
   card is a person, a group of people who were tested, a laboratory study or a family tree, and its facts are sentences that are right or wrong. make_page.py puts the cards in a random order that nobody chose, so the first cards
   that anyone does are a random sample. The answers stay in the visitor's browser until they copy or send them. */
const SHOWN = 10; // facts on a card. A person with more gets a random choice of them.

/* A number that depends on the words only, to choose at random and yet show everyone the same card. */
function mix(words) {
  let h = 2166136261;
  for (const c of words) h = Math.imul(h ^ c.codePointAt(0), 16777619);
  h = Math.imul(h ^ (h >>> 16), 0x85ebca6b); h = Math.imul(h ^ (h >>> 13), 0xc2b2ae35);
  return (h ^ (h >>> 16)) >>> 0;
}

function personCard(p) {
  const r = p.printed, a = p.analysis, c = D.changes[p.change], source = paper(p.paper), kin = D.families[a.family_key] || {}, facts = [];
  const add = (kind, words, at) => words && facts.push({ kind, words, at });
  const from = (part, k) => [spots(p.id, part)[k]], each = text => (text || '').split('; ').filter(Boolean);
  const dna = c && c.dna.find(d => d.id === a.variant_id) || {};
  const same = c ? uniq([c.protein, dna.dna]).filter(x => x && x !== p.change) : [];
  add('gene change', c && `The NEFL change is ${p.change}${same.length ? `, which is the same as ${same.join(' and ')}` : ''}.${dna.also ? ` Older names for it: ${dna.also}.` : ''}`);
  add('age', began(p) && (num(began(p)) !== null ? `The disease began at age ${began(p)}.` : `When the disease began, in the paper’s words: ${began(p)}.`));
  add('age', r.age_at_exam_years && `Age when examined: ${r.age_at_exam_years}.`);
  add('age', r.age_at_last_followup_years && `Age when last seen: ${r.age_at_last_followup_years}.`);
  add('age', r.deceased_age && `Age at death: ${r.deceased_age}.`);
  add('sign', r.first_symptom && `First sign: ${r.first_symptom}.`);
  add('person', a.sex && `This person is ${a.sex}.`);
  add('person', { heterozygous: 'One of the two copies of the gene is changed (heterozygous).', homozygous: 'Both copies of the gene are changed (homozygous).' }[r.zygosity]);
  add('person', r.affected === 'no' && 'This person has no signs of the disease.');
  add('name of the disease', r.phenotype_reported && `The paper calls the disease ${r.phenotype_reported}.`);
  add('name of the disease', r.neuropathy_type_reported && `Type of nerve disease, in the paper’s words: ${r.neuropathy_type_reported}.`);
  add('family', { yes: 'The change is new in this person: the parents do not have it.', assumed: 'The paper takes the change to be new in this person, without a test of both parents.', [MOSAIC]: 'The change came from a parent who has it in only part of the cells (a mosaic).' }[freshIn(p)] || (a.inheritance_group === 'mosaic' ? 'This person has the change in only part of the cells (a mosaic).' : firstWith(p) ? 'The change was new in a parent, who passed it on to this person.' : ''), kin.de_novo_place && [kin.de_novo_place]);
  add('family', { yes: 'The change goes with the disease in the family.', 'affected relatives carry it': 'Affected relatives carry the change too.', no: 'The change does not go with the disease in the family.' }[kin.segregation], kin.segregation_place && [kin.segregation_place]);
  for (const x of each(r.features)) add('sign', `Found: ${x}.`);
  add('sign', hears(p) && `Hearing: ${hears(p)}.`);
  for (const x of each(r.cns_involvement)) add('sign', `Brain and spinal cord: ${x}.`);
  for (const [what, words, , , k] of D.walking[p.id] || []) add('walking or score', `${what}: ${words}.`, from('walking', k));
  for (const [scale, value, visit, , , k] of D.scores[p.id] || []) add('walking or score', `Score on the ${scale}${visit ? ` (${visit})` : ''}: ${value}.`, from('scores', k));
  for (const [, age, nerve, side, measure, site, segment, value, unit, k] of D.nerves[p.id] || []) {
    const what = { 'motor nerve conduction velocity': 'motor speed (MNCV)', 'sensory nerve conduction velocity': 'sensory speed (SNCV)', CMAP: 'motor response (CMAP)', SNAP: 'sensory response (SNAP)' }[measure] || measure.replace(/^other[:,] /, '');
    add('nerve test', `${cap([side, nerve].filter(Boolean).join(' '))} nerve, ${what}${[site, segment].filter(Boolean).map(x => ', ' + x).join('')}${age ? `, at age ${age}` : ''}: ${SILENT.test(value) ? 'no response' : value + (unit && num(value) !== null ? ' ' + unit : '')}.`, from('nerves', k));
  }
  for (const [limb, part, side, grade, scale, weakness, , k] of D.strength[p.id] || []) add('muscle strength', `Strength of the ${limb}, ${part}${side ? `, ${side}` : ''}: ${strengthOf(limb, grade, scale, weakness)}.`, from('strength', k));
  for (const [site, tissue, , found, , k] of D.biopsies[p.id] || []) add('biopsy or blood', `Biopsy, ${[site, tissue].filter(Boolean).join(' ')}: ${found}.`, from('biopsies', k));
  for (const [test, value, unit, , raised, k] of D.blood[p.id] || []) add('biopsy or blood', `Blood, ${test}: ${[value, unit].filter(Boolean).join(' ') || (raised === 'yes' ? 'raised' : 'normal')}.`, from('blood', k));
  const seen = r.age_at_last_followup_years || r.deceased_age || ['nerves', 'scores', 'walking', 'strength', 'biopsies', 'blood', 'images'].some(t => (D[t] || {})[p.id]); // an age may stand beside any of these
  const silent = [!a.sex && 'this person’s sex', !began(p) && 'the age when the disease began', !r.age_at_exam_years && !seen && 'the age when examined', !D.nerves[p.id] && 'numbers from nerve tests', !D.walking[p.id] && !r.ambulation && 'any word on walking', !hears(p) && 'any word on hearing'].filter(Boolean);
  if (silent.length) facts.push({ kind: 'something missing', words: `The paper does not give ${silent.length > 1 ? silent.slice(0, -1).join(', ') + ' or ' + silent.at(-1) : silent[0]}.` });
  return { title: `${c ? p.change : 'A person'} in ${source.name}`, about: r.individual_label ? `The paper calls this person “${r.individual_label}”.` : 'The paper gives this person no name or number.', open: 'Open the paper at this person', source, quote: r.quote, at: spots(p.id, 'person'), facts, more: ['person', p.id] };
}

function groupCard(g) {
  const source = paper(g.source_id), facts = [], add = (words, at) => words && facts.push({ kind: 'tested group', words, at });
  add(g.n_tested && `${Number(g.n_tested).toLocaleString('en')} ${g.n_tested_unit} were tested or counted.`, g.tested_place && [g.tested_place]);
  add(g.n_nefl && `${g.n_nefl === '0' ? 'None of them' : g.n_nefl === '1' ? { people: 'One person', 'index patients': 'One index patient', families: 'One family' }[g.n_nefl_unit] : `${g.n_nefl} ${g.n_nefl_unit}`} had an NEFL change that the authors hold responsible.`, g.nefl_place && [g.nefl_place]);
  add(num(g.n_nefl_uncertain) > 0 && `${g.n_nefl_uncertain} more had an NEFL change of uncertain meaning.`);
  add(g.nefl_variants && `The NEFL changes found: ${g.nefl_variants}.`);
  add(g.country && `Where the people come from: ${g.country}.${g.country_from === 'authors\' addresses' ? ' The paper does not say so. This is where its authors work.' : ''}`);
  add(g.condition && `What they were tested for: ${g.condition}.`);
  add(g.who_was_tested && `Who they were: ${g.who_was_tested}.`);
  add(g.ruled_out_first && (g.ruled_out_first.startsWith('nothing') ? `Nobody was left out of the count for having another cause${g.ruled_out_first.slice(7)}.` : `Ruled out before this test: ${g.ruled_out_first}.`));
  add({ screened: 'Everyone counted here was tested for NEFL.', 'screened unless solved': 'Everyone counted here was tested for NEFL, except people in whom another cause was found first.', 'solved only': 'Only people with a known genetic cause are counted.', 'chosen for NEFL': 'These people were picked because they have an NEFL change.' }[g.kind_of_count]);
  return { title: `People tested in ${source.name}`, about: 'A group of patients who were tested, and how many of them had an NEFL change.', open: 'Open the paper at this group', source, quote: [g.quote_tested, g.quote_nefl].filter(Boolean).join(' … '), at: [g.tested_place || g.nefl_place], facts, more: ['groups'] };
}

function studyCard(m) {
  const facts = [], add = (words, at) => words && facts.push({ kind: 'laboratory study', words, at }), [, review, table] = (m.variant_named_in || '').match(/^(PMC\d+)(?:, (Table \d+))?: /) || [];
  add(m.change !== 'NR' ? `The study is about the NEFL change ${m.change}${!review && m.variant_as_printed && m.variant_as_printed !== m.change ? `, which the paper prints as ${m.variant_as_printed}` : ''}.` : `The study is not about one change that people carry. It used: ${m.variant_as_printed}.`,
    review && [[`${table ? `${table} of the review` : 'The full text of'} ${review}, because the abstract does not name the change`, `https://pmc.ncbi.nlm.nih.gov/articles/${review}/`]]);
  add(`What was studied: ${m.model}.`);
  add(`Kind of study: ${m.study_kind}.`);
  add(/^none\b/.test(m.intervention_tested) ? 'Nothing was tested to undo the effect of the change.' : `What was tested to undo the effect of the change: ${m.intervention_tested}.`);
  if (m.quote.replace(/\.$/, '') !== m.title.replace(/\.$/, '')) add('The sentence quoted above is what this study found.');
  return { title: `A laboratory study: ${m.name}`, about: m.evidence_source === 'abstract' ? 'Only the free abstract was read.' : '', open: m.evidence_source === 'abstract' ? 'Open the abstract' : 'Open the paper', source: { name: m.name, title: m.title, url: m.url }, quote: m.quote, at: [m.place], facts, more: ['models'] };
}

/* A family tree is checked by laying our drawing beside the picture in the paper. */
function treeCard(key) {
  const t = D.trees[key];
  return { title: `A family tree: ${t.name}`, about: `The family has the NEFL change ${t.change}. Compare our drawing with the picture in the paper. The numbers below are the small ones beside the symbols in our drawing.`, open: 'Open the picture in the paper',
    source: paper(t.paper), at: [[t.figure, t.link]], show: () => pedigree(key, '', true), facts: t.facts.map(([words, at]) => ({ kind: 'family tree', words, at })), more: ['trees'] };
}

/* The papers that have cards, each with its cards in the random order. */
function byPaper() {
  const of = new Map([...D.people.map(p => [p.id, p.paper]), ...D.groups.map(g => [g.cohort_id, g.source_id]), ...Object.entries(D.trees).map(([key, t]) => [key, t.paper])]), listed = new Map(Object.entries(D.papers).map(([id, x]) => [x.pmid, id]));
  for (const m of D.models) of.set(m.study_row_id, listed.get(m.pmid) || m.pmid);
  return group(D.cards, id => of.get(id));
}

function cardOf(id) {
  const p = D.people.find(x => x.id === id), g = D.groups.find(x => x.cohort_id === id), m = D.models.find(x => x.study_row_id === id);
  return p ? personCard(p) : g ? groupCard(g) : m ? studyCard(m) : D.trees[id] ? treeCard(id) : null;
}

/* The facts to show: all of them, or the first two, the last one and a random choice of the rest. */
function chosen(id, facts) {
  if (facts.length <= SHOWN) return facts;
  const ends = [facts[0], facts[1], facts.at(-1)], some = facts.slice(2, -1).sort((x, y) => mix(id + x.words) - mix(id + y.words)).slice(0, SHOWN - ends.length);
  return facts.filter(f => ends.includes(f) || some.includes(f));
}

// ---- the answers, kept in this browser as { card: { fact: [answer, note, kind, order: how the card came, the version of the data] } }
const ANSWERS = { right: 'Right', wrong: 'Wrong', unsure: 'Can’t tell' };
const STORES = [], keeps = () => STORES.every(s => s.safe);
let toGitHub = () => {}; // brings the address of the button for GitHub up to date, because it carries the answers
let shownAgain = () => {}; // what a page does when another tab has changed the answers, or when the browser stops keeping them

/* Words that this browser keeps for the visitor, as { card or list: { name: value } }. The page may be open in two tabs, so each change starts from what the browser holds at that moment. A browser that is full or
   told to keep nothing loses them when the page is closed, and then the page says so. What it could not keep is changed again on top of the rest as soon as it can. */
function kept(key, fits) {
  let here = null, late = [];
  const held = () => {
    let x = null;
    try { x = localStorage.getItem(key); } catch { s.safe = false; }
    try { x = JSON.parse(x); } catch { x = null; }
    return x && typeof x === 'object' ? Object.fromEntries(Object.entries(x).map(([name, all]) => [name, Object.fromEntries(Object.entries(all || {}).filter(([, value]) => fits(value)))])) : null;
  };
  const again = x => { late.forEach(f => f(x)); return x; };
  const s = { safe: true, all: () => here = here || again(held() || {}) };
  s.change = f => {
    const was = s.safe, now = held(); late.push(f);
    if (now) here = again(now); else f(s.all());
    try { localStorage.setItem(key, JSON.stringify(here)); s.safe = true; late = []; } catch { s.safe = false; addEventListener('beforeunload', ask); }
    if (s.safe !== was) shownAgain();
    toGitHub();
  };
  addEventListener('storage', e => { if (e.key === key && e.newValue) { here = null; shownAgain(); } });
  s.all(); STORES.push(s); return s;
}
const ask = e => { if (!keeps()) { e.preventDefault(); e.returnValue = true; } }; // the browser then asks before it closes the page

const GIVEN = kept('cmt2e-check', x => Array.isArray(x) && x[0] in ANSWERS), TYPED = kept('cmt2e-list', x => typeof x === 'string'), answers = GIVEN.all;
const answer = (card, fact, value, note, random) => GIVEN.change(all => { (all[card] = all[card] || {})[fact.words] = [value, value === 'right' ? '' : note, fact.kind, typeof random === 'string' ? random : random ? 'random' : 'picked', D.version]; });
const takeBack = (card, words) => GIVEN.change(all => { delete (all[card] || {})[words]; });
const everyAnswer = () => Object.entries(answers()).flatMap(([card, facts]) => Object.entries(facts).map(([fact, [value, note, kind, order, version = '']]) => ({ card, fact, value, note, kind, order, version })));
/* The three answers to choose from. The chosen one chosen again is taken back, but not by the second click of a double click. */
function picks(name, now, choose, undo) {
  let when = -1e4;
  const again = (b, e) => { if (now() !== b.value || performance.now() - when < 500) return; if (e.type === 'keyup') e.preventDefault(); b.checked = false; undo(); };
  return Object.keys(ANSWERS).map(v => { const b = make('input', { type: 'radio', name, value: v, checked: now() === v, on: { click: e => again(b, e), keyup: e => e.key === ' ' && again(b, e), change: () => { if (b.checked) { when = performance.now(); choose(v); } } } }); return b; });
}
/* The answers as a table, to copy or to download, with what was typed below the checking lists. add_answers.py reads it. */
const TYPED_IN = [['checked by', 'who'], ['left out', 'missing']], typedIn = (name, key) => (TYPED.all()[name] || {})[key] || '';
const asRows = (list, names) => [['card', 'order', 'kind', 'fact', 'answer', 'note', 'version'], ...list.map(x => [x.card, x.order, x.kind, x.fact, x.value, x.note, x.version]),
  ...names.flatMap(name => TYPED_IN.filter(([, key]) => typedIn(name, key)).map(([kind, key]) => [name, 'list', kind, '', '', typedIn(name, key), D.version]))];
const inCsv = rows => rows.map(r => r.map(v => `"${(v || '').replace(/"/g, '""')}"`).join(',')).join('\n');
const today = () => new Date(Date.now() - new Date().getTimezoneOffset() * 6e4).toISOString().slice(0, 10); // where the visitor is
const KEPT_HERE = () => keeps() ? 'Your answers are kept in this browser only, and nobody sees them until you send them. You can stop and go on later. Do that within a week, because Safari may delete them after seven days.' : 'This browser does not keep your answers. Copy or download them before you close the page.';
const tally = list => Object.fromEntries(Object.keys(ANSWERS).map(k => [k, list.filter(x => x.value === k).length]));

/* The share of mistakes that fits what was seen, from lowest to highest (Wilson, 95%). */
function likely(wrong, n) {
  const z = 1.96, mid = (wrong + z * z / 2) / (n + z * z), half = z * Math.sqrt(wrong * (n - wrong) / n + z * z / 4) / (n + z * z);
  return [Math.max(0, mid - half), mid + half].map(x => 100 * x < 10 ? (100 * x).toFixed(1).replace(/\.0$/, '') : Math.round(100 * x));
}

/* The ways to send the answers. What is copied, saved or sent is put together when the button is used, so it is never older than the answers. */
const isWrong = all => all.filter(x => x.value !== 'right').map(x => `- ${x.card}: ${x.fact} ${ANSWERS[x.value]}.${x.note ? ` ${x.note}` : ''}`);
/* The lines that an address has room for, each of them whole: one that is too long is left out, and shorter ones after it still go in. In an address, a space or a quotation mark takes three characters or more. */
function roomFor(lines, room) { return lines.filter(l => { const size = encodeURIComponent(l + '\r\n').length; if (size > room) return false; room -= size; return true; }); }
const inNumbers = all => { const n = tally(all); return `${n.right} right, ${n.wrong} wrong, ${n.unsure} can’t tell`; }, by = () => uniq(Object.keys(D.lists).map(name => typedIn(name, 'who')).filter(Boolean)).map(who => `Checked by: ${who}`);
const allAsText = () => [`CMT2E evidence ${D.version}, checked against the papers on ${today()}`, ...by(), inNumbers(everyAnswer()), '', inCsv(asRows(everyAnswer(), Object.keys(D.lists)))].join('\n');
function sending(byEmail = true) {
  const issue = () => { const all = everyAnswer(), n = tally(all), wrong = isWrong(all), some = roomFor(wrong, 5000), more = wrong.length - some.length; return `${D.repo}/issues/new?title=${encodeURIComponent(`Checked ${many(all.length, 'fact')}: ${n.right} right, ${n.wrong} wrong`)}&body=${encodeURIComponent(`${[`Version ${D.version}`, ...by()].join('\n')}\n\n${[...some, ...(more ? [`- and ${more} more, in the answers below`] : [])].join('\n')}\n\nAll my answers (use the button “Copy my answers”, then paste them here):\n\n`)}`; };
  const form = make('a', { cls: 'button', href: issue(), target: '_blank', rel: 'noopener', title: 'Opens a form on GitHub, where a free account is needed. What you send there is public.' }, 'Send them through GitHub'); toGitHub = () => { form.href = issue(); };
  return make('div', { cls: 'actions' }, byEmail && make('a', { cls: 'button', href: '#/contribute?about=my-answers' }, 'Send them by email'), form, copyButton('Copy my answers', allAsText), make('button', { type: 'button', on: { click: () => save('cmt2e-my-answers.csv', asRows(everyAnswer(), Object.keys(D.lists))) } }, 'Download them (CSV)'));
}

function result() {
  const all = everyAnswer(), n = tally(all), part = order => tally(all.filter(x => x.order === order)), blind = part('random'), quick = part('quick'), cards = uniq(all.filter(x => !['quick', 'list'].includes(x.order)).map(x => x.card)).length;
  if (!all.length) return null;
  const range = (x, where) => x.right + x.wrong >= 10 && `${where} fit a share of mistakes between ${likely(x.wrong, x.right + x.wrong).join('% and ')}%. More answers make that range narrower. `;
  return [make('h2', {}, 'Your answers so far'), make('p', {}, `You have checked ${many(all.length, 'fact')}${cards ? `, some of them on ${many(cards, 'card')}` : ''}: ${n.right} right, ${n.wrong} wrong, and ${n.unsure} where you could not tell. `,
      range(quick, 'The answers in the quick check'), range(blind, 'The cards that came in random order')),
    sending(),
    make('p', { cls: 'soft small' }, KEPT_HERE(), ' What you send through GitHub is public.')];
}

/* One fact with its three answers. */
let drawnAgain = [];
function question(id, fact, n, main_, random) {
  const said = () => (answers()[id] || {})[fact.words] || [], [value = '', note = ''] = said(), elsewhere = (fact.at || []).filter(([, to]) => !main_.includes(to));
  const why = make('input', { type: 'text', value: note, 'aria-label': 'What does the paper say?', placeholder: 'What does the paper say? (if you like)', hidden: !value || value === 'right', on: { input: e => said()[0] && answer(id, fact, said()[0], e.target.value.trim(), random) } });
  const three = picks('fact' + n, () => said()[0], v => { why.hidden = v === 'right'; answer(id, fact, v, why.value.trim(), random); progress(); }, () => { why.hidden = true; takeBack(id, fact.words); progress(); say('Taken back'); });
  drawnAgain.push(() => { const [v = '', words = ''] = said(); three.forEach(b => { b.checked = b.value === v; }); why.hidden = !v || v === 'right'; if (why !== document.activeElement) why.value = words; });
  return make('fieldset', { cls: 'fact' }, make('legend', {}, fact.words), elsewhere.length > 0 && make('p', { cls: 'soft small' }, 'See ', elsewhere.map(([place, to], j) => [j ? ', ' : '', make('a', { href: to, target: '_blank', rel: 'noopener' }, place)])), make('div', { cls: 'picks' }, three.map(b => make('label', { cls: 'pick ' + b.value }, b, ANSWERS[b.value]))), why);
}

const SHORTHAND = () => make('details', { cls: 'shorthand' }, make('summary', {}, 'Shorthand that papers use'), make('dl', { cls: 'said' }, [
  ['F, M', 'female, male'], ['In a family tree', 'squares are men, circles are women, filled means affected, and a line or a cross through a symbol means that the person has died'], ['Het, Hom', 'heterozygous (one copy of the gene is changed), homozygous (both are)'], ['AD, AR', 'autosomal dominant, autosomal recessive: how it is inherited'], ['+, −, ND, NA', 'found, not found, not done, not available. Look for a note under the table'],
  ['MNCV, SNCV', 'how fast a motor or a sensory nerve conducts, in metres per second'], ['CMAP, SNAP', 'how strong the response of a muscle or a sensory nerve is'], ['DTR, LE, UE', 'tendon reflexes, legs, arms'], ['CMTNS, FDS', 'the CMT neuropathy score and the functional disability scale. Higher is worse'],
  ['A gene change', 'E396K, Glu396Lys and p.Glu396Lys are the same. Ala is A, Arg R, Asn N, Asp D, Cys C, Gln Q, Glu E, Gly G, His H, Ile I, Leu L, Lys K, Met M, Phe F, Pro P, Ser S, Thr T, Trp W, Tyr Y, Val V, and a stop is *, X or Ter'],
].flatMap(([k, v]) => [make('dt', {}, k), make('dd', {}, v)])));

/* The quick check, a round of questions at a time. make_questions.py chose the facts by a rule and put them in order by chance. */
const ROUND = 20, SAME = { right: 'Yes, they match', wrong: 'No, they don’t match', unsure: 'I can’t tell' };
const quickDone = () => D.quick.filter(q => (answers()[q.about] || {})[q.says]).length;
// The first question without an answer after the last one that has an answer, so that nobody who came in at question 21 is sent back to the start. 0 when every one is answered.
const quickNext = () => { const done = D.quick.map(q => !!(answers()[q.about] || {})[q.says]); return 1 + done.indexOf(false, done.lastIndexOf(true) + 1) || 1 + done.indexOf(false); };
const quickAt = n => '#/check?' + new URLSearchParams({ quick: n });

function marked(text, word) {
  const same = new RegExp(word.replace(/[.*+?^${}()|[\]\\]/g, '\\$&').replace(/[-‐-―−]/g, '[-‐-―−]'), 'giu'), [before, after] = [/^\d/, /\d$/].map(digit => digit.test(word) ? /[0-9]/ : /\p{L}/u);
  for (let m; (m = same.exec(text)); same.lastIndex = m.index + 1) { const k = m.index, end = k + m[0].length; if (!before.test(text.charAt(k - 1)) && !after.test(text.charAt(end))) return [text.slice(0, k), make('mark', {}, text.slice(k, end)), text.slice(end)]; }
  return text;
}

function quickPage(n) {
  const q = D.quick[n - 1], fact = { words: q.says, kind: q.kind }, mine = (answers()[q.about] || {})[q.says] || [], prose = q.shown.length === 1 && !q.shown[0][0];
  const go = () => { location.hash = n % ROUND && n < D.quick.length ? quickAt(n + 1) : '#/check?done=' + n; };
  const row = k => make('tr', {}, make('th', { scope: 'row' }, q.shown[k][0] || 'No heading'), make('td', {}, q.hits.includes(k) ? marked(q.shown[k][1], q.mark) : q.shown[k][1]));
  const first = uniq([0, ...q.hits]), rest = q.shown.map((_, k) => k).filter(k => !first.includes(k)), pairs = ks => make('table', { cls: 'pairs' }, make('tbody', {}, ks.map(row)));
  const why = make('input', { type: 'text', value: mine[1] || '', id: 'why', on: { input: () => answer(q.about, fact, more.dataset.value, why.value.trim(), 'quick') } });
  const more = make('form', { cls: 'why', hidden: !mine[0] || mine[0] === 'right', 'data-value': mine[0], on: { submit: e => { e.preventDefault(); answer(q.about, fact, more.dataset.value, why.value.trim(), 'quick'); go(); } } }, make('label', { for: 'why' }, 'What is different, or what is unclear? You can leave this empty.'), why, make('button', { cls: 'button main' }, 'Next question'));
  const three = Object.entries(SAME).map(([k, words]) => make('button', { type: 'button', cls: 'button', on: { click: () => pick(k) } }, words)), press = v => Object.keys(SAME).forEach((k, j) => { three[j].classList.toggle('chosen', k === v); three[j].setAttribute('aria-pressed', String(k === v)); });
  const pick = value => { answer(q.about, fact, value, why.value.trim(), 'quick'); press(value); if (value === 'right') return go(); more.dataset.value = value; more.hidden = false; why.focus(); };
  press(mine[0]);
  return [make('h1', { 'data-title': `Quick check, question ${n}` }, 'Do these two match?'), make('p', { cls: 'soft' }, `Question ${(n - 1) % ROUND + 1} of ${Math.min(ROUND, D.quick.length - ROUND * Math.floor((n - 1) / ROUND))}.${n % ROUND === 1 ? ' You don’t need to know what the medical words mean.' : ''}`), !keeps() && make('p', { cls: 'note' }, KEPT_HERE()),
    make('div', { cls: 'match' }, make('section', {}, make('h2', {}, 'Our data says'), make('p', { cls: 'says' }, q.says), q.hint && make('p', { cls: 'soft' }, q.hint)),
      make('section', {}, make('h2', {}, 'The paper says'), prose ? make('blockquote', {}, marked(tidy(q.shown[0][1]), q.mark)) : [pairs(first), rest.length > 0 && make('details', {}, make('summary', {}, 'The rest of this row'), pairs(rest))],
        make('p', { cls: 'soft small' }, q.who && q.who + ' ', make('a', { href: q.link, target: '_blank', rel: 'noopener' }, 'See it in the paper'), ` (${q.place}).`))),
    make('div', { cls: 'picks big', role: 'group', 'aria-label': 'Do these two match?' }, three), more,
    make('p', { cls: 'soft small' }, n > 1 && [link(quickAt(n - 1), 'Back'), ' · '], link('#/check?done=' + (n - 1), 'Stop here'))];
}

let progress = () => {};
function checkPage(_, asked) {
  const quick = Number(asked.get('quick')), name = listNamed(asked.get('list')); shownAgain = quick ? () => {} : () => { if (document.hidden && location.hash.startsWith('#/check')) render(); };   // the counts on a page without questions follow another tab
  if (name) return listPage(name, asked.get('only') === 'judged');
  if (D.quick[quick - 1]) return quickPage(quick);
  if (asked.has('done')) return [make('h1', {}, quickNext() ? 'Thank you' : 'That was the last one. Thank you'), result() || make('p', {}, 'You have not answered anything yet.'), quickNext() > 0 && make('div', { cls: 'actions' }, make('a', { cls: 'button main', href: quickAt(quickNext()) }, quickDone() ? 'Go on with the quick check' : 'Start the quick check')), make('p', {}, link('#/check', 'About checking'))];
  const one = asked.get('card'), from = asked.get('paper');
  if (one && !cardOf(one)) return [make('h1', {}, 'No such card'), make('p', {}, `There is no card ${one}. The record may have been removed or renumbered. `, link('#/check', 'About checking'), '.')];
  const papers = byPaper(), list = one ? [one] : from ? papers.get(from) || [] : D.cards;
  const at_ = k => '#/check?' + new URLSearchParams(from ? { paper: from, n: k } : { n: k }), done = id => { const facts = chosen(id, cardOf(id).facts), mine = answers()[id] || {}; return facts.every(f => mine[f.words]); };
  const n = one ? 1 : Number(asked.get('n')) || 0, id = list[n - 1], card = id && cardOf(id);
  if (!card) {
    const next = 1 + list.findIndex(x => !done(x)), named = ([x, ids]) => { const s = D.papers[x] || cardOf(ids[0]).source; return [x, `${s.name}: ${s.title.length > 80 ? s.title.slice(0, 78) + '…' : s.title}`]; };
    const pick = make('select', { on: { change: e => { if (e.target.value) location.hash = '#/check?' + new URLSearchParams({ paper: e.target.value, n: 1 }); } } }, make('option', { value: '' }, 'Choose a paper'), [...papers].map(named).sort((a, b) => a[1].localeCompare(b[1])).map(([x, words]) => make('option', { value: x }, words)));
    return [make('h1', {}, 'Check it yourself'),
      make('p', { cls: 'lead' }, 'An AI read these papers. Only a person can say how often it copied something wrong.'), make('p', {}, D.human.says),
      make('h2', {}, 'The quick check, for anyone'), make('p', {}, `You see one sentence from our data and, beside it, the words of the paper. You only say whether the two match. You don’t need to know what the medical words mean, and “I can’t tell” is a good answer too. ${ROUND} questions make a round.`),
      make('div', { cls: 'actions' }, make('a', { cls: 'button main', href: quickAt(quickNext() || 1) }, quickDone() ? 'Go on with the quick check' : 'Start the quick check')),
      ...Object.keys(D.lists).flatMap(name => { const all = linesOf(name).flatMap(p => p.lines), mine = all.filter(l => saidOf(l)[0]).length; return [make('h2', {}, `Every case with ${name}, for someone who knows CMT`),
        make('p', {}, `One list has what our main table holds on the ${D.lists[name].length} published reports of people with ${name}: ${all.length} lines, beside the words of the papers. It is made for one sitting, a button marks everything on a person as right, and it prints. ${WHY_FIRST[name]}`),
        make('div', { cls: 'actions' }, make('a', { cls: 'button', href: listAt(name) }, mine ? `Go on with the ${name} list` : `Open the ${name} list`), mine > 0 && make('span', { cls: 'soft' }, `${mine} of ${all.length} lines done`))]; }),
      make('h2', {}, 'Whole cards, for people who know the field'), make('p', {}, 'Each card is about one person, one group of patients, one laboratory study or one family tree. You open the paper from the card, compare every sentence, and choose Right, Wrong or Can’t tell. Most links jump to the right words and highlight them. If nothing is highlighted, look for the table or section that is named beside the button.'),
      make('p', {}, `There are ${list.length} cards, in a random order that nobody chose. So even the first ten say something about all of them.`),
      make('div', { cls: 'actions' }, make('a', { cls: 'button', href: at_(next || 1) }, everyAnswer().some(x => !['quick', 'list'].includes(x.order)) ? 'Go on with the next card' : 'Start with the first card')),
      make('p', { cls: 'soft' }, KEPT_HERE()),
      result(),
      make('h2', {}, 'Did you write one of these papers, or do you know one well?'), make('p', {}, 'Then you can check just that one, and your answers are worth the most.'), make('div', { cls: 'tools choose' }, make('label', {}, `One of ${papers.size} papers`, pick))];
  }
  const facts = one ? card.facts : chosen(id, card.facts), [place, to] = card.at[0] || [], state = make('p', { cls: 'soft', role: 'status' }), send = make('section', { cls: 'send', hidden: true }), mine = card.at.map(x => x[1]);
  progress = () => {
    const left = facts.filter(f => !(answers()[id] || {})[f.words]).length;
    state.textContent = left ? `${many(left, 'sentence')} left on this card.` : 'That was the last sentence on this card. Thank you.'; send.hidden = left === facts.length;
    if (!send.hidden && !send.firstChild) send.append(make('h2', {}, 'Send your answers'), make('p', {}, 'They are in this browser only, and nobody sees them until you send them. You can do that at any time, also when the card is not finished. One wrong value is worth sending.'), sending(), make('p', { cls: 'soft small' }, 'What you send through GitHub is public.'));
  };
  progress();
  const lost = make('p', { cls: 'note', role: 'status' }); drawnAgain = []; shownAgain = () => { lost.hidden = keeps(); lost.textContent = keeps() ? '' : KEPT_HERE(); drawnAgain.forEach(f => f()); progress(); }; shownAgain();
  const asks = [lost, make('h2', { cls: 'asks' }, 'Does the paper say this?'), card.show && make('p', { cls: 'soft small' }, HOW_TO_READ()), SHORTHAND(), facts.map((f, k) => question(id, f, k, mine, !one && !from)), state, send];
  const page = [make('div', { cls: 'name person', 'data-title': `Check: ${card.title}` }, make('div', {}, make('h1', {}, card.title), card.about && make('p', {}, card.about), make('p', { cls: 'soft small' }, one ? 'All that is recorded here' : `Card ${n} of ${list.length}`, ', ', link(card.more.length > 1 ? at(...card.more) : '#/' + card.more[0], card.more.length > 1 ? 'see the full record' : 'see the table it is from'))),
      make('div', { cls: 'next' }, !one && n > 1 && make('a', { cls: 'button', href: at_(n - 1) }, '‹ Previous'), !one && n < list.length && make('a', { cls: 'button', href: at_(n + 1) }, 'Next ›'))),
    make('div', { cls: 'actions' }, make('a', { cls: 'button main', href: to || card.source.url, target: '_blank', rel: 'noopener' }, card.open), make('span', { cls: 'soft' }, `${card.source.name}${place ? `, ${place}` : ''}. It opens in a new tab.`)),
    /supplementary file/.test(place) && make('p', { cls: 'note' }, 'These words are in a separate file. The button opens the part of the paper that lists its files. Open that file, and search it for the words below.'),
    card.show && /\.s\d+$/.test(to) && make('p', { cls: 'note' }, 'This picture is in a separate file. The button opens the part of the paper that lists its files. Open that file, and look for the family trees.'),
    card.quote && make('blockquote', {}, tidy(card.quote)), ...checkedAlready(id), card.show ? make('div', { cls: 'beside' }, card.show(), make('div', {}, asks)) : asks,
    make('div', { cls: 'actions' }, !one && n < list.length && make('a', { cls: 'button main', href: at_(n + 1) }, 'Next card'), link('#/check', one ? 'About checking' : 'Stop and see your answers'))];
  return page;
}
