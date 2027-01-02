/* The checking list of one gene change: what the main table holds on the people with it, line by line, beside the words of the papers, for someone who knows the disease and has one sitting. It also prints.
   make_list.py writes the lines. The answers are kept with those of the other checks, in the order “list”. What is typed at the end is kept apart. */
const LINE = ['n', 'heading', 'words', 'note', 'recorded', 'why', 'columns', 'place', 'link'];
const listAt = (name, more = {}) => '#/check?' + new URLSearchParams({ list: name, ...more });
const listNamed = words => Object.keys(D.lists).find(name => name.toLowerCase() === (words || '').toLowerCase());
const linesOf = name => D.lists[name].map(p => ({ ...p, lines: p.lines.map(l => ({ person: p.id, name: p.name, ...Object.fromEntries(LINE.map((k, j) => [k, l[j]])) })) }));

/* What the people with the change have in common, from the columns of analysis.csv: yes, no, or nothing said. */
const yesNo = column => [[column], a => a[column]], oneOf = (column, yes, no) => [[column], a => a[column] === yes ? 'yes' : no.includes(a[column]) ? 'no' : ''];
const ADDS_UP = [['The disease began by age\u00a02', ['onset_max_years', 'onset_is_of'], a => a.onset_is_of !== 'a neuropathy' || num(a.onset_max_years ?? '') === null ? '' : num(a.onset_max_years) <= 2 ? 'yes' : 'no'], ['Motor milestones came late', ...yesNo('motor_delay')], ['Hearing loss', ...yesNo('hearing_loss')],
  ['High arches (pes cavus)', ...yesNo('pes_cavus')], ['Reflexes of the knees absent', ...oneOf('knee_reflexes', 'absent', ['reduced', 'normal', 'brisk'])], ['Reflexes of the ankles absent', ...oneOf('ankle_reflexes', 'absent', ['reduced', 'normal', 'brisk'])],
  ['Weak feet or ankles', ...yesNo('foot_weakness')], ['Weak hands', ...yesNo('hand_weakness')], ['Loss of feeling', ...yesNo('sensory_loss')], ['Vibration sense reduced', ...yesNo('vibration_sense_reduced')],
  ['Ataxia', ...yesNo('ataxia')], ['Tremor', ...yesNo('tremor')], ['Cerebellar signs', ...yesNo('cerebellar_signs')], ['A cerebellum that has shrunk, on a brain scan', ...yesNo('cerebellar_atrophy')], ['Scoliosis', ...yesNo('scoliosis')], ['Pyramidal signs', ...yesNo('pyramidal_signs')],
  ['A problem with thinking, memory or learning', ...yesNo('cognitive_or_learning_problem')], ['Can no longer walk', ...yesNo('loss_of_ambulation')]];
const WHO_COUNTS = ['protein_change', 'affected'], SUMMED = uniq([...WHO_COUNTS, ...ADDS_UP.flatMap(([, columns]) => columns), 'neuropathy_group', 'median_motor_velocity_m_s']);

