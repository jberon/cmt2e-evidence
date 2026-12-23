/* Checking the dataset against the papers, one card at a time. A card is a person, a group of people who were tested, or a laboratory study,
   and its facts are sentences that are right or wrong. make_page.py puts the cards in a random order that nobody chose, so the first cards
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
  add('family', { yes: 'The change is new in this person: the parents do not have it.', assumed: 'The paper takes the change to be new in this person, without a test of both parents.' }[kin.de_novo], kin.de_novo_place && [kin.de_novo_place]);
  add('family', { yes: 'The change goes with the disease in the family.', 'affected relatives carry it': 'Affected relatives carry the change too.', no: 'The change does not go with the disease in the family.' }[kin.segregation], kin.segregation_place && [kin.segregation_place]);
  for (const x of each(r.features)) add('sign', `Found: ${x}.`);
  add('sign', r.hearing_loss && `Hearing: ${r.hearing_loss}.`);
  for (const x of each(r.cns_involvement)) add('sign', `Brain and spinal cord: ${x}.`);
  for (const [what, words, , , k] of D.walking[p.id] || []) add('walking or score', `${what}: ${words}.`, from('walking', k));
  for (const [scale, value, visit, k] of D.scores[p.id] || []) add('walking or score', `Score on the ${scale}${visit ? ` (${visit})` : ''}: ${value}.`, from('scores', k));
  for (const [, age, nerve, side, measure, site, segment, value, unit, k] of D.nerves[p.id] || []) {
    const what = { 'motor nerve conduction velocity': 'motor speed (MNCV)', 'sensory nerve conduction velocity': 'sensory speed (SNCV)', CMAP: 'motor response (CMAP)', SNAP: 'sensory response (SNAP)' }[measure] || measure.replace(/^other[:,] /, '');
    add('nerve test', `${cap([side, nerve].filter(Boolean).join(' '))} nerve, ${what}${[site, segment].filter(Boolean).map(x => ', ' + x).join('')}${age ? `, at age ${age}` : ''}: ${SILENT.test(value) ? 'no response' : value + (unit && num(value) !== null ? ' ' + unit : '')}.`, from('nerves', k));
  }
  for (const [limb, part, side, grade, , , k] of D.strength[p.id] || []) add('muscle strength', `Strength of the ${limb}, ${part}${side ? `, ${side}` : ''}: ${grade}.`, from('strength', k));
  for (const [site, tissue, , found, , k] of D.biopsies[p.id] || []) add('biopsy or blood', `Biopsy, ${[site, tissue].filter(Boolean).join(' ')}: ${found}.`, from('biopsies', k));
  for (const [test, value, unit, , raised, k] of D.blood[p.id] || []) add('biopsy or blood', `Blood, ${test}: ${[value, unit].filter(Boolean).join(' ') || (raised === 'yes' ? 'raised' : 'normal')}.`, from('blood', k));
  const seen = r.age_at_last_followup_years || r.deceased_age || ['nerves', 'scores', 'walking', 'strength', 'biopsies', 'blood', 'images'].some(t => (D[t] || {})[p.id]); // an age may stand beside any of these
  const silent = [!a.sex && 'this person’s sex', !began(p) && 'the age when the disease began', !r.age_at_exam_years && !seen && 'the age when examined', !D.nerves[p.id] && 'numbers from nerve tests', !D.walking[p.id] && !r.ambulation && 'any word on walking', !r.hearing_loss && 'any word on hearing'].filter(Boolean);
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
  add(m.intervention_tested === 'none' ? 'Nothing was tested to undo the effect of the change.' : `What was tested to undo the effect of the change: ${m.intervention_tested}.`);
  return { title: `A laboratory study: ${m.first_author} ${m.year}`, about: m.evidence_source === 'abstract' ? 'Only the free abstract was read.' : '', open: m.evidence_source === 'abstract' ? 'Open the abstract' : 'Open the paper', source: { name: `${m.first_author} ${m.year}`, title: m.title, url: m.url }, quote: m.quote, at: [m.place], facts, more: ['models'] };
}

/* The papers that have cards, each with its cards in the random order. */
function byPaper() {
  const of = new Map([...D.people.map(p => [p.id, p.paper]), ...D.groups.map(g => [g.cohort_id, g.source_id])]), listed = new Map(Object.entries(D.papers).map(([id, x]) => [x.pmid, id]));
  for (const m of D.models) of.set(m.study_row_id, listed.get(m.pmid) || m.pmid);
  return group(D.cards, id => of.get(id));
}

