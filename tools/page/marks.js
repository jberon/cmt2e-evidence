/* What both pages with a checking list share: the answers and how this browser keeps them, and one line of a list with its three answers. */

const WHY_FIRST = { N98S: 'N98S comes first because it began by age two in everyone whose paper gives an age, and more laboratory papers look at it than at any other change.' }; // check.py counts both
const NOT_ASKED = ['The list has what our main table holds on these people, with a few things left aside: the country, the closest standard name of the disease, whether a biopsy or a muscle scan was reported, foot deformities without a name, thin muscles, and which kinds of feeling are lost, apart from vibration.',
  'Other tables hold more: the strength of single muscles, other nerves and both sides, when braces or an operation came, biopsies, blood tests, and signs that have no column of their own. The page of each person on the site shows it.',
  'What follows from something else has no line of its own: the group that an age falls in, the years between the beginning and the exam, the part of the protein, the kind of gene change, and which nerve study was taken where there are several. The name of the change in the DNA, its class in ClinVar and who belongs to one family have none either.'];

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
const TYPED_IN = [['checked by', 'who'], ['left out', 'missing']], typedIn = (name, key) => (TYPED.all()[name] || {})[key] || '', typedOn = (...keys) => Object.keys(TYPED.all()).filter(name => keys.some(key => typedIn(name, key)));
const asTyped = words => words.replace(/^(?=[=+@-])/, "'");   // a spreadsheet would take a note such as =4 or -2 for a formula
const asRows = (list, names) => [['card', 'order', 'kind', 'fact', 'answer', 'note', 'version'], ...list.map(x => [x.card, x.order, x.kind, x.fact, x.value, asTyped(x.note), x.version]),
  ...names.flatMap(name => TYPED_IN.filter(([, key]) => typedIn(name, key)).map(([kind, key]) => [name, 'list', kind, '', '', asTyped(typedIn(name, key)), D.version]))];
const inCsv = rows => rows.map(r => r.map(v => `"${(v || '').replace(/"/g, '""')}"`).join(',')).join('\n');
const today = () => new Date(Date.now() - new Date().getTimezoneOffset() * 6e4).toISOString().slice(0, 10); // where the visitor is
const KEPT_HERE = () => keeps() ? 'Your answers are kept in this browser only, and nobody sees them until you send them. You can stop and go on later. Do that within a week, because Safari may delete them after seven days.' : 'This browser does not keep your answers. Copy or download them before you close the page.';
const tally = list => Object.fromEntries(Object.keys(ANSWERS).map(k => [k, list.filter(x => x.value === k).length]));

/* A box that grows with the words in it, and the same words for paper, where a box would cut them off. */
function wordBox(words, props, typed) {
  const box = make('textarea', { ...props, on: { input: () => { fit(); typed(box.value.trim()); } } }), copy = make('span', { cls: 'on-paper typed' });
  const fit = () => {
    copy.textContent = box.hidden ? '' : box.value.trim(); box.classList.toggle('filled', !!copy.textContent);
    if (!box.hidden && !CSS.supports('field-sizing', 'content')) { box.style.height = ''; box.style.height = `${box.scrollHeight + box.offsetHeight - box.clientHeight}px`; } // where the style sheet cannot do it
  };
  const put = (text, shown = true) => { box.hidden = !shown; if (shown && box !== document.activeElement && box.value.trim() !== text) box.value = text; fit(); };
  box.value = words; box.fit = fit; setTimeout(fit);
  return { put, parts: [box, copy] };
}
addEventListener('resize', () => document.querySelectorAll('textarea').forEach(box => box.fit?.()));

/* A range such as 35-40 or p.35–40 stays on one line. */
const unbroken = text => text.split(/(\S*\d[-–−]\d\S*)/).map((part, j) => j % 2 ? make('span', { cls: 'whole' }, part) : part);

const saidOf = l => (answers()[l.person] || {})[l.recorded] || [];
const REST = ', with the rest', markedWith = kind => kind && kind.endsWith(REST) ? REST : '', inOneGo = list => list.filter(x => x.value === 'right' && markedWith(x.kind)).length;   // REST stands after the name of a line in the saved answers when it was called right with the button for all that was still open on a person, and not by itself
/* How long some lines take: ten seconds for a plain one, and twenty where we had to judge, because the reason has to be read too. */
const takes = lines => { const minutes = lines.reduce((n, l) => n + (l.why ? 20 : 10), 0) / 60; return minutes < 1.5 ? 'about a minute' : minutes < 55 ? `about ${minutes < 12 ? Math.round(minutes) : Math.round(minutes / 5) * 5} minutes` : `about ${Math.round(minutes / 30) / 2} hour${minutes < 75 ? '' : 's'}`; };
/* The words of the paper as they stand there: a sentence in quotation marks, or the cells of a table below each other, each after its heading. l.marks says which words of a long sentence to mark. */
function inPrint(l) {
  if (!l.words) return make('p', { cls: 'soft' }, 'This paper does not say so. We worked it out, and the reason is given.');
  const heads = l.heading.split(' ; ').filter(Boolean), cells = heads.length > 1 ? l.words.split(' ; ') : [l.words], over = heads.splice(0, heads.length - cells.length), place = [' ', make('a', { cls: 'small', href: l.link, target: '_blank', rel: 'noopener' }, cap(l.place).replace(/^(Table|Figure) (?=\S+$)/, '$1\u00a0'))];
  if (!l.heading) { const ends = [0, ...(l.marks || []), l.words.length]; return make('p', {}, '“', ends.slice(1).map((end, j) => { const part = unbroken(l.words.slice(ends[j], end)); return j % 2 ? make('mark', {}, part) : part; }), '”', place); }
  return [over.length > 0 && make('p', { cls: 'soft' }, over.join(', ')), ...cells.map((c, j) => make('p', {}, make('span', { cls: 'soft' }, heads[j] + ': '), unbroken(c), j === cells.length - 1 && place))];
}

