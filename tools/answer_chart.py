"""Make your own chart (#/chart): what can be shown and compared, with the value of each person, by way of make_page.py. And OWN_CHART.md with the short answers.

The page draws the chart, compares the people and picks the warnings in the browser: tools/page/chart.js. compared() works out the same numbers here, for the short
answers. examples/any-chart.py does it once more for any chart, from its link and with other tools, and tools/compare_charts.py sets the two against each other.
Only people with signs of the disease are in it. Each counts once, with the results that data/analysis.csv has for them.
"""
import collections, functools, math
from urllib.parse import parse_qsl
from answer_over_time import MEASURES, result, years_with_it
from answer_walking import walkers, years
from answering import LEAST, NEWCOMBE, ORANGE, Z, holds, homes_of, made, pairs_of, ranged
from common import data, link, number, short
from make_analysis import WEAKER
from make_figures import BLUE, Drawing
from make_summaries import PAGE, REPO_ONLY, SIGNS, WARNING, one_origin, people_here, table, word

FEWEST = 10   # a sign is offered when the papers say for at least so many people whether they have it
WITHIN = 5    # two people have had the disease "about as long" when the years they have had it differ by no more than this
SAME_TIME = 5   # two results of one person are set against each other when they are no more than so many years apart
NEAR = 5      # a difference counts as not seen when the number comes within so many of 50 in a check, and the range of the check rules out the first number. For signs, where the scale is twice as long, within twice as many of 0
AGREED = '0.31.0', 6212, 45862   # the version in which tools/compare_charts.py last ran, and the charts for which both programs gave the same numbers: with everyone in them, and with some people or a paper left out
TRIED = 300, 97, 81, '0.31.0'   # tools/compare_charts.py --try-ranges: comparisons tried with made-up results, of 100 tries how many ranges held the right answer, on average and in the worst chart, and the version in which it last ran
EXAM, NERVE, WALK = 'exam', 'nerve', 'walk'   # the day a result is from: the examination, the nerve test, or the day when the paper says how they walk
WHO, BEGAN, SEVERITY, TESTS, SIGN = 'Who they are', 'When it began', 'Severity', 'Nerve tests', 'Signs'

# Numbers. The column of analysis.csv: the part of the list, the name, the day, and what is said of the one with more and of the one with less.
OLDER = 'was older when it began', 'was younger when it began'; speed = lambda nerve: (TESTS, f'Speed of the {nerve} nerve (MNCV)', NERVE, f'has the faster {nerve} nerve', f'has the slower {nerve} nerve')
response = lambda nerve, kind='CMAP': (TESTS, f'Response of the {nerve} nerve ({kind})', NERVE, f'has the larger response of the {nerve} nerve', f'has the smaller response of the {nerve} nerve')
NUMBERS = {
    'onset': (BEGAN, 'Age when it began', '', *OLDER),
    'years_at_exam': (BEGAN, 'Years from the start to the examination', '', 'was examined longer after it began', 'was examined sooner after it began'), 'age_at_exam': (BEGAN, 'Age at the examination', '', 'was older when examined', 'was younger when examined'),
    'cmtns': (SEVERITY, 'CMT neuropathy score (CMTNS), version 2', EXAM, 'has the higher neuropathy score', 'has the lower neuropathy score'),
    'fds': (SEVERITY, 'Disability score (FDS)', EXAM, 'has the higher disability score', 'has the lower disability score'),
    'median_motor_velocity_m_s': speed('median'), 'ulnar_motor_velocity_m_s': speed('ulnar'), 'median_cmap_mv': response('median'), 'ulnar_cmap_mv': response('ulnar'), 'peroneal_cmap_mv': response('peroneal'), 'sural_snap_uv': response('sural', 'SNAP'),
}
RINGS = {'onset': 'the paper gives only a range of ages, and this is its middle', 'median_motor_velocity_m_s': 'age at the test not given', 'ulnar_motor_velocity_m_s': 'age at the test not given', 'cmtns_any': 'version of the score not named'}   # what a ring stands for
# Years that go with a result. They depend on the day it is from, so they can only be compared with a result that has one.
CLOCKS = {'years': ('Years since it began', 'has had it for longer', 'has had it for a shorter time'), 'age': ('Age at the test', 'is older', 'is younger')}

