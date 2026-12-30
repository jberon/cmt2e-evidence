'use strict';
/* The web page of the CMT2E evidence dataset. The data sits in the page itself (#data); nothing is fetched. Visits are counted in count.js.
   Addresses: #/change/N98S, #/person/PMC5580821-2, #/people?sign=Tremor, #/changes, #/measures, #/measures?at=walking, #/search?q=... */

const D = JSON.parse(document.getElementById('data').textContent);
const main = document.getElementById('main'), tip = document.getElementById('tip');
const CHANGES = Object.values(D.changes).sort((a, b) => a.codon - b.codon || a.name.localeCompare(b.name));
const COUNTED = D.people.filter(p => p.counted), BY_ID = new Map(D.people.map(p => [p.id, p])), PERSON = id => BY_ID.get(id);
const SEEN = CHANGES.filter(c => c.dna.some(d => d.people));

// ------------------------------------------------------------------ small tools
function make(tag, props = {}, ...children) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(props)) {
    if (v === null || v === undefined || v === false) continue;
    if (k === 'on') Object.entries(v).forEach(([name, f]) => el.addEventListener(name, f));
    else el.setAttribute(k === 'cls' ? 'class' : k, v === true ? '' : v);
  }
  el.append(...children.flat(9).filter(c => c !== null && c !== undefined && c !== false && c !== ''));
  return el;
}
const link = (to, ...words) => make('a', { href: to }, ...words);
const at = (page, id) => `#/${page}/${encodeURIComponent(id).replace(/\*/g, '%2A')}`;
const onSite = part => location.href.replace(/[?#].*/, '') + part;   // a link to a part of the page, to copy. What stands before the #, such as ?count=off, is one visitor's own choice
const many = (n, one, more) => `${n.toLocaleString('en')} ${n === 1 ? one : more || one + 's'}`;
const sum = (list, f) => list.reduce((n, x) => n + f(x), 0);
const cap = s => s.charAt(0).toUpperCase() + s.slice(1);
const num = x => /^-?\d+(\.\d+)?$/.test(x ?? '') ? Number(x) : null;
const uniq = list => [...new Set(list)];
const paper = id => D.papers[id] || { name: id, url: '' };
const narrow = () => matchMedia('(max-width: 760px)').matches;
const cite = id => paper(id).url ? link(paper(id).url, paper(id).name) : paper(id).name;
const say = words => { document.getElementById('said').textContent = words; };
const tidy = quote => quote.replace(/\s+;\s+/g, '; ').replace(/[\s;|]+$/, ''); // table cells are joined with " ; " in the data
// A place in a paper, as a link. Most of them open the paper at the quoted words, which the browser then highlights.
const there = ([place, to]) => link(to, place);
/* A part of a person's record. Where all of it is from one place in the paper, that stands below it. Where it is from several, each value is a link to its own. */
const spots = (id, part) => ((D.where[id] || {})[part] || []).map(([place, to]) => [place, /^https?:/.test(to) ? to : (paper(id.replace(/-\d+$/, '')).url || '') + to]);
const inPaper = (id, part) => { const all = spots(id, part); return all.length > 0 && make('p', { cls: 'soft small' }, all.length > 1 ? 'Each value is a link to its own words in the paper.' : ['In the paper: ', there(all[0])]); };
const sourced = (id, part, k, value) => { const all = spots(id, part); return all.length > 1 ? make('a', { cls: 'sourced', href: all[k][1], title: `In the paper: ${all[k][0]}` }, value) : value; };
const inQuotes = (quote, place) => make('div', { cls: 'quote' }, `“${tidy(quote)}”`, place && [' ', there(place)]);

function group(list, key) {
  const out = new Map();
  for (const x of list) { const k = key(x); out.has(k) ? out.get(k).push(x) : out.set(k, [x]); }
  return out;
}

function save(name, rows) {
  const cell = x => '"' + String(x ?? '').replace(/"/g, '""') + '"';
  const file = new Blob(['\ufeff' + rows.map(r => r.map(cell).join(',')).join('\r\n') + '\r\n'], { type: 'text/csv;charset=utf-8' });
  const a = make('a', { href: URL.createObjectURL(file), download: name });
  document.body.append(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(a.href), 5000);
}

function copyButton(label, text) {
  const byHand = make('label', { cls: 'by-hand', hidden: true }, 'This browser does not let the button copy. Select these words and copy them:', make('textarea', { rows: 5, readonly: true, on: { focus: () => { box.value = text(); box.select(); } } })), box = byHand.lastChild;
  const b = make('button', { type: 'button', on: { click: async () => {
    try { await navigator.clipboard.writeText(text()); b.textContent = 'Copied'; say('Copied'); byHand.hidden = true; setTimeout(() => { b.textContent = label; }, 1800); }
    catch { (b.closest('.actions') || b).after(byHand); byHand.hidden = false; box.blur(); box.focus(); } // it takes the words when it is clicked, so they are never older than the answers
  } } }, label);
  return b;
}

// ------------------------------------------------------------------ names: the same change is written in many ways
const LETTER = { ala: 'a', arg: 'r', asn: 'n', asp: 'd', cys: 'c', gln: 'q', glu: 'e', gly: 'g', his: 'h', ile: 'i', leu: 'l', lys: 'k', met: 'm', phe: 'f', pro: 'p', ser: 's', thr: 't', trp: 'w', tyr: 'y', val: 'v' };
const LONG = Object.fromEntries(Object.entries(LETTER).map(([k, v]) => [v.toUpperCase(), cap(k)]));
const CODON = {};
[...'TCAG'].forEach((a, i) => [...'TCAG'].forEach((b, j) => [...'TCAG'].forEach((c, k) => { CODON[a + b + c] = 'FFLLSSSSYY**CC*WLLLLPPPPHHQQRRRRIIIMTTTTNNKKSSRRVVVVAAAADDEEGGGG'[16 * i + 4 * j + k]; })));
const residue = n => CODON[D.cds.slice(3 * n - 3, 3 * n)];

function norm(s) {
  return s.toLowerCase().normalize('NFKD').replace(/[\u0300-\u036f]/g, '').replace(/[\u2010-\u2015\u2212]/g, '-').replace(/→|->|&gt;/g, '>').replace(/ı/g, 'i').replace(/ø/g, 'o')
    .replace(/\s+/g, '').replace(/^[.,;:]+/, '').replace(/^nefl[:,_]?/, '').replace(/^(nm_006158|np_006149|enst\d+)(\.\d+)?(\(nefl\))?:?/, '').replace(/[()[\]]/g, '').replace(/^[pc]\./, '')
    .replace(/(\d)(ter|stop|x)$/, '$1*').replace(/fs(ter|x)/, 'fs*').replace(/^vcv0+/, 'vcv').replace(/[.,;:]+$/, '');
}

const INDEX = [];
const enter = (kind, label, detail, go, keys, weight = 0) => INDEX.push({ kind, label, detail, go, keys: uniq(keys.map(norm)).filter(Boolean), weight });
const listOf = f => { const c = new Map(); for (const p of COUNTED) for (const x of uniq(f(p))) c.set(x, (c.get(x) || 0) + 1); return [...c].sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0])); };
const OTHER_NAMES = { 'Türkiye': ['Turkey'], 'Czech Republic': ['Czechia'], 'United Kingdom': ['UK', 'Britain', 'England'], 'United States': ['USA', 'US', 'America'], 'South Korea': ['Korea'], Netherlands: ['Holland', 'Dutch'] };
const COUNTRIES = listOf(p => (p.analysis.country || '').split('; ').filter(x => x && !/^\d|several/.test(x)));
const GROUPED = Object.fromEntries(D.mainSigns);
const hasSign = (p, sign) => GROUPED[sign] ? p.analysis[sign] === 'yes' : (D.signs[p.id] || []).some(s => s[1] === sign && s[2] === 'present');
const SIGNS = listOf(p => (D.signs[p.id] || []).filter(s => s[2] === 'present').map(s => s[1]));
for (const c of CHANGES) {
  const n = sum(c.dna, d => d.people), dna = c.dna.map(d => d.dna).filter(Boolean).join(', ');
  enter('Change', c.name, `${dna && dna !== c.name ? dna + ', ' : ''}${n ? many(n, 'person', 'people') + ' here' : c.dna.some(d => d.why === 'named in a paper') ? 'named in papers, nobody described here' : 'only in ClinVar'}`, at('change', c.name), c.find, 200 + n);
}
for (const p of D.people) enter('Person', p.id, `${p.change}, ${paper(p.paper).name}`, at('person', p.id), [p.id], 5);
for (const [id, s] of Object.entries(D.papers)) enter('Paper', s.name, s.title, s.people ? `#/people?paper=${id}` : `#/papers?find=${encodeURIComponent(s.name)}`, [s.name, id, s.pmid || '', s.doi || '', s.title], s.people ? 20 + s.people : 1);
for (const [pmid, [m]] of group(D.models, m => m.pmid)) enter('Laboratory study', `${m.first_author} ${m.year}`, m.title, `#/models?find=${encodeURIComponent(`${m.first_author} ${m.year}`)}`, [`${m.first_author} ${m.year}`, pmid, m.title], 3);
for (const [name, n] of COUNTRIES) enter('Country', name, many(n, 'person', 'people'), `#/people?country=${encodeURIComponent(name)}`, [name, ...(OTHER_NAMES[name] || [])], 60 + n);
for (const [name, n] of Object.entries(D.tested)) enter('Patient group', name, many(n, 'group of patients', 'groups of patients'), `#/groups?find=${encodeURIComponent(name)}`, [name, ...(OTHER_NAMES[name] || [])], 50 + n);
const ALSO = { hearing_loss: ['deafness'], pes_cavus: ['pes cavus', 'high arched feet'], motor_delay: ['delayed walking', 'delayed milestones'], pyramidal_signs: ['spasticity', 'upper motor neuron signs'], loss_of_ambulation: ['wheelchair'], cognitive_or_learning_problem: ['intellectual disability', 'learning difficulty'], cerebellar_signs: ['cerebellar ataxia', 'cerebellum'], romberg_sign: ['Romberg sign'], vibration_sense_reduced: ['vibration sense', 'vibratory sensation'],
  foot_weakness: ['foot weakness', 'ankle weakness', 'foot drop', 'foot-drop', 'dropfoot', 'drop foot', 'distal weakness of the legs'], hand_weakness: ['hand weakness', 'wrist drop', 'grip strength', 'distal weakness of the arms'],
  sensory_loss: ['sensory loss', 'loss of sensation', 'sensory impairment', 'hypoesthesia', 'hypoaesthesia', 'hypesthesia'] };
const TERMS = { Paresthesia: ['paraesthesia', 'numbness', 'tingling', 'pins and needles'], 'Unsteady gait': ['unstable gait', 'balance difficulties', 'balance problems'] };   // other words for signs in standard terms
for (const [key, name] of D.mainSigns) { const n = COUNTED.filter(p => hasSign(p, key)).length; enter('Sign', name, `${many(n, 'person', 'people')}, however the paper words it`, `#/people?sign=${key}`, [name, key, ...(ALSO[key] || [])], 100 + n); }
const DISEASES = listOf(p => [p.analysis.disease].filter(Boolean));
for (const [name, n] of DISEASES) enter('Disease', name, `the closest standard name for ${many(n, 'person', 'people')}`, `#/people?disease=${encodeURIComponent(name)}`, [name, ...(/spastic/.test(name) ? ['HSP'] : [])], 60 + n);
for (const [name, n] of SIGNS) enter('Sign', name, `${many(n, 'person', 'people')} under this standard term (HPO)`, `#/people?sign=${encodeURIComponent(name)}`, [name, ...(TERMS[name] || [])], 40 + n);
/* The sign that some words name: a main sign, or one in standard terms. */
const signCalled = words => { const is = names => names.some(n => norm(n) === norm(words)); return D.mainSigns.find(([k, name]) => is([name, ...(ALSO[k] || [])])) || SIGNS.map(([name]) => [name, name]).find(([name]) => is([name, ...(TERMS[name] || [])])); };
/* [name, what it is, where it is, other words for it] */
const TOPICS = [
  ['Axonal', 'type of nerve disease', '#/people?type=axonal'], ['Demyelinating', 'type of nerve disease', '#/people?type=demyelinating'], ['Intermediate', 'type of nerve disease', '#/people?type=intermediate'],
  ['CMT2E and CMT1F', 'everyone here', '#/people', ['CMT1F', 'CMTDIG', 'dominant intermediate G']],
  ['Nerve tests', 'median, ulnar, peroneal and sural nerve, by gene change', '#/phenotypes', ['nerve conduction velocity', 'nerve conduction study', 'NCS', 'NCV', 'electrophysiology', 'CMAP', 'SNAP', 'compound muscle action potential', 'sensory nerve action potential', 'peroneal nerve', 'fibular nerve', 'sural nerve', 'ulnar nerve', 'median nerve']],
  ['People with nerve tests', 'one row each', '#/people?has=electrophysiology'],
  ['Age when it began', 'by gene change', '#/phenotypes', ['age at onset', 'age of onset', 'onset']],
  ['CMTNS', 'CMT neuropathy score', '#/people?has=scores', ['severity']], ['Scores', 'CMTNS, FDS, CMTPedS and others', '#/measures', ['FDS', 'functional disability scale', 'CMTPedS', 'ONLS', 'outcome measures', 'natural history', 'progression', 'follow-up']],
  ['Blood tests', 'neurofilament light and creatine kinase', '#/measures', ['neurofilament light in blood', 'NfL', 'serum', 'plasma', 'creatine kinase', 'CK', 'biomarker']],
  ['MRI of the legs', 'muscle fat and nerve size', '#/people?has=imaging', ['muscle MRI', 'fat fraction']], ['Scan of the brain', `what it showed, in ${many(COUNTED.filter(p => p.analysis.brain_mri && p.analysis.brain_mri !== 'not done').length, 'person', 'people')}`, '#/phenotypes', ['brain MRI', 'MRI of the brain', 'cerebellar atrophy', 'white matter']],
  ['Walking', 'aids, braces, wheelchair and first steps, by age', '#/measures?at=walking', ['gait', 'ambulation', 'ambulatory', 'wheelchair', 'braces', 'orthoses', 'orthotics', 'ankle foot orthosis', 'AFO', 'walking aid', 'cane', 'crutches', 'walker', 'foot surgery']], ['People with walking described', 'one row each', '#/people?has=walking'],
  ['Reflexes in the legs', 'knee and ankle: absent, reduced, normal or brisk', '#/phenotypes', ['tendon reflexes', 'knee jerk', 'ankle jerk', 'areflexia', 'hyperreflexia']],
  ['Muscle strength', 'MRC grades', '#/people?has=strength'], ['Biopsy', 'nerve and muscle', '#/people?has=biopsies', ['sural nerve biopsy', 'muscle biopsy', 'onion bulbs']],
  ['Pictures and videos', 'photographs, scans and tissue, and where to see them', '#/measures?at=pictures-and-videos', ['photograph', 'photo', 'image', 'video', 'X-ray', 'CT scan', 'histology', 'electron microscopy']],
  ['Laboratory studies', 'mice, patient cells and the altered protein', '#/models', ['mouse models', 'animal model', 'knock-in mouse', 'iPSC', 'stem cells', 'motor neurons', 'treatment', 'therapy', 'gene editing', 'CRISPR', 'antisense', 'gene therapy']],
  ['How common NEFL changes are', 'among people tested for CMT', '#/groups', ['prevalence', 'frequency', 'epidemiology', 'cohorts', 'yield']],
  ['How many people may have CMT2E', 'an estimate for any place', '#/how-many', ['how many people have CMT2E', 'prevalence', 'epidemiology', 'how common', 'how rare', 'rare disease', 'number of patients', 'recruitment', 'trial size', 'gnomAD', 'allele frequency']],
  ['Make your own chart', 'any two results, signs or groups, and how sure the difference is', '#/chart', ['graph', 'plot', 'figure', 'statistics', 'statistical test', 'p value', 'confidence interval', 'correlation', 'association', 'genotype-phenotype correlation', 'genotype phenotype', 'analysis', 'compare groups', 'men and women', 'sex differences', 'subgroup']],
  ['Compare two changes', 'side by side', '#/compare', ['comparison', 'versus', 'difference between two changes']],
  ['Family trees', 'who is affected and who carries the change', '#/trees', ['pedigree', 'family tree', 'segregation', 'cosegregation', 'PP1', 'penetrance', 'inheritance', 'relatives']],
  ['ClinVar', 'changes it leaves open', '#/curators', ['uncertain significance', 'VUS', 'variant classification', 'ACMG']],
  ['De novo', 'new in the family', '#/people?denovo=yes', ['new mutation', 'sporadic']], ['Recessive', 'both copies changed', '#/people?q=homozygous', ['homozygous', 'biallelic', 'both copies']],
  ['What is still missing', 'changes nobody has studied and measures nobody has taken', '#/gaps', ['gaps', 'research questions']], ['Writing up a new patient', 'what others need to know, and a form for it', '#/gaps?at=what-papers-leave-out-about-a-person', ['form', 'case report', 'template', 'minimum data set', 'common data elements']], ['Download', 'Excel, CSV and how to cite', '#/about', ['cite', 'citation', 'Excel', 'CSV', 'licence', 'license']],
  ['Check it yourself', 'compare the data with the words of the papers', '#/check', ['quick check', 'verify', 'validate', 'validation', 'accuracy', 'quality', 'review', 'expert review', 'how reliable']], ...Object.keys(D.lists).map(name => [`Check every case with ${name}`, 'line by line, beside the words of the papers', '#/check?list=' + name, ['expert review', 'checklist', 'verify', 'validate']]),
  ['Contribute', 'mistakes, missing papers, ideas and email', '#/contribute', ['mistake', 'error', 'correction', 'feature', 'request', 'suggest', 'missing paper', 'contact', 'email', 'feedback', 'help']],
];
for (const [name, words, go, more = []] of TOPICS) enter('Topic', name, words, go, [name, words, ...more], 30);

