"""Checks on what the numbers mean. check.py runs them with the others; alone they take a few seconds: python3 tools/check_meaning.py

An outside audit of version 0.21.0, on 25 December 2026, found numbers that were right and easy to misread: a score without its version, an age that
only some of the people have, a nerve speed without the age at the test, a person who may be in twice. These checks keep that from coming back. They
count again from the tables as the papers were read into them, and compare the result with what the pages print."""
import collections, functools, glob, html, json, os, re, statistics, sys
import xml.etree.ElementTree as ET
from common import ROOT, by_people, data, number, read, tally
from make_places import PAPERS, bare
from make_summaries import REVIEW, ages, behind, counting, nerve, remark, reviewed_onset, severity, when, with_age, without_doubtful

ROWS, SCORES, KNOWN = data('individuals'), data('scores'), {p['record_id']: p for p in data('analysis')}
IDS, CHANGE = {p['record_id'] for p in ROWS}, {v['variant_id']: v['protein_short'] for v in data('variants')}
PEOPLE = {p['record_id']: p for p in ROWS if p['duplicate_of'] not in IDS}   # everyone once: a sure repeat names the record that counts
ONSET = {m['wording']: m for m in read('tools', 'maps', 'analysis_groups.csv') if m['column'] == 'onset_text'}
SPEEDS = ('median_motor_velocity_m_s', 'ulnar_motor_velocity_m_s')
paper_of = lambda record_id: record_id.rsplit('-', 1)[0]
figures = lambda words: [float(x) for x in re.findall(r'\d+(?:\.\d+)?', words)]


def groups():
    """The groups of people that the pages give numbers for: everyone, and the people with each change. Each comes with its rows of analysis.csv."""
    out = collections.defaultdict(list)
    for i, p in PEOPLE.items():
        for name in ('everyone', CHANGE.get(p['variant_id'])): out[name].append(i)
    out.pop(None, None)
    return [(name, some, [KNOWN[i] for i in some]) for name, some in out.items()]


GROUPS = groups()


def summed_up(values):
    """The numbers that have to stand for these values: median, lowest, highest and how many. One or two values stand as they are."""
    tenth = lambda v: float(f'{v:.1f}')
    if len(values) < 3: return [*dict.fromkeys(map(tenth, sorted(values))), len(values)][:3 * bool(values)]
    return [*map(tenth, (statistics.median(values), min(values), max(values))), len(values)]


# ---------------------------------------------------------------- the scores and their versions
@functools.cache
def tables(source_id):
    """The tables of a paper, by their number, as rows of cells. A cell that spans rows or columns stands in each of them."""
    out = {}
    for wrap in ET.parse(f'{PAPERS}/xml/{source_id}.xml').iter('table-wrap'):
        held = {}
        for r, row in enumerate(wrap.iter('tr')):
            c = 0
            for cell in row:
                while (r, c) in held: c += 1
                deep, wide = (int(cell.get(span) or 1) for span in ('rowspan', 'colspan'))
                held |= {(r + down, c + right): ' '.join(''.join(cell.itertext()).split()) for down in range(deep) for right in range(wide)}
                c += wide
        name = wrap.find('label')
        if held and name is not None: out[bare(''.join(name.itertext())).rstrip('.:').casefold()] = [[held.get((r, c), '') for c in range(max(c for _, c in held) + 1)] for r in range(max(r for r, _ in held) + 1)]
    return out


@functools.cache
def supplement(source_id, name):
    """The lines of a supplementary file, each as its cells."""
    with open(f'{PAPERS}/supplementary/{source_id}__{name}.txt', encoding='utf-8') as f:
        return [line.rstrip('\n').split('\t') if '\t' in line else re.split(r'\s{2,}', line.strip()) for line in f]


def under(rows, row, column):
    """The cells of a row that stand under a heading. The lines of a supplement can lack a cell on the left, so places are counted from the right,
    and a heading can run over several lines, so its last word is enough."""
    out = []
    for n, cells in enumerate(rows):
        if len(cells) < 2 or bare(row) not in map(bare, cells[:2]): continue
        for above in reversed(rows[:n]):
            places = [len(above) - c for c, cell in enumerate(above) if bare(cell) in (bare(column), bare(column.split()[-1]))]
            if places: out += [cells[-p] for p in places if p <= len(cells)]; break
    return out