# Steps, from the least to the most. For each step the value in analysis.csv, its name on the chart, and the words for someone at that step.
reflex = lambda joint: [('absent', 'Absent', f'without {joint} reflexes'), ('reduced', 'Reduced', f'with reduced {joint} reflexes'), ('normal', 'Normal', f'with normal {joint} reflexes'), ('brisk', 'Brisk', f'with brisk {joint} reflexes')]
STEPS = {
    'distal_arm_weakness': (SEVERITY, 'Hand strength', EXAM, 'has the weaker hands', 'has the stronger hands', [*zip(WEAKER, ('Normal', 'Grade 4', 'Below grade 4', 'Upper arm too'), ('with normal hand strength', 'with grade 4 in the hands', 'below grade 4 in the hands', 'with weakness up to the upper arm'))]),
    'distal_leg_weakness': (SEVERITY, 'Foot strength', EXAM, 'has the weaker feet', 'has the stronger feet', [*zip(WEAKER, ('Normal', 'Grade 4', 'Below grade 4', 'Thigh too'), ('with normal foot strength', 'with grade 4 in the feet', 'below grade 4 in the feet', 'with weakness up to the thigh'))]),
    'walking': (SEVERITY, 'How they walk', WALK, 'needs more help to walk', 'needs less help to walk', [('without an aid', 'Without an aid', 'who walks without an aid'), ('with braces', 'With braces', 'who walks with braces'), ('with an aid', 'With an aid', 'who walks with an aid'), ('wheelchair or bed', 'Wheelchair or bed', 'in a wheelchair or in bed')]),
    'knee_reflexes': (SIGN, 'Knee reflexes', EXAM, 'has the livelier knee reflexes', 'has the weaker knee reflexes', reflex('knee')), 'ankle_reflexes': (SIGN, 'Ankle reflexes', EXAM, 'has the livelier ankle reflexes', 'has the weaker ankle reflexes', reflex('ankle')),
    'onset_group': (BEGAN, 'Age group when it began', '', 'was in an older age group when it began', 'was in a younger age group when it began', [('under 2', 'Before age 2', 'whose disease began before age 2'), ('2 to 9', 'At 2 to 9', 'whose disease began at 2 to 9'), ('10 to 19', 'At 10 to 19', 'whose disease began at 10 to 19'), ('20 or over', 'At 20 or later', 'whose disease began at 20 or later')]),
}
# Kinds without an order. Of the gene changes and the papers there are as many as the data hold.
KINDS = {
    'neuropathy_group': (TESTS, 'Type of nerve disease', NERVE, [('demyelinating', 'Demyelinating', 'with the demyelinating type'), ('intermediate', 'Intermediate', 'with the intermediate type'), ('axonal', 'Axonal', 'with the axonal type'), ('mixed', 'Mixed', 'with a mixed type')]),
    'protein_change': (WHO, 'Gene change', '', None), 'protein_region': (WHO, 'Part of the protein', '', [('head', 'Head', 'with a change in the head'), ('rod', 'Rod', 'with a change in the rod'), ('tail', 'Tail', 'with a change in the tail')]),
    'consequence': (WHO, 'Kind of gene change', '', [('missense', 'Missense', 'with a missense change'), ('nonsense', 'Nonsense', 'with a nonsense change'), ('in-frame deletion', 'In-frame deletion', 'with an in-frame deletion'), ('frameshift', 'Frameshift', 'with a frameshift')]),
    'zygosity': (WHO, 'Copies changed', '', [('homozygous', 'Both copies', 'with both copies changed'), ('heterozygous', 'One copy', 'with one copy changed')]),
    'inheritance_group': (WHO, 'Inheritance', '', [('dominant', 'Dominant', 'with dominant inheritance'), ('de novo', 'New in the family (de novo)', 'with a de novo change'), ('recessive', 'Recessive', 'with recessive inheritance')]),
    'new_or_inherited': (WHO, 'New or inherited', '', [('de novo', 'New in the family (de novo)', 'with a de novo change'), ('inherited', 'Inherited', 'who inherited the change')]),
    'clinvar_class': (WHO, 'Class in ClinVar', '', [('pathogenic', 'Pathogenic or likely so', 'with a change that is pathogenic or likely so in ClinVar'), ('conflicting', 'Conflicting', 'with a change that has conflicting classes in ClinVar'), ('uncertain', 'Uncertain', 'with a change that is uncertain in ClinVar'), ('none', 'No class', 'with a change that has no class in ClinVar')]),
    'illness': (WHO, 'What the paper mainly describes', '', [('nerve', 'CMT or a similar nerve disease', 'described mainly with a nerve disease'), ('spastic', 'Spastic paraplegia', 'described mainly with spastic paraplegia'), ('other', 'Another diagnosis', 'described mainly with another diagnosis')]),
    'sex': (WHO, 'Sex', '', [('female', 'Female', 'who is female'), ('male', 'Male', 'who is male')]), 'country': (WHO, 'Country', '', None), 'paper': (WHO, 'Paper', '', None),
}
ILLNESS = {'NR': None, 'hereditary spastic paraplegia': 'spastic', 'neuromuscular disease': 'other', 'infantile spasms': 'other'}   # all the others are CMT or a similar nerve disease
CLASSES = {'Pathogenic/Likely pathogenic': 'pathogenic', 'Pathogenic': 'pathogenic', 'Likely pathogenic': 'pathogenic', 'Conflicting classifications of pathogenicity': 'conflicting', 'Uncertain significance': 'uncertain', 'not in ClinVar': 'none', 'listed, no class given': 'none', 'NR': None}
NOT_ONE = ('several countries', '11 countries')   # the paper does not say which of some countries the person is from
DATED = ('onset', 'onset_group', 'age_at_exam', 'years_at_exam')   # what is itself an age or a number of years
OF_THE_GENE = ('protein_change', 'protein_region', 'consequence', 'clinvar_class')   # everyone with the same gene change is alike in these
HOW = {'de novo': 'de novo', 'dominant': 'inherited', 'recessive': 'inherited', 'inherited, mode not stated': 'inherited'}   # whether the change is new in the family. Of an isolated case the paper does not say so
SHOWN_BETTER = 'loss_of_ambulation'   # a sign that "How they walk" shows better
NOUNS = {'cognitive_or_learning_problem': 'a cognitive or learning problem', 'cerebellar_atrophy': 'cerebellar atrophy on MRI', 'vibration_sense_reduced': 'a reduced sense of vibration', 'ataxia': 'ataxia'}   # where the name of the sign does not fit after "with"
SILENT = {None, 'NR', 'aid not stated', 'childhood or adolescence, age not given', 'isolated case', 'inherited, mode not stated', 'from a mosaic parent', 'mosaic'}   # values that say nothing here
ONLY = ('protein_change', 'protein_region', 'consequence', 'clinvar_class', 'zygosity', 'inheritance_group', 'new_or_inherited', 'illness', 'neuropathy_group', 'onset_group', 'sex', 'country', 'paper')   # what can be chosen under "Only people", and the signs