function rank(q) {
  if (!q) return [];
  const place = /^\d{1,3}$/.test(q) ? Number(q) : null;
  const scored = [];
  for (const e of INDEX) {
    let best = 0;
    for (const k of e.keys) {
      if (k === q) { best = 1000; break; }
      if (k.startsWith(q)) best = Math.max(best, 500 - Math.min(200, k.length - q.length));
      else if (q.length > 2 && k.includes(q)) best = Math.max(best, 120);
    }
    if (place && e.kind === 'Change' && D.changes[e.label].codon === place) best = 900;
    if (best) scored.push([best * 1000 + e.weight, e]);
  }
  return scored.sort((a, b) => b[0] - a[0] || a[1].label.localeCompare(b[1].label)).map(([score, e]) => ({ ...e, exact: score >= 1e6 }));
}
/* First the text as a whole. If that is no exact name, each change named in it, "NM_006158.5(NEFL):c.293A>G (p.Asn98Ser)" or "T88P Mul",
   and then whatever holds every word, in any order. */
function search(text) {
  const whole = rank(norm(text)), words = text.split(/[\s,;()]+/).filter(Boolean);
  if (words.length < 2 || whole.some(e => e.exact)) return whole;
  const parts = words.map(norm).filter(w => w.length > 1), found = new Map();
  for (const e of [...words.flatMap(w => rank(norm(w)).filter(e => e.exact && e.kind === 'Change')), ...whole, ...INDEX.filter(e => parts.length && parts.every(w => e.keys.some(k => k.includes(w)))).sort((a, b) => b.weight - a.weight)]) if (!found.has(e.kind + e.label)) found.set(e.kind + e.label, e);
  return [...found.values()];
}

/* The address of a hit. Someone who typed an older name of a change is told so on its page. */
const older = c => c.dna.flatMap(d => (d.also || '').split('; ')).filter(Boolean);
const goTo = (e, text) => e.kind === 'Change' && older(D.changes[e.label]).some(n => norm(n) === norm(text)) ? `${e.go}?as=${encodeURIComponent(text.trim())}` : e.go;

/* What to say about a change that is not in the dataset: whether the name fits the gene, and what lies nearest. */
function unknown(text) {
  const q = norm(text); let codon, note = '', same = null;
  const dna = q.match(/^(\d+)([acgt])>([acgt])$/), protein = q.match(/^([a-z]{3}|[a-z])(\d+)([a-z]{3}|[a-z]|\*|=|del|dup)?/);
  if (dna) {
    const n = Number(dna[1]), from = dna[2].toUpperCase(), to = dna[3].toUpperCase(); if (n < 1 || n > 1632) return null;
    codon = Math.ceil(n / 3);
    if (D.cds[n - 1] !== from) note = `Base ${n} of NM_006158.5 is ${D.cds[n - 1]}, not ${from}. The paper or report may count from a different place.`;
    else {
      const old = D.cds.slice(3 * codon - 3, 3 * codon), i = (n - 1) % 3, now = CODON[old.slice(0, i) + to + old.slice(i + 1)], name = residue(codon) === now ? null : `${residue(codon)}${codon}${now}`;
      note = name ? `On NM_006158.5 this DNA change gives ${name}.` : 'On NM_006158.5 this DNA change leaves the protein as it was.';
      if (name && D.changes[name]) same = D.changes[name];
    }
  } else if (protein && (protein[1].length === 1 || LETTER[protein[1]])) {
    codon = Number(protein[2]); const from = (LETTER[protein[1]] || protein[1]).toUpperCase(); if (codon < 1 || codon > 543 || !LONG[from]) return null;
    if (residue(codon) !== from) {
      const near = [codon - 1, codon + 1].filter(n => residue(n) === from);
      note = `Position ${codon} of the human protein is ${LONG[residue(codon)]} (${residue(codon)}), not ${LONG[from]} (${from}).` + (near.length ? ` ${LONG[from]} stands at ${near.join(' and at ')}: some older and animal papers count one higher or one lower.` : '');
      if (near.length) codon = near[0];
    }
  } else return null;
  const nearest = [...SEEN].sort((a, b) => Math.abs(a.codon - codon) - Math.abs(b.codon - codon)).slice(0, 5).sort((a, b) => a.codon - b.codon);
  return { codon, note, same, nearest };
}

function notFound(text) {
  const u = unknown(text);
  return make('div', {},
    make('p', {}, make('strong', {}, u && !u.same ? `Nobody with ${text.trim()} is described in the papers read here.` : u ? 'That exact DNA change is not here, but the same change of the protein is.' : `Nothing here matches “${text.trim()}”.`)),
    u && u.note && make('p', {}, u.note), u && u.same && make('p', {}, link(at('change', u.same.name), `See ${u.same.name}`)),
    u && make('p', {}, 'Nearest changes with people: ', u.nearest.flatMap((c, i) => [i ? ', ' : '', link(at('change', c.name), c.name)]), '.'),
    make('p', { cls: 'soft' }, u ? 'That is not proof that nobody has it. ' : 'You can search by change (N98S, c.293A>G, rs58982919), country, sign, author or PubMed number. ', link('#/papers', 'Some papers could not be used'), '.'));
}

function finder(form, big, text = '') {
  const id = big ? 'find-big' : 'find-top';
  const input = make('input', { type: 'search', id, autocomplete: 'off', spellcheck: 'false', role: 'combobox', 'aria-expanded': 'false', 'aria-controls': id + '-hits', 'aria-autocomplete': 'list', 'aria-label': big ? 'Look up a gene change, person, country, sign or paper' : 'Look up a change', placeholder: big ? 'Gene change, symptom, country' : 'Look up a change', value: text });
  const list = make('div', { cls: 'hits', role: 'listbox', id: id + '-hits', hidden: true });
  let hits = [], chosen = -1;
  const close = () => { list.hidden = true; input.setAttribute('aria-expanded', 'false'); input.removeAttribute('aria-activedescendant'); chosen = -1; };
  const choose = i => {
    chosen = i;
    [...list.children].forEach((li, j) => { li.setAttribute('aria-selected', j === i); if (j === i) { li.scrollIntoView({ block: 'nearest' }); input.setAttribute('aria-activedescendant', li.id); } });
  };
  const open = to => { close(); input.value = ''; input.blur(); if (to.startsWith('#')) location.hash = to; else window.open(to, '_blank', 'noopener'); };
  const show = () => {
    const text = input.value; if (!text.trim()) return close();
    hits = search(text).slice(0, 9);
    list.replaceChildren(...(hits.length ? hits.map((e, i) => make('div', { role: 'option', id: `${id}-${i}`, 'aria-selected': 'false', on: { mousedown: ev => { ev.preventDefault(); open(goTo(e, text)); } } }, make('b', {}, e.label), make('span', {}, `${e.kind === 'Change' ? '' : e.kind + ': '}${e.detail}`))) : [make('div', { cls: 'none', on: { mousedown: ev => { if (!ev.target.closest('a')) ev.preventDefault(); }, click: ev => { if (ev.target.closest('a')) { input.value = ''; close(); } } } }, notFound(text))]));
    list.setAttribute('role', hits.length ? 'listbox' : 'note'); list.hidden = false; input.setAttribute('aria-expanded', String(hits.length > 0)); chosen = -1;
    say(hits.length ? many(hits.length, 'suggestion') : 'Nothing matches');
  };
  input.addEventListener('input', show); input.addEventListener('focus', () => { if (input.value) show(); });
  input.addEventListener('blur', () => setTimeout(() => { if (!list.contains(document.activeElement)) close(); }, 120));
  input.addEventListener('keydown', e => {
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); if (hits.length && !list.hidden) choose((chosen + (e.key === 'ArrowDown' ? 1 : chosen < 0 ? 0 : -1) + hits.length) % hits.length); }
    else if (e.key === 'Escape') close();
  });
  form.addEventListener('submit', e => {
    e.preventDefault(); const text = input.value.trim(); if (!text) return;
    const all = search(text), first = chosen >= 0 ? hits[chosen] : all.length === 1 || (all[0] && all[0].exact && !(all[1] && all[1].exact)) ? all[0] : null;
    first ? open(goTo(first, text)) : open(`#/search?q=${encodeURIComponent(text)}`);
  });
  form.setAttribute('aria-label', big ? 'Look up anything here' : 'Look up a change, from any page'); form.replaceChildren(input, list);
  return form;
}

// ------------------------------------------------------------------ charts
function figure(name) {
  if (name === 'people-by-change' && narrow()) return dotList();
  const small = narrow() && document.getElementById(`figure-${name}-narrow`), drawing = (small || document.getElementById('figure-' + name)).content.cloneNode(true), svg = drawing.querySelector('svg');
  const [title, ...about] = svg.getAttribute('aria-label').split('. ');
  return make('figure', { cls: small ? 'chart upright' : 'chart' }, make('figcaption', {}, title, make('span', {}, about.join('. '))), make('div', { cls: 'scroll' }, alive(svg)),
    make('p', { cls: 'small' }, link(`${D.repo}/raw/main/summaries/figures/${name}.svg`, 'Download this chart (SVG)'), make('span', { cls: 'soft' }, ' Free to use with credit.')));
}

/* A family tree, drawn from the table and not copied from the paper. ring: the record of someone to point out. On a checking card its name is no link. */
const HOW_TO_READ = () => link('#/trees?at=how-to-read-the-drawings', 'How to read the drawings');
function pedigree(key, ring = '', card = false) {
  const t = D.trees[key], svg = alive(document.getElementById('figure-tree-' + key).content.querySelector('svg').cloneNode(true)), about = svg.getAttribute('aria-label').split('. ').slice(1).join('. ');
  const here = ring && svg.querySelector(`[data-of="${ring}"]`); if (here) here.classList.add('here');
  return make('figure', { cls: 'tree' }, make('figcaption', {}, card ? 'The same tree, drawn again here' : link(t.link, t.name), make('span', {}, about, here && ' The ring marks this person.')), make('div', { cls: 'scroll' }, svg),
    t.notes.length > 0 && make('ul', { cls: 'small' }, t.notes.map(([who, note]) => make('li', {}, `Number${who.includes(',') ? 's' : ''} ${who}: ${note}`))),
    make('details', { cls: 'small' }, make('summary', {}, 'Everyone in this tree, in words'), grid([['Number', r => r[0]], ['Who', r => r[1]], ['Parents', r => r[2]], ['Record', r => r[3] && link(at('person', r[3]), r[3])]], t.people, { bare: true })));
}

function alive(svg) {
  const links = svg.querySelectorAll('text[data-go]');
  for (const t of links) { t.setAttribute('tabindex', '0'); t.setAttribute('role', 'link'); }
  if (links.length) { svg.setAttribute('role', 'group'); for (const t of svg.querySelectorAll('text:not([data-go])')) t.setAttribute('aria-hidden', 'true'); }
  return svg;
}
const target = go => { const [page, ...rest] = go.split('/'); return rest.length ? at(page, rest.join('/')) : '#/' + ({ cohorts: 'groups' }[page] || page); };

function draw(width, height, label) {
  const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
  svg.setAttribute('viewBox', `0 0 ${width} ${height}`); svg.setAttribute('class', 'fig'); svg.setAttribute('role', 'img'); svg.setAttribute('aria-label', label);
  const add = (tag, a, text) => { const el = document.createElementNS('http://www.w3.org/2000/svg', tag); for (const [k, v] of Object.entries(a)) el.setAttribute(k, v); if (text !== undefined) el.textContent = text; svg.append(el); return el; };
  return { svg, add };
}

/* The protein from end to end, with a tick for each published change and a pointer at this one. */
function strand(change) {
  const small = narrow(), W = small ? 360 : 1190, { svg, add } = draw(W, 74, `${change.name} on the NEFL protein, position ${change.codon} of 543`), x = n => (n - .5) / 543 * W;
  for (const [name, a, b, fill] of [['Head', 1, 92, '#e3eaf0'], ['Rod', 93, 396, '#cdd8e2'], ['Tail', 397, 543, '#e3eaf0']]) {
    add('rect', { x: x(a - .5) + 1, y: 28, width: x(b + .5) - x(a - .5) - 2, height: 20, fill });
    add('text', { x: x(a - .5) + (small ? 1 : 6), y: 65 }, small ? name : `${name}, ${a} to ${b}`);
  }
  for (const c of CHANGES) if (c !== change) {
    const n = sum(c.dna, d => d.people);
    add('rect', { x: x(c.codon) - (small ? .8 : 1.5), y: n ? 26 : 32, width: small ? 1.6 : 3, height: n ? 24 : 12, fill: n ? '#2f74c8' : '#6d7b88', rx: small ? .8 : 1.5 });
    add('rect', { x: x(c.codon) - 4, y: 22, width: 8, height: 32, fill: 'transparent', 'data-go': 'change/' + c.name, 'data-tip': `${c.name}: ${n ? many(n, 'person', 'people') : 'nobody described here'}` });
  }
  const here = x(change.codon), side = here < 60 ? 'start' : here > W - 60 ? 'end' : 'middle';
  add('rect', { x: here - 3, y: 22, width: 6, height: 32, fill: '#0f3a73', rx: 2 });
  add('text', { x: Math.max(0, Math.min(W, here)), y: 14, 'text-anchor': side, class: 'ink', style: 'font-size:15px;font-weight:650' }, change.name);
  return [make('div', { cls: 'strand scroll' }, svg), make('p', { cls: 'soft small', style: 'margin-top:0' }, 'A blue mark is a change with people here. A grey one is only named in a paper or in ClinVar.')];
}

/* Everyone's values in grey, with the people who carry this change on top. Someone for whom `hollow` holds is a ring. */
function against(title, unit, note, low, high, step, value, mine, hollow = () => false) {
  const small = narrow(), W = small ? 358 : 560, X = v => 6 + (v - low) / (high - low) * (W - 12), radius = small ? 3 : 4, gap = small ? 6.6 : 8.6;
  const all = COUNTED.map(p => ({ p, v: value(p) })).filter(d => d.v && d.v[0] === d.v[1]).sort((a, b) => a.v[0] - b.v[0]), own = new Set(mine);
  const placed = [];
  for (const d of all) { const cx = X(d.v[0]); let level = 0; while (placed.some(o => o.level === level && cx - o.cx < gap)) level++; placed.push({ ...d, cx, level }); }
  const bars = mine.map(p => ({ p, v: value(p) })).filter(d => d.v && d.v[0] !== d.v[1]), dots = placed.filter(d => own.has(d.p)).length;
  if (!dots && !bars.length) return null;
  const tall = (Math.max(0, ...placed.map(d => d.level)) + 1) * gap, H = tall + 54 + bars.length * 9, base = tall + 4;
  const { svg, add } = draw(W, H, `${title}: ${dots + bars.length} with this change, among ${all.length} people`);
  for (let t = low; t <= high; t += step) { add('line', { x1: X(t), y1: 0, x2: X(t), y2: base + 4, class: 'rule' }); add('text', { x: X(t), y: base + bars.length * 9 + 22, 'text-anchor': t === low ? 'start' : t === high ? 'end' : 'middle' }, String(t)); }
  add('line', { x1: 0, y1: base + 4, x2: W, y2: base + 4, class: 'axis' });
  add('text', { x: 6, y: base + bars.length * 9 + 42 }, unit);
  const words = d => `${d.p.change}: ${d.v[0] === d.v[1] ? d.v[0] : d.v.join(' to ')}${hollow(d.p) ? ', age at the test not given' : ''}. ${paper(d.p.paper).name}, ${d.p.id}`, rings = placed.filter(d => hollow(d.p)), ours = rings.filter(d => own.has(d.p)).length;
  for (const d of placed.sort((a, b) => own.has(a.p) - own.has(b.p))) add('circle', { cx: d.cx, cy: base - radius - d.level * gap, ...dotOrRing(own.has(d.p) ? radius * 1.25 : radius * .8, own.has(d.p) ? '#1d5fb4' : '#8896a4', hollow(d.p)), 'data-go': 'person/' + d.p.id, 'data-tip': words(d) });
  bars.forEach((d, i) => add('line', { x1: X(d.v[0]), y1: base + 11 + i * 9, x2: Math.max(X(d.v[1]), X(d.v[0]) + 4), y2: base + 11 + i * 9, stroke: '#1d5fb4', 'stroke-width': 4, 'stroke-linecap': 'round', 'data-go': 'person/' + d.p.id, 'data-tip': words(d) }));
  svg.style.minWidth = '0';
  return make('figure', {}, make('figcaption', {}, title, make('span', {}, `Blue is this change (${dots + bars.length}). Grey is everyone else whose value is given as a number.${bars.length ? ' A bar is an age given only as a range.' : ''}${rings.length ? ` A ring is a person whose age at the test is not given (${ours} of the blue, ${rings.length - ours} of the grey).` : ''}${note}`)), svg);
}