/* One line of a list as a row of its table: the words of the paper, what we recorded, and the three answers, with a box for what it should say. `kind` names the line in the answers.
   picked is called when someone has answered it by hand, and typed when they write something in the box. */
function lineRow(l, kind, { picked, typed }) {
  const fact = { words: l.recorded, kind }, [value, words = ''] = saidOf(l);
  const asks = now => now === 'unsure' ? 'What is unclear?' : 'What should it say?', label = now => `Line ${l.n}: ${asks(now)[0].toLowerCase()}${asks(now).slice(1)}`;
  const note = wordBox(words, { rows: 1, 'aria-label': label(value), placeholder: asks(value), hidden: !value || value === 'right' }, said => { if (saidOf(l)[0]) answer(l.person, fact, saidOf(l)[0], said, 'list'); typed(l); });
  const draw = () => { const [now = '', said = ''] = saidOf(l); three.forEach(b => { b.checked = b.value === now; }); note.parts[0].placeholder = asks(now); note.parts[0].setAttribute('aria-label', label(now)); note.put(said, !!now && now !== 'right'); };
  const give = (now, said = '', rest) => { answer(l.person, rest ? { ...fact, kind: kind + REST } : fact, now, said, 'list'); draw(); }, take = () => { takeBack(l.person, l.recorded); draw(); };
  const three = picks('line' + l.n, () => saidOf(l)[0], now => { give(now, note.parts[0].value.trim()); picked(l); }, () => { take(); picked(l); say(`Line ${l.n} is open again`); });
  const row = make('tr', { id: 'line-' + l.n }, make('th', { scope: 'row' }, make('span', { cls: 'unseen' }, 'Line '), l.n),
    make('td', { 'data-label': 'The paper says' }, inPrint(l), l.note && make('p', { cls: 'soft small' }, `The paper explains: ${l.note.replaceAll(' ; ', '; ')}`)),
    make('td', { 'data-label': 'We recorded' }, make('p', { cls: 'ours' }, unbroken(l.recorded)), l.why && make('p', { cls: 'soft small' }, l.why)),
    make('td', {}, make('div', { cls: 'picks', role: 'radiogroup', 'aria-label': `Line ${l.n}, is it right?` }, three.map(b => make('label', { cls: 'pick ' + b.value }, b, ANSWERS[b.value]))), note.parts));
  return { row, three, give, take, again: () => { if (!saidOf(l)[0]) note.parts[0].value = ''; draw(); } };   // again: another tab has changed the answers
}
const CHECKLIST = ['Line', 'The paper says', 'We recorded', 'Is it right?'], linesTable = rows => make('table', { cls: 'checklist' }, make('thead', {}, make('tr', {}, CHECKLIST.map(h => make('th', { scope: 'col' }, h)))), make('tbody', {}, rows));

const SHORTHAND = () => make('details', { cls: 'shorthand' }, make('summary', {}, 'Shorthand that papers use'), make('dl', { cls: 'said' }, [
  ['F, M', 'female, male'], ['In a family tree', 'squares are men, circles are women, filled means affected, and a line or a cross through a symbol means that the person has died'], ['Het, Hom', 'heterozygous (one copy of the gene is changed), homozygous (both are)'], ['AD, AR', 'autosomal dominant, autosomal recessive: how it is inherited'], ['+, −, ND, NA', 'found, not found, not done, not available. Look for a note under the table'],
  ['MNCV, SNCV', 'how fast a motor or a sensory nerve conducts, in meters per second'], ['CMAP, SNAP', 'how strong the response of a muscle or a sensory nerve is'], ['DTR, LE, UE', 'tendon reflexes, legs, arms'], ['CMTNS, FDS', 'the CMT neuropathy score and the functional disability scale. Higher is worse'],
  ['A gene change', 'E396K, Glu396Lys and p.Glu396Lys are the same. Ala is A, Arg R, Asn N, Asp D, Cys C, Gln Q, Glu E, Gly G, His H, Ile I, Leu L, Lys K, Met M, Phe F, Pro P, Ser S, Thr T, Trp W, Tyr Y, Val V, and a stop is *, X or Ter'],
].flatMap(([k, v]) => [make('dt', {}, k), make('dd', {}, v)])));
