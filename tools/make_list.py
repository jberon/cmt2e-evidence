"""Write the checking lists: what the tables hold on a person, line by line, beside the words of the papers. accuracy/list-everyone.csv has everyone, for the page that shows one person
at a time (docs/review.html). accuracy/list-n98s.csv has the people with one gene change in one list, numbered from the first line to the last, for one sitting and for paper.

    tools/maps/list_words.csv   the words of the papers, as Claude Opus copied them, the columns of analysis.csv that rest on them, and the reason where a value needed a judgement
    make_places.py              adds where the words stand, and stops when a paper does not have them. It needs the papers, so it is not part of build.sh
    this script                 adds what we recorded, worked out from data/analysis.csv, so a list cannot say anything else than the tables

It stops when a value has no line, when a line rests on no column, when the words of a line do not speak of its columns, when something is left open without a reason,
when two lines of a person say the same, when nothing says whether or how someone is ill, or when two people would have the same name.
"""
import collections, functools, itertools, re
from common import data, many, number, read, write
from make_analysis import NERVES as MEASURED, results_for

# The columns that need no line: names, counts, and what is worked out from other columns. For some of them checked() asks for a line where it matters.
NO_LINE = {'record_id', 'source_id', 'paper', 'family_key', 'count_this_person', 'possible_repeat', 'possible_repeat_of', 'affected', 'only_in_family_tree', 'verified', 'facts_checked', 'variant_id', 'dna_change',
           'consequence', 'protein_region', 'clinvar_class', 'change_assumed', 'onset_group', 'onset_is_of', 'years_from_onset_to_exam', 'nerve_studies', 'nerve_study_used', 'age_at_nerve_study_years'}
# Not in the list, and its page says so. The disease stands there only for someone of whom nothing else tells an illness.
SKIPPED = {'country', 'country_known_from', 'disease', 'disease_id', 'muscle_mri', 'biopsy'}

ONE_SITTING = ('N98S',)   # the changes that have a list of their own, for one sitting
PARTS = ('line', 'heading', 'words', 'note', 'recorded', 'why', 'columns', 'place', 'link')   # of a line, for the web page. LINE in page/list.js takes them apart
silent = lambda v: v in ('', 'NR')
SIGN = {'hearing_loss': 'Hearing loss', 'pes_cavus': 'High arches (pes cavus)', 'scoliosis': 'Scoliosis', 'tremor': 'Tremor', 'ataxia': 'Ataxia', 'sensory_ataxia': 'Sensory ataxia', 'romberg_sign': 'Romberg’s test positive', 'pyramidal_signs': 'Pyramidal signs',
        'cognitive_or_learning_problem': 'A problem with thinking, memory or learning', 'motor_delay': 'Motor milestones came late', 'facial_weakness': 'Weakness of the face', 'cerebellar_signs': 'Cerebellar signs'}
OPEN = {'hearing_loss': 'hearing', 'pes_cavus': 'whether the arches are high', 'sensory_ataxia': 'whether the ataxia comes from lost feeling', 'facial_weakness': 'the strength of the face', 'cognitive_or_learning_problem': 'thinking, memory and learning', 'scoliosis': 'whether the spine is curved',
        'tremor': 'tremor', 'ataxia': 'ataxia', 'romberg_sign': 'Romberg’s test', 'pyramidal_signs': 'pyramidal signs', 'cerebellar_signs': 'cerebellar signs', 'motor_delay': 'when the motor milestones came'}
NOT = {'romberg_sign': 'Romberg’s test not positive', 'motor_delay': 'Motor milestones on time', 'cognitive_or_learning_problem': 'No problem with thinking, memory or learning'}
WEAK = {'hand_weakness': ('distal_arm_weakness', 'Hands', 'Hands: weak, and the weakness reaches the upper arm'), 'foot_weakness': ('distal_leg_weakness', 'Feet', 'Feet: weak, and the weakness reaches the thigh')}   # yes or no, the column with the grades, and the words
SCALE = {'CMTES': 'CMT examination score (CMTES)', 'CMTESv2': 'CMT examination score, version 2 (CMTESv2)', 'CMTPedS': 'CMT Pediatric Scale (CMTPedS)'}
row = lambda table, record_id: next(r for r in data(table) if r['record_id'] == record_id)
paper_of = lambda record_id: row('analysis', record_id)['paper']


def age(x):
    """An age as people say it: 1.25 is 1 year 3 months, and .25 is 3 months."""
    n = number(x)
    if n == int(n): return f'age {n:g}'
    years, months = divmod(round(n * 12), 12)
    return ' '.join([f'{years} year{"s" * (years != 1)}'] * bool(years) + [f'{months} month{"s" * (months != 1)}'])