/* How a dot is drawn, or the ring that stands for someone with something missing. */
const dotOrRing = (r, colour, hollow) => hollow ? { r: r - 1, fill: '#fff', stroke: colour, 'stroke-width': 2 } : { r, fill: colour, stroke: '#fff', 'stroke-width': 1 };

const ONSET = { 'under 2': ['#092a5a', 'before age 2'], '2 to 9': ['#1c5ab0', 'at 2 to 9'], '10 to 19': ['#3f8ae0', 'at 10 to 19'], '20 or over': ['#84b9f3;border-color:#3f7fd0', 'at 20 or later'] };
/* The main chart for narrow screens: the same dots, one line for each change. */
function dotList() {
  const inWords = c => { const ps = COUNTED.filter(p => p.change === c.name), n = g => ps.filter(p => (p.analysis.onset_group || '') === g).length; return `${many(ps.length, 'person', 'people')}: ` + [...rank, ''].filter(n).map(g => `${n(g)} ${ONSET[g] ? 'began ' + ONSET[g][1] : 'with no age given'}`).join(', '); };
  const dot = g => make('i', { style: ONSET[g] ? `background:${ONSET[g][0]}` : 'border-color:#8896a4' }), rank = Object.keys(ONSET);
  return make('figure', {}, make('figcaption', {}, 'Every published person here, by gene change and the age when it began', make('span', {}, 'In order along the protein. Each dot is one person.')),
    make('p', { cls: 'key' }, [...rank, ''].map(g => make('span', {}, dot(g), ONSET[g] ? 'Began ' + ONSET[g][1] : 'Age not given'))),
    make('ul', { cls: 'dots' }, SEEN.map(c => make('li', {}, link(at('change', c.name), c.name), make('span', {}, make('span', { cls: 'unseen' }, inWords(c)), COUNTED.filter(p => p.change === c.name).map(p => p.analysis.onset_group || '').sort((a, b) => (rank.indexOf(a) + 9) % 9 - (rank.indexOf(b) + 9) % 9 || 0).map(dot))))));
}

// ------------------------------------------------------------------ tables
/* The first cell of a row says who or what the row is about. Screen readers then say it beside every other cell. */
function named(table) {
  for (const row of table.tBodies[0].rows) { const td = row.cells[0]; if (!td || td.tagName === 'TH') continue; const th = make('th', { scope: 'row' }); for (const a of td.attributes) th.setAttribute(a.name, a.value); th.append(...td.childNodes); td.replaceWith(th); }
  return table;
}

/* Adds sorting to a table, and a box to filter it and a button to download it when it is long. */
function dress(table, { name = 'cmt2e-table', filter = true, find = '', count: counts = true, tools = [], rows = null, download = null, label = 'Download (CSV)' } = {}) {
  named(table); const heads = [...table.tHead.rows[0].cells], body = table.tBodies[0]; table.style.setProperty('--columns', heads.length);
  const key = td => { const own = td.dataset.sort, t = (own ?? td.textContent.trim()).replace(/(\d),(?=\d{3})/g, '$1'), n = t.match(/^[<>~]?\s*(-?\d+(\.\d+)?)/), share = t.match(/^about 1 in (\d+)/); return own === '' || t === '—' || t === '' ? null : share ? 1 / Number(share[1]) : t === 'not seen' ? 0 : n ? Number(n[1]) : t.toLowerCase(); };
  heads.forEach((th, i) => {
    const b = make('button', { type: 'button' }, ...th.childNodes); th.replaceChildren(b);
    b.addEventListener('click', () => {
      const down = th.getAttribute('aria-sort') === 'ascending' || (!th.hasAttribute('aria-sort') && th.classList.contains('n')) ? -1 : 1;
      heads.forEach(h => h.removeAttribute('aria-sort')); th.setAttribute('aria-sort', down === 1 ? 'ascending' : 'descending');
      const list = [...body.rows].map(r => [key(r.cells[i]), r]);
      list.sort(([a], [b]) => a === null ? (b === null ? 0 : 1) : b === null ? -1 : typeof a === typeof b ? (a < b ? -down : a > b ? down : 0) : typeof a === 'number' ? -1 : 1);
      body.append(...list.map(x => x[1]));
    });
  });
  const count = make('span', { cls: 'count' }), total = body.rows.length, box = make('div', { cls: 'tabled' });
  const recount = () => { const n = [...body.rows].filter(r => !r.hidden).length; count.textContent = n === total ? many(n, 'row') : `${n} of ${many(total, 'row')}`; };
  const asText = () => [heads.map(h => h.textContent), ...[...body.rows].filter(r => !r.hidden).map(r => [...r.cells].map(c => c.dataset.text ?? c.textContent.trim()))];
  const bar = [...tools];
  if (filter && (total > 8 || find)) {
    const input = make('input', { type: 'search', placeholder: 'Filter this table', 'aria-label': 'Filter this table', on: { input: e => { const words = e.target.value.toLowerCase().split(/\s+/).filter(Boolean); for (const r of body.rows) { const t = r.textContent.toLowerCase(); r.hidden = !words.every(w => t.includes(w)); } recount(); say(count.textContent); } } });
    bar.unshift(input);
    if (find) { input.value = find; input.dispatchEvent(new Event('input')); }
  }
  if (total > 3 && label) bar.push(make('button', { type: 'button', on: { click: () => save(name + '.csv', download ? download(rows) : asText()) } }, label));
  if (total > 8 && counts) bar.push(count);
  if (bar.length) box.append(make('div', { cls: 'tools' }, bar));
  box.append(make('div', { cls: 'scroll' }, table)); recount();
  return box;
}

/* columns: [heading, row => cell, { n: number column, sort: row => value, cls }] */
function grid(columns, rows, options = {}) {
  if (options.trim) columns = columns.filter(([, f], i) => !i || rows.some(r => { const c = f(r); return c && (!Array.isArray(c) || c.some(Boolean)); }));
  const table = make('table', {}, make('thead', {}, make('tr', {}, columns.map(([h, , o = {}]) => make('th', { cls: o.n ? 'n' : null, scope: 'col' }, h)))),
    make('tbody', {}, rows.map(r => make('tr', { 'data-go': options.go ? options.go(r) : null }, columns.map(([, f, o = {}]) => { const c = f(r); return make('td', { cls: [o.n ? 'n' : '', o.cls || ''].join(' ').trim() || null, 'data-sort': o.sort ? o.sort(r) ?? '' : null }, c === '' || c === null || c === undefined || (Array.isArray(c) && !c.length) ? '—' : c); })))));
  return options.bare ? make('div', { cls: 'scroll fit' }, named(table)) : dress(table, options);
}

// ------------------------------------------------------------------ what is shown about a person
const began = p => p.printed.age_at_onset_years || p.printed.onset_text || '';
const range = p => p.analysis.onset_min_years === undefined ? null : [Number(p.analysis.onset_min_years), Number(p.analysis.onset_max_years ?? p.analysis.onset_min_years)];
const child = p => { const age = num(p.analysis.age_at_nerve_study_years) ?? num(p.analysis.age_at_exam_years); return age !== null && age < 5; }; // under 5 at the nerve test, or when examined where the paper gives no age at the test
/* The speeds that are compared, as a pair like range(), and whether the age at the test is missing: then nobody can tell whether the person was a small child. */
const armSpeed = p => child(p) || num(p.analysis.median_motor_velocity_m_s) === null ? null : [num(p.analysis.median_motor_velocity_m_s), num(p.analysis.median_motor_velocity_m_s)], undated = p => !p.analysis.age_at_nerve_study_years;
const YOUNG = ' Children known to be under 5 are left out, because nerves are still speeding up.';
/* Motor speed in the arm: the median nerve, or the ulnar nerve when only that one was tested. */
const speed = p => num(p.analysis.median_motor_velocity_m_s) ?? (num(p.analysis.ulnar_motor_velocity_m_s) === null ? '' : `${p.analysis.ulnar_motor_velocity_m_s} (ulnar)`);
const HAS = { electrophysiology: 'nerve tests', scores: 'scores', walking: 'walking', strength: 'strength', imaging: 'MRI', biopsies: 'biopsy', blood_tests: 'blood tests', pictures: 'pictures' };
const treeOnly = p => p.printed.read_from_tree === 'whole row';
const PERSON_COLUMNS = [
  ['Person', p => link(at('person', p.id), p.id), { cls: 'whole' }],
  ['Sex', p => p.analysis.sex],
  ['Began at', p => began(p), { sort: p => (range(p) || [''])[0] }],
  ['Examined at', p => p.analysis.age_at_exam_years, { n: true }],
  ['Type of nerve disease', p => p.analysis.neuropathy_group],
  ['Arm motor speed, m/s', p => speed(p), { n: true }],
  ['CMTNS', p => p.analysis.cmtns && p.analysis.cmtns + (p.analysis.cmtns_version === 'CMTNSv2' ? '' : ' *'), { n: true }],
  ['Walks', p => p.analysis.walking],
  ['Remark', p => p.remark],
  ['Country', p => p.analysis.country && make('span', { cls: p.analysis.country_known_from === 'person' ? null : 'soft' }, p.analysis.country)],
  ['Also holds', p => p.has.filter(h => h !== 'walking').map(h => HAS[h]).join(', ')],
  ['Paper', p => [cite(p.paper), p.printed.individual_label && make('span', { cls: 'soft' }, ` “${p.printed.individual_label}”`)], { sort: p => paper(p.paper).name }],
];
/* The same people on a narrow screen, where a wide table would hide most of itself: one block each, and the whole block is the link. */
function peopleBlocks(list, named) {
  const line = p => [p.analysis.sex && cap(p.analysis.sex), began(p) && `began at: ${began(p)}`, p.analysis.age_at_exam_years && `examined at ${p.analysis.age_at_exam_years}`, p.analysis.neuropathy_group, speed(p) !== '' && `arm motor speed ${speed(p)} m/s`, p.analysis.walking && p.analysis.walking !== 'aid not stated' && `walks: ${p.analysis.walking}`, p.analysis.country, p.remark].filter(Boolean).join(', ');
  return [make('ul', { cls: 'blocks' }, list.map(p => make('li', {}, make('a', { href: at('person', p.id) }, make('b', {}, named ? `${D.changes[p.change] ? p.change : 'Change not named'}, ${paper(p.paper).name}` : paper(p.paper).name, p.printed.individual_label && ` “${p.printed.individual_label}”`), make('span', {}, line(p) || 'The paper gives little about this person'))))), make('p', { cls: 'soft small' }, 'Ages are in years unless the paper’s words say otherwise. Where the paper gives no country for the person, the one shown is where its patients come from.')];
}
const COLUMNS_NOTE = () => make('p', { cls: 'soft small' }, 'Ages are in years unless the paper’s words say otherwise. A country in grey is where the paper’s patients come from; the paper does not give it for this person. The words in quotes are what the paper calls the person. CMTNS is the CMT neuropathy score, from 0 to 36, where higher is worse. It has two versions that are not the same scale, and a star marks a score whose version the paper does not name. A dash means that the paper does not say.');
function peopleCsv(list) {
  const words = ['individual_label', 'features', 'quote'];
  return [['record_id', 'paper', 'source_id', 'counted', 'possible_repeat', ...D.columns, ...words], ...list.map(p => [p.id, paper(p.paper).name, p.paper, p.counted ? 'yes' : 'no', p.repeat === 'maybe' ? 'yes' : 'no', ...D.columns.map(k => p.analysis[k] ?? 'NR'), ...words.map(k => tidy(p.printed[k] ?? 'NR'))])];
}
function nerveCsv(list) {
  return [['record_id', 'change', 'study_number', 'age_at_study_years', 'nerve', 'side', 'measure', 'stimulation_site', 'segment', 'value', 'unit'], ...list.flatMap(p => (D.nerves[p.id] || []).map(e => [p.id, p.change, ...e.slice(0, 9)]))];
}
const pmids = list => uniq(list.map(id => paper(id).pmid).filter(Boolean));
const REPEAT = { sure: 'This person is also in another paper here, and is counted there.', maybe: 'This may be the same person as someone else here. The papers do not say enough to tell.' };

// ------------------------------------------------------------------ pages
/* Josh's own words. README.md has the same ones. */
const MAIL = 'mailto:josh@joshuaberon.com', MOSAIC = 'from a mosaic parent', NEW_IN = ['yes', 'assumed', MOSAIC];
const whyBuilt = () => make('section', { cls: 'why-built', id: 'why', tabindex: '-1' }, make('h2', {}, 'Why I built this'),
  make('p', {}, 'I built this in honor of my younger sister, Julia. What’s been published about CMT2E is scattered across dozens of papers, often just a few patients at a time. I’m not a scientist, but I work with AI, so I used it to bring together what I could, in one place that anyone can check. I hope it saves researchers time and helps bring a treatment or cure closer.'),
  make('p', { cls: 'signed' }, link(MAIL, 'Josh Beron')),
  make('p', {}, link(D.julia, 'Donate to Team Julia')),
  make('p', { cls: 'soft small' }, 'This is an independent project. Questions or corrections? ', link(MAIL, 'Email me'), ', but please don’t include patient details.'));

// The video about the project, in docs/video/. Nothing of it but the small first picture loads before someone asks for it. The captions are part of the picture, so it needs no
// caption track: a track in the page has kept a video from starting on iPhones. The film shows the numbers of one version, so FILMED stays as it is until there is a new film.
const FILMED = '0.22.0', SPOKEN = [
  'CMT2E is a rare inherited nerve disease. Over time, it weakens the feet, legs and hands.',
  'But what’s known about it is scattered across dozens of papers, often just a few patients at a time.',
  'CMT2E Evidence brings together what it could: 178 people, from 50 papers, on one free website.',
  'Look up a gene change, like N98S, and you see everyone here who has it.',
  'Open a person’s record, and you can read the paper’s own words behind it. An AI did the reading, so the source is always there to check.',
  'Side by side, patterns appear. In these papers, N98S usually starts by age two. T88P, in the same gene, starts closer to fifty, and often looks different.',
  'The gaps show, too. For about half of these changes, we found no lab study at all.',
  'It’s free and open, so researchers can spend less time searching, and more time getting closer to treatments or a cure.',
];
function film() {
  const box = make('div', { cls: 'film' });
  const play = () => {
    const video = make('video', { src: 'video/cmt2e-evidence.mp4', poster: 'video/first-picture.jpg', controls: true, playsinline: true, preload: 'none', width: 1920, height: 1080, 'aria-label': 'Video about CMT2E evidence, 60 seconds, with captions' });
    box.classList.add('open'); box.firstChild.replaceWith(video); video.focus();
    video.play()?.catch(() => {}); // if the browser says no, the controls are there
  };
  box.append(make('button', { type: 'button', cls: 'film-start', 'aria-label': 'Watch the one-minute video', on: { click: play } }, make('img', { src: 'video/first-picture.jpg', alt: '', width: 960, height: 540 }), make('span', {}, 'One-minute video')),
    make('div', { cls: 'film-notes' }, make('p', { cls: 'film-version' }, `The numbers are those of version ${FILMED}.`), make('details', {}, make('summary', {}, 'Read it instead'), SPOKEN.map(words => make('p', {}, words)))));
  return box;
}