def printed(r):
    """What the paper has in the table, row and column that where_printed names. For a score in a sentence, the value if it stands there with the name
    of the scale. None where the paper is not in papers/."""
    if not os.path.exists(f"{PAPERS}/xml/{paper_of(r['record_id'])}.xml"): return None
    place = re.fullmatch(r'(?:the supplementary file (\S+)|(Table \S+)), row “(.+)”, column “(.+)”', r['where_printed'])
    if not place: return [r['value'] for sentence in re.split(r'(?<=\.) ', r['quote']) if r['scale'] in sentence and r['value'] in re.findall(r'\d+', sentence)]
    file, table, row, column = place.groups()
    cells = under(supplement(paper_of(r['record_id']), file) if file else tables(paper_of(r['record_id'])).get(bare(table).casefold(), []), row, column)
    return [bare(cell.split('→')[r['visit'] == 'one year later'] if '→' in cell else cell) for cell in cells]


def cited(source_id):
    """What a paper's list of references has on the CMT neuropathy score."""
    return [words for ref in ET.parse(f'{PAPERS}/xml/{source_id}.xml').iter('ref') if 'neuropathy score' in (words := ' '.join(' '.join(ref.itertext()).split())).lower()]


def evidence_fails(r):
    """Whether the words or the reference that version_evidence names are not in the paper."""
    said, home = r['version_evidence'], paper_of(r['record_id'])
    with open(f'{PAPERS}/full/{home}.txt', encoding='utf-8') as f: whole = bare(f.read())
    if any(bare(words) not in whole for words in re.findall('“(.+?)”', said)): return True
    author = re.search(r'the paper cites (\w+) (\d{4})', said)
    return bool(cited(home)) if 'gives no reference' in said else bool(author) and not any(author[1] in words and author[2] in words for words in cited(home))


def scores():
    found = [(r, got) for r in SCORES if (got := printed(r)) is not None]
    if found:
        yield f'scores.csv: every score stands in the table, row and column that where_printed names, or in the sentence ({len(found)} looked up)', [(r['record_id'], r['scale'], r['value'], r['where_printed'], got) for r, got in found if got != [r['value']]]
        yield 'scores.csv: what version_evidence says of a paper is so', sorted({(paper_of(r['record_id']), r['version_evidence']) for r, _ in found if evidence_fails(r)})
    places = {(q['source_id'], q['quote']): q['place'] for q in data('quote_places')}
    yield 'scores.csv: where_printed is the place that quote_places.csv has', [(r['record_id'], r['scale'], r['where_printed'], place) for r in SCORES if not r['where_printed'].startswith(place := places.get((paper_of(r['record_id']), r['quote']), 'nowhere'))]
    fits = {('2', 'The paper names it: “'): {'CMTNSv2', 'CMTESv2', 'CMTES'}, ('not named', 'Not named'): {'CMTNS'}, ('no versions', 'NR'): {'FDS', 'CMTPedS'}}
    yield 'scores.csv: a score has a version only if its paper names one', [(r['record_id'], r['scale'], r['version_printed'], r['version_evidence']) for r in SCORES
                                                                          if not any(r['version_printed'] == version and r['version_evidence'].startswith(start) and r['scale'].split(' part: ')[0] in scales for (version, start), scales in fits.items())]
    of, bad = lambda i, *scales: [(r['value'], {'CMTNS': 'not named'}.get(r['scale'], r['scale'])) for r in SCORES if r['record_id'] == i and r['scale'] in scales], []
    for i, p in KNOWN.items():
        if [(p['cmtns'], p['cmtns_version'])] != (of(i, 'CMTNSv2', 'CMTNS') or [('NR', 'NR')]): bad.append((i, 'CMTNS', p['cmtns'], p['cmtns_version']))
        if [(p['fds'], 'FDS')] != (of(i, 'FDS') or [('NR', 'FDS')]): bad.append((i, 'FDS', p['fds']))
    yield 'analysis.csv has every CMT neuropathy score with its version, and every disability score, zeros too', bad
    bad = []
    for name, some, them in GROUPS:
        second, unnamed = (sorted(float(r['value']) for r in SCORES if r['record_id'] in some and r['scale'] == scale) for scale in ('CMTNSv2', 'CMTNS'))
        if figures(severity(them)) != summed_up(second) + ((unnamed if len(unnamed) < 7 else [unnamed[0], unnamed[-1]]) + [len(unnamed)]) * bool(unnamed): bad.append((name, severity(them)))
    yield 'no middle value mixes the versions of the CMT neuropathy score, and scores without a version stand apart', bad