def change(a, on):
    copies = {'heterozygous': 'in one of the two copies of the gene', 'homozygous': 'in both copies of the gene'}.get(a['zygosity'])
    if 'protein_change' not in on: return copies[0].upper() + copies[1:]
    said = a['protein_change'] + ('' if 'zygosity' not in on else f', {copies}' if copies else '. Left open: whether one or both copies are changed')
    return said + (f". A second change in the same gene: {a['second_variant_id'].split(':')[1]}" if 'second_variant_id' in on else '')


def person(a, on):
    exam = '' if 'age_at_exam_years' not in on else f"examined at age {a['age_at_exam_years']}" if not silent(a['age_at_exam_years']) else 'Left open: the age when examined'
    if 'sex' not in on: return exam[0].upper() + exam[1:]
    return a['sex'].capitalize() + (', ' if exam.startswith('exam') else '. ' if exam else '') + exam


def relatives():
    """What the papers say of a relative who is ill, for the people of whom they do not say whether they inherited the change."""
    without = {f['family_key'] for f in data('families') if not silent(f['affected_relatives_without_it']) and int(f['affected_relatives_without_it'])}
    return {p['record_id']: f"A relative who is ill {'does not have the change' if p['family_key'] in without else 'has the change too'}. Left open: whether this person inherited it" for p in data('individuals')
            if p['family_key'] in without or p['inheritance_reported'].startswith('an affected relative carries the change too, but it may be new')}


RELATIVE = relatives()


def family(a, on):
    if silent(a['inheritance_group']) and a['record_id'] in RELATIVE: return RELATIVE[a['record_id']]
    if a['inheritance_group'] == 'de novo': return {'yes': 'New in this person: neither parent has the change', 'assumed': 'Taken to be new in this person'}[a['family_de_novo']]
    said = {'isolated case': 'Nobody else in the family is known to have the disease', 'dominant': 'Inheritance: dominant', 'recessive': 'Inheritance: recessive', 'inherited, mode not stated': 'Others in the family carry the change too', 'NR': 'Left open: whether others in the family have it',
            'from a mosaic parent': 'From a parent who has the change in only some of the cells (mosaic)', 'mosaic': 'The change is in only some of this person’s cells (mosaic)'}[a['inheritance_group']]
    if a['affected'] == 'no': said = said.replace('Inheritance:', 'Inheritance in the family:')
    return said + ('. The change is new in this family' if 'family_de_novo' in on and a['family_de_novo'] == 'yes' else '')


def when(a):
    """The time of life where the paper gives a word and no age."""
    if a['onset_group'] == 'under 2': return 'infancy, which we count as before age 2'
    said = row('individuals', a['record_id'])['onset_text'].casefold()
    return 'adolescence' if 'adolescence' in said else 'childhood' if 'childhood' in said else 'childhood or adolescence'


def began(a, on):
    how, low, high = a['onset_known_as'], a['onset_min_years'], a['onset_max_years']
    if silent(how): return 'Left open: the age when the disease began'
    if a['onset_is_of'] == 'a suspected mitochondrial disease': return f"The start, before age 2, of {a['onset_is_of']}. Left open: the age when the nerve disease began"
    of = '' if a['onset_is_of'] == 'a neuropathy' else f", as {a['onset_is_of']}"
    if how == 'word': return f'Began in {when(a)}{of}. No age is given'
    if how == 'one age': return f'Began at {age(low)}{of}'
    if number(low) == 0: return f'Began before {age(high)}{of}'
    return (f'Began at {round(number(low) * 12)} to {round(number(high) * 12)} months' if number(high) < 2 else f'Began between age {low} and {high}') + of


def walks(a, on):
    if 'walking' in on and a['walking'] == 'wheelchair or bed': return (f"At age {a['walking_age_years']}, cannot walk" if 'walking_age_years' in on and not silent(a['walking_age_years']) else 'Cannot walk') + ' (wheelchair or bed)'
    at = '' if silent(a['walking_age_years']) or 'walking_age_years' not in on else f" at age {a['walking_age_years']}"
    if 'walking' not in on: return {'no': 'Can still walk', 'yes': 'Can no longer walk'}[a['loss_of_ambulation']]
    return {'without an aid': f'Walks without an aid{at}', 'aid not stated': f'Can still walk{at}. Left open: whether with an aid', 'with braces': f'Walks with braces{at}', 'with an aid': f'Walks with an aid{at}'}[a['walking']]