function home() {
  const form = finder(make('form', { cls: 'find big-find', role: 'search' }), true);
  const example = (text, to) => link(to || `#/search?q=${encodeURIComponent(text)}`, text);
  const papersWith = Object.values(D.papers).filter(s => s.people).length, every = CHANGES.flatMap(c => c.dna), unnamed = COUNTED.filter(p => !D.changes[p.change]).length, doors = [
    ['answers', 'Answers from the data', 'Questions that matter for a study, such as which test results are worse in people who have had it longer, each with how sure the answer is'],
    ['chart', 'Make your own chart', 'Compare people by gene change, sex, the years they have had it, a test result or a sign, and see how sure the difference is'],
    ['changes', 'Every change on record', `${every.length} changes, ${every.filter(d => d.why === 'ClinVar only').length} of them only in ClinVar: people, families, ClinVar’s class, how rare each is, and older names`],
    ['compare', 'Compare two changes', 'Two gene changes side by side: when it began, how people walk, their signs, nerve tests and laboratory studies'],
    ['people', 'People', `Filter the ${COUNTED.length} people by change, sign, age, country or what was measured, and download them`],
    ['phenotypes', 'What each change looks like', 'Age when it began, nerve tests, severity and other signs, change by change'],
    ['measures', 'What has been measured', 'How people walk, scores, strength, MRI, blood and biopsies, what they showed, and where to see pictures'],
    ['groups', 'Where people were tested', 'How often an NEFL change turns up in people tested for CMT, country by country'],
    ['trees', 'Family trees', `The ${Object.keys(D.trees).length} trees that the papers print, drawn in one style: who is affected, who was tested and who carries the change`],
    ['models', 'Laboratory studies', `${many(uniq(D.models.map(m => m.pmid)).length, 'paper')} with mice, patient cells or the altered protein`],
    ['curators', 'Changes ClinVar leaves open', 'The published evidence for each, gathered for people who classify variants'],
    ['gaps', 'What is still missing', 'Changes nobody has studied, measures nobody has taken, and a form for writing up a new patient'],
    ['papers', 'The papers', 'Every paper used, and the ones that could not be'],
    ['contribute', 'Contribute', 'Report a mistake, suggest a paper, ask for a feature, or check some of it yourself'],
  ];
  const number = (to, n, words) => make('li', {}, make('a', { href: to }, make('strong', {}, String(n)), ' ', words));
  return [make('div', { cls: 'hero' }, make('div', { cls: 'wide' },
      make('div', { cls: 'said-first' }, make('h1', {}, 'What papers say about people with CMT2E, in one free place'),
        make('p', { cls: 'intro' }, 'CMT2E is a rare inherited nerve disease that weakens the feet, legs and hands. For researchers and doctors who study it, this page brings the published cases together, with the paper behind every value.')),
      make('div', { cls: 'looking' }, form, make('p', {}, 'Try ', example('N98S', at('change', 'N98S')), ', ', example('E397K', at('change', 'E396K')), ', ', example('Japan'), ', ', example('hearing'), ' or ', example('Horga'))),
      film())),
    make('aside', { cls: 'caution', 'aria-label': 'Caution' }, document.querySelector('.caution p').cloneNode(true)),
    make('div', { cls: 'wide' },
      make('ul', { cls: 'numbers' }, number('#/people', COUNTED.length, 'people'), number('#/papers', papersWith, 'papers that describe them'), number('#/changes', every.length, 'gene changes'), number('#/trees', Object.keys(D.trees).length, 'family trees'), number('#/models', D.tally['laboratory papers'], 'laboratory papers')),
      make('div', { cls: 'know' },
        make('p', {}, make('strong', {}, 'Every paper used here allows it'), 'None came from behind a paywall. ', link('#/about?at=permission', 'How we made sure')),
        make('p', {}, make('strong', {}, 'Other names'), 'CMT2E is Charcot-Marie-Tooth disease type 2E, from changes in the NEFL gene. Papers also call it type 1F or dominant intermediate G.'),
        make('p', {}, make('strong', {}, 'Living with CMT2E?'), 'If you or someone close to you has it, ', link('#/about?at=close-to-you', 'read this first'), '.')),
      make('div', { cls: 'actions' }, make('a', { cls: 'button main', href: EXCEL }, 'Download everything (Excel)'), make('a', { cls: 'button', href: '#/about?at=cite' }, 'How to cite it')),
    figure('people-by-change'),
    make('p', {}, `These are ${COUNTED.length} people from ${papersWith} papers, with ${every.filter(d => d.people).length} different changes of the DNA that alter the protein in ${SEEN.length} ways. ${unnamed ? `The chart leaves out ${unnamed === 1 ? 'one of them' : unnamed + ' of them'}, whose paper does not name the change. ` : ''}Only papers that allow it could be used, so the number of dots does not show how common a change is. ${D.spastic}`),
    make('p', {}, `They come from ${D.tally.records} records, of which ${D.tally.repeats} repeat someone from another paper. ${D.tally['with signs']} of the ${COUNTED.length} people have signs of the disease, ${D.tally['without signs']} carry a change without signs, and for ${D.tally['health not known']} the paper does not know. ${D.tally['may be repeats']} of them may be repeats too. `, link('#/about?at=counting', 'How people are counted'), '.'),
    make('h2', {}, 'What is here'), make('ul', { cls: 'doors' }, doors.map(([to, name, words]) => make('li', {}, link('#/' + to, name), make('span', {}, words)))),
    make('h2', {}, 'Take it with you'), downloads())];
}

const EXCEL = `${D.repo}/raw/main/cmt2e-evidence.xlsx`;
const downloads = cited => make('div', { cls: 'actions' }, make('a', { cls: 'button', href: EXCEL }, 'Everything in one Excel file'), make('a', { cls: 'button', href: `${D.repo}/archive/refs/heads/main.zip` }, 'Everything as CSV files (zip)'), make('a', { cls: 'button', href: 'reading-list.ris', download: 'cmt2e-reading-list.ris' }, 'The papers, for Zotero or EndNote'), make('a', { cls: 'button', href: 'phenopackets.zip' }, 'Phenopackets (zip)'), cited || make('a', { cls: 'button', href: '#/about' }, 'How to cite it'));

// Opens the UCSC Genome Browser at a change, with every change here as marks in it.
const onGenome = (build, place) => { const [, from, to = from] = place.match(/g\.(\d+)(?:_(\d+))?/); return `https://genome.ucsc.edu/cgi-bin/hgTracks?db=${build}&position=chr8%3A${from - 20}-${Number(to) + 20}&highlight=${build}.chr8%3A${from}-${to}%23ffe9a8&hgct_customText=${encodeURIComponent(`${D.site}genome/nefl-changes.${build}.bed`)}`; };

const namesOf = (c, d) => [
  ['DNA, NM_006158.5', d.dna || `not certain; the paper prints ${d.printed}`], ['Protein, NP_006149.2', c.protein !== 'NR' && c.protein], ['Also printed as', d.also], ['Genome, GRCh38', d.g38], ['Genome, GRCh37', d.g37], ['On the genome', d.spdi && ['UCSC Genome Browser, ', link(onGenome('hg38', d.g38), 'GRCh38'), ' or ', link(onGenome('hg19', d.g37), 'GRCh37')]], ['SPDI', d.spdi],
  ['dbSNP', d.rs && link(`https://www.ncbi.nlm.nih.gov/snp/${d.rs}`, d.rs)], ['ClinVar', d.vcv && link(`https://www.ncbi.nlm.nih.gov/clinvar/variation/${d.vcv}/`, `VCV${d.vcv.padStart(9, '0')}`)], ['ClinVar’s review', d.review],
  ['Share of chromosomes', [...d.frequencies.map(([n, share, times]) => Number(times) ? `${n} ${share} (seen ${many(Number(times), 'time')})` : `${n}: not seen`), d.other].filter(Boolean).join('; ')], ['gnomAD', d.gnomad && link(`https://gnomad.broadinstitute.org/variant/${d.gnomad}?dataset=gnomad_r4`, d.gnomad)],
].filter(x => x[1]);

/* The first thing to read about a change: counts from its people, in sentences. Nothing where fewer than three people are here. */
function inShort(c, people) {
  if (people.length < 3) return null;
  const and = list => list.length < 2 ? list.join('') : `${list.slice(0, -1).join(', ')} and ${list.at(-1)}`, has = (k, v) => people.filter(p => p.analysis[k] === v).length;
  const types = ['demyelinating', 'axonal', 'intermediate', 'mixed'].map(t => [t, has('neuropathy_group', t)]).filter(x => x[1]).sort((a, b) => b[1] - a[1]), typed = sum(types, x => x[1]);
  const usual = ['foot_weakness', 'hand_weakness', 'sensory_loss'], some = keep => D.mainSigns.filter(([k]) => keep(k)).map(([k, name]) => [k === 'loss_of_ambulation' ? 'being unable to walk' : name.toLowerCase().replace('romberg', 'Romberg').replace('mri', 'MRI'), has(k, 'yes'), has(k, 'no')]).sort((a, b) => b[1] - a[1]);
  const typical = some(k => usual.includes(k)).filter(x => x[1] + x[2] > 0), others = some(k => !usual.includes(k) && k !== 'vibration_sense_reduced').filter(x => x[1] >= 3 && x[1] >= x[2]).filter((x, i, all) => x[1] >= all[Math.min(2, all.length - 1)][1]);   // the first three, and all that are as frequent as the third
  const told = list => and(list.map(([name, yes, no]) => { const silent = people.length - yes - no; return yes === people.length ? `${name} in all ${yes}` : `${name} in ${yes || 'none'} (${[no && `not there in ${no}`, silent && `not stated for ${silent}`].filter(Boolean).join(', ')})`; }));
  const well = has('affected', 'no'), spared = people.filter(p => p.analysis.affected !== 'no' && (D.signs[p.id] || []).some(s => s[0] === 'HP:0001271' && s[2] === 'absent')).length, untyped = people.length - typed - well - spared;   // no signs at all, or "no polyneuropathy"
  const one = uniq(people.map(p => p.paper)).length === 1, papers = one ? 'paper' : 'papers', they = one ? 'it' : 'they', s = one ? 's' : '';
  const said = [
    typical.length > 0 && `The ${papers} report${s} ${told(typical)}.`,
    others.length > 0 && `Of ${typical.length ? `the other signs, ${they}` : `all signs, the ${papers}`} name${s} ${others.length > 1 ? 'these' : 'this one'} most often: ${told(others)}.`,
    typical.length + others.length > 0 && D.notes.silence,
    typed >= 3 && `The ${papers} call${s} the nerve disease ${and(types.map(([t, n]) => `${t} in ${n}`))}.${untyped > 0 ? ` For ${untyped} ${they} do${one ? 'es' : ''} not name the type.` : ''}${spared ? ` For ${spared} of the ${people.length} the paper rules out a disease of the nerves in the arms and legs.` : ''}${well ? ` ${well} of the ${people.length} ${well === 1 ? 'has' : 'have'} no signs of the disease.` : ''}`,
  ].filter(Boolean);
  return make('div', { cls: 'short' }, make('h2', {}, 'In short'), [c.when, c.behind, c.reviewed, said].filter(some => some.length).map(some => make('p', {}, some.join(' '))));
}

