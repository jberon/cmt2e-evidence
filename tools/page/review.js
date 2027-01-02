'use strict';
/* The page that shows one person at a time: what the main table holds on them, line by line, beside the words of the paper, for someone who knows the disease to mark right or wrong. make_list.py writes the lines.
   It is one file, docs/review.html, and it works without a connection too. It sends nothing and counts nothing: the answers stay in this browser until the visitor saves or copies them.
   Addresses: #N98S, #PMC8830812 and #everyone are lists, and so is the record of one person. #N98S/PMC5580821-1 is a person in a list, #N98S/people are all of its people, #N98S/end is the last screen.
   After each of them, ?only=judged leaves the lines where we had to judge. */
const D = JSON.parse(document.getElementById('data').textContent), main = document.getElementById('main'), way = document.getElementById('way');

/*BASICS*/
/*MARKS*/
const LINE = ['heading', 'words', 'note', 'recorded', 'why', 'place', 'link', 'marks'];   // as make_list.py gives them: FOR_REVIEW, and the marks
const PEOPLE = D.people.map(p => ({ ...p, lines: p.lines.map((l, j) => ({ person: p.id, n: j + 1, ...Object.fromEntries(LINE.map((k, i) => [k, l[i]])) })) })), BY_ID = new Map(PEOPLE.map(p => [p.id, p]));
const CHANGES = group(PEOPLE.filter(p => p.change), p => p.change), PAPERS = group(PEOPLE, p => p.paper), LINES = new Map(PEOPLE.flatMap(p => p.lines).map(l => [l.person + '\n' + l.recorded, l]));
const FIRST = 'N98S', ALL = 'everyone', answered = l => !!saidOf(l)[0], both = words => words.length > 1 ? `${words.slice(0, -1).join(', ')} and ${words.at(-1)}` : words.join('');
const outside = (to, ...words) => make('a', { href: to, target: '_blank', rel: 'noopener' }, ...words), brief = words => words.length > 40 ? words.slice(0, 40) + '…' : words;

/* A list: everyone with one gene change, everyone in one paper, one person, or everyone in an order that chance made. */
function listOf(name) {
  const wanted = name.toLowerCase(), change = [...CHANGES.keys()].find(c => c.toLowerCase() === wanted), source = [...PAPERS.keys()].find(s => s.toLowerCase() === wanted), one = PEOPLE.find(p => p.id.toLowerCase() === wanted);
  return wanted === ALL ? { name: ALL, people: D.order.map(id => BY_ID.get(id)), who: 'everyone in the dataset', among: 'in the dataset' } : change ? { name: change, people: CHANGES.get(change), who: `everyone with ${change}`, among: `with ${change}` }
    : source ? { name: source, people: PAPERS.get(source), who: `everyone in ${D.papers[source].name}`, among: `in ${D.papers[source].name}` } : one ? { name: one.id, people: [one], who: one.name, among: '' } : null;
}
const address = (list, part, judged) => listHash(list.name) + (part ? '/' + part : '') + (judged ? '?only=judged' : '');
const shown = (list, judged) => list.people.map(p => ({ ...p, lines: judged ? p.lines.filter(l => l.why) : p.lines })).filter(p => p.lines.length);   // a list as it is gone through
const named = (p, list) => [p.name, p.change && !CHANGES.has(list.name) && make('small', {}, ' ', p.change)];

// ---- what goes back: everything that was answered on a list in this browser, whichever list it was
const given = () => everyAnswer().filter(x => x.order === 'list').map(x => { const line = LINES.get(x.card + '\n' + x.fact); return { ...x, line, kind: line ? `line ${line.n} of ${line.person}${markedWith(x.kind)}` : x.kind }; }).sort((x, y) => !x.line - !y.line || (x.line ? PLACE.get(x.card) - PLACE.get(y.card) || x.line.n - y.line.n : 0));
const PLACE = new Map(PEOPLE.map((p, k) => [p.id, k])), nameOf = id => BY_ID.get(id)?.name || id;
const answerRows = () => asRows(given(), typedOn('who', 'missing'));
const inWords = x => `${nameOf(x.card)}, ${x.line ? `line ${x.line.n}` : `a line that has changed since version ${x.version}`}: ${x.fact}. ${ANSWERS[x.value]}.${x.note ? ` ${x.note}` : ''}`;
function asText() {
  const all = given(), n = tally(all), off = all.filter(x => x.value !== 'right');
  return [`CMT2E evidence ${D.version}, checked against the papers on ${today()}`, ...uniq(typedOn('who').map(name => `Checked by: ${typedIn(name, 'who')}`)), `${n.right} right, ${n.wrong} wrong, ${n.unsure} can’t tell`, inOneGo(all) ? `${inOneGo(all)} of the right ones were marked together, with the button for the rest of a person` : null, off.length ? '' : null, ...off.map(inWords),
    ...typedOn('missing').map(name => `Left out: ${nameOf(name)}: ${typedIn(name, 'missing')}`), '', inCsv(answerRows()), ''].filter(x => x !== null).join('\n');
}

