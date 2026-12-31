"""The questions of the quick check: one fact from the dataset beside the words of the paper, for someone who does not know the field. Writes
accuracy/quick-check.json. A fact is asked about when the paper gives it in a sentence, or in a table where the row or the column of the person
can be shown with its headings, and when its number or word stands there. A rule makes that choice and a hash the order, so nobody chose.

It needs the papers, so it is not part of build.sh. Run it again after make_places.py when a paper is added, or when a fact that is asked about has
changed. The questions that were there before keep their places.
"""
import collections, functools, hashlib, json, os, re
import xml.etree.ElementTree as ET
from common import ROOT, data, place
from make_places import DASH, PAPERS, bare

FILE, ASKED = os.path.join(ROOT, 'accuracy', 'quick-check.json'), 200
SPELLED = dict(zip('one two three four five six seven eight nine ten eleven twelve'.split(), range(1, 13)))
SEX = {'male': r'\b(M|[Mm]ale|[Mm]an|[Bb]oy|[Hh]e)\b|♂', 'female': r'\b(F|[Ff]emale|[Ww]oman|[Gg]irl|[Ss]he)\b|♀'}
spoken = lambda e: ' '.join(''.join(e.itertext()).split())


def grid(table):
    """A table as rows of cells, where a cell that spans several rows or columns stands in each of them. And how many rows are headings."""
    rows, heads, open_ = [], 0, {}
    for tr in table.iter('tr'):
        row, c = [], 0
        for cell in [x for x in tr if x.tag in ('td', 'th')]:
            while c in open_: row.append(open_[c][0]); c += 1
            for _ in range(int(cell.get('colspan') or 1)):
                row.append(spoken(cell)); open_[c] = [spoken(cell), int(cell.get('rowspan') or 1)]; c += 1
        while c in open_: row.append(open_[c][0]); c += 1
        open_ = {k: [t, n - 1] for k, (t, n) in open_.items() if n > 1}
        rows.append(row)
    heads = sum(len(list(h.iter('tr'))) for h in table.iter('thead'))
    return rows, heads or 1


@functools.cache
def tables(source_id):
    path = f'{PAPERS}/xml/{source_id}.xml'
    if not os.path.exists(path): return []
    return [(re.sub(r'[\s.:|]+$', '', spoken(w.find('label'))) if w.find('label') is not None else '', *grid(t)) for w in ET.parse(path).getroot().iter('table-wrap') for t in w.iter('table')]


def headings(rows, heads, c):
    return ', '.join(dict.fromkeys(r[c] for r in rows[:heads] if c < len(r) and r[c]))


short = lambda s: re.sub(r'(?i)patients?|case|subject|\W', '', s.translate(DASH)).casefold()


@functools.cache
def lines(source_id, quote, where, label):
    """What the table says about one person, as pairs of a heading and a cell: the row of the person, or the cell under the person's name in a row
    that has a cell for each person. Empty when the place is not certain."""
    found = set()
    for name, rows, heads in tables(source_id):
        if name.lower() != where.lower(): continue
        mine = {c for r in rows[:heads] for c in range(1, len(r)) if label != 'NR' and short(r[c]) and short(r[c]) == short(label)}
        for r in rows[heads:]:
            if len(bare(quote)) < 4 or bare(quote) not in bare(''.join(r)) and bare(quote) not in bare(''.join(x for c, x in enumerate(r) if not c or x != r[c - 1])): continue
            found.add(tuple(x for c in mine if c < len(r) for x in (('The column of', label), (r[0], r[c]))) if mine else tuple((headings(rows, heads, c), x) for c, x in enumerate(r)))
    return found.pop() if len(found) == 1 else ()


def has(value, text, age=False):
    """A number or a word that stands in a text by itself, as it is printed there. An age in a sentence needs a word that says so beside it."""
    text = text.translate(DASH); value = value.translate(DASH)
    forms = [re.escape(value), *(w for w, n in SPELLED.items() if str(n) == value), *([f'{int(value):,}'] if value.isdigit() else [])]
    one = (r'(?<![\d.,])' if value[:1].isdigit() else r'(?<!\w)') + '(' + '|'.join(forms) + r')(?![.,]?\d)'
    m = re.search(one + r'(?=[ -]*(?:years?|y\b|yrs?\b))', text, re.I) or re.search(r'\b(?:age[ds]?|age of|at) ' + one, text, re.I) if age else re.search(one + r'(?![a-z])', text, re.I)
    return m[1] if m else ''


def years(age, text, words):
    """An age as the paper has it: in months where it does."""
    if printed := has(age, text, words): return printed
    months = str(round(float(age) * 12)) if re.fullmatch(r'\d+(\.\d+)?', age) else ''
    return f'{months} months' if months and float(age) < 4 and re.search(months + r'[ -]?m', text) else ''