function changePage(name, asked) {
  const c = D.changes[name] || CHANGES.find(x => x.find.some(n => norm(n) === norm(name))), typed = asked.get('as') || (c && c.name !== name && older(c).some(n => norm(n) === norm(name)) ? name : '');
  if (!c) return [make('h1', {}, name), notFound(name), finder(make('form', { cls: 'find big-find', role: 'search' }), true)];
  const mine = D.people.filter(p => p.change === c.name), counted = mine.filter(p => p.counted), total = k => sum(c.dna, d => d[k]);
  const beside = D.people.filter(p => p.counted && c.dna.some(d => d.id === p.printed.second_variant_id));
  const kin = Object.entries(D.families).filter(([, f]) => f.change === c.name), fresh = kin.filter(([, f]) => NEW_IN.includes(f.de_novo));
  const other = D.literature.filter(r => r.protein_change === c.name || c.dna.some(d => d.dna === r.protein_change)).filter(r => !['laboratory study', 'second change of a person here'].includes(r.kind)), studies = D.models.filter(m => m.change === c.name);
  const told = kin.filter(([, f]) => f.de_novo || f.segregation), silent = kin.length - told.length, origin = [...group(kin.filter(([, f]) => f.shared_ancestor).map(([, f]) => f), f => f.source_id)];
  const rest = kin.filter(x => !fresh.includes(x)).map(([, f]) => f.runs), ways = k => rest.filter(w => w === k).length, only = kin.length === 1;
  const every = `${rest.length === 2 ? 'both' : `all ${rest.length}`}${fresh.length ? ' other' : ''} families`;
  const also = !rest.length ? '' : only ? { inherited: 'The paper shows that it runs in the family.', without: 'An affected relative does not carry it.', dominant: 'The paper calls it dominant.', recessive: 'The paper calls it recessive.', alone: 'The paper says that nobody else in the family has the disease.', open: 'The paper does not say whether it is inherited.' }[rest[0]]
    : rest.length === 1 ? { inherited: 'In the other family it is inherited.', without: 'In the other family an affected relative does not carry it.', dominant: 'The paper on the other family calls it dominant.', recessive: 'The paper on the other family calls it recessive.', alone: 'In the other family nobody else is known to have the disease.', open: 'The paper on the other family does not say whether it is inherited.' }[rest[0]]
    : uniq(rest).length === 1 ? { inherited: `In ${every} it is inherited.`, without: `In ${every} an affected relative does not carry it.`, dominant: `For ${every} the paper just calls it dominant.`, recessive: `For ${every} the paper just calls it recessive.`, alone: `In ${every} nobody else is known to have the disease.`, open: `For ${every} nothing is said about inheritance.` }[rest[0]]
    : `${fresh.length ? `Of the other ${rest.length} families` : `Of the ${rest.length} families`}, ${[ways('inherited') && `it is inherited in ${ways('inherited')}`, ways('without') && `an affected relative does not carry it in ${ways('without')}`, ...['dominant', 'recessive'].map(k => ways(k) && `the paper just calls it ${k} in ${ways(k)}`), ways('alone') && `nobody else is known to have the disease in ${ways('alone')}`, ways('open') && `nothing is said about inheritance in ${ways('open')}`].filter(Boolean).join(', ').replace(/, (?=[^,]*$)/, ' and ')}.`;
  const untested = counted.filter(p => p.analysis.change_assumed === 'yes').length, review = total('review_people'), closed = total('closed'), i = SEEN.indexOf(c), before = SEEN[(i >= 0 ? i : SEEN.findIndex(x => x.codon >= c.codon)) - 1], after = i >= 0 ? SEEN[i + 1] : SEEN.find(x => x.codon >= c.codon);
  const spot = CHANGES.filter(x => x !== c && x.codon === c.codon), papers = uniq(counted.map(p => p.paper));
  const fact = (label, value, small) => make('div', {}, make('dt', {}, label), make('dd', {}, value, small && make('small', {}, small)));
  const lab = [['mouse model', 'in mice'], ['patient cells', 'in patient cells'], ['patient tissue', 'in patient tissue'], ['cell assay', 'in cells'], ['protein assay', 'on the protein alone']].map(([k, w]) => [uniq(studies.filter(m => m.study_kind === k).map(m => m.pmid)).length, w]).filter(x => x[0]);
  const each = (list, show) => list.map(d => [show(d), c.dna.length > 1 && make('small', {}, d.dna)]);
  const says = c.dna.filter(d => d.class !== 'cannot be looked up'), seen = c.dna.filter(d => d.rare);
  const out = [
    make('div', { cls: 'name' }, make('div', {}, make('h1', {}, c.name), make('p', {}, `${c.protein && c.protein !== 'NR' ? c.protein + ', ' : ''}${c.dna.map(d => d.dna || `printed as ${d.printed}`).filter(d => d !== c.name).join(', ')}`), make('p', { cls: 'soft small' }, `${cap(c.kind)}, in the ${c.region} of the protein, position ${c.codon} of 543`)),
      make('div', { cls: 'next' }, before && make('a', { cls: 'button', href: at('change', before.name), 'aria-label': `Previous change along the protein: ${before.name}` }, '‹ ' + before.name), after && make('a', { cls: 'button', href: at('change', after.name), 'aria-label': `Next change along the protein: ${after.name}` }, after.name + ' ›'))),
    typed && make('p', { cls: 'note' }, `“${typed}” is another name for this change. Some papers count from a different place or follow older rules. On the reference sequence used today it is ${c.name}.`),
    inShort(c, counted),
    strand(c),
    make('dl', { cls: 'facts' },
      fact('People described here', counted.length ? many(counted.length, 'person', 'people') : 'nobody', counted.length ? [`${many(total('families'), 'family', 'families')}${kin.some(([, f]) => f.shared_ancestor === 'likely') ? ' (most of them related to each other)' : ''}, ${many(papers.length, 'paper')}`, total('well') ? `; ${many(total('well'), 'carrier')} without signs` : '', total('repeats') ? `; ${total('repeats')} may be the same person as another` : '', untested ? `; ${untested} was not tested, but the paper counts this person as a carrier` : ''] : beside.length ? `${many(beside.length, 'person', 'people')} carry it beside another change` : c.dna.some(d => d.why === 'named in a paper') ? 'Papers name it, but none here describes a person' : 'Only ClinVar lists it'),
      fact('Everyone published up to July 2016', review ? many(review, 'person', 'people') : 'not in that count', review ? [`in ${many(total('review_families'), 'family', 'families')}, counted by `, link(paper('PMC5580821').url, 'Horga 2017')] : ['The count is by ', link(paper('PMC5580821').url, 'Horga 2017')]),
      fact('Papers we could not use', closed ? many(closed, 'more paper') : 'none found', closed ? 'They report people with it, and are listed below' : 'that report people with it'),
      fact('ClinVar', says.length ? each(says, d => d.vcv ? link(`https://www.ncbi.nlm.nih.gov/clinvar/variation/${d.vcv}/`, cap(d.class)) : cap(d.class)) : 'Cannot be looked up', `Read ${D.clinvarRead}`),
      fact('In the general population', seen.length ? each(seen, d => cap(d.rare)) : 'Cannot be looked up', `${seen.some(d => d.rare !== 'not seen') ? 'Share of chromosomes among' : 'Among'} the ${D.gnomad.toLocaleString('en-US')} people in gnomAD`),
      c.predicted.length ? fact('Prediction programs', c.predicted.flatMap((x, j) => j ? [make('br'), x] : [x]), ['PP3 speaks for disease, BP4 against it. ', c.early && 'Near the start of the protein, a score that does not speak for disease says little. ', link('#/curators?at=what-prediction-programs-say', 'What this means')]) : null,
      kin.length ? fact('New in the family (de novo)', fresh.length ? `${fresh.length} of ${many(kin.length, 'family', 'families')}` : 'not reported', [fresh.some(([, f]) => f.de_novo !== MOSAIC) && 'The paper says neither parent has it, or assumes so. ', fresh.some(([, f]) => f.de_novo === MOSAIC) && 'It arose in a parent, who has it in only part of the cells (a mosaic). ', also]) : null,
      ...origin.map(([paperId, list]) => fact('One shared ancestor', `${list[0].shared_ancestor === 'no' ? 'no' : 'likely'}, in ${many(list.length, 'family', 'families')}`, [`“${tidy(list[0].shared_ancestor_quote)}” `, list[0].shared_ancestor_place ? [cite(paperId), ', ', there(list[0].shared_ancestor_place)] : cite(paperId)])),
      fact('Laboratory studies', lab.length ? many(uniq(studies.map(m => m.pmid)).length, 'paper') : 'none found', lab.map(([n, w]) => `${n} ${w}`).join(', '))),
    ...c.dna.filter(d => d.note).map(d => make('p', { cls: 'note' }, `${d.dna || d.printed}: ${d.note}`)),
  ];
  const file = kind => `NEFL-${c.name.replace(/\*/g, 'ter').replace(/\W+/g, '_')}-${kind}`;
  const plainPage = make('a', { cls: 'button', href: `change/${c.name.replace(/\*/g, 'ter').replace(/\W+/g, '_')}.html` }, 'Plain page to print or send');
  if (counted.length) out.push(make('div', { cls: 'actions' }, make('a', { cls: 'button', href: `#/compare?${new URLSearchParams({ a: c.name, b: partner(c.name) })}` }, 'Compare with another change'), make('button', { type: 'button', on: { click: () => save(file('people') + '.csv', peopleCsv(mine)) } }, 'Download these people (CSV)'),
    mine.some(p => D.nerves[p.id]) && make('button', { type: 'button', on: { click: () => save(file('nerve-tests') + '.csv', nerveCsv(mine)) } }, 'Download their nerve tests (CSV)'),
    copyButton('Copy PubMed numbers', () => pmids([...papers, ...other.map(r => r.source_id)]).join(', ')), plainPage, D.lists[c.name] && make('a', { cls: 'button', href: listAt(c.name) }, 'Check these cases line by line')));
  else out.push(make('div', { cls: 'actions' }, plainPage));
  out.push(make('details', { cls: 'names' }, make('summary', {}, 'Names and genome positions'), c.dna.map(d => make('dl', { cls: 'said' }, namesOf(c, d).flatMap(([k, v]) => [make('dt', {}, k), make('dd', {}, v)])))));
  if (spot.length) out.push(make('h2', {}, `Other changes at position ${c.codon}`), make('ul', { cls: 'chips' }, spot.map(x => make('li', {}, link(at('change', x.name), `${x.name}${sum(x.dna, d => d.people) ? ', ' + many(sum(x.dna, d => d.people), 'person', 'people') : ''}`)))));
  if (counted.length) {
    const plots = [against('Age when it began', 'Years', c.began[2] + c.began[3] ? ` Not in the chart: ${[c.began[2] && `${c.began[2]} with only a word`, c.began[3] && `${c.began[3]} with no age given`].filter(Boolean).join(' and ')}.` : '', 0, 70, 10, range, counted), against('Motor speed in the median nerve of the arm', 'Metres per second', YOUNG, 10, 60, 10, armSpeed, counted, undated)].filter(Boolean);
    if (plots.length) out.push(make('h2', {}, 'Compared with everyone else'), make('div', { cls: 'pair' }, plots), chartOf(c.name) && make('p', {}, link(chartOf(c.name), 'Make your own chart'), ' to compare them by another test or sign.'));
    if (c.nerves.length) out.push(make('h2', {}, 'Nerve tests and severity'), make('p', { cls: 'soft' }, `${c.nerves[0] ? `${many(c.nerves[0], 'person', 'people')} with this change ${c.nerves[0] === 1 ? 'has' : 'have'} a nerve test here. ` : ''}Numbers are medians, with the lowest and the highest in brackets. One or two numbers stand as they are.`),
      grid([['Result', r => r[0]], [c.name, r => r[1] === '—' ? '' : r[1]], ['Everyone here', r => r[2]]], D.results.map((name, k) => [name, c.nerves[k + 1], D.everyone[k + 1]]).filter(r => r[1]), { bare: true }),
      make('p', { cls: 'soft small' }, `${D.notes.speeds} ${D.notes.scores}`));
    const names = listOf(p => p.change === c.name ? [p.analysis.disease].filter(Boolean) : []);
    out.push(make('h2', {}, 'The people'), names.length > 0 && make('p', {}, 'What the papers call the disease, by the closest standard name: ', names.flatMap(([name, n], j) => [j ? '; ' : '', link(`#/people?${new URLSearchParams({ change: c.name, disease: name })}`, name), ` (${n})`]), '.'), narrow() ? peopleBlocks([...mine].sort((a, b) => b.counted - a.counted || paper(a.paper).name.localeCompare(paper(b.paper).name)), false) : [grid(PERSON_COLUMNS, [...mine].sort((a, b) => b.counted - a.counted || paper(a.paper).name.localeCompare(paper(b.paper).name)), { trim: true, go: p => 'person/' + p.id, label: '', filter: false, count: false }), COLUMNS_NOTE()]);
    if (mine.some(p => !p.counted)) out.push(make('p', { cls: 'soft small' }, `Not counted, because the same person is in another paper: ${mine.filter(p => !p.counted).map(p => p.id).join(', ')}.`));
    if (c.from.some(([, , whom]) => whom)) out.push(make('h2', {}, 'Where these people come from'), make('p', { cls: 'soft' }, 'Whom a paper looked at decides what it can find.'),
      grid([['Paper', ([id]) => cite(id)], ['People here', ([, n]) => n, { n: true }], ['Whom the paper looked at', ([, , whom]) => whom ? cap(whom) : make('span', { cls: 'soft' }, 'Single people or families, not a tested group')]], c.from, { bare: true }));
    const signs = signTables(counted, c.sought); if (signs) out.push(make('h2', {}, 'Signs that the papers report'), signs);
    const seen = D.pictures.filter(v => v.changes.includes(c.name));
    if (seen.length) out.push(make('h2', {}, 'Pictures and videos'), make('p', { cls: 'soft' }, 'The papers show these. Each link opens the paper at the picture.'), grid([['Where', v => [link(v.link, v.name), `, ${paper(v.paper).name}`]], ['Kind', v => cap(v.kind)], ['What can be seen', v => [v.shows, v.note && make('div', { cls: 'soft' }, v.note)], { cls: 'long' }],
      ['People with this change', v => { const ours = v.people.filter(i => mine.some(p => p.id === i)).flatMap((i, j) => [j ? ', ' : '', link(at('person', i), i)]); return v.sure ? ours : ['some of ', ...ours]; }], ['Licence of the paper', v => v.licence]], seen, { bare: true }));
    const drawn = Object.keys(D.trees).filter(k => D.trees[k].change === c.name);
    if (drawn.length) out.push(make('h2', {}, drawn.length > 1 ? 'Family trees' : 'Family tree'), make('p', { cls: 'soft' }, HOW_TO_READ()), make('div', { cls: 'trees' }, drawn.map(k => pedigree(k))));
    if (told.length) out.push(make('h2', {}, 'What the papers say about inheritance'), grid([['Family', ([, f]) => [cite(f.source_id), f.family_label ? `, ${f.family_label}` : '']], ['People here', ([, f]) => f.people, { n: true }], ['Carriers without signs', ([, f]) => f.unaffected_carriers, { n: true }], ['New in the family (de novo)', ([, f]) => f.de_novo && f.de_novo + (f.de_novo_basis ? ` (${f.de_novo_basis})` : '')], ['Affected relatives who carry it', ([, f]) => f.affected_relatives_with_it, { n: true }], ['Goes with the disease (segregation)', ([, f]) => f.segregation], ['What the paper says', ([, f]) => [f.de_novo_quote && inQuotes(f.de_novo_quote, f.de_novo_place), f.segregation_quote && inQuotes(f.segregation_quote, f.segregation_place)], { cls: 'quote long' }]], told, { name: file('families'), filter: false, count: false }),
      silent > 0 && make('p', { cls: 'soft small' }, `For the other ${many(silent, 'family', 'families')} with this change, the papers say neither whether it was new nor whether affected relatives carry it.`));
  }
  if (beside.length) out.push(make('h2', {}, 'Carried beside another change'), grid([['Person', p => link(at('person', p.id), p.id)], ['Main change', p => link(at('change', p.change), p.change)], ['Paper', p => cite(p.paper)]], beside, { bare: true }));
  if (other.length) out.push(make('h2', {}, 'Other papers that name it'), grid([['Paper', r => r.url ? link(r.url, `${r.first_author} ${r.year}`) : `${r.first_author} ${r.year}`], ['What it holds', r => ({ 'people, paper not readable here': 'people, in a paper we could not use', 'counted or named only': 'names or counts it', 'counted in a review': 'a review that counts families' })[r.kind] || r.kind], ['People', r => r.people, { n: true }], ['Families', r => r.families, { n: true }], ['Written as', r => r.variant_as_printed], ['Note', r => r.note, { cls: 'soft' }]], other, { name: file('papers'), filter: false, count: false }));
  if (studies.length) out.push(make('h2', { id: 'laboratory-studies' }, 'Laboratory studies'), grid([['Paper', m => link(m.url, `${m.first_author} ${m.year}`)], ['Kind', m => m.study_kind], ['What was used', m => m.model], ['Treatment or drug tested', m => /^none/.test(m.intervention_tested) ? '' : m.intervention_tested], ['What the paper says', m => [`“${tidy(m.quote)}” `, there(m.place), m.notes && make('div', { cls: 'soft' }, m.notes)], { cls: 'quote long' }]], studies, { name: file('laboratory'), filter: false, count: false }));
  return out;
}

// ------------------------------------------------------------------ two changes side by side
const SIDES = ['#1d5fb4', '#b4530a']; // the first change and the second, always named in words too
/* One line of dots for each change, on one scale. A bar is an age given only as a range. */
function facing(title, unit, note, low, high, step, value, sides, hollow = () => false) {
  const small = narrow(), W = small ? 358 : 560, X = v => 8 + (v - low) / (high - low) * (W - 16), r = small ? 4 : 4.6, gap = small ? 8.8 : 10;
  const rows = sides.map(({ c, people }) => {
    const known = people.map(p => ({ p, v: value(p) })).filter(d => d.v).sort((a, b) => a.v[0] - b.v[0] || a.v[1] - b.v[1]), placed = [];
    for (const d of known) if (d.v[0] === d.v[1]) { const cx = X(d.v[0]); let level = 0; while (placed.some(o => o.level === level && cx - o.cx < gap)) level++; placed.push({ ...d, cx, level }); }
    return { c, known, placed, bars: known.filter(d => d.v[0] !== d.v[1]) };
  });
  if (!rows.some(r => r.known.length)) return null;
  const tall = r => 26 + Math.max(1, ...r.placed.map(d => d.level + 1)) * gap + r.bars.length * 8 + 14, H = sum(rows, tall) + 40;
  const { svg, add } = draw(W, H, `${title}. ${rows.map(r => `${r.c.name}: ${r.known.length ? r.known.map(d => uniq(d.v).join(' to ')).join(', ') : 'no value given'}`).join('. ')}`);
  for (let t = low; t <= high; t += step) { add('line', { x1: X(t), y1: 0, x2: X(t), y2: H - 40, class: 'rule' }); add('text', { x: X(t), y: H - 24, 'text-anchor': t === low ? 'start' : t === high ? 'end' : 'middle' }, String(t)); }
  let top = 0;
  rows.forEach((row, i) => {
    const base = top + tall(row) - 10 - row.bars.length * 8, words = d => `${row.c.name}: ${uniq(d.v).join(' to ')}${hollow(d.p) ? ', age at the test not given' : ''}. ${paper(d.p.paper).name}, ${d.p.id}`;
    add('text', { x: W - 8, y: top + 17, 'text-anchor': 'end', class: 'ink', style: `font-size:15px;font-weight:650;fill:${SIDES[i]}` }, `${row.c.name}${row.known.length ? '' : ': no value given'}`);
    add('line', { x1: 0, y1: base + 1, x2: W, y2: base + 1, class: 'axis' });
    for (const d of row.placed) add('circle', { cx: d.cx, cy: base - r - d.level * gap, ...dotOrRing(r, SIDES[i], hollow(d.p)), 'data-go': 'person/' + d.p.id, 'data-tip': words(d) });
    row.bars.forEach((d, j) => add('line', { x1: X(d.v[0]), y1: base + 7 + j * 8, x2: Math.max(X(d.v[1]), X(d.v[0]) + 4), y2: base + 7 + j * 8, stroke: SIDES[i], 'stroke-width': 4, 'stroke-linecap': 'round', 'data-go': 'person/' + d.p.id, 'data-tip': words(d) }));
    top += tall(row);
  });
  add('text', { x: 8, y: H - 5 }, unit);
  svg.style.minWidth = '0';
  return make('figure', {}, make('figcaption', {}, title, make('span', {}, `${rows.map(r => `${r.c.name}: given in numbers for ${r.known.length} of ${sides.find(s => s.c === r.c).people.length}`).join('. ')}.${rows.some(r => r.bars.length) ? ' A bar is an age given only as a range.' : ''}${rows.some(r => r.known.some(d => hollow(d.p))) ? ` A ring is a person whose age at the test is not given (${rows.map(r => `${r.known.filter(d => hollow(d.p)).length} with ${r.c.name}`).join(', ')}).` : ''}${note}`)), svg);
}

/* One or two values stand as they are, because nothing is in the middle of them. */
function middle(list) {
  const v = [...list].sort((a, b) => a - b), n = v.length; if (!n) return '';
  const m = n % 2 ? v[(n - 1) / 2] : (v[n / 2 - 1] + v[n / 2]) / 2;
  if (n > 1 && v[0] === v[n - 1]) return `${m} (${n} people)`;
  if (n === 2) return `${v[0]} and ${v[1]} (2 people)`;
  return n === 1 ? `${m} (one person)` : `${Math.round(m * 10) / 10} (${v[0]} to ${v[n - 1]}, ${n} people)`;
}

