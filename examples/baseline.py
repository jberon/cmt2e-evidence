"""Is there a baseline for a trial in CMT2E? Counts again, from the public files and with other tools than the page itself used, who has a published value of what a study would measure:
https://jberon.github.io/cmt2e-evidence/#/baseline

Needs Python 3 with pandas. Run it: python3 baseline.py [folder that holds the whole dataset]
Without a folder it reads the newest files from the web. It prints one line for each measure, and says where it differs from data/baseline.csv and from the page.
It follows the same rules as the page, so it checks the counting and not the rules.
"""
import sys
import urllib.request
import pandas as pd

folder = sys.argv[1] if len(sys.argv) > 1 else 'https://raw.githubusercontent.com/jberon/cmt2e-evidence/main'
table = lambda name: pd.read_csv(f'{folder}/data/{name}.csv', dtype=str, na_values='NR', keep_default_na=False)
number = lambda column: pd.to_numeric(column, errors='coerce')

# ---------------------------------------------------------------- who counts: people with signs of the disease, each once
people = table('individuals'); repeats = people.duplicate_of.fillna('').str.startswith('PMC')
people = people[people.affected.eq('yes') & ~repeats].set_index('record_id')
people['change'] = people.variant_id.map(table('variants').set_index('variant_id').protein_short); people['exam'] = number(people.age_at_exam_years)


def rows(name, which, measure, age=None):
    """The rows of one table that hold a value, with the measure and the age at the test."""
    some = table(name); some = some[which(some) & some.record_id.isin(people.index)]
    return pd.DataFrame({'person': some.record_id, 'measure': measure if isinstance(measure, str) else measure(some), 'age': number(some[age]) if age else float('nan'), 'later': some.visit.eq('one year later') if name == 'scores' else False})


# ---------------------------------------------------------------- the values, straight from the tables that were read from the papers
score = {'CMTPedS': 'peds', 'CMTNS': 'cmtns', 'CMTNSv2': 'cmtns', 'CMTES': 'cmtes', 'CMTESv2': 'cmtes', 'FDS': 'fds'}
part = {'strength': 'grip|plantarflexion|dorsiflexion', 'arms': 'Dexterity|Peg', 'legs': ': gait|long jump', 'balance': ': balance', 'mobility': 'walk test'}   # parts of the score for children. Pinprick and vibration sense belong to none of the measures
ages = lambda *facts: lambda t: t.fact.isin(facts) & number(t.age_years).notna()
steps = table('walking').query('fact == "first steps"').set_index('record_id').age_years.pipe(number).dropna(); lost = lambda t: ages('a wheelchair since')(t) | ages('an aid since')(t) & ~(number(t.age_years) < t.record_id.map(steps))   # help before the first steps alone is no lost ability
values = pd.concat([
    rows('scores', lambda t: t.scale.isin(score), lambda t: t.scale.map(score)),
    *(rows('scores', lambda t: t.scale.str.contains('part: ') & t.scale.str.contains(words), name) for name, words in part.items()),
    rows('strength', lambda t: t.grade.notna(), 'strength', 'age_at_exam_years'),
    rows('electrophysiology', lambda t: t.measure.isin(['CMAP', 'SNAP']) & t.value.str.contains('^[>0-9]', regex=True) | t.no_response.eq('yes') & t.measure.str.contains('CMAP$|SNAP$|velocity$|latency$|response', regex=True), 'nerves', 'age_at_study_years'),   # where nothing came back there is no speed either
    rows('walking', lost, 'loss', 'age_years'), rows('walking', ages('first steps'), 'milestones', 'age_years'),
    rows('blood_tests', lambda t: t.test.eq('neurofilament light'), 'nfl', 'age_at_test_years')])
values['age_known_at_test'] = values.age.notna(); values['age'] = values.age.fillna(values.person.map(people.exam) + values.later)
for column, source in (('family', 'family_key'), ('change', 'change'), ('paper', 'source_id')): values[column] = values.person.map(people[source])

# ---------------------------------------------------------------- one line for each measure
by = values.groupby('measure'); first = values.groupby(['measure', 'person']).age.agg(['min', 'max']); per = first['min'].groupby('measure')
found = pd.DataFrame({'people': by.person.nunique(), 'families': by.family.nunique(), 'gene_changes': by.change.nunique(), 'papers': by.paper.nunique(), 'people_with_age': per.count(), 'people_with_age_at_test': values[values.age_known_at_test].groupby('measure').person.nunique(),
                      'age_lowest': per.min(), 'age_middle': per.median(), 'age_highest': per.max(), 'people_under_18': (first['min'] < 18).groupby('measure').sum(), 'people_tested_again': ((first['max'] - first['min']) >= 1).groupby('measure').sum()})
printed = table('baseline').set_index('measure'); found = found.reindex(printed.index); counts = [c for c in found if not c.startswith('age')]; found[counts] = found[counts].fillna(0).astype(int)
print(f'{len(people)} people with signs of the disease, {values.person.nunique()} of them with at least one value\n'); print(found.round(2).to_string())