# Results that go together because of the way they are made. The items of the CMTNS: Murphy 2011 (PMC3754828). The steps of the FDS: Kim 2022 (PMC8830812).
MADE_TOGETHER = [
    ('cmtns', ('distal_arm_weakness', 'distal_leg_weakness', 'hand_weakness', 'foot_weakness'), 'The CMT neuropathy score counts the strength of the hands and feet.'),
    ('cmtns', ('median_cmap_mv', 'ulnar_cmap_mv'), 'The CMT neuropathy score counts the response of a nerve in the arm.'),
    ('cmtns', ('vibration_sense_reduced',), 'The CMT neuropathy score counts the sense of vibration.'), ('cmtns', ('sensory_loss',), 'The CMT neuropathy score counts how well someone feels vibration and pinpricks.'),
    ('cmtns', ('walking',), 'The CMT neuropathy score counts walking aids and wheelchairs.'), ('cmtns', ('fds',), 'Both scores count walking aids and wheelchairs.'), ('cmtns', ('cmtns_any',), 'This is the same score.'),
    ('fds', ('walking',), 'The disability score is mostly about walking, and for many people here it is the source of how they walk.'),
    ('neuropathy_group', ('median_motor_velocity_m_s', 'ulnar_motor_velocity_m_s'), 'The type of nerve disease is mostly decided by the speed of these nerves.'),
    ('motor_delay', ('onset', 'onset_group'), 'Late motor milestones can only be seen in a small child, so they come with an early start.'), ('onset', ('onset_group',), 'Both are the age when it began.'),
    ('pyramidal_signs', ('knee_reflexes', 'ankle_reflexes'), 'Brisk reflexes are one of the pyramidal signs.'), ('illness', ('pyramidal_signs', 'knee_reflexes', 'ankle_reflexes'), 'Spastic paraplegia is recognized by its pyramidal signs, and brisk reflexes are one of them.'),
    ('years_at_exam', ('onset', 'onset_group', 'age_at_exam'), 'The years from the start to the examination are the age then less the age when it began.'),
    ('age_at_exam', ('onset', 'onset_group'), 'It has to begin before it can be examined, so someone in whom it began late was also older at the examination.'),
    ('clinvar_class', ('protein_change',), 'Each gene change has one class in ClinVar.'), ('zygosity', ('inheritance_group',), 'Recessive means that both copies are changed.'), ('inheritance_group', ('new_or_inherited',), 'Both say how the change came into the family.'), ('protein_change', ('protein_region', 'consequence'), 'Each gene change lies in one part of the protein, and is of one kind.'),
    ('knee_reflexes', ('ankle_reflexes',), 'Some papers say one thing of all reflexes, such as “no reflexes”, and then it counts for both.'),
    ('distal_arm_weakness', ('hand_weakness',), 'The grades of the hands are part of what says whether they are weak.'), ('distal_leg_weakness', ('foot_weakness',), 'The grades of the feet are part of what says whether they are weak.'),
    *((hand, ('distal_leg_weakness', 'foot_weakness'), 'Some papers say one thing of all limbs, and then it counts for the hands and for the feet.') for hand in ('distal_arm_weakness', 'hand_weakness')), ('sensory_loss', ('vibration_sense_reduced',), 'A reduced sense of vibration is one kind of lost feeling.'),
    ('ataxia', ('sensory_ataxia',), 'Sensory ataxia is one kind of ataxia. Someone without any ataxia counts as not having it.'), ('ataxia', ('cerebellar_signs',), 'Cerebellar ataxia is one of the cerebellar signs, so it counts for both.'),
]
# Questions to start from. The words, the choices, and whether "yes" means more (1) or less (-1) of what is shown in the group that is picked, or in the one with more of what is compared by.
STARTS = [
    ('Does it begin earlier with N98S?', 'show=onset&by=protein_change&pick=N98S', -1),
    ('Does it begin earlier with a nonsense change?', 'show=onset&by=consequence&pick=nonsense', -1),
    ('Does it begin earlier when both copies are changed?', 'show=onset&by=zygosity&pick=homozygous', -1),
    ('Does it begin earlier in women than in men?', 'show=onset&by=sex&pick=female', -1),
    ('Does the demyelinating type begin earlier?', 'show=onset&by=neuropathy_group&pick=demyelinating', -1),
    ('Is the response of the ulnar nerve smaller with a change in the head of the protein?', 'show=ulnar_cmap_mv&by=protein_region&pick=head', -1),
    ('Does a smaller response of the ulnar nerve come with more disability?', 'show=fds&by=ulnar_cmap_mv', -1),
    ('Is hearing loss more common with N98S?', 'show=hearing_loss&by=protein_change&pick=N98S', 1),
]


def onset(p):
    """The age when it began, the middle of what the paper allows, and whether the paper gives only a range."""
    first, last = number(p['onset_min_years']), number(p['onset_max_years'])
    return (None, False) if None in (first, last) else ((first + last) / 2, first != last)


def small(p): return (age := number(p['age_at_exam_years' if p['age_at_nerve_study_years'] in SILENT else 'age_at_nerve_study_years'])) is not None and age < 5


def listed(key, states, values):
    """The place of each value in the list of steps or kinds. A value that nobody thought of stops the build."""
    place = {state: i for i, (state, _, _) in enumerate(states)}
    if new := {v for v in values if v not in place} - SILENT: raise SystemExit(f'answer_chart.py: "Make your own chart" has no place for {key} = {new}. Give it one, or put it in SILENT.')
    return [place.get(v) for v in values]