/* The rows of the comparison: [part, [name, first, second]...]. A row that is empty for both is left out. */
function versus(sides) {
  const row = (name, f) => [name, ...sides.map(s => f(s))], has = (list, k, f) => list.filter(p => p.analysis[k] && f(p.analysis[k])).length;
  const share = (yes, known, silent) => known ? make('span', { cls: 'share' }, make('b', {}, `${yes} of ${known}`), make('i', { 'aria-hidden': 'true' }, make('i', { style: `width:${100 * yes / known}%` })), silent > 0 && make('small', {}, `not mentioned for ${silent}`)) : '';
  const exact = s => s.people.map(range).filter(v => v && v[0] === v[1]).map(v => v[0]);
  const walks = uniq(sides.flatMap(s => s.people.map(p => p.analysis.walking).filter(w => w && w !== 'aid not stated')));
  const signs = D.mainSigns.map(([k, name]) => [name, ...sides.map(s => [has(s.people, k, v => v === 'yes'), has(s.people, k, v => v === 'yes' || v === 'no')])]).filter(r => r[1][0] || r[2][0]).sort((a, b) => b[1][0] + b[2][0] - a[1][0] - a[2][0]);
  const labs = s => D.models.filter(m => m.change === s.c.name), total = (s, k) => sum(s.c.dna, d => d[k]);
  return [
    ['Who they are', '',
      row('People here', s => { const maybe = total(s, 'repeats'), untested = s.people.filter(p => p.analysis.change_assumed === 'yes').length; return [link(`#/people?change=${encodeURIComponent(s.c.name)}`, many(s.people.length, 'person', 'people')), make('span', { cls: 'soft' }, [maybe && `, ${maybe} may be the same person as another`, untested && `, ${untested} was not tested`].filter(Boolean).join(''))]; }),
      row('Families and papers', s => `${many(total(s, 'families'), 'family', 'families')}, ${many(uniq(s.people.map(p => p.paper)).length, 'paper')}`),
      row('Paper with the most people', s => { const [id, n, whom] = s.c.from[0]; return [cite(id), `, ${n} of ${s.people.length}`, whom && make('span', { cls: 'soft' }, `: ${whom}`)]; }),
      row('Carriers without signs', s => String(total(s, 'well'))),
      row('New in the family (de novo)', s => { const kin = Object.values(D.families).filter(f => f.change === s.c.name), n = kin.filter(f => NEW_IN.includes(f.de_novo)).length; return n ? `${n} of ${many(kin.length, 'family', 'families')}` : 'not reported'; }),
      row('Disease in the papers, by closest standard name', s => listOf(p => p.change === s.c.name ? [p.analysis.disease].filter(Boolean) : []).map(([name, n]) => make('div', {}, `${name} (${n})`)))],
    ['When it began', 'Ages in years, for people with signs. The middle value counts only those whose paper gives one age.',
      row('One age given: middle age, lowest and highest', s => middle(exact(s))),
      ...['Only a range given', 'Only a word given', 'Not given'].flatMap((words, i) => sides.some(s => s.c.began[i + 1]) ? [row(words, s => s.c.began[i + 1] ? many(s.c.began[i + 1], 'person', 'people') : 'nobody')] : []),
      row('The illness that began then', s => listOf(p => p.change === s.c.name ? [p.analysis.onset_is_of].filter(Boolean) : []).map(([illness, n]) => make('div', {}, `${illness} (${n})`))),
      ...Object.keys(ONSET).map(k => row(cap(ONSET[k][1].replace(/^at /, '')), s => share(has(s.people, 'onset_group', v => v === k), has(s.people, 'onset_group', v => ONSET[v])))) ],
    ['How they walk', 'Out of those whose paper says how they walk.',
      ...walks.sort().map(w => row(cap(w), s => share(has(s.people, 'walking', v => v === w), has(s.people, 'walking', v => v !== 'aid not stated'))))],
    ['Signs', `Out of those whose paper says whether they have it. ${D.notes.silence}`,
      ...signs.map(([name, ...found]) => [name, ...found.map(([yes, known], i) => share(yes, known, sides[i].people.length - known))])],
    ['Nerve tests and severity', `Middle value, with the lowest and the highest in brackets, and n for the number of people. One or two numbers stand as they are. ${D.notes.speeds} ${D.notes.scores}`,
      ...D.results.map((name, k) => row(name, s => (s.c.nerves[k + 1] || '').replace(/^—$/, '')))],
    ['The change itself', '',
      row('DNA', s => s.c.dna.map(d => make('div', {}, d.dna || `printed as ${d.printed}`))), row('Protein', s => s.c.protein === 'NR' ? '' : s.c.protein), row('Kind', s => cap(s.c.kind)), row('Place in the protein', s => `${cap(s.c.region)}, position ${s.c.codon} of 543`),
      row('ClinVar', s => s.c.dna.map(d => make('div', {}, d.vcv ? link(`https://www.ncbi.nlm.nih.gov/clinvar/variation/${d.vcv}/`, cap(d.class)) : cap(d.class)))),
      row('Laboratory studies', s => { const n = uniq(labs(s).map(m => m.pmid)).length; return n ? link(`${at('change', s.c.name)}?at=laboratory-studies`, `${many(n, 'paper')}: ${uniq(labs(s).map(m => m.study_kind)).join(', ')}`) : 'none found'; })],
  ].map(([part, note, ...rows]) => [part, note, rows.filter(([, ...cells]) => cells.some(c => Array.isArray(c) ? c.length : c))]).filter(([, , rows]) => rows.length);
}

/* The change that most people here carry, or the next one if that is asked for already. */
const partner = name => [...SEEN].map(c => [c, COUNTED.filter(p => p.change === c.name).length]).sort((a, b) => b[1] - a[1]).map(([c]) => c.name).find(n => n !== name);
const COMPARED = SEEN.filter(c => COUNTED.some(p => p.change === c.name));

function comparePage(_, asked) {
  const known = k => { const text = asked.get(k), c = text && (D.changes[text] || CHANGES.find(x => x.find.some(n => norm(n) === norm(text)))); return c && COMPARED.includes(c) ? c.name : ''; };
  const missing = ['a', 'b'].map(k => asked.get(k)).filter((v, i) => v && !known('ab'[i]));
  const state = { a: known('a') || (known('b') === 'N98S' ? partner('N98S') : 'N98S') }; state.b = known('b') || partner(state.a);
  const body = make('div', { cls: 'versus-all' });
  const show = () => {
    const sides = [state.a, state.b].map(name => ({ c: D.changes[name], people: COUNTED.filter(p => p.change === name) })), same = state.a === state.b;
    history.replaceState(history.state, '', `#/compare?${new URLSearchParams(state)}`);
    document.title = `${state.a} and ${state.b} compared | CMT2E evidence`; say(same ? 'Choose two different changes' : `${state.a} and ${state.b}`);
    if (same) { body.replaceChildren(make('p', { cls: 'note' }, 'That is the same change twice. Choose another one to compare it with.')); return; }
    const plots = [facing('Age when it began', 'Years', '', 0, 70, 10, range, sides), facing('Motor speed in the median nerve of the arm', 'Metres per second', YOUNG, 10, 60, 10, armSpeed, sides, undated)].filter(Boolean);
    const few = sides.filter(s => s.people.length < 5), related = sides.filter(s => Object.values(D.families).some(f => f.change === s.c.name && f.shared_ancestor === 'likely'));
    const head = () => make('tr', {}, make('td', {}), sides.map((s, i) => make('th', { scope: 'col', style: `border-color:${SIDES[i]}` }, link(at('change', s.c.name), s.c.name))));
    body.replaceChildren(
      make('p', { cls: 'note' }, 'A difference here is a lead, not a proof. Papers choose whom they describe and what they measure.', few.length ? ` Only ${few.map(s => `${many(s.people.length, 'person is', 'people are')} here with ${s.c.name}`).join(', and ')}.` : '', related.length ? ` Most families with ${related.map(s => s.c.name).join(' and ')} are probably related to each other.` : ''),
      make('div', { cls: 'pair' }, plots),
      make('table', { cls: 'versus' }, make('caption', { cls: 'unseen' }, `${state.a} and ${state.b}, side by side`), make('thead', {}, head()),
        versus(sides).map(([part, note, rows]) => make('tbody', {}, make('tr', { cls: 'part' }, make('th', { colspan: 3, scope: 'rowgroup' }, make('h2', {}, part), note && make('p', { cls: 'soft small' }, note))),
          rows.map(([name, ...cells]) => make('tr', {}, make('th', { scope: 'row' }, name), cells.map(c => make('td', {}, !c || (Array.isArray(c) && !c.length) ? make('span', { cls: 'soft' }, 'not given') : c))))))),
      make('div', { cls: 'actions' }, make('button', { type: 'button', on: { click: () => save(`NEFL-${[state.a, state.b].map(n => n.replace(/\*/g, 'ter').replace(/\W+/g, '_')).join('-and-')}-people.csv`, peopleCsv(sides.flatMap(s => s.people))) } }, 'Download both groups (CSV)'), copyButton('Copy a link to this comparison', () => onSite(location.hash))));
  };
  const pick = (k, label) => { const s = make('select', { on: { change: e => { state[k] = e.target.value; show(); } } }, COMPARED.map(c => make('option', { value: c.name }, `${c.name} (${many(COUNTED.filter(p => p.change === c.name).length, 'person', 'people')})`))); s.value = state[k]; return make('label', {}, label, s); };
  setTimeout(show);
  return [make('h1', {}, 'Compare two gene changes'), make('p', { cls: 'lead' }, 'Choose two changes, and see the people who carry them side by side. In the charts, each dot is one person. Choose a dot to open that person’s record.'),
    missing.length > 0 && make('p', { cls: 'note' }, `Nobody described here carries ${missing.join(' or ')}, so there is nothing to compare. Another change is shown instead.`),
    make('div', { cls: 'tools filters two' }, pick('a', 'First change'), pick('b', 'Second change')), body];
}

function signTables(list, sought = []) {
  const count = (k, f) => list.filter(p => p.analysis[k] && f(p.analysis[k])).length;
  const main = D.mainSigns.map(([k, name]) => [name, count(k, v => v === 'yes'), count(k, v => v === 'no')]).filter(r => r[1] || r[2]).sort((a, b) => b[1] - a[1] || b[2] - a[2]);
  const reflexes = [['knee_reflexes', 'Knee reflexes'], ['ankle_reflexes', 'Ankle reflexes']].map(([k, name]) => [name, ['absent', 'reduced', 'normal', 'brisk'].map(w => [w, count(k, v => v === w)]).filter(r => r[1])])
    .filter(r => r[1].length).map(([name, found]) => `${name}: ${found.map(([w, n]) => `${w} in ${n}`).join(', ')}.`);
  const terms = new Map();
  for (const p of list) for (const [id, label, status] of D.signs[p.id] || []) { const t = terms.get(id) || { id, label, present: new Set(), absent: new Set() }; if (t[status]) t[status].add(p.id); terms.set(id, t); }
  const all = [...terms.values()].filter(t => t.present.size || t.absent.size).sort((a, b) => b.present.size - a.present.size || b.absent.size - a.absent.size);
  if (!main.length && !all.length) return null;
  return [make('p', { cls: 'soft' }, [D.notes.silence, ...sought].join(' ')), main.length ? grid([['Sign', r => r[0]], ['Has it', r => r[1], { n: true }], ['Said not to', r => r[2], { n: true }], ['Paper silent', r => list.length - r[1] - r[2], { n: true }]], main, { bare: true }) : null,
    reflexes.length ? make('p', {}, reflexes.join(' ')) : null,
    all.length ? make('details', { open: !main.length }, make('summary', {}, `Every sign in standard terms (${all.length}, Human Phenotype Ontology)`), make('p', { cls: 'soft small' }, 'As the papers word them, so one person can stand under a broad term and a narrow one.'),
      grid([['Term', t => t.label], ['Number', t => make('a', { href: `https://hpo.jax.org/browse/term/${t.id}` }, t.id)], ['Has it', t => t.present.size, { n: true }], ['Said not to', t => t.absent.size, { n: true }]], all, { bare: true })) : null];
}

function personPage(id) {
  const p = D.people.find(x => x.id === id);
  if (!p) return [make('h1', {}, 'No such person'), make('p', {}, `There is no record ${id}. It may have been removed or renumbered. `, link('#/people', 'See everyone'), '.')];
  const r = p.printed, a = p.analysis, c = D.changes[p.change], source = paper(p.paper), kin = D.families[a.family_key] || {};
  const compared = D.compared[id] || [], self = compared.filter(d => d.verdict !== 'different people').flatMap(d => d.others);
  const family = D.people.filter(x => x !== p && x.analysis.family_key === a.family_key && !self.includes(x.id)), same = D.people.filter(x => x.change === p.change), i = same.indexOf(p);
  const dna = c && (c.dna.find(d => d.id === a.variant_id) || {}).dna, known = r.classification_normalised && r.classification_normalised !== 'other scale' && norm(r.classification_normalised) !== norm(r.variant_classification_reported);
  const also = list => list.flatMap((t, j) => [j ? ', ' : '', link(at('person', t), t)]);
  const rows = list => make('dl', { cls: 'said' }, list.filter(x => x[1] && x[1].length !== 0).flatMap(([k, v]) => [make('dt', {}, k), make('dd', {}, v)]));
  const parts = s => s && (s.split('; ').length > 2 ? make('ul', { cls: 'columns' }, s.split('; ').map(x => make('li', {}, x))) : s);
  const start = spots(id, 'person')[0], exact = start && start[1].includes(':~:text=');
  const second = r.second_variant_id && CHANGES.find(x => x.dna.some(d => d.id === r.second_variant_id));
  const issue = `${D.repo}/issues/new?template=mistake.yml&title=${encodeURIComponent(`Possible mistake in ${p.id}`)}&record=${encodeURIComponent(`${p.id} (${p.change}, ${source.name})`)}`;
  const out = [
    make('div', { cls: 'name person', 'data-title': `${p.change} in ${source.name}, ${r.individual_label || p.id}` }, make('div', {}, make('h1', {}, `${c ? p.change : 'A person'} in ${source.name}`),
      make('p', {}, `${[!c && 'The paper does not name the NEFL change', dna && dna !== p.change && dna, a.zygosity, r.affected === 'no' && 'no signs of the disease'].filter(Boolean).join(', ')}${r.individual_label ? `. The paper calls this person “${r.individual_label}”.` : ''}`.replace(/^\. /, '')), make('p', { cls: 'soft small' }, `Record ${p.id}`)),
      make('div', { cls: 'next' }, same[i - 1] && make('a', { cls: 'button', href: at('person', same[i - 1].id) }, '‹ Previous'), same[i + 1] && make('a', { cls: 'button', href: at('person', same[i + 1].id) }, 'Next ›'))),
    self.length > 0 && make('p', { cls: 'note' }, p.repeat === 'sure' ? REPEAT.sure : compared.some(d => d.verdict === 'same person') ? 'This person is also in another paper here, and is counted only once.' : REPEAT.maybe, ' See ', also(uniq(self)), '.'),
    a.change_assumed === 'yes' && make('p', { cls: 'note' }, 'The paper says that this person was not tested for the change. It still counts the person as a carrier.'),
    make('div', { cls: 'actions' }, source.url && make('a', { cls: 'button', href: treeOnly(p) ? D.trees[a.family_key].link : exact ? start[1] : source.url }, treeOnly(p) ? 'Open the family tree in the paper' : exact ? 'Open the paper at this person' : 'Open the paper'), make('a', { cls: 'button', href: issue, title: 'Opens a form on GitHub, where a free account is needed' }, 'Report a mistake'), p.counted && make('a', { cls: 'button', href: '#/check?card=' + p.id }, 'Check this record'), copyButton('Copy link', () => `${location.origin}${location.pathname}${at('person', p.id)}`)),
    make('h2', {}, 'The person and the disease'),
    rows([['Sex', a.sex], ['Country', a.country && `${a.country}${a.country_known_from === 'person' ? '' : ' (where the paper’s patients come from)'}`], ['Ancestry', r.ancestry], ['Age when it began', began(p) && (num(began(p)) !== null ? `${began(p)} years` : began(p))], ['First sign', r.first_symptom], ['Age when examined', r.age_at_exam_years && `${r.age_at_exam_years} years`], ['Age when last seen', r.age_at_last_followup_years && `${r.age_at_last_followup_years} years`], ['Age at death', r.deceased_age],
      ['Diagnosis in the paper', r.phenotype_reported], ['Type of nerve disease', r.neuropathy_type_reported], ['Walking', !D.walking[id] && r.ambulation], ['Hearing', r.hearing_loss], ['Brain and spinal cord', r.cns_involvement], ['MRI of the brain', a.brain_mri], ['What was found', parts(r.features)], ['Note', r.notes]]),
    make('h2', {}, 'The gene and the family'),
    rows([['NEFL change', c ? [link(at('change', p.change), p.change), dna && dna !== p.change ? `, ${dna}` : ''] : 'not named'], ['Copies changed', r.zygosity], ['Second NEFL change', second && link(at('change', second.name), second.name)], ['Other genes', r.other_genetic_findings], ['Inheritance in the paper', r.inheritance_reported], ['What the paper calls the change', r.variant_classification_reported && `${r.variant_classification_reported}${known ? ` (meaning ${r.classification_normalised})` : ''}`], ['Parents related', r.consanguinity], ['Place in the family', [r.proband === 'yes' ? 'first person seen in the family' : '', r.relationship].filter(Boolean).join(', ')],
      ['New in the family (de novo)', kin.de_novo && [kin.de_novo, kin.de_novo_quote && inQuotes(kin.de_novo_quote, kin.de_novo_place)]], ['Goes with the disease (segregation)', kin.segregation && [kin.segregation, kin.segregation_quote && inQuotes(kin.segregation_quote, kin.segregation_place)]], ['One shared ancestor with other families', kin.shared_ancestor && [kin.shared_ancestor, kin.shared_ancestor_quote && inQuotes(kin.shared_ancestor_quote, kin.shared_ancestor_place)]], ['About the family', kin.notes], ['Relatives here', family.flatMap((f, j) => [j ? ', ' : '', link(at('person', f.id), f.printed.individual_label || f.id)])]]),
  ];
  if (D.trees[a.family_key]) out.push(make('h3', {}, 'The family tree'), pedigree(a.family_key, id), make('p', { cls: 'soft small' }, HOW_TO_READ()));
  const scores = D.scores[id]; if (scores) out.push(make('h2', {}, 'Scores'), rows(scores.map(([scale, value, visit, where, version, k]) => [scale === 'CMTNS' ? 'CMTNS, version not named' : scale, [sourced(id, 'scores', k, value), visit ? ` (${visit})` : '', make('div', { cls: 'soft small' }, [cap(where.replace(/^the supplementary file [^,]+, /, 'supplement, ')), version && version.replace(/^Not named/, 'The paper does not name the version')].filter(Boolean).join('. ') + '.')]])), inPaper(id, 'scores'));
  const walks = D.walking[id]; if (walks) out.push(make('h2', {}, 'Walking'), rows(walks.map(([what, words, , note, k]) => [what, [sourced(id, 'walking', k, cap(words)), note && make('div', { cls: 'soft small' }, note)]])), ...uniq(walks.map(w => w[2]).filter(Boolean)).map(q => inQuotes(q)), inPaper(id, 'walking'));
  if (D.nerves[id]) out.push(make('h2', {}, 'Nerve tests'), ...nerveTables(D.nerves[id], id), inPaper(id, 'nerves'));
  if (D.strength[id]) out.push(make('h2', {}, 'Muscle strength'), make('p', { cls: 'soft' }, D.strength[id].some(s => s[4].startsWith('steps')) ? 'The paper gives steps that it defines by grades from 0 to 5.' : 'From 0 (no movement) to 5 (normal).'), pivot(D.strength[id].map(([limb, part, side, grade, , note, k]) => [`${limb}, ${part}`, side || 'side not given', sourced(id, 'strength', k, grade + (note ? ' *' : ''))]), 'Muscles'), ...uniq(D.strength[id].map(s => s[5]).filter(Boolean)).map(n => make('p', { cls: 'soft small' }, '* ' + n)), inPaper(id, 'strength'));
  if (D.imaging[id]) for (const [scan, list] of group(D.imaging[id], x => x[0])) out.push(make('h2', {}, `MRI${list[0][1] ? ` at age ${list[0][1]}` : ''}`), ...[...group(list, x => `${cap(x[2])}: ${x[6]}${x[8] && x[8] !== 'grade' ? ', ' + x[8] : ''}`)].flatMap(([title, some]) => [make('h3', {}, title), pivot(some.map(x => [x[4], `${x[3]}, ${x[5]}`, x[7]]), 'Structure')]));
  if (D.biopsies[id]) out.push(make('h2', {}, 'Biopsies'), rows(D.biopsies[id].map(([site, tissue, age, found, quote, k]) => [cap([site, tissue].filter(Boolean).join(' ')) + (age ? `, age ${age}` : ''), [found, inQuotes(quote, spots(id, 'biopsies')[k])]])));
  if (D.blood[id]) out.push(make('h2', {}, 'Blood tests'), rows(D.blood[id].map(([test, value, unit, normal, raised, k]) => [cap(test), [sourced(id, 'blood', k, [value, unit].filter(Boolean).join(' ') || 'result not given'), normal ? ` (normal ${normal})` : '', raised === 'yes' ? ', raised' : raised === 'no' ? ', not raised' : '']])), inPaper(id, 'blood'));
  const seen = D.pictures.filter(v => v.people.includes(id));
  if (seen.length) out.push(make('h2', {}, 'Pictures and videos in the paper'), rows(seen.map(v => [cap(v.kind), [`${v.shows}. `, link(v.link, `Open ${v.name}`), !v.sure && make('div', { cls: 'soft small' }, 'The paper does not say who of the family is shown.'), v.sure && v.note && make('div', { cls: 'soft small' }, v.note)]])));
  if (D.signs[id]) out.push(make('h2', {}, 'Signs in standard terms'), rows([['Has', signChips(id, 'present')], ['Said not to have', signChips(id, 'absent')]]), p.counted && make('p', { cls: 'soft small' }, 'For genetics software, the signs, the disease and the gene change are also in ', link(`${D.repo}/blob/main/phenopackets/${id}.json`, 'a Phenopacket file'), '.'));
  if (compared.length) out.push(make('h2', {}, 'Is this person also someone else here?'), ...compared.map(d => make('div', {}, make('h3', {}, `${d.papers}: ${d.verdict}`), make('p', {}, d.evidence), d.settle && make('p', {}, `What would settle it: ${d.settle.charAt(0).toLowerCase() + d.settle.slice(1)}.`), make('p', { cls: 'soft small' }, 'Compared with ', also(d.others), '.'))));
  out.push(make('h2', {}, 'Where it says so'), r.quote && make('blockquote', {}, tidy(r.quote)), inPaper(id, 'person'), make('p', {}, source.url ? link(source.url, `${source.name}: ${source.title}`) : source.name, source.journal ? ` ${source.journal}.` : ''),
    make('p', { cls: 'soft small' }, 'The quote places this person in the paper. Most links under “In the paper” open it at the exact words and highlight them. ' + (treeOnly(p) ? 'Only the family tree shows this person. Two AI models read it separately and agreed.' : 'Two separate AI readings were compared, and differences were settled against the text.') + (a.verified === 'yes' ? ' A person has checked the whole record.' : +a.facts_checked ? ` A person has checked ${many(+a.facts_checked, 'fact')} of this record so far.` : ' A person has not checked this record yet.')));
  return out;
}
const signChips = (id, status) => D.signs[id].filter(s => s[2] === status).flatMap(([hp, label], j) => [j ? ', ' : '', make('a', { href: `https://hpo.jax.org/browse/term/${hp}`, title: hp }, label)]);

