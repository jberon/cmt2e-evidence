"""Shared by the scripts in this folder: where the files are, how tables are read and written, and how people are counted."""
import collections, csv, datetime, functools, os, re, statistics

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# The ways the papers print a nerve response that was looked for and not found. "- (diminished)" stands in one paper for a speed or a latency that could not
# be measured: its text says that no response was recorded there.
ABSENT = {'a', 'nr (no response)', 'nr (non-reactive)', 'no response', 'absent', '- (absent)', 'nonresponsive', 'unexcitable',
          'no excitability', 'not recordable', 'not measurable', 'no recordable responses', 'did not show sensory responses',
          'no conduction', 'not reproducible', '- (diminished)', '0'}


# The exons of NM_006158.5 on chromosome 8, build GRCh38: the last coding base of each, and what to take a coding position from to get
# the place on the chromosome. The gene runs backwards, so the chromosome has the paired letter.
EXONS, PAIR = ((1044, 24956516), (1169, 24955350), (1489, 24954965), (1632, 24954442)), dict(zip('ACGT', 'TGCA'))


CODE = dict(zip((a + b + c for a in 'TCAG' for b in 'TCAG' for c in 'TCAG'), 'FFLLSSSSYY**CC*WLLLLPPPPHHQQRRRRIIIMTTTTNNKKSSRRVVVVAAAADDEEGGGG'))


# The fundraiser of Team Julia, linked on the web page and in README.md. It moves to a new address every October: change it here and there.
JULIA = 'https://give.cmtausa.org/campaign/847294/donate'

# The DOI that stands for every version. Zenodo makes a new one for each release on GitHub, and this one always leads to the newest.
DOI = '10.5281/zenodo.25584001'

# The day of the last search with new_papers.py. The web page, README.md and METHODS.md name it.
SEARCHED = '2026-12-23'
GNOMAD, GNOMAD_READ = 807162, '29 December 2026'   # the people in version 4.1.2, and the day on which it was read
SEARCHED_ON = datetime.date.fromisoformat(SEARCHED).strftime('%d %B %Y').lstrip('0')


MAKER = 'the maker of this dataset, who is not a clinician'   # how human-check.csv calls the maker


def checked():
    """What people said of each fact that they compared with its paper, by record and fact. A fact that two people checked counts once: as wrong if one
    of them says so, and otherwise as right if one of them does."""
    said = collections.defaultdict(set)
    for r in read('accuracy', 'human-check.csv'): said[r['about'], r['fact']].add(r['answer'])
    return {fact: next(v for v in ('wrong', 'right', 'unsure') if v in answers) for fact, answers in said.items()}


WORD = 'no one two three four five six seven eight nine ten eleven twelve'.split()
word = lambda n: WORD[n] if n < len(WORD) else f'{n:,}'


@functools.cache
def by_people():
    """The single facts that people have compared with the papers, how many matched, how many records they have checked as a whole, and the sentences
    that say so. These are checks by people. The checks by script, that every quote stands in its paper for example, are something else."""
    n = collections.Counter(checked().values()); facts = sum(n.values()); checkers = {r['checked_by'] for r in read('accuracy', 'human-check.csv')}; crowd = len(checkers)
    who = 'The maker of this dataset has' if checkers == {MAKER} else 'A person has' if crowd == 1 else f'{word(crowd).capitalize()} people have'
    named = who.replace('dataset has', 'dataset, who is not a clinician, has'); lay = '' if any(not c.endswith('not a clinician') for c in checkers) else 'No clinician or geneticist has reviewed the data yet.'
    parts = [f"{n['right']} matched", {0: 'none was wrong', 1: '1 was marked as not matching'}.get(n['wrong'], f"{n['wrong']} were marked as not matching")] + ([f"{n['unsure']} could not be judged"] if n['unsure'] else [])
    whole = sum(p['verified'] == 'yes' for p in data('individuals')); records = many(whole, 'whole record') if whole else ''
    unread = f'A person has checked {records} so far' if whole else 'Whole records have not been checked by a person yet'
    how = ', and all of them matched' if n['right'] == facts else f": {', '.join(parts[:-1])}{',' if len(parts) > 2 else ''} and {parts[-1]}"
    return {'crowd': crowd, 'facts': facts, 'right': n['right'], 'wrong': n['wrong'], 'unsure': n['unsure'], 'whole': whole, 'who': who, 'warns': f"AI read the papers, and {who[0].lower() + who[1:]} checked {facts} facts{records and ' and ' + records} so far.", 'says': f'{named} compared {facts} facts with the words of the papers so far{how}.',
            'lay': lay, 'short': f"{named} compared {facts} facts with the papers, and {'all of them' if n['right'] == facts else n['right']} matched. {unread}.", 'unread': unread}