# ---------------------------------------------------------------- nerve by nerve: who gave no response at the first test
# A row such as "all nerves" or "lower limb" without a response stands for each of its nerves. A speed or a delay that is missing because nothing came back says the same, where the study gives no size.
tests = table('electrophysiology'); tests = tests[tests.record_id.isin(people.index)].assign(silent=lambda t: t.no_response.eq('yes')); limb = {'upper': ['median', 'ulnar'], 'lower': ['tibial', 'peroneal', 'sural']}
tests['kind'] = tests.measure.map(lambda m: 'CMAP' if m in ('CMAP', 'motor nerve conduction velocity', 'distal latency') else 'SNAP' if m == 'SNAP' or 'sensory' in m and 'not stated' not in m and 'evoked' not in m else 'CMAP SNAP' if m.startswith('response') else None)
tests['each'] = [limb[n.split()[0]] if n.startswith(('upper limb', 'lower limb')) else sum(limb.values(), []) if n.startswith('all') else [n] for n in tests.nerve]; tests = tests[tests.kind.notna() & (tests.silent | ~tests.nerve.str.contains('limb|all'))]
tests = tests.assign(size=tests.measure.isin(['CMAP', 'SNAP']), kind=tests.kind.str.split(), age=number(tests.age_at_study_years).fillna(tests.record_id.map(people.exam)), sitting=tests.age_at_study_years.fillna('') + '/' + tests.study_number.fillna('')).explode('each').explode('kind'); tests['nerve_test'] = tests.each + ' ' + tests.kind
tests = tests[~tests.nerve_test.isin(['sural CMAP', 'tibial SNAP', 'peroneal SNAP'])]; has_size = tests.groupby(['record_id', 'nerve_test', 'sitting'])['size'].transform('any'); tests = tests[(tests['size'] & (tests.value.str.contains('^[>0-9]', regex=True) | tests.silent)) | (~has_size & tests.silent)]
earliest = tests.groupby(['nerve_test', 'record_id']).age.transform('min'); tests = tests[tests.age.eq(earliest) | earliest.isna()]
one = tests.groupby(['nerve_test', 'record_id']).agg(silent=('silent', 'all'), age=('age', 'min')).reset_index(); one['child'], one['grown'] = one.age < 18, one.age >= 18
nerves = pd.DataFrame({name: {'people': len(g), 'no response': g.silent.sum(), 'under 18': f'{(g.silent & g.child).sum()} of {g.child.sum()}', '18 or older': f'{(g.silent & g.grown).sum()} of {g.grown.sum()}'} for name, g in one.groupby('nerve_test') if len(g) > 40}).T; print('\nNo response at the first test'); print(nerves.to_string())

# ---------------------------------------------------------------- who could stand in a comparison group
walk = table('walking').query('fact == "how they walk"').record_id; left = people; ladder = []; has = lambda m: left.index.isin(values[values.measure == m].person)
print('\nOn record, and with each line less people')
for words, keep in (('signs of the disease', lambda: left.index == left.index), ('age when seen', lambda: left.exam.notna()), ('how they walk', lambda: left.index.isin(walk)), ('CMT neuropathy score', lambda: has('cmtns')), ('nerve responses', lambda: has('nerves')), ('strength', lambda: has('strength'))):
    left = left[keep()]; ladder.append([len(left), left.family_key.nunique(), (left.source_id == 'PMC8830812').sum()]); print(f'  {words:22}{ladder[-1][0]:4} people, {ladder[-1][1]:3} families, {ladder[-1][2]:3} from Kim 2022')

same = printed[found.columns].apply(pd.to_numeric); wrong = [(m, c, found.loc[m, c], same.loc[m, c]) for m in found.index for c in found if not (pd.isna(found.loc[m, c]) and pd.isna(same.loc[m, c])) and not abs(found.loc[m, c] - same.loc[m, c]) < .006]

# ---------------------------------------------------------------- the two tables that stand only on the page
page = (urllib.request.urlopen(f'{folder}/summaries/BASELINE.md').read() if folder.startswith('http') else open(f'{folder}/summaries/BASELINE.md', 'rb').read()).decode()
cells = lambda head: [[x.strip() for x in line.strip('|').split(' | ')][1:] for line in page.split(f'## {head}\n')[1].split('\n## ')[0].split('\n') if line.startswith('| ')][1:]
if sorted(cells('Nerve by nerve')) != sorted([str(x) for x in row] for row in nerves.values): wrong.append('the nerves, on the page')
if cells('To compare with people in a trial') != [[str(x) for x in row] for row in ladder]: wrong.append('the comparison group, on the page')
print('\nAll of this is what data/baseline.csv and the page say.' if not wrong else f'\nDifferent: {wrong}'); sys.exit(bool(wrong))