/* rows: [row name, column name, value] */
function pivot(cells, corner) {
  const columns = uniq(cells.map(c => c[1])), lines = [...group(cells, c => c[0])];
  return grid([[corner, ([name]) => cap(name)], ...columns.map(col => [cap(col), ([, list]) => list.filter(c => c[1] === col).flatMap((c, j) => [j ? ', ' : '', c[2]]), { n: true }])], lines, { bare: true });
}

const SILENT = /^(a|nr \((no response|non-reactive)\)|- \(absent\))$/i; // the ways a paper prints that a nerve gave no response
function nerveTables(list, id) {
  const SHORT = { 'motor nerve conduction velocity': 'Motor speed', 'sensory nerve conduction velocity': 'Sensory speed', CMAP: 'Motor response (CMAP)', SNAP: 'Sensory response (SNAP)', 'distal latency': 'Delay at the end (distal latency)' };
  const ORDER = Object.values(SHORT), place = x => (ORDER.findIndex(o => x.startsWith(o)) + 99) % 99, head = ([, , , , measure, , , , unit]) => (SHORT[measure] || cap(measure.replace(/^other[:,] /, ''))) + (unit ? ', ' + unit : '');
  const cell = ([, , , , , site, segment, value, , k]) => [sourced(id, 'nerves', k, SILENT.test(value) ? 'no response' : value), site || segment ? make('span', { cls: 'soft' }, ' ' + [site, segment].filter(Boolean).join(', ')) : ''];
  return [...group(list, e => e[0])].flatMap(([, some], j, all) => {
    const age = uniq(some.map(e => e[1]).filter(Boolean)), columns = uniq(some.map(head)).sort((x, y) => place(x) - place(y)), lines = [...group(some, e => [e[2], e[3]].filter(Boolean).join(', '))];
    return [all.length > 1 || age.length ? make('h3', {}, `${all.length > 1 ? `Test ${j + 1}` : 'Tested'}${age.length ? ` at age ${age.join(' and ')}` : ', age not given'}`) : '',
      grid([['Nerve', ([name]) => cap(name)], ...columns.map(col => [col, ([, es]) => es.filter(e => head(e) === col).map((e, k) => [k ? '; ' : '', cell(e)]), { n: true }])], lines, { bare: true })];
  });
}

const codon = p => (D.changes[p.change] || { codon: 999 }).codon;
/* What the box for a word looks through: the words of the record, the names of the signs that this person has, and other names of the change and the country. */
const record = p => [p.id, p.change, paper(p.paper).name, ...Object.values(p.printed), ...Object.values(p.analysis), ...D.mainSigns.filter(([k]) => hasSign(p, k)).flatMap(([k, name]) => [name, ...(ALSO[k] || [])]),
  ...(D.signs[p.id] || []).filter(s => s[2] === 'present').flatMap(s => [s[1], ...(TERMS[s[1]] || [])]), ...((D.changes[p.change] || {}).find || []), ...(p.analysis.country || '').split('; ').flatMap(x => OTHER_NAMES[x] || [])].join('\n');
function peoplePage(_, asked) {
  const state = Object.fromEntries(['q', 'change', 'sign', 'disease', 'type', 'onset', 'walks', 'country', 'has', 'sex', 'paper', 'denovo', 'repeats'].map(k => [k, asked.get(k) || '']));
  const words = new Map(), TESTS = {
    q: (p, v) => v.toLowerCase().split(/\s+/).every(w => (words.get(p) || words.set(p, record(p).toLowerCase()).get(p)).includes(w)),
    change: (p, v) => p.change === v, sign: hasSign, type: (p, v) => p.analysis.neuropathy_group === v, disease: (p, v) => p.analysis.disease === v, onset: (p, v) => (p.analysis.onset_group || 'not given') === v, walks: (p, v) => p.analysis.walking === v,
    country: (p, v) => (p.analysis.country || '').split('; ').includes(v), has: (p, v) => p.has.includes(v), sex: (p, v) => p.analysis.sex === v, paper: (p, v) => p.paper === v, denovo: (p, v) => (D.families[p.analysis.family_key] || {}).de_novo === v,
  };
  const table = make('div', { cls: 'tight' }), count = make('strong'), hint = make('p', { cls: 'soft small', hidden: true });
  const pool = () => D.people.filter(p => (p.counted || state.repeats) && Object.entries(TESTS).every(([k, f]) => !state[k] || f(p, state[k])));
  const refresh = () => {
    const list = pool().sort((a, b) => codon(a) - codon(b) || a.change.localeCompare(b.change) || paper(a.paper).name.localeCompare(paper(b.paper).name)), asks = new URLSearchParams(Object.entries(state).filter(([, v]) => v)).toString();
    history.replaceState(history.state, '', '#/people' + (asks ? '?' + asks : ''));
    count.textContent = state.repeats ? `${many(list.length, 'row')}, people counted twice included` : `${list.length} of ${many(COUNTED.length, 'person', 'people')}`; say(count.textContent);
    const sign = state.q && !state.sign && signCalled(state.q), others = Object.entries(state).filter(([k, v]) => v && k !== 'q');
    hint.hidden = !sign; hint.replaceChildren(...(sign ? ['This finds the words anywhere in a record, also where the paper says that someone does not have the sign. To see only the people who have it: ', link(`#/people?${new URLSearchParams([...others, ['sign', sign[0]]])}`, sign[1]), '.'] : []));
    const buttons = [count,
        make('button', { type: 'button', on: { click: () => save('cmt2e-people.csv', peopleCsv(list)) } }, 'Download these people (CSV)'), list.some(p => D.nerves[p.id]) && make('button', { type: 'button', on: { click: () => save('cmt2e-nerve-tests.csv', nerveCsv(list)) } }, 'Download their nerve tests (CSV)')].filter(Boolean);
    table.replaceChildren(...(list.length && narrow() ? [make('div', { cls: 'tools' }, buttons), ...peopleBlocks(list, true)] : [list.length ? grid([['Change', p => D.changes[p.change] ? link(at('change', p.change), p.change) : 'not named', { sort: codon }], ...PERSON_COLUMNS], list, { trim: true, go: p => 'person/' + p.id, filter: false, count: false, label: '', tools: buttons })
      : make('p', {}, 'Nobody here fits all of that. Take one filter away to see more.')]));
    sideways(table);
  };
  const choice = ([v, w]) => Array.isArray(w) ? make('optgroup', { label: v }, w.map(choice)) : make('option', { value: v }, w);
  const pick = (key, label, options, any = 'any') => { const s = make('select', { on: { change: e => { state[key] = e.target.value; refresh(); } } }, make('option', { value: '' }, any), options.map(choice)); s.value = state[key]; return make('label', {}, label, s); };
  const counted = (list, name = x => x) => list.map(([v, n]) => [v, `${name(v)} (${n})`]);
  const text = make('input', { type: 'search', value: state.q, placeholder: 'Any word in the record', on: { input: e => { state.q = e.target.value.trim(); refresh(); } } });
  const one = f => listOf(p => [f(p)].filter(Boolean));
  const less = ['disease', 'type', 'has', 'country', 'sex', 'denovo', 'repeats'], bar = make('div', { cls: 'tools filters' }, make('label', {}, 'Word', text), pick('change', 'Change', counted(listOf(p => D.changes[p.change] ? [p.change] : []))), pick('sign', 'Sign', [['Main signs, however the paper words them', counted(D.mainSigns.map(([k]) => [k, COUNTED.filter(p => hasSign(p, k)).length]).sort((a, b) => b[1] - a[1]), k => GROUPED[k])], ['Every sign, in standard terms (HPO)', counted(SIGNS)]]), pick('onset', 'Began', [...Object.keys(ONSET), 'not given'].map(k => [k, `${ONSET[k] ? ONSET[k][1].replace('before age', 'before').replace(/^at /, '') : k} (${COUNTED.filter(p => (p.analysis.onset_group || 'not given') === k).length})`])), pick('walks', 'Walks', counted(one(p => p.analysis.walking))), make('button', { type: 'button', on: { click: () => { location.hash = '#/people'; if (location.hash === '#/people') render(); } } }, 'Clear'),
    make('details', { cls: 'less', open: less.some(k => state[k]) }, make('summary', {}, 'More filters'), make('div', { cls: 'tools filters' }, pick('disease', 'Name of the disease', counted(DISEASES)), pick('type', 'Type of nerve disease', counted(one(p => p.analysis.neuropathy_group))), pick('has', 'Has results for', counted(listOf(p => p.has), h => HAS[h])), pick('country', 'Country', counted(COUNTRIES)), pick('sex', 'Sex', counted(one(p => p.analysis.sex))), pick('denovo', 'New in the family', counted(one(p => (D.families[p.analysis.family_key] || {}).de_novo))), pick('repeats', 'People counted twice', [['yes', 'shown']], 'left out'))));
  setTimeout(refresh);
  return [make('h1', {}, 'People'), make('p', { cls: 'lead' }, 'Everyone described one by one, with one row each. Choose a row to see all that the paper says about that person.'),
    state.paper && make('p', {}, `Only people from ${paper(state.paper).name}: ${paper(state.paper).title} `, paper(state.paper).url && link(paper(state.paper).url, 'Open the paper'), '. ', link('#/people', 'Show everyone'), '.'), bar, hint, table,
    !narrow() && COLUMNS_NOTE()];
}

function searchPage(_, asked) {
  const text = asked.get('q') || '', all = search(text), kinds = group(all, e => e.kind);
  return [make('h1', {}, `Results for “${text}”`), finder(make('form', { cls: 'find big-find', role: 'search' }), true, text), all.length ? null : notFound(text),
    ...[...kinds].flatMap(([kind, list]) => [make('h2', {}, `${{ Country: 'People by country', Person: 'People', 'Laboratory study': 'Laboratory studies', 'Patient group': 'Where patients were tested' }[kind] || kind + 's'} (${list.length})`), make('ul', {}, list.slice(0, 40).map(e => make('li', {}, link(goTo(e, text), e.label), `: ${e.detail}`))), list.length > 40 && make('p', { cls: 'soft' }, `and ${list.length - 40} more. A longer search word will narrow it down.`)])];
}

const CITE = () => `Beron J. CMT2E evidence: published people with NEFL changes (version ${D.version}) [data set]. Zenodo. 2026. https://doi.org/${D.doi}`;
// Where the papers came from, and on what terms. The numbers come from sources.csv and not-included.csv.
function permission() {
  const all = Object.values(D.papers), used = all.filter(p => p.licence), open = used.filter(p => p.licence.startsWith('CC')).length, left = all.filter(p => p.closed === 'excluded on rights grounds').length;
  const point = (says, ...more) => make('li', {}, make('strong', {}, says), ' ', ...more);
  return [make('h2', { id: 'permission' }, 'Only what we are allowed to use'), make('p', {}, 'The terms of every paper here were checked. This is what we did, and what we did not do.'), make('ul', {},
    point('Every paper used allows it.', `Of the ${used.length} papers, ${open} have a Creative Commons licence. The other ${used.length - open} have a notice in PubMed Central that allows text mining. The terms of each one are in `, link(`${D.repo}/blob/main/data/sources.csv`, 'the list of sources'), '.'),
    point('When the terms did not allow it, or were not clear, we left the paper out.', `That is ${left} papers, although most of them are free to read. `, link('#/papers', 'They are listed'), '.'),
    point('No paper behind a subscription was read.', 'For those, only what the free abstract says is used, and it is marked.'),
    point('The papers and their pictures are not copied here.', 'What is here is facts and short quotes, with a link to the paper each one came from.'),
    point('Only published cases are here.', 'There are no private medical records, and nobody’s unpublished details.'),
    point('We say what AI did.', D.human.warns)),
    make('p', {}, 'If you hold the rights to a paper and see a problem, ', link(MAIL, 'email me'), ' and it will be dealt with.')];
}

