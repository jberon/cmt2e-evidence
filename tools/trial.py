"""What a study would measure, and who has a published value of it. For BASELINE.md (answer_baseline.py), for the page #/fit, and for data/baseline.csv and data/baseline_values.csv.

The measures are the 16 that a paper of 2026 with recommendations for trials in CMT names, and three scores that it does not name and that the papers here use. Which words of it name each measure stands in tools/maps/framework.csv.
A value is what a paper prints for one person: a number or a range of two numbers, or a step on a scale with fixed steps. "No response" in a nerve test is one as well, because nothing came back from the nerve. A word such as "reduced" is none, and neither
is the result of a whole group. Only people with signs of the disease count, and each person once.
The age that stands with a value is the age at that test. Where the paper does not print it, the age at the examination takes its place, and age_is_of says so. Two measures are ages themselves, those of an event.
"""
import collections, functools, re
from common import data, number, read, short, url
from make_analysis import STRENGTH
from make_summaries import people_here

Value = collections.namedtuple('Value', 'measure person age age_is_of visit what value unit number nothing table quote parts')   # number: the value to sort and draw by. nothing: 1 when a nerve gave no response. parts: the nerves it is about, or hands or feet
PARTS = {'grip strength': 'strength', 'plantarflexion strength': 'strength', 'dorsiflexion strength': 'strength', 'Functional Dexterity Test': 'arms', 'Nine-Hole Peg Test': 'arms', 'gait': 'legs', 'long jump': 'legs', 'balance': 'balance', '6-minute walk test': 'mobility'}   # the parts of the children's score, by what the framework calls them. It does not name feeling, so pinprick and vibration are left out
SCALES = {'CMTPedS': 'peds', 'CMTNSv2': 'cmtns', 'CMTNS': 'cmtns', 'CMTES': 'cmtes', 'CMTESv2': 'cmtes', 'FDS': 'fds'}
IN_GROUPS = {'CMTNSv2 (CMT neuropathy score)': 'cmtns', 'CMTNS (CMT neuropathy score)': 'cmtns', 'CMTES (CMT examination score)': 'cmtes', 'FDS (functional disability scale)': 'fds', 'blood neurofilament light': 'nfl', 'ulnar motor response size (CMAP)': 'nerves', 'ulnar sensory response size (SNAP)': 'nerves',
             'strength, finger abduction (MRC 0 to 5)': 'strength', 'strength, ankle dorsiflexion (MRC 0 to 5)': 'strength'}
# The tests of single nerves. A paper may say only that no nerve, no nerve of feeling or no nerve of the legs gave a response, and that holds for each nerve of the group. Where nothing came back there is no speed either, so a paper that
# prints no speed because there was no response says the same of the size.
NERVES = ('ulnar CMAP', 'median CMAP', 'tibial CMAP', 'peroneal CMAP', 'ulnar SNAP', 'median SNAP', 'sural SNAP', 'radial SNAP')
TOGETHER = {'all nerves': NERVES, 'all sensory nerves': NERVES[4:], 'lower limb (unspecified)': ('tibial CMAP', 'peroneal CMAP', 'sural SNAP'), 'upper limb (unspecified)': ('ulnar CMAP', 'median CMAP', 'ulnar SNAP', 'median SNAP')}
ALSO = {'motor nerve conduction velocity': ('CMAP',), 'distal latency': ('CMAP',), 'sensory nerve conduction velocity': ('SNAP',), 'other: distal sensory latency': ('SNAP',), 'other, sensory nerve conduction response': ('SNAP',), 'response (type not stated)': ('CMAP', 'SNAP')}
LATER = 1   # so many years have to lie between two tests of one person before the second one says anything about change


@functools.cache
def measures(): return [m for m in read('tools', 'maps', 'framework.csv')]


def ill(): return [p for p in people_here() if p['affected'] == 'yes']


def size(r):
    """The size of a response as a number. Of a range it is the middle, and of "more than 6" it is 6."""
    if r['value_number'] != 'NR': return number(r['value_number'])
    found = re.fullmatch(r'(?:>\s*)?([\d.]+)(?:\s*[–-]\s*([\d.]+))?', r['value']); return found and (float(found[1]) + float(found[2] or found[1])) / 2


def nerve_results():
    """Each row on the size of a response, with its name and the nerves it is about. Then the rows that say in another way that no response came, for the nerves of which the same study gives no size."""
    rows, sized = data('electrophysiology'), collections.defaultdict(set); study = lambda r: (r['record_id'], r['age_at_study_years'], r['study_number'])
    def tests(r, kinds): return tuple(t for t in (TOGETHER.get(r['nerve'], ()) if r['no_response'] == 'yes' else ()) or NERVES if t.split()[1] in kinds and (r['nerve'] in TOGETHER or t.split()[0] == r['nerve']) and (r['no_response'] == 'yes' or r['nerve'] not in TOGETHER))
    for r in rows:
        if r['measure'] in ('CMAP', 'SNAP'):
            about = tests(r, (r['measure'],)); sized[study(r)] |= set(about)
            if size(r) is not None or r['no_response'] == 'yes': yield r, f"{r['nerve']} {r['measure']}", about
    for r in rows:
        if r['no_response'] == 'yes' and r['measure'] in ALSO and (about := tuple(t for t in tests(r, ALSO[r['measure']]) if t not in sized[study(r)])): sized[study(r)] |= set(about); yield r, ' and '.join(about) if len(about) < 3 else r['nerve'], about