def weak(a, on):
    limbs = [(part, far, a[sign] if silent(a[grades]) else a[grades]) for sign, (grades, part, far) in WEAK.items() if on & {sign, grades}]; steps = {v for *_, v in limbs}; both = ' and '.join(part.lower() for part, *_ in limbs)
    if all(map(silent, steps)): return f'Left open: the strength of the {both}'
    if steps == {'yes'}: return f'{both[0].upper()}{both[1:]}: weak, no grade given'
    known = [{'none': f'{part}: no weakness', 'no': f'{part}: no weakness', 'yes': f'{part}: weak, no grade given', 'grade 4': f'{part}: weak, grade 4', 'below grade 4': f'{part}: weak, below grade 4', 'reaches the upper arm or thigh': far, 'conflicting': f'{part}: the paper says both'}[v] for part, far, v in limbs if not silent(v)]
    return '. '.join(known + [f'Left open: the strength of the {part.lower()}' for part, _, v in limbs if silent(v)])


def feeling(a, on):
    loss, vibration = {'yes': 'Loss of feeling', 'no': 'No loss of feeling'}.get(a['sensory_loss']), {'yes': ', vibration sense reduced', 'no': ', vibration sense not reduced'}
    if not loss: return ('Vibration sense not reduced. ' if a['vibration_sense_reduced'] == 'no' else '') + 'Left open: whether feeling is lost'
    return loss + (vibration.get(a['vibration_sense_reduced'], '. Left open: vibration sense') if 'vibration_sense_reduced' in on else '')


def reflexes(a, on):
    knee, ankle = a['knee_reflexes'], a['ankle_reflexes']
    if silent(knee) and silent(ankle): return 'Left open: the reflexes'
    if silent(knee): return f'Reflexes of the ankles {ankle}'
    return f'Reflexes of the knees and ankles {knee}' if knee == ankle else f'Reflexes of the knees {knee}. Left open: the ankles' if silent(ankle) else f'Reflexes of the knees {knee}, of the ankles {ankle}'


def sign(column):
    def says(a, on):
        words = SIGN[column]
        return {'yes': words, 'no': NOT.get(column, f'No {words[0].lower()}{words[1:]}')}.get(a[column], f'Left open: {OPEN[column]}')
    return says


def scores(a, on):
    said = []
    if 'fds' in on: said.append(f"Functional disability scale (FDS): {a['fds']}")
    if 'cmtns' in on: said.append(f"CMT neuropathy score (CMTNS): {a['cmtns']}. {'The version is not named' if a['cmtns_version'] == 'not named' else 'Version ' + a['cmtns_version']}")
    if 'other_scores' in on:
        found = re.findall(r'(\w+) (\d+)(?: \((.*?)\))?(?:; |$)', a['other_scores'])
        for name, some in itertools.groupby(found, lambda f: f[0]): said.append(f'{SCALE[name]}: ' + ', '.join(value + {'': '', 'first visit': ' at the first visit'}.get(visit, f' {visit}') for _, value, visit in some))
    return '. '.join(said)


def scan(a, on):
    return {'normal': 'Brain scan normal, so the cerebellum has not shrunk', 'cerebellar atrophy': 'The cerebellum has shrunk, on a brain scan', 'small vessel disease': 'Brain scan: disease of the small blood vessels. The cerebellum has not shrunk',
            'mild white matter lesions': 'Brain scan: mild lesions of the white matter. The cerebellum has not shrunk', 'not done': 'No brain scan was made'}[a['brain_mri']]


NERVES = {'Median nerve, motor': ('median_motor_velocity_m_s', 'median_cmap_mv'), 'Ulnar nerve, motor': ('ulnar_motor_velocity_m_s', 'ulnar_cmap_mv'), 'Peroneal nerve, motor': ('peroneal_cmap_mv',), 'Sural nerve': ('sural_snap_uv',)}


def measured(a, column):
    """What the paper prints for one of these columns: both sides, where it has both, or the words that stand in place of a number."""
    found = results_for(*MEASURED[column], [e for e in data('electrophysiology') if (e['record_id'], e['study_number']) == (a['record_id'], a['nerve_study_used'])])
    return list(dict.fromkeys(e['value'] for e in [e for e in found if e['stimulation_site'] in ('wrist', 'ankle')] or found))


