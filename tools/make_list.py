"""Write the checking lists, accuracy/list-*.csv: what the tables hold on the people with one gene change, line by line, beside the words of the papers.

    tools/maps/list_words.csv   the words of the papers, as Claude Opus copied them, the columns of analysis.csv that rest on them, and the reason where a value needed a judgement
    make_places.py              adds where the words stand, and stops when a paper does not have them. It needs the papers, so it is not part of build.sh
    this script                 adds what we recorded, worked out from data/analysis.csv, so a list cannot say anything else than the tables

It stops when a value has no line, when a line rests on no column, when the words of a line do not speak of its columns, when something is left open without a reason,
or when two lines of a person say the same.
"""
import collections, itertools, re
from common import data, number, read, write

# The columns that need no line: names, counts, and what is worked out from other columns.
NO_LINE = {'record_id', 'source_id', 'paper', 'family_key', 'count_this_person', 'possible_repeat', 'possible_repeat_of', 'affected', 'only_in_family_tree', 'verified', 'facts_checked', 'variant_id', 'dna_change',
           'consequence', 'protein_region', 'clinvar_class', 'change_assumed', 'onset_group', 'onset_is_of', 'years_from_onset_to_exam', 'nerve_studies', 'nerve_study_used', 'age_at_nerve_study_years'}
# Not in the list, and its page says so.
SKIPPED = {'country', 'country_known_from', 'disease', 'disease_id', 'muscle_mri', 'biopsy'}

PARTS = ('line', 'heading', 'words', 'note', 'recorded', 'why', 'columns', 'place', 'link')   # of a line, for the web page. LINE in page/list.js takes them apart
silent = lambda v: v in ('', 'NR')
SIGN = {'hearing_loss': 'Hearing loss', 'pes_cavus': 'High arches (pes cavus)', 'scoliosis': 'Scoliosis', 'tremor': 'Tremor', 'ataxia': 'Ataxia', 'sensory_ataxia': 'Sensory ataxia', 'romberg_sign': 'Romberg’s test positive', 'pyramidal_signs': 'Pyramidal signs',
        'cognitive_or_learning_problem': 'A problem with thinking, memory or learning', 'motor_delay': 'Motor milestones came late', 'facial_weakness': 'Weakness of the face', 'cerebellar_signs': 'Cerebellar signs'}
OPEN = {'hearing_loss': 'hearing', 'pes_cavus': 'whether the arches are high', 'sensory_ataxia': 'whether the ataxia comes from lost feeling', 'facial_weakness': 'the strength of the face', 'cognitive_or_learning_problem': 'thinking, memory and learning'}
NOT = {'romberg_sign': 'Romberg’s test not positive', 'motor_delay': 'Motor milestones on time', 'cognitive_or_learning_problem': 'No problem with thinking, memory or learning'}
WEAK = {'hand_weakness': ('distal_arm_weakness', 'Hands', 'Hands: weak, and the weakness reaches the upper arm'), 'foot_weakness': ('distal_leg_weakness', 'Feet', 'Feet: weak, and the weakness reaches the thigh')}   # yes or no, the column with the grades, and the words
SCALE = {'CMTES': 'CMT examination score (CMTES)', 'CMTESv2': 'CMT examination score, version 2 (CMTESv2)'}


def age(x):
    """An age as people say it: 1.25 is 1 year 3 months, and .25 is 3 months."""
    n = number(x)
    if n == int(n): return f'age {n:g}'
    years, months = divmod(round(n * 12), 12)
    return ' '.join([f'{years} year{"s" * (years != 1)}'] * bool(years) + [f'{months} month{"s" * (months != 1)}'])


def change(a, on):
    copies = {'heterozygous': 'in one of the two copies of the gene', 'homozygous': 'in both copies of the gene'}.get(a['zygosity'])
    if 'protein_change' not in on: return copies[0].upper() + copies[1:]
    return a['protein_change'] + ('' if 'zygosity' not in on else f', {copies}' if copies else '. Left open: whether one or both copies are changed')


def person(a, on):
    exam = '' if 'age_at_exam_years' not in on else f"examined at age {a['age_at_exam_years']}" if not silent(a['age_at_exam_years']) else 'Left open: the age when examined'
    if 'sex' not in on: return exam[0].upper() + exam[1:]
    return a['sex'].capitalize() + (', ' if exam.startswith('exam') else '. ' if exam else '') + exam


def family(a, on):
    if a['inheritance_group'] == 'de novo': return {'yes': 'New in this person: neither parent has the change', 'assumed': 'Taken to be new in this person'}[a['family_de_novo']]
    return {'isolated case': 'Nobody else in the family is known to have the disease', 'dominant': 'Inheritance: dominant', 'inherited, mode not stated': 'Others in the family carry the change too', 'NR': 'Left open: whether others in the family have it'}[a['inheritance_group']]


