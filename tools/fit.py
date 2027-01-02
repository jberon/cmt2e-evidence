"""How many people on record would fit a study (#/fit): the measures to choose from, and for everyone with signs of the disease each value of them, one for each visit, by way of make_page.py.

The page chooses, counts and draws in the browser: tools/page/fit.js. examples/who-would-fit.py works out the same once more from the files in data/, and tools/compare_fit.py sets the two side by side.
The values are those of trial.py, so the page #/baseline counts the same ones. A visit has one value here. Where a paper prints one for each side it is their mean, and of two places along a nerve the one at the wrist or the ankle counts, as in data/analysis.csv.
"""
import collections, functools
from answer_baseline import nearest
from common import data, plain
from make_analysis import STRENGTH, WEAKER
from trial import ill, measures, number, values

UP, DOWN, NONE = 1, -1, 0   # which way is worse
COLUMN = {'hands': 'distal_arm_weakness', 'feet': 'distal_leg_weakness'}
STEPS = {k: (('Normal', 'normal'), ('Grade 4', 'grade 4'), ('Below grade 4', 'below grade 4'), (name, words)) for k, name, words in (('hands', 'Upper arm too', 'weak up to the upper arm'), ('feet', 'Thigh too', 'weak up to the thigh'))}   # the steps of WEAKER, as the chart page names them, and in a sentence
# The measures that are chosen in parts: the name in the address, the name, and the unit. Every other one has the name that it has in tools/maps/framework.csv.
IN_PARTS = {
    'strength': [('hands', 'Strength in the hand', ''), ('feet', 'Strength in the foot', '')],
    'nerves': [('ulnar-cmap', 'Ulnar nerve, moves the hand (CMAP)', 'mV'), ('median-cmap', 'Median nerve, moves the hand (CMAP)', 'mV'), ('tibial-cmap', 'Tibial nerve, moves the foot (CMAP)', 'mV'), ('peroneal-cmap', 'Peroneal nerve, moves the foot (CMAP)', 'mV'),
               ('ulnar-snap', 'Ulnar nerve, feeling in the hand (SNAP)', 'µV'), ('median-snap', 'Median nerve, feeling in the hand (SNAP)', 'µV'), ('sural-snap', 'Sural nerve, feeling in the foot (SNAP)', 'µV')],
    'cmtns': [('cmtns2', 'CMT neuropathy score, second version (CMTNSv2)', 'points'), ('cmtns', 'CMT neuropathy score, any version (CMTNS)', 'points')],
}
# The unit, which way is worse, and the highest value where the scale has one.
SCALE = {'peds': ('points', UP, 44), 'strength': ('', UP, 3), 'nerves': (None, DOWN, None), 'nfl': ('pg/mL', UP, None), 'cmtns': ('points', UP, 36), 'cmtes': ('points', UP, 28), 'fds': ('points', UP, 8), 'loss': ('years', NONE, None), 'milestones': ('years', UP, None)}
EVENTS = ('loss', 'milestones')  # measures that are the age at which something happened, and not a result at a visit
CLEAR = ('Pathogenic', 'Likely pathogenic', 'Pathogenic/Likely pathogenic')
Visit = collections.namedtuple('Visit', 'age own number words printed table quote')   # own: 1 when the age is the one at the test itself. number: the value to draw and to sort by. printed: what the paper prints, where that is more than the value


def belongs(key, v):
    """Whether a value of trial.py is one of this choice."""
    return v.measure == key or (v.measure == 'strength' and key in v.parts) or (v.measure == 'nerves' and key.replace('-', ' ').replace('cmap', 'CMAP').replace('snap', 'SNAP') in v.parts) or (key == 'cmtns2' and v.what == 'CMTNSv2')


def further_up(i, key):
    """The weak muscles of the upper arm or thigh, for the last step: the muscle, the side and the grade."""
    limb, _, upper = STRENGTH[COLUMN[key]]; return [(r['part'], r['side'].replace('NR', ''), r['grade']) for r in data('strength') if r['record_id'] == i and r['limb'] == limb and r['part'] in upper and r['weakness'] != 'none']