def result(a, column, value):
    """One result of a nerve in words. Our table has the mean of the two sides, so both are named."""
    what, unit, sides = 'speed' if column.endswith('m_s') else 'response', 'm/s' if column.endswith('m_s') else 'mV' if column.endswith('mv') else 'µV', measured(a, column)
    if number(value) is not None: return f'{what} {value} {unit}' + (f" (the mean of {' and '.join(sides)})" if len(sides) > 1 else '')
    if value != 'in words or a range': return f'{what} {value}'
    return f"{what} {' and '.join(re.sub(r'(?<=[0-9])\s*–\s*(?=[0-9])', ' to ', v) for v in sides)}" + (f' {unit}' if re.search(r'\d', sides[0]) else '')


def nerves(a, on):
    if on == {'age_at_nerve_study_years'}: return f"The nerves were tested at age {a['age_at_nerve_study_years']}"
    out, asked = [], [(nerve, [(c, a[c]) for c in columns if c in on]) for nerve, columns in NERVES.items()]
    for nerve, values in asked:
        if values and all(silent(v) for _, v in values): out.append(f'Left open: the {nerve[0].lower()}{nerve[1:]}')
        elif values: out.append(f'{nerve}: ' + ('no response' if all(v == 'absent' for _, v in values) else ', '.join(result(a, c, v) for c, v in values)))
    if len(out) > 1 and all(o.startswith('Left open') for o in out): return 'Left open: the numbers of the nerve tests'
    return '. '.join(out) + (f", at age {a['age_at_nerve_study_years']}" if 'age_at_nerve_study_years' in on else '')


def kind(a, on): return 'Left open: the type of nerve disease' if silent(a['neuropathy_group']) else f"Type of nerve disease: {a['neuropathy_group']}{' (axonal and demyelinating)' * (a['neuropathy_group'] == 'mixed')}"
def counted_in(a, on):
    if 'disease' in on: return f"Ill, with {'a ' * bool(re.search('neuropathy$|paraplegia$', a['disease']))}{a['disease']}"
    return {'yes': 'This person is ill' if a['only_in_family_tree'] == 'yes' else 'Counted as a person with CMT2E', 'no': 'Carries the change and is not ill'}.get(a['affected'], 'Left open: whether this person is ill')
def twice(a, on):
    """One of the two records names the other one. The line stands with both."""
    others = a['possible_repeat_of'].split('; ') if not silent(a['possible_repeat_of']) else [b['record_id'] for b in data('analysis') if a['record_id'] in b['possible_repeat_of'].split('; ')]
    by_paper = [(paper, list(some)) for paper, some in itertools.groupby(others, paper_of)]
    return f"Perhaps the same person as {' or '.join(f'one of {len(some)} in {paper}' if len(some) > 2 else ' or '.join(names()[i] for i in some) for paper, some in by_paper)}. Counted as two people"
def again(a, on):
    """The same person stands in two or three papers, and counts where the paper says the most."""
    same = next(ids for d in data('duplicates') if d['verdict'] == 'same person' and a['record_id'] in (ids := f"{d['first_records']}; {d['second_records']}".split('; ')))
    return f"Not counted again: this is the person of {paper_of(next(i for i in same if row('analysis', i)['count_this_person'] == 'yes'))}"
def other_gene(a, on):
    found = row('individuals', a['record_id'])['other_genetic_findings']
    return 'Taken to be another person, so not recorded for this one' if silent(found) else f"Also found, in another gene: {re.sub(r' [(]LP[)]$', '', found.split(';')[0])}"


# The columns that one sentence speaks of, and the function that says it. A line can hold several sentences.
SAYS = [({'protein_change', 'zygosity', 'second_variant_id'}, change), ({'sex', 'age_at_exam_years'}, person), ({'inheritance_group', 'family_de_novo'}, family), *(({c}, sign(c)) for c in SIGN), ({'onset_min_years', 'onset_max_years', 'onset_known_as', 'onset_group'}, began),
        ({'walking', 'walking_age_years', 'loss_of_ambulation'}, walks), ({c for sign, (grades, *_) in WEAK.items() for c in (sign, grades)}, weak), ({'sensory_loss', 'vibration_sense_reduced'}, feeling), ({'knee_reflexes', 'ankle_reflexes'}, reflexes), ({'cmtns', 'cmtns_version', 'fds', 'other_scores'}, scores), ({'brain_mri', 'cerebellar_atrophy'}, scan),
        ({c for columns in NERVES.values() for c in columns} | {'age_at_nerve_study_years'}, nerves), ({'possible_repeat', 'possible_repeat_of'}, twice), ({'count_this_person'}, again), ({'affected', 'disease'}, counted_in), ({'neuropathy_group'}, kind), ({'other_genetic_findings'}, other_gene)]