/* The analysis rows of the people who count, once as they stand and once without the values of the lines that were called wrong. Someone whose gene change, or whose disease, is called wrong leaves the count. */
function addsUp(name) {
  const all = linesOf(name), people = all.filter(p => PERSON(p.id).counted), before = people.map(p => PERSON(p.id).analysis), columns = l => l.columns.split('; ');
  const after = people.flatMap((p, j) => { const off = p.lines.filter(l => saidOf(l)[0] === 'wrong').flatMap(columns); return off.some(c => WHO_COUNTS.includes(c)) ? [] : [Object.fromEntries(Object.entries(before[j]).filter(([c]) => !off.includes(c)))]; });
  const count = (list, f, v) => list.filter(a => (f(a) || '') === v).length, used = sum(people, p => p.lines.filter(l => columns(l).some(c => SUMMED.includes(c))).length);
  const speed = list => { const v = list.map(a => num(a.median_motor_velocity_m_s ?? '')).filter(x => x !== null).sort((x, y) => x - y), n = v.length; return n ? `${(v[(n - 1) >> 1] + v[n >> 1]) / 2} m/s in the middle, from ${v[0]} to ${v[n - 1]} (${many(n, 'person', 'people')})` : 'no numbers left'; };
  const kinds = list => { const n = v => count(list, a => a.neuropathy_group, v); return ['demyelinating', 'axonal', 'intermediate', 'mixed'].filter(v => before.some(a => a.neuropathy_group === v)).map((v, j) => `${v} in ${n(v)}${j ? '' : ' people'}`).join(', ') + `, and not said for ${n('')}`; };
  const cell = (f, v) => { const [was, now] = [before, after].map(list => count(list, f, v)); return was === now ? now || make('span', { cls: 'soft' }, '0') : make('strong', {}, `${now} `, make('small', {}, `(was ${was})`)); };
  const said = (what, f) => { const [was, now] = [before, after].map(f); return make('p', {}, `${what}: ${now}.`, was !== now && make('strong', {}, ` Before your answers: ${was}.`)); };
  return [make('p', {}, `These are the main signs of the ${before.length} people, from ${used} of the ${sum(all, p => p.lines.length)} lines. A line that you call wrong is left out here, so you see what a mistake would change. `,
      after.length < before.length ? make('strong', {}, `${after.length} people are left, because of your answers on the gene change or on the disease of ${after.length + 1 === before.length ? 'one person' : `${before.length - after.length} people`}. `) : 'Someone whose gene change you call wrong leaves the count. ',
      'Papers write down what they find, and few say what they looked for and did not find. So “not said” is not a no.'),
    make('table', { cls: 'sums' }, make('thead', {}, make('tr', {}, ['What the lines say', 'Yes', 'No', 'Not said'].map((h, j) => make('th', { scope: 'col', cls: j ? 'n' : null }, h)))),
      make('tbody', {}, ADDS_UP.map(([words, , f]) => make('tr', { cls: ['yes', 'no', ''].some(v => count(before, f, v) !== count(after, f, v)) ? 'moved' : null }, make('th', { scope: 'row' }, words), ['yes', 'no', ''].map(v => make('td', { cls: v ? 'n' : 'n soft' }, cell(f, v))))))),
    said('Type of nerve disease', kinds), said('Speed of the motor fibres in the median nerve, in the arm', speed)];
}