def began(a, on):
    how, low, high = a['onset_known_as'], a['onset_min_years'], a['onset_max_years']
    if silent(how): return 'Left open: the age when the disease began'
    if a['onset_is_of'] != 'a neuropathy': return f"The start, before age 2, of {a['onset_is_of']}. Left open: the age when the nerve disease began"
    if how == 'word': return {'childhood or adolescence, age not given': 'Began in childhood. No age is given'}[a['onset_group']]
    if how == 'one age': return 'Began at ' + age(low)
    return f'Began before {age(high)}' if number(low) == 0 else f'Began at {round(number(low) * 12)} to {round(number(high) * 12)} months'


def walks(a, on):
    at = '' if silent(a['walking_age_years']) or 'walking_age_years' not in on else f" at age {a['walking_age_years']}"
    if 'walking' not in on: return {'no': 'Can still walk', 'yes': 'Can no longer walk'}[a['loss_of_ambulation']]
    return {'aid not stated': f'Can still walk{at}. Left open: whether with an aid', 'with braces': f'Walks with braces{at}', 'wheelchair or bed': f'Can no longer walk{at} (wheelchair or bed)'}[a['walking']]


def weak(a, on):
    limbs = [(part, far, a[sign] if silent(a[grades]) else a[grades]) for sign, (grades, part, far) in WEAK.items() if on & {sign, grades}]; steps = {v for *_, v in limbs}; both = ' and '.join(part.lower() for part, *_ in limbs)
    if all(map(silent, steps)): return f'Left open: the strength of the {both}'
    if steps == {'yes'}: return f'{both[0].upper()}{both[1:]}: weak, no grade given'
    known = [{'none': f'{part}: no weakness', 'no': f'{part}: no weakness', 'yes': f'{part}: weak, no grade given', 'grade 4': f'{part}: weak, grade 4', 'below grade 4': f'{part}: weak, below grade 4', 'reaches the upper arm or thigh': far, 'conflicting': f'{part}: the paper says both'}[v] for part, far, v in limbs if not silent(v)]
    return '. '.join(known + [f'Left open: the strength of the {part.lower()}' for part, _, v in limbs if silent(v)])


def feeling(a, on):
    loss, vibration = {'yes': 'Loss of feeling', 'no': 'No loss of feeling'}.get(a['sensory_loss']), {'yes': ', vibration sense reduced', 'no': ', vibration sense not reduced'}
    if not loss: return ('Vibration sense not reduced. ' if a['vibration_sense_reduced'] == 'no' else '') + 'Left open: whether feeling is lost'
    return loss + vibration.get(a['vibration_sense_reduced'], '. Left open: vibration sense')


def reflexes(a, on):
    knee, ankle = a['knee_reflexes'], a['ankle_reflexes']
    return f'Reflexes of the knees and ankles {knee}' if knee == ankle else f'Reflexes of the knees {knee}. Left open: the ankles' if silent(ankle) else f'Reflexes of the knees {knee}, of the ankles {ankle}'


def sign(column):
    def says(a, on):
        words = SIGN[column]
        return {'yes': words, 'no': NOT.get(column, f'No {words[0].lower()}{words[1:]}')}.get(a[column], f'Left open: {OPEN.get(column)}')
    return says


def scores(a, on):
    if 'fds' in on: return f"Functional disability scale (FDS): {a['fds']}"
    if 'cmtns' in on: return f"CMT neuropathy score (CMTNS): {a['cmtns']}. {'The version is not named' if a['cmtns_version'] == 'not named' else 'Version ' + a['cmtns_version']}"
    return '. '.join(f'{SCALE[name]}: {value}' for name, value in (x.rsplit(' ', 1) for x in a['other_scores'].split('; ')))


def scan(a, on): return {'normal': 'Brain scan normal, so the cerebellum has not shrunk', 'cerebellar atrophy': 'The cerebellum has shrunk, on a brain scan'}[a['brain_mri']]


NERVES = {'Median nerve, motor': ('median_motor_velocity_m_s', 'median_cmap_mv'), 'Ulnar nerve, motor': ('ulnar_motor_velocity_m_s', 'ulnar_cmap_mv'), 'Peroneal nerve, motor': ('peroneal_cmap_mv',), 'Sural nerve': ('sural_snap_uv',)}