# The order of topics for each person in the list of everyone: who they are, when it began, walking and scores, the exam, the scans and nerve tests, and what the record stands for.
ORDER = ('protein_change zygosity second_variant_id affected disease sex age_at_exam_years inheritance_group family_de_novo onset_min_years onset_max_years onset_known_as onset_group motor_delay walking walking_age_years loss_of_ambulation fds cmtns cmtns_version other_scores '
         'distal_arm_weakness hand_weakness distal_leg_weakness foot_weakness sensory_loss vibration_sense_reduced knee_reflexes ankle_reflexes pes_cavus scoliosis tremor ataxia sensory_ataxia romberg_sign cerebellar_signs pyramidal_signs hearing_loss facial_weakness '
         'cognitive_or_learning_problem brain_mri cerebellar_atrophy median_motor_velocity_m_s median_cmap_mv ulnar_motor_velocity_m_s ulnar_cmap_mv peroneal_cmap_mv sural_snap_uv age_at_nerve_study_years neuropathy_group other_genetic_findings possible_repeat '
         'possible_repeat_of count_this_person').split()


# What the words of a line have to speak of, by column, so that the columns of two lines cannot trade places unseen. A number has to stand in the words as well. Where the words do not speak of it, the reason has to.
ARMS, LEGS = r'\b(ul|ue|muscles|muscular|upper)\b|arm|hand|wrist|grip|finger|muscle strength|muscle weakness', r'\b(ll|le|muscles|muscular|lower)\b|leg|foot|feet|flexion|ankle|muscle strength|muscle weakness'
ALL_SIGNS = 'normal neurological examination|other findings|additional symptoms'   # said of everything that an exam can show
SPEAKS = {'zygosity': 'het|hom|htz|cop(y|ies)|allele|dominant|changed letter', 'second_variant_id': r'c\.', 'sex': r'\b[mf]\b|male|man\b|son\b|daughter|mother|father|brother|sister|girl|boy|\b(he|she|his|her)\b|[♀♂]|circle|square', 'age_at_exam_years': r'\d|year', 'inheritance_group': r'inherit|fam|novo|dominant|recessive|spor|origin|segregat|mosaic|parent|paternal|maternal|father|mother|relative|generation|\b(ad|ar|as)\b',
          'family_de_novo': 'novo|new|parent|mosaic', 'onset': r'onset|aao|aoo|walk|gait|developed|start|first|since|began|infan|child', 'motor_delay': 'motor|walk|dmm|milestone|development', 'hearing_loss': r'hear|hl|cranial|deaf|auditory', 'facial_weakness': 'cranial|facial|face', 'pes_cavus': 'cavus|foot|feet|arches', 'scoliosis': 'scoliosis|spine',
          'tremor': 'tremor', 'ataxia': 'atax|drunken', 'sensory_ataxia': 'atax', 'romberg_sign': 'romberg', 'pyramidal_signs': 'pyramidal|motor neuron|spastic|plantar response|babinski|pathological reflex|brisk', 'cognitive_or_learning_problem': 'cognitive|memory|development|dementia|learning|intellectual|mental',
          'vibration_sense_reduced': 'vibrat|modalit|sens', 'cerebellar_signs': 'cerebell|atax|dysmetria', 'walking': r'walk|gait|ambul|mobility|scooter|fall|fds|running|steppage|wheelchair|orthos|afo|brace|\baids?\b', 'loss_of_ambulation': r'walk|gait|ambul|mobility|scooter|fall|fds|running|steppage|wheelchair|orthos|afo|brace|\baids?\b',
          'distal_arm_weakness': ARMS, 'hand_weakness': ARMS, 'distal_leg_weakness': LEGS, 'foot_weakness': LEGS, 'sensory_loss': 'vibrat|modalit|sens|pinprick|touch', 'reflexes': r'reflex|dtr|jerk|\b[pa]tr\b', 'cmtns': 'cmtns|neuropathy score', 'fds': 'fds', 'other_scores': 'cmtes|cmtpeds', 'brain_mri': 'mri|imaging|cerebell|brain',
          'cerebellar_atrophy': 'mri|imaging|cerebell|brain', 'median': 'median|mncv|nerves|, m|upper', 'ulnar': 'ulnar|mncv|nerves|, u|upper', 'peroneal': 'peroneal|mncv|cmap|nerves|lower', 'sural': 'sural|sensory|mncv|nerves|snap', 'affected': 'disease|disorder|diagnosis|phenotype|affected|ipn|cmt|hmn|asymptomatic|healthy', 'disease': 'disease|disorder|neuropath|cmt|ipn|hmn|spasms', 'neuropathy_group': 'neuropath|cmt|charcot|type|axonal|demyelinat|conduction',
          'possible_repeat': '', 'count_this_person': '', 'other_genetic_findings': 'ush2a|gjb2|notch3', 'age_at_nerve_study_years': r'\d'}