function listPage(name, judged) {
  const every = linesOf(name), all = every.flatMap(p => p.lines), hard = all.filter(l => l.why), people = every.map(p => ({ ...p, lines: judged ? p.lines.filter(l => l.why) : p.lines })).filter(p => p.lines.length), lines = people.flatMap(p => p.lines), address = listAt(name, judged ? { only: 'judged' } : {});
  const counted = every.filter(p => PERSON(p.id).counted), families = uniq(counted.map(p => PERSON(p.id).analysis.family_key)).length, facts = sum(every, p => num(PERSON(p.id).analysis.facts_checked) || 0), comma = () => make('span', { cls: 'unseen' }, ', ');
  const marks = new Map(), wholes = new Map(), boxes = {}, sums = make('div', {}), bar = make('progress', { max: lines.length, value: 0, 'aria-label': 'Lines done' }), told = make('span', {}), lost = make('strong', { role: 'status' }), where = [make('p', { cls: 'off-paper' }), make('p', { cls: 'off-paper' })], anew = [];
  const next = make('button', { type: 'button', on: { click: () => { const [l] = open(); if (l) { const m = marks.get(l); m.row.scrollIntoView({ block: 'center' }); m.three[0].focus({ preventScroll: true }); } else { end.scrollIntoView(); end.focus({ preventScroll: true }); } } } });
  let last = -1;
  const open = () => lines.slice(last + 1).concat(lines.slice(0, last + 1)).filter(l => !saidOf(l)[0]);

  // What was answered: on the lines as they are, and on lines that have changed since
  const kind = l => `line ${l.n} of the ${name} list`, now = new Set(all.map(l => l.person + '\n' + l.recorded));
  const mine = () => all.filter(l => saidOf(l)[0]).map(l => { const [value, note, , , version = ''] = saidOf(l); return { card: l.person, order: 'list', kind: kind(l) + markedWith(saidOf(l)[2]), fact: l.recorded, value, note, version, line: l }; });
  const earlier = () => everyAnswer().filter(x => x.order === 'list' && x.kind.replace(REST, '').endsWith(` of the ${name} list`) && !now.has(x.card + '\n' + x.fact));
  const inWords = x => `${cap(x.kind.replace(REST, '').replace(` of the ${name} list`, ''))}${x.line ? '' : x.version ? ` of version ${x.version}` : ' of an earlier version'} (${every.find(p => p.id === x.card)?.name || x.card}): ${x.fact}. ${ANSWERS[x.value]}.${x.note ? ` ${x.note}` : ''}`;
  const rows = () => asRows([...mine(), ...earlier()], [name]);
  const text = () => { const n = tally(mine()), who = typedIn(name, 'who'), missing = typedIn(name, 'missing'), gone = earlier();
    return [`The checking list of ${name}, CMT2E evidence ${D.version}, ${today()}`, who ? `Checked by: ${who}` : null, `${n.right + n.wrong + n.unsure} of ${all.length} lines checked: ${n.right} right, ${n.wrong} wrong, ${n.unsure} can’t tell`, inOneGo(mine()) ? `${inOneGo(mine())} of the right ones were marked together, with the button for the rest of a person` : null, '',
      ...mine().filter(x => x.value !== 'right').map(inWords), missing ? `\nLeft out: ${missing}` : null, gone.length ? `\nOn lines that have changed since:\n${gone.map(inWords).join('\n')}` : null].filter(x => x !== null).join('\n'); };

  const refresh = () => {
    const left = open().length; bar.value = lines.length - left; told.textContent = left ? `${lines.length - left} of ${lines.length} lines done` : 'Every line is done, but not sent yet'; next.textContent = left ? 'Next open line' : 'To the last step';
    for (const p of people) { const b = wholes.get(p.id); b.done.forEach(l => saidOf(l)[0] === 'right' || b.done.delete(l)); const more = p.lines.filter(l => !saidOf(l)[0]).length, back = b.done.size; b.disabled = !more && !back; b.textContent = back ? 'Take that back' : !more ? 'This one is done' : more === p.lines.length ? 'All of these are right' : `The other ${more === 1 ? 'one is' : more + ' are'} right`; }
    lost.textContent = keeps() ? '' : 'This browser does not keep your answers. Send them before you close the page.'; where.forEach(w => { w.textContent = KEPT_HERE(); }); anew.forEach(f => f());
    sums.replaceChildren(...addsUp(name));
  };
  const byHand = l => { wholes.get(l.person).done.delete(l); last = lines.indexOf(l); refresh(); }; // “Take that back” leaves alone what was answered by hand since
  shownAgain = () => { lines.forEach(l => marks.get(l).again()); for (const [key, b] of Object.entries(boxes)) b.put(typedIn(name, key)); refresh(); };

  const row = l => { const r = lineRow(l, kind(l), { picked: byHand, typed: () => { wholes.get(l.person).done.delete(l); } }); marks.set(l, r); return r.row; };
  const block = (p, k) => {
    const source = paper(PERSON(p.id).paper), whole = make('button', { type: 'button', on: { click: () => {
      const undo = whole.done.size > 0, some = undo ? [...whole.done] : p.lines.filter(l => !saidOf(l)[0]);
      if (undo) { some.forEach(l => marks.get(l).take()); whole.done.clear(); } else { some.forEach(l => { marks.get(l).give('right', '', true); whole.done.add(l); }); last = lines.indexOf(p.lines.at(-1)); }
      say(`${many(some.length, 'line')} ${undo ? 'open again' : 'marked as right'}`); refresh();
    } } }); whole.done = new Set(); wholes.set(p.id, whole); // the lines that this button has marked, as long as nobody has answered them by hand
    return make('section', { cls: 'case' }, make('h2', { id: 'person-' + (every.findIndex(x => x.id === p.id) + 1) }, p.name, comma(), make('small', {}, `${k + 1} of ${people.length}`)),
      make('p', { cls: 'soft small' }, source.title.replace(/\.?$/, '. '), make('span', { cls: 'off-paper' }, make('a', { href: source.url, target: '_blank', rel: 'noopener' }, 'Open the paper'), ' or ', link(at('person', p.id), 'see everything recorded'), '.'), make('span', { cls: 'on-paper' }, source.url.replace('https://', '').replace(/\/$/, '')), p.lines.some(l => /supplementary file/.test(l.place)) && [' Some words are in a separate file.', make('span', { cls: 'off-paper' }, ' Its link opens the part of the paper that lists the files.')]),
      linesTable(p.lines.map(row)), make('div', { cls: 'actions' }, whole));
  };
  /* A second person at the same computer needs an empty list. It asks before it deletes. */
  const startAnew = () => {
    const box = make('div', { cls: 'actions anew' }), put = (words, f) => make('button', { type: 'button', on: { click: f } }, words); let sure = false;
    const empty = () => { [...mine(), ...earlier()].forEach(x => takeBack(x.card, x.fact)); TYPED.change(typed => { delete typed[name]; }); wholes.forEach(b => b.done.clear()); last = -1; sure = false; shownAgain(); say('The list is empty'); };
    const draw = now => { sure = now; anew.forEach(f => f()); };
    anew.push(() => {
      const n = mine().length + earlier().length; box.hidden = !n && !typedIn(name, 'who') && !typedIn(name, 'missing'); if (box.hidden) sure = false;
      box.replaceChildren(...(sure ? [make('span', {}, `This deletes ${many(n, 'answer')} and what was typed, in this browser. It cannot be undone.`), put('Delete them', empty), put('Keep them', () => draw(false))] : [put('Start with an empty list', () => draw(true)), make('span', { cls: 'soft' }, 'For another person, or once you have sent your answers.')]));
    });
    return box;
  };
  const fromBefore = n => {
    const below = lines.filter(l => saidOf(l)[0]).length, box = make('div', { cls: 'note off-paper' }, make('span', {}, `This browser already holds ${many(n, 'answer')} to this list${typedIn(name, 'who') ? `, by “${typedIn(name, 'who')}”` : ''}. ${below === n ? (n === 1 ? 'It is filled in below.' : 'They are filled in below.') : `${below || 'None'} of them ${below === 1 ? 'is' : 'are'} about ${judged ? 'the lines below' : 'the lines as they are now'}.`}`), startAnew());
    anew.push(() => { box.hidden = !mine().length && !earlier().length; }); return box;
  };
  const changedSince = n => {
    const box = make('details', { cls: 'note' }, make('summary', {}, `${n === 1 ? 'One of your earlier answers is about a line that has' : `${n} of your earlier answers are about lines that have`} changed since`), make('ul', {}, earlier().map(x => make('li', {}, inWords(x)))), make('p', {}, 'They stay in what you copy or download. The new lines are open below.'));
    anew.push(() => { box.hidden = !earlier().length; }); return box;
  };
  const jump = id => e => { e.preventDefault(); const h = document.getElementById(id); h.scrollIntoView(); h.tabIndex = -1; h.focus({ preventScroll: true }); };
  const field = (key, label, small, rows) => { boxes[key] = wordBox(typedIn(name, key), { rows }, words => { TYPED.change(all => { (all[name] = all[name] || {})[key] = words; }); }); return make('label', { cls: 'wide-field' }, label, small && make('small', {}, small), boxes[key].parts); };
  const top_ = make('div', { cls: 'bar' }, bar, told, next, lost); new ResizeObserver(() => document.documentElement.style.setProperty('--bar', `${top_.offsetHeight}px`)).observe(top_);   // what is jumped to stops below it
  const example = share => lines[Math.floor(share * lines.length)].n, end = make('h2', { id: 'the-end', tabindex: '-1' }, 'Did we leave anything out?'), blocks = people.map(block), gone = earlier().length, before = mine().length + gone;
  const out = [make('h1', { 'data-title': `${name}: check every case` }, `${name}: check every case`),
    make('p', { cls: 'on-paper soft' }, `Version ${D.version}, free to use under CC BY 4.0 with credit. ${onSite(address).replace('https://', '')}`),
    make('p', { cls: 'lead' }, judged ? `The short list: the ${hard.length} lines on people with ${name} where we had to judge, each with the reason, beside the words of the papers. The full list has ${all.length - hard.length} lines more.` : `What our main table holds on the ${every.length} published reports of people with ${name}, line by line, beside the words of the papers. It is for someone who knows CMT and has one sitting to spare.`),
    make('p', {}, `AI read the papers. Whether it understood them is for a person to say${facts ? `, and so far ${facts < all.length / 2 ? 'only ' : ''}${many(facts, 'fact')} about these people ${facts === 1 ? 'has' : 'have'} been compared by a person` : ''}. Choose Right, Wrong or Can’t tell for each line. The same answer chosen again is taken back. When everything on a person is right, one button says so. On paper or in an email the numbers are enough: “${judged ? 'The short list is right' : 'All right'} except ${example(.24)} and ${example(.47)}.”`),
    make('p', { cls: 'off-paper' }, make('a', { href: reviewAt(name) }, 'The same list with one person per screen'), ' is easier to read, above all on a phone. Both keep the same answers. This one prints.'),
    where[0],
    make('p', {}, `“Left open” means that the paper does not say it, so our tables hold nothing there. ${judged ? '' : `A reason stands beside the ${hard.length} lines where we had to judge.`}`),
    make('div', { cls: 'actions which' }, [[false, `All ${all.length} lines`], [true, `Only the ${hard.length} where we had to judge`]].map(([only, words]) => make('a', { cls: 'button', href: listAt(name, only ? { only: 'judged' } : {}), 'aria-current': only === judged ? 'true' : null }, words, comma(), make('small', {}, cap(takes(only ? hard : all))))), make('button', { type: 'button', on: { click: () => print() } }, 'Print it')),
    before > 0 && fromBefore(before),
    gone > 0 && changedSince(gone),
    make('details', { cls: 'whom' }, make('summary', {}, `The ${people.length} reports`), make('ul', {}, people.map(p => { const id = 'person-' + (every.findIndex(x => x.id === p.id) + 1); return make('li', {}, make('a', { href: listAt(name, { ...(judged ? { only: 'judged' } : {}), at: id }), on: { click: jump(id) } }, p.name)); })), make('p', { cls: 'soft small' }, `They are ${many(counted.length, 'person', 'people')} from ${many(families, 'family', 'families')}${every.length > counted.length ? ', because one report is of a person who is in another one too' : ''}.`)),
    SHORTHAND(), top_, ...blocks, end,
    NOT_ASKED.map(words => make('p', {}, words)),
    make('div', { cls: 'fields' }, field('missing', 'What else do these papers say that matters?', '', 3), field('who', 'Who checked this?', 'A description such as “a neurologist who sees people with CMT”. We show it beside the answers, so give your name only if you want to see it here.', 1)),
    make('h2', { id: 'send' }, 'Send your answers'), make('p', { cls: 'off-paper' }, 'Copy them into an email to whoever sent you here, or to the address on ', link('#/contribute', 'the page Contribute'), '. You can also attach the file that the second button saves. Attach it as it is, because a spreadsheet program can turn a note such as 4/5 into a date.'),
    make('p', { cls: 'on-paper' }, `Please send this list, or just the numbers, to whoever gave it to you. An address is also on ${onSite('#/contribute').replace('https://', '')}`),
    make('div', { cls: 'actions' }, copyButton('Copy my answers', () => `${text()}\n\n${inCsv(rows())}\n`), make('button', { type: 'button', on: { click: () => save('cmt2e-my-answers.csv', rows()) } }, 'Download them (CSV)')), where[1], startAnew(),
    make('h2', { id: 'adds-up' }, 'What the lines add up to'), sums,
    make('p', { cls: 'off-paper' }, link(at('change', name), `Everything on ${name}`), '. ', make('a', { href: `${D.repo}/blob/main/accuracy/list-${name.toLowerCase()}.csv`, target: '_blank', rel: 'noopener' }, 'The list as a table'), '.')];
  refresh(); return out;
}