function cardOf(id) {
  const p = D.people.find(x => x.id === id), g = D.groups.find(x => x.cohort_id === id), m = D.models.find(x => x.study_row_id === id);
  return p ? personCard(p) : g ? groupCard(g) : m ? studyCard(m) : null;
}

/* The facts to show: all of them, or the first two, the last one and a random choice of the rest. */
function chosen(id, facts) {
  if (facts.length <= SHOWN) return facts;
  const ends = [facts[0], facts[1], facts.at(-1)], some = facts.slice(2, -1).sort((x, y) => mix(id + x.words) - mix(id + y.words)).slice(0, SHOWN - ends.length);
  return facts.filter(f => ends.includes(f) || some.includes(f));
}

// ---- the answers, kept in this browser as { card: { fact: [answer, note, kind, whether the card came at random or was picked] } }
const ANSWERS = { right: 'Right', wrong: 'Wrong', unsure: 'Can’t tell' };
let given = null, keeps = true;
function answers() {
  if (!given) try { given = JSON.parse(localStorage.getItem('cmt2e-check')) || {}; } catch { given = {}; keeps = false; }
  return given;
}
function answer(card, fact, value, note, random) {
  const all = answers(); (all[card] = all[card] || {})[fact.words] = [value, note, fact.kind, random ? 'random' : 'picked'];
  try { localStorage.setItem('cmt2e-check', JSON.stringify(all)); } catch { keeps = false; }
}
const everyAnswer = () => Object.entries(answers()).flatMap(([card, facts]) => Object.entries(facts).map(([fact, [value, note, kind, order]]) => ({ card, fact, value, note, kind, order })));
const tally = list => Object.fromEntries(Object.keys(ANSWERS).map(k => [k, list.filter(x => x.value === k).length]));

/* The share of mistakes that fits what was seen, from lowest to highest (Wilson, 95%). */
function likely(wrong, n) {
  const z = 1.96, mid = (wrong + z * z / 2) / (n + z * z), half = z * Math.sqrt(wrong * (n - wrong) / n + z * z / 4) / (n + z * z);
  return [Math.max(0, mid - half), mid + half].map(x => 100 * x < 10 ? (100 * x).toFixed(1).replace(/\.0$/, '') : Math.round(100 * x));
}

function result() {
  const all = everyAnswer(), n = tally(all), blind = tally(all.filter(x => x.order === 'random')), sure = blind.right + blind.wrong, cards = uniq(all.map(x => x.card)).length;
  if (!all.length) return null;
  const text = () => [`CMT2E evidence ${D.version}, checked against the papers on ${new Date().toISOString().slice(0, 10)}`, `${n.right} right, ${n.wrong} wrong, ${n.unsure} can’t tell, on ${many(cards, 'card')}`, '', 'card,order,kind,fact,answer,note',
    ...all.map(x => [x.card, x.order, x.kind, x.fact, x.value, x.note].map(v => `"${(v || '').replace(/"/g, '""')}"`).join(','))].join('\n');
  const [low, high] = sure ? likely(blind.wrong, sure) : [];
  const told = all.filter(x => x.value !== 'right').map(x => `- ${x.card}: ${x.fact} ${ANSWERS[x.value]}.${x.note ? ` ${x.note}` : ''}`).join('\n').slice(0, 4500);
  const issue = `${D.repo}/issues/new?title=${encodeURIComponent(`Checked ${many(cards, 'card')}: ${n.right} right, ${n.wrong} wrong`)}&body=${encodeURIComponent(`Version ${D.version}\n\n${told}\n\nAll my answers (use the button “Copy my answers”, then paste them here):\n\n`)}`;
  return [make('h2', {}, 'Your answers so far'), make('p', {}, `You have checked ${many(all.length, 'fact')} on ${many(cards, 'card')}: ${n.right} right, ${n.wrong} wrong, and ${n.unsure} where you could not tell. `,
      sure >= 10 && `The cards that came in random order fit a share of mistakes between ${low}% and ${high}% in everything here. More answers make that range narrower.`),
    make('div', { cls: 'actions' }, copyButton('Copy my answers', text), make('button', { type: 'button', on: { click: () => save('cmt2e-my-answers.csv', [['card', 'order', 'kind', 'fact', 'answer', 'note'], ...everyAnswer().map(x => [x.card, x.order, x.kind, x.fact, x.value, x.note])]) } }, 'Download them (CSV)'),
      make('a', { cls: 'button', href: issue, target: '_blank', rel: 'noopener', title: 'Opens a form on GitHub, where a free account is needed. What you send there is public.' }, 'Send them through GitHub')),
    make('p', { cls: 'soft small' }, keeps ? 'Your answers are kept in this browser only. Nobody sees them until you send them, and what you send through GitHub is public.' : 'This browser does not keep your answers. Copy or download them before you close the page.')];
}