/* For the next person at the same computer. It asks before it deletes. */
function startAnew(after) {
  const box = make('div', { cls: 'actions anew' }), put = (words, f) => make('button', { type: 'button', on: { click: f } }, words);
  const empty = () => { given().forEach(x => takeBack(x.card, x.fact)); TYPED.change(all => { Object.keys(all).forEach(name => { delete all[name]; }); }); say('The answers are deleted'); after(); };
  const draw = sure => box.replaceChildren(...(sure ? [make('span', {}, `This deletes ${many(given().length, 'answer')} and what was typed, in this browser. It cannot be undone.`), put('Delete them', empty), put('Keep them', () => draw(false))]
    : [put('Start with an empty list', () => draw(true)), make('span', { cls: 'soft' }, 'For another person, or once you have handed your answers back.')]));
  draw(false); return box;
}

// ---- the first screen: what this is, how it works, and which people
function startScreen(list, judged, strange, nobody) {
  const lines = list.people.flatMap(p => p.lines), hard = lines.filter(l => l.why), several = list.people.length > 1, who = uniq(typedOn('who').map(name => typedIn(name, 'who')))[0], held = given().length, twice = several && lines.some(l => /^(Not counted again|Perhaps the same person)/.test(l.recorded));
  const go = (only, words, cls) => { const people = shown(list, only), all = people.flatMap(p => p.lines), ready = all.filter(answered).length, next = people.find(p => !p.lines.every(answered));
    return make('a', { cls, href: address(list, next ? next.id : 'end', only) }, `${!ready ? 'Check' : next ? 'Go on with' : 'See your answers on'} ${words(all.length)}`, make('small', {}, ready ? `${ready.toLocaleString('en')} done` : cap(takes(all)))); };
  const choose = (label, options, now) => make('label', {}, label, make('select', { on: { change: e => { if (e.target.value) location.hash = address({ name: e.target.value }); } } }, make('option', { value: '' }, 'Choose'), options.map(([value, words]) => make('option', { value, selected: value === now }, words))));
  const people = n => many(n, 'person', 'people'), byNumber = new Intl.Collator('en', { numeric: true }).compare;
  return [make('h1', {}, 'Is this what the papers say?'),
    make('p', { cls: 'lead' }, `An AI read ${PAPERS.size} published papers about people with CMT type 2E, the form of Charcot-Marie-Tooth disease that comes from changes in the gene NEFL, and recorded what they say about each person. Whether it understood them is for someone who knows the disease to say.`),
    make('p', {}, D.human.says, ' ', D.human.lay),
    strange && make('p', { cls: 'note' }, `There is no list for “${brief(strange)}” here. It may have been renamed. Below is another one, and you can choose.`),
    nobody && make('p', { cls: 'note' }, BY_ID.has(nobody) ? [list.people.some(p => p.id === nobody) ? 'On the person whom this address names, we did not have to judge. ' : 'The person whom this address names is not in the list below. ', link(address(listOf(nobody), nobody), 'Open this person'), '.'] : `There is nobody called “${brief(nobody)}” in this list.`),
    make('section', { cls: 'yours' }, make('h2', {}, cap(list.who)),
      make('p', {}, several && `${list.people.length} reports from ${many(uniq(list.people.map(p => p.paper)).length, 'paper')}, one person on each screen. `, twice && 'Someone whom two papers describe may be here twice, and then a line says so. ', list.name === ALL ? 'Nobody has to do them all. Chance made the order, so even the first ten people say something about everyone.' : 'You can stop whenever you like and go on later.', WHY_FIRST[list.name] && ` ${WHY_FIRST[list.name]}`),
      make('div', { cls: 'actions which' }, go(false, n => several || n > 1 ? `all ${n.toLocaleString('en')} lines` : 'the line', 'button main'), hard.length > 0 && hard.length < lines.length && go(true, n => `only the ${n.toLocaleString('en')} where we had to judge`, 'button'))),
    held > 0 && make('div', { cls: 'note' }, make('span', {}, `This browser holds ${many(held, 'answer')}${who ? ` by “${who}”` : ''}. `, link(address(list, 'end', judged), 'See them'), '.'), startAnew(render)),
    make('h2', {}, 'How it works'),
    make('ol', {}, make('li', {}, 'Read the words of the paper. What we recorded stands beside them. “Left open” means that the paper does not say it, so we recorded nothing. Where we had to judge, the reason is given.'),
      make('li', {}, 'Choose Right, Wrong or Can’t tell. When everything else on a person is right, one button says so, and your file will tell which lines were answered with it. A link opens the paper at the place, if you want to read on.'), make('li', {}, 'At the end, save your answers as a file and hand it back. Until then they stay in this browser, and nobody else sees them.')),
    make('details', {}, make('summary', {}, 'What these screens leave out'), NOT_ASKED.map(words => make('p', {}, words))),
    make('details', { cls: 'others', open: !!strange }, make('summary', {}, 'Choose other people, or hand this list to someone'),
      make('div', { cls: 'tools' }, choose('One gene change', [...CHANGES].sort((a, b) => b[1].length - a[1].length || byNumber(a[0], b[0])).map(([name, all]) => [name, `${name}, ${people(all.length)}`]), list.name),
        choose('One paper', [...PAPERS].map(([id, all]) => [id, `${D.papers[id].name}, ${people(all.length)}`]).sort((a, b) => a[1].localeCompare(b[1])), list.name)),
      make('p', {}, link(address({ name: ALL }), 'Everyone in the dataset'), `, ${PEOPLE.length} reports in an order that chance made.`),
      make('p', {}, `To hand ${several ? 'the list above' : 'this person'} to someone, send them its link. It opens this page, right there.`), make('div', { cls: 'actions' }, copyButton('Copy the link', () => D.site + 'review.html' + address(list, '', judged)))),
    make('p', { cls: 'soft' }, 'Not a specialist? ', outside(D.site + '#/check', 'The quick check'), ' is for anyone: it only asks whether two things match.')];
}