# ---------------------------------------------------------------- what the papers do not say
def began(p):
    """How a paper gives the age when it began: one, range, word or none. With the age, if it is one."""
    if (age := number(p['age_at_onset_years'])) is not None: return 'one', age
    words = ONSET.get(p['onset_text'], {}); low, high = (words.get(c, 'NR') for c in ('onset_min_years', 'onset_max_years'))
    return ('one', float(low)) if low == high != 'NR' else ('range' if low != 'NR' else 'word' if words.get('group', 'NR') != 'NR' else 'none', None)


def onset():
    bad, silent, narrow = [], [], []
    for name, some, them in GROUPS:
        ways = collections.defaultdict(list)
        for i in some:
            if PEOPLE[i]['affected'] == 'yes': (way := began(PEOPLE[i])); ways[way[0]].append(way[1])
        n, rest, told, words = sum(map(len, ways.values())), [len(ways[way]) for way in ('range', 'word', 'none')], ages(them), ' '.join(when(them))
        if n and figures(told) != summed_up(ways['one']) + [k for k in rest if k] * (n > rest[2]): bad.append((name, told))
        wanted = {'a range': rest[0], 'only a word': rest[1], 'not say': rest[2], 'median': len(ways['one']) > 2 and len(set(ways['one'])) > 1}
        if any((phrase in words) != bool(k) for phrase, k in wanted.items()): silent.append((name, words))
        if name == 'everyone' or n < 1: continue
        other, note = collections.Counter(p['onset_is_of'] for p in them if p['onset_is_of'] not in ('NR', 'a neuropathy')), ' '.join(behind(them))
        (home, most), = collections.Counter(p['paper'] for p in them).most_common(1)
        if any(illness not in note or k > 1 and not {k} & set(figures(note)) and f'all {k}' not in note for illness, k in other.items()): narrow.append((name, dict(other), note))
        if most > 2 and 2 * most > len(some) and home not in note: narrow.append((name, home, most, note))
    unsure = {i for i, p in PEOPLE.items() if p['duplicate_of'].startswith('possible')} | {t['record_id'] for t in data('family_trees') if t['tested'] == 'no'}
    sure = {name: summed_up([age for i in some if i not in unsure and PEOPLE[i]['affected'] == 'yes' and (age := began(PEOPLE[i])[1]) is not None]) for name, some, _ in GROUPS}
    by = {name: them for name, _, them in GROUPS}; told = figures(re.sub('N98S|T88P', '', without_doubtful(by['everyone'], by).split('the median')[1]))
    yield 'the middle ages without those who may be in twice or were not tested are right', [] if told == sure['everyone'] + sure['N98S'] + sure['T88P'] else [told]
    yield 'beside every middle age stands for how many people the papers give a range, only a word, or nothing', bad
    yield 'the words on when it began leave nobody out', silent
    yield 'the page of a change says what illness began, where that was not simply a neuropathy, and when most of its people come from one paper', narrow