def visits(key, unit):
    """For each person the values of one choice, the earliest visit first."""
    P, out = {p['record_id']: p for p in ill()}, {}; rows = collections.defaultdict(list)
    for v in values():
        if belongs(key, v): rows[v.person, v.age, v.visit, *((v.what,) if v.measure == 'loss' else ())].append(v)
    for (i, age, *_), some in rows.items():
        first, m = some[0], some[0].measure; num, printed = first.number, ''
        if m == 'strength':
            num = WEAKER.index(P[i][COLUMN[key]]); words, parts = STEPS[key][num][0], collections.defaultdict(list)
            for v in some: muscle, *side = v.what.removesuffix(', by hand').split(', '); parts[muscle].append(' '.join([*side, v.value]))
            for muscle, side, grade in further_up(i, key) if num == len(WEAKER) - 1 else (): parts[muscle].append(f'{side} {grade}'.strip())
            printed = '; '.join(f"{muscle} {', '.join(dict.fromkeys(x))}" for muscle, x in parts.items())
        elif m == 'nerves':
            some = [v for v in some if v.what.endswith(('wrist', 'ankle'))] or some; num = sum(v.number for v in some) / len(some); words = 'no response' if all(v.nothing for v in some) else f'{plain(num)} {unit}'
            if len(some) > 1 or not first.value.replace('.', '').isdigit() and not first.nothing: where = {x for v in some for x in v.what.split(', ') if x in ('wrist', 'ankle')}; printed = ', '.join(' '.join([*(x for x in v.what.split(', ') if x in ('left', 'right')), v.value]) for v in some) + ''.join(f' at the {x}' for x in where)
        elif m in ('arms', 'legs', 'balance', 'mobility'): num, words = None, ', '.join(f"{v.what.split(', ')[0]} {v.value} of 4" for v in some)
        elif m in ('loss', 'milestones'): words = f'{first.what}: {first.value}'
        else: words = f'{first.value} {unit}'; printed = 'version not named' if first.what.endswith('version not named') else ''
        out.setdefault(i, []).append(Visit(age, int(first.age_is_of in ('the test', 'the event')), None if num is None else round(num, 4), words, printed, first.table, first.quote))
    return {i: sorted(some, key=lambda v: (v.age is None, v.age or 0)) for i, some in out.items()}


@functools.cache
def choices():
    """Every measure to choose, in the order of the list."""
    near, _ = nearest(); out = []
    for m in measures():
        unit, worse, top = SCALE.get(m['measure'], ('', NONE, None))
        for key, name, own in IN_PARTS.get(m['measure'], [(m['measure'], m['name'], unit)]):
            out.append({'key': key, 'measure': m['measure'], 'group': m['group'], 'name': name, 'unit': own, 'worse': worse, 'top': top, 'steps': STEPS.get(key), 'counts': m['what_counts'], 'event': int(m['measure'] in EVENTS), 'near': near.get(m['measure']) or '', 'visits': visits(key, own)})
    return out


def people():
    """What a study would ask of each person: each age at which a paper tested or examined them, how they walk, whether ClinVar calls the change pathogenic or likely so, and how many copies of the gene are changed."""
    known, seen = lambda x: None if x in ('NR', '') else x, lambda p: sorted({a for a in [number(p['age_at_exam_years']), *tested[p['record_id']]] if a is not None}); tested = collections.defaultdict(set)
    for v in values():
        if v.measure not in EVENTS: tested[v.person].add(v.age)
    return [[p['record_id'], seen(p), known(p['walking']), None if p['clinvar_class'] == 'NR' else int(p['clinvar_class'] in CLEAR), {'heterozygous': 'one', 'homozygous': 'both'}.get(p['zygosity'])] for p in ill()]


if __name__ == '__main__':
    for c in choices(): print(f"{c['key']:14} {c['name'][:48]:48} {len(c['visits']):3} people, {sum(len(x) > 1 for x in c['visits'].values())} with more than one visit; {next(iter(c['visits'].items()), '')}"[:330])