// ---- one person
function personScreen(list, judged, p, people) {
  const k = people.indexOf(p), source = D.papers[p.paper], whole = new Set(), rows = new Map(), next = people[k + 1], all = people.flatMap(x => x.lines), to = address(list, next ? next.id : 'end', judged), forward = next ? 'Next person' : 'To the last step';
  const told = make('span', { cls: 'soft' }), bar = make('progress', { max: all.length, value: 0, 'aria-label': 'Lines done' }), lost = make('p', { cls: 'note', role: 'status' }); let when = -1e4;
  const open = () => p.lines.filter(l => !answered(l));
  const main_ = make('button', { type: 'button', cls: 'button main', on: { click: () => {
    const left = open(); if (performance.now() - when < 400) return;   // the second click of a double click
    if (!left.length) { location.hash = to; return; }
    left.forEach(l => { rows.get(l).give('right', '', true); whole.add(l); }); when = performance.now(); say(`${many(left.length, 'line')} marked as right`); refresh();
  } } });
  const back = make('button', { type: 'button', on: { click: () => { const some = [...whole]; when = -1e4; some.forEach(l => rows.get(l).take()); whole.clear(); say(`${many(some.length, 'line')} open again`); refresh(); main_.focus(); } } }, 'Take that back'), later = make('a', { cls: 'button', href: to }, next ? 'Leave them open, next person' : 'Leave them open, to the last step');
  const refresh = () => {
    const left = open().length, n = all.filter(answered).length; whole.forEach(l => saidOf(l)[0] === 'right' || whole.delete(l));
    main_.textContent = !left ? forward : left === p.lines.length ? (left === 1 ? 'This line is right' : `All ${left} lines are right`) : left === 1 ? 'The other one is right' : `The other ${left} are right`;
    back.hidden = !whole.size; later.hidden = !left; bar.value = n; told.textContent = `${n.toLocaleString('en')} of ${many(all.length, 'line')} done`; lost.hidden = keeps(); lost.textContent = keeps() ? '' : KEPT_HERE();
  };
  const row = l => { const r = lineRow(l, `line ${l.n} of ${l.person}`, { picked: () => { whole.delete(l); refresh(); }, typed: () => whole.delete(l) }); rows.set(l, r); return r.row; };
  const missing = wordBox(typedIn(p.id, 'missing'), { rows: 1 }, words => TYPED.change(typed => { (typed[p.id] = typed[p.id] || {}).missing = words; }));
  shownAgain = () => { rows.forEach(r => r.again()); missing.put(typedIn(p.id, 'missing')); refresh(); };
  way.replaceChildren(...[make('span', { cls: 'place' }, people.length > 1 ? `Person ${k + 1} of ${people.length} ${list.among}` : ''), told, bar, people.length > 1 && link(address(list, 'people', judged), 'All people'), link(address(list, 'end', judged), 'Your answers')].filter(Boolean));
  const out = [lost, make('div', { cls: 'who' }, make('h1', {}, named(p, list)), make('p', {}, source.title.replace(/\.?$/, '. '), outside(source.url, 'Open the paper'), '.'), p.first.map(words => make('p', {}, make('strong', {}, words)))),
    linesTable(p.lines.map(row)),
    p.lines.some(l => /supplementary file/.test(l.place)) && make('p', { cls: 'soft small' }, 'Some of these words are in a separate file. Their links open the part of the paper that lists its files.'),
    make('label', { cls: 'wide-field' }, 'What else does the paper say about this person that matters?', missing.parts),
    make('div', { cls: 'actions' }, main_, back, later, k > 0 && link(address(list, people[k - 1].id, judged), 'Back to the person before')),
    SHORTHAND(),
    make('p', { cls: 'soft small' }, p.besides.length > 0 && `The dataset also holds this person’s results one by one: ${both(p.besides)}. This check does not go through them. `, outside(D.site + '#/person/' + p.id, 'See everything recorded on this person'), '.')];
  refresh(); return out;
}