PRINTED = {'age_at_exam_years', 'cmtns', 'fds', 'other_scores', 'age_at_nerve_study_years', *(c for columns in NERVES.values() for c in columns)}
IN_WORDS = {w: n for n, w in enumerate('zero one two three four five six seven eight nine ten eleven twelve'.split())}


NUMBER = r'(?<![\d.])\d+(?:\.\d+)?'
spoken = lambda c: SPEAKS.get(c) or next((p for k, p in SPEAKS.items() if c.startswith(k) or c.endswith(k)), '')
WHEN = r'\bonset|infan|childhood|adolescen|\bsince\b|\bbirth\b|\bdecade\b'   # how papers say when it began, besides an age
A_CHANGE = r'\b[cp]\.\S+'
codons = lambda a: [n for v in (a['protein_change'], a['dna_change']) for n in re.findall(r'\d+', v)[:1]]


def asked(a, c):
    """The numbers that have to stand in the words for a column."""
    if c == 'other_scores': return [float(n) for n in re.findall(r' (\d+)', a[c])]
    out = [number(a[c].split(' ')[-1])] if c in PRINTED else []
    if c in MEASURED and out != [None]: out = [number(n) for v in measured(a, c) for n in re.findall(r'\d+(?:\.\d+)?', v)] or out
    return [n for n in out if n is not None]


def off(line, a):
    """The columns of a line that neither its words nor its reason speak of."""
    def missing(c, said):
        numbers = {float(n) for n in re.findall(r'\d+(?:\.\d+)?', said)} | {float(n) for w, n in IN_WORDS.items() if re.search(rf'\b{w}\b', said)}
        if c == 'protein_change' or c == 'zygosity' and silent(a[c]): return not any(re.search(rf'(?<!\d){n}(?!\d)', said) for n in codons(a))
        if not re.search(spoken(c), said) and not (c in {*SIGN, *WEAK, 'sensory_loss', 'vibration_sense_reduced', 'knee_reflexes', 'ankle_reflexes'} and re.search(ALL_SIGNS, said)): return True
        return any(n not in numbers for n in asked(a, c))
    said = f"{line['heading']} {line['words']}".casefold()
    return [c for c in line['columns'].split('; ') if line['words'] and missing(c, said) and missing(c, f"{said} {line['note']} {line['why']}".casefold())]


def marks(line, a):
    """Where in a long sentence the words stand that speak of its columns, as the letters at which a marking begins and ends. A short one needs none."""
    words, low, on = line['words'], line['words'].casefold(), set()
    if line['heading'] or len(words) < 90 or len(low) != len(words): return []
    for c in line['columns'].split('; '):
        ages = [n for k in ('onset_min_years', 'onset_max_years', 'walking_age_years', 'loss_of_ambulation_age_years') if c == k or c == 'onset_known_as' and k.startswith('onset') for n in [number(a.get(k, ''))] if n is not None]
        numbers = {w for n in asked(a, c) + ages for w in (f'{n:g}', *(w for w, v in IN_WORDS.items() if v == n))}
        found = [rf'\S*(?<!\d){n}(?!\d)\S*' for n in codons(a)] if c == 'protein_change' else [rf'(?<![\w.]){re.escape(n)}{"0*" if "." in n else r"(?:[.]0+)?"}(?![\w]|\.\d)' for n in numbers] + [p for p in [WHEN if c.startswith('onset') else A_CHANGE if c == 'second_variant_id' else spoken(c)] if p and not c.startswith('age_at')]
        on |= {k for p in found for m in re.finditer(p, low) if m[0] not in ('as', 'ad', 'ar') for k in range(m.start(), m.end())}
    letter, out = lambda k: 0 <= k < len(low) and (low[k].isalnum() or low[k] in '-–’\''), []
    for k in sorted(on):   # whole words, and one marking for words that follow each other
        if out and k < out[-1][1]: continue
        b = k; e = k + 1
        while letter(b) and letter(b - 1): b -= 1
        while letter(e - 1) and letter(e): e += 1
        if out and not low[out[-1][1]:b].strip(): out[-1][1] = e
        else: out.append([b, e])
    return [k for m in out for k in m] if sum(e - b for b, e in out) < .6 * len(words) else []