def nerves(a, on):
    out, asked = [], [(nerve, [(c, a[c]) for c in columns if c in on]) for nerve, columns in NERVES.items()]
    for nerve, values in asked:
        if values and all(silent(v) for _, v in values): out.append(f'Left open: the {nerve[0].lower()}{nerve[1:]}')
        elif values: out.append(f'{nerve}: ' + ('no response' if all(v == 'absent' for _, v in values) else ', '.join(f"speed {v} m/s" if c.endswith('m_s') else f"response {v} {'mV' if c.endswith('mv') else 'µV'}" for c, v in values)))
    if len(out) > 1 and all(o.startswith('Left open') for o in out): return 'Left open: the numbers of the nerve tests'
    return '. '.join(out) + (f", at age {a['age_at_nerve_study_years']}" if 'age_at_nerve_study_years' in on else '')


def kind(a, on): return 'Left open: the type of nerve disease' if silent(a['neuropathy_group']) else f"Type of nerve disease: {a['neuropathy_group']}"
def counted_in(a, on): return 'Counted as a person with CMT2E'
def twice(a, on):
    """One of the two records names the other one. The line stands with both."""
    others = a['possible_repeat_of'].split('; ') if not silent(a['possible_repeat_of']) else [b['record_id'] for b in data('analysis') if a['record_id'] in b['possible_repeat_of'].split('; ')]
    return f"Perhaps the same person as {' or '.join(map(name_of, others))}. Counted as two people"
def again(a, on): return f"Not counted again: this is the person of {next(name_of(d['first_records'], True) for d in data('duplicates') if d['second_records'] == a['record_id'] and d['verdict'] == 'same person')}"
def other_gene(a, on): return 'Taken to be another person, so not recorded for this one'


# The columns that one sentence speaks of, and the function that says it. A line can hold several sentences.
SAYS = [({'protein_change', 'zygosity'}, change), ({'sex', 'age_at_exam_years'}, person), ({'inheritance_group', 'family_de_novo'}, family), *(({c}, sign(c)) for c in SIGN), ({'onset_min_years', 'onset_max_years', 'onset_known_as', 'onset_group'}, began),
        ({'walking', 'walking_age_years', 'loss_of_ambulation'}, walks), ({c for sign, (grades, *_) in WEAK.items() for c in (sign, grades)}, weak), ({'sensory_loss', 'vibration_sense_reduced'}, feeling), ({'knee_reflexes', 'ankle_reflexes'}, reflexes), ({'cmtns', 'cmtns_version', 'fds', 'other_scores'}, scores), ({'brain_mri', 'cerebellar_atrophy'}, scan),
        ({c for columns in NERVES.values() for c in columns} | {'age_at_nerve_study_years'}, nerves), ({'possible_repeat', 'possible_repeat_of'}, twice), ({'count_this_person'}, again), ({'affected'}, counted_in), ({'neuropathy_group'}, kind), ({'other_genetic_findings'}, other_gene)]


# What the words of a line have to speak of, by column, so that the columns of two lines cannot trade places unseen. A number has to stand in the words as well.
SPEAKS = {'protein_change': '98|293', 'zygosity': '98|het', 'sex': r'\b[mf]\b|male|woman|son|circle', 'age_at_exam_years': r'\d', 'inheritance_group': 'inherit|fam|novo|dominant|spor|origin', 'onset': 'onset|aao|walk|gait', 'motor_delay': 'motor|walk|dmm',
          'hearing_loss': 'hear|hl|cranial', 'facial_weakness': 'cranial', 'pes_cavus': 'cavus|foot|feet', 'scoliosis': 'scoliosis', 'tremor': 'tremor', 'ataxia': 'atax|drunken', 'sensory_ataxia': 'sensory ataxia', 'romberg_sign': 'romberg', 'pyramidal_signs': 'pyramidal',
          'cognitive_or_learning_problem': 'cognitive|memory|development', 'vibration_sense_reduced': 'vibration|modalit|sensory loss', 'cerebellar_signs': 'cerebellar', 'walking': 'walk|gait|ambul|mobility|scooter|falls', 'loss_of_ambulation': 'walk|gait|ambul|scooter|falls',
          'distal_arm_weakness': (arms := r'\b(ul|ue|muscles|muscular|upper)\b'), 'hand_weakness': arms, 'distal_leg_weakness': (legs := r'\b(ll|le|muscles|muscular|lower)\b'), 'foot_weakness': legs, 'sensory_loss': 'vibration|modalit|sensory loss', 'reflexes': 'reflex|dtr', 'cmtns': 'cmtns', 'fds': 'fds', 'other_scores': 'cmtes', 'brain_mri': 'mri|imaging', 'median': 'median|mncv', 'ulnar': 'ulnar|mncv', 'peroneal': 'peroneal|mncv|cmap', 'sural': 'sural|sensory nerves|mncv',
          'affected': 'disease|disorder|diagnosis|phenotype', 'neuropathy_group': 'neuropath|cmt|charcot|type', 'count_this_person': 'characterized', 'other_genetic_findings': 'ush2a'}