// ---- all people of a list, to jump to one
function peopleScreen(list, judged, people) {
  const state = p => { const n = tally(p.lines.filter(answered).map(l => ({ value: saidOf(l)[0] }))), ready = n.right + n.wrong + n.unsure; return [ready === p.lines.length ? 'done' : ready ? `${ready} of ${p.lines.length} lines` : '', n.wrong && `${n.wrong} wrong`, n.unsure && `${n.unsure} unclear`].filter(Boolean).join(', '); };
  way.replaceChildren(link(address(list, '', judged), 'Start page'), link(address(list, 'end', judged), 'Your answers'));
  return [make('h1', {}, cap(list.who)), make('ol', { cls: 'all' }, people.map(p => { const now = state(p); return make('li', {}, link(address(list, p.id, judged), named(p, list)), now && make('span', { cls: 'soft' }, ` ${now}`)); }))];
}

// ---- the last screen: what was answered, and how to hand it back
function endScreen(list, judged, people) {
  const all = people.flatMap(p => p.lines), mine = given(), n = tally(all.filter(answered).map(l => ({ value: saidOf(l)[0] }))), next = people.find(p => !p.lines.every(answered)), ready = people.filter(p => p.lines.every(answered)).length, more = mine.length - all.filter(answered).length, off = mine.filter(x => x.value !== 'right'), left = typedOn('missing');
  const who = wordBox(typedIn(ALL, 'who'), { rows: 1 }, words => TYPED.change(typed => { (typed[ALL] = typed[ALL] || {}).who = words; })), where = make('p', {}), several = people.length > 1;
  shownAgain = () => { where.textContent = KEPT_HERE(); if (document.hidden) render(); }; where.textContent = KEPT_HERE();
  way.replaceChildren(...[several && link(address(list, 'people', judged), 'All people'), link(address(list, '', judged), 'Start page')].filter(Boolean));
  const open = next && link(address(list, next.id, judged), n.right + n.wrong + n.unsure ? 'Go on' : 'Start'); if (open) open.className = mine.length ? 'button' : 'button main';
  const here = new Set(people.map(p => p.id)), screenOf = id => here.has(id) ? address(list, id, judged) : address(listOf(id), id);   // a person of this list stays in it
  const at = x => x.line ? link(judged && !x.line.why ? address(listOf(x.card), x.card) : screenOf(x.card), nameOf(x.card)) : nameOf(x.card), rest = inOneGo(all.filter(answered).map(l => ({ value: saidOf(l)[0], kind: saidOf(l)[2] })));
  return [make('h1', {}, !mine.length ? 'You have not answered anything yet' : next ? 'Your answers so far' : 'That was the last one. Thank you'),
    mine.length > 0 && make('p', { cls: 'lead' }, `You have finished ${several ? `${ready} of ${people.length} people ${list.among}` : list.who}: ${many(n.right, 'line')} right${rest ? ` (${rest.toLocaleString('en')} of them with the button for the rest)` : ''}, ${n.wrong} wrong, and ${n.unsure} where you could not tell.`, more > 0 && ` There ${more === 1 ? 'is 1 more answer' : `are ${more.toLocaleString('en')} more answers`} from ${judged ? 'the other lines or other lists' : 'other lists'}, and your file has ${more === 1 ? 'it' : 'them'} too.`),
    open && make('div', { cls: 'actions' }, open, mine.length > 0 && make('span', { cls: 'soft' }, several ? `${many(people.length - ready, 'person', 'people')} still open. You can also hand back what you have.` : 'Some lines are still open.')),
    ...(mine.length || left.length ? [off.length > 0 && make('h2', {}, 'What is wrong or unclear'), off.length > 0 && make('ul', { cls: 'off' }, off.map(x => make('li', {}, at(x), `: ${x.fact}. `, make('strong', {}, `${ANSWERS[x.value]}.`), x.note && ` ${x.note}`, !x.line && make('span', { cls: 'soft' }, ` This line has changed since version ${x.version}.`)))),
      left.length > 0 && make('h2', {}, 'What was left out'), left.length > 0 && make('ul', { cls: 'off' }, left.map(name => make('li', {}, BY_ID.has(name) ? link(screenOf(name), nameOf(name)) : nameOf(name), ': ', typedIn(name, 'missing')))),
      make('h2', {}, 'Hand your answers back'),
      make('label', { cls: 'wide-field' }, 'Who checked this?', make('small', {}, 'A description such as “a neurologist who sees people with CMT”. We show it beside the answers, so give your name only if you want to see it there.'), who.parts),
      make('p', {}, 'Send the file, or the copied text, to whoever gave you this page. If you found it yourself, ', outside(D.site + '#/contribute', 'the page Contribute'), ' has an address. Send the file as it is, because a spreadsheet program can turn a note such as 4/5 into a date.'),
      make('div', { cls: 'actions' }, make('button', { type: 'button', cls: 'button main', on: { click: () => { save('cmt2e-my-answers.csv', answerRows()); say('Saved as cmt2e-my-answers.csv'); } } }, 'Save my answers as a file'), copyButton('Copy them for an email', asText)), where, startAnew(render)] : [])];
}

