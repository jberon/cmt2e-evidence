'use strict';
/* The web page of the CMT2E evidence dataset. The data sits in the page itself (#data); nothing is fetched. Visits are counted in count.js.
   Addresses: #/change/N98S, #/person/PMC5580821-2, #/people?sign=Tremor, #/changes, #/measures, #/measures?at=walking, #/search?q=... */

const D = JSON.parse(document.getElementById('data').textContent), lookup = pairs => Object.assign(Object.create(null), Object.fromEntries(pairs));
for (const part of Object.values(D)) if (part && typeof part === 'object' && !Array.isArray(part)) Object.setPrototypeOf(part, null);   // so that “constructor” is no gene change
const main = document.getElementById('main'), tip = document.getElementById('tip');
const CHANGES = Object.values(D.changes).sort((a, b) => a.codon - b.codon || a.name.localeCompare(b.name));
const COUNTED = D.people.filter(p => p.counted), BY_ID = new Map(D.people.map(p => [p.id, p])), PERSON = id => BY_ID.get(id);
const SEEN = CHANGES.filter(c => c.dna.some(d => d.people));

/*BASICS*/
// ------------------------------------------------------------------ small tools
const at = (page, id) => `#/${page}/${encodeURIComponent(id).replace(/\*/g, '%2A')}`;
const onSite = part => location.href.replace(/[?#].*/, '') + part;   // a link to a part of the page, to copy. What stands before the #, such as ?count=off, is one visitor's own choice
const paper = id => D.papers[id] || { name: id, url: '' };
const NARROW = '(max-width: 47.5em)', narrow = () => matchMedia(NARROW).matches;   // 760 px, and wider where someone has set bigger letters in the browser
const cite = id => paper(id).url ? link(paper(id).url, paper(id).name) : paper(id).name;
const tidy = quote => quote.replace(/\s+;\s+/g, '; ').replace(/[\s;|]+$/, ''); // table cells are joined with " ; " in the data
// A place in a paper, as a link. Most of them open the paper at the quoted words, which the browser then highlights.
const there = ([place, to]) => link(to, place);
/* A part of a person's record. Where all of it is from one place in the paper, that stands below it. Where it is from several, each value is a link to its own. */
const spots = (id, part) => ((D.where[id] || {})[part] || []).map(([place, to]) => [place, /^https?:/.test(to) ? to : (paper(id.replace(/-\d+$/, '')).url || '') + to]);
const inPaper = (id, part) => { const all = spots(id, part); return all.length > 0 && make('p', { cls: 'soft small' }, all.length > 1 ? 'Each value is a link to its own words in the paper.' : ['In the paper: ', there(all[0])]); };
const sourced = (id, part, k, value) => { const all = spots(id, part); return all.length > 1 ? make('a', { cls: 'sourced', href: all[k][1], title: `In the paper: ${all[k][0]}` }, value) : value; };
const inQuotes = (quote, place) => make('div', { cls: 'quote' }, `“${tidy(quote)}”`, place && [' ', there(place)]);

// ------------------------------------------------------------------ names: the same change is written in many ways
const LETTER = { ala: 'a', arg: 'r', asn: 'n', asp: 'd', cys: 'c', gln: 'q', glu: 'e', gly: 'g', his: 'h', ile: 'i', leu: 'l', lys: 'k', met: 'm', phe: 'f', pro: 'p', ser: 's', thr: 't', trp: 'w', tyr: 'y', val: 'v' };
const LONG = Object.fromEntries(Object.entries(LETTER).map(([k, v]) => [v.toUpperCase(), cap(k)]));
const CODON = {};
[...'TCAG'].forEach((a, i) => [...'TCAG'].forEach((b, j) => [...'TCAG'].forEach((c, k) => { CODON[a + b + c] = 'FFLLSSSSYY**CC*WLLLLPPPPHHQQRRRRIIIMTTTTNNKKSSRRVVVVAAAADDEEGGGG'[16 * i + 4 * j + k]; })));
const residue = n => CODON[D.cds.slice(3 * n - 3, 3 * n)];

function norm(s) {
  return s.toLowerCase().normalize('NFKD').replace(/[\u0300-\u036f]/g, '').replace(/[\u2010-\u2015\u2212]/g, '-').replace(/→|->|&gt;/g, '>').replace(/ı/g, 'i').replace(/ø/g, 'o')
    .replace(/\s+/g, '').replace(/^[.,;:]+/, '').replace(/^nefl[:,_]?(?=.)/, '').replace(/^(nm_006158|np_006149|enst\d+)(\.\d+)?(\(nefl\))?:?/, '').replace(/[()[\]]/g, '').replace(/^[pc]\./, '').replace(/^(codon|position|residue|aminoacid)(?=\d+$)/, '')
    .replace(/(\d)(ter|stop|x)$/, '$1*').replace(/fs(ter|x)/, 'fs*').replace(/^vcv0+/, 'vcv').replace(/[.,;:]+$/, '');
}

/* Words in one form, so that “hammer toes”, “Hammer-toe” and “hammer toe” meet: small letters, no hyphens, one instead of many. */
const plain = text => text.toLowerCase().normalize('NFKD').replace(/[\u0300-\u036f]/g, '').replace(/\bcan(['’]?t| not)\b/g, 'cannot').replace(/['’]/g, '').replace(/[^a-z0-9]+/g, ' ').trim().split(' ')
  .map(w => w === 'feet' ? 'foot' : w === 'mice' ? 'mouse' : w.length < 4 ? w : w.replace(/ies$/, 'y').replace(/(x|ch|sh|ss)es$/, '$1').replace(/([^suia])s$/, '$1')).join(' '), some = words => new Set(plain(words).split(' '));
/* What may stand beside the words for a sign: a word that turns it round, that says that something is less, more, bad or fine, that someone can do it, and words that say nothing. */
const TURNS = some('no not without absent absence lack lacking free negative denies denied never none cannot excluded isnt arent wasnt werent doesnt dont didnt hasnt havent hadnt non ruled'), LOWER = some('loss lose lost losing reduced reduction decreased diminished weak weakened low limited missing'),
  HIGHER = some('high higher raised elevated increased increase elevation rise risen rising'), BAD = some('impaired impairment abnormal abnormality poor poorly bad badly problem trouble difficulty disturbance disturbed deficit disorder dysfunction affected altered'),
  FINE = some('normal normally intact preserved good well fine ok okay full unaffected unimpaired unremarkable spared'), ABLE = some('can able'), THERE = some('present positive'),
  FILLS = some('a an any the of in with for is are was were be been has have had who that which people person patient someone those their his her there sign symptom evidence history do does did got all severe mild marked slight still out within limit to'), STILL = some('still'), DEGREE = some('severe mild marked slight all'), DOUBT = some('excluded ruled'), AFFECT = some('affect affecting change changed changing');
/* Words that only ask, or tell whose question it is. They are never looked for one by one, and where a text as a whole finds nothing, it is tried again without them. */
const QUESTION = some('what whats when where why which who whom whose how it its this that i im me my mine you your we our us he she him they them their will would should shall could may might must tell about know find show look looking please'), ASKED = new Set([...QUESTION, ...FILLS, ...some(`can hers get gets getting got these those here any anyone anybody someone somebody something child children son daughter baby kid mother father brother sister husband wife family
  everyone everybody ever also really likely possible usually often always cause caused causing affect affected affecting lead mean at to from by or and as if so happen develop suffer suffering experience old age year long fast quickly slowly common many much need end up help come comes coming came along together associated occur occurs`)]), CONTEXT = some('CMT CMT2E CMT1F CMT2 CMT1 NEFL disease condition illness syndrome Charcot Marie Tooth');
/* Whether this is the whole name of a change of one letter, of the DNA (293a>g) or of the protein (n98s, asn98ser, e210*). Such a name counts only as it stands: 261C>T is also the end of 1261C>T. */
const acid = w => w.length === 3 ? LETTER[w] : LONG[w.toUpperCase()];
const likeChange = q => { const m = q.match(/^([a-z]{3}|[a-z])\d{1,4}([a-z]{3}|[a-z]|\*|=)$/); return /^\d{1,4}([+-]\d+)?[acgt]>[acgt]$/.test(q) || Boolean(m && acid(m[1]) && (/^(\*|=|del|dup)$/.test(m[2]) || m[1].length === m[2].length && acid(m[2]))); };
/* A place and no more: “codon 61”, “N98” and “Asn98” are places in the protein, “c.293” is one in the DNA, and a number alone may be either. letter: the amino acid that the text has there. */
function placeIn(text) {
  const m = text.trim().replace(/^nefl\b[\s:,_]*/i, '').match(/^(?:(codon|position|residue|amino ?acid|aa|p\.)\s*)?(c\.\s*)?\(?(?:([a-z]{3}|[abd-z] ?|c) ?)?(\d{1,4})\)?$/i); if (!m) return null;
  const n = Number(m[4]), name = (m[3] || '').trim().toLowerCase(), letter = name.length === 3 ? LETTER[name] : name && LONG[name.toUpperCase()] && name; if (name && (!letter || m[2])) return null;
  const protein = !m[2] && n > 0 && n < 544, dna = !m[1] && !letter && n > 0 && n < 1633; return protein || dna ? { n, letter, protein, dna, cdna: Boolean(m[2]) } : null;
}
/* Whether a text holds a word: where one of its own words begins with it or, from five letters on, further inside, as “neuropathy” in polyneuropathy. Never behind a digit, nor behind a beginning that turns the word round, as in abnormal, asymptomatic or female. */
function holds(text, word) {
  for (let i = text.indexOf(word); i >= 0; i = text.indexOf(word, i + 1)) {
    let j = i; while (j && /[a-z0-9]/.test(text[j - 1])) j--; const before = text.slice(j, i);
    if (!before || word.length > 4 && !/\d|^(a|an|ab|un|in|im|ir|non|dis|dys|pre|fe)$/.test(before)) return true;
  }
  return false;
}

const INDEX = [];
/* keys: the words that lead there. One with a ~ behind it is offered, and never the exact name. One with a ^ is not a name at all, and stands behind all that are, as the mouse of a laboratory study does. typed: longer ways to say it, which count only from their beginning. rulesOut: the sign that nobody behind this entry has. */
const keyed = (word, change) => { const text = word.replace(/[~^]$/, ''), words = change ? '' : plain(text); return { norm: norm(text), words, sure: text === word, most: word.endsWith('^') ? 115 : 1000, turns: words.split(' ').some(w => TURNS.has(w)) }; };
const enter = (kind, label, detail, go, keys, weight = 0, typed = [], rulesOut = '') => INDEX.push({ kind, label, detail, go, weight, rulesOut, keys: uniq(keys).map(w => keyed(w, kind === 'Change')).filter(k => k.norm), typed: uniq(typed.map(norm)).filter(Boolean) });
const listOf = f => { const c = new Map(); for (const p of COUNTED) for (const x of uniq(f(p))) c.set(x, (c.get(x) || 0) + 1); return [...c].sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0])); };
const OTHER_NAMES = { Australia: ['Australian'], Belgium: ['Belgian'], Brazil: ['Brazilian'], Canada: ['Canadian'], China: ['Chinese'], 'China (Hong Kong)': ['Hong Kong'], 'Bosnia and Herzegovina': ['Bosnia', 'Bosnian', 'Herzegovina'], Slovenia: ['Slovenian', 'Slovene'], 'Czech Republic': ['Czechia', 'Czech'], Denmark: ['Danish'], Finland: ['Finnish'], France: ['French'], Germany: ['German'], India: ['Indian'], Iran: ['Iranian'], Italy: ['Italian'], Japan: ['Japanese'], Netherlands: ['Holland', 'Dutch'], Norway: ['Norwegian'], Palestine: ['Palestinian'], Portugal: ['Portuguese'],
  'Saudi Arabia': ['Saudi'], 'South Korea': ['Korea', 'Korean'], Spain: ['Spanish'], Taiwan: ['Taiwanese'], Thailand: ['Thai'], 'Türkiye': ['Turkey', 'Turkish'], 'United Kingdom': ['UK', 'Britain', 'British', 'England', 'English'], 'United States': ['USA', 'US', 'America', 'American'], Vietnam: ['Vietnamese'] };
const COUNTRIES = listOf(p => (p.analysis.country || '').split('; ').filter(x => x && !/^\d|several/.test(x)));
const GROUPED = lookup(D.mainSigns);
/* The signs of a person in standard terms. Someone who has a sensorineural hearing impairment has a hearing impairment too, so the broader terms count, unless the paper rules one of them out by name.
   What someone does not have counts only by name. A paper that finds no loss of feeling has not said that there is no tingling, although the standard files the one under the other. */
const broader = term => (D.broader[term] || []).map(b => b[1]), said = (p, status) => (D.signs[p.id] || []).filter(s => s[2] === status).map(s => s[1]);
const DENIED = new Map(D.people.map(p => [p, new Set(said(p, 'absent'))])), HELD = new Map(D.people.map(p => [p, new Set(said(p, 'present').flatMap(term => [term, ...broader(term).filter(b => !DENIED.get(p).has(b))]))]));
const hasSign = (p, sign) => GROUPED[sign] ? p.analysis[sign] === 'yes' : HELD.get(p).has(sign);
const lacksSign = (p, sign) => GROUPED[sign] ? p.analysis[sign] === 'no' : DENIED.get(p).has(sign) && !HELD.get(p).has(sign);
/* How many copies of the gene are changed in someone, and whether that person is ill, as the filters have it. */
const geneOf = p => D.changes[p.change] || {}, copiesOf = p => ({ heterozygous: 'one', homozygous: 'both' }[p.printed.zygosity] || 'not said'), illOf = p => ['yes', 'no'].includes(p.printed.affected) ? p.printed.affected : 'not known';
const SIGNS = listOf(p => [...HELD.get(p)]), RULED_OUT = uniq(COUNTED.flatMap(p => [...DENIED.get(p)])).map(term => [term, COUNTED.filter(p => lacksSign(p, term)).length]).filter(x => x[1]).sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0]));
/* People with this change whom papers report only together with others, so that they are not among the people here one by one. */
const apart = c => c.grouped.filter(g => g.here === 'no' && g.ill);
/* How many people of a group have this change. Where the group holds several changes, that is known only if the paper counts each of them. */
const ofGroup = g => g.with.length ? g.mine : g.people, others = g => /* only where the group has people with another change */ `${g.people - g.mine} who ${g.people - g.mine === 1 ? 'has' : 'have'} ${g.with.join(' or ')}`;
for (const c of CHANGES) {
  const n = sum(c.dna, d => d.people), dna = c.dna.map(d => d.dna).filter(Boolean).join(', ');
  enter('Change', c.name, `${dna && dna !== c.name ? dna + ', ' : ''}${n ? many(n, 'person', 'people') + ' here' : apart(c).some(ofGroup) ? `${many(sum(apart(c), ofGroup), 'person', 'people')}, reported only as a group` : c.dna.some(d => d.why === 'named in a paper') ? 'named in papers, nobody described here' : 'only in ClinVar'}`, at('change', c.name), c.find, 200 + n);
}
/* Every name of every change here, as norm() writes it, with the change that it stands for. */
const NAMED = group(CHANGES.flatMap(c => uniq(c.find.map(norm)).map(n => [n, c.name])), x => x[0]);
function changeOf(word) {
  if (!/\d/.test(word) || !/[a-z]/i.test(word)) return []; const named = (NAMED.get(norm(word)) || []).map(x => x[1]), shift = named.length ? null : shiftIn(word), there = shift && shift.short ? CHANGES.filter(c => c.kind === 'frameshift' && c.codon === shift.n) : [];
  return there.length === 1 ? [there[0].name] : named;   // “L254fs” is short for L254Ffs*34, as long as that is the only frameshift there
}
for (const p of D.people) enter('Person', p.id, `${p.change}, ${paper(p.paper).name}`, at('person', p.id), [p.id], 5);
for (const [id, s] of Object.entries(D.papers)) enter('Paper', s.name, s.title, s.people ? `#/people?paper=${id}` : `#/papers?find=${encodeURIComponent(s.name)}`, [s.name, s.name.replace(/(\d)[a-z]$/, '$1'), id, s.pmid || '', s.doi || '', s.title], s.people ? 20 + s.people : 1);
for (const [pmid, all] of group(D.models, m => m.pmid)) { const [m] = all; enter('Laboratory study', m.name, m.title, `#/models?find=${encodeURIComponent(m.name)}`, [m.name, pmid, m.title, ...uniq(all.flatMap(x => [x.study_kind, x.model])).map(w => w + '^'), ...(all.some(x => /stem cell/.test(x.model)) ? ['iPSC^', 'induced pluripotent stem cells^'] : [])], 3); }   // also by what was used: a mouse, a patient's stem cells
for (const [name, n] of COUNTRIES) enter('Country', name, many(n, 'person', 'people'), `#/people?country=${encodeURIComponent(name)}`, [name, ...(OTHER_NAMES[name] || [])], 60 + n);
for (const [name, n] of Object.entries(D.tested)) enter('Patient group', name, many(n, 'group of patients', 'groups of patients'), `#/groups?find=${encodeURIComponent(name)}`, [name, ...(OTHER_NAMES[name] || [])], 50 + n);
/* Words for the signs, from tools/maps/sign_words.csv: other names, what someone who has the sign has less of, as in “hearing” for hearing loss, or more of, words for someone who does not have it, and words that only bring it up. */
const WORDS = lookup(Object.entries(D.words)), wordsAt = (sign, k) => (WORDS[sign] || [])[k] || [], wordsFor = sign => [GROUPED[sign] || sign, ...wordsAt(sign, 0)], lessOf = sign => wordsAt(sign, 1), moreOf = sign => wordsAt(sign, 2), withoutIt = sign => wordsAt(sign, 3), alsoFor = sign => wordsAt(sign, 4);
const byName = sign => COUNTED.filter(p => said(p, 'present').includes(sign)).length;
/* Each phrase for a sign, and in which way: its name, what it takes away, what it adds, or that someone does not have it. */
const PHRASES = new Map(), ASIDE = { name: [BAD, THERE], less: [LOWER, BAD, FINE, ABLE, THERE, AFFECT], more: [HIGHER, BAD, FINE, THERE], without: [ABLE] };
for (const sign of uniq([...D.mainSigns.map(s => s[0]), ...SIGNS.map(s => s[0]), ...RULED_OUT.map(s => s[0])])) for (const [way, list] of [['name', wordsFor(sign)], ['less', lessOf(sign)], ['more', moreOf(sign)], ['without', withoutIt(sign)]]) for (const w of list) if (!PHRASES.has(plain(w))) PHRASES.set(plain(w), [sign, way]);
const LONGEST = Math.max(...[...PHRASES.keys()].map(k => k.split(' ').length));
/* Which of these words belong to a name of several words, as both do in “late milestones”. */
function inNames(words) {
  const all = words.flatMap((w, i) => plain(w).split(' ').map(x => [x, i])), kept = new Set();
  for (let i = 0; i < all.length; i++) for (let n = Math.min(all.length - i, LONGEST); n > 1; n--) { const name = all.slice(i, i + n); if (!PHRASES.has(name.map(x => x[0]).join(' '))) continue; name.forEach(x => kept.add(x[1])); i += n - 1; break; }
  return kept;
}
/* A sign that says what someone cannot do is clearer in other words. */
const OWN_WORDS = { loss_of_ambulation: ['can no longer walk, or never could', 'can walk, with or without help'] }, whoHas = (sign, has) => OWN_WORDS[sign] ? `the people who ${OWN_WORDS[sign][has ? 0 : 1]}` : `the people who ${has ? 'have it' : 'are said not to have it'}: ${low(GROUPED[sign] || sign)}`, withoutName = (sign, name) => OWN_WORDS[sign] ? cap(OWN_WORDS[sign][1]) : `Said not to have: ${low(name)}`;
/* The reflexes of the legs have columns of their own, which say more than the standard terms. A reflex that is present may still be weak or brisk. */
const REFLEXES = { absent: some('absent no without lost loss lack absence missing'), reduced: some('reduced decreased diminished weak depressed hypoactive sluggish present'), normal: some('normal intact preserved present'), brisk: some('brisk increased exaggerated hyperactive lively present') }, KNEE = some('knee patellar'), ANKLE = some('ankle Achilles');
const JERKS = ['knee', 'ankle'].flatMap(k => ['absent', 'reduced', 'normal', 'brisk'].map(how => [k, how, COUNTED.filter(p => p.analysis[k + '_reflexes'] === how).length])).filter(x => x[2]);
function reflexesMeant(words) {
  const all = words.flatMap(w => ({ __proto__: null, areflexia: ['absent', 'reflex'], hyporeflexia: ['reduced', 'reflex'], hyperreflexia: ['brisk', 'reflex'], dtr: ['reflex'] })[w] || [w]); if (all.filter(w => w === 'reflex' || w === 'jerk').length !== 1) return null;
  const rest = all.filter(w => !/^(reflex|jerk|tendon|deep|lower|limb|leg)$/.test(w) && !FILLS.has(w)), joined = rest.some(w => w === 'or' || w === 'and'), where = uniq(rest.flatMap(w => KNEE.has(w) ? ['knee'] : ANKLE.has(w) ? ['ankle'] : []));
  const how = rest.filter(w => !KNEE.has(w) && !ANKLE.has(w) && w !== 'or' && w !== 'and').map(w => Object.keys(REFLEXES).filter(k => REFLEXES[k].has(w)));   // “absent or reduced” is both, and “not brisk” is nothing that we know
  return how.length && how.every(ks => ks.length) && (how.length === 1 || joined && where.length < 2) ? JERKS.filter(([k, h]) => how.flat().includes(h) && (!where.length || where.includes(k))).map(([k, h, n]) => ({ key: k, value: h, words: `the people whose ${k} reflexes are ${h}`, n })) : null;
}
/* The people who have a sign and those who are said not to have it, as far as there are any. */
const waysOf = (sign, which) => which.map(yes => ({ key: yes ? 'sign' : 'not', value: sign, words: whoHas(sign, yes) })).filter(x => COUNTED.some(p => fits(p, x)));
/* What some words mean, for every box that looks things up: a sign that someone has, or one that they are said not to have. “No tremor” and “tremor absent” rule it out. “Normal hearing”, “no hearing problems”, “can hear” and
   “no loss of hearing” do too, and “no hearing” does not: that is a loss of it. “Hearing” alone says neither (bare). Where the words hold anything else, this says nothing. */
function meant(text) {
  const all = plain(text.replace(/\b5\s*\/\s*5\b/g, ' normal ')).split(' '), jerks = reflexesMeant(all), longer = []; if (jerks) return { has: true, places: jerks };
  for (let n = Math.min(all.length, LONGEST); n; n--) for (let i = 0; i + n <= all.length; i++) {
    const found = PHRASES.get(all.slice(i, i + n).join(' ')); if (!found || longer.some(([a, z]) => a <= i && i + n <= z)) continue; longer.push([i, i + n]);   // “bladder” does not count where the text has “bladder symptoms”
    const [sign, way] = found, rest = [...all.slice(0, i), ...all.slice(i + n)], count = (...sets) => rest.filter(w => sets.some(set => set.has(w))).length; if (count(TURNS, FILLS, ...ASIDE[way]) < rest.length || count(TURNS) && count(DEGREE) || count(TURNS) > 1 && count(DOUBT)) continue;   // “not severe” is no “no”, and what cannot be excluded is not known
    const turned = count(TURNS) % 2 === 1, wrong = count(way === 'more' ? HIGHER : LOWER, BAD, AFFECT) > 0, fine = count(FINE, ABLE, THERE, STILL) > 0, bare = /less|more/.test(way) && (!wrong || count(AFFECT) > 0) && !fine && !count(TURNS); if (way === 'more' && !wrong && !fine && turned || way === 'less' && wrong && fine) continue;   // “no creatine kinase” says nothing
    const has = way === 'name' ? !turned : way === 'without' ? turned : wrong ? !turned : turned || bare;
    return { sign, name: low(GROUPED[sign] || sign), has, bare, places: waysOf(sign, bare ? [true, false] : [has]) };
  }
  return null;
}
const inList = (key, value, others = []) => `#/people?${new URLSearchParams([...others, [key, value]])}`;
/* Every way to say that someone has a sign, or does not have it, so that the box can offer it while someone types. */
const callsIt = sign => [...lessOf(sign).flatMap(w => [...['no', 'loss of', 'lack of', 'absent', 'reduced', 'decreased', 'impaired', 'abnormal', 'poor'].map(x => `${x} ${w}`), `${w} loss`, `${w} problems`]), ...moreOf(sign).flatMap(w => ['high', 'raised', 'elevated', 'increased', 'abnormal'].map(x => `${x} ${w}`))];
const rulesItOut = sign => [...withoutIt(sign), ...wordsFor(sign).flatMap(w => [`no ${w}`, `without ${w}`]), ...lessOf(sign).flatMap(w => ['normal', 'intact', 'good', 'no loss of', 'no problems with'].map(x => `${x} ${w}`)), ...moreOf(sign).flatMap(w => [`normal ${w}`, `no raised ${w}`])], bringsUp = sign => [...lessOf(sign), ...moreOf(sign), ...alsoFor(sign)].map(w => w + '~');   // with the ~ it is never the exact word, so it is offered and not opened at once
for (const [key, name] of D.mainSigns) {
  const n = COUNTED.filter(p => hasSign(p, key)).length, no = COUNTED.filter(p => lacksSign(p, key)).length;
  enter('Sign', name, `${many(n, 'person', 'people')}, however the paper words it`, inList('sign', key), [...wordsFor(key), ...bringsUp(key), key], 100 + n, callsIt(key));
  if (no) enter('Sign', withoutName(key, name), many(no, 'person', 'people'), inList('not', key), OWN_WORDS[key] ? [withoutName(key, name)] : [], 20 + no, rulesItOut(key), key);
}
const DISEASES = listOf(p => [p.analysis.disease].filter(Boolean));
const SHORT = { 'dominant intermediate G': ['CMTDIG', 'CMTDI', 'DI-CMT', 'DI-CMTG', 'intermediate CMT', 'dominant intermediate CMT'], '1F': ['demyelinating CMT'], 'type 1': ['demyelinating CMT'], '2E': ['axonal CMT'], 'type 2': ['axonal CMT'], '2B5': ['axonal CMT', 'SEOAN', 'severe early-onset axonal neuropathy'], paraplegia: ['HSP', 'SPG'],
  'hereditary peripheral neuropathy': ['hereditary neuropathy', 'inherited neuropathy', 'inherited peripheral neuropathy', 'IPN'], 'motor neuropathy': ['dHMN', 'HMN', 'hereditary motor neuropathy'], autonomic: ['HSAN', 'HSN'], neuromuscular: ['myopathy~', 'nemaline myopathy~', 'congenital myopathy~', 'muscle disease~'] };
/* Other names for a disease: of “Charcot-Marie-Tooth disease, demyelinating, type 1F” these are CMT, CMT1 and CMT1F, so that the short name of a group finds everything in it. */
const shortFor = name => { const cmt = 'Charcot-Marie-Tooth disease', [, type, more] = name.match(/type (\d)(\w*)$/) || []; return [...(name.startsWith(cmt) ? ['CMT', 'Charcot-Marie-Tooth', 'HMSN', cmt, ...(type ? uniq([type, type + more]).flatMap(x => ['CMT' + x, 'CMT type ' + x, `${cmt} type ${x}`]) : [])] : []), ...Object.entries(SHORT).filter(([end]) => name.endsWith(end) || name.startsWith(end) || name.includes(end + ' ')).flatMap(x => x[1])]; };
for (const [name, n] of DISEASES) enter('Disease', name, `the closest standard name for ${many(n, 'person', 'people')}`, `#/people?disease=${encodeURIComponent(name)}`, [name, ...shortFor(name)], 60 + n);
for (const [name, n] of SIGNS) enter('Sign', name, `${many(n, 'person', 'people')}, ${byName(name) === n ? 'by this standard term (HPO)' : byName(name) ? `${byName(name)} by this standard term (HPO) and ${n - byName(name)} by a narrower one` : 'all by a narrower standard term (HPO)'}`, inList('sign', name), [...wordsFor(name), ...bringsUp(name)], 40 + n, callsIt(name));
for (const [name, n] of RULED_OUT) enter('Sign', `Said not to have: ${low(name)}`, `${many(n, 'person', 'people')}, by this standard term (HPO)`, inList('not', name), [], 10 + n / 100, rulesItOut(name), name);
for (const [part, how, n] of JERKS) enter('Sign', `${cap(part)} reflexes: ${how}`, many(n, 'person', 'people'), inList(part, how), [`${how} ${part} reflexes`, `${part} reflexes ${how}`, `${how} reflexes`], 45 + n);
const walking = (...ends) => ['walks', 'walking', 'still walks', 'can walk', 'can still walk', 'able to walk', 'still able to walk', 'ability to walk'].flatMap(w => ends.map(x => `${w} ${x}`)), HELP = ['help', 'aid', 'an aid', 'a walking aid', 'support', 'assistance', 'a stick', 'a walking stick', 'a cane', 'crutches', 'a walker', 'a frame'];
for (const [how, name, more] of [['without an aid', 'Walks without an aid', ['independent walking', 'independent ambulation', 'unassisted walking', 'no walking aid', 'without walking aid', 'needs no help to walk', 'does not need help to walk', 'does not need a walking aid', ...walking(...HELP.map(x => 'without ' + x), 'without any help', 'unaided', 'unassisted', 'unsupported', 'independently', 'alone', 'on his own', 'on her own', 'on own', 'by himself', 'by herself')]], ['with an aid', 'Walks with an aid', ['walking aid', 'walking stick', 'cane', 'crutches', 'walker', 'walking frame', 'rollator', 'assisted walking', 'needs help to walk', 'needs help with walking', 'needs a walking aid', ...walking(...HELP.map(x => 'with ' + x)), ...['cannot walk', 'not walk', 'unable to walk', 'not able to walk'].flatMap(w => [...HELP.map(x => 'without ' + x), 'without any help', 'unaided', 'unassisted', 'independently', 'alone', 'on his own', 'on her own', 'on own', 'by himself', 'by herself'].map(x => `${w} ${x}`))]], ['with braces', 'Walks with braces', ['braces', 'orthosis', 'orthoses', 'ankle foot orthosis', 'AFO', 'splints']], ['aid not stated', 'Walks, help not stated', []]])
  enter('Walking', name, many(COUNTED.filter(p => p.analysis.walking === how).length, 'person', 'people'), inList('walks', how), [name, ...more], 35);
for (const [name, n] of listOf(p => [p.analysis.neuropathy_group].filter(x => x && x !== 'NR'))) enter('Type of nerve disease', cap(name), many(n, 'person', 'people'), `#/people?type=${name}`, [name, `${name} neuropathy`, `${name} CMT`, 'neuropathy', 'peripheral neuropathy', 'type of neuropathy', 'type of nerve disease'], 70 + n);
/* The kinds of gene change and the parts of the protein, also those that nobody described here has. */
const KIND_WORDS = { missense: ['missense change', 'missense mutation', 'missense variant', 'amino acid change', 'amino acid substitution'], nonsense: ['nonsense mutation', 'nonsense variant', 'nonsense change', 'stop', 'stop codon', 'premature stop', 'stop gained', 'stopgain', 'truncating', 'truncation', 'null~', 'LoF~', 'pLoF~'],
  frameshift: ['frame shift', 'frameshift mutation', 'frameshift variant', 'frameshift change', 'truncating', 'truncation', 'null~', 'LoF~', 'pLoF~'], 'in-frame deletion': ['inframe deletion', 'deletion', 'deletion of an amino acid'], 'splice site': ['splice', 'splicing', 'splice variant'], rod: ['coiled coil~', 'coil~', 'alpha helical~'], head: [], tail: [] };