# The two checks for which mistakes had been hidden among the facts: how many facts there were besides those, how many mistakes, and how many of them the checkers found.
# accuracy/README.md tells how each was done, and guides.py holds it to these numbers.
SENTENCES, VALUES = (4110, 175, 167), (1575, 85, 84)
AGAIN = 74, 27, 23   # what the re-reading of every record for version 0.32.0 listed: mismatches, how many of them were larger, and points that it could not settle. METHODS.md (11) says what became of them
UNDONE, FURTHER = 3, 24   # scores that a paper marks as not done and that had been stored as scores; values about people that went further than their paper, 2 with N98S and 22 of everyone else


@functools.cache
def well_read():
    """What the first two readings had left out of the plain facts of a person, and what the later checks found. The web page says that no two readings gave different numbers, so this stops when two do."""
    log, figures = read('accuracy', 'adjudication-log.csv'), lambda words: sorted(re.findall(r'\d+(?:\.\d+)?', words))
    if two := [d['record_id'] for d in log if d['field'] in ('age_at_onset_years', 'age_at_exam_years', 'scale_value') and 'NR' not in (d['pass_a'], d['pass_b']) and figures(d['pass_a']) != figures(d['pass_b'])]: raise SystemExit(f'well_read(): two readings gave different numbers for {", ".join(two)}, and the page says that none did')
    # One of the readings had put the two ages at onset that differ in the column for words, and the one sex is only in a supplementary file that was read later. So only the ages at the examination had been missed.
    missed = {field: len({d['record_id'] for d in log if d['field'] == field and 'NR' in (d['pass_a'], d['pass_b'])}) for field in ('sex', 'age_at_onset_years', 'age_at_exam_years')}
    if (missed['sex'], missed['age_at_onset_years']) != (1, 2): raise SystemExit('well_read(): another sex or age at onset was left out by one reading, so the sentence about the first two readings needs a new look')
    wrong = [r for r in read('accuracy', 'statement-check.csv') if r['judged'] == 'wrong']
    return {'examined': missed['age_at_exam_years'], 'sentences': SENTENCES, 'wrong': len(wrong), 'silent': sum(r['sentence'].startswith('The paper does not give') for r in wrong), 'values': VALUES, 'undone': word(UNDONE), 'further': FURTHER, 'again': AGAIN[0]}


@functools.cache
def coding():
    """The coding letters of NEFL, c.1 to c.1632 of NM_006158.5."""
    with open(os.path.join(ROOT, 'tools', 'maps', 'NM_006158.5_cds.txt')) as f: return ''.join(x.strip() for x in f if not x.startswith('>'))


def read(*path):
    with open(os.path.join(ROOT, *path), newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))


def data(name):
    return read('data', name + '.csv')


def write(path, rows, columns=None):
    with open(os.path.join(ROOT, path), 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, columns or list(rows[0]), quoting=csv.QUOTE_ALL, lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def save(path, lines):
    with open(os.path.join(ROOT, path), 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines).rstrip('\n') + '\n')


def number(x):
    """The value as a number, or None if the paper printed anything else."""
    return float(x) if re.fullmatch(r'-?\d+(\.\d+)?', (x or '').strip()) else None