def variables(P):
    """Everything that can be shown or compared, in the order of the lists, with one value for each person: a number, the place of a step or kind in its list, or None when it is not told."""
    name = {s['source_id']: short(s) for s in data('sources')}
    for key, (part, title, clock, more, less) in NUMBERS.items():
        version = [p['cmtns_version'] == 'CMTNSv2' for p in P]; scale, unit, worse = MEASURES[key][1:4] if key in MEASURES else ('', 'years', 0)
        values = [onset(p)[0] if key == 'onset' else years_with_it(p, 'fds') if key == 'years_at_exam' else number(p['age_at_exam_years']) if key == 'age_at_exam' else None if 'velocity' in key and small(p) else result(p, key) for p in P]
        rings = [onset(p)[1] if key == 'onset' else 'velocity' in key and p['age_at_nerve_study_years'] == 'NR' for p in P]
        one = lambda key, title, values, rings, scale: {'key': key, 'part': part, 'name': title, 'clock': clock, 'day': EXAM if key in ('age_at_exam', 'years_at_exam') else '', 'kind': 'number', 'values': values, 'more': more, 'less': less, 'unit': unit, 'scale': scale, 'worse': worse, 'ring': RINGS.get(key),
                                                        'rings': [i for i, ring in enumerate(rings) if ring and values[i] is not None], 'absent': [i for i, p in enumerate(P) if p.get(key) == 'absent' and values[i] is not None]}
        yield one(key, title, [v if key != 'cmtns' or second else None for v, second in zip(values, version)], rings, scale)
        if key == 'cmtns': yield one('cmtns_any', title.replace('version 2', 'any version'), values, [not second for second in version], 'CMTNS, 0 to 36')
    for key, (part, title, clock, more, less, states) in STEPS.items():
        states = list(states); yield {'key': key, 'part': part, 'name': title, 'clock': clock, 'kind': 'steps', 'values': listed(key, states, [p[key] for p in P]), 'more': more, 'less': less, 'states': states, 'worse': int(part == SEVERITY)}
    for key, (part, title, clock, states) in KINDS.items():
        values = [ILLNESS.get(p['disease'], 'nerve') if key == 'illness' else CLASSES[p[key]] if key == 'clinvar_class' else HOW.get(p['inheritance_group']) if key == 'new_or_inherited' else p['source_id'] if key == 'paper' else None if key == 'country' and (';' in p[key] or p[key] in NOT_ONE) else p[key] for p in P]
        states = states or [(v, name[v], f'from {name[v]}') if key == 'paper' else (v, v, f"from {'the ' * v.startswith(('United', 'Netherlands', 'Czech'))}{v}") if key == 'country' else (v, v, f'with {v}') for v, _ in sorted(collections.Counter(v for v in values if v not in (None, 'NR')).items(), key=lambda x: (-x[1], x[0]))]
        yield {'key': key, 'part': part, 'name': title, 'clock': clock, 'kind': 'kinds', 'values': listed(key, states, values), 'states': states}
    for key, title in SIGNS:
        told = [p[key] for p in P if p[key] != 'NR']; noun = NOUNS.get(key, title.lower())
        if key != SHOWN_BETTER and len(told) >= FEWEST and len(set(told)) > 1:
            states = [('yes', 'Yes', f'with {noun}'), ('no', 'No', f'without {noun}')]; yield {'key': key, 'part': SIGN, 'name': title, 'clock': EXAM, 'kind': 'yes', 'values': listed(key, states, [p[key] for p in P]), 'states': states, 'noun': noun}


def known(): return [p for p in people_here() if p['affected'] == 'yes']


@functools.cache
def for_page():
    P = known(); walk = {w.person: w for w in walkers()}; walks = [walk.get(p['record_id']) for p in P]; tidy = lambda values: [None if v is None else round(v, 2) for v in values]
    age = {EXAM: [number(p['age_at_exam_years']) for p in P], NERVE: [number(p['age_at_nerve_study_years']) for p in P], WALK: [w and w.age for w in walks]}
    since = {EXAM: [years_with_it(p, 'fds') for p in P], NERVE: [years_with_it(p, 'median_cmap_mv') for p in P], WALK: [w and years(w) for w in walks]}
    place = {p['record_id']: i for i, p in enumerate(P)}; repeats = {i: [place[t] for t in p['possible_repeat_of'].split('; ') if t in place] for i, p in enumerate(P) if p['possible_repeat'] == 'yes'}
    shared = collections.defaultdict(list)
    for f in data('families'):
        if f['shared_ancestor'] == 'likely': shared[f['source_id']].append(f['family_key'])
    return {'ids': [p['record_id'] for p in P], 'variables': [{k: v for k, v in one.items() if v not in (None, [], '')} for one in variables(P)], 'clocks': {k: {'name': n, 'more': more, 'less': less, 'values': {clock: tidy((since if k == 'years' else age)[clock]) for clock in age}} for k, (n, more, less) in CLOCKS.items()},
            'only': ONLY, 'gene': OF_THE_GENE, 'together': MADE_TOGETHER, 'starts': [start[:2] for start in STARTS], 'within': WITHIN, 'days': SAME_TIME, 'near': NEAR, 'least': LEAST, 'chance': 100 - TRIED[1],
            'ageless': RINGS['median_motor_velocity_m_s'], 'shared': shared, 'repeats': {i: some for i, some in repeats.items() if some}, 'walks': [i for i, p in enumerate(P) if p['walking'] == 'aid not stated'],
            'drawn': [i for i, p in enumerate(P) if p['only_in_family_tree'] == 'yes']}   # families of one paper that probably have one ancestor, people who may be in here twice, people who walk, without a word on aids, and those who are only drawn in a family tree


# ---------------------------------------------------------------- the numbers of one chart, as chart.js works them out
Row = collections.namedtuple('Row', 'person family paper change since years value')   # years: what they are compared by, or 1 for the group that is picked and 0 for the others. value: what is shown. So "longer means worse" in answering.py means "more of one, more of the other" here
Gap = collections.namedtuple('Gap', 'e low high counts sides')                       # how many more in 100 people. counts: how many have it and how many there are, in the group and among the others
whole = lambda x: math.floor(x + .5)                                                 # as the page rounds
few = lambda r: r.low is None                                                        # too few families to compare. The estimate alone is not shown