/* One fact with its three answers. */
function question(id, fact, n, main_, random) {
  const [value = '', note = ''] = (answers()[id] || {})[fact.words] || [], elsewhere = (fact.at || []).filter(([, to]) => !main_.includes(to));
  const why = make('input', { type: 'text', value: note, 'aria-label': 'What does the paper say?', placeholder: 'What does the paper say? (if you like)', hidden: !value || value === 'right', maxlength: 400, on: { input: e => answer(id, fact, choice(), e.target.value.trim(), random) } });
  const buttons = Object.entries(ANSWERS).map(([k, words]) => make('label', { cls: 'pick ' + k }, make('input', { type: 'radio', name: 'fact' + n, value: k, checked: value === k, on: { change: () => { why.hidden = k === 'right'; answer(id, fact, k, why.value.trim(), random); progress(); } } }), words));
  const choice = () => buttons.map(b => b.firstChild).find(b => b.checked)?.value || '';
  return make('fieldset', { cls: 'fact' }, make('legend', {}, fact.words), elsewhere.length > 0 && make('p', { cls: 'soft small' }, 'See ', elsewhere.map(([place, to], j) => [j ? ', ' : '', make('a', { href: to, target: '_blank', rel: 'noopener' }, place)])), make('div', { cls: 'picks' }, buttons), why);
}

const SHORTHAND = () => make('details', { cls: 'shorthand' }, make('summary', {}, 'Shorthand that papers use'), make('dl', { cls: 'said' }, [
  ['F, M', 'female, male'], ['Het, Hom', 'heterozygous (one copy of the gene is changed), homozygous (both are)'], ['AD, AR', 'autosomal dominant, autosomal recessive: how it is inherited'], ['+, −, ND, NA', 'found, not found, not done, not available. Look for a note under the table'],
  ['MNCV, SNCV', 'how fast a motor or a sensory nerve conducts, in metres per second'], ['CMAP, SNAP', 'how strong the response of a muscle or a sensory nerve is'], ['DTR, LE, UE', 'tendon reflexes, legs, arms'], ['CMTNS, FDS', 'the CMT neuropathy score and the functional disability scale. Higher is worse'],
  ['A gene change', 'E396K, Glu396Lys and p.Glu396Lys are the same. Ala is A, Arg R, Asn N, Asp D, Cys C, Gln Q, Glu E, Gly G, His H, Ile I, Leu L, Lys K, Met M, Phe F, Pro P, Ser S, Thr T, Trp W, Tyr Y, Val V, and a stop is *, X or Ter'],
].flatMap(([k, v]) => [make('dt', {}, k), make('dd', {}, v)])));