# People whom their paper gives no name or number, and two with the same one.
CALLED = {'PMC4877039-1': 'the mother', 'PMC4877039-2': 'the son', 'PMC4578331-1': 'the first of two with P8R', 'PMC4578331-2': 'the second of two with P8R', 'PMC8830812-39': 'III-2 of family FC804', 'PMC8830812-40': 'III-2 of family FC838',
          'PMC8418338-1': 'the donor of the P8R cell line', 'PMC11091643-3': 'the father of patient 2', **{f'PMC4367087-{n}': 'the index patient' for n in (1, 2, 3, 4)}}


@functools.cache
def names():
    """Everyone as the lists name them: the paper, and what it calls the person or, where it gives no name or number, who they are to someone it names."""
    def called(p):
        label, kin = p['individual_label'].replace('#', ''), p['relationship'].replace("'", '’')
        if label == 'NR': return '' if kin == 'NR' else f"{'a' if kin.startswith('relative') else 'the'} {kin}"
        return f'patient {label}' if not re.search('[A-Za-z]', label) else label[0].lower() + label[1:] if re.match('(Patient|Case|Individual) ', label) else label
    papers = {a['record_id']: a['paper'] for a in data('analysis')}
    return {i: ', '.join(filter(None, [papers[i], CALLED.get(i) or called(p)])) for p in data('individuals') if (i := p['record_id']) in papers}


def remarks(a):
    """What has to be known about a person before the lines are read."""
    return [words for said, words in ((a['only_in_family_tree'] == 'yes', 'The paper shows this person only in the drawing of a family tree.'), (silent(a['protein_change']) and silent(a['dna_change']), 'The paper names the gene, and not the change.')) if said]


def recorded(a, columns):
    said, left = [], set(columns)
    for speaks_of, say in SAYS:
        if on := left & speaks_of: said.append(say(a, on)); left -= speaks_of
    if left: raise SystemExit(f"{a['record_id']}: no sentence for {left}")
    if 'No ataxia' in said and 'No sensory ataxia' in said: said.remove('No sensory ataxia')   # the one says the other
    still = [s.removeprefix('Left open: ') for s in said if s.startswith('Left open: ') and '. ' not in s]
    if len(still) < 2: return '. '.join(said)
    return '. '.join([s for s in said if s.removeprefix('Left open: ') not in still] + [f"Left open: {', '.join(still[:-1])}{',' * any(',' in s or ' and ' in s for s in still)} and {still[-1]}"])


def seen_ill(a):
    """Whether what we hold on someone already tells that they are ill: when it began, the type, a score, an aid for walking or a sign."""
    return any(not silent(a[c]) for c in ('onset_known_as', 'neuropathy_group', 'fds', 'cmtns', 'other_scores')) or a['walking'] in ('with braces', 'with an aid', 'wheelchair or bed') or 'yes' in [a[c] for c in (*SIGN, *WEAK, 'sensory_loss')]


def checked(lines, people):
    """The lines again, if they hold everything that analysis.csv has on these people, and say it in words that speak of it. Stops otherwise."""
    who, have, wrong = {a['record_id']: a for a in people}, collections.defaultdict(set), []
    for l in lines: have[l['record_id']] |= set(l['columns'].split('; '))
    for i, a in who.items():
        needed = {c for c, v in a.items() if c not in NO_LINE | SKIPPED and not silent(v)}
        needed |= {c for c, yes in (('possible_repeat', a['possible_repeat'] == 'yes'), ('count_this_person', a['count_this_person'] == 'no'), ('affected', a['affected'] != 'yes' or a['only_in_family_tree'] == 'yes' or not seen_ill(a))) if yes} | ({'age_at_nerve_study_years'} if not silent(a['age_at_nerve_study_years']) else set())
        wrong += [f"{i}: {c} has no line" for c in sorted(needed - have[i])]
    twins = [k for k, n in collections.Counter((l['record_id'], l['recorded']) for l in lines).items() if n > 1]; at = lambda l: f"{l['record_id']}, line {l['line']},"
    wrong += [f'{i} says twice: {words}' for i, words in twins] + [f"{at(l)} has no place" for l in lines if l['words'] and not l['link']]
    wrong += [f"{at(l)} leaves something open and gives no reason" for l in lines if 'Left open' in l['recorded'] and not l['why']] + [f"{at(l)} does not speak of {c}" for l in lines for c in off(l, who[l['record_id']])]
    blocks = [i for i, _ in itertools.groupby(l['record_id'] for l in lines)]; wrong += [f'{i}: the lines do not stand together' for i in sorted({i for i in blocks if blocks.count(i) > 1})]
    if wrong: raise SystemExit('The checking list:\n' + '\n'.join(wrong[:20]) + f'\nand {len(wrong) - 20} more' * (len(wrong) > 20))
    return lines