def shares(rows, value=0):
    """How many more in 100 people have one value in the group than among the others, with Newcombe's range for the gap between two shares. Everyone counts, and relatives count together:
    behind each share stand as many as if every family were one person, or fewer where one family is much larger than the others."""
    sides = []
    for x in (1, 0):
        some = [r for r in rows if r.years == x]; sizes = [len(home) for home in homes_of(some)]; have = sum(r.value == value for r in some)
        if not some: return Gap(None, None, None, None, (0, 0))
        m, p = len(some) ** 2 / sum(k * k for k in sizes), have / len(some); middle, half, all_ = p + Z * Z / (2 * m), Z * math.sqrt(p * (1 - p) / m + Z * Z / (4 * m * m)), 1 + Z * Z / m; sides.append((p, (middle - half) / all_, (middle + half) / all_, len(sizes), (have, len(some))))
    (p, low, high, f, mine), (q, lower, upper, g, others) = sides; e = 100 * (p - q)
    return Gap(e, None, None, (*mine, *others), (f, g)) if min(f, g) < LEAST or len(homes_of(rows)) < 2 * LEAST else Gap(e, e - 100 * math.hypot(p - low, upper - q), e + 100 * math.hypot(high - p, q - lower), (*mine, *others), (f, g))


def among(rows, alike, value=0):
    """The same for a sign or a kind among pairs who are alike in something. Of 100 pairs, those in which only the one from the group has it, less those in which only the other one has it,
    are how many more have it in 100 people. Everyone counts, so every two people weigh the same."""
    r = ranged(pairs_of([row._replace(value=int(row.value == value)) for row in rows], 1, alike, each=True)); return r._replace(**{k: None if (v := getattr(r, k)) is None else 2 * v - 100 for k in ('e', 'low', 'high')})


def side(r, still):
    """1 when the whole range, as it is printed, lies above no difference, -1 when it lies below, and 0 when the result is not clear."""
    return 0 if few(r) else (whole(r.low) > still) - (whole(r.high) < still)


def fate(check, main, still):
    """What becomes of a clear result in a check of it. It counts as not seen there only when the check has enough people to rule out the first number."""
    if few(check): return 'few'
    if s := side(check, still): return 'stays' if s == side(main, still) else 'turns'
    if check.low <= main.e <= check.high: return 'unsure'
    return 'goes' if left_of(check, main, still) < nearly(still) else 'shrinks'


def left_of(r, main, still):
    """What is left of a clear result, from how far it still goes the same way. Nobody left to compare is less than anything."""
    return -math.inf if r.e is None else round((r.e - still) * side(main, still), 9)


nearly = lambda still: NEAR if still else 2 * NEAR


def hangs(r, main, still):
    """How much hangs on the paper, or the gene change, that was left out. 0: nothing, the result is still clear. 1: too few are left to tell, but they go the same way. 2: the result is no
    longer clear, or too few are left and they do not show it. 3: it is not seen. 4: nobody is left to compare."""
    if r.e is None: return 4
    if few(r): return 2 if left_of(r, main, still) < nearly(still) else 1
    return {'stays': 0, 'goes': 3, 'turns': 3}.get(fate(r, main, still), 2)


def without_one(names, main, still, again):
    """A clear result once more without one paper, or one gene change: the one on which most hangs, and among those the one without which the least is left."""
    if not side(main, still) or len(names) < 2: return None
    return max(((name, again(name)) for name in names), key=lambda x: (hangs(x[1], main, still), -left_of(x[1], main, still)))


def compared(address):
    """The comparison of one chart and the checks beside it."""
    page, asked = for_page(), dict(parse_qsl(address)); listing = {v['key']: v for v in page['variables']}; V = listing[asked['show']]
    R = listing.get(asked['by']) or {'key': asked['by'], 'kind': 'number', 'values': page['clocks'][asked['by']]['values'][V['clock']]}
    if V['kind'] in ('yes', 'kinds') and R['kind'] in ('number', 'steps'): V, R = R, V   # a sign or a kind makes the rows, and the number the scale
    order, nobody, P = R['kind'] in ('number', 'steps') and 'pick' not in asked, [None] * len(known()), known(); times = lambda k, v, day: page['clocks'][k]['values'][day] if day else nobody; since = times('years', V, V.get('clock')); aged = lambda v: times('age', v, v.get('clock') or v.get('day'))
    at = lambda v, state: [x[0] for x in v['states']].index(state); place = None if order else at(R, asked.get('pick', R['states'][0][0])); off = [None not in (a, b) and abs(a - b) > SAME_TIME for a, b in zip(aged(V), aged(R))]
    chosen = lambda name: [(v, {at(v, g) for k, g in pairs if k == v['key']}) for pairs in [[c.split(':', 1) for c in asked.get(name, '').split(',') if c]] for v in [listing[k] for k in dict.fromkeys(k for k, _ in pairs)]]
    for v, which in chosen('only'): off = [out or x not in which for out, x in zip(off, v['values'])]
    for v, which in chosen('except'): off = [out or x in which for out, x in zip(off, v['values'])]
    if 'against' in asked: pair = {place, at(R, asked['against'])}; off = [out or x not in pair for out, x in zip(off, R['values'])]
    papers_out = set(filter(None, asked.get('without', '').split(','))); off = [out or p['source_id'] in papers_out for out, p in zip(off, P)]
    people = lambda silent=None: [Row(p['record_id'], p['family_key'], p['source_id'], p['protein_change'], years, x if order else int(x == place), y) for p, years, x, y, out in zip(P, since, (R['values'] if silent != 'R' else [1 if x is None else x for x in R['values']]), (V['values'] if silent != 'V' else [1 if y is None else y for y in V['values']]), off) if None not in (x, y) and not out and not (silent and p['only_in_family_tree'] == 'yes')]   # of people who are only drawn in a family tree the papers say nothing at all
    rows = people(); most = lambda key: [k for k, _ in sorted(collections.Counter(getattr(r, key) for r in rows if getattr(r, key) != 'NR').items(), key=lambda x: (-x[1], x[0]))]; kind = 'share' if V['kind'] == 'yes' else 'order' if order else 'group'
    same = lambda a, b: a.paper == b.paper; alike = lambda a, b: a.change == b.change != 'NR'; about = lambda a, b: None not in (a.since, b.since) and abs(a.since - b.since) <= WITHIN
    one = shares if kind == 'share' else lambda some, alike=None: ranged(pairs_of(some, 1, alike)); main, still, checks = one(rows), 0 if kind == 'share' else 50, {}; papers = most('paper')
    only = lambda pairs: among(rows, pairs) if kind == 'share' else one(rows, pairs)
    if len(papers) > 1 and R['key'] != 'paper': checks['paper'] = only(same)
    if V.get('clock') and R['key'] not in (*CLOCKS, *DATED): checks['years'] = only(about)
    if order: checks['kin'] = ranged(pairs_of(rows, 1, alike, kin=True), kin=True)
    elif not {V['key'], R['key']} & set(OF_THE_GENE): checks['change'] = only(alike)
    apart = {p['record_id'] for p, ill in zip(P, listing['illness']['values']) if ill}   # people in whom the change shows itself mainly in another way
    if not few(main) and 'illness' not in (V['key'], R['key']) and any(r.person in apart for r in rows): checks['nerve'] = one([r for r in rows if r.person not in apart])
    if not few(main) and (silent := 'V' if kind == 'share' else 'R' if R['kind'] == 'yes' else None): checks['silence'] = one(people(silent))
    kindred = {f: source for source, some in page['shared'].items() if len(here := {r.family for r in rows} & set(some)) > 2 for f in here}   # three or more families of one paper that probably have one ancestor
    if not few(main) and kindred: checks['ancestor'] = one([r._replace(family=kindred.get(r.family, r.family)) for r in rows])
    without = lambda key: without_one(most(key), main, still, lambda name: one([r for r in rows if getattr(r, key) != name]))
    return {'V': V, 'R': R, 'rows': rows, 'kind': kind, 'main': main, 'still': still, 'checks': checks, 'papers': papers, 'one': without('paper') if R['key'] != 'paper' else None, 'gene': without('change') if R['key'] in OF_THE_GENE[1:] and not order else None}