def arm_speed(p):
    """Motor speed in the arm as the lists of people show it, for a row of analysis.csv: the median nerve, or the ulnar nerve where the median gave no number, or an arm nerve that the paper does not name. That a nerve gives no response is
    the worst result there is, so it is said, and so is a range."""
    printed = lambda nerve: next((re.sub(r'\s*–\s*', ' to ', e['value']) for e in data('electrophysiology') if (e['record_id'], e['nerve'], e['measure']) == (p['record_id'], nerve, 'motor nerve conduction velocity')), '')
    def of(nerve):
        v = p[f'{nerve}_motor_velocity_m_s']
        return printed(nerve) if v == 'in words or a range' else {'NR': '', 'absent': 'no response'}.get(v, v)
    median, ulnar, unnamed = of('median'), of('ulnar'), printed('upper limb (unspecified)')
    if not median and not ulnar: return unnamed and f'{unnamed} (nerve not named)'
    if not ulnar or ulnar == median or median not in ('', 'no response'): return median
    return f'{median} (median), {ulnar} (ulnar)' if median else f'{ulnar} (ulnar)'


# How far a score of a prediction program counts as evidence for (PP3) or against (BP4) a change that causes disease, as calibrated by Bergquist and
# colleagues (2025, PMC12208618, Table 1). Each level starts at its score, and a score is rounded as the scores in that table are.
LEVELS = {'alphamissense': (3, 1, ((.990, 'PP3 strong'), (.972, 'PP3 three points'), (.906, 'PP3 moderate'), (.792, 'PP3 supporting'), (.170, 'none'), (.100, 'BP4 supporting'), (.071, 'BP4 moderate'), (0, 'BP4 three points'))),
          'esm1b': (1, -1, ((24, 'PP3 strong'), (14, 'PP3 three points'), (12.2, 'PP3 moderate'), (10.7, 'PP3 supporting'), (6.4, 'none'), (3.2, 'BP4 supporting'), (-8.7, 'BP4 moderate'), (-99, 'BP4 three points')))}


def evidence(program, score):
    if number(score) is None: return 'NR'
    places, sign, levels = LEVELS[program]
    return next(name for start, name in levels if sign * round(number(score), places) >= start)


def plain(x, places=2):
    return 'NR' if x is None else f'{x:.{places}f}'.rstrip('0').rstrip('.') if '.' in f'{x:.{places}f}' else f'{x:.0f}'


def counted(person):
    """False for a row that repeats a person who already has a row from another paper."""
    return not person['duplicate_of'].startswith('PMC')


def may_repeat():
    """For each person who may be the same as someone else here: the records of those others that carry the same change. data/duplicates.csv says why."""
    who, out = {p['record_id']: p for p in data('individuals')}, {}
    for d in data('duplicates'):
        if not d['verdict'].startswith('cannot tell'): continue
        sides = d['first_records'].split('; '), d['second_records'].split('; ')
        for mine, others in (sides, sides[::-1]):
            for i in mine:
                if who[i]['duplicate_of'].startswith('possible'): out.setdefault(i, []).extend(o for o in others if who[o]['variant_id'] == who[i]['variant_id'] and counted(who[o]) and o not in out[i])
    return out


@functools.cache
def not_tested():
    """People whom a paper counts with the change although it says that it did not test them."""
    return {t['record_id'] for t in data('family_trees') if t['tested'] == 'no' and t['record_id'] != 'NR'}


@functools.cache
def tally():
    """What is counted, by which rule. Every text that explains the counts takes them from here."""
    rows = data('individuals'); people = [p for p in rows if counted(p)]; many_ = lambda column, value: sum(p[column] == value for p in people); papers = lambda ps: len({p['source_id'] for p in ps})
    labs = data('models_and_therapies')
    return {'records': len(rows), 'papers': papers(rows), 'repeats': len(rows) - len(people), 'people': len(people), 'papers counted from': papers(people), 'with signs': many_('affected', 'yes'), 'without signs': many_('affected', 'no'),
            'health not known': many_('affected', 'NR'), 'may be repeats': sum(p['duplicate_of'].startswith('possible') for p in people), 'not tested': sum(p['record_id'] in not_tested() for p in people),
            'checked records': sum(p['verified'] == 'yes' for p in rows), 'laboratory entries': len(labs), 'laboratory papers': len({m['pmid'] for m in labs})}