NERVE = {'motor nerve conduction velocity': 'speed of the motor nerve (MNCV or MCV)', 'sensory nerve conduction velocity': 'speed of the sensory nerve (SNCV or SCV)', 'CMAP': 'size of the muscle’s response (CMAP)',
         'SNAP': 'size of the sensory response (SNAP)', 'distal latency': 'delay before the response (DL, DML or DTL)'}
SCALE = {'CMTNS': 'CMT neuropathy score (CMTNS)', 'CMTNSv2': 'CMT neuropathy score (CMTNS), version 2', 'CMTES': 'CMT examination score (CMTES)', 'CMTESv2': 'CMT examination score (CMTES), version 2', 'FDS': 'functional disability scale (FDS)'}
TESTED = {'people': 'people were', 'index patients': 'patients, one from each family, were', 'families': 'families were'}
KIN = {'father of patient 21': 'This is about the father of the first patient.', 'proband (adopted); mother of the other reported patient': 'This is about the mother in the paper.', "proband's son (her only biological child)": 'This is about the son in the paper.'}
OF = {'people': 'people', 'index patients': 'patients', 'families': 'families'}


def facts():
    """Every fact that could be asked about: whose, how the paper calls them, the kind, the sentence, what to look for in the paper, and the row."""
    called = {p['record_id']: p['individual_label'] for p in data('individuals')}
    for p in data('individuals'):
        who = p['record_id'], p['individual_label']
        if p['sex'] != 'NR': yield *who, 'sex', {'male': 'This person is a man or a boy.', 'female': 'This person is a woman or a girl.'}[p['sex']], SEX[p['sex']], p
        yield *who, 'age', 'The first signs of the disease came at age {}.', p['age_at_onset_years'], p
        yield *who, 'age', 'This person was examined at age {}.', p['age_at_exam_years'], p
        yield *who, 'age', 'This person died at age {}.', p['deceased_age'], p
    for w in data('walking'):
        who, fact, v = (w['record_id'], called[w['record_id']], 'walking'), w['fact'], w['value']
        if w['known_from'] != 'words': continue
        if fact == 'first steps' and v == 'at the age given': yield *who, 'This person took their first steps at age {}.', w['age_years'], w
        if fact == 'first steps' and v == 'never walked': yield *who, 'This person has never walked.', r'(?i)never walked', w
        if fact == 'how they walk' and v == 'without an aid': yield *who, 'This person walks without a stick, a frame or a wheelchair.', r'(?i)\b(independent\w*|without [\w ]*(aids?|devices?|support)|unaided|ambulatory)\b', w
        if fact == 'how they walk' and v == 'wheelchair or bed': yield *who, 'This person no longer walks.', r'(?i)\b(wheel ?-?chair\w*|lost ambulation|bed-?ridden|non-?ambula\w+)\b', w
        if fact == 'a wheelchair since': yield *who, 'This person has needed a wheelchair, or could no longer walk, since age {}.', w['age_years'], w
        if fact == 'foot or ankle surgery' and v == 'yes': yield *who, 'This person had surgery on the feet or ankles.', r'(?i)\b(surg\w+|operat\w+|tendon release|osteotomy|arthrodesis|lengthening)', w
        if fact == 'braces' and v == 'yes': yield *who, 'This person wears or wore leg braces. (Papers also call them orthoses, orthotics or AFOs.)', r'(?i)\b(orthos\w+|orthotic\w*|AFOs?|brace\w*|splint\w*)\b', w
    for s in data('scores'): yield s['record_id'], called[s['record_id']], 'number', f'On the {SCALE.get(s["scale"], s["scale"])}, this person has {{}} points.', s['value'], s
    for n in data('electrophysiology'):
        if n['measure'] not in NERVE or n['value_number'] == 'NR' or 'unspecified' in n['nerve']: continue
        side, more = '' if n['side'] == 'NR' else n['side'] + ' ', ''.join(f', {n[k]}' for k in ('stimulation_site', 'segment') if n[k] != 'NR')
        yield n['record_id'], called[n['record_id']], 'number', f'In a test of the {side}{n["nerve"]} nerve{more}, the {NERVE[n["measure"]]} was {{}}{"" if n["unit"] == "NR" else " " + n["unit"]}.', n['value'], n
    for c in data('cohorts'):
        if c['n_tested'] != 'NR' and c['n_tested_unit'] in TESTED: yield c['cohort_id'], 'NR', 'tested', f'{{}} {TESTED[c["n_tested_unit"]]} tested.', c['n_tested'], c | {'quote': c['quote_tested'], 'column': 'quote_tested'}
        if c['n_nefl'] not in ('NR', '0') and c['n_nefl_unit'] in TESTED: yield c['cohort_id'], 'NR', 'tested', f'{{}} of the {OF[c["n_nefl_unit"]]} who were tested had a change in the NEFL gene, which causes CMT2E.', c['n_nefl'], c | {'quote': c['quote_nefl'], 'column': 'quote_nefl'}