def reviewed():
    """The 2017 review pooled papers that could not be read here. Where it knew an earlier or a later beginning, the page of a change says so."""
    counts, decade, silent = data('published_counts'), lambda age: int(age // 10) + 1, []
    if os.path.exists(f'{PAPERS}/xml/{REVIEW}.xml'):
        pooled, held = {row[0]: [c.replace('–', '-').strip('-') for c in row[9:11]] for row in tables(REVIEW)['table2']}, lambda r: ['-'.join(dict.fromkeys(r[c] for c in ('onset_first_decade', 'onset_last_decade'))).replace('NR', ''), r['onset_by_age_3'].replace('NR', '')]
        yield 'published_counts.csv has the decades of onset that the review prints', [(r['protein_short'], held(r), pooled.get(r['variant_as_printed'])) for r in counts if pooled.get(r['variant_as_printed']) != held(r)]
    by = {name: them for name, _, them in GROUPS}
    for r in counts:
        here = [float(p[c]) for p in by.get(r['protein_short'], []) for c in ('onset_min_years', 'onset_max_years') if p[c] != 'NR']; said = ' '.join(reviewed_onset(r['protein_short'], by.get(r['protein_short'], [])))
        new = r['onset_last_decade'] != 'NR' and (not here or decade(min(here)) > int(r['onset_first_decade']) or decade(max(here)) < int(r['onset_last_decade']))
        if new != bool(said) or new and r['onset_by_age_3'] != 'NR' and 'by age 3' not in said: silent.append((r['protein_short'], said))
    yield 'where the review knew an earlier or later beginning than the papers here, the page of a change says so', silent


def nerve_tests():
    tested, bad = collections.defaultdict(set), []
    for e in data('electrophysiology'): tested[e['record_id'], e['study_number']].add(number(e['age_at_study_years']))
    for name, some, them in GROUPS:
        for column in SPEEDS:
            age = {i: tested[i, KNOWN[i]['nerve_study_used']] - {None} for i in some if KNOWN[i][column] != 'NR'}
            age = {i: test for i, test in age.items() if all(years >= 5 for years in test or {number(PEOPLE[i]['age_at_exam_years'])} - {None})}   # small children are left out
            speeds = {i: v for i in age if (v := number(KNOWN[i][column])) is not None}; dated = [v for i, v in speeds.items() if age[i]]; unknown, none = len(speeds) - len(dated), sum(KNOWN[i][column] == 'absent' for i in age)
            told, only = nerve(them, column), with_age(them, column)
            want = summed_up(list(speeds.values())) + [unknown] * (0 < unknown < len(speeds)) + [k for k in (none, len(age) - len(speeds) - none) if k]
            if figures(told) != want or ('no test age' in told) != bool(unknown) or figures(only) != (summed_up(dated) if 0 < len(dated) < len(speeds) else []): bad.append((name, column, told, only))
    yield 'beside every nerve speed stands for how many people the age at the test is missing, and what the speed is without them', bad


# ---------------------------------------------------------------- who is counted
def counts():
    trees, labs, pairs = data('family_trees'), data('models_and_therapies'), [d for d in data('duplicates') if d['verdict'].startswith('cannot tell')]
    sides = [(d['first_records'].split('; '), d['second_records'].split('; ')) for d in pairs]
    signs, papers = collections.Counter(p['affected'] for p in PEOPLE.values()), lambda some: len({p['source_id'] for p in some})
    maybe, untested = [i for i, p in PEOPLE.items() if p['duplicate_of'].startswith('possible')], [t['record_id'] for t in trees if t['tested'] == 'no' and t['record_id'] in PEOPLE]
    in_one_paper = sum(len({paper_of(i) for i in a + b}) == 1 for a, b in sides); n = len(PEOPLE)
    want = {'records': len(ROWS), 'papers': papers(ROWS), 'repeats': len(ROWS) - n, 'people': n, 'papers counted from': papers(PEOPLE.values()), 'with signs': signs['yes'], 'without signs': signs['no'], 'health not known': signs['NR'],
            'may be repeats': len(maybe), 'not tested': len(untested), 'checked records': sum(p['verified'] == 'yes' for p in ROWS), 'laboratory entries': len(labs), 'laboratory papers': len({m['pmid'] for m in labs})}
    yield 'the counts of records, people and papers follow from the tables', [(what, k, tally().get(what)) for what, k in want.items() if tally().get(what) != k]
    steps = [len(ROWS), n, signs['yes'], *[n - 1] * (in_one_paper + len(untested)), n - len(maybe)]
    yield 'the table of ways to count has them all', [] if [k for _, k in counting()] == steps else [counting(), steps]
    summary = data('variant_summary'); total = lambda name, column: sum(int(s[column]) for s in summary if s['protein_change'] == name)
    yield 'the people of each change, and those who may be in twice, add up', [(name, len(some)) for name, some, _ in GROUPS if name != 'everyone' and (total(name, 'people'), total(name, 'possible_repeats')) != (len(some), sum(i in maybe for i in some))]

    others = {i: set(p['possible_repeat_of'].split('; ')) - {'NR'} for i, p in KNOWN.items()}; want = collections.defaultdict(set)
    for a, b in sides:
        for mine, theirs in ((a, b), (b, a)):
            for i in set(mine) & set(maybe): want[i] |= {o for o in theirs if KNOWN[o]['variant_id'] == KNOWN[i]['variant_id']}
    yield 'whoever may be in twice is marked, is still counted, and names everyone here it may be', [(i, sorted(others[i]), sorted(want[i])) for i in KNOWN if others[i] != want[i] or (KNOWN[i]['possible_repeat'] == 'yes') != (i in maybe) or i in maybe and not want[i]]
    yield 'a carrier whom the paper did not test is marked', [i for i, p in KNOWN.items() if (p['change_assumed'] == 'yes') != (i in untested)]
    pages = [html.unescape(open(p, encoding='utf-8').read()) for p in glob.glob(os.path.join(ROOT, 'docs', 'change', '*.html'))]
    beside = lambda i: ''.join(page.split(f'#/person/{i}"', 1)[1].split('</tr>')[0] for page in pages if f'#/person/{i}"' in page)
    yield 'the page of a change says so beside each of them', [(i, words) for i in [*maybe, *untested] for words in remark(KNOWN[i]) or ['nothing'] if words not in beside(i)]
    differs = lambda s: s['individuals_extracted'] != '0' and s['individuals_reported'] not in ('NR', s['individuals_extracted'])
    yield 'where a paper counts more or fewer people than are held from it, sources.csv says why', [(s['source_id'], s['individuals_reported'], s['individuals_extracted'], s['why_numbers_differ']) for s in data('sources') if differs(s) != (s['why_numbers_differ'] != 'NR')]

    facts = collections.Counter(i for i, _ in {(r['about'], r['fact']) for r in read('accuracy', 'human-check.csv')}); whole = sum(p['verified'] == 'yes' for p in ROWS)
    yield 'facts that a person checked, and records checked as a whole, are counted apart', [(i, p['facts_checked'], facts[i]) for i, p in KNOWN.items() if p['facts_checked'] != str(facts[i])] + [words for words in (by_people()['warns'],) if figures(words) != [by_people()['crowd']] * (by_people()['crowd'] > 12) + [sum(facts.values())] + [whole] * bool(whole)]


def not_used():
    outside, literature = {r['id']: r for r in read('screening', 'not-included.csv')}, data('variant_literature')
    yield 'a paper on people that could not be used says why, wherever a change lists it', [(r['protein_change'], r['source_id'], r['note'][:60]) for r in literature if r['kind'] == 'people, paper not readable here' and not r['note'].startswith('Not used here')]
    listed = {(r['variant_id'], r['source_id']) for r in literature}
    yield 'every change that such a paper names has it on its list', [(r['variant_id'], r['source_id']) for r in read('screening', 'variant_mentions.csv') if r['source_id'] in outside and (r['variant_id'], r['source_id']) not in listed]


def packets():
    """In the files for genetics software, an age belongs to the disease that the file names."""
    bad = []
    for path in glob.glob(os.path.join(ROOT, 'phenopackets', '*.json')):
        with open(path, encoding='utf-8') as f: packet = json.load(f)
        illness, disease = KNOWN[packet['id']]['onset_is_of'], packet.get('diseases', [{}])[0]
        if illness in ('NR', 'a neuropathy', 'a disease of muscle and nerve'): continue
        if illness not in packet['interpretations'][0]['summary'] or 'onset' in disease and 'spastic' not in disease['term']['label']: bad.append((packet['id'], illness, disease))
    yield 'no phenopacket gives a nerve disease the age at which only its other signs began', bad


def checks():
    """What must be true, and what is at fault, for each check."""
    for part in (scores, onset, reviewed, nerve_tests, counts, not_used, packets): yield from part()


if __name__ == '__main__':
    failed = 0
    for name, bad in checks():
        failed += bool(bad)
        print('FAIL ' if bad else 'PASS ', name, *(f'\n          {b}' for b in bad[:12]))
    sys.exit(1 if failed else 0)