# ---------------------------------------------------------------- the short answers
CHECKED = {'paper': 'inside single papers', 'years': 'among people who have had it about as long', 'change': 'among people with the same gene change', 'kin': 'among people with the same gene change', 'silence': 'where silence is taken as “no”',
           'ancestor': 'when families with one likely ancestor count as one', 'nerve': 'among people described mainly with a nerve disease'}
turned = lambda r, want: r if want > 0 or few(r) else r._replace(e=100 - r.e, low=100 - r.high, high=100 - r.low)   # so that a high number means yes
points = lambda v: f"{abs(whole(v))}{' fewer' if whole(v) < 0 else ' more' if whole(v) else ''}"


def ranged_words(r, still):
    if few(r): return 'too few to compare'
    if still: return f'{whole(r.e)} ({whole(r.low)} to {whole(r.high)})'
    return (f'{r.counts[0]} of {r.counts[1]}, and {r.counts[2]} of {r.counts[3]} others: ' if isinstance(r, Gap) else '') + f"{points(r.e) if whole(r.e) else '0 more'} in 100 people ({points(r.low)} to {points(r.high)})"


def in_short(got, want):
    """The answer to a question in a few words, by the same rules as the page: verdict() in chart.js."""
    main, still, checks = got['main'], got['still'], got['checks']; clear = side(main, still)
    if few(main): return 'Too few to compare'
    if not clear: return 'No sign of it' if abs(main.e - still) < nearly(still) and not any(side(r, still) for r in checks.values()) else 'Not sure'   # a check that shows a clear difference is a sign
    if clear != want: return 'No, the other way round'
    if gone := [CHECKED[name] for name, r in checks.items() if fate(r, main, still) in ('goes', 'turns')]: return f'Not sure: it is not seen {gone[0]}'
    rests = [(thing, much) for key, thing in (('one', 'paper'), ('gene', 'gene change')) if got[key] and (much := hangs(got[key][1], main, still))]; alone = len(got['papers']) == 1; rests = rests + [('paper', 4)] * alone
    on = [f"{how} on one {' and one '.join(some)}" for how, some in (('rests', [thing for thing, much in rests if much > 2]), ('may rest', [thing for thing, much in rests if much < 3])) if some]; but = [' and '.join(on)] if on else []
    if unsure := [CHECKED[name] for name in ('paper', 'nerve') if name in checks and fate(checks[name], main, still) != 'stays']: but.append(f"is not confirmed {' or '.join(unsure)}")
    return 'Yes' + (f", but it {', and it '.join(but)}" if but else '')


@functools.cache
def short_answers():
    """Each question to start from, with its chart and what the chart says: in everyone, and in people of the same paper."""
    out = []
    for question, address, want in STARTS:
        got = compared(address); how, inner = (ranged_words(turned(r, want) if got['still'] else r, got['still']) for r in (got['main'], got['checks']['paper'])); out.append((question, address, want, got, in_short(got, want), how, inner))
    return out