def lines_of(people):
    """The lines on these people, in the order of list_words.csv and with no number yet."""
    who = {a['record_id']: a for a in people}
    return [{'line': 0, 'record_id': w['record_id'], 'person': names()[w['record_id']], 'heading': w['heading'], 'words': w['words'], 'note': w['note'], 'recorded': recorded(who[w['record_id']], w['columns'].split('; ')), 'why': w['why'],
             'columns': w['columns'], 'place': w['place'], 'link': w['link']} for w in read('tools', 'maps', 'list_words.csv') if w['record_id'] in who]


def lists():
    """The list for one sitting: everyone with one gene change, the lines numbered from the first to the last."""
    out = {}
    for name in ONE_SITTING:
        people = [a for a in data('analysis') if a['protein_change'] == name]; out[name] = checked([l | {'line': n} for n, l in enumerate(lines_of(people), 1)], people)
    return out


def everyone():
    """Everyone in the dataset, in the order of analysis.csv. The lines of each person follow one order of topics, and are numbered from 1 for each."""
    people, mine = data('analysis'), collections.defaultdict(list)
    for l in lines_of(people): mine[l['record_id']].append(l)
    return checked([l | {'line': n} for a in people for n, l in enumerate(sorted(mine[a['record_id']], key=lambda l: min(ORDER.index(c) for c in l['columns'].split('; '))), 1)], people)


def for_page():
    """The lists as the page needs them: each person with their lines."""
    out = {}
    for name, lines in lists().items():
        people = out[name] = []
        for l in lines:
            if not people or people[-1]['id'] != l['record_id']: people.append({'id': l['record_id'], 'name': l['person'], 'lines': []})
            people[-1]['lines'].append([l[k] for k in PARTS])
    return out


# What other tables hold on a person, result by result. The lists do not go through it, so the page says how much there is.
BESIDES = {'electrophysiology': ('nerve result', 'nerve results'), 'strength': ('grade of a muscle', 'grades of muscles'), 'imaging': ('value from a muscle scan', 'values from muscle scans'), 'blood_tests': ('blood test', 'blood tests'), 'biopsies': ('biopsy', 'biopsies')}
FOR_REVIEW = ('heading', 'words', 'note', 'recorded', 'why', 'place', 'link')   # of a line, and after them the marks. LINE in page/review.js takes them apart


def besides():
    """How many results the other tables hold on each person. Nerve results count only where some of them stand behind no line, and the page says where a paper gives them in words alone."""
    held, tested = {table: collections.Counter(r['record_id'] for r in data(table)) for table in BESIDES}, collections.defaultdict(list)
    for e in data('electrophysiology'): tested[e['record_id']].append(e)
    for a in data('analysis'):
        study = [e for e in tested[a['record_id']] if e['study_number'] == a['nerve_study_used']]
        behind = [id(e) for column, which in MEASURED.items() if a[column] != 'NR' for e in results_for(*which, study)]
        if len(set(behind)) == len(tested[a['record_id']]): held['electrophysiology'][a['record_id']] = 0
    only_words = {i for i, some in tested.items() if all(silent(e['value_number']) for e in some)}
    return lambda person: [many(n, *words) + ' in words' * (table == 'electrophysiology' and person in only_words) for table, words in BESIDES.items() if (n := held[table][person])]


def for_review():
    """Everyone, as the page that shows one person at a time needs them: who it is, what to know first, what other tables hold, and the lines."""
    people, mine, more = {a['record_id']: a for a in data('analysis')}, collections.defaultdict(list), besides()
    for l in everyone(): mine[l['record_id']].append([*(l[k] for k in FOR_REVIEW), marks(l, people[l['record_id']])])
    return [{'id': i, 'name': names()[i], 'change': next((v for v in (a['protein_change'], a['dna_change']) if not silent(v)), ''), 'paper': a['source_id'], 'first': remarks(a),
             'besides': more(i), 'lines': mine[i]} for i, a in people.items()]


if __name__ == '__main__':
    for name, lines in (lists() | {'everyone': everyone()}).items():
        write(f'accuracy/list-{name.lower()}.csv', lines)
        print(f"accuracy/list-{name.lower()}.csv: {len(lines)} lines on {len({l['record_id'] for l in lines})} people")