function aboutPage() {
  return [make('h1', {}, 'About this page'),
    whyBuilt(),
    make('p', { cls: 'lead' }, `What has been published about people with NEFL changes is spread over more than a hundred papers, and it is hard to find by name. A PubMed search for “CMT2E” finds only ${D.pubmed.CMT2E} of the ${D.pubmed.papers} papers behind the people with signs here, and one for “NEFL” finds ${D.pubmed.NEFL}. This page puts it in one place, one row for each person, with the paper behind every value.`),
    ...permission(),
    make('h2', {}, 'How it was made'), make('p', {}, `AI models read every paper with people in it twice, separately, and settled the differences against the paper. Then everyone had one more check: a third reading by a stronger model, or a comparison with a separate copy of the printed tables. The exception is ${COUNTED.filter(p => p.printed.read_from_tree === 'whole row').length} people who are only in family trees, which two different models read separately. Scripts check that every quote stands word for word in its paper.`),
    make('p', {}, 'More on ', link(`${D.repo}/blob/main/METHODS.md`, 'how it was made'), ' and ', link(`${D.repo}/blob/main/accuracy/README.md`, 'what the checks found'), '. On 25 December 2026, an AI of another company audited it, and ', link(`${D.repo}/blob/main/METHODS.md#10-an-audit-from-outside`, 'this is what came of it'), '.'),
    make('p', {}, `New papers are looked for about once a month. The last search was on ${D.searched}.`),
    make('h2', {}, 'What to be careful about'), make('ul', {}, make('li', {}, make('strong', {}, `${D.human.who} checked ${D.human.facts} facts so far, and ${D.human.whole ? many(D.human.whole, 'whole record') : 'no whole records yet'}.`), ' Scripts check that every quote stands in its paper, but that does not show that a value was read correctly. Open the paper before you rely on one.'), make('li', {}, `It is only part of what has been published. A 2017 review counted ${D.review.people} people up to July 2016. Only ${D.review.here} of the people here come from papers of those years or from that review, because most of the older papers are not open for reuse. `, link('#/papers', 'They are listed'), '.'), make('li', {}, 'Papers pick unusual patients, and relatives are related cases. The numbers here are not rates.'), make('li', {}, 'A dash means that the paper does not say. It never means no.'), make('li', {}, 'This is not medical advice, and it does not say whether a change causes disease.'), make('li', {}, 'More in ', link(`${D.repo}/blob/main/LIMITATIONS.md`, 'LIMITATIONS.md'), '.')),
    make('h2', { id: 'counting' }, 'How people are counted'), make('p', {}, 'The number depends on the rule:'), grid([['Counted', r => cap(r[0])], ['Number', r => r[1], { n: true }]], D.counting, { bare: true }),
    make('p', {}, `So ${D.counting.at(-1)[1]} to ${COUNTED.length} shows what the rule does to the count. It is not a margin of error, and the true number can lie outside it, because a repeat that the papers give no sign of would not have been noticed. The Remark column in a list of people says whom someone may repeat.`),
    make('p', {}, `The list of laboratory work has ${D.tally['laboratory entries']} entries from ${D.tally['laboratory papers']} papers: one for each change and each kind of model that a paper studied.`),
    make('h2', { id: 'close-to-you' }, 'If you or someone close to you has CMT2E'), make('p', {}, 'The people here are the ones whom doctors chose to write about, and those are often the unusual or the more severe ones. They do not show how the disease will go for you or your family. Questions about your own results belong with your doctor or a genetic counsellor.'),
    make('h2', {}, 'Download it'), downloads(' '), make('p', {}, 'Every column is explained in ', link(`${D.repo}/blob/main/SCHEMA.md`, 'SCHEMA.md'), '. The changes before each version are in ', link(`${D.repo}/blob/main/CHANGELOG.md`, 'CHANGELOG.md'), '.'),
    make('h2', { id: 'cite' }, 'How to cite it'), make('blockquote', {}, CITE()), copyButton('Copy the citation', CITE), make('p', {}, 'The DOI always leads to the newest version. ', link(`https://doi.org/${D.doi}`, 'Zenodo'), ' keeps a copy of each release.'), make('p', {}, 'Please cite the papers too. They did the work with patients.'),
    make('h2', {}, 'Help to make it better'), make('p', {}, 'You can report a mistake, suggest a paper, ask for a feature, or check some of it against the papers. ', link('#/contribute', 'All the ways to contribute'), '.'),
    make('h2', { id: 'visits' }, 'How visits are counted'), make('p', {}, 'This page counts visits, to learn what is useful here. It keeps the parts of the page that are opened, the time, the site you came from, your time zone, the kind of device, how long the page was open, and clicks on the video, downloads and links. There are no cookies. The counter does not store your name, your internet address or the words you search for. Which gene change was opened is kept only as a total for each day, apart from the visits.'),
    make('p', {}, 'The counts are on the website of Josh Beron, who built this. No outside counting service is used. A browser that asks not to be tracked is not counted. ', link('?count=off#/about?at=visits', 'Do not count this browser'), '.'),
    make('h2', {}, 'Reuse'), make('p', {}, 'The dataset is free to use, share and change under ', link('https://creativecommons.org/licenses/by/4.0/', 'CC BY 4.0'), ', with credit. The short quotes belong to their papers. The typeface is Atkinson Hyperlegible Next, made by the Braille Institute, under the SIL Open Font License.')];
}

/* Every way to help, in one place. */
function contributePage() {
  const form = name => `${D.repo}/issues/new?template=${name}.yml`, ways = [
    [form('mistake'), 'Report a mistake', 'Opens a form on GitHub. One wrong value is worth reporting. The page of each person also has a button for this, which fills in who it is about.'],
    [form('missing-paper'), 'Suggest a paper', ['Opens a form on GitHub. Papers about people with an NEFL change and laboratory studies both count. Please look at ', link('#/papers', 'the list'), ' first. It also has the ones that could not be used.']],
    [form('feature'), 'Request a feature', 'Opens a form on GitHub. It can be a chart, a column, a file format, or a question that you could not answer here. It helps most to know what you are trying to do.'],
    ['new-patient.xlsx', 'Get the form for a new patient', 'If you are writing up someone with an NEFL change, this Excel form asks for the facts that papers often leave out. Put it in the supplement of your paper, and suggest the paper here once it is out.'],
    ['#/check', 'Check some of it', `The quick check shows one fact at a time beside the words of the paper. You need no medical knowledge. `],
    ...Object.keys(D.lists).map(name => [listAt(name), `Go through every case with ${name}`, 'For someone who knows CMT and has one sitting to spare: each line of our data beside the words of the paper, on the screen or on paper.']),
    [MAIL, 'Write an email', ['To Josh Beron, who built this: ', make('span', { cls: 'whole' }, MAIL.slice(7)), '. You need no GitHub account, and what you write is not public.']]];
  return [make('h1', {}, 'Contribute'), make('p', { cls: 'lead' }, 'Corrections, missing papers and ideas are all welcome. You do not have to be a researcher.'),
    make('p', { cls: 'note' }, make('strong', {}, 'Only published cases go in.'), ' Please never send details about a patient that are not already published, on GitHub or by email. That includes your own and those of a relative. ', make('strong', {}, 'What you post on GitHub is public'), ', and you need a free account for it.'),
    make('ul', { cls: 'doors' }, ways.map(([to, name, words]) => make('li', {}, make('a', to.startsWith('https') ? { href: to, target: '_blank', rel: 'noopener' } : to.endsWith('.xlsx') ? { href: to, download: 'cmt2e-new-patient.xlsx' } : { href: to }, name), make('span', {}, words)))),
    make('p', {}, 'What changes, and why, is written down in ', link(`${D.repo}/blob/main/CHANGELOG.md`, 'the list of changes'), ' with each version. Say so if you would like to be named there.')];
}

/* A page from summaries/, with working charts and tables. */
function summary(route, asked) {
  const part = document.getElementById('view-' + route).content.cloneNode(true);
  for (const f of part.querySelectorAll('figure[data-figure]')) f.replaceWith(LIVE[f.dataset.figure] ? LIVE[f.dataset.figure](asked) : f.dataset.figure.startsWith('tree-') ? pedigree(f.dataset.figure.slice(5)) : figure(f.dataset.figure));
  const beside = make('div', { cls: 'trees' }); // the family trees, those of one change under its name, and as many side by side as fit
  for (const h of part.querySelectorAll('h3')) if (h.nextElementSibling?.matches('.tree')) {
    if (!beside.parentNode) h.before(beside);
    const row = make('div', { cls: 'trees' }); while (h.nextElementSibling?.matches('.tree')) row.append(h.nextElementSibling);
    beside.append(make('section', {}, h, row));
  }
  part.querySelectorAll('table:not(.shares)').forEach((t, i) => { const mark = document.createComment(''); t.replaceWith(mark); mark.replaceWith(dress(t, { name: `cmt2e-${route}-${i + 1}`, find: asked.get('find') || '' })); });
  if (route === 'changes') part.querySelector('h1').after(make('p', {}, link('#/compare', 'Compare two changes side by side')));
  if (asked.get('find')) part.querySelector('h1').after(make('p', { cls: 'note' }, `Only rows with “${asked.get('find')}” are shown. `, link('#/' + route, 'Show everything')));
  return [part];
}

/* A long page starts with a list of its parts. */
function contents(path) {
  const heads = [...main.querySelectorAll('h2')].filter(h => !h.closest('.short, .versus, .why-built, .match, .live')); if (heads.length < 4 || main.scrollHeight < innerHeight * 3) return;
  const go = h => e => { e.preventDefault(); h.scrollIntoView(); h.tabIndex = -1; h.focus({ preventScroll: true }); };
  for (const h of heads) if (!h.id) h.id = h.textContent.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
  const list = make('nav', { cls: 'contents', 'aria-label': 'On this page' }, make('details', { open: !narrow() }, make('summary', {}, 'On this page'), make('ul', {}, heads.map(h => make('li', {}, make('a', { href: `#${path}?at=${h.id}`, on: { click: go(h) } }, h.textContent))))));
  const first = main.querySelector('h1').parentElement.closest('.name') ? heads[0] : main.querySelector('h1 ~ p')?.nextElementSibling; const live = main.querySelector('.live'); live ? live.after(list) : (first || heads[0]).before(list);
}

/* On a narrow screen a table can run off the side without showing it. */
function sideways(part) {
  for (const box of part.querySelectorAll('.scroll')) if (box.scrollWidth > box.clientWidth + 1 && !box.querySelector('a, button')) { box.tabIndex = 0; box.setAttribute('role', 'group'); box.setAttribute('aria-label', `${box.querySelector('table') ? 'Table' : 'Drawing'}, scrolls sideways`); }
  for (const box of part.querySelectorAll('.scroll')) if (narrow() && box.scrollWidth > box.clientWidth + 8 && !box.previousElementSibling?.matches('.hint')) box.before(make('p', { cls: 'hint' }, 'Swipe sideways to see the rest'));
}

// ------------------------------------------------------------------ the pages that answer a question
/*ANSWERS*/
/*CHART*/
// ------------------------------------------------------------------ checking it against the papers
/*CHECK*/
// ------------------------------------------------------------------ moving between pages
const NAV = [['answers', 'Answers'], ['changes', 'Changes'], ['people', 'People'], ['measures', 'Measures'], ['trees', 'Family trees'], ['models', 'Laboratory'], ['papers', 'Papers'], ['about', 'About']];
const MORE = [['compare', 'Compare two changes'], ['phenotypes', 'What they look like'], ['groups', 'Where tested'], ['curators', 'Uncertain in ClinVar'], ['gaps', 'What is missing'], ['contribute', 'Contribute']]; // under “More” on a wide screen, and in the row on a narrow one
const VIEWS = { '': home, change: changePage, compare: comparePage, person: personPage, people: peoplePage, search: searchPage, about: aboutPage, contribute: contributePage, check: checkPage };
/* Each page opened gets a number, kept in the browser's history, so that going back returns to the same place on it. */
const places = new Map(); let current = null, back = false, count = Date.now();

function render() {
  const [path, query = ''] = location.hash.replace(/^#/, '').split('?'), [, name = '', ...rest] = path.split('/');
  if (name === 'change' && !rest.join('')) { location.replace('#/changes'); return; }
  let id = rest.join('/'); try { id = decodeURIComponent(id); } catch { /* a stray % in the address: use it as it is */ }
  if (current !== null) places.set(current, scrollY);
  current = history.state ?? ++count;
  const known = VIEWS[name] || (document.getElementById('view-' + name) ? (_, asked) => summary(name, asked) : () => [make('h1', {}, 'That page does not exist'), make('p', {}, link('#/', 'Go to the front page'), '.')]);
  main.replaceChildren(...known(id, new URLSearchParams(query)).flat(9).filter(Boolean));
  if (!['', 'about', 'compare', 'check', 'person', 'search', 'people'].includes(name)) contents(path);
  sideways(main);
  const heading = main.querySelector('h1'); heading.tabIndex = -1;
  document.body.classList.toggle('home', name === '');
  const title = main.firstElementChild.dataset?.title || heading.textContent;
  document.title = name === '' ? 'CMT2E evidence: published people with NEFL changes' : `${title} | CMT2E evidence`;
  for (const a of document.querySelectorAll('#nav a')) a.getAttribute('href') === '#/' + ({ change: 'changes', person: 'people' }[name] || (LIVE[name] ? 'answers' : name)) ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current');
  more.classList.toggle('here', !!more.querySelector('[aria-current]'));
  document.querySelector('#nav > li:not(.more) > a[aria-current]')?.scrollIntoView({ block: 'nearest', inline: 'center', behavior: 'instant' });
  tip.hidden = true;
  const asked = new URLSearchParams(query), next = asked.has('quick') && places.size > 0 && innerWidth <= 760; // on a phone the next question starts below the menu
  const part = !back && (next ? main : document.getElementById(asked.get('at') || ' ')), spot = back ? places.get(current) || 0 : 0; back = false;
  history.replaceState(current, '');
  setTimeout(() => part ? part.scrollIntoView({ behavior: 'instant' }) : scrollTo({ top: spot, behavior: 'instant' }));
}

const entry = cls => ([to, words]) => make('li', { cls }, link('#/' + to, words)), more = make('details', {}, make('summary', {}, 'More'), make('ul', {}, MORE.map(entry(''))));
document.getElementById('nav').append(...NAV.map(entry('')), ...MORE.map(entry('extra')), make('li', { cls: 'more' }, more));
document.addEventListener('click', e => { if (!more.contains(e.target) || e.target.closest('a')) more.open = false; });
more.addEventListener('keydown', e => { if (e.key === 'Escape') { more.open = false; more.firstChild.focus(); } });
finder(document.getElementById('top-find'), false);
document.getElementById('foot').append(make('p', {}, `Version ${D.version}. Free to use under CC BY 4.0, `, link('#/about?at=cite', 'with credit'), '. ', link(D.repo, 'Files and method on GitHub'), '. ', link('change/', 'A plain page for each change'), ', to print or send. Not medical advice.'),
  make('p', {}, link('#/contribute', 'Contribute'), ': report a mistake, suggest a paper or ask for a feature. ', link('#/about?at=why', 'Why I built this')));
document.getElementById('skip').addEventListener('click', () => { main.scrollIntoView(); main.querySelector('h1').focus({ preventScroll: true }); });

addEventListener('popstate', e => { back = e.state !== null; });   // a page just opened by a link has no number yet
addEventListener('hashchange', () => { render(); main.querySelector('h1').focus({ preventScroll: true }); });
document.addEventListener('click', e => {
  const mark = e.target.closest('[data-go]'); if (!mark || e.target.closest('a') || getSelection().toString()) return;
  location.hash = target(mark.dataset.go);
});
document.addEventListener('keydown', e => { if (e.key === 'Escape') tip.hidden = true; if (e.key === 'Enter' && e.target.matches?.('text[data-go]')) location.hash = target(e.target.dataset.go); });
document.addEventListener('pointerover', e => {
  const mark = e.target.closest?.('[data-tip]'); if (!mark) { tip.hidden = true; return; }
  tip.textContent = mark.dataset.tip; tip.hidden = false;
  const box = mark.getBoundingClientRect(), w = tip.offsetWidth, h = tip.offsetHeight;
  tip.style.left = `${Math.max(8, Math.min(innerWidth - w - 8, box.left + box.width / 2 - w / 2))}px`;
  tip.style.top = `${box.top - h - 8 > 4 ? box.top - h - 8 : box.bottom + 8}px`;
});
addEventListener('scroll', () => { tip.hidden = true; }, { passive: true });
matchMedia('(max-width: 760px)').addEventListener('change', () => document.querySelector('.checklist') || render()); // a phone turned sideways gets the wide charts. Paper is narrow too, and a checking list stays as it is
render();