def own_chart_picture(page=False):
    some = [x for x in short_answers() if x[3]['kind'] != 'share']; left, W, h, right, top = 420, 1000, 58, 120, 118; end = top + len(some) * h
    d = Drawing(W, end + 30, 'Short answers, each from one chart', 'Of 100 pairs of people from different families, in how many the answer is yes. At 50 there is no difference.', page); X = lambda v: left + v / 100 * (W - left - right)
    d.text(0, 38, 'Take two people from different families. The dot says in how many of 100 such pairs the answer is yes.')
    d.dot(6, 62, 6, BLUE); d.text(18, 66.5, 'everyone in the chart'); d.dot(172, 62, 5, '#fff', style=f'stroke:{ORANGE};stroke-width:2.5'); d.text(184, 66.5, 'only pairs from the same paper'); d.text(400, 66.5, 'The line is the 95% range.')
    for v in (0, 25, 50, 75, 100): d.line(X(v), top - 14, X(v), end - 6, 'limit' if v == 50 else 'rule'); d.text(X(v), end + 14, str(v), None, 'middle')
    d.text(X(50), top - 22, 'no difference', None, 'middle'); d.text(X(100), top - 22, 'always', None, 'middle'); d.text(X(0), top - 22, 'never', None, 'middle'); d.text(W, top - 22, 'of 100 pairs', None, 'end')
    d.text(0, end + 14, 'Hearing loss is compared by counts: see the table.')
    for n, (question, _, want, got, answer, how, inner) in enumerate(some):
        y = top + n * h; words = question.split(); half = question if len(question) < 58 else None
        d.text(0, y + 17, question, 'ink') if half else [d.text(0, y + 17, ' '.join(words[:len(words) // 2 + 1]), 'ink'), d.text(0, y + 32, ' '.join(words[len(words) // 2 + 1:]), 'ink')]
        d.text(0, y + (35 if half else 50), answer, 'ink', style='font-weight:650')
        for of, colour, at, words in ((got['main'], BLUE, 13, how), (got['checks']['paper'], ORANGE, 30, inner)):
            if few(of): d.text(W, y + at + 4, 'too few', None, 'end'); continue
            value, low, high = turned(of, want)[:3]; d.add('line', x1=X(low), y1=y + at, x2=X(high), y2=y + at, stroke=colour, stroke_width=3, opacity=.35, stroke_linecap='round')
            d.dot(X(value), y + at, 6 if colour == BLUE else 5, colour if colour == BLUE else '#fff', note=f'{question} {words}', **({} if colour == BLUE else {'style': f'stroke:{colour};stroke-width:2.5'})); d.text(W, y + at + 4, words, 'ink' if colour == BLUE else None, 'end')
    return d.svg()


def what_decides(names):
    """Two of the short answers hang on a choice that the reader should know: one family with a nonsense change, and what silence about hearing means."""
    answers = {question: (got, answer) for question, _, _, got, answer, _, _ in short_answers()}; nonsense, but = answers['Does it begin earlier with a nonsense change?']; hearing, unclear = answers['Is hearing loss more common with N98S?']
    disease = {p['record_id']: p['disease'] for p in known()}; rows = [r for r in nonsense['rows'] if disease[r.person] != 'hereditary spastic paraplegia']; four = [r for r in rows if ILLNESS.get(disease[r.person], 'nerve') != 'nerve' and r.years == 1]
    less, more, silence = turned(nonsense['checks']['nerve'], -1), turned(ranged(pairs_of(rows, 1)), -1), hearing['checks']['silence']
    holds('OWN_CHART.md', {'one family decides about nonsense changes': CHECKED['nerve'] in but and side(less, 50) == 0 and side(more, 50) == 1 and len({r.family for r in four}) == 1 and {r.change for r in four} == {'R421*'}, 'silence decides about hearing loss': unclear == 'Not sure' and side(silence, 0) == 1})
    return [f'- **Nonsense changes: one family decides.** {word(len(four)).capitalize()} relatives with R421\\* were weak from birth and first taken to have a muscle disease, though {link(four[0].paper, names[four[0].paper])} concludes that the weakness comes from the nerves. So they are not among the people described mainly with a nerve disease, and there it is {ranged_words(less, 50)}. With them it would be {ranged_words(more, 50)}, which leaves out “no difference”.',
            f'- **Hearing loss: silence decides.** If the papers that say nothing about hearing meant “no”, it would be {ranged_words(silence, 0).split(": ")[1]}, which is clear. But they may say nothing because nobody tested it.']


def own_chart_page():
    page = for_page(); (vague, kin), = [(k, len(v)) for k, v in page['shared'].items()]; names = {s['source_id']: short(s) for s in data('sources')}; paper = names[vague]
    return ['# Ask a question, get a chart', '',
            'Type a question about the people in these papers, or build a chart step by step. You also see how sure the answer is. The pictures, the numbers and the links are free to use, with credit.', '', WARNING, '',
            f'**[Open it on the web page]({PAGE}#/chart)**{REPO_ONLY}', '', '![Short answers to common questions, each with its 95% range](figures/chart.svg)', '',
            '## Short answers', '',
            'Each of these comes from one chart. Open it to see the people behind the answer, or to change the question. For an age or a test result, the number says in how many of 100 pairs of people, from different families, the answer is yes. At 50 there is no difference. “Yes” means that the 95% range leaves out “no difference”, and that none of the checks below takes the difference away.', '',
            *table(['Question', 'Answer', 'Everyone in the chart (95% range)', 'Only inside single papers', 'People'], [[f'[{question}]({PAGE}#/chart?{address})', answer, how, inner, len(got['rows'])] for question, address, _, got, answer, how, inner in short_answers()]), '',
            *what_decides(names), '- **All of them** describe the people in the papers. Papers often tell of the more severe or unusual cases, and what goes together need not be cause and effect.', '',
            '## How a question is read', '',
            '- **By fixed rules.** The page looks for what is to be shown, who is compared with whom, and who is left out. There is no AI in it, and every number comes from the chart. Your words are read in your browser. They are not sent, kept or counted.',
            '- **The answer is a sentence,** and not “yes” or “no”. It says what these papers show, such as who was younger when it began, so it stays true however the question was meant. The questions in the table above are fixed, so there the answer can be “Yes”. When the 95% range includes “no difference”, the page says “Not sure”. It says “No clear difference” when the number is close to no difference and no check shows one either. A clear result that a check takes away is “Not sure” too.',
            '- **It says how it read you.** Under each answer stand the chart that was chosen and any words that the page does not know. Rules can misread a sentence, so look there before you use an answer. “Worse” can mean several things. Then the page takes the first result that enough families have on both sides, names it, and offers the others.',
            '- **When the data cannot answer,** because too few papers tell of it or because the page does not know the words, there is no chart, and the page says why.',
            f'- **What nobody asked.** The same comparison is made for every other result, and the page names those that are clearly different too. With so many comparisons about {100 - TRIED[1]} in 100 look clear by chance, so take them as questions to test.', '',
            '## How it is worked out', '',
            f'- **Who is in it.** Everyone with signs of the disease whose papers give what is shown and, for a comparison, also what people are compared by. Each person counts once, with one examination. Someone whose two results are known to be from days more than {word(SAME_TIME)} years apart is left out.',
            '- **What the values are.** Where a paper gives only a range for the age when it began, the middle is used, and the dot is a ring. A nerve that does not respond has a response of 0 and no speed. Speeds of children known to be under 5 are left out, because nerves are still speeding up at that age. In charts of how people walk, “in infancy” counts as age 1.',
            '- **Two people from different families.** Relatives are alike, and some families are large. So people are only compared with people from other families, and every two families weigh the same, however many people they have. The number says in how many of 100 such pairs the one from the group, or the one with more of what is compared by, has more of what is shown. When both have the same result, the pair counts as half. This is the concordance index, or (Somers’ D + 1) / 2. Two people who are alike in what is compared by are no pair. So two families weigh less when only some of their people differ in it, and the number can change a little when “Show” and “Compare by” trade places.',
            f'- **The 95% range** of that number is worked out with a formula that suits small groups, method 5 of {NEWCOMBE}, with families in the place of people. So a family counts as one, however many people it has. Where the families differ from each other more than the formula expects, the range is widened to what they show.',
            '- **A sign or a kind**, such as hearing loss, is compared by how many have it, with the range of [Newcombe 1998](https://pubmed.ncbi.nlm.nih.gov/9595617/) for the difference between two shares. Here every person counts. The range is as wide as with one person from each family, and wider when one family is much larger than the others. Three of the checks compare people two by two here as well: inside single papers, with as many years, and with the same gene change. They take the pairs in which only the one from the group has it, less the pairs in which only the other one has it.',
            f'- **Clear** means that the 95% range, as it is printed, leaves out “no difference”. Where nothing is going on, about {100 - TRIED[1]} comparisons in 100 still look clear, by chance. A chart of kinds, such as the type of nerve disease, makes one comparison for each kind. So when you try many charts, take a clear result as a question to test, not yet as a finding. A comparison needs at least {word(2 * LEAST)} families, with {word(LEAST)} or more on each side.', '',
            '## How a result is checked', '',
            f'- **Inside single papers.** Only people from the same paper are compared. They were chosen and tested more alike than people of different papers. Some papers looked for people with one sign, such as hearing loss or spastic paraplegia, so that sign is bound to be common there. A clear result is confirmed when it is clear there too.',
            f'- **As many years with the disease.** Only people who have had it about as long are compared, {word(WITHIN)} years apart at most.',
            f'- **Mainly a nerve disease.** In {sum(1 for v in next(v for v in page["variables"] if v["key"] == "illness")["values"] if v)} of the {len(page["ids"])} people the change shows itself mainly in another way, such as spastic paraplegia, and their age when it began is when that began. So a result is worked out once more with only the people described mainly with a nerve disease. Here too, a clear result is confirmed when it is clear there.',
            '- **The same gene change.** Only people with the same gene change are compared. When two results are set against each other, their relatives are in this check too.',
            '- **Silence taken as “no”.** Papers mostly name a sign when it is there. So a comparison by a sign is made once more as if silence meant that the sign was not there. People who are only drawn in a family tree are left out of this check, because the papers say nothing else of them.',
            f'- **Related families.** In {link(vague, paper)}, {word(one_origin()["related"])} of the {kin} families with T88P are related, and its authors suggest that the change goes back to one founder. It does not say which {word(one_origin()["related"])}. In the main result the {kin} count as separate families, and in this check as one.',
            '- **Without one paper.** A clear result is worked out again without each paper in turn. The page names the paper on which most of the result hangs, and says when too few people are left without it to tell. For the parts of the protein, the kinds of gene change and the classes in ClinVar, it does the same with each gene change.',
            f'- **When a difference is not seen.** The page says so when the number of a check comes within {NEAR} of 50, or falls on the other side, and the range of the check rules out the first number. For signs it is within {2 * NEAR} of 0. When the check has too few people to tell, the page says that instead.', '',
            '## How the numbers were tested', '',
            f'- **On made-up results.** For {TRIED[0]} of these comparisons, drawn at random in version {TRIED[3]}, the results were dealt out again among the families, once so that nothing is going on and once so that a difference stays. On average the 95% range held the right answer in {TRIED[1]} of 100 tries, and in the worst of them in {TRIED[2]}.',
            f'- **With a second program.** [`examples/any-chart.py`](../examples/any-chart.py) takes the link of a chart and works out its numbers from the public file, with other tools than the page. In version {AGREED[0]} both gave the same numbers for all {AGREED[1]:,} charts that can be made with everyone in them, and for {AGREED[2]:,} with only some people or without one paper ([`tools/compare_charts.py`](../tools/compare_charts.py)).',
            f'- **What stays open.** A range can be too narrow when there are only four or five families on one side and they are very unlike each other. Up to {word(len(page["repeats"]))} people may be in the data twice, because two papers may describe the same person. The page says so where it matters.', '',
            'The code is in [`tools/page/chart.js`](../tools/page/chart.js), [`tools/answer_chart.py`](../tools/answer_chart.py) and [`tools/answering.py`](../tools/answering.py).', '', made('answer_chart.py')]


if __name__ == '__main__':
    for v in for_page()['variables']: print(f"{v['part']:14} {v['key']:32} {v['kind']:7} {sum(x is not None for x in v['values']):4} {len(v.get('states', []))} {len(v.get('rings', []))} {len(v.get('absent', []))}")
    for question, address, _, got, answer, how, inner in short_answers():
        print(f"{question}\n    {answer}. {how}. Same paper: {inner}"); show = lambda name, r, without='': print(f"        {name:8} {ranged_words(r):60} {fate(r, got['main'], got['still']) if side(got['main'], got['still']) else ''} {without}")
        for name, r in got['checks'].items(): show(name, r)
        for name in ('one', 'gene'):
            if got[name]: show(name, got[name][1], got[name][0])
