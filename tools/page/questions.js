/* How the box on the chart page reads a question. tools/maps/questions.csv holds many questions, each with the way it was read when somebody last looked at it. They were made up for this test: what is typed on the
   page is never collected. This asks all of them again, and fails when one is read in another way, or when an example on the page is not understood word for word or has too few people for an answer. Run it when
   ask.js, chart.js or the data have changed, after make_page.py.
   node tools/page/questions.js [write]     write: puts today's readings into the file. Look at each line that changes (git diff) before you keep them. Needs Playwright. */
const { chromium } = require('playwright'), fs = require('fs'), path = require('path');
const write = process.argv.includes('write'), file = path.join(__dirname, '../maps/questions.csv'), HEAD = ['question', 'chart', 'asks', 'notes'];
const taken = text => [...text.matchAll(/"((?:[^"]|"")*)"(,|\n|$)/g)].reduce((rows, [, cell, end]) => { rows.at(-1).push(cell.replace(/""/g, '"')); if (end !== ',') rows.push([]); return rows; }, [[]]).filter(row => row.length === HEAD.length).slice(1);
const put = rows => [HEAD, ...rows].map(row => row.map(cell => `"${cell.replace(/"/g, '""')}"`).join(',')).join('\n') + '\n';

/* Runs in the page: how each question is read, in three cells: the chart or why there is none, what kind of answer it gets, and what is said about the reading. */
function readings(questions) {
  return questions.map(question => {
    const r = ASK.read(question), named = s => decodeURIComponent(addressOf(s).split('?')[1]), none = r.sign ? `when a single sign began: ${r.sign}, or ${r.ways.map(named).join(', or ')}` : r.first ? 'which sign came first' : r.split ? `${r.split === 'crossed' ? 'two things at a time' : 'two groups against the rest'}, or ${r.ways.map(named).join(', or ')}` : r.odd ? 'not in English' : r.away ? `another page: ${r.away}${(r.places || []).map(p => `, and ${p}`).join('')}` : r.unshown ? `too few papers: ${r.several ? r.because : r.unshown}` : r.nobody ? `nobody here: ${r.nobody}` : r.strange ? `not on record: ${r.strange}` : r.gene ? `another gene: ${r.gene}` : r.page ? `the page of ${r.page}${r.signs ? ', for its signs' : ''}` : r.most ? `the most people: ${[r.most, ...r.only, ...r.except].join(', ')}` : ['not understood', ...(r.pages || [])].join(': ');
    const answer = r.opens ? 'all that is different' : r.count ? 'how many people' : r.says ? `a comparison in one sentence${r.turned ? ', told of those with less' : ''}` : r.state ? 'numbers' : '', noted = n => typeof n === 'string' ? n : n.near ? `“${n.word}” read as ${n.near}` : n.absent ? `nothing on the ${n.absent} nerve, so ${n.key}` : `“${n.word}” taken as ${n.key}`;
    return [r.state ? named(r.state) : `no chart, ${none}`, answer + (answer && !r.asks ? ', not put as a question' : ''), [...r.notes.map(noted), ...r.fixed.map(([from, to]) => `“${from}” read as “${to}”`), ...r.lost.map(word => `not used: “${word}”`)].join('; ')];
  });
}
/* Runs in the page: the examples that the page offers, and what is wrong with any of them. */
function examples() {
  return EXAMPLES.flatMap(([, some]) => some).map(question => {
    const r = ASK.read(question), w = r.state && work(r.state), wrong = !r.state ? 'no chart' : r.lost.length || r.fixed.length ? 'not understood word for word' : r.opens ? !everyOther(r.state, true).length && 'nothing to list' : r.says ? /^Too few/.test(answerOf(w, r.turned)[0]) && 'too few people' : !inBrief(w) && 'says nothing'; return [question, wrong || ''];
  });
}

(async () => {
  const browser = await chromium.launch(), page = await browser.newPage(), old = taken(fs.readFileSync(file, 'utf8')); page.on('pageerror', e => { throw e; }); await page.route(/^https?:/, r => r.abort());
  await page.goto('file://' + path.resolve(__dirname, '../../docs/index.html')); const offered = await page.evaluate(examples), asked = [...new Set([...offered.map(([q]) => q), ...old.map(([q]) => q)])], now = await page.evaluate(readings, asked); await browser.close();
  const rows = asked.map((q, i) => [q, ...now[i]]), before = new Map(old.map(([q, ...cells]) => [q, cells])), bad = offered.filter(([, wrong]) => wrong).map(([q, wrong]) => `${q}\n    an example on the page: ${wrong}`);
  if (write) fs.writeFileSync(file, put(rows)); else for (const [q, ...cells] of rows) { const was = before.get(q); if (!was) bad.push(`${q}\n    an example on the page that is not in the file yet`); else if (was.join('|') !== cells.join('|')) bad.push(`${q}\n    was read as ${was.join(' | ')}\n    and is now  ${cells.join(' | ')}`); }
  console.log([...bad, `${rows.length} questions asked, ${offered.length} of them examples on the page: ${bad.length ? `${bad.length} are not right` : write ? 'written to tools/maps/questions.csv' : 'each is read as before'}`].join('\n')); process.exit(bad.length ? 1 : 0);
})();