for (const [key, part] of [['kind', 'Kind of gene change'], ['region', 'Part of the protein']]) for (const name of uniq(CHANGES.map(c => c[key]))) {
  const n = COUNTED.filter(p => geneOf(p)[key] === name).length, on = CHANGES.filter(c => c[key] === name).length, more = KIND_WORDS[name] || [];
  enter(part, cap(name), n ? many(n, 'person', 'people') : `${many(on, 'change')} on record, in nobody described here`, n ? inList(key, name) : `#/changes?find=${encodeURIComponent(name)}`, key === 'kind' ? [name, ...more] : [`${name}~`, `${name} domain`, `${name} region`, 'domain~', ...more], 65 + n / 10);
}
/* [name, what it is, where it is, other words for it] */
const TOPICS = [
  ['Everyone here', `${many(COUNTED.length, 'person', 'people')} with a change in NEFL, whatever their disease is called`, '#/people', ['CMT2E', 'NEFL-CMT', 'NEFL-related neuropathy', 'everyone', 'people', 'patients', 'cases', 'all people', 'all patients']],
  ['People with signs', `${many(COUNTED.filter(p => illOf(p) === 'yes').length, 'person', 'people')} with signs of the disease`, '#/people?ill=yes', ['symptomatic', 'with symptoms', 'affected', 'affected people', 'affected carriers', 'symptomatic carriers', 'ill']],
  ['Signs', 'how many people have each, and how many are said not to', '#/phenotypes?at=signs', ['symptoms', 'signs and symptoms', 'symptoms and signs', 'the most common symptoms', 'clinical features', 'clinical picture', 'clinical presentation', 'manifestations']],
  ['What each change looks like', 'when it began, nerve tests, signs and reflexes, by gene change', '#/phenotypes', ['genotype and phenotype', 'genotype phenotype', 'phenotype', 'severity', 'most severe', 'worst', 'mildest', 'worst mutation', 'most severe mutation', 'mildest mutation']],
  ['What the papers call the disease', 'CMT2E, CMT1F and other names, and what a search finds', '#/names', ['types', 'types of CMT', 'names', 'names of the disease', 'other names', 'synonyms', 'diagnosis', 'subtypes', 'classification of CMT', 'PubMed', 'Europe PMC', 'search terms', 'search strategy', 'literature search', 'systematic review', 'finding papers', 'find papers', 'how to find papers', 'Embase', 'MeSH', 'OMIM', '607684', '607734', '617882', 'nomenclature', 'alias', 'aliases', 'CMT1F', 'CMTDIG', 'CMT2B5']],
  ['Women and girls', many(COUNTED.filter(p => p.analysis.sex === 'female').length, 'person', 'people'), '#/people?sex=female', ['female', 'females', 'women', 'woman', 'girl']], ['Men and boys', many(COUNTED.filter(p => p.analysis.sex === 'male').length, 'person', 'people'), '#/people?sex=male', ['male', 'males', 'men', 'man', 'boy']],
  ['Nerve tests', 'median, ulnar, peroneal and sural nerve, by gene change', '#/phenotypes', ['nerve conduction velocity', 'motor nerve conduction velocity', 'MNCV', 'sensory nerve conduction velocity', 'SNCV', 'amplitude', 'distal latency', 'nerve conduction study', 'nerve conduction test', 'NCS', 'NCV', 'electrophysiology', 'CMAP', 'SNAP', 'compound muscle action potential', 'sensory nerve action potential', 'nerve response', 'nerve responses', 'nerve response size', 'size of nerve responses', 'peroneal nerve', 'fibular nerve', 'sural nerve', 'ulnar nerve', 'median nerve']],
  ['People with nerve tests', 'one row each', '#/people?has=electrophysiology', ['EMG~', 'electromyography~', 'needle EMG~']],
  ['Age when it began', 'by gene change', '#/phenotypes', ['age at onset', 'age of onset', 'onset', 'start', 'begin', 'first symptoms', 'first signs']],
  ['CMTNS', 'CMT neuropathy score', '#/people?has=scores', ['severity']], ['Scores', 'CMTNS, FDS, CMTPedS and others', '#/measures', [...uniq(Object.values(D.scores).flat().map(s => s[0].replace('CMTPedS part: ', ''))).filter(s => s !== 'CMTNS'), 'CMT examination score', 'FDS', 'functional disability scale', 'CMTPedS', 'ONLS', 'outcome measures', 'natural history', 'progression', 'follow-up']],
  ['Blood tests', 'neurofilament light and creatine kinase', '#/measures', ['neurofilament light in blood', 'NfL', 'serum', 'plasma', 'creatine kinase', 'CK', 'biomarker']],
  ['MRI of the legs', 'muscle fat and nerve size', '#/people?has=imaging', ['muscle MRI', 'fat fraction']], ['Scan of the brain', `what it showed, in ${many(COUNTED.filter(p => p.analysis.brain_mri && p.analysis.brain_mri !== 'not done').length, 'person', 'people')}`, '#/phenotypes', ['brain', 'brain MRI', 'MRI of the brain', 'normal brain', 'normal brain MRI', 'abnormal brain MRI', 'cerebellar atrophy~', 'cerebellum', 'white matter']],
  ['Walking', 'aids, braces, wheelchair and first steps, by age', '#/measures?at=walking', ['gait', 'ambulation', 'ambulatory', 'wheelchair', 'braces', 'orthoses', 'orthotics', 'ankle foot orthosis', 'AFO', 'walking aid', 'cane', 'crutches', 'walker', 'foot surgery']], ['People with walking described', 'one row each', '#/people?has=walking'],
  ['Reflexes in the legs', 'knee and ankle: absent, reduced, normal or brisk', '#/phenotypes', ['reflexes', 'tendon reflexes', 'deep tendon reflexes', 'DTR', 'knee reflexes', 'ankle reflexes', 'knee jerk', 'ankle jerk', 'areflexia~', 'hyperreflexia~']],
  ['Muscle strength', 'MRC grades', '#/people?has=strength', ['MRC', 'MRC grade', 'MRC scale', 'MRC score', 'strength', 'muscle power']], ['Biopsy', 'nerve and muscle', '#/people?has=biopsies', ['sural nerve biopsy', 'muscle biopsy', 'onion bulbs']],
  ['Pictures and videos', 'photographs, scans and tissue, and where to see them', '#/measures?at=pictures-and-videos', ['photograph', 'photo', 'image', 'video', 'X-ray', 'CT scan', 'histology', 'electron microscopy']],
  ['Laboratory studies', 'mice, patient cells and the altered protein', '#/models', ['mouse models', 'animal model', 'knock-in mouse', 'iPSC', 'stem cells', 'motor neurons', 'mouse~', 'cell~', 'animal~', 'in vitro~', 'laboratory~']],
  ['Tried as a treatment', 'in mice and in cells, and whether it helped', '#/tried', ['treatment', 'treatments', 'therapy', 'therapies', 'cure', 'cured', 'treated', 'drug', 'medicine', 'medication', 'clinical trial', 'trials', 'gene editing', 'CRISPR', 'antisense', 'antisense oligonucleotide', 'ASO', 'gene therapy', 'kinase inhibitor', 'DLK', 'SARM1', 'heat shock protein', 'HSPB1', 'HSPA1', 'celastrol', 'ataluren', 'read-through']],
  ['How common NEFL changes are', 'among people tested for CMT', '#/groups', ['prevalence', 'frequency', 'epidemiology', 'cohorts', 'yield', 'genetic testing', 'genetic test', 'gene panel', 'screening']],
  ['When people need help with walking', 'after how many years, and how alike relatives are', '#/help-walking', ['prognosis', 'outlook', 'course of the disease', 'disease course', 'walks~', 'walking', 'walking aids', 'wheelchair', 'wheelchair bound', 'stop walking', 'loss of walking', 'siblings', 'variability within families', 'survival analysis']],
  ['How long people live with it', 'no paper used here has studied it', '#/gaps?at=rarely-measured-in-people', ['life expectancy', 'lifespan', 'life span', 'length of life', 'survival', 'mortality', 'death', 'die', 'died', 'dying', 'fatal', 'live', 'live long']],
  ['Which results get worse with the years', 'nerve tests and scores beside the years since it began', '#/over-time', ['progression', 'progress', 'progressive', 'prognosis', 'natural history', 'over time', 'worsening', 'worse', 'disease duration', 'duration']],
  ['Is there a baseline for a trial?', 'for each measure that a trial may use, who has a published value', '#/baseline', ['baseline', 'baselines', 'clinical trial', 'clinical trials', 'trials', 'trial', 'trial design', 'trial readiness', 'natural history', 'natural history study', 'outcome', 'outcomes', 'outcome measure', 'outcome measures', 'clinical outcome assessment', 'COA', 'endpoint', 'endpoints', 'end point', 'primary endpoint', 'external control', 'external controls', 'historical control', 'historical controls', 'control group', 'comparison group', 'placebo', 'CMT-FOM', 'CMTFOM', 'functional outcome measure', 'CMTInfS', 'CMT infant scale', 'CMT-HI', 'health index', 'quality of life', 'QoL', 'patient reported outcome', 'patient-reported outcomes', 'PRO', 'wearable', 'wearables', 'sensor', 'sensors', 'responsiveness', 'sensitivity to change', 'longitudinal', 'follow-up', 'follow up', 'rate of progression', 'progression', 'dynamometry', 'dynamometer', 'grip strength', 'timed tests', '10-meter walk', '6-minute walk', 'six minute walk', 'plan a study']],
  ['How many people would fit a study', 'by gene change, measure, age and walking, with a warning where they are too few', '#/fit', ['inclusion criteria', 'inclusion', 'exclusion criteria', 'criteria', 'eligibility', 'eligible', 'eligible patients', 'qualify', 'who would qualify', 'how many people would qualify', 'enrollment', 'enrolment', 'enroll', 'enrol', 'recruitment', 'recruit', 'feasibility', 'trial size', 'sample size', 'power', 'power calculation', 'statistical power', 'study design', 'study population', 'plan a study', 'planning a study', 'plan a trial', 'clinical trial', 'how many patients for a trial']],
  ['How many people may have CMT2E', 'an estimate for any place', '#/how-many', ['how many people have CMT2E', 'prevalence', 'epidemiology', 'how common', 'how rare', 'rare', 'rare disease', 'number of patients', 'recruitment', 'trial size', 'gnomAD', 'allele frequency']],
  ['Ask a question, get a chart', 'any two results, signs or groups, and how sure the difference is', '#/chart', ['make your own chart', 'build a chart', 'chart', 'ask a question', 'question', 'graph', 'plot', 'figure', 'statistics', 'statistical test', 'p value', 'confidence interval', 'correlation', 'association', 'genotype-phenotype correlation', 'genotype phenotype', 'analysis', 'compare groups', 'men and women', 'sex differences', 'subgroup']],
  ['Explore the people', 'sort them, narrow them down step by step, and see what sets a group apart', '#/explore', ['explore', 'explorer', 'data explorer', 'analytics', 'dashboard', 'drill down', 'breakdown', 'break down', 'subgroup', 'subgroups', 'cohort', 'cohorts', 'filter', 'filters', 'filter people', 'group by', 'sort people', 'cross table', 'crosstab', 'cross tabulation', 'contingency table', 'pivot', 'pivot table', 'heat map', 'heatmap', 'every person', 'each person', 'dot plot', 'which signs go together', 'signs that go together', 'co-occurrence', 'cooccurrence']],
  ['When one copy of the gene is cut short', 'who is ill with one such copy, and who with two', '#/one-copy', ['loss of function', 'loss-of-function', 'LoF', 'pLoF', 'null', 'truncating', 'truncating variants', 'truncation', 'truncated protein', 'nonsense', 'nonsense mutation', 'nonsense variant', 'nonsense change', 'stop gain', 'stop gained', 'stopgained', 'stop codon', 'premature stop', 'premature stop codon', 'premature termination codon', 'PTC', 'PVS1', 'frameshift', 'splice', 'splice site', 'nonsense-mediated decay', 'NMD', 'haploinsufficiency', 'haploinsufficient', 'dosage', 'dosage sensitivity', 'dominant negative', 'gain of function', 'recessive', 'autosomal recessive', 'biallelic', 'monoallelic', 'homozygous', 'heterozygous', 'both copies', 'one copy', 'single copy', 'healthy carriers', 'carrier parents', 'allele silencing', 'knockdown', 'UK Biobank', 'Genebass', 'gnomAD', 'ClinGen']],
  ['NEFL', 'every change on record in this gene', '#/changes', ['neurofilament light gene', 'neurofilament light chain gene', 'NFL', 'NF-L', 'gene', 'changes', 'gene changes', 'mutations', 'variants', 'NEFL mutations', 'NEFL variants', 'list of mutations', 'mutation spectrum', 'what causes CMT2E', 'cause of CMT2E']],
  ['Compare gene changes', 'two to four side by side', '#/compare', ['compare two changes', 'comparison', 'versus', 'difference between two changes']],
  ['Family trees', 'who is affected and who carries the change', '#/trees', ['pedigree', 'family tree', 'segregation', 'cosegregation', 'PP1', 'penetrance', 'inheritance', 'inherited', 'pass on', 'will my children get it', 'skip a generation', 'relatives']],
  ['For classifying variants', 'families, prediction programs, and what ClinVar leaves open', '#/curators', ['ClinVar', 'uncertain significance', 'VUS', 'conflicting', 'conflicting classifications', 'variant classification', 'variant interpretation', 'variant curation', 'curation', 'classify', 'reclassify', 'reclassification', 'ACMG', 'ClinGen', 'PP3', 'BP4', 'PM6', 'PS2', 'PM2', 'BS1']],
  ['Codon 472 in the older reference genome', 'why a frameshift there may be no change at all', '#/curators?at=codon-472-in-the-older-reference-genome', ['codon 472', '472', 'reference genome', 'GRCh37', 'hg19', 'GRCh38', 'hg38', 'genome build']],
  ['De novo', 'new in the person, not inherited', '#/people?denovo=yes', ['new mutation', 'sporadic~']], ['Mosaic', 'the change is in only some of the cells, of the person or of a parent', '#/people?q=mosaic', ['mosaicism', 'somatic mosaic', 'mosaic parent', 'germline mosaic']], ['Recessive', `both copies of the gene changed, in ${many(COUNTED.filter(p => copiesOf(p) === 'both').length, 'person', 'people')}`, '#/people?copies=both', ['homozygous', 'biallelic', 'both copies', 'autosomal recessive', 'recessive CMT']],
  ['Two ways to have NEFL disease', 'one changed copy of the gene, or both', '#/phenotypes?at=two-ways-to-have-nefl-disease', ['dominant', 'autosomal dominant', 'dominant CMT', 'recessive', 'autosomal recessive', 'recessive CMT', 'heterozygous', 'inheritance', 'inherited', 'hereditary', 'pass on', 'will my children get it', 'genetic~', 'is it genetic', 'is it inherited', 'is it hereditary', 'contagious']],
  ['Carriers without signs', `${many(COUNTED.filter(p => illOf(p) === 'no').length, 'person', 'people')} who have a change and no signs of the disease`, '#/people?ill=no', ['carrier', 'carriers', 'asymptomatic', 'asymptomatic carriers', 'unaffected', 'unaffected carriers', 'healthy', 'presymptomatic', 'without symptoms', 'no symptoms', 'without signs', 'no signs', 'without any symptoms', 'without any signs', 'free of symptoms', 'symptom-free', 'penetrance']],
  ['What is still missing', 'changes nobody has studied and measures nobody has taken', '#/gaps', ['gaps', 'research questions']], ['Writing up a new patient', 'what others need to know, and a form for it', '#/gaps?at=what-papers-leave-out-about-a-person', ['form', 'case report', 'template', 'minimum data set', 'common data elements']], ['Download', 'Excel, CSV and how to cite', '#/about', ['cite', 'citation', 'Excel', 'CSV', 'licence', 'license']],
  ['Check it yourself', 'compare the data with the words of the papers', '#/check', ['quick check', 'verify', 'validate', 'validation', 'accuracy', 'quality', 'review', 'expert review', 'how reliable']], ...Object.keys(D.lists).map(name => [`Check every case with ${name}`, 'line by line, beside the words of the papers', reviewAt(name), ['expert review', 'checklist', 'verify', 'validate']]),
  ['Contribute', 'mistakes, missing papers, ideas and email', '#/contribute', ['mistake', 'error', 'correction', 'feature', 'request', 'suggest', 'missing paper', 'contact', 'email', 'feedback', 'how to help', 'how can I help', 'help out', 'volunteer', 'help~']],
];
for (const [name, words, go, more = []] of TOPICS) enter('Topic', name, words, go, [name, ...(/^\d/.test(words) ? [] : [words]), ...more], 30);   // “82 people” is no name for anything