def sentence(quote): return not re.search(r' ; |\||•|;.*;.*;', quote) and len(re.findall(r'\b[a-z]{2,}\b', quote)) >= 6


def questions():
    """The facts with the words of the paper beside them. What a table says about a person comes as pairs of a heading and a cell."""
    out, relation = [], {p['record_id']: p['relationship'] for p in data('individuals')}
    for about, label, kind, words, value, row in facts():
        if value in ('NR', '') or row['quote'] == 'NR': continue
        at, source_id = place(row, row.get('column', 'quote')), row.get('source_id') or about.rsplit('-', 1)[0]
        if not at or 'supplementary file' in at[0]: continue
        prose = sentence(row['quote'])
        if prose: value = value.replace('(M|', '(').replace('(F|', '(')   # one letter by itself is a family or a figure there
        if '{}' not in words: look = lambda t: m[0] if (m := re.search(value, t.translate(DASH))) else ''
        elif re.search(r'\bage \{\}', words): look = lambda t: years(value, t, prose)
        else: look = lambda t: has(value, t)
        shown = [['', row['quote']]] if prose else [list(x) for x in lines(source_id, row['quote'], at[0], label) if x[1]]
        hits = [k for k, (_, x) in enumerate(shown) if look(x)]
        if 'age {}' in words and not prose: hits = [k for k in hits if re.search(r'(?i)age|onset|year|\by', ' '.join(shown[k]))]
        if kind == 'number' and not prose and (nerve := row.get('nerve')) and nerve not in ' '.join(shown[k][0] for k in hits).lower(): continue   # a heading such as U helps nobody
        if not prose: hits = [k for k in hits if len(shown[k][1]) < 200]   # nobody should have to search a long cell
        if len(hits) > 1 and kind == 'number' and not prose: hits = [k for k in hits if any(w in shown[k][0].lower() for w in re.findall(r'\w{4,}', words.lower()))] or hits   # not an age that happens to be the same number
        if not 0 < len(hits) < 3 or not prose and not all(shown[k][0] for k in hits): continue
        mark = look(shown[hits[0]][1])
        said = re.sub(r'\bage \{\}', mark + ' of age', words) if mark.endswith('months') else words.format(value)
        hint = 'The Achilles tendon, or heel cord, is at the back of the ankle.' if re.search(r'(?i)achilles|heel cord', shown[hits[0]][1]) and 'surgery' in words else ''
        out.append({'about': about, 'hint': hint, 'kind': kind, 'says': said, 'value': value if '{}' in words else words, 'who': f'In the paper this is person number {label}. That is not an age.' if label.isdigit() else f'The paper calls this person “{label}”.' if label != 'NR' else KIN.get(relation.get(about, ''), ''), 'place': at[0], 'link': at[1], 'shown': shown, 'hits': hits, 'mark': mark})
    return out


def asked(): return json.load(open(FILE, encoding='utf-8'))


def in_order(every):
    """One kind of fact after the other, and within a kind every paper once before one comes again. Chance decides the rest."""
    mixed, turn, piles = sorted(every, key=lambda q: hashlib.sha256((q['about'] + q['says']).encode()).hexdigest()), collections.Counter(), collections.defaultdict(list)
    for q in mixed:
        one = q['kind'], q['about'].rsplit('-', 1)[0]
        piles[q['kind']].append((turn[one], len(piles[q['kind']]), q)); turn[one] += 1
    piles = [iter([q for _, _, q in sorted(piles[k], key=lambda x: x[:2])]) for k in ('age', 'walking', 'number', 'tested', 'sex')]
    out = []
    while any(left := [q for pile in piles if (q := next(pile, None))]): out += left
    return out


same = lambda q: (q['about'], q['says'])


def in_place(before, every):
    """The questions of before, each in its place for as long as its fact is there, because people have answered them by their number. Where one has
    dropped out, the next fact in the order above takes its place."""
    now, spare = {same(q): q for q in every}, [q for q in in_order(every) if same(q) not in {same(b) for b in before}]
    return [now[same(q)] if same(q) in now else spare.pop(0) for q in before] + spare[:max(0, ASKED - len(before))]


if __name__ == '__main__':
    before, every = asked()['questions'], questions(); out = in_place(before, every)
    with open(FILE, 'w', encoding='utf-8') as f: f.write(f'{{"facts_that_fit_the_rule": {len(every)}, "questions": [\n' + ',\n'.join(json.dumps(q, ensure_ascii=False) for q in out) + '\n]}\n')
    print(f'accuracy/quick-check.json: {len(out)} questions, from {len({q["about"].rsplit("-", 1)[0] for q in out})} papers. The rule finds {len(every)} facts:', dict(collections.Counter(q['kind'] for q in every)))
    for n, (q, new) in enumerate(zip(before, out), 1):
        if same(q) != same(new): print(f'question {n} is new, because this no longer fits the rule: {q["about"]}, {q["says"]}')