let progress = () => {};
function checkPage(_, asked) {
  const one = asked.get('card'), from = asked.get('paper');
  const papers = byPaper(), list = one ? [one] : from ? papers.get(from) || [] : D.cards;
  const at_ = k => '#/check?' + new URLSearchParams(from ? { paper: from, n: k } : { n: k }), done = id => { const facts = chosen(id, cardOf(id).facts), mine = answers()[id] || {}; return facts.every(f => mine[f.words]); };
  const n = one ? 1 : Number(asked.get('n')) || 0, id = list[n - 1], card = id && cardOf(id);
  if (!card) {
    const next = 1 + list.findIndex(x => !done(x)), named = ([x, ids]) => { const s = D.papers[x] || cardOf(ids[0]).source; return [x, `${s.name}: ${s.title.length > 80 ? s.title.slice(0, 78) + '…' : s.title}`]; };
    const pick = make('select', { on: { change: e => { if (e.target.value) location.hash = '#/check?' + new URLSearchParams({ paper: e.target.value, n: 1 }); } } }, make('option', { value: '' }, 'Choose a paper'), [...papers].map(named).sort((a, b) => a[1].localeCompare(b[1])).map(([x, words]) => make('option', { value: x }, words)));
    return [make('h1', {}, 'Check it yourself'),
      make('p', { cls: 'lead' }, 'An AI read these papers. Only a person who opens them can say how often it was wrong. You need no medical knowledge: you compare a short sentence here with the words in the paper.'),
      make('ol', {}, make('li', {}, 'Each card is about one person, one group of patients or one laboratory study. Open the paper from the card. Most links jump to the right words and highlight them. If nothing is highlighted, look for the table or section that is named under the button.'), make('li', {}, 'For each sentence, choose Right, Wrong or Can’t tell. Can’t tell is a useful answer too.'), make('li', {}, 'Stop whenever you like. Your answers stay in this browser until you copy or send them.')),
      make('p', {}, `There are ${list.length} cards, in a random order that nobody chose. So even the first ten say something about all of them.`),
      make('div', { cls: 'actions' }, make('a', { cls: 'button main', href: at_(next || 1) }, everyAnswer().length ? 'Go on with the next card' : 'Start with the first card')),
      result(),
      make('h2', {}, 'Did you write one of these papers, or do you know one well?'), make('p', {}, 'Then you can check just that one, and your answers are worth the most.'), make('div', { cls: 'tools choose' }, make('label', {}, `One of ${papers.size} papers`, pick))];
  }
  const facts = one ? card.facts : chosen(id, card.facts), [place, to] = card.at[0] || [], state = make('p', { cls: 'soft', role: 'status' }), mine = card.at.map(x => x[1]);
  progress = () => { const left = facts.filter(f => !(answers()[id] || {})[f.words]).length; state.textContent = left ? `${many(left, 'sentence')} left on this card` : 'This card is done. Thank you.'; };
  progress();
  const page = [make('div', { cls: 'name person', 'data-title': `Check: ${card.title}` }, make('div', {}, make('h1', {}, card.title), card.about && make('p', {}, card.about), make('p', { cls: 'soft small' }, one ? 'All that is recorded here' : `Card ${n} of ${list.length}`, ', ', link(card.more.length > 1 ? at(...card.more) : '#/' + card.more[0], card.more.length > 1 ? 'see the full record' : 'see the table it is from'))),
      make('div', { cls: 'next' }, !one && n > 1 && make('a', { cls: 'button', href: at_(n - 1) }, '‹ Previous'), !one && n < list.length && make('a', { cls: 'button', href: at_(n + 1) }, 'Next ›'))),
    make('div', { cls: 'actions' }, make('a', { cls: 'button main', href: to || card.source.url, target: '_blank', rel: 'noopener' }, card.open), make('span', { cls: 'soft' }, `${card.source.name}${place ? `, ${place}` : ''}. It opens in a new tab.`)),
    /supplementary file/.test(place) && make('p', { cls: 'note' }, 'These words are in a separate file. The button opens the part of the paper that lists its files. Open that file, and search it for the words below.'),
    card.quote && make('blockquote', {}, tidy(card.quote)),
    make('h2', { cls: 'asks' }, 'Does the paper say this?'), SHORTHAND(), facts.map((f, k) => question(id, f, k, mine, !one && !from)), state,
    make('div', { cls: 'actions' }, !one && n < list.length && make('a', { cls: 'button main', href: at_(n + 1) }, 'Next card'), link('#/check', one ? 'About checking' : 'Stop and see your answers'))];
  return page;
}