/* Whether a name that begins like the text goes on with a letter or a digit where the text has a code: “CMT2B” is not CMT2B5, and “PMC558” is no paper yet. Such a name is offered, and not opened. */
const cut = (key, typed) => /\d[a-z]*$/.test(typed) && /[a-z0-9]/.test(key[typed.length] || '');
/* The first and the last place that a change touches: 22 and 23 for p.Pro22_Arg23delinsLeu. */
const spans = name => { const [, a, z] = (name || '').match(/^[a-z]\.\D*(\d+)(?:_\D*(\d+))?/) || []; return [Number(a), Number(z || a)]; }, inSpan = (name, n) => { const [a, z] = spans(name); return a <= n && n <= z; };
/* A frameshift by its place: “L254fs” is short for L254Ffs*34, and L254Rfs*10 is another one there. short: no more than the place was typed. */
function shiftIn(text) {
  const m = norm(text).match(/^([a-z]{3}|[a-z])?(\d{1,4})([a-z]{3}|[a-z])?fs(.*)$/), name = m && m[1] || '', letter = (name.length === 3 ? LETTER[name] || '' : name).toUpperCase(); return m && (!name || letter && letter === residue(Number(m[2]))) ? { n: Number(m[2]), short: !m[3] && /^[*x?]*$/.test(m[4]) } : null;
}
/* How well a gene change fits a place: at that codon, at that letter of the DNA, or only by a name that begins like it, as the older name N97S does for “N97”. */
function atPlace(e, spot, q) {
  const names = e.keys.map(k => k.norm), c = D.changes[e.label], dna = c.dna.some(d => inSpan(d.dna, spot.n));
  if (spot.cdna) return dna ? 900 : names.some(k => k.startsWith(q)) ? 110 : 0;
  const codon = c.codon === spot.n || inSpan(c.protein, spot.n); if (spot.protein && codon && (!spot.letter || residue(spot.n).toLowerCase() === spot.letter)) return 900;
  return spot.letter ? Math.max(0, ...names.filter(k => k.startsWith(q)).map(k => /\d/.test(k[q.length] || '') ? 110 : 125)) : spot.dna && dna ? 125 : 0;
}
function rank(text) {
  const q = norm(text), spot = placeIn(text), words = plain(text), end = /s$/.test(q) && !/s$/.test(words) ? ' ' : ''; if (!q) return [];   // “hears” has lost its s in plain(), so it is a whole word there, and not the beginning of “heart”
  const whole = likeChange(q) && ` ${plain(q)} `, turned = words.split(' ').some(w => TURNS.has(w)), far = (key, typed) => Math.min(200, key.length - typed.length), scored = [], shift = shiftIn(text);
  for (const e of INDEX) {
    const change = e.kind === 'Change'; let best = 0;
    if (shift && change && D.changes[e.label].kind === 'frameshift' && D.changes[e.label].codon === shift.n) best = shift.short ? 900 : 125;
    if (spot) { best = change ? atPlace(e, spot, q) : e.keys.some(k => k.norm === q) ? 1000 : spot.letter && e.keys.some(k => ` ${k.words}`.includes(` ${q}`)) ? 110 : 0; if (best) scored.push([best * 1000 + e.weight, best, e]); continue; }
    for (const k of e.keys) best = Math.max(best, Math.min(k.most, k.norm === q || !change && words && k.words === words ? (k.sure ? 1000 : 600)
      : whole ? (!change && ` ${k.words} `.includes(whole) ? 120 : 0)   // the title of a paper may name it
      : k.norm.startsWith(q) ? cut(k.norm, q) ? 125 : 500 - far(k.norm, q) : !change && words && (k.words + ' ').startsWith(words + end) ? cut(k.words, words) ? 125 : 500 - far(k.words, words)
      : q.length > 2 && (change ? holds(k.norm, q) : words && (turned || !k.turns) && holds(k.words + ' ', words + end)) ? 120 : 0));
    for (const k of best < 1000 && !whole ? e.typed : []) best = Math.max(best, k === q ? 1000 : k.startsWith(q) ? 400 - far(k, q) : 0);
    if (best) scored.push([best * 1000 + e.weight, best, e]);
  }
  return scored.sort((a, b) => b[0] - a[0] || a[2].label.localeCompare(b[2].label)).map(([, best, e]) => ({ ...e, exact: best === 1000, begins: best > 125 && best !== 600, named: best >= 600 }));
}
/* The first of each name. */
const once = list => { const seen = new Set(); return list.filter(e => !seen.has(e.kind + e.label) && seen.add(e.kind + e.label)); };
/* The words of a text that look like the name of a change, and those of them that are not here. */
const apartAt = text => text.split(/[\s,;()]+/).filter(w => norm(w)), changesIn = text => likeChange(norm(text)) ? [text.trim()] : apartAt(text).filter(w => likeChange(norm(w))), notHere = text => changesIn(text).filter(w => !NAMED.has(norm(w)));
/* A text taken apart: the changes in it that are here, what the rest of it means, and whether other words are left. “N98S mutation” is only a change, and “N98S hearing loss” is a change and a sign. */
const AROUND = some('NEFL CMT CMT2E Charcot Marie Tooth disease gene mutation variant change missense nonsense frameshift truncating pathogenic protein DNA and or but versus vs plus wt wild type wildtype related');
/* The kinds of change that a text may name, and the words that leave out what comes behind them, as in “hearing loss without N98S”. */
const KINDS = { __proto__: null, missense: ['missense'], nonsense: ['nonsense'], frameshift: ['frameshift'], truncating: ['nonsense', 'frameshift'] }, LEAVES = some('no not non without except excluding exclude besides minus neither nor regardless irrespective'), GENE = some('NEFL gene mutation variant CMT CMT2E Charcot'), JOINS = some('and or but versus vs plus');
/* What people paste, or write around a name, taken off: the address of a paper, “PMID:”, “et al.”, a question mark, and the other copy of the gene, as in N98S/WT. A minus sign behind a finding says that it is not there. */
/* Plus and minus, as in a form or a note: “tremor-”, “tremor (+), ataxia (-)”, “hearing loss +/- tremor”. A minus with a space on both sides is taken as a dash, unless the text has more such marks and ends in one. */
const JOINING = /^\s+(?:but|and|or|while|whereas|although|though|however|yet|with|plus|in|for|among|of)\b|^\s*[+&|/]/i;
const REPLIES = some('yes no not never none without absent negative denies denied positive present normal abnormal intact preserved unaffected unimpaired affected impaired excluded');
function withMarks(text) {
  let t = text.replace(/\b([a-z]{1,3}\d{1,4}(?:[a-z]{1,3}|\*)|\d{1,4}[acgt]>[acgt])\)?\s*\+\s*\/\s*[-\u2010-\u2015\u2212](?=[\s,;.)]|$)/gi, '$1 ').replace(/\s*\(\s*(?:\+\s*\/\s*[-\u2010-\u2015\u2212]|[-\u2212]\s*\/\s*\+|\u00b1)\s*\)/g, ' yes or no').replace(/\s*(?:\+\s*\/\s*[-\u2010-\u2015\u2212]|[-\u2212]\s*\/\s*\+|\u00b1)\s*(?=$|[,;.])/g, ' yes or no').replace(/(?:^|\s+)(?:\+\s*\/\s*[-\u2010-\u2015\u2212]|[-\u2212]\s*\/\s*\+|\u00b1)\s*(?=[a-z])/gi, ' with or without ').trim()
    .replace(/\s*\(\s*[-\u2010-\u2015\u2212]+\s*(ve)?\s*\)\s*/gi, ' negative ').replace(/\s*\(\s*\++\s*(ve)?\s*\)\s*/gi, ' present ').replace(/\s[-\u2010-\u2015\u2212]ve\b/gi, ' negative').replace(/\s\+ve\b/gi, ' present');
  const MARK = /(^|\S+)\s([-\u2010-\u2015\u2212]+|\++)(?=\s|$|[,;.])/g, marks = t.match(MARK) || [], answered = before => before.split(/[,;.]|\s[-+\u2010-\u2015\u2212]+\s/).pop().split(/\s+/).some(w => REPLIES.has(plain(w)));
  if (marks.length > 1 && /\s[-+\u2010-\u2015\u2212]+\s*$/.test(t)) t = t.replace(MARK, (all, w, m, at, whole) => changeOf(w).length ? w : answered(whole.slice(0, at + w.length)) ? w + ', ' : `${w} ${m[0] === '+' ? 'present' : 'negative'}${/^\s+[a-z]/i.test(whole.slice(at + all.length)) && !JOINING.test(whole.slice(at + all.length)) ? ',' : ''}`);
  t = t.replace(/\s[-\u2010-\u2015\u2212]+\s*(?=$|[,;.:|/]|[-+&\u2013\u2014]\s)/g, ' negative ').replace(/\s\++\s*(?=$|[,;.:|/]|[-+&\u2013\u2014]\s)/g, ' present ').trim();
  const attached = /([a-z][a-z' -]*[a-z])([-\u2010-\u2015\u2212]+|\++)(?=[\s,;.:)|/]|$)/gi, several = (t.match(/[a-z)][-+\u2212](?=[\s,;.]|$)|\b(?:present|negative|positive)\b/gi) || []).length > 1;
  return t.replace(attached, (all, words, mark, at, whole) => {
    const w = words.split(' '), named = [5, 4, 3, 2, 1].some(n => { if (n > w.length) return false; const tail = w.slice(-n).join(' '), m = meant(tail); return m && m.sign && !m.bare || /^(knee|ankle|patellar|achilles|tendon|deep tendon)? ?(reflex(es)?|jerks?)$/i.test(tail); }), next = whole.slice(at + all.length);
    return !named || !(mark[0] === '+' || several || !next.trim() || /^\s*[,;.:)]/.test(next) || JOINING.test(next) || changeOf(next.trim().split(/\s+/)[0]).length) ? all : `${words} ${mark[0] === '+' ? 'present' : 'negative'}${/^\s+[a-z]/i.test(next) && !JOINING.test(next) && !changeOf(next.trim().split(/\s+/)[0]).length ? ',' : ''}`;
  });
}
/* Where one statement ends and the next begins, in a text without commas: “hearing normal/no tremor”, “tremor—no ataxia”, “tremor yes ataxia no”, “positive tremor negative ataxia”. */
const SAYS = some(`yes no not never none without absent negative denies denied positive present normal abnormal intact preserved unaffected unimpaired unremarkable spared affected impaired reduced decreased diminished lost weak poor good bad fine ok okay brisk increased elevated raised high low lacks lacking excluded seen found`);
function parted(text) {
  const kind = w => SAYS.has(plain(w)) ? 's' : !plain(w) || changeOf(w).length || KINDS[plain(w)] || plain(w).split(' ').every(little) ? '' : 'n', kindsOf = t => t.split(/\s+/).map(kind).join('');
  const named = t => { const cut = cutUp(t); return !!cut && cut.told.length > 0; }, bits = text.replace(/\s*[|\u2022\u00b7\t\r\n]+\s*/g, ', ').replace(/(:\s*(?:yes|no|none|present|absent|positive|negative|normal|abnormal|reduced|impaired|affected|lost|intact|brisk|weak|poor|good|ok|fine)\b)\s+(?=[a-z][a-z -]{1,40}:)/gi, '$1, ')
    .split(/(\s*[,;]\s*|\.\s+|\s+(?:and|or|but|with|plus|while|whereas|although|though|however|yet)\s+|\s*\/\s*|\s*[\u2013\u2014]\s*|\s+-\s+|:\s+)/i);
  for (let i = 1; i < bits.length; i += 2) {
    let from = i - 1; while (from > 1 && bits[from - 1] === ': ') from -= 2; const before = bits.slice(from, i).join(''), by = bits[i], a = kindsOf(before), z = kindsOf(bits[i + 1]), slash = by.includes('/'); if (/\d$/.test(bits[i - 1]) && /^\d/.test(bits[i + 1]) || /(charcot|marie)$/i.test(bits[i - 1]) || !bits[i - 1].trim() || !bits[i + 1].trim()) continue;
    const dash = /^\s+[-\u2013\u2014]\s+$|\u2014/.test(by), own = /[/\u2013:]/.test(by) && a.includes('n') && z.includes('n') && (by.includes(':') ? /^s|s$/.test(a) : /^s|s$/.test(z) || /s$/.test(a) && !(/^s/.test(a) && !z.includes('s'))) && named(before) && named(bits[i + 1]);   // but not “mild/no tremor”
    if (dash || own) bits[i] = ', '; else if (slash && (/s$/.test(a) && /^s/.test(z) || a.includes('n') && z.includes('n') && named(before) && named(bits[i + 1]))) bits[i] = ' or ';   // “reduced/absent reflexes”, “tremor/ataxia”
  }
  return bits.map((bit, i) => i % 2 ? bit : styled(bit, kind)).join('');
}
/* “Tremor yes ataxia no” has the answer behind each name, “positive tremor negative ataxia” before it. With both or neither, it stays unclear. */
function styled(bit, kind) {
  const typed = bit.split(/(\s+)/), clear = put => put.split(/,\s*/).every(t => { const cut = cutUp(t.replace(/\byes\b/gi, 'present')); return cut && cut.told.length > 0 && !cut.odd.some(w => w.split(' ').some(x => SAYS.has(plain(x)))); }), at = typed.map((w, i) => i % 2 ? '' : kind(w)), all = at.map((k, i) => [k, i]).filter(x => x[0]), runs = all.filter(([k, i], n) => k === 's' && (!n || all[n - 1][0] !== 's')); if (runs.length < 2 || all[0][0] === all[all.length - 1][0]) return bit;
  if (/\bwithout\b/i.test(bit) || runs.some(([, i]) => /^(not|never)$/i.test(typed[i]) && at[i + 2] !== 's')) return bit;   // “hearing not very bad”
  if (all[0][0] === 's') for (const [, i] of runs.slice(1)) typed[i - 1] = ', ';
  else for (const [, i] of runs) { let z = i; if (/^(not|never)$/i.test(typed[i])) while (at[z + 2] === 's') z += 2; if (all[all.length - 1][1] > z) typed[z] += ','; }
  const put = typed.join(''); return clear(put) ? put : bit;   // not “axonal brisk, knee jerks seen”
}
/* “Hearing, balance or speech problems” are problems of each, and a “no” before them is about all of them. */
const EACH_ONE = /\b((?:no|not|without|denies|denied|never had|never|any)(?: any| known)? )?((?:[a-z]+ )?[a-z]+(?:\s*[,/]\s*(?:[a-z]+ )?[a-z]+)*(?:,? (?:or|and|nor) |\s*\/\s*)(?:[a-z]+ )?[a-z]+) (problems?|issues?|difficult(?:y|ies)|troubles?|impairments?|deficits?|abnormalit(?:y|ies)|disturbances?|loss|disorders?)\b/gi;
const shared = text => text.replace(EACH_ONE, (all, no = '', list, what, at, whole) => {
  if (SAYS.has(plain(whole.slice(0, at).trim().split(/\s+/).pop()))) return all;   // “normal vibration sense and hearing loss”
  const joined = / (and|or|nor) /i.test(list) ? RegExp.$1 : 'or', items = list.split(/,? (?:or|and|nor) |\s*[,/]\s*/i), bare = w => { const m = meant(w); return !!m && !!m.sign && m.bare; }; let lead = '';
  if (!bare(items[0]) && / /.test(items[0]) && bare(items[0].split(' ')[1])) { lead = items[0].split(' ')[0] + ' '; if (SAYS.has(plain(lead))) return all; items[0] = items[0].split(' ')[1]; }
  return items.length > 1 && items.every(bare) ? (no ? items.map(x => lead + no + x + ' ' + what).join(', ') : lead + items.map(x => x + ' ' + what).join(` ${joined} `)) : all;
});
/* “Weak hands and feet” are weak hands and weak feet, each a sign of its own. */
const LIMB = '(?:(?:the|his|her|my|their|our|your|both) )?(hands?|feet|foot|legs?|arms?|ankles?)', TWO_LIMBS = LIMB + '\\s*(and|or|/|&)\\s*' + LIMB + '\\b';
function limbs(text) {
  const joiner = by => by === '/' ? 'or' : by === '&' ? 'and' : by, apart = (a, z) => { const [x, y] = [a, z].map(w => meant('weak ' + w)); return x && y && x.sign !== y.sign; }, put = (words, to) => { text = text.replace(new RegExp('\\b' + words + '\\b', 'gi'), to); };
  put(TWO_LIMBS + ' (?:are |is |were |was )?(?:not|never) weak', (all, a, by, z) => `no weak ${a}, no weak ${z}`);
  put(TWO_LIMBS + ' (?:are |is |were |was )?weak', (all, a, by, z) => apart(a, z) ? `weak ${a} ${joiner(by)} weak ${z}` : all);
  put('weak(?:ness (?:in|of))? ' + TWO_LIMBS, (all, a, by, z) => apart(a, z) ? `weak ${a} ${joiner(by)} weak ${z}` : all);
  put(LIMB + ' (?:is |are |was |were )?(?:not|never) weak', (all, a) => `no weak ${a}`);
  put('no weakness (?:in|of) ' + LIMB, (all, a) => `no weak ${a}`); put('(?:the |his |her |my )?face (?:is |was )?(?:not|never) weak', () => 'no facial weakness');
  return text;
}
function cleaned(text) {
  const t = limbs(shared(parted(withMarks(text.trim())))).replace(/\b(?:weak|strong|poor|good|low|high|limited|(?:strength|quality|weight) of(?: the)?) evidence(?! (?:of|for)\b)/gi, 'evidence').replace(/\b(?:runs?|running) in (?:the |my |our |his |her |their |a |some )?famil(?:y|ies)\b/gi, 'inherited').replace(/([a-z]:?\s+)yes\b(?!\s*(?:\/|(?:or|and|vs|versus)\b))/gi, '$1present').replace(/\bplus (?=\d)/gi, '+ ').replace(/\b(all|everyone|everybody|anyone|anybody|everything|anything) but (?=[a-z])/gi, '$1 except ').replace(/\b((?:(?:knee|ankle|patellar|achilles|tendon|deep tendon) )?(?:reflex(?:es)?|jerks?)) (?:(?:is|are|was|were) )?(reduced|decreased|diminished|absent|lost|brisk|increased|normal) or (reduced|decreased|diminished|absent|lost|brisk|increased|normal)\b/gi, '$2 or $3 $1').replace(/\b(with|without|has|have|can|yes|present|positive|no|absent|negative)\s*\/\s*(?=(with|without|not|no|cannot|can['’]?t|yes|present|positive|absent|negative)\b)/gi, '$1 or ').replace(/\bwith (?:or|and|vs\.?|versus) without ((?:an? |the |any )?(\S+))/gi, (all, what, w) => changeOf(w).length || KINDS[plain(w)] || GENE.has(plain(w)) ? 'regardless of ' + what : all).replace(/\b(?:with|in) (\S+) (?:or|and) (?:without|not in) \1(?=\s|$)/gi, (all, w) => changeOf(w).length || KINDS[plain(w)] ? 'regardless of ' + w : all).replace(/^(https?:\/\/)?(www\.|pubmed\.|pmc\.)?ncbi\.nlm\.nih\.gov\/(pubmed\/|(pmc\/)?articles\/)?(pmc\d+|\d+)\b.*$/i, '$5').replace(/^(https?:\/\/)?(dx\.)?doi\.org\//i, '')
    .replace(/\b(pmid|pubmed( id| number)?)\s*[:#]?\s*(?=\d{5,9}\b)/gi, '').replace(/\bpmc(id)?\s*[:#]?\s*(pmc)?(?=\d{5,9}\b)/gi, 'PMC').replace(/\bdoi\s*[:#]?\s*(?=10\.\d)/gi, '').replace(/[,\s]+(et\.?\s+al\b\.?|(and|&)\s+(colleagues?|co-?workers?|others)\b)[,\s]*/gi, ' ')
    .replace(/[?!]+(?=\s|$|[)"”’'])/g, '').replace(/\bw\/\s?o\b/gi, 'without').replace(/\bw\/(?=\s)/gi, 'with').replace(/\b[hc]\/o\b/gi, '').replace(/\bnon-(?=[a-z]{1,3}\d)/gi, 'non ')
    .replace(/\b([a-z]{1,3}\d{1,4}([a-z]{1,3}|\*)|\d{1,4}[acgt]>[acgt])\)?\s*[/+-]\s*(wt|wild[ -]?type|[+=-]|normal)(?![a-z0-9])/gi, '$1 ').replace(/\b([a-z]{1,3}\d{1,4}([a-z]{1,3}|\*)|\d{1,4}[acgt]>[acgt])\)?[/+-](?=[a-z(])/gi, '$1 ').replace(/^(wt|wild[ -]?type|[+=]|normal)\s*\/\s*(?=(p\.)?\(?[a-z]{1,3}\d)/i, '')
    .replace(/\bneg\b\.?/gi, 'negative').replace(/\bpos\b\.?/gi, 'present').replace(/\s[&+]\s+(?=[a-z])/gi, ' and ').replace(/\bU\.\s?S\.(\s?A\.)?(?=\W|$)/g, 'USA').replace(/\b(in|from) (the )?us\b(?! (all|to|about)\b)/gi, '$1 the USA').replace(/\bUS\b/g, (us, at, all) => /[a-z]/.test(all) || /^(\S+ )?US$/.test(all) ? 'USA' : us)
    .replace(/^can ((?:(?!(?:not|no|cannot|who|that|cause|causes|occur|affect|lead|get|have|develop|be|happen|still|ever|always|usually|normally|also|walk|run|stand|hear)\b)\S+ ){1,7}?)((?:(?:still|ever|always|usually|normally|also) )*)(walk|run|stand|hear)\b/i, '$1can $2$3').replace(/(.)\s+(in|with|of|for|from)\s+((people|patients|someone|cases)\s+(with|of)\s+)?(the\s+)?(CMT|CMT\s?2E|NEFL([- ](CMT|gene))?)$/i, '$1')
    .replace(/\b(weakness|wasting) in (?=(?:the |his |her |my |their |both )?(?:hands?|feet|foot|legs?|arms?|face)\b)/gi, '$1 of ')
    .replace(/\b(walk(?:s|ed|ing)?) (?:with|without) ?(?:or|and|\/) ?(?:with|without) (?:an? |any |the |his |her |their )?(?:walking )?(?:help|aids?|support|assistance|braces?|orthos[ei]s|afos?|splints?|canes?|sticks?|crutch(?:es)?|walkers?|frames?|devices?)\b/gi, '$1 with or without help')
    .replace(/^(.+?)([\s,;:(]*\b(?:yes|no|present|absent|positive|negative)\s*(?:\/|or|and|vs\.?|versus)\s*(?:yes|no|not|none|present|absent|positive|negative)\)?|[\s,;]+(?:or|vs\.?|versus)\s+(?:not|no|none))\s+(?:in|among|for|with)\s+(\S+)$/i, (all, what, ends, w) => changeOf(w).length || KINDS[plain(w)] ? `${w} ${what}${ends}` : all).trim();   // “hearing loss or not in N98S” leaves nothing out
  return t;
}
const endsOff = (words, drop) => { let a = 0, z = words.length; while (a < z - 1 && drop(plain(words[a]), a)) a++; while (z > a + 1 && drop(plain(words[z - 1]), z - 1)) z--; return words.slice(a, z); };
/* “Absent or reduced” is less, whichever it is. The reflexes have a column that keeps the two apart. */
const partly = raw => {
  const text = raw.replace(/\bany ?more\b|\bany longer\b/gi, ''), near = (words, way) => [1, 2, 3, 4].some(n => { const m = PHRASES.get((way ? words.slice(0, n) : words.slice(-n)).join(' ')); return m && (!way || m[1] === way); }), named = words => [0, 1].some(a => [1, 2, 3, 4].some(n => a + n > 1 && PHRASES.has(words.slice(a, a + n).join(' ')))); if (/reflex|jerk/i.test(text)) return text;
  return text.replace(/\b(absent|lost|no)\s*(\/|or|to)\s*((severely|markedly|mildly|slightly) )?(?=(reduced|decreased|diminished|impaired|weak|low|poor)\b)/gi, (all, ...more) => { const [at, whole] = more.slice(-2); return near(plain(whole.slice(0, at)).split(' ')) && named(plain(whole.slice(at + all.length).split(/[,;.:()]/)[0]).split(' ')) ? all : ''; })   // “hearing absent or reduced”, but not “tremor absent or weak feet”
    .replace(/\b(reduced|decreased|diminished|impaired|weak|low|poor)\s*(\/|or|to)\s*(completely |totally )?(absent|lost|no)\b/gi, (all, how, by, fully, none, at, whole) => /no/i.test(none) && !near(plain(whole.slice(at + all.length)).split(' '), 'less') ? all : how);   // “weak or no grip”, but not “weak or no tremor”
};
const NO_GENE = /\b((?:NEFL|gene|mutation|variant)(?:[\s-]+(?:NEFL|gene|mutations?|variants?))*)[\s-]+(?:(?:is|was) )?(?:negative|absent|excluded|ruled out|not found)\b/gi;
/* The places of the words that a “not” stands right before, with nothing but small words between. */
const turns = w => plain(w).split(' ').some(x => TURNS.has(x) || UNSURE.has(x));
function behindNot(words) {
  const out = new Set(); let on = false;
  words.forEach((w, i) => { if (turns(w)) on = !(/^(absent|negative|excluded|denied|ruled)$/.test(plain(w)) && /^(in|on|at)$/i.test(words[i + 1])); else if (!plain(w).split(' ').every(x => FILLS.has(x) || WHOSE.has(x))) { if (on) out.add(i); on = false; } });
  return out;
}
/* A text without the words that say whose question it is, or only that something is there, as in “does not cause tremor” and “no tremor was seen”. Beside a “not” or a “can” no more than that may be left out, and a side or a part of the body, unless the “not” is about just that. “Hearing is not usually affected” does not say that it never is. */
const WHOSE = some(`he she they i im me my mine you your we our us him them it its his her hers their this that these those here what when where why which who whom whose how son daughter child children baby kid mother father brother sister husband wife
  will would could shall should also ever really please anyone anybody someone somebody cause causing develop developing developed get getting suffer suffering experience lead leading show showed found seen observed noted noticed detected need needed use using require required`), SIDE = some('left right both side sided bilateral bilaterally unilateral unilaterally on at');
const NO_CAUSE = /\b(not|never|cannot|(ca|wo|do|does|did|has|have)n['’]?t)\s+((also|really|ever)\s+)?(cause|causing|develop|get|have|suffer from|experience|lead to|show|need|use|require)\s+(?=\S)/gi;   // so that “not cause walking problems” is “no walking problems”
function onlyAsked(text) {
  const some = (words, drop) => { const kept = inNames(words), tied = behindNot(words); return words.filter((w, i) => kept.has(i) || !plain(w).split(' ').every(x => drop(x, tied.has(i)))); }, whose = some(text.replace(NO_CAUSE, 'no ').split(/\s+/).filter(w => plain(w)), x => WHOSE.has(x)), jerks = /reflex|jerk/i.test(text);
  return (meant(whose.join(' ')) ? whose : some(whose, (x, tied) => !tied && (CONTEXT.has(x) || SIDE.has(x) || BODY.has(x) && !(jerks && (KNEE.has(x) || ANKLE.has(x)))))).join(' ').replace(/[,;.]+$/, '');
}
/* Whether a “not”, a “can” or a word of doubt is in a text. */
const wavers = (text, which = [TURNS, UNSURE, ABLE]) => plain(text).split(' ').some(x => which.some(set => set.has(x)));
/* The signs that a text speaks of, by any word for them (ways: only by some), with the words that it has for each. Not where a word that is not known here stands before, as in “optic atrophy”. */
function signsIn(text, ways = /./) {
  const typed = text.split(/\s+/).filter(w => plain(w)), all = typed.flatMap((w, i) => plain(w).split(' ').map(x => [x, i])), out = [], known = w => [ASKED, AROUND, CONTEXT, LOWER, HIGHER, BAD, THERE, BESIDE, BODY, TURNS, FINE, ABLE, UNSURE].some(set => set.has(w));
  const at = (i, n) => PHRASES.get(all.slice(i, i + n).map(x => x[0]).join(' ')), first = new Set();
  for (let i = 0, before = true; i < all.length; i++) {
    let n = Math.min(all.length - i, LONGEST); while (n && !(at(i, n) && ways.test(at(i, n)[1]))) n--;
    if (n && before && !first.has(at(i, n)[0])) { first.add(at(i, n)[0]); out.push({ sign: at(i, n)[0], words: typed.slice(all[i][1], all[i + n - 1][1] + 1).join(' ').replace(/^[\s,;:.()“”"]+|[\s,;:.()“”"]+$/g, '') }); }
    before = n > 0 || (/^\d+$/.test(all[i][0]) ? before : known(all[i][0])); i += Math.max(n, 1) - 1;   // “type 2 diabetes” is not the type I that is here
  }
  return out.slice(0, 4);
}
/* The same text is asked for several times while one key is typed: each is read once. */
const readOnce = read => { const kept = new Map(); return text => { if (!kept.has(text)) { if (kept.size > 300) kept.clear(); kept.set(text, read(text)); } return kept.get(text); }; };
const takenApart = readOnce(raw => {
  const text = cleaned(raw); if (changeOf(text).length) return { changes: uniq(changeOf(text)), kinds: [], out: [], rest: '', open: '', gaps: '', said: null, left: false, either: false };
  const put = partly(text).replace(/\b((?!(?:or|and|vs|versus|yes|with|has|have|had|is|was|are|were)\b)[a-z]\w*[:?]?\s+)no(?=\s*[,;]|\s+(?:in|for|among|of)\b)/gi, '$1absent').replace(/\b(other|rather) than\b|\b(apart|aside) from\b|\binstead of\b/gi, 'except').replace(/\b(not|never) (caused by|due to|because of|from|explained by|linked to|carrying|a carrier of)\b/gi, 'without').replace(NO_GENE, 'without $1').replace(/\bnegative (for )?(?=(an? |the |any )?(NEFL|gene|mutation|variant)\b)/gi, 'without '), all = apartAt(put), named = w => changeOf(w).length ? changeOf(w) : KINDS[plain(w)] || [], small = w => FILLS.has(plain(w)) || AROUND.has(plain(w)) && plain(w) !== 'but', out = [], gone = new Set();
  all.forEach((w, i) => {   // out: the changes, or kinds of change, that the text leaves out
    if (!LEAVES.has(plain(w))) return; let j = i + 1; while (j < all.length && !named(all[j]).length && small(all[j]) && !DEGREE.has(plain(all[j])) && !/^(sign|symptom)$/.test(plain(all[j]))) j++;   // but not “hearing loss, not severe in N98S” or “carriers without signs in R23G”
    if (j < all.length && named(all[j]).length) for (gone.add(i).add(plain(all[i - 1] || '') === 'but' ? i - 1 : i); j < all.length && (named(all[j]).length || small(all[j])); j++) { out.push(...named(all[j])); gone.add(j); }
    else if (all.slice(i + 1, j).some(x => GENE.has(plain(x)))) for (out.push('NEFL'); i < j; i++) gone.add(i);   // “without a NEFL mutation”
  });
  const words = all.filter((w, i) => !gone.has(i)), rest = words.filter(w => !changeOf(w).length), kept = inNames(rest), tied = behindNot(rest), turned = rest.some(turns), few = rest.filter((w, i) => kept.has(i) || !AROUND.has(plain(w)) || tied.has(i) || turned && JOINS.has(plain(w)));   // “mild or no tremor” keeps its “or”
  const changes = uniq(words.flatMap(changeOf)), kinds = changes.length ? [] : uniq(rest.flatMap(w => KINDS[plain(w)] || []));   // kinds: “nonsense tremor”
  let at = 0; const open = put.split(/([\s,;()]+)/).filter((w, i) => i % 2 || norm(w) && !gone.has(at++) && !named(w).length).join('').replace(/[()]/g, ' ').replace(/^([\s,;:]|(and|or|but|plus|vs|versus)\b)+|[\s,;:]+((in|of|with|for|and|or|but|on|at|by)[\s?.!]*)?$/gi, '');
  at = 0; const gaps = put.split(/([\s,;()]+)/).map((w, i) => i % 2 || !norm(w) ? w : gone.has(at++) || named(w).length ? 'here' : w).join('').replace(/[()]/g, ' ').replace(/\bhere(?:(?:\s*(?:[,;:/]|\b(?:and|or|vs\.?|versus|plus|but)\b))*\s*\bhere\b)+/g, 'here').replace(/^([\s,;:]|(here|and|or|but|plus|vs|versus)\b)+|[\s,;:]+((here|in|of|with|for|and|or|but|on|at|by)\b[\s?.!,;:]*)*$/gi, '');
  return { changes, kinds, out: uniq(out), rest: rest.join(' '), open, gaps, said: rest.some(w => likeChange(norm(w)) && !PHRASES.has(plain(w))) ? null : meant(rest.join(' ')) || meant(open) || meant(endsOff(rest, (w, i) => AROUND.has(w) && !kept.has(i) && !tied.has(i)).join(' ')) || meant(few.join(' ')) || (changes.length || kinds.length) && (meant(onlyAsked(few.join(' '))) || !turned && meant(less(few.join(' '), w => !FILLS.has(w) && ASKED.has(w)))) || null, left: out.length > 0 || few.some(w => !FILLS.has(plain(w))), either: all.some(w => /^(regardless|irrespective)$/i.test(w)) };
});
/* First the text as a whole. If that is no exact name, each change named in it, "NM_006158.5(NEFL):c.293A>G (p.Asn98Ser)" or "T88P Mul", and then whatever holds every word, in any order. Words that turn something round are not looked for one by one. */
function holding(text, left) {
  const whole = rank(text), words = apartAt(text); if (words.length < 2 || whole.some(e => e.exact)) return whole;
  const parts = words.flatMap(w => likeChange(norm(w)) ? [` ${plain(norm(w))} `] : plain(w).split(' ').filter(x => !FILLS.has(x) && !QUESTION.has(x) && !ABLE.has(x) && (x.length > 1 || /\d/.test(x))).map(x => /^\d+$/.test(x) ? ` ${x} ` : x)), has = (k, w) => !k.turns && (w[0] === ' ' ? ` ${k.words} `.includes(w) : holds(k.words, w));
  return [...words.filter(w => changeOf(w).length).flatMap(w => rank(w).filter(e => e.kind === 'Change' && changeOf(w).includes(e.label))).map(e => ({ ...e, exact: !left, begins: !left })), ...whole,
    ...(parts.length && !plain(text).split(' ').some(w => TURNS.has(w)) ? INDEX.filter(e => e.kind !== 'Change' && parts.every(w => e.keys.some(k => has(k, w)))).sort((a, b) => b.weight - a.weight) : [])];
}
/* What the box finds. Words that rule a sign out lead to the people who are said not to have it, and to nobody who has it. Words about reflexes lead to no other reflexes. A word such as “hearing”, which says neither yes nor no,
   brings up both and opens neither. Beside the name of a change, a sign is looked for only among the people with that change. */
const FILTERS = { __proto__: null, q: (p, v) => inRecord(p, v), change: (p, v) => p.change === v, kind: (p, v) => geneOf(p).kind === v, region: (p, v) => geneOf(p).region === v, sign: (p, v) => hasSign(p, v), also: (p, v) => hasSign(p, v), not: (p, v) => lacksSign(p, v), knee: (p, v) => p.analysis.knee_reflexes === v, ankle: (p, v) => p.analysis.ankle_reflexes === v,
  type: (p, v) => p.analysis.neuropathy_group === v, disease: (p, v) => p.analysis.disease === v, onset: (p, v) => (p.analysis.onset_group || 'not given') === v, walks: (p, v) => p.analysis.walking === v, country: (p, v) => (p.analysis.country || '').split('; ').includes(v), has: (p, v) => p.has.includes(v), sex: (p, v) => p.analysis.sex === v,
  paper: (p, v) => p.paper === v, denovo: (p, v) => freshIn(p) === v, copies: (p, v) => copiesOf(p) === v, ill: (p, v) => illOf(p) === v }, fits = (p, x) => FILTERS[x.key](p, x.value);
/* What a text holds beside a change or a kind of change, where it is something else that the page People can filter by, as in “N98S in Japan”, “nonsense, axonal” or “N98S began before 10”, or the name of a topic. */
const asFilter = e => { const all = /^#\/people\?/.test(e.go) ? [...new URLSearchParams(e.go.slice(9))] : []; return all.length === 1 && !['change', 'kind', 'sign', 'not', 'q'].includes(all[0][0]) ? { key: all[0][0], value: all[0][1], entry: e } : null; };
const smallWord = w => ASKED.has(w) || CONTEXT.has(w) || AROUND.has(w), nameOf = e => /Country|Paper|Disease/.test(e.kind) ? e.label : low(e.label), filtersIn = text => { for (const t of uniq([text, core(text)]).filter(Boolean)) { const all = [...rank(t).filter(e => e.exact), ...ageMeant(t)].map(asFilter).filter(Boolean); if (all.length) return all; } return []; };
function besides(text) {
  const rest = nameless(text); if (!less(rest, smallWord)) return { more: [], topics: [] };   // “N98S mutation”, “N98S in CMT2E”
  for (const t of uniq([rest, core(rest), core(rest).replace(/^(head|rod|tail)$/i, '$1 domain'), wavers(rest) ? '' : less(rest, smallWord)]).filter(Boolean)) { const hits = [...rank(t).filter(e => e.named), ...ageMeant(t)], more = hits.filter(e => e.exact || /onset/.test(e.go)).map(asFilter).filter(Boolean), topics = hits.filter(e => e.kind === 'Topic' && !asFilter(e)); if (more.length || topics.length) return { more, topics }; }
  return { more: [], topics: [] };
}
const search = text => found(text).all;
/* A question, tried without the words that only ask: “does CMT2E cause hearing loss” is about hearing loss. First with the small words that a sign may need, as in “able to walk”. short: what it was tried with. */
function less(text, drop) {   // words that belong to the name of a sign stay, and so do those that say which age is meant, as in “onset before 10”
  const typed = text.split(/\s+/).filter(w => plain(w)), keep = inNames(typed), aged = /decade/i.test(text) || /\d|\b(year|month)/i.test(text) && plain(text).split(' ').some(x => BEGAN.has(x));
  return typed.filter((w, i) => keep.has(i) || !plain(w).split(' ').every(x => drop(x) && !(aged && (limit(x) || BY_AGE.has(x))))).join(' ').replace(/[,;.]+$/, '');
}
/* Without the small words at both ends, for the sentence that says what was looked for. */
const core = text => endsOff(text.split(' '), w => FILLS.has(w) && w !== 'sign' && w !== 'symptom').join(' ');
/* “Tremor or not”, “with or without tremor” and “tremor yes/no” ask for both sides. What is left when that is taken off. */
const ASKS_BOTH = [[/[\s,;:(]*\b(yes|present|positive)\s*(\/|or|and|vs\.?|versus)\s*(no|not|none|absent|negative)\)?$/i, ''], [/[\s,;:(]*\b(no|none|absent|negative)\s*(\/|or|and|vs\.?|versus)\s*(yes|present|positive)\)?$/i, ''], [/[\s,;]+(or|and|vs\.?|versus)\s+(not|no|without|none|absent|negative)$/i, ''],
  [/\b(walk(?:s|ed|ing)? )?(with|has|have|having|can)\s*(\/|or|and|vs\.?|versus)\s*(without|not|no|has not|have not|cannot|can['’]?t|can not)\b/gi, (all, walks, one) => walks ? all : one], [/\bwhether or not\b/gi, ''], [/^(.+?)\s+(or|and|vs\.?|versus)\s+(no|not|without)\s+\1$/i, '$1']], oneSide = text => { const t = ASKS_BOTH.reduce((t, [from, to]) => t.replace(from, to), text).trim() || text; return t !== text && /reflex|jerk/i.test(t) ? t.replace(/\b(with|has|have|having) /gi, '') : t; };
const calm = e => ({ ...e, exact: false, begins: false });
/* What a text finds. short: what it was read as, where that is less than what was typed. from: the text that the results belong to. */
let lastFound = [];
function found(raw) { if (lastFound[0] !== raw) lastFound = [raw, lookUp(raw)]; return lastFound[1]; }
function lookUp(raw) {
  const typed = cleaned(raw), side = oneSide(typed), both = side !== typed && !(takenApart(typed).said || {}).sign && !rank(typed).some(e => e.exact) ? typed : '', text = both ? side : typed, words = plain(text).split(' '), all = look(text, both), sure = all.some(e => e.exact); if (sure && rank(text).some(e => e.exact)) return { all, short: '', from: text };
  const each = eachBeside(text, all, both), { odd } = besideName(text); if (each && (each.told > 1 || each.apart)) return each;   // “N98S with normal hearing and brisk reflexes”
  if (sure) return { all: odd.length ? all.map(calm) : all, short: '', from: text }; const alone = each && each.all.some(e => !all.some(x => x.go === e.go)) ? each : null; if (alone && askedOf(takenApart(text)).length) return alone; const holds = hits => !alone || alone.own.every(e => hits.some(x => x.go === e.go)) && !toldIn(text, both).some(f => f.sign && !f.two && hits.some(x => x.go === inList(f.has ? 'not' : 'sign', f.sign)));
  if (wavers(text)) { const clearer = unclear(text, all, both); return holds(clearer.all) ? clearer : alone; } if (!all.length && takenApart(text).said) return { all, short: '', from: text };   // it is clear what is meant, and nobody fits
  const bare = less(text, w => ASKED.has(w) || CONTEXT.has(w)), signs = !bare && words.length > 1 && words.some(w => w === 'sign' || w === 'symptom');
  const first = less(text, beside), other = t => t && plain(t) !== plain(text), tries = signs ? ['symptoms'] : uniq([first, less(text, w => beside(w) || BODY.has(w)), bare || less(text, w => ASKED.has(w))]).filter(other), sense = other(first) && meant(first), clear = sense && sense.sign && !sense.bare ? [first] : [];
  for (const short of all.length && !signs && !alone ? clear : tries) { const hits = look(short, both); if (hits.length && (!alone || holds(hits) || odd.length && besideName(short).length >= each.told)) return { all: hits.map(calm), short: less(short, w => ASKED.has(w) && !ABLE.has(w)) || short, from: short }; }
  return alone ? alone : !all.length && each && (each.told > 1 || !odd.length) ? each : { all, short: both ? text : '', from: text };
}
/* A text with a “not” or a “can” in it, which must not be turned round. “Can he walk” is “can walk”, and “can it affect hearing” only asks. Where it stays unclear what the “not” is about, as in “hearing did not get worse”, both sides are shown. */
const asPut = text => { const { said, changes, kinds, out } = takenApart(text), own = said && said.sign && OWN_WORDS[said.sign]; return !said || !said.sign || said.bare || out.length ? text : [...changes, ...kinds, own ? own[said.has ? 0 : 1] : (said.has ? '' : 'no ') + said.name].join(' '); };   // “he did not develop tremor” is “no tremor”
/* The findings in a text that names a change or a kind of change as well, without that name. */
const nameless = text => takenApart(text).open, besideName = readOnce(text => findings(takenApart(text).gaps));
/* Several findings beside a change or a kind of change, each by itself: “N98S with hearing loss but no tremor”. */
const filtersOf = f => f.jerks || f.any || (f.two ? [true, false] : [f.has]).map(has => wayOf(f.sign, has));
/* The changes, or the kinds of change, that a text asks about one beside the other. */
const askedOf = t => t.changes.length ? t.changes.slice(0, 4).map(c => ['change', c]) : t.kinds.map(k => ['kind', k]);
/* “Men and women with tremor” asks for two groups of people. What a text names of one kind, such as two countries, are alternatives, and so are the two sides of “hearing”: every way to take one of each. */
function oneOfEach(told) {
  let ways = [told.filter(f => !f.any && !f.two)]; for (const list of [...group(told.filter(f => f.any), f => f.any[0].key).values(), ...told.filter(f => f.two).map(f => [true, false].map(has => ({ sign: f.sign, has, of: f })))]) ways = ways.flatMap(way => list.map(f => [...way, f])).slice(0, 8);   // the first eight are the same as without the limit
  const place = f => told.indexOf(f.of || f); return ways.map(way => way.sort((a, b) => place(a) - place(b)));
}
const callFinding = f => f.says || (f.two ? OWN_WORDS[f.sign] ? 'walking' : low(GROUPED[f.sign] || f.sign) + ' or not' : OWN_WORDS[f.sign] ? OWN_WORDS[f.sign][f.has ? 0 : 1] : (f.has ? '' : 'no ') + low(GROUPED[f.sign] || f.sign));
/* What a text names beside a change. two: asked for with and without, as “hearing” is, and as the tremor in “ataxia with or without tremor”: the one right behind these words, or else the last one, as in “ataxia, tremor or not”. both: the text as it was. */
function toldIn(text, both) {
  const told = besideName(text); if (!both) return told; const signs = told.filter(f => f.sign), behind = both.match(/\b(?:whether or not|(with|has|have|having|can)\s*(?:\/|or|and|vs\.?|versus)\s*(?:without|not|no|has not|have not|cannot|can['’]?t|can not))\s+(.+)$/i);
  const first = behind && besideName((/can/i.test(behind[1] || '') ? 'can ' : '') + behind[2])[0], mine = first ? signs.filter(f => f.sign === first.sign) : [], twice = mine.length ? mine : signs.slice(-1); return Object.assign(told.map(f => twice.includes(f) ? { ...f, two: true } : f), { odd: told.odd });
}
function eachBeside(text, all, both) {
  const t = takenApart(text), groups = askedOf(t), told = toldIn(text, both), apart = told.length > 0 && (t.changes.length > 1 || !groups.length && t.out.length > 0 && !(told.length < 2 && told[0].sign)); if (!told.length) return null;
  const who = groups.map(g => g[1]).join(' or '), among = groups.length ? groups : [null], lead = told.flatMap(f => [...filtersOf(f), ...f.too || []]).flatMap(x => among.flatMap(g => peopleWith(x, g))), whole = /\bor\b/i.test(nameless(text)) ? [] : among.flatMap(g => oneOfEach(told).map(way => together(way, g))).filter(e => e && e.n);
  return lead.length ? { all: once([...whole, ...lead, ...all, ...t.kinds.flatMap(k => INDEX.filter(e => e.go === inList('kind', k)))]).map(calm), short: uniq(told.map(f => `${who} ${callFinding(f)}`.trim())).join(', '), told: told.length, own: lead, apart, both, from: text } : null;
}
/* The people who fit all of it at once, where one list can show them: that takes a filter of its own for each thing. */
function together(told, g) {
  const all = told.flatMap(filtersOf).sort((a, b) => (a.key === 'not') - (b.key === 'not')), first = all.findIndex(x => x.key === 'sign'), xs = all.map((x, i) => x.key === 'sign' && i > first ? { ...x, key: 'also' } : x); if (told.length < 2 || xs.length > told.length || uniq([...(g ? [g[0]] : []), ...xs.map(x => x.key)]).length < xs.length + (g ? 1 : 0)) return null;
  const n = COUNTED.filter(p => (!g || isOf(p, g)) && xs.every(x => fits(p, x))).length, names = all.map(x => nameOf(x.entry || INDEX.find(e => e.go === inList(x.key, x.value)) || { label: x.key === 'not' ? withoutName(x.value, GROUPED[x.value] || x.value) : `${x.key} reflexes: ${x.value}` }));
  return { kind: 'Together', label: cap([...(g ? [g[1]] : []), ...names].join(', ')), detail: many(n, 'person', 'people'), go: `#/people?${new URLSearchParams([...(g ? [g] : []), ...xs.map(x => [x.key, x.value])])}`, keys: [], weight: 0, n };
}
function unclear(text, all, both) {
  const as = { all, short: both ? text : '', from: text }; if (all.some(e => e.begins) || takenApart(text).said) return as;
  const asked = onlyAsked(text), same = t => plain(t) === plain(text);
  for (const short of uniq([asked, asked.replace(/\b(no|without)( any)? changes? (in|of|to)\b/gi, 'normal')]).filter(t => t && !same(t))) { const hits = look(short, both); if (takenApart(short).said || hits.some(e => e.exact)) return { all: hits.map(calm), short: asPut(short), from: short }; }
  const by = rank(core(asked)).filter(e => e.exact); if (by.length) return { all: by.map(calm), short: core(asked), from: core(asked) };   // “is not able to walk without help”
  const each = eachBeside(text, all, both); if (each && !wavers(text, [TURNS, UNSURE])) return each;
  if (!wavers(text, [TURNS, UNSURE])) { const short = less(text, w => ABLE.has(w) || w === 'be'), again = short && !same(short) ? found(short) : as; return again.all.length ? { ...again, all: again.all.map(calm), short: again.short || short } : as; }
  const { changes, kinds, rest } = takenApart(text), who = changes.length ? changes : kinds, told = besideName(text), clear = told.length > (who.length ? 0 : 1), some = clear ? [] : signsIn(rest), jerks = clear ? [] : jerksIn(nameless(text)), groups = askedOf({ changes, kinds }), among = x => (groups.length ? groups : [null]).flatMap(g => peopleWith(x, g));
  if (each) return each;
  return some.length || jerks.length ? { all: once([...jerks.flatMap(j => j.jerks).flatMap(among), ...some.flatMap(s => [...[true, false].flatMap(has => among(wayOf(s.sign, has))), ...(s.sign === 'loss_of_ambulation' && !who.length ? INDEX.filter(e => e.kind === 'Walking') : [])]), ...all]).map(calm), short: [...who, uniq([...jerks.map(j => j.says), ...some.map(s => s.words)]).join(' and ')].join(' '), sides: some.map(s => s.sign), from: text } : as;
}
/* The people that a text narrows it down to: those with one change, or with one kind of change. */
const amongThem = ({ changes, kinds }) => changes.length === 1 ? [['change', changes[0]]] : kinds.map(k => ['kind', k]), isOf = (p, [key, value]) => (key === 'change' ? p.change : geneOf(p).kind) === value;
/* The people with one finding (x: a filter of the page People and its value), all of them or those with one change, as far as there are any. */
const wayOf = (sign, has) => ({ key: has ? 'sign' : 'not', value: sign }), manyWith = (x, g) => COUNTED.filter(p => (!g || isOf(p, g)) && fits(p, x)).length;
function peopleWith(x, g, exact = false) {
  const n = manyWith(x, g), e = x.entry || INDEX.find(i => i.go === inList(x.key, x.value));
  return n ? [{ ...e, exact, ...(g ? { label: `${cap(g[1])}, ${nameOf(e)}`, detail: many(n, 'person', 'people'), go: inList(x.key, x.value, [g]) } : {}) }] : [];
}
function look(text, both = false) {
  const t = takenApart(text), { changes, kinds, out, rest, left } = t, said = both && t.said && t.said.sign ? { ...t.said, has: true, bare: true, places: waysOf(t.said.sign, [true, false]) } : t.said, groups = amongThem(t), lead = [], offer = go => INDEX.filter(e => e.go === go).slice(0, 1).map(e => ({ ...e, exact: false, begins: false }));
  for (const g of groups.length ? groups : [null]) for (const x of said && changes.length < 2 ? said.places : changes.length === 1 && left ? within(rest).map(sign => ({ key: 'sign', value: sign })) : []) lead.push(...peopleWith(x, g, Boolean(said && !said.bare && groups.length < 2 && !out.length)));
  if (kinds.length && said && !lead.length) return [...kinds.map(k => inList('kind', k)), ...said.places.map(x => inList(x.key, x.value))].flatMap(offer);   // nobody with this kind of change is said to have it
  if (said && !said.has && !changes.length) return once([...lead, ...INDEX.filter(e => e.rulesOut !== 'Loss of ambulation' && broader(e.rulesOut).includes(said.sign) || said.sign === 'loss_of_ambulation' && e.kind === 'Walking')]);
  const { more, topics } = !said && groups.length && !lead.length ? besides(text) : { more: [], topics: [] }, also = more.flatMap(x => groups.flatMap(g => peopleWith(x, g, more.length === 1 && groups.length === 1 && !out.length)));
  const ages = said || changes.length ? [] : ageMeant(text), held = (ages.length ? rank(text) : holding(text, left)).filter(e => !(said && (e.rulesOut || !said.sign && /[?](knee|ankle)=/.test(e.go)))), beside = changes.length > 1 && changes.length < 5 ? [{ kind: 'Topic', label: `Compare ${changes.join(', ').replace(/, ([^,]*)$/, ' and $1')}`, detail: 'side by side', go: '#/compare?' + new URLSearchParams(changes.map((c, i) => ['abcd'[i], c])) }] : [];
  return once([...lead, ...also, ...beside, ...ages, ...held, ...[...(left && !more.length ? [] : kinds), ...out].flatMap(k => offer(inList('kind', k))), ...(also.length ? [] : more.map(x => calm(x.entry))), ...topics.map(calm)]).map(e => both || said && said.bare ? { ...e, exact: false, begins: e.begins && !both } : e);
}

/* The address of a hit. Someone who typed an older name of a change is told so on its page. */
const older = c => c.dna.flatMap(d => (d.also || '').split('; ')).filter(Boolean);
const goTo = (e, raw, text = cleaned(raw)) => e.kind === 'Change' && older(D.changes[e.label]).some(n => norm(n) === norm(text)) ? `${e.go}?as=${encodeURIComponent(text.trim())}` : e.go;

/* What to say about a change that is not in the dataset: whether the name fits the gene, and what lies nearest. */
function unknown(text) {
  const q = norm(text), spot = placeIn(text); let codon, note = '', same = null;
  const dna = q.match(/^(\d+)([acgt])>([acgt])$/), protein = q.match(/^([a-z]{3}|[a-z])(\d+)([a-z]{3}|[a-z]|\*|=|fs.*)?$/);
  if (spot && !spot.letter) { codon = spot.protein ? spot.n : Math.ceil(spot.n / 3); note = spot.protein ? `Codon ${codon} of the human protein is ${LONG[residue(codon)]} (${residue(codon)}).` : `That is codon ${codon} of the human protein.`; }
  else if (dna) {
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

/* The signs that a longer text names somewhere, such as hearing loss in “bilateral hearing loss since childhood”. Only by their names, and not where another word may turn them round, or make them something else, as in “optic atrophy”. */
const BODY = some('leg foot feet arm hand knee ankle calf calves back joint hip shoulder neck limb finger toe muscle'), beside = w => !FILLS.has(w) && !ABLE.has(w) && (ASKED.has(w) || BESIDE.has(w)), UNSURE = some('neither nor either nobody hardly barely scarcely unlikely possible possibly suspected suspect question questionable rule exclude excluding resolved recovered disappeared risk'), BESIDE = some(`feel and or plus also since from at by after before during on then later first initial main bilateral unilateral left right both sided asymmetric asymmetrical symmetric symmetrical bilaterally unilaterally side recessive dominant homozygous heterozygous
  only just yet even mostly better improve improved improving progressive early late childhood infantile infancy congenital birth onset distal proximal painful painless moderate profound chronic acute new more worse worsening child children baby infant boy girl man woman male female adult son daughter mother father brother sister sibling twin i my he she age aged year month day some several many one two three`);
function within(text) {
  return plain(text).split(' ').some(w => [TURNS, FINE, ABLE, UNSURE].some(set => set.has(w))) ? [] : signsIn(text, /name/).map(s => s.sign);
}
/* A broader sign that is ruled out does not always rule out the narrower one, so those people are named apart. */
function widerRuledOut(said, to, among = COUNTED) {
  const wide = said.has || GROUPED[said.sign] ? [] : broader(said.sign).map(b => [b, among.filter(p => lacksSign(p, b)).length]).filter(x => x[1]);
  return wide.length ? [make('p', { cls: 'soft' }, 'Some papers rule out something broader, which need not rule out this: ', wide.flatMap(([b, n], i) => [i ? ', ' : '', to(b, low(b)), ` (${n})`]), '.')] : [];
}

/* What to say about a change that nobody here has. Nothing where the name does not fit the gene at all. */
function nobodyWith(name) {
  const u = unknown(name), spot = placeIn(name); if (!u) return null;
  return [make('p', {}, make('strong', {}, u.same ? 'That exact DNA change is not here, but the same change of the protein is.' : `Nobody with ${spot ? 'a change at ' : ''}${!spot || spot.letter ? name : spot.protein ? 'codon ' + spot.n : 'c.' + spot.n} is described in the papers read here.`)),
    u.note && make('p', {}, u.note), u.same && make('p', {}, link(at('change', u.same.name), `See ${u.same.name}`)),
    make('p', {}, 'Nearest changes with people: ', u.nearest.flatMap((c, i) => [i ? ', ' : '', link(at('change', c.name), c.name)]), '.'),
    make('p', { cls: 'soft' }, 'That is not proof that nobody has it. ', link('#/papers', 'Some papers could not be used'), '.')];
}
/* In how many records the very words stand, whatever they say there. */
function standsIn(text) {
  const typed = text.trim().replace(/["“”„]/g, ''), several = /\s/.test(typed), seek = several ? `"${typed}"` : typed, n = /[a-z]{3}/i.test(typed) ? COUNTED.filter(p => inRecord(p, seek)).length : 0;
  return n > 0 && make('p', {}, `The ${several ? 'words themselves stand' : 'word itself stands'} in the ${n === 1 ? 'record of one person' : `records of ${n} people`}. `, link(inList('q', seek), n === 1 ? 'See that person' : `See these ${n} people`));
}
/* The findings in a text, each as the text has it: “tremor but no ataxia” is one that is there and one that is not. An “or” behind a “no” goes on with it. Behind any other word it is not clear whether the “no” goes on, and then this says nothing. */
const bitsOf = text => text.replace(/\b(?:(?:is|are|was|were|has|have) )?(?:not|never) (?:been )?(?:seen|found|observed|detected|evident|identified|apparent|present)\b/gi, 'absent').replace(/\b(?:whereas|although|though|while(?! (?!hearing\b)\w+ing\b))\b/gi, 'but').replace(/\bwith no\b/gi, 'without').replace(/\b(walk|walks|walked|walking) without (an |any |a )?(walking )?(aids?|help|support|assistance)\b/gi, '$1 unaided').split(/(\s*[,;]\s*|\.\s+|\s+(?:and|or|but|with|plus)\s+|\s+(?=(?:without|no|not|(?:positive|negative) for|denies|absence of|never had|does not have)\s))/i);
/* Names with a joining word of their own, such as “cognitive or learning problems”, “walks with a cane” or “between 2 and 9”, in one piece. */
function inOnePiece(text) {
  const typed = text.replace(/\bold age\b/gi, 'old~age').replace(/\b(\d\w*(?: (?:years?|yrs?|months?|y|yo)(?: (?:old|of age))?)?|first|second|third|fourth|fifth|sixth|at|on|before|under|below|after|over|above) (and|or|but|to) (?=(?:the )?(?:\d|(?:first|second|third|fourth|fifth|sixth|seventh|older|younger|over|above|below|under|later|earlier|before|after|up|upwards?|more|less)\b))/gi, '$1~$2~').split(' ').filter(Boolean), out = []; nameOnly('');
  for (let i = 0; i < typed.length; i++) { let n = Math.min(8, typed.length - i); while (n > 2 && !(typed.slice(i, i + n - 1).every(w => !/[,;.]$/.test(w)) && (name => / (and|or|but|with|plus|without|no|not) /.test(name) && (PHRASES.has(name) || filterNames.has(name)))(plain(typed.slice(i, i + n).join(' '))))) n--; if (n < 3) n = 1; out.push(typed.slice(i, i + n).join('~')); i += n - 1; }
  return out.join(' ');
}
/* What a part of a text says about the reflexes of the legs, such as “absent reflexes”. */
const sayJerks = places => { const how = uniq(places.map(x => x.value)), where = uniq(places.map(x => x.key)); return `${how.join(' or ')} ${where.length < 2 ? where[0] + ' ' : ''}reflexes`; }, jerksOf = m => m && !m.sign && m.places ? [{ jerks: m.places, says: sayJerks(m.places) }] : [];
const jerksIn = text => /reflex|jerk/i.test(text) ? bitsOf(text).filter((b, i) => b && i % 2 === 0).flatMap(b => jerksOf(meant(b) || meant(onlyAsked(b)))) : [];
const DOES = /\b(walk|run|stand|hear|see|climb|jump|speak|swallow|feel|move)s?\b/, CANNOT = /\b(cannot|never|longer|not able to|longer able to|unable to) (walk(s|ed|ing)?|runs?|stands?|hears?|see|climb|jump|speak|swallow|feel|move)\b/;
/* Words that are not missed when they are left out: they only ask, say whose question it is, or name what all of this is about. “Children” is one of them in “my children”, and not in “hearing loss in children”. */
const MEASURE = some('severe mild marked slight'), ALSO_LITTLE = some('case member reported described published having among each every plus then only just yet even some several both too already currently now besides vs versus'), little = w => (FILLS.has(w) || ASKED.has(w) || AROUND.has(w) || WHOSE.has(w) || SIDE.has(w) || CONTEXT.has(w) || ALSO_LITTLE.has(w)) && !/^cmt[12]f?$/.test(w) && !TURNS.has(w) && !ABLE.has(w) && !UNSURE.has(w) && !MEASURE.has(w), AT_AN_AGE = /^(children|kids|babies|infants|toddlers|teen(ager)?s|adolescents|adults|old~age)\W*$/i, familiar = w => /^\d+$/.test(w) || little(w) || [MEASURE, LOWER, HIGHER, BAD, THERE, BESIDE, BODY, TURNS, FINE, ABLE, UNSURE].some(set => set.has(w));
/* Words that are never a part of the name of a sign: a sign right behind one of them is read, and the word is named as left out. */
const ASIDES = some(`phenotype phenotypic genotype genotypic correlation clinical clinically feature manifestation presentation presenting finding frequency prevalence incidence percentage percent proportion number rate association statistic statistics data dataset database study studies literature review report registry cohort pedigree individual subject diagnosis diagnosed course progression progress long term paediatric pediatric juvenile teenage teenager toddler older young younger elderly parent cousin relative grandmother proband
  sudden significant noticeable pronounced prominent obvious minor major subtle generalized generalised general predominant persistent permanent intermittent occasional constant serious strong extreme additional extra typical atypical classic unusual rare novel isolated combined concurrent comorbid coexisting concomitant secondary primary resting postural action intention essential kinetic coarse eventual eventually showing exhibit exhibiting display experiencing complain complaining recorded documented mentioned tested examined measured assessed evaluated confirmed probable definite chance probability odds due because linked typically sometimes commonly rarely frequently generally average median total overall
  management treatment therapy trial drug medication table figure supplement photo video image pdf article paper author journal list search compare comparison difference between across per few most other another same different similar regarding concerning info information detail overview summary explain meaning definition thanks hello`);
/* What a few words are the very name of: a sign that someone has or is said not to have, a state of the reflexes, or anything else that the page People can filter by. */
let filterNames = null; const readBefore = new Map();
function nameOnly(piece) {
  const words = piece.replace(/~/g, ' '); if (readBefore.has(words)) return readBefore.get(words); if (readBefore.size > 5000) readBefore.clear();
  filterNames = filterNames || group(INDEX.flatMap(e => { const x = asFilter(e) || /^#\/people\?kind=/.test(e.go) && !KINDS[e.label.toLowerCase()] && { key: 'kind', value: e.label.toLowerCase(), entry: e }; return x ? uniq([...e.keys.filter(k => k.sure).flatMap(k => [k.norm, k.words]), ...e.typed]).filter(Boolean).map(w => [w, x]) : []; }), x => x[0]);
  let back = null; const w = plain(words).split(' '), own = w.filter(x => !FILLS.has(x)), m = w[w.length - 1] === 'cannot' || [w[0], w[w.length - 1]].some(x => little(x) || MEASURE.has(x)) && !PHRASES.has(w.join(' ')) && !(TURNS.has(w[0]) && PHRASES.has(w.slice(1).join(' '))) ? null : meant(words) || (back = own.length === 2 && (BODY.has(own[0]) || PHRASES.has(own[1] + ' ' + own[0])) && meant(own[1] + ' ' + own[0]) || null), any = m && !m.bare || MEASURE.has(w[0]) || MEASURE.has(w[w.length - 1]) ? [] : (filterNames.get(w.join(' ')) || filterNames.get(norm(words)) || []).map(x => x[1]), aged = m || any.length || MEASURE.has(w[0]) || MEASURE.has(w[w.length - 1]) || !/\d|decade|onset|beg[aiu]n|start/i.test(words) || /^(of|the|into|in|with|his|her|their|my|and|or|to|by|at|from)$/.test(w[w.length - 1]) ? [] : ageMeant(words).map(asFilter).filter(Boolean), all = any.length ? any : aged;
  const thing = m && !m.bare ? (m.sign ? { sign: m.sign, has: m.has } : jerksOf(m)[0]) : all.length && !(m && m.sign) ? { any: all, crowd: !all.some(x => /^(onset|denovo|copies|ill)$/.test(x.key)), says: all.map(x => nameOf(x.entry)).join(' or ') } : m && m.sign ? { sign: m.sign, has: true, two: true, too: all } : null; if (thing && back) thing.back = true; readBefore.set(words, thing); return thing;
}
const ofAge = w => /^(\d.*|ago|type|later|earlier|since|for|of|into|year|month|decade)$/.test(w) || BEGAN.has(w) || BY_AGE.has(w) || !!limit(w);
/* A part of a text cut into the things that it names one after the other, as in “Korean women” or “women in a wheelchair”. odd: the words that are none of them. Nothing at all where a “not” or a “can” belongs to none of them. What stands right behind an unknown word is part of something unknown, as in “optic atrophy”. */
function cutUp(bit) {
  const typed = bit.split(/\s+/).filter(w => plain(w)), n = typed.length, spans = [], ends = new Set(), starts = new Set([n]), each = w => plain(w).split(' '), best = []; if (n > 40 || /[+]\s*\d/.test(bit)) return null; best[n] = { cost: 0, told: [], odd: [], near: false };
  for (let i = 0; i < n; i++) for (let j = Math.min(n, i + LONGEST + 2); j > i; j--) { const words = typed.slice(i, j).join(' '), thing = nameOnly(words); if (thing && (DOES.test(words) || !each(words).some(w => ABLE.has(w)))) { spans.push({ i, j, ...thing, words, over: PHRASES.has(plain(words)) ? [] : each(words).filter(w => MEASURE.has(w)) }); ends.add(j); starts.add(i); } }
  for (let i = n - 1; i >= 0; i--) {
    const w = each(typed[i]), next = best[i + 1], small = w.every(little) && !(AT_AN_AGE.test(typed[i]) && !/^(my|our|your|his|her|their)$/i.test(typed[i - 1] || '')), word = typed[i].replace(/~/g, ' ').replace(/^[^a-z0-9]+|[^a-z0-9%+]+$/gi, '');
    best[i] = { cost: next.cost + (w.some(x => TURNS.has(x) || ABLE.has(x) || UNSURE.has(x)) ? 1000 : small ? 0 : 10), told: next.told, odd: small ? next.odd : next.near ? [`${word} ${next.odd[0]}`, ...next.odd.slice(1)] : [word, ...next.odd], near: !small };
    for (const x of spans) if (x.i === i && !(x.any && x.any[0].key === 'onset' && [typed[i - 1], typed[x.j] && each(typed[x.j]).some(limit) && x.j + 1 < n ? typed[x.j + 1] : typed[x.j]].some(t => t && each(t).some(ofAge))) && (!x.two && !(x.any && !x.crowd) || starts.has(x.j) || each(typed[x.j]).every(w => familiar(w) || ASIDES.has(w))) && (!i || x.crowd || ends.has(i) || each(x.words).slice(0, 1).some(w => little(w) || [TURNS, FINE, LOWER, HIGHER, BAD].some(set => set.has(w))) || each(typed[i - 1]).every(w => familiar(w) || ASIDES.has(w))) && (starts.has(x.j) || x.jerks && !/^(no|not|without)$/.test(each(x.words)[0]) || !each(x.words).some(w => TURNS.has(w) || ABLE.has(w)) || each(typed[x.j]).every(familiar)) && best[x.j].cost + (x.back || x.two ? 1.4 : 1) + 10 * x.over.length < best[i].cost) best[i] = { cost: best[x.j].cost + (x.back || x.two ? 1.4 : 1) + 10 * x.over.length, told: [x, ...best[x.j].told], odd: [...x.over, ...best[x.j].odd], near: false };   // over: “mild” in “hearing: mild loss”
  }
  const { cost, told, odd } = best[0]; if (told.some((x, k) => { const y = told[k + 1]; return y && x.j === y.i && x.j - x.i > 1 && x.sign && TURNS.has(plain(typed[x.j - 1])) && nameOnly(typed.slice(x.j - 1, y.j).join(' ')); })) return null;   // “hearing loss negative Romberg”: is it the loss or the test that is negative?
  return cost < 1000 ? { told: told.map((x, k) => ({ ...x, around: typed.slice(k ? told[k - 1].j : 0, k + 1 < told.length ? told[k + 1].i : n).join(' ') })), odd } : null;
}
/* All that a text names, each as the text has it. odd: the words that are nothing here. */
function findings(text) {
  const [, kept, except] = text.match(/^(.*?\S)[\s,;]+((?:except|excluding|exclude|minus)\b.*)$/i) || [], nothing = () => Object.assign([], { odd: [] }); if (except) { const all = findings(kept); if (all.length) all.odd.push(except); return all; }
  const bits = bitsOf(inOnePiece(partly(text))), out = nothing(); let no = false, cannot = false;
  for (let i = 0; i < bits.length; i += 2) {
    const bit = bits[i].trim(), all = plain(bit).split(' '), by = bits[i - 1] || ''; if (!bit) continue;
    const either = /\bor\b/i.test(by + (bits[i + 1] || '')); if (either && all.every(w => !TURNS.has(w) && (little(w) || [MEASURE, FINE, LOWER, HIGHER, BAD, THERE].some(set => set.has(w))))) {
      if (!all.some(w => MEASURE.has(w)) || !all.every(w => little(w) || MEASURE.has(w)) || TURNS.has(plain(bits[i + 2] || '').split(' ')[0])) return nothing();   // “mild or no tremor”, “normal or no balance”
      out.odd.push(...all.filter(w => MEASURE.has(w))); continue;   // “mild or severe hearing loss”
    }
    if (all.every(w => !TURNS.has(w) && (little(w) || ABLE.has(w))) && !AT_AN_AGE.test(bit.split(/\s+/).pop())) continue;   // “people”
    const other = /^not /i.test(bit) && nameOnly(bit.replace(/^not (?:(?:the|his|her|their|my) )?/i, '')), past = out[out.length - 1]; if (other && other.two && other.sign && past && past.sign && !past.two) { out.push({ sign: other.sign, has: !past.has }); no = cannot = false; continue; }   // “hearing loss but not vision”
    const m = meant(bit), whole = m && m.bare ? nameOnly(bit) : null; if (m && m.bare && !whole) return nothing();
    const asked = () => { const t = onlyAsked(bit), m = wavers(bit) && meant(t); return m && !m.bare && (m.sign || m.places) ? { told: [{ ...(m.sign ? { sign: m.sign, has: m.has } : jerksOf(m)[0]), words: t }], odd: [] } : null; }, exact = { told: whole ? [{ ...whole, words: bit }] : m && (m.sign || m.places) ? [{ ...(m.sign ? { sign: m.sign, has: m.has } : jerksOf(m)[0]), words: bit }] : [], odd: [] }, cut = exact.told.length && (PHRASES.has(plain(bit)) || !all.some(w => MEASURE.has(w))) ? null : cutUp(bit), read = cut && (cut.told.length || !exact.told.length) ? cut : exact.told.length ? exact : asked(); if (!read) return nothing();
    if (either && !read.told.length && (turns(plain(bits[i + 2] || '').split(' ')[0]) || no || read.odd.length)) return nothing();   // “little or no tremor”, “de novo or inherited”
    if (/\bbut\b/i.test(by) && !read.told.length && no) return nothing();   // “no weakness in the hands but in the feet”
    out.odd.push(...read.odd);
    for (const [k, { sign, has, two, too, jerks, any, says, words, around = words }] of read.told.entries()) {
      const mine = plain(words).split(' '), join = k ? '' : by, last = out[out.length - 1], turned = mine.some(w => TURNS.has(w)) && !mine.includes('or'), before = f => out.some(x => f.sign ? x.sign === f.sign && x.has === f.has : x.says === f.says), add = f => before(f) || out.push(f);
      if (any || two) { if (no && /\bor\b/i.test(join)) return nothing(); no = cannot = false; add(any ? { any, says } : { sign, has, two, too }); continue; }
      const own = turned || mine.some(w => THERE.has(w) || FINE.has(w) && (jerks || !has)) || /but|with|[;.]/i.test(join) || !k && all[0] === 'with' || !!(last && sign && last.sign === sign) || cannot && !DOES.test(mine.join(' ')) || /^(jerks|behind)$/.test(no) && !/\bor\b/i.test(join);   // “cannot walk and scoliosis” has the scoliosis
      if (no && !own && (jerks || !/\bor\b/i.test(join) || /^(behind|lost)$/.test(no))) return nothing();   // “tremor absent or weak feet”
      if (jerks && turned && !mine.includes('absent') && plain(around) !== plain(words) && !plain(around).split(' ').every(w => mine.includes(w) || little(w))) return nothing();   // “reflexes not tested”
      if (jerks) { no = mine.some(w => /^(no|not|without)$/.test(w)) && 'jerks'; add({ jerks, says }); continue; }   // “absent reflexes and hearing loss” has the loss
      const on = no && !own, able = !on && !turned && mine.some(w => ABLE.has(w)), near = able ? around.replace(/\b(at|in|after|before|by|until|past|over|into) (the )?(age |age of |their |his |her )?\d+s?( years?( old)?)?(?=\W|$)/gi, ' ') : around, as = (on || turned || able) && plain(near) !== plain(words) ? meant(onlyAsked(near)) : { sign, has };
      if (!as || as.bare || as.sign !== sign || as.has !== has) return nothing();   // “cannot walk long distances”, “no tremor at rest”, but “can walk at 50” is one who can walk
      const behind = turned && mine.findIndex(w => TURNS.has(w)) > mine.findIndex(w => !little(w) && !TURNS.has(w)); if (behind && !has && !no && !k && last && last.sign && !last.two && !last.shut && /^\W*(and|or|nor)\W*$/i.test(by)) return nothing();   // “tremor and ataxia absent”, but not “balance impaired and ataxia absent”
      no = on || turned && (behind ? 'behind' : has ? 'lost' : true); cannot = on ? cannot : CANNOT.test(mine.join(' ')); add({ sign, has: on ? !has : has, shut: SAYS.has(mine[mine.length - 1]) });
    }
  }
  return out;
}
/* What a longer text holds of what is here: its signs, and what topics, countries, diseases and papers are called. */
let called = null;
function partsOf(text) {
  called = called || group(INDEX.filter(e => !/Sign|Change|Person/.test(e.kind)).flatMap(e => e.keys.filter(k => k.sure && k.words).map(k => [k.words, e])), x => x[0]);
  const all = plain(text).split(' '), told = findings(text), signs = told.length ? told : within(text).map(sign => ({ sign, has: true })), out = signs.flatMap(filtersOf).map(x => x.entry || INDEX.find(e => e.go === inList(x.key, x.value))).filter(Boolean);
  for (let i = 0; i < all.length; i++) for (let n = Math.min(4, all.length - i); n; n--) { const words = all.slice(i, i + n); if (!called.has(words.join(' ')) || words.every(w => ASKED.has(w) || CONTEXT.has(w))) continue; out.push(...called.get(words.join(' ')).map(x => x[1])); i += n - 1; break; }
  return { parts: once(out).slice(0, 6), nobody: signs.filter(s => s.sign && !COUNTED.some(p => (s.has ? hasSign : lacksSign)(p, s.sign))).map(s => [s.has, GROUPED[s.sign] || s.sign]) };
}
function notFound(raw) {
  const text = oneSide(cleaned(raw)), names = notHere(text), about = (names.length ? names : [text.trim()]).map(nobodyWith).filter(Boolean); if (about.length) return make('div', {}, about);
  const { said, out } = takenApart(found(raw).short || text), other = said ? COUNTED.filter(p => (said.has ? lacksSign : hasSign)(p, said.sign)).length : 0;
  if (said) return make('div', {}, make('p', {}, make('strong', {}, `Nobody here is listed ${said.has ? 'with' : 'as not having'} this: ${said.name}.`)), other > 0 && make('p', {}, link(inList(said.has ? 'not' : 'sign', said.sign), `See the ${many(other, 'person', 'people')} who ${said.has ? (other === 1 ? 'is said not to have it' : 'are said not to have it') : other === 1 ? 'has it' : 'have it'}`)), ...widerRuledOut(said, (b, words) => link(inList('not', b), words)));
  const { parts, nobody } = partsOf(text);
  return make('div', {},
    make('p', {}, make('strong', {}, out.includes('NEFL') ? EVERYONE : `Nothing here matches “${raw.trim()}”.`)),
    parts.length > 0 && make('p', {}, 'Part of it is here: ', parts.flatMap((e, i) => [i ? '; ' : '', link(e.go, e.label), /^\d+ (person|people)/.test(e.detail) && ` (${e.detail.split(',')[0]})`]), '.'),
    [true, false].map(has => [has, nobody.filter(x => x[0] === has).map(x => low(x[1]))]).filter(x => x[1].length).map(([has, names]) => make('p', {}, `Nobody here is listed ${has ? 'with' : 'as not having'} this: ${names.join(', ')}.`)),
    !parts.length && !nobody.length && /\S\s+\S+\s+\S/.test(raw) && make('p', {}, 'Try one or two words, such as “hearing” or “inherited”.'),
    standsIn(text),
    make('p', { cls: 'soft' }, 'You can search by change (N98S, c.293A>G, rs58982919), country, sign, author or PubMed number. ', link('#/papers', 'Some papers could not be used'), '.'));
}

/* What Enter opens: what the text names exactly, or else the one entry that begins like it. Anything less certain is shown first, on the page of results. */
function opens(raw) {
  const text = cleaned(raw), all = search(text), sure = all.filter(e => e.exact); if (/^\s*[-+\u2010-\u2015\u2212]/.test(raw)) return null;   // “- tremor” may be a point of a list, or mean “no tremor”
  return sure.length ? (sure.length === 1 ? sure[0] : null) : all.length === 1 && all[0].begins && all[0].kind !== 'Sign' && (!/Paper|study/.test(all[0].kind) || plain(all[0].label).startsWith(plain(text))) && !notHere(text).length ? all[0] : null;
}
function finder(form, big, text = '') {
  const id = big ? 'find-big' : 'find-top';
  const input = make('input', { type: 'search', id, autocomplete: 'off', spellcheck: 'false', role: 'combobox', 'aria-expanded': 'false', 'aria-controls': id + '-hits', 'aria-autocomplete': 'list', 'aria-label': big ? 'Look up a gene change, person, country, sign or paper' : 'Look up a change', placeholder: big ? 'Gene change or symptom' : 'Look up a change', value: text });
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
    const first = chosen >= 0 ? hits[chosen] : opens(text);
    first ? open(goTo(first, text)) : open(`#/search?q=${encodeURIComponent(text)}`);
  });
  form.setAttribute('aria-label', big ? 'Look up anything here' : 'Look up a change, from any page'); form.replaceChildren(input, list);
  return form;
}

// ------------------------------------------------------------------ charts
function figure(name) {
  if (name === 'people-by-change' && narrow()) return dotList();
  const small = narrow() && document.getElementById(`figure-${name}-narrow`), drawing = (small || document.getElementById('figure-' + name)).content.cloneNode(true), svg = drawing.querySelector('svg');
  const [title, ...about] = svg.getAttribute('aria-label').split('. '), stops = alive(svg).querySelectorAll('[tabindex]').length;
  const after = make('p', { cls: 'small' }, link(`${D.repo}/raw/main/summaries/figures/${name}.svg`, 'Download this chart (SVG)'), make('span', { cls: 'soft' }, ' Free to use with credit.'));
  return make('figure', { cls: small ? 'chart upright' : 'chart' }, make('figcaption', {}, title, make('span', {}, about.join('. '))), stops > 15 && make('button', { type: 'button', cls: 'past', on: { click: () => after.querySelector('a').focus() } }, `Go past the ${stops} names in this chart`), make('div', { cls: 'scroll' }, svg), after);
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
const target = go => { if (go.startsWith('#/')) return go; const [page, ...rest] = go.split('/'); return rest.length ? at(page, rest.join('/')) : '#/' + ({ cohorts: 'groups' }[page] || page); };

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
/* For the box that looks things up. */
for (const [group, more] of [['under 2', ['infantile onset', 'infancy~', 'infant~', 'baby~', 'babies~', 'newborn~', 'from birth~', 'congenital~', 'early onset~', 'toddler~']], ['2 to 9', ['childhood onset', 'childhood~', 'child~', 'children~']], ['10 to 19', ['juvenile onset', 'teenage onset', 'teenager~', 'adolescence~', 'adolescent onset']], ['20 or over', ['adult onset', 'late onset~', 'adulthood~']]])
  enter('Beginning', `Began ${ONSET[group][1]}`, many(COUNTED.filter(p => p.analysis.onset_group === group).length, 'person', 'people'), inList('onset', group), [`began ${ONSET[group][1]}`, ...more], 35);
/* “Onset at age 5”, “began at 18 months”, “onset < 10”, “after the second decade” or “in the first two years of life”: the groups of ages that this falls in. The exact name is only for a single age, or for ages that make up whole groups. */
const BEGAN = some('onset began begin beginning start started starting'), AGES = { 'under 2': [0, 2], '2 to 9': [2, 10], '10 to 19': [10, 20], '20 or over': [20, 200] }, COUNT = 'zero one two three four five six seven eight nine ten eleven twelve'.split(' '), NTH = 'zeroth first second third fourth fifth sixth seventh'.split(' '),
  LIMITS = { before: some('before under below younger less earlier prior'), until: some('until till by within'), after: some('after over above older more later'), from: some('from since least') }, limit = w => Object.keys(LIMITS).find(k => LIMITS[k].has(w)) || '',
  BY_AGE = some('first age aged year yr old at around about when disease illness month than to of between and or but up decade life during onward');
function ageMeant(text) {
  const later = () => INDEX.filter(e => e.go === '#/over-time').map(calm); if (/\+\s*\d/.test(text) && plain(text).split(' ').some(x => BEGAN.has(x))) return later();   // “onset + 10 years” is a time after it
  const w = plain(text.replace(/(\d)\.(\d)/g, '$1p$2').replace(/\b(at|on|equal to|exactly) or (before|under|below|(earlier|younger|less) than)\b|\b(before|under|below|(earlier|younger|less) than) or (at|on|equal to|exactly)\b/gi, ' until ').replace(/\b(at|on|equal to|exactly) or (after|over|above|(later|older|more) than)\b|\b(after|over|above|(later|older|more) than) or (at|on|equal to|exactly)\b/gi, ' from ').replace(/<\s*=|=\s*<|[≤⩽]|\b(up to|at most)\b/gi, ' until ').replace(/>\s*=|=\s*>|[≥⩾]/g, ' from ').replace(/[<]/g, ' before ').replace(/[>]/g, ' after ').replace(/(\d)\s*\+/g, '$1 or older ').replace(/\b([1-7])(st|nd|rd|th)\b/gi, (_, n) => NTH[n])
    .replace(/\b(\d+)\s*-?\s*(y|yo|y\/o|yrs?)\b/gi, '$1 year').replace(/\b(\d+)\s*-?\s*(mo|mos|mths?)\b/gi, '$1 month')).split(' ').map(x => COUNT.includes(x) ? String(COUNT.indexOf(x)) : x).flatMap(x => /^\d0s$/.test(x) ? [x.slice(0, 2), 'to', String(Number(x.slice(0, 2)) + 9)] : [x]);
  const number = x => /^\d+(p\d+)?$/.test(x), size = { __proto__: null, month: 1 / 12, year: 1, decade: 10 }, unit = i => w.slice(i + 1).find(x => size[x]), nth = i => NTH.indexOf(w[i]) > 0 && /^((and|or|to|the|first|second|third|fourth|fifth|sixth|seventh) )*(month|year|decade)\b/.test(w.slice(i + 1).join(' ')), ages = [], used = new Set();
  if (/\b(after|since|from|post|following|past) ((the|its|his|her|their|my|disease|illness|symptom|first) )*((onset|began|begin|beginning|start|started|starting)\b|first (sign|symptom)\b)|\b(decade|year|month) (of|into|with|in) ((the|his|her|their|my|a) )*(disease|illness|condition|syndrome|symptom|cmt\w*)\b(?! (onset|start|began|begin|beginning)\b)|\d (year|month|decade) ago\b/.test(w.join(' '))) return later();   // “20 years since onset”, “the second decade of the disease”
  for (let i = 0; i < w.length; i++) {   // lo and hi: from where to where. open: hi itself is not in it, as in “the second decade”, 10 to 20.
    if (number(w[i])) { const early = w[i - 1] === 'first', n = Number(w[i].replace('p', '.')) * (size[unit(i)] || 1); if (unit(i) === 'decade' && !early || w[i - 1] === 'type') return []; ages.push(early ? { i, lo: 0, hi: n, open: true, early } : { i, lo: n, hi: n }); used.add(i); if (early) used.add(i - 1); }
    else if (nth(i)) { const s = size[unit(i)], n = NTH.indexOf(w[i]); ages.push({ i, lo: s * (n - 1), hi: s * n, open: true }); used.add(i); }
  }
  const tail = ages.length ? w.slice(ages[ages.length - 1].i + 1).join(' ') : '', how = ages.map((m, k) => w.slice(k ? ages[k - 1].i + 1 : 0, m.i).filter(x => !m.open || !/^(over|within|more|less)$/.test(x)).map(limit).filter(Boolean).pop() || '');
  if (ages.length && !how[ages.length - 1]) how[ages.length - 1] = /\b(or|and) (older|later|over|above|more|up|onward|after)\b|\bonward\b/.test(tail) ? 'from' : /\b(or|and) (younger|earlier|under|below|less|before)\b/.test(tail) ? 'until' : '';
  const began = w.some((x, i) => BEGAN.has(x) || x === 'first' && !used.has(i)), decade = w.includes('decade'), extra = w.filter((x, i) => !used.has(i) && !limit(x) && !BY_AGE.has(x) && !BEGAN.has(x) && !FILLS.has(x)), cut = ({ lo, hi, open }, way) => ({ '': { lo, hi, open }, before: { lo: 0, hi: lo, open: true }, until: { lo: 0, hi, open }, after: { lo: open ? hi : lo, hi: 200, open: true }, from: { lo, hi: 200, open: true } })[way];
  if (!ages.length || !began && !ages.some(m => m.open && unit(m.i)) || !extra.every(x => ASKED.has(x) || AROUND.has(x)) || ages.length > 2 && how.some(Boolean)) return [];
  if (/^(year|month|decade) (later|after|before|earlier)$|\b(after|before|since|from) (.* )?(onset|began|begin|beginning|start|started|first)\b|^(year|month|decade) (of|into) (the |it |his |her )?(disease |illness |symptom )?(onset|start|beginning)\b/.test(tail)) return later();   // “10 years after onset” is no age
  let parts = ages.map((m, k) => cut(m, how[k]));
  if (ages.length === 2) {
    const [a, b] = parts, joined = w.slice(ages[0].i + 1, ages[1].i), either = joined.includes('or'), least = a.hi < b.hi || a.hi === b.hi && a.open ? a : b;
    if (how[0] && how[1]) parts = either ? parts : [{ lo: Math.max(a.lo, b.lo), hi: least.hi, open: least.open }];   // “before 2 or after 20”, “after 5 but before 10”
    else if (how[1] || how[0] && how[0] !== 'from') return [];
    else if (how[0] || w.includes('between') || !either && !joined.includes('and')) parts = [{ lo: ages[0].lo, hi: ages[1].hi, open: ages[1].open }];   // “from 2 to 9”, and not “at 5 or 40”
  }
  if (parts.some(({ lo, hi }) => lo > hi)) return [];
  const all = Object.values(AGES), whole = parts.every(({ lo, hi, open }) => all.some(([from]) => from === lo) && all.some(([, to]) => to === (open ? hi : hi + 1))), sure = !extra.length && (began || decade) && (whole || parts.every(({ lo, hi }) => lo === hi));
  return Object.keys(AGES).filter(k => parts.some(({ lo, hi, open }) => AGES[k][1] > lo && (open ? AGES[k][0] < hi : AGES[k][0] <= hi))).map(k => ({ ...INDEX.find(e => e.go === inList('onset', k)), exact: sure }));
}
/* The main chart for narrow screens: the same dots, one line for each change. With least, only the changes that so many people have, and how many more there are. */
function dotList(least = 0) {
  const rank = Object.keys(ONSET), dot = g => make('i', { style: ONSET[g] ? `background:${ONSET[g][0]}` : 'border-color:#8896a4' }), place = g => (rank.indexOf(g) + 9) % 9;
  const spoken = ages => `${many(ages.length, 'person', 'people')}: ` + [...rank, ''].map(g => [g, ages.filter(a => a === g).length]).filter(([, n]) => n).map(([g, n]) => `${n} ${ONSET[g] ? 'began ' + ONSET[g][1] : 'with no age given'}`).join(', ');
  const every = SEEN.map(c => [c, COUNTED.filter(p => p.change === c.name).map(p => p.analysis.onset_group || '').sort((a, b) => place(a) - place(b))]), rows = every.filter(([, ages]) => ages.length >= least), rest = every.length - rows.length;
  return make('figure', {}, make('figcaption', {}, rest ? `The ${rows.length} gene changes that at least ${least} people have, and the age when it began` : 'Every published person here, by gene change and the age when it began', make('span', {}, 'In order along the protein. Each dot is one person.')),
    make('p', { cls: 'key' }, [...rank, ''].map(g => make('span', {}, dot(g), ONSET[g] ? 'Began ' + ONSET[g][1] : 'Age not given'))),
    make('ul', { cls: 'dots' }, rows.map(([c, ages]) => make('li', {}, link(at('change', c.name), c.name), make('span', {}, make('span', { cls: 'unseen' }, spoken(ages)), ages.map(dot))))),
    rest > 0 && make('p', {}, link('#/changes', `See all ${every.length}`), `, with the ${rest} that fewer people have.`));
}

// ------------------------------------------------------------------ tables
/* The first cell of a row says who or what the row is about. Screen readers then say it beside every other cell. */
function named(table) {
  for (const row of table.tBodies[0].rows) { const td = row.cells[0]; if (!td || td.tagName === 'TH') continue; const th = make('th', { scope: 'row' }); for (const a of td.attributes) th.setAttribute(a.name, a.value); th.append(...td.childNodes); td.replaceWith(th); }
  return table;
}

/* A table with sentences in it is a list on a phone: each row a block, and each value under the name of its column (.stack in style.css). */
const titled = th => (th.querySelector('button') || th).textContent;   // the words of a column heading: one that is a button has them a second time, for paper
function stacked(table, always = false) {
  const heads = [...table.tHead.rows[0].cells].map(titled), rows = [...table.tBodies[0].rows];
  const letters = c => c.textContent.replace(/[^\p{L} ]/gu, '').replace(/ +/g, ' ').length;   // numbers with a word between them stay a table, and so does a long one that lines up numbers: these can be moved sideways
  if (!always && (heads.length < 3 || !rows.some(r => [...r.cells].some((c, i) => c.textContent.length > 90 || (i && rows.length < 40 && letters(c) > 50))))) return table;
  table.classList.add('stack');
  for (const r of rows) { const none = []; [...r.cells].forEach((c, i) => { c.dataset.h = heads[i]; if (c.textContent.trim() === '—') { c.classList.add('none'); none.push(heads[i]); } }); if (none.length) r.dataset.none = `Not given: ${none.join('; ')}`; }
  return table;
}

/* Adds sorting to a table, and a box to filter it and a button to download it when it is long. */
function dress(table, { name = 'cmt2e-table', filter = true, find = '', count: counts = true, tools = [], rows = null, download = null, label = 'Download (CSV)', stack = false } = {}) {
  stacked(named(table), stack); const heads = [...table.tHead.rows[0].cells], titles = heads.map(h => h.textContent), body = table.tBodies[0]; table.style.setProperty('--columns', heads.length);
  const key = td => { const own = td.dataset.sort, t = (own ?? td.textContent.trim()).replace(/(\d),(?=\d{3})/g, '$1'), n = t.match(/^[<>~]?\s*(-?\d+(\.\d+)?)/), share = t.match(/^about 1 in (\d+)/); return own === '' || t === '—' || t === '' ? null : share ? 1 / Number(share[1]) : t === 'not seen' ? 0 : n ? Number(n[1]) : t.toLowerCase(); };
  heads.forEach((th, i) => {
    const b = make('button', { type: 'button' }, ...th.childNodes); th.replaceChildren(b, make('span', { cls: 'on-paper', 'aria-hidden': 'true' }, titles[i]));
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
  const asText = () => [titles, ...[...body.rows].filter(r => !r.hidden).map(r => [...r.cells].map(c => c.dataset.text ?? c.textContent.trim()))];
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
  return options.bare ? make('div', { cls: 'scroll fit' }, stacked(named(table), options.stack)) : dress(table, options);
}

// ------------------------------------------------------------------ what is shown about a person
const began = p => p.printed.age_at_onset_years || p.printed.onset_text || '';
const range = p => p.analysis.onset_min_years === undefined ? null : [Number(p.analysis.onset_min_years), Number(p.analysis.onset_max_years ?? p.analysis.onset_min_years)];
const child = p => { const age = num(p.analysis.age_at_nerve_study_years) ?? num(p.analysis.age_at_exam_years); return age !== null && age < 5; }; // under 5 at the nerve test, or when examined where the paper gives no age at the test
/* The speeds that are compared, as a pair like range(), and whether the age at the test is missing: then nobody can tell whether the person was a small child. */
const armSpeed = p => child(p) || num(p.analysis.median_motor_velocity_m_s) === null ? null : [num(p.analysis.median_motor_velocity_m_s), num(p.analysis.median_motor_velocity_m_s)], undated = p => !p.analysis.age_at_nerve_study_years;
const YOUNG = ' Children known to be under 5 are left out, because nerves are still speeding up.';
/* Motor speed in the arm: the median nerve, or what else the paper gives, such as “no response” or a range (arm_speed in tools/common.py). */
const speed = p => num(p.analysis.median_motor_velocity_m_s) ?? p.arm ?? '';
/* Which illness it was that began, where it was not simply a nerve disease. */
const otherIllness = p => began(p) && !['', undefined, 'a neuropathy'].includes(p.analysis.onset_is_of) ? p.analysis.onset_is_of : '';
const HAS = { electrophysiology: 'nerve tests', scores: 'scores', walking: 'walking', strength: 'strength', imaging: 'MRI', biopsies: 'biopsy', blood_tests: 'blood tests', pictures: 'pictures' };
const treeOnly = p => p.printed.read_from_tree === 'whole row';
/* What the paper says about hearing. “no”, a minus sign or a word among the findings would leave open what is meant, so they are spelled out. */
const hears = p => p.analysis.hearing_loss === 'no' ? 'no hearing loss' : /^yes\b/.test(p.printed.hearing_loss || '') ? p.printed.hearing_loss.replace(/^yes/, 'hearing loss') : p.printed.hearing_loss;
/* The CMT neuropathy score, with a star where the paper does not say which of its two versions it is. */
const starred = p => p.analysis.cmtns ? p.analysis.cmtns + (p.analysis.cmtns_version === 'CMTNSv2' ? '' : ' *') : '';
const PERSON_COLUMNS = [
  ['Person', p => link(at('person', p.id), p.id), { cls: 'whole' }],
  ['Sex', p => p.analysis.sex],
  ['Began at', p => otherIllness(p) ? [began(p), make('span', { cls: 'soft' }, ` (${otherIllness(p)})`)] : began(p), { sort: p => (range(p) || [''])[0] }],
  ['Examined at', p => p.analysis.age_at_exam_years, { n: true }],
  ['Type of nerve disease', p => p.analysis.neuropathy_group],
  ['Arm motor speed, m/s', p => speed(p), { n: true, sort: p => /^no response/.test(p.arm) ? 0 : String(speed(p)) }],
  ['CMTNS', starred, { n: true }],
  ['Walks', p => p.analysis.walking],
  ['Remark', p => p.remark],
  ['Country', p => p.analysis.country && make('span', { cls: p.analysis.country_known_from === 'person' ? null : 'soft' }, p.analysis.country)],
  ['Also holds', p => p.has.filter(h => h !== 'walking').map(h => HAS[h]).join(', ')],
  ['Paper', p => [cite(p.paper), p.printed.individual_label && make('span', { cls: 'soft' }, ` “${p.printed.individual_label}”`)], { sort: p => paper(p.paper).name }],
];
/* The same people on a narrow screen, where a wide table would hide most of itself: one block each, and the whole block is the link. */
function peopleBlocks(list, named) {
  const line = p => [p.analysis.sex && cap(p.analysis.sex), began(p) && `began at: ${began(p)}${otherIllness(p) && ` (${otherIllness(p)})`}`, p.analysis.age_at_exam_years && `examined at ${p.analysis.age_at_exam_years}`, p.analysis.neuropathy_group, speed(p) !== '' && `arm motor speed: ${speed(p)}${/\d/.test(speed(p)) ? ' m/s' : ''}`, p.analysis.cmtns && `CMTNS: ${p.analysis.cmtns}${p.analysis.cmtns_version === 'CMTNSv2' ? '' : ' (version not given)'}`, p.analysis.walking && (p.analysis.walking === 'aid not stated' ? 'walks, help not stated' : `walks: ${p.analysis.walking}`), p.analysis.country, p.remark, `record ${p.id}`].filter(Boolean).join(', ');
  return [make('ul', { cls: 'blocks' }, list.map(p => make('li', {}, make('a', { href: at('person', p.id) }, make('b', {}, named ? `${D.changes[p.change] ? p.change : 'Change not named'}, ${paper(p.paper).name}` : paper(p.paper).name, p.printed.individual_label && ` “${p.printed.individual_label}”`), make('span', {}, line(p)))))), make('p', { cls: 'soft small' }, 'Ages are in years unless the paper’s words say otherwise. Where the paper gives no country for the person, the one shown is where its patients come from.')];
}
/* On paper a link leads nowhere, so a printed page ends with the papers that it names, and their numbers in PubMed and PMC. A list for checking prints them itself. */
const paperAt = url => url.replace(/[?#].*/, '').replace(/\/$/, ''), SHELF = new Map([...D.literature.map(r => [r.url, r.name, '', r.source_id]), ...D.models.map(m => [m.url, m.name, m.title, m.pmid]), ...Object.entries(D.papers).flatMap(([id, p]) => [p.url, p.doi && 'https://doi.org/' + p.doi, /^PMC/.test(id) && `https://pmc.ncbi.nlm.nih.gov/articles/${id}/`].map(url => [url, p.name, p.title, p.pmid, /^PMC/.test(id) && id, p.doi]))]
  .filter(p => p[0]).map(([url, name, title, id, pmc, doi]) => [paperAt(url), [name, title && !/[.?!]$/.test(title) ? title + '.' : title, [/^PMC/.test(id) ? id : id && `PubMed ${id}`, pmc, doi && `doi ${doi}`].filter(Boolean).join(', ')]]));
function papersOnPaper() {
  main.querySelector('#papers-on-paper')?.remove(); if (main.querySelector('.checklist')) return;
  const words = [...main.querySelectorAll('select')].reduce((all, s) => all.replace(s.innerText, ' '), main.innerText), said = name => { for (let i = words.indexOf(name); i >= 0; i = words.indexOf(name, i + 1)) if (![words[i - 1], words[i + name.length]].some(x => /[\p{L}\d]/u.test(x || ''))) return true; };
  const seen = [...main.querySelectorAll('a[href^="http"]')].map(a => a.href).concat([...main.querySelectorAll('[data-papers]')].flatMap(x => x.dataset.papers.split(' ').map(id => paper(id).url)), [...SHELF].filter(([, p]) => said(p[0])).map(([url]) => url)), named = new Map();
  for (const url of seen) { const p = SHELF.get(paperAt(url || '')); if (p && !(named.get(p[0])?.[2].length > p[2].length)) named.set(p[0], p); }
  if (named.size) main.append(make('div', { cls: 'on-paper', id: 'papers-on-paper' }, make('h2', {}, named.size > 1 ? 'The papers named here' : 'The paper named here'), make('ul', { cls: 'references' }, [...named.values()].sort((a, b) => a[0].localeCompare(b[0])).map(([name, ...rest]) => make('li', {}, make('strong', {}, `${name}.`), ` ${rest.filter(Boolean).join(' ')}`)))));
}
const COLUMNS_NOTE = () => make('p', { cls: 'soft small' }, 'Ages are in years unless the paper’s words say otherwise. A country in grey is where the paper’s patients come from; the paper does not give it for this person. The words in quotes are what the paper calls the person. CMTNS is the CMT neuropathy score, from 0 to 36, where higher is worse. It has two versions that are not the same scale, and a star marks a score whose version the paper does not name. “Aid not stated” means that the paper says only that the person walks, or what the walk looks like. A dash means that the paper does not say.');
function peopleCsv(list) {
  const words = ['individual_label', 'features', 'quote'];
  return [['record_id', 'paper', 'source_id', 'counted', 'possible_repeat', ...D.columns, ...words], ...list.map(p => [p.id, paper(p.paper).name, p.paper, p.counted ? 'yes' : 'no', p.repeat === 'maybe' ? 'yes' : 'no', ...D.columns.map(k => p.analysis[k] ?? 'NR'), ...words.map(k => tidy(p.printed[k] ?? 'NR'))])];
}
const columnsMeant = () => make('details', { cls: 'columns-meant' }, make('summary', {}, 'What the columns of the download mean'),
  make('p', {}, 'NR means that the paper does not say. It never means no. The other files that are named below, such as walking.csv, are ', link(`${D.repo}/tree/main/data`, 'on GitHub'), '.'), make('ul', {}, make('li', {}, 'To count people, keep the rows in which ', make('code', {}, 'counted'), ' is yes. The others repeat someone from another paper.'),
    make('li', {}, 'To compare ages, look at ', make('code', {}, 'onset_is_of'), ' first. For some people it is not the nerve disease that began at that age but something else, such as spastic paraplegia.'),
    make('li', {}, 'People of one family share genes, so where that matters, count each ', make('code', {}, 'family_key'), ' once.')),
  grid([['Column', r => make('code', {}, r[0])], ['What it means', r => r[1], { cls: 'long' }]], D.meanings, { name: 'cmt2e-columns', count: false, stack: true }));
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
const FILMED = '0.32.0', SPOKEN = [
  'CMT2E is a rare inherited nerve disease. Over time, it weakens the feet, legs and hands.',
  'But what’s known about it is scattered across dozens of papers, often just a few patients at a time.',
  'CMT2E Evidence brings together what it could: 175 people, from 50 papers, on one free website.',
  'Look up a gene change, like N98S, and you see everyone here who has it.',
  'Open a person’s record, and you can read the paper’s own words behind it. An AI did the reading, so the source is always there to check.',
  'Side by side, patterns appear. In these papers, N98S usually starts by age two. T88P, in the same gene, starts closer to fifty, and often looks different.',
  'The gaps show, too. For about half of these changes, we found no lab study at all.',
  'It’s free and open, so researchers can spend less time searching, and more time getting closer to treatments or a cure.',
];
function film() {
  const box = make('div', { cls: 'film' });
  const play = () => {
    const video = make('video', { src: 'video/cmt2e-evidence.mp4', poster: 'video/first-picture.jpg', controls: true, playsinline: true, preload: 'none', width: 1920, height: 1080, 'aria-label': 'Video about CMT2E evidence, one minute, with captions' });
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
  const papersWith = Object.values(D.papers).filter(s => s.people).length;
  const number = (to, n, words) => make('li', {}, make('a', { href: to }, make('strong', {}, String(n)), ' ', words));
  return [make('div', { cls: 'hero' }, make('div', { cls: 'wide' },
      make('div', { cls: 'said-first' }, make('h1', {}, 'What papers say about people with CMT2E, in one free place'),
        make('p', { cls: 'intro' }, 'CMT2E is a rare inherited nerve disease that weakens the feet, legs and hands. For researchers and doctors who study it, this page brings the published cases together, with the paper behind every value.')),
      make('div', { cls: 'looking' }, form, make('p', {}, 'Try ', example('N98S', at('change', 'N98S')), ', ', example('E397K', at('change', 'E396K')), ', ', example('Japan'), ', ', example('hearing'), ' or ', example('Horga'))),
      film())),
    make('aside', { cls: 'caution', 'aria-label': 'Caution' }, document.querySelector('.caution p').cloneNode(true)),
    make('div', { cls: 'wide' },
      make('ul', { cls: 'numbers' }, number('#/people', COUNTED.length, 'people'), number('#/papers', papersWith, 'papers that describe them'), number('#/changes', CHANGES.flatMap(c => c.dna).length, 'gene changes'), number('#/trees', Object.keys(D.trees).length, 'family trees'), number('#/models', D.tally['laboratory papers'], 'laboratory papers')),
      make('div', { cls: 'first-row' }, make('div', { cls: 'actions' }, make('a', { cls: 'button main', href: EXCEL }, 'Download everything (Excel)'), make('a', { cls: 'button', href: '#/about?at=download' }, 'Other files, and how to cite it')),
        make('p', {}, make('strong', {}, 'Living with CMT2E?'), ' If you or someone close to you has it, ', link('#/about?at=close-to-you', 'read this first'), '.'),
        make('p', {}, make('strong', {}, 'Planning a trial?'), ' See ', link('#/baseline', 'what there is to compare with'), ' and ', link('#/fit', 'how many people on record would fit'), '.')),
    chartToTry(),
    narrow() ? dotList(5) : figure('people-by-change'),
    make('div', { cls: 'rearrange' }, make('p', {}, 'Arrange these people another way:'), make('ul', { cls: 'chips' }, [['sign', 'Signs'], ['onset', 'Age when it began'], ['walks', 'How they walk'], ['type', 'Type of nerve disease'], ['has&color=none', 'What was measured']].map(([by, words]) => make('li', {}, link('#/explore?by=' + by, words))))),
    make('p', {}, `Only papers that allow it could be used, so the number of dots does not show how common a change is. ${D.spastic} `, link('#/about?at=counting', 'How people are counted'), '.'),
    make('h2', {}, 'What is here'), make('div', { cls: 'map' }, MENU.map(([name, pages]) => make('div', {}, make('h3', {}, name), make('ul', {}, pages.map(([to, title]) => make('li', {}, link('#/' + to, title))))))),
    make('div', { cls: 'know' },
      make('p', {}, make('strong', {}, 'Other names'), 'CMT2E is Charcot-Marie-Tooth disease type 2E, from changes in the NEFL gene. Papers also call it type 1F or dominant intermediate G.'),
      make('p', {}, make('strong', {}, 'Every paper used here allows it'), 'None came from behind a paywall. ', link('#/about?at=permission', 'How we made sure'))))];
}

const EXCEL = `${D.repo}/raw/main/cmt2e-evidence.xlsx`;
const downloads = cited => make('div', { cls: 'actions' }, make('a', { cls: 'button', href: EXCEL }, 'Everything in one Excel file'), make('a', { cls: 'button', href: `${D.repo}/archive/refs/heads/main.zip` }, 'Everything as CSV files (zip)'), make('a', { cls: 'button', href: 'reading-list.ris', download: 'cmt2e-reading-list.ris' }, 'The papers, for Zotero or EndNote'), make('a', { cls: 'button', href: 'phenopackets.zip' }, 'Phenopackets (zip)'), cited || make('a', { cls: 'button', href: '#/about?at=cite' }, 'How to cite it'));

// Opens the UCSC Genome Browser at a change, with every change here as marks in it.
const onGenome = (build, place) => { const [, from, to = from] = place.match(/g\.(\d+)(?:_(\d+))?/); return `https://genome.ucsc.edu/cgi-bin/hgTracks?db=${build}&position=chr8%3A${from - 20}-${Number(to) + 20}&highlight=${build}.chr8%3A${from}-${to}%23ffe9a8&hgct_customText=${encodeURIComponent(`${D.site}genome/nefl-changes.${build}.bed`)}`; };

const namesOf = (c, d) => [
  ['DNA, NM_006158.5', d.dna || `not certain; the paper prints ${d.printed}`], ['Protein, NP_006149.2', c.protein !== 'NR' && c.protein], ['Also printed as', d.also], ['Genome, GRCh38', d.g38], ['Genome, GRCh37', d.g37], ['On the genome', d.spdi && ['UCSC Genome Browser, ', link(onGenome('hg38', d.g38), 'GRCh38'), ' or ', link(onGenome('hg19', d.g37), 'GRCh37')]], ['SPDI', d.spdi],
  ['dbSNP', d.rs && link(`https://www.ncbi.nlm.nih.gov/snp/${d.rs}`, d.rs)], ['ClinVar', d.vcv && link(`https://www.ncbi.nlm.nih.gov/clinvar/variation/${d.vcv}/`, `VCV${d.vcv.padStart(9, '0')}`)], ['ClinVar’s review', d.review],
  ['Share of chromosomes', [...d.frequencies.map(([n, share, times]) => Number(times) ? `${n} ${share} (seen ${many(Number(times), 'time')})` : `${n}: not seen`), d.other].filter(Boolean).join('; ')], ['gnomAD', d.gnomad && link(`https://gnomad.broadinstitute.org/variant/${d.gnomad}?dataset=gnomad_r4`, d.gnomad)],
].filter(x => x[1]);

/* A change that is new in two people is two reports of it. Where the two may be one person in two papers, it may be only one. */
const twice = families => families.filter(f => f.again).length, maybeOnly = families => { const n = twice(families); return `${cap(['no', 'one', 'two', 'three'][n] || String(n))} of these may be the same ${n === 1 ? 'person as another one' : 'people as others'}, so it may be only ${families.length - n}`; };
/* The nerve results that the table on the page of a change has rows for. */
const NERVES_SHOWN = ['median_motor_velocity_m_s', 'median_cmap_mv', 'ulnar_motor_velocity_m_s', 'ulnar_cmap_mv', 'peroneal_cmap_mv', 'sural_snap_uv'];
const WALKS = { 'without an aid': 'Without an aid', 'with braces': 'With braces', 'with an aid': 'With an aid', 'wheelchair or bed': 'Wheelchair or bed', 'aid not stated': 'Walks, help not stated' };
/* How they walk, in a sentence or two: how many with which help and at what ages, for how many the paper leaves the help open, and for how many it says nothing. */
const aidsOf = (people, words) => words.map(([k, words]) => {
  const some = people.filter(p => p.analysis.walking === k), ages = some.map(p => Number(p.analysis.walking_age_years)).filter(Boolean).sort((a, b) => a - b);
  return some.length > 0 && `${some.length} ${words}${ages.length ? ` (at ${ages.length < 3 ? uniq(ages).join(' and ') : ages[0] === ages.at(-1) ? ages[0] : `${ages[0]} to ${ages.at(-1)}`})` : ''}`; }).filter(Boolean);
function walkingOf(people) {
  const by = k => people.filter(p => p.analysis.walking === k), vague = by('aid not stated').length, silent = people.filter(p => !p.analysis.walking).length, one = uniq(people.map(p => p.paper)).length === 1, papers = one ? 'the paper says' : 'the papers say';
  const said = aidsOf(people, [['without an aid', 'without an aid'], ['with braces', 'with braces'], ['with an aid', 'with an aid such as a cane'], ['wheelchair or bed', 'in a wheelchair or bed']]);
  if (silent === people.length) return `The ${one ? 'paper does' : 'papers do'} not say how they walk.`;
  return [said.length > 0 && `How they walk: ${said.length < 2 ? said[0] : `${said.slice(0, -1).join(', ')} and ${said.at(-1)}`}.`, vague > 0 && `${said.length ? 'For' : 'How they walk: for'} ${vague} ${vague === 1 ? 'the paper says' : papers} only that they walk, or what the walk looks like, and not whether with help.`, silent > 0 && (silent === 1 ? 'For the other one the paper says nothing about it.' : `For the other ${silent} ${one ? 'it says' : 'they say'} nothing about it.`)].filter(Boolean).join(' ');
}
/* The first thing to read about a change: counts from its people, in sentences. Where fewer than three people are here, only when it began and how they walk: the table below has the rest. */
function inShort(c, people) {
  const copies = c.copies.length > 0 && make('p', {}, c.copies.join(' '), ' ', link('#/phenotypes?at=two-ways-to-have-nefl-disease', 'Two ways to have NEFL disease'));
  if (!people.length) return copies || c.reviewed.length ? make('div', { cls: 'short' }, make('h2', {}, 'In short'), copies, c.reviewed.length > 0 && make('p', {}, c.reviewed.join(' '))) : null;
  if (people.length < 3) return make('div', { cls: 'short' }, make('h2', {}, 'In short'), copies, make('p', {}, [...c.when, people.some(p => p.analysis.walking) && walkingOf(people)].filter(Boolean).join(' ')));
  const and = list => list.length < 2 ? list.join('') : `${list.slice(0, -1).join(', ')} and ${list.at(-1)}`, has = (k, v) => people.filter(p => p.analysis[k] === v).length;
  const types = ['demyelinating', 'axonal', 'intermediate', 'mixed'].map(t => [t, has('neuropathy_group', t)]).filter(x => x[1]).sort((a, b) => b[1] - a[1]), typed = sum(types, x => x[1]);
  const usual = ['foot_weakness', 'hand_weakness', 'sensory_loss'], some = keep => D.mainSigns.filter(([k]) => keep(k)).map(([k, name]) => [k === 'loss_of_ambulation' ? 'being unable to walk' : low(name), has(k, 'yes'), has(k, 'no')]).sort((a, b) => b[1] - a[1]);
  const typical = some(k => usual.includes(k)).filter(x => x[1] + x[2] > 0), others = some(k => !usual.includes(k) && k !== 'vibration_sense_reduced').filter(x => x[1] >= 3 && x[1] >= x[2]).filter((x, i, all) => x[1] >= all[Math.min(2, all.length - 1)][1]);   // the first three, and all that are as frequent as the third
  const told = list => and(list.map(([name, yes, no]) => { const silent = people.length - yes - no; return yes === people.length ? `${name} in all ${yes}` : `${name} in ${yes || 'none'} (${[no && `not there in ${no}`, silent && `not stated for ${silent}`].filter(Boolean).join(', ')})`; }));
  const well = has('affected', 'no'), spared = people.filter(p => p.analysis.affected !== 'no' && (D.signs[p.id] || []).some(s => s[0] === 'HP:0001271' && s[2] === 'absent')).length, untyped = people.length - typed - well - spared;   // no signs at all, or "no polyneuropathy"
  const one = uniq(people.map(p => p.paper)).length === 1, papers = one ? 'paper' : 'papers', they = one ? 'it' : 'they', s = one ? 's' : '';
  const said = [
    typical.length > 0 && `The ${papers} report${s} ${told(typical)}.`,
    others.length > 0 && `Of ${typical.length ? `the other signs, ${they}` : `all signs, the ${papers}`} name${s} ${others.length > 1 ? 'these' : 'this one'} most often: ${told(others)}.`,
    typical.length + others.length > 0 && D.notes.silence,
    typed >= 3 && `The ${papers} call${s} the nerve disease ${and(types.map(([t, n]) => `${t} in ${n}`))}.${untyped > 0 ? ` For ${untyped} ${they} do${one ? 'es' : ''} not name the type.` : ''}${spared ? ` For ${spared} of the ${people.length} the paper rules out a disease of the nerves in the arms and legs.` : ''}${well && !copies ? ` ${well} of the ${people.length} ${well === 1 ? 'has' : 'have'} no signs of the disease.` : ''}`,
  ].filter(Boolean);
  return make('div', { cls: 'short' }, make('h2', {}, 'In short'), copies, [c.when, c.behind, c.reviewed, said, [walkingOf(people)]].filter(some => some.length).map(some => make('p', {}, some.join(' '))));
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
  const untested = counted.filter(p => p.analysis.change_assumed === 'yes').length, review = total('review_people'), early = counted.filter(p => p.analysis.affected === 'yes' && (p.paper === 'PMC5580821' || Number((paper(p.paper).name.match(/\d{4}/) || [9999])[0]) <= 2016)).length, closed = total('closed'), i = SEEN.indexOf(c), before = SEEN[(i >= 0 ? i : SEEN.findIndex(x => x.codon >= c.codon)) - 1], after = i >= 0 ? SEEN[i + 1] : SEEN.find(x => x.codon >= c.codon);
  const as = apart(c), whom = g => `${g.group}${!g.with.length ? '' : g.mine ? `, together with ${others(g)}` : `, with ${[c.name, ...g.with].join(' and ')}`}${as.length > 1 && g.people ? ` (${many(ofGroup(g) || g.people, 'person', 'people')})` : ''}`, only_counted = D.literature.filter(r => r.protein_change === c.name && r.kind === 'counted or named only' && r.people && !as.some(g => g.url === r.url));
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
    c.cut.length > 0 && make('p', {}, c.cut.map(([text, to]) => to ? link(to, text) : text)),
    strand(c),
    make('dl', { cls: 'facts' },
      fact('People described here', counted.length ? many(counted.length, 'person', 'people') : 'nobody', counted.length ? [`${many(total('families'), 'family', 'families')}${kin.some(([, f]) => f.shared_ancestor === 'likely') ? ' (most of them related to each other)' : ''}, ${many(papers.length, 'paper')}`, total('well') ? `; ${many(total('well'), 'carrier')} without signs` : '', total('repeats') ? `; ${total('repeats')} may be the same person as another` : '', untested ? `; ${untested} was not tested, but the paper counts this person as a carrier` : ''] : beside.length ? `${many(beside.length, 'person', 'people')} carry it beside another change` : only_counted.length ? [...only_counted.flatMap((r, j) => [j ? ', ' : '', link(r.url, r.name), ` counts ${many(Number(r.people), 'person', 'people')} with it`]), ', without describing anyone'] : c.dna.some(d => d.why === 'named in a paper') ? 'Papers name it, but none here describes a person' : 'Only ClinVar lists it'),
      as.length ? fact('Reported only as a group', as.length === 1 && as[0].people ? many(ofGroup(as[0]) || as[0].people, 'person', 'people') : `${as.length} groups`, [...as.flatMap((g, j) => [j ? '; ' : '', link(g.url, g.paper), `: ${whom(g)}`]), '. ', link(`${at('change', c.name)}?at=reported-only-as-a-group`, 'What was found')]) : null,
      fact('Everyone published up to July 2016', review ? many(review, 'person', 'people') : 'not in that count', review ? [`in ${many(total('review_families'), 'family', 'families')}, counted by `, link(paper('PMC5580821').url, 'Horga 2017'), counted.length ? `. Not to be added to the people here: ${early ? `${many(early, 'person', 'people')} with signs of the disease here ${early === 1 ? 'is' : 'are'} from papers of those years too, and ` : ''}newer papers can describe the same people again` : ''] : ['The count is by ', link(paper('PMC5580821').url, 'Horga 2017')]),
      fact('Papers we could not use', closed ? many(closed, 'more paper') : 'none found', closed ? 'They report people with it, and are listed below' : 'that report people with it'),
      fact('ClinVar', says.length ? each(says, d => d.vcv ? link(`https://www.ncbi.nlm.nih.gov/clinvar/variation/${d.vcv}/`, cap(d.class)) : cap(d.class)) : 'Cannot be looked up', `Read ${D.clinvarRead}`),
      fact('In the general population', seen.length ? each(seen, d => cap(d.rare)) : 'Cannot be looked up', `${seen.some(d => d.rare !== 'not seen') ? 'Share of chromosomes among' : 'Among'} the ${D.gnomad.toLocaleString('en-US')} people in gnomAD`),
      c.predicted.length ? fact('Prediction programs', c.predicted.flatMap((x, j) => j ? [make('br'), x] : [x]), ['PP3 speaks for disease, BP4 against it. ', c.early && 'Near the start of the protein, a score that does not speak for disease says little. ', link('#/curators?at=what-prediction-programs-say', 'What this means')]) : null,
      kin.length ? fact('New in the family (de novo)', fresh.length ? `${fresh.length} of ${many(kin.length, 'family', 'families')}` : 'not reported', [twice(fresh.map(x => x[1])) > 0 && make('strong', {}, `${maybeOnly(fresh.map(x => x[1]))}. `),fresh.some(([, f]) => f.de_novo !== MOSAIC) && (uniq(fresh.filter(([, f]) => f.de_novo !== MOSAIC).map(([, f]) => f.source_id)).length > 1 ? 'The papers say that neither parent has it, or assume so. ' : 'The paper says that neither parent has it, or assumes so. '), fresh.some(([, f]) => f.de_novo === MOSAIC) && 'It arose in a parent, who has it in only part of the cells (a mosaic). ', also]) : null,
      ...origin.map(([paperId, list]) => list[0].shared_ancestor === 'likely' ? fact('Related families', `${D.origin.related} of ${D.origin.families}`, [`“${tidy(list[0].shared_ancestor_quote)}” `, cite(paperId), `. The paper does not say which ${D.origin.related}. ${D.origin.region} of the ${D.origin.families} come from one region, and it suggests that the change goes back to one founder, although it found no ancestor common to all.`]) : fact('One shared ancestor', `no, in ${many(list.length, 'family', 'families')}`, [`“${tidy(list[0].shared_ancestor_quote)}” `, list[0].shared_ancestor_place ? [cite(paperId), ', ', there(list[0].shared_ancestor_place)] : cite(paperId)])),
      fact('Laboratory studies', lab.length ? many(uniq(studies.map(m => m.pmid)).length, 'paper') : 'none found', lab.map(([n, w]) => `${n} ${w}`).join(', '))),
    ...c.dna.filter(d => d.note).map(d => make('p', { cls: 'note' }, `${d.dna || d.printed}: ${d.note}`)),
  ];
  const file = kind => `NEFL-${c.name.replace(/\*/g, 'ter').replace(/\W+/g, '_')}-${kind}`;
  const plainPage = make('a', { cls: 'button', href: `change/${c.name.replace(/\*/g, 'ter').replace(/\W+/g, '_')}.html` }, 'Plain page to print or send');
  if (counted.length) out.push(make('div', { cls: 'actions' }, make('a', { cls: 'button', href: comparing([c.name, partner(c.name)]) }, 'Compare with another change'), counted.length > 1 && make('a', { cls: 'button', href: explorer.from({ change: c.name }) }, `Explore these ${counted.length} people`), fit.has(c.name) && make('a', { cls: 'button', href: fit.address({ ...fit.START, change: c.name }) }, 'Would they fit a study?'), make('button', { type: 'button', on: { click: () => save(file('people') + '.csv', peopleCsv(mine)) } }, 'Download these people (CSV)'),
    mine.some(p => D.nerves[p.id]) && make('button', { type: 'button', on: { click: () => save(file('nerve-tests') + '.csv', nerveCsv(mine)) } }, 'Download their nerve tests (CSV)'),
    copyButton('Copy PubMed numbers', () => pmids([...papers, ...other.map(r => r.source_id)]).join(', ')), plainPage, make('a', { cls: 'button', href: reviewAt(c.name) }, counted.length > 1 ? 'Check these people line by line' : 'Check this person line by line')));
  else out.push(make('div', { cls: 'actions' }, plainPage));
  out.push(make('details', { cls: 'names' }, make('summary', {}, 'Names and genome positions'), c.dna.map(d => make('dl', { cls: 'said' }, namesOf(c, d).flatMap(([k, v]) => [make('dt', {}, k), make('dd', {}, v)])))));
  const alongside = counted.length ? [c.name, ...byPeople().filter(n => spot.some(x => x.name === n))].slice(0, 4) : [];
  if (spot.length) out.push(make('h2', {}, `Other changes at position ${c.codon}`), make('ul', { cls: 'chips' }, spot.map(x => make('li', {}, link(at('change', x.name), `${x.name}${sum(x.dna, d => d.people) ? ', ' + many(sum(x.dna, d => d.people), 'person', 'people') : ''}`)))),
    alongside.length > 1 && make('p', {}, link(comparing(alongside), `Compare ${inARow(alongside)} side by side`)));
  if (counted.length) {
    const plots = [against('Age when it began', 'Years', c.began[2] + c.began[3] ? ` Not in the chart: ${[c.began[2] && `${c.began[2]} with only a word`, c.began[3] && `${c.began[3]} with no age given`].filter(Boolean).join(' and ')}.` : '', 0, 70, 10, range, counted), against('Motor speed in the median nerve of the arm', 'Meters per second', YOUNG, 10, 60, 10, armSpeed, counted, undated)].filter(Boolean);
    if (plots.length) out.push(make('h2', {}, 'Compared with everyone else'), make('div', { cls: 'pair' }, plots), chartOf(c.name) && make('p', {}, link(chartOf(c.name), 'Make your own chart'), ' to compare them by another test or sign.'));
    const tested = counted.filter(p => p.has.includes('electrophysiology')), beyond = tested.filter(p => !NERVES_SHOWN.some(k => p.analysis[k]));
    if (c.nerves.length || tested.length) out.push(make('h2', {}, 'Nerve tests and severity'), make('p', { cls: 'soft' }, tested.length > 0 && `${many(tested.length, 'person', 'people')} with this change ${tested.length === 1 ? 'has' : 'have'} a nerve test here. `,
      beyond.length > 0 && [`For ${beyond.length === tested.length ? tested.length === 1 ? 'this person' : 'them' : beyond.length} the paper gives other nerves or only words: `, ...beyond.flatMap((p, j) => [j ? ', ' : '', link(at('person', p.id), p.id)]), '. '],
      c.nerves.length > 0 && 'Numbers are medians, with the lowest and the highest in brackets. One or two numbers stand as they are.'));
    if (c.nerves.length) out.push(grid([['Result', r => r[0]], [c.name, r => r[1] === '—' ? '' : r[1]], ['Everyone here', r => r[2]]], D.results.map((name, k) => [name, c.nerves[k + 1], D.everyone[k + 1]]).filter(r => r[1]), { bare: true }),
      make('p', { cls: 'soft small' }, `${D.notes.speeds} ${D.notes.scores}`));
    const names = listOf(p => p.change === c.name ? [p.analysis.disease].filter(Boolean) : []);
    out.push(make('h2', {}, 'The people'), names.length > 0 && make('p', {}, 'What the papers call the disease, by the closest standard name: ', names.flatMap(([name, n], j) => [j ? '; ' : '', link(`#/people?${new URLSearchParams({ change: c.name, disease: name })}`, name), ` (${n})`]), '.'),
      c.first.length > 0 && make('p', {}, 'These papers tell the most about them: ', c.first.map(([id, n], i) => [i ? (i === c.first.length - 1 ? ' and ' : ', ') : '', cite(id), ` (${many(n, 'person', 'people')})`]), '.'), narrow() ? peopleBlocks([...mine].sort((a, b) => b.counted - a.counted || paper(a.paper).name.localeCompare(paper(b.paper).name)), false) : [grid(PERSON_COLUMNS, [...mine].sort((a, b) => b.counted - a.counted || paper(a.paper).name.localeCompare(paper(b.paper).name)), { trim: true, go: p => 'person/' + p.id, label: '', filter: false, count: false }), COLUMNS_NOTE()]);
    if (mine.some(p => !p.counted)) out.push(make('p', { cls: 'soft small' }, `Not counted, because the same person is in another paper: ${mine.filter(p => !p.counted).map(p => p.id).join(', ')}.`));
    /* Relatives beside each other, one line for each person. Two records that are probably one person are no relatives, and a family of whom the papers say nothing here is left out. */
    const tells = p => began(p) || p.analysis.walking || speed(p) !== '' || p.analysis.cmtns || p.analysis.affected === 'no', homes = kin.map(([key, f]) => [f, counted.filter(p => p.analysis.family_key === key)]).filter(([, some]) => some.filter(p => !some.some(x => x.id === p.analysis.possible_repeat_of)).length > 1 && some.some(tells));
    if (homes.length) out.push(make('h2', { id: 'relatives' }, homes.length > 1 ? 'Relatives, family by family' : 'Relatives in one family'), make('p', { cls: 'soft' }, 'How alike people of one family are, as far as the papers say. Where the ages are known, the one in whom it began first stands on top. ', homes.some(([, some]) => some.some(p => /\*/.test(starred(p)))) && 'A star marks a score whose version the paper does not name.'),
      grid([['Family', ([f]) => [cite(f.source_id), f.family_label ? `, ${f.family_label}` : '']], ['Person', ([, p]) => link(at('person', p.id), p.printed.individual_label ? `“${p.printed.individual_label}”` : p.id)], ['Began at', ([, p]) => began(p) && [began(p), otherIllness(p) && make('span', { cls: 'soft' }, ` (${otherIllness(p)})`)], { sort: ([, p]) => (range(p) || [''])[0] }],
        ['How they walk', ([, p]) => p.analysis.walking && `${WALKS[p.analysis.walking]}${p.analysis.walking_age_years ? `, at ${p.analysis.walking_age_years}` : ''}`], ['Arm motor speed, m/s', ([, p]) => speed(p), { n: true, sort: ([, p]) => /^no response/.test(p.arm) ? 0 : String(speed(p)) }], ['CMTNS', ([, p]) => starred(p), { n: true }], ['Remark', ([, p]) => p.remark]],
        homes.flatMap(([f, some]) => [...some].sort((a, b) => (range(a) || [999])[0] - (range(b) || [999])[0]).map(p => [f, p])), { trim: true, label: '', filter: false, count: false }),
      make('p', {}, link('#/help-walking', 'When people need help with walking'), ' has more on how alike relatives are, over all families here.'));
    if (c.from.some(([, , whom]) => whom)) out.push(make('h2', {}, 'Where these people come from'), make('p', { cls: 'soft' }, 'Whom a paper looked at decides what it can find.'),
      grid([['Paper', ([id]) => cite(id)], ['People here', ([, n]) => n, { n: true }], ['Whom the paper looked at', ([, , whom]) => whom ? cap(whom) : make('span', { cls: 'soft' }, 'Single people or families, not a tested group')]], c.from, { bare: true }));
    const signs = signTables(counted, c.sought, c.name); if (signs) out.push(make('h2', {}, 'Signs that the papers report'), signs);
    const seen = D.pictures.filter(v => v.changes.includes(c.name));
    if (seen.length) out.push(make('h2', {}, 'Pictures and videos'), make('p', { cls: 'soft' }, 'The papers show these. Each link opens the paper at the picture.'), grid([['Where', v => [link(v.link, v.name), `, ${paper(v.paper).name}`]], ['Kind', v => cap(v.kind)], ['What can be seen', v => [v.shows, v.note && make('div', { cls: 'soft' }, v.note)], { cls: 'long' }],
      ['People with this change', v => { const ours = v.people.filter(i => mine.some(p => p.id === i)).flatMap((i, j) => [j ? ', ' : '', link(at('person', i), i)]); return v.sure ? ours : ['some of ', ...ours]; }], ['License of the paper', v => v.licence]], seen, { bare: true }));
    const drawn = Object.keys(D.trees).filter(k => D.trees[k].change === c.name);
    if (drawn.length) out.push(make('h2', {}, drawn.length > 1 ? 'Family trees' : 'Family tree'), make('p', { cls: 'soft' }, HOW_TO_READ()), make('div', { cls: 'trees' }, drawn.map(k => pedigree(k))));
    if (told.length) out.push(make('h2', {}, 'What the papers say about inheritance'), grid([['Family', ([, f]) => [cite(f.source_id), f.family_label ? `, ${f.family_label}` : '']], ['People here', ([, f]) => f.people, { n: true }], ['Carriers without signs', ([, f]) => f.unaffected_carriers, { n: true }], ['New in the family (de novo)', ([, f]) => f.de_novo && f.de_novo + (f.de_novo_basis ? ` (${f.de_novo_basis})` : '')], ['Affected relatives who carry it', ([, f]) => f.affected_relatives_with_it, { n: true }], ['Goes with the disease (segregation)', ([, f]) => f.segregation], ['What the paper says', ([, f]) => [f.de_novo_quote && inQuotes(f.de_novo_quote, f.de_novo_place), f.segregation_quote && inQuotes(f.segregation_quote, f.segregation_place)], { cls: 'quote long' }]], told, { name: file('families'), filter: false, count: false, stack: true }),
      silent > 0 && make('p', { cls: 'soft small' }, `For the other ${many(silent, 'family', 'families')} with this change, the papers say neither whether it was new nor whether affected relatives carry it.`),
      make('p', { cls: 'soft small' }, 'To classify a change, see also ', link('#/curators?at=how-each-change-runs-in-families', 'how each change runs in families'), ', with what counts and what does not.'));
  }
  if (c.grouped.length) out.push(make('h2', { id: 'reported-only-as-a-group' }, 'Reported only as a group'), make('p', { cls: 'soft' }, 'Here a paper gives one result for several people together, so nobody can tell which of them it belongs to. These results are not in the counts, charts and tables above.'),
    grid([['Group', g => [cap(g.group), g.with.length > 0 && make('div', { cls: 'soft' }, `With ${[c.name, ...g.with].join(', ').replace(/, (?=[^,]*$)/, ' or ')}`)]], ['People', g => g.people ? [g.people.toLocaleString('en'), g.mine > 0 && make('div', { cls: 'soft' }, `${g.mine} with ${c.name}`)] : '', { n: true }], ['What was found', g => [cap(g.results), g.notes.map(n => make('div', { cls: 'soft' }, n))], { cls: 'long' }],
      ...(c.grouped.some(g => g.quotes.length) ? [['What the paper says', g => g.quotes.map(([words, where]) => inQuotes(words, where)), { cls: 'quote long' }]] : []), ['Paper', g => [link(g.url, g.paper), g.read && make('div', { cls: 'soft' }, g.read)]], ['Also here one by one', g => g.ill ? cap(g.here) : '']], c.grouped, { bare: true, stack: true }));
  if (beside.length) out.push(make('h2', {}, 'Carried beside another change'), grid([['Person', p => link(at('person', p.id), p.id)], ['Main change', p => link(at('change', p.change), p.change)], ['Paper', p => cite(p.paper)]], beside, { bare: true }));
  if (other.length) out.push(make('h2', {}, 'Other papers that name it'), grid([['Paper', r => r.url ? link(r.url, r.name) : r.name], ['What it holds', r => ({ 'people, paper not readable here': 'people, in a paper we could not use', 'counted or named only': 'names or counts it', 'counted in a review': 'a review that counts families' })[r.kind] || r.kind], ['People', r => r.people, { n: true }], ['Families', r => r.families, { n: true }], ['Written as', r => r.variant_as_printed], ['Note', r => r.note, { cls: 'soft' }]], other, { name: file('papers'), filter: false, count: false, stack: true }));
  if (studies.length) out.push(make('h2', { id: 'laboratory-studies' }, 'Laboratory studies'), grid([['Paper', m => link(m.url, m.name)], ['Kind', m => m.study_kind], ['What was used', m => m.model], ...(studies.some(m => !/^none/.test(m.intervention_tested)) ? [['Tested to change the course', m => m.intervention_tested.replace(/^none/, 'nothing')]] : []), ['What the paper says', m => [`“${tidy(m.quote)}” `, there(m.place), m.notes && make('div', { cls: 'soft' }, m.notes), make('div', { cls: 'soft small' }, link('#/check?' + new URLSearchParams({ card: m.study_row_id }), 'Check or correct it'))], { cls: 'quote long' }]], studies, { name: file('laboratory'), filter: false, count: false, stack: true }));
  out.push(make('p', { cls: 'soft' }, 'Is something here wrong or missing? ', link(tellAbout(c.name), 'Tell us'), ', by email or on GitHub.'));
  return out;
}

// ------------------------------------------------------------------ up to four changes side by side
const SIDES = ['#1d5fb4', '#b4530a', '#1f7d5c', '#93398f']; // one for each change, in the order they were chosen. Each is always named in words too
const inARow = list => list.length < 2 ? list.join('') : `${list.slice(0, -1).join(', ')} and ${list.at(-1)}`;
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

/* The rows of the comparison: [part, [name, first, second...]...]. A row that is empty for all is left out. */
function versus(sides) {
  const row = (name, f) => [name, ...sides.map(s => f(s))], has = (list, k, f) => list.filter(p => p.analysis[k] && f(p.analysis[k])).length;
  const share = (yes, known, silent) => known ? make('span', { cls: 'share' }, make('b', {}, `${yes} of ${known}`), make('i', { 'aria-hidden': 'true' }, make('i', { style: `width:${100 * yes / known}%` })), silent > 0 && make('small', {}, `not mentioned for ${silent}`)) : '';
  const exact = s => s.people.map(range).filter(v => v && v[0] === v[1]).map(v => v[0]);
  const walks = Object.keys(WALKS).filter(w => sides.some(s => s.people.some(p => p.analysis.walking === w)));
  const signs = D.mainSigns.map(([k, name]) => [name, ...sides.map(s => [has(s.people, k, v => v === 'yes'), has(s.people, k, v => v === 'yes' || v === 'no')])]).filter(r => r.slice(1).some(x => x[0])).sort((a, b) => sum(b.slice(1), x => x[0]) - sum(a.slice(1), x => x[0]));
  const labs = s => D.models.filter(m => m.change === s.c.name), total = (s, k) => sum(s.c.dna, d => d[k]);
  return [
    ['Who they are', '',
      row('People here', s => { const maybe = total(s, 'repeats'), untested = s.people.filter(p => p.analysis.change_assumed === 'yes').length; return [link(`#/people?change=${encodeURIComponent(s.c.name)}`, many(s.people.length, 'person', 'people')), make('span', { cls: 'soft' }, [maybe && `, ${maybe} may be the same person as another`, untested && `, ${untested} was not tested`].filter(Boolean).join(''))]; }),
      row('Families and papers', s => `${many(total(s, 'families'), 'family', 'families')}, ${many(uniq(s.people.map(p => p.paper)).length, 'paper')}`),
      row('Paper with the most people', s => { const [id, n, whom] = s.c.from[0]; return [cite(id), `, ${n} of ${s.people.length}`, whom && make('span', { cls: 'soft' }, `: ${whom}`)]; }),
      row('Carriers without signs', s => String(total(s, 'well'))),
      ...sides.some(s => s.people.some(p => p.analysis.zygosity)) ? [row('Copies of the gene that are changed', s => { const n = k => s.people.filter(p => p.analysis.zygosity === k).length, both = n('homozygous'), one = n('heterozygous'), silent = s.people.length - both - one; return [[both, 'both'], [one, 'one']].filter(x => x[0]).map(([k, w]) => `${w} in ${k}`).concat(silent ? [`not said for ${silent}`] : []).join(', '); })] : [],
      ...sides.some(s => apart(s.c).length) ? [row('Reported only as a group, so not counted here', s => apart(s.c).length ? apart(s.c).map(g => make('div', {}, `${g.people ? many(ofGroup(g) || g.people, 'person', 'people') : cap(g.group)}${!g.with.length ? '' : g.mine ? `, together with ${others(g)}` : ` with ${[s.c.name, ...g.with].join(' or ')}`}, `, link(g.url, g.paper))) : 'none')] : [],
      row('Everyone published up to July 2016', s => { const n = total(s, 'review_people'); return n ? [`${many(n, 'person', 'people')} in ${many(total(s, 'review_families'), 'family', 'families')}, counted by `, link(paper('PMC5580821').url, 'Horga 2017'), make('span', { cls: 'soft' }, ', some perhaps the same as here')] : 'not in that count'; }),
      row('New in the family (de novo)', s => { const kin = Object.values(D.families).filter(f => f.change === s.c.name), fresh = kin.filter(f => NEW_IN.includes(f.de_novo)), n = fresh.length, part = fresh.filter(f => f.de_novo === MOSAIC).length;
        return n ? [`${n} of ${many(kin.length, 'family', 'families')}`, twice(fresh) > 0 && make('small', {}, maybeOnly(fresh)), part > 0 && make('small', {}, `${part === n ? '' : `in ${part} `}from a parent who has it in only part of the cells (a mosaic)`)].filter(Boolean) : 'not reported'; }),
      row('Disease in the papers, by closest standard name', s => listOf(p => p.change === s.c.name ? [p.analysis.disease].filter(Boolean) : []).map(([name, n]) => make('div', {}, `${name} (${n})`)))],
    ['When it began', 'Ages in years, for people with signs. The middle value counts only those whose paper gives one age.',
      row('One age given: middle age, lowest and highest', s => middle(exact(s))),
      ...['Only a range given', 'Only a word given', 'Not given'].flatMap((words, i) => sides.some(s => s.c.began[i + 1]) ? [row(words, s => s.c.began[i + 1] ? many(s.c.began[i + 1], 'person', 'people') : 'nobody')] : []),
      row('The illness that began then', s => listOf(p => p.change === s.c.name ? [p.analysis.onset_is_of].filter(Boolean) : []).map(([illness, n]) => make('div', {}, `${illness} (${n})`))),
      ...Object.keys(ONSET).map(k => row(cap(ONSET[k][1].replace(/^at /, '')), s => share(has(s.people, 'onset_group', v => v === k), has(s.people, 'onset_group', v => ONSET[v])))) ],
    ['How they walk', 'Out of those whose paper says anything about it.',
      ...walks.map(w => row(WALKS[w], s => share(has(s.people, 'walking', v => v === w), has(s.people, 'walking', () => true), s.people.filter(p => !p.analysis.walking).length)))],
    ['Signs', [`Out of those whose paper says whether they have it. ${D.notes.silence}`, ...sides.flatMap(s => s.c.sought.map(x => ` ${s.c.name}: ${x.charAt(0).toLowerCase() === x.charAt(0).toUpperCase() ? x : low(x)}`))].join(''),
      ...signs.map(([name, ...found]) => [name, ...found.map(([yes, known], i) => share(yes, known, sides[i].people.length - known))])],
    ['Nerve tests and severity', `Middle value, with the lowest and the highest in brackets, and n for the number of people. One or two numbers stand as they are. ${D.notes.speeds} ${D.notes.scores}`,
      ...D.results.map((name, k) => {   // the second row of a speed counts only tests with an age. Where that leaves out nobody, or everybody, it says so
        const of = (s, k) => (s.c.nerves[k + 1] || '').replace(/^—$/, ''), again = / only tests with an age$/.test(name) && sides.some(s => of(s, k));
        return row(name, s => of(s, k) || (again && /^\d/.test(of(s, k - 1)) ? /no test age/.test(of(s, k - 1)) ? 'no test has an age' : 'the same, because all have an age' : '')); })],
    ['The change itself', '',
      row('DNA', s => s.c.dna.map(d => make('div', {}, d.dna || `printed as ${d.printed}`))), row('Protein', s => s.c.protein === 'NR' ? '' : s.c.protein), row('Kind', s => cap(s.c.kind)), row('Place in the protein', s => `${cap(s.c.region)}, position ${s.c.codon} of 543`),
      row('ClinVar', s => s.c.dna.map(d => make('div', {}, d.vcv ? link(`https://www.ncbi.nlm.nih.gov/clinvar/variation/${d.vcv}/`, cap(d.class)) : cap(d.class)))),
      row('Laboratory studies', s => { const n = uniq(labs(s).map(m => m.pmid)).length; return n ? link(`${at('change', s.c.name)}?at=laboratory-studies`, `${many(n, 'paper')}: ${uniq(labs(s).map(m => m.study_kind)).join(', ')}`) : 'none found'; })],
  ].map(([part, note, ...rows]) => [part, note, rows.filter(([, ...cells]) => cells.some(c => Array.isArray(c) ? c.length : c))]).filter(([, , rows]) => rows.length);
}

/* The changes that people here carry, those with the most people first, and the first of them that is not asked for already. */
const byPeople = () => SEEN.map(c => [c.name, COUNTED.filter(p => p.change === c.name).length]).filter(x => x[1]).sort((a, b) => b[1] - a[1]).map(x => x[0]), partner = (...names) => byPeople().find(n => !names.includes(n));
const comparing = names => `#/compare?${new URLSearchParams(names.map((n, i) => ['abcd'[i], n]))}`;
const COMPARED = SEEN.filter(c => COUNTED.some(p => p.change === c.name));

function comparePage(_, asked) {
  const found = text => D.changes[text] || CHANGES.find(x => x.find.some(n => norm(n) === norm(text))), wanted = [...'abcd'].map(k => (asked.get(k) || '').trim()).filter(Boolean);
  const odd = uniq(wanted.filter(text => !found(text))).map(text => text.length > 40 ? text.slice(0, 40) + '…' : text), nobody = uniq(wanted.map(found).filter(c => c && !COMPARED.includes(c))), chosen = wanted.map(found).filter(c => COMPARED.includes(c)).map(c => c.name), state = uniq(chosen), added = [];
  while (state.length < 2) { added.push(state.length ? partner(...state) : 'N98S'); state.push(added.at(-1)); }
  /* What was asked for and is not shown as it was asked. */
  const amiss = [...odd.map(text => `“${text}” is left out, because no such change is on record here.`),
    ...nobody.map(c => [link(at('change', c.name), c.name), ' is left out, because ', apart(c).length ? 'the people with it are only reported as a group.' : 'nobody described here one by one carries it.']), ...uniq(chosen.filter((n, i) => chosen.indexOf(n) < i)).map(n => `${n} was chosen twice and is shown once.`)];
  if (amiss.length && added.length) amiss.push(`${inARow(added)} ${added.length > 1 ? 'are' : 'is'} shown instead, so that there is something to compare.`);
  const body = make('div', { cls: 'versus-all' }), about = make('p', { cls: 'note', hidden: !amiss.length }, amiss.map((words, i) => [i ? ' ' : '', words]));
  const show = (first = false) => {
    const names = state.filter(Boolean), sides = names.map(name => ({ c: D.changes[name], people: COUNTED.filter(p => p.change === name) })), same = names.find((n, i) => names.indexOf(n) < i);
    if (!first) { about.hidden = true; addressIs(comparing(names)); document.title = `${inARow(names)} compared | CMT2E evidence`; say(same ? 'Choose different changes' : inARow(names)); }   // until something is chosen, the address stays as it was asked for
    if (same) { body.replaceChildren(make('p', { cls: 'note' }, `${same} is chosen twice. Choose another change to compare it with.`)); return; }
    /* At what age which illness began: for most people with T88P it was not a nerve disease. */
    const others_ = sides.map(s => [s, s.people.filter(p => range(p)), s.people.filter(p => range(p) && otherIllness(p))]).filter(x => x[2].length).map(([s, all, some]) => ` With ${s.c.name}, what began was ${inARow([...group(some, otherIllness)].map(([illness, ps]) => `${illness} in ${ps.length}`))}, of ${all.length}.`).join('');
    const plots = [facing('Age when it began', 'Years', others_, 0, 70, 10, range, sides), facing('Motor speed in the median nerve of the arm', 'Meters per second', YOUNG, 10, 60, 10, armSpeed, sides, undated)].filter(Boolean);
    const chart = chartFor(names), few = sides.filter(s => s.people.length < 5), related = sides.filter(s => Object.values(D.families).some(f => f.change === s.c.name && f.shared_ancestor === 'likely'));
    const head = make('tr', {}, make('td', {}), sides.map((s, i) => make('th', { scope: 'col', style: `border-color:${SIDES[i]}` }, link(at('change', s.c.name), s.c.name))));
    body.replaceChildren(
      make('p', { cls: 'note' }, 'A difference here is a lead, not a proof. Papers choose whom they describe and what they measure.', few.length ? ` Few people are here with ${inARow(few.map(s => `${s.c.name} (${s.people.length})`))}.` : '', related.length ? ` Most families with ${inARow(related.map(s => s.c.name))} are related to each other.` : ''),
      make('div', { cls: 'pair' }, plots),
      make('table', { cls: names.length > 2 ? 'versus several' : 'versus' }, make('caption', { cls: 'unseen' }, `${inARow(names)}, side by side`), make('thead', {}, head),
        versus(sides).map(([part, note, rows]) => make('tbody', {}, make('tr', { cls: 'part' }, make('th', { colspan: 1 + sides.length, scope: 'rowgroup' }, make('h2', {}, part), note && make('p', { cls: 'soft small' }, note))),
          rows.map(([name, ...cells]) => make('tr', {}, make('th', { scope: 'row' }, name), cells.map((c, i) => make('td', { style: `--side:${SIDES[i]}`, 'data-h': names[i] }, !c || (Array.isArray(c) && !c.length) ? make('span', { cls: 'soft' }, 'not given') : c))))))),
      make('div', { cls: 'actions' }, make('button', { type: 'button', on: { click: () => save(`NEFL-${names.map(n => n.replace(/\*/g, 'ter').replace(/\W+/g, '_')).join('-and-')}-people.csv`, peopleCsv(sides.flatMap(s => s.people))) } }, names.length > 2 ? 'Download these groups (CSV)' : 'Download both groups (CSV)'), copyButton('Copy a link to this comparison', () => onSite(comparing(names)))),
      make('p', {}, ...(chart.sure ? ['This page only puts them side by side. ', link(chart.to, 'A chart of the two'), ' says how sure a difference is, and what else could be behind it.']
        : [names.length > 2 ? 'This page only puts them side by side.' : 'This page only puts them side by side, and too few families are here to say how sure a difference is.', ...(chart.to ? [' In ', link(chart.to, names.length > 2 ? 'a chart of them' : 'a chart of the two'), ' you can look at other results.'] : []), names.length > 2 && ' To see how sure a difference is, compare two at a time.'].filter(Boolean))));
  };
  const pick = (k, label) => { const s = make('select', { on: { change: e => { state[k] = e.target.value; show(); } } }, k > 1 && make('option', { value: '' }, 'none'), COMPARED.map(c => make('option', { value: c.name }, `${c.name} (${COUNTED.filter(p => p.change === c.name).length})`))); s.value = state[k] || ''; return make('label', {}, label, s); };
  show(true);
  return [make('h1', { 'data-title': `${inARow(state)} compared` }, 'Compare gene changes'), make('p', { cls: 'lead' }, 'Choose two to four changes, and see the people who carry them side by side. In the charts, each dot is one person. Choose a dot to open that person’s record, or open the same people as a list from the first row of the table.'),
    about, make('div', { cls: 'tools filters two' }, ['First change', 'Second change', 'Third change', 'Fourth change'].map((label, k) => pick(k, label))), body];
}

function signTables(list, sought = [], change = '') {
  const count = (k, f) => list.filter(p => p.analysis[k] && f(p.analysis[k])).length, them = (k, sign, n, more = {}) => n && link(`#/people?${new URLSearchParams({ change, [k]: sign, ...more })}`, String(n)), exactly = t => list.filter(p => said(p, 'present').includes(t.label)).length;
  const main = D.mainSigns.map(([k, name]) => [name, count(k, v => v === 'yes'), count(k, v => v === 'no'), k]).filter(r => r[1] || r[2]).sort((a, b) => b[1] - a[1] || b[2] - a[2]);
  const reflexes = ['knee', 'ankle'].map(k => [k, ['absent', 'reduced', 'normal', 'brisk'].map(w => [w, count(`${k}_reflexes`, v => v === w)]).filter(r => r[1])])
    .filter(r => r[1].length).map(([k, found]) => [`${cap(k)} reflexes: `, ...found.flatMap(([w, n], i) => [`${i ? ', ' : ''}${w} in `, them(k, w, n)]), '. ']);
  const terms = new Map();
  for (const p of list) for (const [id, label, status] of D.signs[p.id] || []) for (const [i, name] of [[id, label], ...(status === 'present' ? D.broader[label] || [] : [])]) terms.set(i, { id: i, label: name });
  const all = [...terms.values()].map(t => ({ ...t, present: list.filter(p => hasSign(p, t.label)).length, absent: list.filter(p => lacksSign(p, t.label)).length, named: exactly(t) })).filter(t => t.present || t.absent).sort((a, b) => b.present - a.present || b.absent - a.absent || a.label.localeCompare(b.label));
  if (!main.length && !all.length) return null;
  return [make('p', { cls: 'soft' }, [D.notes.silence, ...sought].join(' ')), main.length ? grid([['Sign', r => r[0]], ['Has it', r => them('sign', r[3], r[1]), { n: true }], ['Said not to', r => them('not', r[3], r[2]), { n: true }], ['Paper silent', r => list.length - r[1] - r[2], { n: true }]], main, { bare: true }) : null,
    reflexes.length ? make('p', {}, ...reflexes.flat()) : null,
    all.length ? make('details', { open: !main.length }, make('summary', {}, `Every sign in standard terms (${all.length}, Human Phenotype Ontology)`), make('p', { cls: 'soft small' }, 'A general term counts everyone who has a narrower one. “By this name” counts only those whose words in the paper were given this very term. Someone is said not to have a sign only where the paper rules out that very one.'),
      grid([['Term', t => [t.label, ' ', make('a', { cls: 'small', href: `https://hpo.jax.org/browse/term/${t.id}` }, t.id)]], ['Has it', t => them('sign', t.label, t.present), { n: true }], ['By this name', t => them('sign', t.label, t.named, { named: 'yes' }), { n: true }], ['Said not to', t => them('not', t.label, t.absent), { n: true }]], all, { bare: true })) : null];
}

/* The one in whom the change was new, where this person has it from them. */
const firstWith = p => D.people.find(x => x !== p && x.analysis.family_key === p.analysis.family_key && x.analysis.inheritance_group === 'de novo'), freshIn = p => p.analysis.inheritance_group === 'de novo' || p.analysis.inheritance_group === MOSAIC ? (D.families[p.analysis.family_key] || {}).de_novo : '';
function cameFrom(p) {
  const first = freshIn(p) ? null : firstWith(p);
  return p.analysis.inheritance_group === 'mosaic' ? 'it arose in this person, who has it in only part of the cells (a mosaic), and was passed on' : freshIn(p) === MOSAIC ? 'from a parent who has it in only part of the cells (a mosaic)' : first ? ['no. It was new in ', link(at('person', first.id), first.printed.individual_label || first.id), ', who passed it on'] : (D.families[p.analysis.family_key] || {}).de_novo;
}

/* What people have compared with the paper of one record: each fact, what they said of it, when, and who they are. */
const VERDICTS = { right: 'It matched the paper.', wrong: 'It did not match the paper.', unsure: 'They could not tell.' };
function checkedAlready(id) {
  return [...group(D.checked[id] || [], ([, , day, who]) => `${day}, by ${who}`)].map(([by, facts]) => { const all = facts.map(([fact, said, , , again]) => `“${fact}” ${VERDICTS[said]} ${again ? again.replace(/\.?$/, '. ') : ''}`);
    return facts.length < 4 ? make('p', { cls: 'soft small' }, make('strong', {}, 'Checked by a person: '), all, `(${by})`) : make('details', { cls: 'small' }, make('summary', {}, `A person has checked ${facts.length} facts of this record (${by})`), make('ul', {}, all.map(x => make('li', {}, x)))); });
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
  const out = [
    make('div', { cls: 'name person', 'data-title': `${p.change} in ${source.name}, ${r.individual_label || p.id}` }, make('div', {}, make('h1', {}, `${c ? p.change : 'A person'} in ${source.name}`),
      make('p', {}, `${[!c && 'The paper does not name the NEFL change', dna && dna !== p.change && dna, a.zygosity, r.affected === 'no' && 'no signs of the disease'].filter(Boolean).join(', ')}${r.individual_label ? `. The paper calls this person “${r.individual_label}”.` : ''}`.replace(/^\. /, '')), make('p', { cls: 'soft small' }, `Record ${p.id}`)),
      make('div', { cls: 'next' }, same[i - 1] && make('a', { cls: 'button', href: at('person', same[i - 1].id) }, '‹ Previous'), same[i + 1] && make('a', { cls: 'button', href: at('person', same[i + 1].id) }, 'Next ›'))),
    self.length > 0 && make('p', { cls: 'note' }, p.repeat === 'sure' ? REPEAT.sure : compared.some(d => d.verdict === 'same person') ? 'This person is also in another paper here, and is counted only once.' : REPEAT.maybe, ' See ', also(uniq(self)), '.'),
    a.change_assumed === 'yes' && make('p', { cls: 'note' }, 'The paper says that this person was not tested for the change. It still counts the person as a carrier.'),
    make('div', { cls: 'actions' }, source.url && make('a', { cls: 'button', href: treeOnly(p) ? D.trees[a.family_key].link : exact ? start[1] : source.url }, treeOnly(p) ? 'Open the family tree in the paper' : exact ? 'Open the paper at this person' : 'Open the paper'), make('a', { cls: 'button', href: tellAbout(p.id) }, 'Report a mistake'), make('a', { cls: 'button', href: reviewAt(p.id) }, 'Check this person line by line'), copyButton('Copy link', () => `${location.origin}${location.pathname}${at('person', p.id)}`)),
    ...checkedAlready(id),
    make('h2', {}, 'The person and the disease'),
    rows([['Sex', a.sex], ['Country', a.country && `${a.country}${a.country_known_from === 'person' ? '' : ' (where the paper’s patients come from)'}`], ['Ancestry', r.ancestry], ['Age when it began', began(p) && (num(began(p)) !== null ? `${began(p)} years` : began(p))], ['First sign', r.first_symptom], ['Age when examined', r.age_at_exam_years && `${r.age_at_exam_years} years`], ['Age when last seen', r.age_at_last_followup_years && `${r.age_at_last_followup_years} years`], ['Age at death', r.deceased_age],
      ['Diagnosis in the paper', r.phenotype_reported], ['Type of nerve disease', r.neuropathy_type_reported], ['Walking', !D.walking[id] && r.ambulation], ['Hearing', hears(p)], ['Brain and spinal cord', r.cns_involvement], ['MRI of the brain', a.brain_mri], ['What was found', parts(r.features)], ['Note', r.notes]]),
    make('h2', {}, 'The gene and the family'),
    rows([['NEFL change', c ? [link(at('change', p.change), p.change), dna && dna !== p.change ? `, ${dna}` : ''] : 'not named'], ['Copies changed', r.zygosity], ['Second NEFL change', second && link(at('change', second.name), second.name)], ['Other genes', r.other_genetic_findings], ['Inheritance in the paper', r.inheritance_reported], ['What the paper calls the change', r.variant_classification_reported && `${r.variant_classification_reported}${known ? ` (meaning ${r.classification_normalised})` : ''}`], ['Parents related', r.consanguinity], ['Place in the family', [r.proband === 'yes' ? 'first person seen in the family' : '', r.relationship].filter(Boolean).join(', ')],
      ['New in this person (de novo)', kin.de_novo && [cameFrom(p), kin.de_novo_quote && inQuotes(kin.de_novo_quote, kin.de_novo_place)]], ['Goes with the disease (segregation)', kin.segregation && [kin.segregation, kin.segregation_quote && inQuotes(kin.segregation_quote, kin.segregation_place)]], ['One shared ancestor with other families', kin.shared_ancestor && [kin.shared_ancestor, kin.shared_ancestor_quote && inQuotes(kin.shared_ancestor_quote, kin.shared_ancestor_place)]], ['About the family', kin.notes], ['Relatives here', family.flatMap((f, j) => [j ? ', ' : '', link(at('person', f.id), f.printed.individual_label || f.id)])]]),
  ];
  if (D.trees[a.family_key]) out.push(make('h3', {}, 'The family tree'), pedigree(a.family_key, id), make('p', { cls: 'soft small' }, HOW_TO_READ()));
  const scores = D.scores[id]; if (scores) out.push(make('h2', {}, 'Scores'), rows(scores.map(([scale, value, visit, where, version, k]) => [scale === 'CMTNS' ? 'CMTNS, version not named' : scale, [sourced(id, 'scores', k, value), visit ? ` (${visit})` : '', make('div', { cls: 'soft small' }, [cap(where.replace(/^the supplementary file [^,]+, /, 'supplement, ')), version && version.replace(/^Not named/, 'The paper does not name the version')].filter(Boolean).join('. ') + '.')]])), inPaper(id, 'scores'));
  const walks = D.walking[id]; if (walks) out.push(make('h2', {}, 'Walking'), rows(walks.map(([what, words, , note, k]) => [what, [sourced(id, 'walking', k, cap(words)), note && make('div', { cls: 'soft small' }, note)]])), ...uniq(walks.map(w => w[2]).filter(Boolean)).map(q => inQuotes(q)), inPaper(id, 'walking'));
  if (D.nerves[id]) out.push(make('h2', {}, 'Nerve tests'), ...nerveTables(D.nerves[id], id), inPaper(id, 'nerves'));
  if (D.strength[id]) out.push(make('h2', {}, 'Muscle strength'), make('p', { cls: 'soft' }, D.strength[id].some(s => s[4].startsWith('steps')) ? 'The paper gives steps, with what it means by each. They rest on the grades from 0 (no movement) to 5 (normal).' : 'From 0 (no movement) to 5 (normal).'), pivot(D.strength[id].map(([limb, part, side, grade, scale, weakness, note, k]) => [`${limb}, ${part}`, side || 'side not given', sourced(id, 'strength', k, strengthOf(limb, grade, scale, weakness) + (note ? ' *' : ''))]), 'Muscles'), ...uniq(D.strength[id].map(s => s[6]).filter(Boolean)).map(n => make('p', { cls: 'soft small' }, '* ' + n)), inPaper(id, 'strength'));
  if (D.imaging[id]) for (const [scan, list] of group(D.imaging[id], x => x[0])) out.push(make('h2', {}, `MRI${list[0][1] ? ` at age ${list[0][1]}` : ''}`), ...[...group(list, x => `${cap(x[2])}: ${x[6]}${x[8] && x[8] !== 'grade' ? ', ' + x[8] : ''}`)].flatMap(([title, some]) => [make('h3', {}, title), pivot(some.map(x => [x[4], `${x[3]}, ${x[5]}`, x[7]]), 'Structure')]));
  if (D.biopsies[id]) out.push(make('h2', {}, 'Biopsies'), rows(D.biopsies[id].map(([site, tissue, age, found, quote, k]) => [cap([site, tissue].filter(Boolean).join(' ')) + (age ? `, age ${age}` : ''), [found, inQuotes(quote, spots(id, 'biopsies')[k])]])));
  if (D.blood[id]) out.push(make('h2', {}, 'Blood tests'), rows(D.blood[id].map(([test, value, unit, normal, raised, k]) => [cap(test), [sourced(id, 'blood', k, [value, unit].filter(Boolean).join(' ') || 'result not given'), normal ? ` (normal ${normal})` : '', raised === 'yes' ? ', raised' : raised === 'no' ? ', not raised' : '']])), inPaper(id, 'blood'));
  const seen = D.pictures.filter(v => v.people.includes(id));
  if (seen.length) out.push(make('h2', {}, 'Pictures and videos in the paper'), rows(seen.map(v => [cap(v.kind), [`${v.shows}. `, link(v.link, `Open ${v.name}`), !v.sure && make('div', { cls: 'soft small' }, 'The paper does not say who of the family is shown.'), v.sure && v.note && make('div', { cls: 'soft small' }, v.note)]])));
  if (D.signs[id]) out.push(make('h2', {}, 'Signs in standard terms'), rows([['Has', signChips(id, 'present')], ['Said not to have', signChips(id, 'absent')]]), p.counted && make('p', { cls: 'soft small' }, 'For genetics software, the signs, the disease and the gene change are also in ', link(`${D.repo}/blob/main/phenopackets/${id}.json`, 'a Phenopacket file'), '.'));
  if (compared.length) out.push(make('h2', {}, 'Is this person also someone else here?'), ...compared.map(d => make('div', {}, make('h3', {}, `${d.papers}: ${d.verdict}`), make('p', {}, d.evidence), d.settle && make('p', {}, `What would settle it: ${d.settle.charAt(0).toLowerCase() + d.settle.slice(1)}. If you know, please tell us only whether this is one person or two, or where it is in print. `, make('strong', {}, 'Details that are not published should stay private.'), ' ', link(tellAbout(id), 'Tell us'), '.'), make('p', { cls: 'soft small' }, 'Compared with ', also(d.others), '.'))));
  out.push(make('h2', {}, 'Where it says so'), r.quote && make('blockquote', {}, tidy(r.quote)), inPaper(id, 'person'), make('p', {}, source.url ? link(source.url, `${source.name}: ${source.title}`) : source.name, source.journal ? ` ${source.journal}.` : ''),
    make('p', { cls: 'soft small' }, 'The quote places this person in the paper. Most links under “In the paper” open it at the exact words and highlight them. ' + (treeOnly(p) ? 'Only the family tree shows this person. Two AI models read it separately and agreed.' : 'Two separate AI readings were compared, and differences were settled against the text.') + (a.verified === 'yes' ? ' A person has checked the whole record.' : D.checked[id] ? ' What a person has checked stands at the top of this page.' : ' A person has not checked this record yet.')));
  return out;
}
const signChips = (id, status) => D.signs[id].filter(s => s[2] === status).flatMap(([hp, label], j) => [j ? ', ' : '', make('a', { href: `https://hpo.jax.org/browse/term/${hp}`, title: hp }, label)]);

/* rows: [row name, column name, value] */
/* A grade as printed. Some papers print + to +++ instead, which says nothing without what they mean by it. */
const strengthOf = (limb, grade, scale, weakness) => scale.startsWith('steps') ? `${grade} (${weakness === 'none' ? 'not weak' : weakness.replace('the upper arm or thigh', limb === 'arm' ? 'the upper arm' : 'the thigh')})` : grade;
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
/* What the box for a word looks through: the words of the record, the names of the signs that this person has, and other names of the change and the country. Every word must stand there, from the beginning of one of its words, and a phrase in quotation marks as a whole. */
const record = p => [p.id, p.change, paper(p.paper).name, ...Object.values(p.printed), ...Object.values(p.analysis), ...D.mainSigns.filter(([k]) => hasSign(p, k)).flatMap(([k]) => wordsFor(k)),
  ...said(p, 'present').flatMap(wordsFor), ...((D.changes[p.change] || {}).find || []), ...(p.analysis.country || '').split('; ').flatMap(x => OTHER_NAMES[x] || [])].join('\n');
const RECORDS = new Map(), flat = s => s.toLowerCase().normalize('NFKD').replace(/[\u0300-\u036f]/g, '').replace(/[\u2010-\u2015\u2212]/g, '-').replace(/ı/g, 'i').replace(/ø/g, 'o'), recordOf = p => RECORDS.get(p) || RECORDS.set(p, flat(record(p))).get(p);
const inRecord = (p, text) => [...flat(text).matchAll(/["“”„]([^"“”„]*)["“”„]?|([^\s"“”„]+)/g)].map(m => (m[1] || m[2] || '').trim().replace(/[,;]+$/, '')).filter(Boolean).every(w => holds(recordOf(p), w));
function peoplePage(_, asked) {
  const state = Object.fromEntries(['q', 'change', 'kind', 'region', 'sign', 'named', 'also', 'not', 'knee', 'ankle', 'disease', 'type', 'onset', 'walks', 'country', 'has', 'sex', 'paper', 'denovo', 'copies', 'ill', 'repeats'].map(k => [k, asked.get(k) || '']));
  const TESTS = { ...FILTERS, named: p => !state.sign || GROUPED[state.sign] || said(p, 'present').includes(state.sign) };
  const table = make('div', { cls: 'tight' }), count = make('strong'), hint = make('p', { cls: 'soft small', hidden: true }), chosen = {}, atTop = make('p', { cls: 'note', hidden: true });   // chosen: the name of each filter, and what is chosen there now
  /* The address of this list with one filter added or changed. */
  const instead = (changed, without = []) => `#/people?${new URLSearchParams({ ...Object.fromEntries(Object.entries(state).filter(([k, v]) => v && !without.includes(k))), ...changed })}`;
  /* The people who fit all the filters but these, so that each number is the number of people behind its link. */
  const pool = (without = []) => D.people.filter(p => (p.counted || state.repeats) && Object.entries(TESTS).every(([k, f]) => !state[k] || without.includes(k) || f(p, state[k])));
  /* Who has a sign by its own name, and who by a narrower one. */
  const narrower = sign => {
    const all = pool(['named']), rest = all.filter(p => !said(p, 'present').includes(sign)), n = all.length - rest.length; if (GROUPED[sign] || !rest.length) return [];
    if (state.named) return ['Only those whose words in the paper were given this very term. ', link(instead({}, ['named']), `Show all ${all.length}, with the narrower terms`), '.'];
    const terms = new Map(); for (const p of rest) for (const t of uniq(said(p, 'present'))) if (broader(t).includes(sign)) terms.set(t, (terms.get(t) || 0) + 1);
    const list = [...terms].sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0])), shown = list.slice(0, 4).map(([t, k]) => `${low(t)} (${k})`);
    return [`${all.length === 1 ? 'This person has it by a narrower name' : `Of these ${all.length} people, ${n ? n : 'none'} ${n === 1 ? 'has' : 'have'} the sign by this name, and ${n ? `${rest.length} by a narrower one` : 'all by a narrower one'}`}: ${shown.join(', ')}${list.length > 4 ? ` and ${list.length - 4} more` : ''}. `, n > 0 && link(instead({ named: 'yes' }), `Show only the ${n}`), n > 0 && '.'];
  };
  const refresh = (first = false) => {
    const list = pool().sort((a, b) => codon(a) - codon(b) || a.change.localeCompare(b.change) || paper(a.paper).name.localeCompare(paper(b.paper).name)), asks = new URLSearchParams(Object.entries(state).filter(([, v]) => v)).toString();
    if (!first) addressIs('#/people' + (asks ? '?' + asks : ''));
    count.textContent = state.repeats ? `${many(list.length, 'row')}, people counted twice included` : `${list.length} of ${many(COUNTED.length, 'person', 'people')}`; if (!first) say(count.textContent);
    /* What stands in the box for a word, said with filters, which can tell yes from no. A filter that is set stays as it is. */
    const { changes, said: sense, left } = state.q ? takenApart(state.q) : { changes: [] }, one = changes.length === 1 ? changes[0] : '', who = one ? ` with ${one}` : '', to = more => instead({ ...(one ? { change: one } : {}), ...more }, ['q']);
    const others = state.q && changes.length < 2 && (!one || !state.change || state.change === one) ? pool(['q']).filter(p => !one || p.change === one) : [], no = sense && sense.sign && sense.has && !state.not ? others.filter(p => lacksSign(p, sense.sign)).length : 0;
    const ways = (sense ? sense.places.filter(x => !state[x.key] && !(sense.has && x.key === 'not')).map(x => [{ [x.key]: x.value }, x.words.replace('the people', `the people${who}`), others.filter(p => fits(p, x)).length]) : one && !left && !state.change ? [[{}, `the people${who}`, others.length]]
      : one || !others.length ? [] : search(state.q).filter(e => e.exact && e.go.startsWith('#/people?')).map(e => [Object.fromEntries(new URLSearchParams(e.go.slice(9))), `“${e.label}”`]).filter(([f]) => Object.keys(f).every(k => !state[k])).map(([f, name]) => [f, name, others.filter(p => Object.entries(f).every(([k, v]) => TESTS[k](p, v))).length])).filter(x => x[2]);
    const wide = (out, address, among) => widerRuledOut(out, (b, words) => link(address({ not: b }), words), among).flatMap(p => [...p.childNodes]), only = ways.flatMap(([more, words, n], i) => [i ? ', or ' : '', link(to(more), words), ` (${n})`]);
    if (no) only.push(only.length ? ', or only ' : '', link(to({ not: sense.sign }), !only.length || OWN_WORDS[sense.sign] ? whoHas(sense.sign, false).replace('the people', `the people${who}`) : 'those who are said not to'), ` (${no})`);
    const says = [...(state.q ? ['This box finds words anywhere in a record. It cannot tell yes from no. ', ...(only.length ? ['Only ', ...only, '. '] : sense && sense.sign && !state[sense.has ? 'sign' : 'not'] ? [OWN_WORDS[sense.sign] ? `Nobody${who} on this list is known to do that. ` : `Nobody${who} on this list is said ${sense.has ? '' : 'not '}to have it: ${sense.name}. `] : []),
        ...(sense && !sense.has && !state.not ? [...wide(sense, to, others), ' '] : [])] : []),
      ...(state.not ? [OWN_WORDS[state.not] ? `Only ${whoHas(state.not, false)}, as far as the papers say. ` : `Only people whose paper says that they do not have it: ${low(GROUPED[state.not] || state.not)}. Where the paper says nothing, someone is not in this list. `, ...wide({ sign: state.not, has: false }, more => instead(more, ['not']), pool(['not']))] : state.sign ? narrower(state.sign) : [])];
    hint.hidden = !says.length; hint.replaceChildren(...says.flat().filter(Boolean));
    const now = Object.entries(chosen).filter(([k]) => state[k]).map(([, [label, value]]) => `${label}: ${value()}`);   // on a phone the filters and the count are far below the top
    atTop.hidden = !now.length; atTop.classList.toggle('on-paper', !narrow()); atTop.replaceChildren(make('strong', {}, `${count.textContent}. `), `${now.join('. ')}. `, make('span', { cls: 'off-paper' }, link('#/people', 'Show everyone')));
    const sorting = list.length > 1 && !state.repeats && explorer.from(state), buttons = [count, sorting && make('a', { cls: 'button', href: sorting }, 'Explore these people'),
        make('button', { type: 'button', on: { click: () => save('cmt2e-people.csv', peopleCsv(list)) } }, 'Download these people (CSV)'), list.some(p => D.nerves[p.id]) && make('button', { type: 'button', on: { click: () => save('cmt2e-nerve-tests.csv', nerveCsv(list)) } }, 'Download their nerve tests (CSV)')].filter(Boolean);
    table.replaceChildren(...(list.length && narrow() ? [make('div', { cls: 'tools' }, buttons), ...peopleBlocks(list, true)] : [list.length ? grid([['Change', p => D.changes[p.change] ? link(at('change', p.change), p.change) : 'not named', { sort: codon }], ...PERSON_COLUMNS], list, { trim: true, go: p => 'person/' + p.id, filter: false, count: false, label: '', tools: buttons })
      : make('p', {}, 'Nobody here fits all of that. Take one filter away to see more.')]));
    sideways(table);
  };
  const choice = ([v, w]) => Array.isArray(w) ? make('optgroup', { label: v }, w.map(choice)) : make('option', { value: v }, w);
  const pick = (key, label, options, any = 'any') => { const s = make('select', { on: { change: e => { state[key] = e.target.value; if (key === 'sign') state.named = ''; refresh(); } } }, make('option', { value: '' }, any), options.map(choice)); s.value = state[key]; if (s.selectedIndex < 0) { s.append(make('option', { value: state[key] }, `${state[key]} (0)`)); s.value = state[key]; } chosen[key] = [label, () => s.selectedOptions[0].textContent.replace(/ \(\d+[^()]*\)$/, '')]; return make('label', {}, label, s); };
  const counted = (list, name = x => x) => list.map(([v, n]) => [v, `${name(v)} (${n})`]);
  const text = make('input', { type: 'search', value: state.q, 'aria-label': 'Any word in the record', placeholder: 'Any word', on: { input: e => { state.q = e.target.value.trim(); refresh(); } } });
  const one = f => listOf(p => [f(p)].filter(Boolean)); chosen.q = ['Word', () => `“${state.q}”`];
  const signs = (main, terms) => [['Main signs, however the paper words them', counted(D.mainSigns.map(([k]) => [k, main(k)]).filter(x => x[1]).sort((a, b) => b[1] - a[1]), k => GROUPED[k])], ['Every sign, in standard terms (HPO). A general term takes in the narrower ones', terms]];
  const less = ['also', 'kind', 'region', 'not', 'knee', 'ankle', 'disease', 'type', 'has', 'country', 'sex', 'denovo', 'copies', 'ill', 'repeats'], bar = make('div', { cls: 'tools filters' }, make('label', {}, 'Word', text), pick('change', 'Change', counted(listOf(p => D.changes[p.change] ? [p.change] : []))), pick('sign', 'Sign', signs(k => COUNTED.filter(p => hasSign(p, k)).length, SIGNS.map(([v, n]) => [v, `${v} (${n}${byName(v) < n ? `, ${byName(v) || 'none'} by this name` : ''})`]))), pick('onset', 'Began', [...Object.keys(ONSET), 'not given'].map(k => [k, `${ONSET[k] ? ONSET[k][1].replace('before age', 'before').replace(/^at /, '') : k} (${COUNTED.filter(p => (p.analysis.onset_group || 'not given') === k).length})`])), pick('walks', 'Walks', counted(one(p => p.analysis.walking))), make('button', { type: 'button', on: { click: () => { location.hash = '#/people'; if (location.hash === '#/people') render(); } } }, 'Clear'),
    make('details', { cls: 'less', open: less.some(k => state[k]) }, make('summary', {}, 'More filters'), make('div', { cls: 'tools filters' }, pick('also', 'And this sign too', signs(k => COUNTED.filter(p => hasSign(p, k)).length, counted(SIGNS))), pick('kind', 'Kind of gene change', counted(one(p => geneOf(p).kind), k => k === 'nonsense' ? 'nonsense (a stop)' : k)), pick('region', 'Part of the protein', counted(one(p => geneOf(p).region))), pick('not', 'Said not to have', signs(k => COUNTED.filter(p => lacksSign(p, k)).length, counted(RULED_OUT))), pick('knee', 'Knee reflexes', counted(one(p => p.analysis.knee_reflexes))), pick('ankle', 'Ankle reflexes', counted(one(p => p.analysis.ankle_reflexes))), pick('disease', 'Name of the disease', counted(DISEASES)), pick('type', 'Type of nerve disease', counted(one(p => p.analysis.neuropathy_group))), pick('has', 'Has results for', counted(listOf(p => p.has), h => HAS[h])), pick('country', 'Country', counted(COUNTRIES)), pick('sex', 'Sex', counted(one(p => p.analysis.sex))), pick('denovo', 'New in the person (de novo)', counted(one(freshIn))), pick('copies', 'Copies of the gene changed', counted(one(copiesOf))), pick('ill', 'Signs of the disease', counted(one(illOf), v => ({ yes: 'has signs', no: 'has the change but no signs' }[v] || v))), pick('repeats', 'People counted twice', [['yes', 'shown']], 'left out'))));
  refresh(true);
  return [make('h1', {}, 'People'), make('p', { cls: 'lead' }, 'Everyone described one by one, with one row each. Choose a row to see all that the paper says about that person.'),
    state.paper && make('p', {}, `Only people from ${paper(state.paper).name}: ${paper(state.paper).title} `, paper(state.paper).url && link(paper(state.paper).url, 'Open the paper'), '. ', link('#/people', 'Show everyone'), '.'), atTop, bar, hint, columnsMeant(), table,
    !narrow() && COLUMNS_NOTE()];
}

const EVERYONE = 'Everyone here has a change in the NEFL gene, so there is nobody to list without one.';
/* The words beside a change that nothing here was found for, such as “Japan” in “N98S hearing loss in Japan”. */
const leftOver = text => { const rest = nameless(text), over = less(signsIn(rest).reduce((t, s) => t.replace(s.words, ' '), rest), smallWord); return over && wavers(over) ? rest : over; };
function searchPage(_, ask) {
  const text = ask.get('q') || '', { all, short, sides = [], from, both } = found(text), kinds = group(all, e => e.kind), spot = placeIn(cleaned(text)), parts = takenApart(from), { said, out, either } = parts, groups = askedOf(parts), called = k => D.changes[k] ? k : `a ${k}${k === 'frameshift' ? '' : ' change'}`;
  const read = toldIn(from, both), told = sides.length ? [] : read, more = said || told.length || sides.length || groups.length !== 1 ? [] : besides(from).more, things = told.length ? told : said ? [said] : more.length ? [{ any: more }] : groups.length === 1 && !wavers(from) ? signsIn(nameless(from)).map(s => ({ sign: s.sign, has: true })) : [];
  const either2 = /\bor\b/i.test(nameless(from)), waysFor = f => f.places && !f.sign ? f.places : filtersOf(f), among = groups.length ? groups : sides.length || told.length > 1 ? [null] : [], having = (list, g) => COUNTED.filter(p => (!g || isOf(p, g)) && list.every(f => waysFor(f).some(x => fits(p, x)))), withIt = g => g ? 'with ' + called(g[1]) : 'here';
  const lacking = g => sides.length ? sides.flatMap(s => [wayOf(s, true), wayOf(s, false)]).filter(x => !manyWith(x, g)) : things.flatMap(f => f.any && f.any.some(x => manyWith(x, g)) ? [] : waysFor(f).filter(x => !manyWith(x, g)).map(x => f.two ? { ...x, two: true } : x)), meaning = e => e.kind === 'Topic' && !/^\d/.test(e.detail) ? `${e.label}, ${e.detail.replace(/, in \d.*$/, '')}` : e.label;
  const none = among.flatMap(g => {   // each thing asked for that nobody has, among the people that the text is about, or whether anybody has all of it
    const missed = lacking(g).map(x => {
      const not = x.key === 'not', sign = not || x.key === 'sign', turned = sign && !sides.length && !x.two ? manyWith(wayOf(x.value, not), g) : 0;
      return make('p', {}, `Nobody ${withIt(g)} is ${x.entry ? 'on this list' : not ? 'listed as not having this' : 'listed with this'}: ${x.entry ? meaning(x.entry) : sign ? low(GROUPED[x.value] || x.value) : `${x.value} ${x.key} reflexes`}. `, turned > 0 && link(inList(not ? 'sign' : 'not', x.value, g ? [g] : []), `See the ${turned} ${g ? `with ${called(g[1])} ` : ''}${not ? 'who have it' : 'said not to have it'}`));
    });
    if (missed.length || told.length < 2 || either2) return missed; const ways = oneOfEach(told).filter(way => way.length > 1), some = told.some(f => f.two) && ways.some(way => having(way, g).length);
    return ways.flatMap(way => { const people = having(way, g), one = together(way, g), what = ways.length > 1 ? `: ${way.map(callFinding).join(', ')}` : ''; if (one && one.n || some && !people.length) return [];
    return [make('p', {}, people.length ? [`${many(people.length, 'person', 'people')}${g ? ' ' + withIt(g) : ''} ${people.length === 1 ? 'has' : 'have'} all of this together${what ? ` (${what.slice(2)})` : ''}: `, people.slice(0, 12).flatMap((p, i) => [i ? ', ' : '', link(at('person', p.id), p.id)]), people.length > 12 ? ` and ${people.length - 12} more. One list cannot show them.` : '.'] : `Nobody ${withIt(g)} has all of this together, as far as the papers say${what}.`)]; });
  });
  const unused = w => { const other = less(from, x => x === plain(w)); return !!other && other !== from && [found(other).all, all].map(list => list.map(e => e.go).sort().join()).every((x, i, both) => x === both[0]); };   // “severe” in “severe CMT”
  const whole = groups.length === 1 && !said && !told.length && !more.length && !sides.length && all.length > 0 && !short && all.every(e => /^(Change|Kind of gene change|Sign)$/.test(e.kind)), odd = told.length || said || groups.length > 1 || whole && read.odd.length ? read.odd : whole ? [leftOver(from)].filter(Boolean) : read.odd.filter(w => (groups.length || unused(w)) && MEASURE.has(plain(w)) && !all.some(e => plain(e.label).split(' ').includes(plain(w)))), alone = whole && !all.some(e => e.kind === 'Sign'), quoted = odd.map(x => `“${x}”`).join(' and ');
  const kept = told.length ? told : said && said.sign && !said.bare ? [said] : [], these = out.length && !out.includes('NEFL') && !groups.length && kept.length && !(either2 && kept.length > 1) ? having(kept) : [], gone = these.filter(p => out.includes(p.change) || out.includes(geneOf(p).kind)).length, theirs = kept.some(f => f.two) ? 'whose papers say either way' : kept.length > 1 ? 'listed with all of this' : kept.length && kept[0].any ? `on ${kept[0].any.length > 1 ? 'these lists' : 'this list'}` : kept.length && kept[0].sign && !kept[0].has ? 'said not to have this' : 'listed with this';
  return [make('h1', {}, text.trim() ? `Results for “${text}”` : 'Look something up'), finder(make('form', { cls: 'find big-find', role: 'search' }), true, text), asChart(text), ...(all.length ? [] : none), all.length ? null : text.trim() ? notFound(text) : make('p', { cls: 'soft' }, 'You can search by change (N98S, c.293A>G, rs58982919), country, sign, author or PubMed number.'),
    all.length > 0 && short && make('p', { cls: 'soft' }, `These are the results for “${core(short)}”.`), all.length > 0 && out.includes('NEFL') && make('p', {}, EVERYONE), ...(all.length && !all.some(e => e.exact) ? (spot && !all.some(e => e.begins) ? [cleaned(text)] : notHere(cleaned(text))).map(nobodyWith).filter(Boolean) : []), all.length > 0 && none, all.length > 0 && odd.length > 0 && make('p', {}, `${quoted.length > 90 ? `Some of the words were left out of this search, such as “${odd[0].slice(0, 60)}”.` : `${quoted} ${odd.length > 1 ? 'were' : 'was'} left out of this search.`}${alone ? ` This is ${called(groups[0][1])} as a whole.` : ''}`),
    all.length > 0 && told.some(f => f.sign || f.jerks) && told.some(f => f.any && f.any.some(x => x.key === 'onset')) && make('p', {}, 'The age when it began is that of the disease, not of a single sign.'),
    these.length > 0 && make('p', {}, `${either ? '' : 'A list here cannot leave anyone out. '}Of the ${these.length} people ${theirs}, ${gone ? `${gone} ${gone === 1 ? 'has' : 'have'}` : 'none has'} ${out.map(called).join(' or ')}.${gone && gone < these.length ? ` The other ${these.length - gone} ${these.length - gone === 1 ? 'is' : 'are'} not listed with ${out.length > 1 ? 'either' : 'it'}.` : ''}`),
    ...[...kinds].flatMap(([kind, list]) => [make('h2', {}, `${{ Together: 'All of it together', Country: 'People by country', Person: 'People', 'Laboratory study': 'Laboratory studies', 'Patient group': 'Where patients were tested', Walking: 'How people walk', Beginning: 'When it began', 'Type of nerve disease': 'Types of nerve disease', 'Kind of gene change': 'Kinds of gene change', 'Part of the protein': 'Parts of the protein' }[kind] || kind + 's'} (${list.length})`), make('ul', {}, list.slice(0, 40).map(e => make('li', {}, link(goTo(e, text), e.label), `${e.label.includes(': ') ? ', ' : ': '}${e.detail}`))), list.length > 40 && make('p', { cls: 'soft' }, `and ${list.length - 40} more. A longer search word will narrow it down.`)]),
    all.length > 0 && !all.some(e => ['Sign', 'Change', 'Person'].includes(e.kind)) && standsIn(text)];
}

const CITE = () => `Beron J. CMT2E evidence: published people with NEFL changes (version ${D.version}) [data set]. Zenodo. ${D.year}. https://doi.org/${D.doi}`;
// Where the papers came from, and on what terms. The numbers come from sources.csv and not-included.csv.
function permission() {
  const all = Object.values(D.papers), used = all.filter(p => p.licence), open = used.filter(p => p.licence.startsWith('CC')).length, left = all.filter(p => p.closed === 'excluded on rights grounds').length;
  const point = (says, ...more) => make('li', {}, make('strong', {}, says), ' ', ...more);
  return [make('h2', { id: 'permission' }, 'Only what we are allowed to use'), make('p', {}, 'The terms of every paper here were checked. This is what we did, and what we did not do.'), make('ul', {},
    point('Every paper used allows it.', `Of the ${used.length} papers, ${open} have a Creative Commons license. The other ${used.length - open} have a notice in PubMed Central that allows text mining. The terms of each one are in `, link(`${D.repo}/blob/main/data/sources.csv`, 'the list of sources'), '.'),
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
    make('h2', { id: 'how-well' }, 'How often the reading was wrong'), make('p', {}, `The first two readings never gave two different numbers for the same thing. For ${many(D.read.examined, 'person', 'people')}, one of the two had left out the age when examined.`),
    make('p', {}, `For two later checks, mistakes had been hidden among the facts, to see how many a checker finds. In the first, ${D.read.sentences[0].toLocaleString('en')} sentences were compared with the papers. ${D.read.wrong} were wrong and have been corrected. None of those gave anyone a wrong gene change, sex, age, sign or test result, but ${D.read.silent} said that a paper does not give something about a person, such as the age when examined, although it does. This check found ${D.read.sentences[2]} of the ${D.read.sentences[1]} hidden mistakes. In the second, on ${D.read.values[0].toLocaleString('en')} values in the main table, none was wrong. It found ${D.read.values[2]} of ${D.read.values[1]}.`),
    make('p', {}, `What the checks did find was missing results, wrong labels, and wrong details about groups of patients who were tested. ${cap(D.read.undone)} scores that a paper marks as not done had been stored as scores, and ${D.read.further} values about people said more than their papers do, such as “dominant” where that was said only of the gene. All of it is corrected, and `, link(`${D.repo}/blob/main/accuracy/README.md`, 'listed on GitHub'), `. AI made these checks too, so a mistake that all of its models make would go unseen. ${D.human.says}`),
    make('p', {}, `On 1 January 2027, every record was compared with its paper once more, by AI as well. Again no gene change, sex, age, score or nerve result had been copied wrongly. But ${D.read.again} other things did not match, such as three patients who were counted twice because two papers have them. All of them are corrected. `, link(`${D.repo}/blob/main/METHODS.md#11-a-re-reading-of-every-record`, 'What they were'), '.'),
    make('p', {}, `New papers are looked for about once a month. The last search was on ${D.searched}.`),
    make('h2', {}, 'What to be careful about'), make('ul', {}, make('li', {}, make('strong', {}, `${D.human.who} checked ${D.human.facts} facts so far, and ${D.human.whole ? many(D.human.whole, 'whole record') : 'no whole records yet'}.`), D.human.lay && ` ${D.human.lay}`, ' Scripts check that every quote stands in its paper, but that does not show that a value was read correctly. Open the paper before you rely on one.'), make('li', {}, `It is only part of what has been published. A 2017 review counted ${D.review.people} people up to July 2016. Only ${D.review.here} of the people here come from papers of those years or from that review, because most of the older papers are not open for reuse. `, link('#/papers', 'They are listed'), '.'), make('li', {}, 'Papers pick unusual patients, and relatives are related cases. The numbers here are not rates.'), make('li', {}, 'A dash means that the paper does not say. It never means no.'), make('li', {}, 'This is not medical advice, and it does not say whether a change causes disease.'), make('li', {}, 'More in ', link(`${D.repo}/blob/main/LIMITATIONS.md`, 'LIMITATIONS.md'), '.')),
    make('h2', { id: 'counting' }, 'How people are counted'), make('p', {}, 'The number depends on the rule:'), grid([['Counted', r => cap(r[0])], ['Number', r => r[1], { n: true }]], D.counting, { bare: true }),
    make('p', {}, `So ${D.counting.at(-1)[1]} to ${COUNTED.length} shows what the rule does to the count. It is not a margin of error, and the true number can lie outside it, because a repeat that the papers give no sign of would not have been noticed. The Remark column in a list of people says whom someone may repeat.`),
    make('p', {}, `${D.tally['with signs']} of the ${COUNTED.length} people have signs of the disease, ${D.tally['without signs']} carry a change without signs, and for ${D.tally['health not known']} the paper does not know.`),
    make('p', {}, `The list of laboratory work has ${D.tally['laboratory entries']} entries from ${D.tally['laboratory papers']} papers: one for each change and each kind of model that a paper studied.`),
    make('h2', { id: 'close-to-you' }, 'If you or someone close to you has CMT2E'), make('p', {}, 'The people here are the ones whom doctors chose to write about, and those are often the unusual or the more severe ones. They do not show how the disease will go for you or your family. Questions about your own results belong with your doctor or a genetic counsellor.'),
    make('h2', { id: 'download' }, 'Download it'), downloads(' '), make('p', {}, 'Every column is explained in ', link(`${D.repo}/blob/main/SCHEMA.md`, 'SCHEMA.md'), '. The changes before each version are in ', link(`${D.repo}/blob/main/CHANGELOG.md`, 'CHANGELOG.md'), '.'),
    make('h2', { id: 'cite' }, 'How to cite it'), make('blockquote', {}, CITE()), copyButton('Copy the citation', CITE), make('p', {}, 'This DOI always leads to the newest release, so please keep the version number in the citation. ', link(`https://doi.org/${D.doi}`, 'Zenodo'), ' also gives each release a DOI of its own, listed there under Versions, which always leads to the same files. This page can be newer than the last release. What the files were at any version is in ', link(`${D.repo}/commits/main/CITATION.cff`, 'the history on GitHub'), '.'), make('p', {}, 'Please cite the papers too. They did the work with patients.'),
    make('h2', {}, 'Help to make it better'), make('p', {}, 'You can report a mistake, suggest a paper, ask for a feature, or check some of it against the papers. ', link('#/contribute', 'All the ways to contribute'), '.'),
    make('h2', { id: 'visits' }, 'How visits are counted'), make('p', {}, 'This page counts visits, to learn what is useful here. It keeps the parts of the page that are opened, the time, the site you came from and the labels that its link may carry, your time zone, the kind of device, and how long the page was open. It also keeps that a search was made, that text was copied, and clicks on the video, downloads, email and links. There are no cookies. The counter does not store your name, your internet address, the words you search for or what you copy. Which gene change was opened is kept only as a total for each day, apart from the visits.'),
    make('p', {}, 'The counts are on the website of Josh Beron, who built this. No outside counting service is used. A browser that asks not to be tracked is not counted. ', link('?count=off#/about?at=visits', 'Do not count this browser'), '.'),
    make('h2', {}, 'Reuse'), make('p', {}, 'The dataset is free to use, share and change under ', link('https://creativecommons.org/licenses/by/4.0/', 'CC BY 4.0'), ', with credit. The short quotes belong to their papers. The typeface is Atkinson Hyperlegible Next, made by the Braille Institute, under the SIL Open Font License.')];
}

/* An email that is begun already. Mail programs want line breaks as RFC 6068 has them, and some cut off a long address. */
const letter = (subject, lines) => `${MAIL}?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(lines.join('\r\n'))}`;
const tellAbout = what => `#/contribute?about=${encodeURIComponent(what)}`, copyAddress = () => copyButton('Copy the email address', () => MAIL.slice(7));
const ANY = 'a-mistake';
/* What someone comes to report: something about a person or a gene change, a mistake anywhere, or the answers they gave when they checked. */
function reporting(what) {
  if (what === 'my-answers') {
    const all = everyAnswer(), wrong = isWrong(all), some = roomFor(wrong, 1500);
    if (!all.length) return [make('h1', {}, 'Send your answers'), make('p', { cls: 'lead' }, 'This browser holds no answers. ', link('#/check', 'Check some of the data'), ' first, or open this page in the browser where you did.')];
    return [make('h1', {}, 'Send your answers'), make('p', { cls: 'lead' }, `You have checked ${many(all.length, 'fact')}: ${inNumbers(all)}. They are in this browser only, until you send them.`),
      make('ol', { cls: 'steps' }, make('li', {}, 'Copy your answers.'), make('li', {}, `Write the email. ${!wrong.length ? 'It is begun already.' : some.length === wrong.length ? 'What you found wrong or could not tell is in it already.' : !some.length ? 'What you found wrong or could not tell is too long for it, and comes with your answers.' : `${some.length} of the ${wrong.length} facts that you found wrong or could not tell ${some.length === 1 ? 'is' : 'are'} in it already. The rest comes with your answers.`}`), make('li', {}, 'Paste your answers into it, and send it.')),
      make('div', { cls: 'actions' }, copyButton('Copy my answers', allAsText), make('a', { cls: 'button main', href: letter(`CMT2E evidence: I checked ${many(all.length, 'fact')}`, [`CMT2E evidence ${D.version}. ${inNumbers(all)}.`, '', ...(wrong.length ? [...some, wrong.length > some.length ? `- and ${wrong.length - some.length} more, in the answers below` : '', ''] : []), 'All my answers, pasted here:', '', '']) }, 'Write the email'), copyAddress())];
  }
  const p = PERSON(what), c = D.changes[what]; if (!p && !c && what !== ANY) return null;
  const words = p ? `${D.changes[p.change] ? p.change : 'a person'} in ${paper(p.paper).name}, record ${p.id}` : c && `the gene change ${c.name}`, short = p ? `${p.id} (${p.change}, ${paper(p.paper).name})` : c ? c.name : '', to = short && at(p ? 'person' : 'change', p ? p.id : c.name);
  const text = [`About: ${short || '(which person, gene change or paper?)'}`, ...(to ? [D.site + to] : ['', '']), '', 'What the page says:', '', '', 'What the paper says, and where (page or table):', '', '', 'Are you an author of the paper? (only if you like to say)', '', ''];
  return [make('h1', {}, 'Report a mistake'), make('p', { cls: 'lead' }, to && ['About ', link(to, words), '. '], 'What does our page say, what does the paper say, and where does it say so? One wrong value is worth reporting.'),
    make('div', { cls: 'actions' }, make('a', { cls: 'button main', href: letter(`Possible mistake${short && ': ' + short}`, text) }, 'Write an email'),
      make('a', { cls: 'button', href: `${D.repo}/issues/new?template=mistake.yml${short && `&title=${encodeURIComponent(`Possible mistake in ${p ? p.id : c.name}`)}&record=${encodeURIComponent(short)}`}`, target: '_blank', rel: 'noopener' }, 'Fill in the form on GitHub'), copyAddress(), copyButton('Copy the text of the email', () => text.join('\n'))),
    make('p', {}, make('strong', {}, 'Is the paper itself wrong?'), ' If you wrote it, or know the case, say only which value is wrong. We can then say so beside the value, and change it once a correction is published. Please leave out what is not published.'),
    make('p', { cls: 'soft small' }, `The email opens in your mail program${short && ', with the record named in it'}. You need no account, and it is not public. If nothing opens, copy the address and the text. The form on GitHub is public, and you need a free account there.`)];
}

/* Every way to help, in one place. */
function contributePage(_, asked) {
  const about = reporting(asked.get('about')), form = name => `${D.repo}/issues/new?template=${name}.yml`, ways = [
    [tellAbout(ANY), 'Report a mistake', 'By email or on GitHub. One wrong value is worth reporting. The page of each person and of each gene change has a link for this too, which fills in what it is about.'],
    [form('missing-paper'), 'Suggest a paper', ['Opens a form on GitHub. Papers about people with an NEFL change and laboratory studies both count. Please look at ', link('#/papers', 'the list'), ' first. It also has the ones that could not be used.']],
    [form('feature'), 'Request a feature', 'Opens a form on GitHub. It can be a chart, a column, a file format, or a question that you could not answer here. It helps most to know what you are trying to do.'],
    ['new-patient.xlsx', 'Get the form for a new patient', 'If you are writing up someone with an NEFL change, this Excel form asks for the facts that papers often leave out. Put it in the supplement of your paper, and suggest the paper here once it is out.'],
    ['#/check', 'Check some of it', `The quick check shows one fact at a time beside the words of the paper. You need no medical knowledge. `],
    [reviewAt(), 'Check person by person', 'For someone who knows CMT: one person per screen, every line of our main table beside the words of the paper. Start with the people who have N98S, or with a paper that you know well.'],
    [MAIL, 'Write an email', ['To Josh Beron, who built this. You need no GitHub account, and what you write is not public. The address is ', make('span', { cls: 'whole' }, MAIL.slice(7))]]];
  return [...(about || [make('h1', {}, 'Contribute'), make('p', { cls: 'lead' }, 'Corrections, missing papers and ideas are all welcome. You do not have to be a researcher.')]),
    make('p', { cls: 'note' }, make('strong', {}, 'Only published cases go in.'), ' Please never send details about a patient that are not already published, on GitHub or by email. That includes your own and those of a relative. ', make('strong', {}, 'What you post on GitHub is public'), ', and you need a free account for it.'),
    about && make('h2', {}, 'Other ways to contribute'), make('ul', { cls: 'doors' }, ways.map(([to, name, words]) => make('li', {}, make('a', to.startsWith('https') ? { href: to, target: '_blank', rel: 'noopener' } : to.endsWith('.xlsx') ? { href: to, download: 'cmt2e-new-patient.xlsx' } : { href: to }, name), make('span', {}, words)))),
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
  if (route === 'changes') part.querySelector('h1').after(make('p', {}, link('#/compare', 'Compare two to four changes side by side')));
  if (asked.get('find')) part.querySelector('h1').after(make('p', { cls: 'note' }, `Only rows with “${asked.get('find')}” are shown. `, link('#/' + route, 'Show everything')));
  return [part];
}

/* A long page starts with a list of its parts. */
function contents(path) {
  const heads = [...main.querySelectorAll('h2')].filter(h => !h.closest('.short, .versus, .why-built, .match, .live'));
  for (const h of heads) if (!h.id) h.id = h.textContent.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
  if (heads.length < 3 || main.scrollHeight < innerHeight * 3) return;
  const go = h => e => { e.preventDefault(); h.scrollIntoView(); h.tabIndex = -1; h.focus({ preventScroll: true }); };
  const list = make('nav', { cls: 'contents', 'aria-label': 'On this page' }, make('details', { open: !narrow() }, make('summary', {}, 'On this page'), make('ul', {}, heads.map(h => make('li', {}, make('a', { href: `#${path}?at=${h.id}`, on: { click: go(h) } }, h.textContent))))));
  let first = main.querySelector('h1').parentElement.closest('.name') ? heads[0] : main.querySelector('h1 ~ p')?.nextElementSibling; while (first?.tagName === 'P') first = first.nextElementSibling;   // after the opening lines
  const live = main.querySelector('.live'); live ? live.after(list) : (first || heads[0]).before(list);
}

/* A table that is a list on a phone has no dashes. Each of its rows ends with what is not given, and the sentence on the dash says so there. */
function dashesMeant(part) {
  if (!part.querySelector('table.stack')) return; const all = document.createTreeWalker(part, NodeFilter.SHOW_TEXT), found = []; while (all.nextNode()) if (/\bA dash (means|stands)\b/.test(all.currentNode.data)) found.push(all.currentNode);
  for (const node of found) { const i = node.data.search(/\bA dash (means|stands)\b/); node.replaceWith(node.data.slice(0, i), make('span', { cls: 'on-wide' }, 'A dash'), make('span', { cls: 'on-narrow' }, 'A dash or “not given”'), node.data.slice(i + 6)); }
}
/* On a narrow screen a table can run off the side without showing it. Tables with the same columns look the same there, also where only some of them hold sentences. */
function sideways(part) {
  const columns = t => [...t.tHead?.rows[0]?.cells || []].map(titled).join('|'), lists = new Set([...part.querySelectorAll('table.stack')].map(columns));
  for (const t of part.querySelectorAll('table:not(.stack)')) if (lists.has(columns(t))) stacked(t, true);
  dashesMeant(part);
  for (const box of part.querySelectorAll('.scroll')) if (box.scrollWidth > box.clientWidth + 1 && !box.querySelector('a, button')) { box.tabIndex = 0; box.setAttribute('role', 'group'); box.setAttribute('aria-label', `${box.querySelector('table') ? 'Table' : 'Drawing'}, scrolls sideways`); }
  for (const box of part.querySelectorAll('.scroll')) if (narrow() && box.scrollWidth > box.clientWidth + 8 && !box.previousElementSibling?.matches('.hint')) box.before(make('p', { cls: 'hint' }, 'Swipe sideways to see the rest'));
}

// ------------------------------------------------------------------ the pages that answer a question
/*ANSWERS*/
/*CHART*/
// ------------------------------------------------------------------ exploring the people
/*EXPLORE*/
// ------------------------------------------------------------------ checking it against the papers
/*CHECK*/
// ------------------------------------------------------------------ moving between pages
/* The menu: five parts, each with its pages and what is on them. The chart maker has a button of its own beside it. */
const MENU = [
  ['Answers', [
    ['answers', 'All answers', 'Each question with its answer in short'],
    ['over-time', 'Which results are worse after more years', 'Scores, strength and nerve tests'],
    ['help-walking', 'When people start to need help walking', 'A cane, a walker or a wheelchair'],
    ['how-many', 'How many people may have CMT2E', 'In the world, and in single countries'],
    ['tried', 'What has been tried as a treatment', 'In cells and in mice, and whether it helped'],
    ['one-copy', 'When one copy of the gene is cut short', 'Nonsense, frameshift and splice-site changes']]],
  ['Gene changes', [
    ['changes', 'Every change on record', `${CHANGES.flatMap(c => c.dna).length} changes, with their people and papers`],
    ['phenotypes', 'What each change looks like', 'Age when it began, nerve tests and other signs'],
    ['compare', 'Compare changes', 'Two to four of them side by side'],
    ['curators', 'For classifying variants', 'Families, predictions and ClinVar']]],
  ['People', [
    ['explore', 'Explore the people', 'Sort them, narrow them down and compare them'],
    ['people', 'All people here', `${COUNTED.length}, to filter by change, sign or country`],
    ['trees', 'Family trees', `${Object.keys(D.trees).length} trees from the papers, drawn in one style`],
    ['groups', 'Where people were tested', 'How often an NEFL change is found, by country']]],
  ['Plan a study', [
    ['baseline', 'Is there a baseline for a trial?', 'For each measure, who has a published value'],
    ['fit', 'How many people would fit a study?', 'By gene change, measure, age and walking'],
    ['measures', 'What has been measured', 'Scores, walking, strength, blood and biopsies'],
    ['gaps', 'What is still missing', 'Open questions, and a form for new patients']]],
  ['Papers', [
    ['papers', 'All papers', 'Those used here, and those that could not be'],
    ['names', 'Names of the disease', 'Why a search for CMT2E misses most people'],
    ['models', 'Laboratory studies', 'Mice, patient cells and the altered protein']]],
  ['About', [
    ['about', 'About this page', 'Why and how it was made'],
    ['about?at=download', 'Download and cite', 'Excel, CSV, Zotero, EndNote and Phenopackets'],
    ['check', 'Check some yourself', 'One fact at a time, beside the paper’s words'],
    ['contribute', 'Contribute', 'Report a mistake or suggest a paper']]]];
const VIEWS = { '': home, change: changePage, compare: comparePage, person: personPage, people: peoplePage, search: searchPage, about: aboutPage, contribute: contributePage, check: checkPage, explore: explorer.page, fit: fit.page };
/* Each page opened gets a number, kept in the browser's history, so that going back returns to the same place on it. */
const places = new Map(), keysAt = new Map(); let current = null, back = false, count = Date.now();
/* The address follows what someone chooses on a page. step: the Back button undoes the choice. Who goes through a closed list with the arrow keys makes one step of it. Safari allows a hundred changes in ten seconds and then throws: the page goes on, and the next change writes it. */
let stepped = { list: null, when: 0 };
function addressIs(to, step = false) {
  const at = document.activeElement, list = at?.tagName === 'SELECT' ? at.dataset.at || at.dataset.choice || at.getAttribute('aria-label') : null, when = performance.now(), on = step && list !== null && stepped.list === list && when - stepped.when < 1500;
  if (step) stepped = { list, when }; if (on) step = false; if (step) { places.set(current, scrollY); current = ++count; }
  try { step ? history.pushState(current, '', to) : history.replaceState(to === undefined ? current : history.state, '', to); } catch { /* too many at once */ }
}

/* On paper, the address of this page, with the filters that are set. */
const whereFrom = () => { const foot = document.getElementById('foot'), line = foot.querySelector('.on-paper') || foot.appendChild(make('p', { cls: 'on-paper' })); line.textContent = `This page: ${D.site.replace('https://', '')}${location.hash}`; };
addEventListener('beforeprint', () => { whereFrom(); papersOnPaper(); });
function render() {
  const [path, query = ''] = location.hash.replace(/^#/, '').split('?'), [, name = '', ...rest] = path.split('/');
  if (name === 'change' && !rest.join('')) { location.replace('#/changes'); return; }
  let id = rest.join('/'); try { id = decodeURIComponent(id); } catch { /* a stray % in the address: use it as it is */ }
  if (current !== null) { places.set(current, scrollY); keysAt.set(current, touched < 0 ? stood || keysNow() : null); }
  current = history.state ?? ++count; PLACE = null;
  const known = VIEWS[name] || (document.getElementById('view-' + name) ? (_, asked) => summary(name, asked) : () => [make('h1', {}, 'That page does not exist'), make('p', {}, link('#/', 'Go to the front page'), '.')]);
  main.replaceChildren(...known(id, new URLSearchParams(query)).flat(9).filter(Boolean));
  if (!['', 'about', 'compare', 'check', 'person', 'search', 'people', 'explore', 'fit'].includes(name)) contents(path);
  sideways(main);
  const heading = main.querySelector('h1'); heading.tabIndex = -1;
  document.body.classList.toggle('home', name === '');
  const title = main.firstElementChild.dataset?.title || heading.textContent;
  document.title = name === '' ? 'CMT2E evidence: published people with NEFL changes' : `${title} | CMT2E evidence`;
  for (const a of document.querySelectorAll('#nav a, .make')) a.getAttribute('href') === '#/' + ({ change: 'changes', person: 'people' }[name] || name) ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current');
  for (const part of menuParts) part.classList.toggle('here', !!part.querySelector('[aria-current]'));
  letGo(); unfolded(false); whereFrom();
  const part = !back && partNamed(), next = !back && new URLSearchParams(query).has('quick') && places.size > 0 && narrow(), spot = back ? places.get(current) || 0 : 0, keys = back && keysAt.get(current); back = false; // on a phone the next question starts below the menu
  addressIs();
  const here = current, land = () => here === current && showFrom(part || next && main, spot); setTimeout(land); if (spot) setTimeout(land, 60); // on the way back the browser moves the page too, and the two can add up
  return keys && keysTo(keys) ? null : part || heading;
}
/* The part of a page that its address names, a view that starts at a part or at a height, and the keyboard's place on the page. */
const partNamed = () => document.getElementById(new URLSearchParams(location.hash.split('?')[1]).get('at') || ' ');
const showFrom = (part, height = 0) => part ? part.scrollIntoView({ behavior: 'instant' }) : scrollTo({ top: height, behavior: 'instant' });
const goOnFrom = part => { part.tabIndex = -1; part.focus({ preventScroll: true }); };
/* Where someone is on a page: the last heading above, and how far on towards the next one. With that the place is found again when the page is built anew for another width. */
let PLACE = null;
const headsNow = () => [...main.querySelectorAll('h1, h2, h3, figcaption')].filter(h => h.getClientRects().length && !h.closest('details:not([open]) > :not(summary)')).map(h => ({ words: h.textContent, top: h.getBoundingClientRect().top + scrollY })).sort((a, b) => a.top - b.top);
const stretch = (all, from) => (all.find(h => h.top > from.top + 1)?.top ?? document.documentElement.scrollHeight) - from.top;
const placeNow = () => { const all = headsNow(), line = scrollY + 80, above = all.filter(h => h.top <= line); return above.length ? { above: above.map(h => h.words), part: (line - above.at(-1).top) / stretch(all, above.at(-1)) } : null; };
const goToPlace = ({ above, part }) => {
  const all = headsNow(); for (let i = above.length - 1; i >= 0; i--) { const same = all.filter(h => h.words === above[i]), at = same[above.slice(0, i).filter(words => words === above[i]).length] || same.at(-1); if (at) { showFrom(null, at.top + (i === above.length - 1 ? part * stretch(all, at) : 0) - 80); return; } }
};

/* A part of the menu opens on a click, a tap or the Enter key, one at a time. A choice, another click, a click beside it, Escape and a change of page close it. On a narrow screen the parts
   stand under one button, and the part with the page that is shown is open already. */
const navBar = document.querySelector('.top nav'), menuButton = document.getElementById('menu'), wideTop = matchMedia('(min-width: 73.75em)');
const menuParts = MENU.map(([name, pages]) => make('details', {}, make('summary', {}, name), make('ul', {}, pages.map(([to, title, words]) => make('li', {}, make('a', { href: '#/' + to }, title, make('span', {}, words)))))));
const unfolded = open => { menuButton.setAttribute('aria-expanded', String(open)); for (const part of menuParts) part.open = open && part.classList.contains('here'); };
document.getElementById('nav').append(...menuParts.map(part => make('li', {}, part)));
for (const part of menuParts) {
  part.addEventListener('toggle', () => {
    if (!part.open) return; for (const other of menuParts) if (other !== part) other.open = false;
    if (part.getBoundingClientRect().top < 0) part.scrollIntoView({ behavior: 'instant' }); // the part above it has just closed
    const list = part.lastChild; list.style.left = ''; const out = list.getBoundingClientRect().right + 8 - document.documentElement.clientWidth; if (wideTop.matches && out > 0) list.style.left = `${-out}px`; // large letters push the last parts to the edge of the window
  });
  part.addEventListener('focusout', e => { if (wideTop.matches && e.relatedTarget && !part.contains(e.relatedTarget)) part.open = false; });
}
menuButton.addEventListener('click', () => unfolded(menuButton.getAttribute('aria-expanded') !== 'true')); wideTop.addEventListener('change', () => unfolded(false));
document.addEventListener('click', e => { if (!navBar.contains(e.target) || e.target.closest('#nav a')) unfolded(false); });
document.addEventListener('keydown', e => {
  if (e.key !== 'Escape') return; const part = menuParts.find(part => part.open); if (part) { part.open = false; part.firstChild.focus(); } else if (menuButton.getAttribute('aria-expanded') === 'true') { unfolded(false); menuButton.focus(); }
});
finder(document.getElementById('top-find'), false);
document.getElementById('foot').append(make('p', {}, `Version ${D.version}. Free to use under CC BY 4.0, `, link('#/about?at=cite', 'with credit'), '. ', link(D.repo, 'Files and method on GitHub'), '. ', link('change/', 'A plain page for each change'), ', to print or send. Not medical advice.'),
  make('p', {}, link('#/contribute', 'Contribute'), ': report a mistake, suggest a paper or ask for a feature. ', link('#/about?at=why', 'Why I built this')));
document.getElementById('skip').addEventListener('click', () => { main.scrollIntoView(); main.querySelector('h1').focus({ preventScroll: true }); });

addEventListener('popstate', e => { back = e.state !== null; });   // a page just opened by a link has no number yet
addEventListener('hashchange', () => { const part = render(); if (part) goOnFrom(part); });
/* A link to the page that is shown already leads back to its top, or to the part that it names. */
document.addEventListener('click', e => {
  const a = e.target.closest('a[href^="#/"]'); if (!a || a.getAttribute('href') !== location.hash || e.defaultPrevented || e.ctrlKey || e.metaKey || e.shiftKey) return;
  const part = partNamed(); showFrom(part); goOnFrom(part || main.querySelector('h1'));
});
document.addEventListener('click', e => {
  const mark = e.target.closest('[data-go]'); if (!mark || e.target.closest('a') || getSelection().toString()) return;
  location.hash = target(mark.dataset.go);
});
document.addEventListener('keydown', e => { if (e.key === 'Escape') tip.hidden = true; if (e.key === 'Enter' && e.target.matches?.('text[data-go]')) location.hash = target(e.target.dataset.go); });
const showTip = (words, box) => {
  tip.textContent = words; tip.hidden = false; const w = tip.offsetWidth, h = tip.offsetHeight;
  tip.style.left = `${Math.max(8, Math.min(innerWidth - w - 8, box.left + box.width / 2 - w / 2))}px`;
  tip.style.top = `${box.top - h - 8 > 4 ? box.top - h - 8 : box.bottom + 8}px`;
};
const hover = e => { const mark = e.target.closest?.('[data-tip]'); mark ? showTip(mark.dataset.tip, mark.getBoundingClientRect()) : tip.hidden = true; };
document.addEventListener('pointerover', e => { if (!e.isTrusted || !onKeys()) hover(e); });

/* Charts without a mouse. A chart whose marks say something is one stop for the keyboard: the arrow keys go to the next mark on that side, and Enter opens the page that belongs to it. What the mouse would show there is shown, and read out.
   Only a chart that the keyboard has come to takes the keys. After a click or a tap on a chart they move the page, as ever. */
const MARKS = '[data-tip]:not([tabindex]), i[data-p]', HOW = 'The arrow keys move through this chart. Enter opens what has a page of its own.';
let steered = null, walked = null, stood = null;   // the chart that has the keys, the mark that they are at, and where both are on the page
let hushed = false, touched = -1e9, strayed = 0;   // whether Escape was pressed or the mouse has taken over, when a finger or a button of the mouse last went down or up, until the next key, and how far the mouse has moved since the last key
const onKeys = () => steered && !hushed && document.activeElement === steered ? steered : null;   // while the keys are on a chart, a mouse that lies still says nothing when the page moves under it
document.body.append(make('p', { id: 'how-to-walk', hidden: true }, HOW));
function walkways() {
  for (const box of main.querySelectorAll('svg:not([data-walk]), .sorted:not([data-walk]), .kins:not([data-walk])')) {
    if (box.closest('a, button') || !box.querySelector(MARKS)) continue; const wide = box.closest('.scroll[tabindex]'); if (wide) for (const a of ['tabindex', 'role', 'aria-label']) wide.removeAttribute(a);   // the marks move a wide chart sideways
    box.dataset.walk = ''; box.setAttribute('tabindex', '0'); box.setAttribute('aria-describedby', 'how-to-walk');
    if (box.getAttribute('role') === 'img') { box.setAttribute('role', 'application'); box.setAttribute('aria-roledescription', 'chart'); for (const words of box.querySelectorAll('text:not([tabindex])')) words.setAttribute('aria-hidden', 'true'); }
  }
  if (steered && !steered.isConnected) { const was = stood; letGo(); if (document.activeElement === document.body) keysTo(was); }   // drawn anew, as when the window gets wider
}
/* The marks of a chart: its rows, the columns in each row, and the marks in each column from the top down. Dots stacked on each other are in one row, and bars only when they stand side by side. A mark that is drawn in two parts counts once. */
function rowsIn(box) {
  const once = new Map(), rows = [];
  for (const el of box.querySelectorAll(MARKS)) {
    const r = el.getBoundingClientRect(), y = r.top + r.height / 2, h = Math.max(r.height, 6); if (!r.width && !r.height) continue;
    once.set(el.dataset.p ? el : `${el.dataset.go} ${el.dataset.tip} ${Math.round(y)}`, { el, x: r.left + r.width / 2, w: r.width, y, h, dot: el.tagName === 'circle' || el.tagName === 'I', top: y - h / 2, end: y + h / 2 });
  }
  for (const m of [...once.values()].sort((a, b) => a.y - b.y)) {
    const row = rows.at(-1), beside = row && (m.dot && row.dot ? m.y - row.y < 1.5 * m.h : Math.min(m.end, row.end) - Math.max(m.top, row.top) > Math.min(m.h, row.end - row.top) / 2);
    if (beside) { row.marks.push(m); row.y = m.y; row.top = Math.min(row.top, m.top); row.end = Math.max(row.end, m.end); } else rows.push({ marks: [m], dot: m.dot, y: m.y, top: m.top, end: m.end });
  }
  return rows.map(row => { const columns = []; for (const m of row.marks.sort((a, b) => a.x - b.x)) { const last = columns.at(-1); last && m.x - last[0].x < Math.min(m.w, last[0].w) / 2 ? last.push(m) : columns.push([m]); } return columns.map(c => c.sort((a, b) => a.y - b.y)); });
}
/* The mark to go to from here with this key, or nothing at the end. rows: as rowsIn() gives them. */
function stepIn(rows, from, key) {
  const at = rows.findIndex(row => row.flat().some(m => m.el === from)), down = key === 'ArrowDown' ? 1 : -1; if (at < 0) return rows[0]?.at(key === 'End' ? -1 : 0).at(-1).el;
  const row = rows[at], n = row.findIndex(c => c.some(m => m.el === from)), k = row[n].findIndex(m => m.el === from), here = row[n][k], near = (some, axis) => some?.reduce((best, m) => Math.abs(m[axis] - here[axis]) < Math.abs(best[axis] - here[axis]) ? m : best);
  const side = { ArrowLeft: n - 1, ArrowRight: n + 1, Home: 0, End: row.length - 1 }[key]; if (side !== undefined) return near(row[side], 'y')?.el;
  return (row[n][k + down] || near(rows[at + down]?.map(c => c.at(down > 0 ? 0 : -1)), 'x'))?.el;
}
/* The words that belong to where the keys are: what the mark says, or at the top of a chart how to go through it. */
function keyWords() {
  if (onKeys() && walked?.isConnected) { showTip(walked.dataset.tip, walked.getBoundingClientRect()); return; }
  const r = onKeys()?.getBoundingClientRect(); r && r.bottom > 80 && r.top < innerHeight - 40 ? showTip(HOW, { left: r.left, width: r.width, top: Math.max(r.top, 70), bottom: r.top }) : tip.hidden = true;
}
/* Takes the light and the words off the mark. The keys go on from there. */
function rest() { walked?.classList.remove('walked'); tip.hidden = true; walked?.closest('[data-walk]')?.dispatchEvent(new PointerEvent('pointerover', { bubbles: true })); }
function letGo() { if (!steered) return; rest(); steered.dataset.walk = ''; steered = walked = stood = null; hushed = false; }
function walkTo(to) {
  rest(); walked = to; hushed = false; stood = keysNow(); to.classList.add('walked'); to.scrollIntoView({ block: 'nearest', inline: 'nearest', behavior: 'instant' });
  const r = to.getBoundingClientRect(), more = Math.min(0, r.top - 90) + Math.max(0, r.bottom + 60 - innerHeight); if (more) scrollBy({ top: more, behavior: 'instant' });   // with room for the words
  to.dispatchEvent(new PointerEvent('pointerover', { bubbles: true })); say(tip.textContent);
}
/* Where the keyboard is on the page: which of the things that it can reach, and which mark of a chart. With that it finds its place again on the way back to a page, and when a chart is drawn anew. */
const stops = () => [...main.querySelectorAll('a[href], button, summary, select, input, textarea, [tabindex="0"]')], nameOfStop = el => (el.getAttribute('href') || el.getAttribute('aria-label') || el.textContent).slice(0, 90), leadOf = mark => mark.dataset.p ?? mark.dataset.go;
const keysNow = () => { const el = document.activeElement, n = stops().indexOf(el); return n < 0 ? null : { n, name: nameOfStop(el), ...(el === steered && walked ? { mark: [...steered.querySelectorAll(MARKS)].indexOf(walked), lead: leadOf(walked) } : {}) }; };
function keysTo(was) {
  walkways(); const el = was && stops()[was.n]; if (!el || nameOfStop(el) !== was.name) return false; touched = -1e9; el.focus({ preventScroll: true }); if (document.activeElement !== el) return false;
  if (el === steered && was.mark >= 0) { const marks = [...steered.querySelectorAll(MARKS)], same = m => m && leadOf(m) === was.lead, to = same(marks[was.mark]) ? marks[was.mark] : marks.find(same); if (to) walkTo(to); } return true;
}
document.addEventListener('keydown', () => { touched = -1e9; }, true);
document.addEventListener('pointerdown', e => { touched = performance.now(); if (steered) { letGo(); hover(e); } }, true);
document.addEventListener('pointerup', () => { touched = performance.now(); }, true);
document.addEventListener('keydown', e => {
  if (e.key === 'Escape' && onKeys()) { rest(); hushed = true; } if (!steered || e.target !== steered || e.altKey || e.ctrlKey || e.metaKey || e.shiftKey) return; strayed = 0;
  if (e.key === 'Enter' && walked && !hushed) { getSelection().removeAllRanges(); walked.dispatchEvent(new MouseEvent('click', { bubbles: true })); return; }   // a click does nothing while words are marked
  if (!/^(Arrow(Left|Right|Up|Down)|Home|End)$/.test(e.key)) return; const to = stepIn(rowsIn(steered), walked, e.key); if (!to) return;   // at the end the key moves the page, as ever
  e.preventDefault(); if (to !== walked || hushed) walkTo(to);
});
document.addEventListener('focusin', e => {
  const box = e.target; if (box.dataset?.walk === undefined || performance.now() - touched < 700) return;   // a click or a tap
  if (steered !== box) { letGo(); steered = box; stood = keysNow(); } box.dataset.walk = 'on'; hushed = false; keyWords();
});
document.addEventListener('focusout', e => { if (e.target === steered) setTimeout(() => { if (steered?.isConnected && document.activeElement !== steered) letGo(); }); });   // another window and back: the place is kept
document.addEventListener('pointermove', e => { if (!onKeys() || (strayed += Math.hypot(e.movementX, e.movementY)) < 12) return; rest(); hushed = true; hover(e); });   // the mouse takes over, and not when the table was only bumped
addEventListener('scroll', keyWords, { capture: true, passive: true });   // of the page, or of a wide chart
new MutationObserver(walkways).observe(main, { childList: true, subtree: true });

let stopped; addEventListener('scroll', () => { clearTimeout(stopped); stopped = setTimeout(() => { PLACE = placeNow(); }, 150); }, { passive: true });
matchMedia(NARROW).addEventListener('change', () => {   // a phone turned sideways gets the wide charts, at the same part of the page. Paper is narrow too, and there everything stays as it was on the screen
  if (matchMedia('print').matches || document.querySelector('.checklist')) return; clearTimeout(stopped);
  const place = PLACE, asked = () => main.querySelector('.asking textarea'), typed = asked()?.value, parts = () => { const n = new Map(); return [...main.querySelectorAll('details:not(.contents details)')].map(d => { const words = d.querySelector('summary')?.firstChild?.textContent; n.set(words, (n.get(words) || 0) + 1); return [`${words} ${n.get(words)}`, d]; }); }, open = parts().filter(([, d]) => d.open).map(([name]) => name);
  render(); for (const [name, d] of parts()) if (open.includes(name)) d.open = true; const box = asked(); if (box && typed !== undefined) { box.value = typed; box.dispatchEvent(new Event('input')); }   // with the words that somebody typed, and the lists that were open
  if (place) for (const wait of [0, 60]) setTimeout(() => goToPlace(place), wait);
});
render();