@functools.cache
def values():
    """Every published value, in the order of the measures."""
    P = {p['record_id']: p for p in ill()}; out = []
    def add(measure, r, table, what, value, unit='', num=None, age=None, visit='', nothing=0, parts=(), of_='the test'):
        if r['record_id'] not in P: return
        own = number(age); exam = number(P[r['record_id']]['age_at_exam_years'])
        if visit == 'one year later' and exam is not None: exam += 1
        out.append(Value(measure, r['record_id'], own if own is not None else exam, of_ if own is not None else 'the examination' if exam is not None else 'NR', visit, what, value, unit, num, nothing, table, r['quote'], parts))
    for r in data('scores'):
        part = r['scale'].removeprefix('CMTPedS part: '); visit = '' if r['visit'] == 'NR' else r['visit']
        if part != r['scale']:
            if part in PARTS: add(PARTS[part], r, 'scores', f'{part}, part of the CMTPedS', r['value'], 'points, 0 to 4', number(r['value']), visit=visit)
        else: add(SCALES[r['scale']], r, 'scores', r['scale'] + (', version not named' if r['scale'] == 'CMTNS' else ''), r['value'], 'points', number(r['value']), visit=visit)
    ends = {k: STRENGTH[c][:2] for k, c in (('hands', 'distal_arm_weakness'), ('feet', 'distal_leg_weakness'))}
    for r in data('strength'): add('strength', r, 'strength', ', '.join(x for x in (r['part'], r['side']) if x != 'NR') + ', by hand', r['grade'], 'grade (MRC, 0 to 5)' if r['scale'] == 'MRC, 0 to 5' else 'steps based on MRC', None, r['age_at_exam_years'], parts=tuple(k for k, (limb, some) in ends.items() if r['limb'] == limb and r['part'] in some))
    for r, what, tests in nerve_results():
        nothing = int(r['no_response'] == 'yes'); add('nerves', r, 'electrophysiology', ', '.join(x for x in (what, r['side'], r['stimulation_site']) if x != 'NR'), 'no response' if nothing else r['value'], '' if nothing or r['unit'] == 'NR' else r['unit'], 0 if nothing else size(r), r['age_at_study_years'], r['study_number'], nothing, tests)
    alone = {r['record_id']: number(r['age_years']) for r in data('walking') if r['fact'] == 'first steps' and number(r['age_years']) is not None}   # help that a child needed before it walked alone is no lost ability
    for r in data('walking'):
        if (a := number(r['age_years'])) is not None and (r['fact'] in ('first steps', 'a wheelchair since') or r['fact'] == 'an aid since' and not a < alone.get(r['record_id'], 0)): add('milestones' if r['fact'] == 'first steps' else 'loss', r, 'walking', r['fact'] if r['fact'] == 'first steps' else r['value'], r['age_as_printed'], '', a, r['age_years'], of_='the event')
    for r in data('blood_tests'):
        if r['test'] == 'neurofilament light': add('nfl', r, 'blood_tests', 'neurofilament light in the blood', r['value'], r['unit'], number(r['value']), r['age_at_test_years'])
    order = [m['measure'] for m in measures()]
    if missing := {v.measure for v in out} - set(order): raise SystemExit(f'trial.py: tools/maps/framework.csv has no line for {missing}')
    return sorted(out, key=lambda v: order.index(v.measure))


def of(measure): return [v for v in values() if v.measure == measure]


def again(some):
    """The people with two values that lie at least a year apart, each with the two ages."""
    ages = collections.defaultdict(set)
    for v in some:
        if v.age is not None: ages[v.person].add(v.age)
    return {i: (min(a), max(a)) for i, a in ages.items() if max(a) - min(a) >= LATER}


def middle(x): x = sorted(x); n = len(x); return None if not n else x[n // 2] if n % 2 else (x[n // 2 - 1] + x[n // 2]) / 2


def first_ages(some):
    """For each person the age at the first value, and None where no age is known."""
    out = {}
    for v in some: out[v.person] = min((a for a in (out.get(v.person), v.age) if a is not None), default=None)
    return out


def in_groups():
    """What papers print for a group only, by measure."""
    out = collections.defaultdict(list)
    for g in data('group_results'):
        if g['measure'] in IN_GROUPS: out[IN_GROUPS[g['measure']]].append(g)
    return out


def summary():
    """One line for each measure: who has a value, at what age, and where it was published."""
    P = {p['record_id']: p for p in ill()}; out = []
    for m in measures():
        some = of(m['measure']); who = list(dict.fromkeys(v.person for v in some)); ages = first_ages(some); told = [a for a in ages.values() if a is not None]; papers = collections.Counter(P[i]['source_id'] for i in who)
        out.append({'m': m, 'people': who, 'families': {P[i]['family_key'] for i in who}, 'changes': collections.Counter(P[i]['protein_change'] for i in who if P[i]['protein_change'] != 'NR'), 'ages': ages, 'told': told, 'own': {v.person for v in some if v.age_is_of in ('the test', 'the event')}, 'again': again(some), 'papers': papers})
    return out


if __name__ == '__main__':
    for s in summary(): print(f"{s['m']['measure']:11} people {len(s['people']):3} families {len(s['families']):3} changes {len(s['changes']):3} age known {len(s['told']):3} (of the test {len(s['own'])}) {min(s['told'], default='-')} to {max(s['told'], default='-')}, middle {middle(s['told'])}; again {s['again']}; papers {len(s['papers'])}: {s['papers'].most_common(3)}")