function render() {
  const [path, asked = ''] = location.hash.slice(1).split('?'), [name = '', part = ''] = path.split('/').map(x => { try { return decodeURIComponent(x); } catch { return x; } }), list = listOf(name || FIRST), judged = new URLSearchParams(asked).get('only') === 'judged', people = list && shown(list, judged);
  shownAgain = () => { if (document.hidden) render(); }; way.replaceChildren();   // the counts on a screen without lines follow another tab
  const p = people && people.find(x => x.id === part), some = !people || !people.length || !part ? null : p ? personScreen(list, judged, p, people) : part === 'people' ? peopleScreen(list, judged, people) : part === 'end' ? endScreen(list, judged, people) : null;
  main.replaceChildren(...(some || startScreen(list || listOf(FIRST), judged, list ? '' : name, list && !['', 'people', 'end'].includes(part) && part)).flat(9).filter(Boolean));
  document.title = `${main.querySelector('h1').textContent}${p ? `, ${people.indexOf(p) + 1} of ${people.length}` : ''}, CMT2E evidence`; document.getElementById('home').href = list ? address(list, '', judged) : '#';
}
addEventListener('hashchange', () => { render(); scrollTo({ top: 0, behavior: 'instant' }); const h = main.querySelector('h1'); h.tabIndex = -1; h.focus({ preventScroll: true }); });
document.getElementById('foot').append(make('p', {}, `Version ${D.version} of CMT2E evidence, an independent project. Free to use under CC BY 4.0 with credit. Not medical advice. This page sends nothing and counts nothing. `, outside(D.site, 'The whole dataset'), ', ', outside(D.site + '#/about', 'how it was made'), '.'));
render();