def diseases():
    """For each person, the row of maps/disease_map.csv with the standard name closest to what the paper calls the disease."""
    names = {(m['source_id'], m['phenotype_reported']): m for m in read('tools', 'maps', 'disease_map.csv')}
    return {p['record_id']: names.get(('any', p['phenotype_reported'])) or names[p['source_id'], p['phenotype_reported']] for p in data('individuals')}


def middle(values, places=1):
    """Median, lowest and highest, and how many: '34 (20 to 55, n=12)'. With one or two values there is nothing in the middle, so they stand as they are."""
    if not values: return '—'
    if len(values) < 3: return f"{' and '.join(dict.fromkeys(plain(v, places) for v in sorted(values)))} (n={len(values)})"
    return f'{plain(statistics.median(values), places)} ({plain(min(values), places)} to {plain(max(values), places)}, n={len(values)})'


def url(source_id):
    return (f'https://pmc.ncbi.nlm.nih.gov/articles/{source_id}/' if source_id.startswith('PMC')
            else f'https://pubmed.ncbi.nlm.nih.gov/{source_id}/' if source_id.isdigit() else '')


@functools.cache
def letters():
    """Papers with the same first author and year are told apart by a letter. The letters are kept in a table, so that a paper does not lose the one that others may have cited. A preprint has no PubMed number, and short() says that it is one."""
    given, alike = read('tools', 'maps', 'paper_letters.csv'), collections.defaultdict(set)
    for r in data('sources') + data('models_and_therapies') + data('variant_literature') + data('cmt_counts') + read('screening', 'not-included.csv') + given:
        if r['pmid'].isdigit(): alike[r['first_author'], r['year']].add(r['pmid'])
    letter = {r['pmid']: r['letter'] for r in given}
    for (author, year), some in alike.items():
        if len(some) > 1 and (None in (known := [letter.get(p) for p in some]) or len(set(known)) < len(some)): raise SystemExit(f'letters(): {author} {year} is the name of {len(some)} papers ({", ".join(sorted(some))}). Give each its own letter in tools/maps/paper_letters.csv, and a new paper the next free one')
    return letter


def short(paper):
    """The short name of a paper, such as Kim 2022, from a row with its first author, its year and its PubMed number."""
    return f"{paper['first_author']} {paper['year']}{letters().get(paper['pmid'], '')}{' (preprint)' if paper.get('journal') == 'preprint' else ''}"


def link(source_id, text=None):
    return f'[{text or source_id}]({url(source_id)})' if url(source_id) else (text or source_id)


def star(x):
    """Markdown reads * as emphasis, and the short form of a stop codon ends in one."""
    return x.replace('*', '\\*').replace('|', '\\|')


def many(n, one, more=None):
    return f'{n:,} {one if n == 1 else more or one + "s"}'


# The columns that hold the words of a paper.
QUOTES = {t: ('quote',) for t in ('individuals', 'electrophysiology', 'scores', 'biopsies', 'blood_tests', 'strength', 'walking', 'group_results', 'published_counts', 'models_and_therapies', 'pictures')} | {
    'families': ('de_novo_quote', 'de_novo_basis_quote', 'segregation_quote', 'shared_ancestor_quote'), 'cohorts': ('quote_tested', 'quote_nefl')}


def read_in(row):
    """The papers that the quotes of a row can come from. For a family that is any paper that describes it."""
    if 'evidence_source' in row: return (re.search(r'PMC\d+', row['evidence_source'])[0] if 'PMC' in row['evidence_source'] else row['pmid'],)
    return (row.get('source_id') or row['record_id'].rsplit('-', 1)[0], *(i for i in row.get('also_reported_in', 'NR').split('; ') if i != 'NR'))


def quoted():
    """Every quote in the tables, once: (the papers that it can come from, the quote)."""
    return list(dict.fromkeys((read_in(r), r[c]) for table, columns in QUOTES.items() for r in data(table) for c in columns if r[c].strip() not in ('', 'NR')))


@functools.cache
def places(): return {(r['source_id'], r['quote']): (r['place'], r['link']) for r in data('quote_places')}


def place(row, column='quote'):
    """Where a quote of a row stands in its paper, as (place, link). Nothing if the row has no quote there."""
    return next((places()[i, row[column]] for i in read_in(row) if (i, row[column]) in places()), None)