PRINTED = {'age_at_exam_years', 'cmtns', 'fds', 'other_scores', 'age_at_nerve_study_years', *(c for columns in NERVES.values() for c in columns)}


def off(line, a):
    """The columns of a line that its words do not speak of."""
    said, on = f"{line['heading']} {line['words']}".casefold(), line['columns'].split('; '); numbers = {float(n) for n in re.findall(r'\d+(?:\.\d+)?', said)}
    asked = [(c, next((p for k, p in SPEAKS.items() if c == k), None) or next((p for k, p in SPEAKS.items() if c.startswith(k) or c.endswith(k)), '')) for c in on]
    return [c for c, pattern in asked if line['words'] and (not re.search(pattern, said) or c in PRINTED and number(a[c].split(' ')[-1]) is not None and number(a[c].split(' ')[-1]) not in numbers)]


def name_of(record_id, short=False):
    """A person as the list names them: the paper, and what the paper calls the person."""
    p = next(p for p in data('individuals') if p['record_id'] == record_id); paper = next(a['paper'] for a in data('analysis') if a['record_id'] == record_id); label = p['individual_label']
    called = {'proband (adopted); mother of the other reported patient': 'the mother', "proband's son (her only biological child)": 'the son'}.get(p['relationship'], '' if label == 'NR' else label if re.search('[A-Za-z]', label) else f'patient {label}')
    return paper if short or not called else f'{paper}, {called[0].lower() + called[1:] if called.startswith("Patient ") else called}'


def recorded(a, columns):
    said, left = [], set(columns)
    for speaks_of, say in SAYS:
        if on := left & speaks_of: said.append(say(a, on)); left -= speaks_of
    if left: raise SystemExit(f"{a['record_id']}: no sentence for {left}")
    return '. '.join(said)


def lists():
    """The lines of each list, by gene change, in the order of list_words.csv."""
    who, out = {a['record_id']: a for a in data('analysis')}, collections.defaultdict(list)
    for w in read('tools', 'maps', 'list_words.csv'):
        a = who[w['record_id']]; columns = w['columns'].split('; '); lines = out[a['protein_change']]
        lines.append({'line': len(lines) + 1, 'record_id': w['record_id'], 'person': name_of(w['record_id']), 'heading': w['heading'], 'words': w['words'], 'note': w['note'], 'recorded': recorded(a, columns), 'why': w['why'], 'columns': w['columns'], 'place': w['place'], 'link': w['link']})
    for name, lines in out.items():
        have, wrong = collections.defaultdict(set), []
        for l in lines: have[l['record_id']] |= set(l['columns'].split('; '))
        for a in who.values():
            if a['protein_change'] != name: continue
            needed = {c for c, v in a.items() if c not in NO_LINE | SKIPPED and not silent(v)}
            needed |= {c for c, v in (('possible_repeat', 'yes'), ('count_this_person', 'no')) if a[c] == v} | ({'age_at_nerve_study_years'} if not silent(a['age_at_nerve_study_years']) else set())
            wrong += [f"{a['record_id']}: {c} has no line" for c in sorted(needed - have[a['record_id']])]
        twins = [k for k, n in collections.Counter((l['record_id'], l['recorded']) for l in lines).items() if n > 1]
        wrong += [f'{i} says twice: {words}' for i, words in twins] + [f"line {l['line']} has no place" for l in lines if l['words'] and not l['link']]
        wrong += [f"line {l['line']} leaves something open and gives no reason" for l in lines if 'Left open' in l['recorded'] and not l['why']] + [f"line {l['line']} does not speak of {c}" for l in lines for c in off(l, who[l['record_id']])]
        blocks = [i for i, _ in itertools.groupby(l['record_id'] for l in lines)]; wrong += [f'{i}: the lines do not stand together' for i in sorted({i for i in blocks if blocks.count(i) > 1})]
        if wrong: raise SystemExit(f'The checking list of {name}:\n' + '\n'.join(wrong))
    return out


def for_page():
    """The lists as the page needs them: each person with their lines."""
    out = {}
    for name, lines in lists().items():
        people = out[name] = []
        for l in lines:
            if not people or people[-1]['id'] != l['record_id']: people.append({'id': l['record_id'], 'name': l['person'], 'lines': []})
            people[-1]['lines'].append([l[k] for k in PARTS])
    return out


if __name__ == '__main__':
    for name, lines in lists().items():
        write(f'accuracy/list-{name.lower()}.csv', lines)
        print(f"accuracy/list-{name.lower()}.csv: {len(lines)} lines on {len({l['record_id'] for l in lines})} people")
