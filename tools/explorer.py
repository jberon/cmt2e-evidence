"""Explore the people (#/explore): the ways to arrange them, with the place of each person in each, by way of make_page.py.

The page draws, counts and compares in the browser: tools/page/explore.js. tools/compare_explorer.py counts the same once more from the files in data/, with code of its own.
Everyone who is counted is in it, also the people without signs of the disease. What the chart page has as well (answer_chart.py) has the same groups and the same words here.
The signs are not in this file: the page takes them from the records, as its page People does.
"""
import collections, functools
from answer_chart import NOT_ONE, OF_THE_GENE, variables
from answer_names import brief
from answer_over_time import years_with_it
from answer_walking import walkers, years
from common import data, number, read
from make_analysis import ELSEWHERE, REFLEXES, SIGNS as MAIN, WIDER
from make_figures import measured_by
from make_summaries import people_here

WHO, TIME, DISEASE, SEVERITY, SIGN, KNOWN = 'Who they are', 'Time', 'The disease', 'Severity', 'Signs', 'What is known'

# What the chart page has too: the name of the way in the address, which is the same as on the page People where that has it, the variable, the part of the list, other names for some of its values, and groups that a chart leaves out.
# Such a group is not exact. Its last entry names the groups that someone in it may belong to, so for these the papers do not say.
SAME = [
    ('change', 'protein_change', WHO, {}, []), ('region', 'protein_region', WHO, {}, []), ('kind', 'consequence', WHO, {}, []), ('copies', 'zygosity', WHO, {'homozygous': 'both', 'heterozygous': 'one'}, []),
    ('came', 'new_or_inherited', WHO, {'de novo': 'new'}, []), ('clinvar', 'clinvar_class', WHO, {}, []), ('sex', 'sex', WHO, {}, []),
    ('onset', 'onset_group', TIME, {}, [('childhood or adolescence, age not given', 'Childhood or adolescence, age not given', 'whose disease began in childhood or adolescence, age not given', ('under 2', '2 to 9', '10 to 19'))]),
    ('illness', 'illness', DISEASE, {}, []), ('type', 'neuropathy_group', DISEASE, {}, []),
    ('walks', 'walking', SEVERITY, {}, [('aid not stated', 'Walks, help not stated', 'who walks, help not stated', ('without an aid', 'with braces', 'with an aid'))]), ('hands', 'distal_arm_weakness', SEVERITY, {}, []), ('feet', 'distal_leg_weakness', SEVERITY, {}, []),
    ('knee', 'knee_reflexes', SIGN, {}, []), ('ankle', 'ankle_reflexes', SIGN, {}, []), ('paper', 'paper', KNOWN, {}, []),
]
# Numbers in groups: the way, the variable of the chart page, the part, the name, and from which number on each group counts.
BANDS = [
    ('examined', 'age_at_exam', TIME, 'Age when seen', [(0, 'under 18', 'Under 18', 'seen before age 18'), (18, '18 to 39', '18 to 39', 'seen at 18 to 39'), (40, '40 to 59', '40 to 59', 'seen at 40 to 59'), (60, '60 or over', '60 or over', 'seen at 60 or later')]),
    ('years', 'years_at_exam', TIME, 'Years since it began', [(0, 'under 10', 'Under 10 years', 'seen less than 10 years after it began'), (10, '10 to 19', '10 to 19 years', 'seen 10 to 19 years after it began'), (20, '20 to 29', '20 to 29 years', 'seen 20 to 29 years after it began'), (30, '30 or more', '30 years or more', 'seen 30 years or more after it began')]),
    ('score', 'cmtns_any', SEVERITY, 'CMT neuropathy score (CMTNS)', [(0, '0 to 10', '0 to 10', 'with a neuropathy score of 0 to 10'), (11, '11 to 20', '11 to 20', 'with a neuropathy score of 11 to 20'), (21, '21 or more', '21 or more', 'with a neuropathy score of 21 or more')]),
]
# What was measured: the words for someone who has it, for each item of measured_by(), and the three groups of results that the page People can choose by.
MEASURED = {
    'onset': 'whose age when it began is known, at least roughly', 'exam': 'whose age when examined is known', 'electrophysiology': 'with a nerve test result', 'walking': 'of whom the paper says how they walk', 'strength': 'with muscle strength in grades',
    'cmtns': 'with a CMT neuropathy score (CMTNS)', 'cmtes': 'with a CMT examination score (CMTES)', 'hearing': 'of whom the paper says how they hear', 'fds': 'with a disability score (FDS)', 'creatine-kinase': 'with a blood test for creatine kinase',
    'imaging': 'with an MRI of leg muscles or nerves, measured', 'biopsies': 'with a biopsy', 'again': 'examined more than once, with results', 'neurofilament': 'with a blood test for neurofilament light', 'cmtpeds': 'with a CMT score for children (CMTPedS)',
}
HELP = [('braces', 'Braces', 'who has had braces'), ('aid', 'A cane, a walker or another aid', 'who has used a cane, a walker or another aid'), ('wheelchair', 'A wheelchair, or in bed', 'who has depended on a wheelchair, or is in bed'), ('surgery', 'Foot or ankle surgery', 'who has had foot or ankle surgery')]
HELPED = {('braces', 'yes'): 'braces', ('how they walk', 'with braces'): 'braces', ('how they walk', 'with an aid'): 'aid', ('an aid since', None): 'aid', ('how they walk', 'wheelchair or bed'): 'wheelchair', ('a wheelchair since', None): 'wheelchair', ('foot or ankle surgery', 'yes'): 'surgery'}
LABORATORY = [('mouse', 'Mice', 'whose change was studied in mice'), ('patient_cell', 'Cells from patients', 'whose change was studied in cells from patients'), ('patient_tissue', 'Tissue from patients', 'whose change was studied in tissue from patients'),
              ('cell_and_protein', 'Other cells, or the protein alone', 'whose change was studied in other cells or as a protein alone'), ('none', 'No study was found', 'whose change no laboratory has studied, as far as was found')]


def seen(P):
    """For each person the age when seen, and the years since it began: at the examination, or where its age is not given, on the day when the paper tells how they walk, or of the nerve test."""
    walk = {w.person: w for w in walkers()}; first = lambda *some: next((x for x in some if x is not None), None); of = lambda p: walk.get(p['record_id'])
    return {'examined': [first(number(p['age_at_exam_years']), of(p) and of(p).age, number(p['age_at_nerve_study_years'])) for p in P], 'years': [first(years_with_it(p, 'fds'), of(p) and years(of(p)), years_with_it(p, 'median_cmap_mv')) for p in P]}


@functools.cache
def tied():
    """{a sign: the results that go along with it because of the way they are made}, by the main sign that stands for them. A sign in standard terms goes along with a main sign that is made from it, from a broader term or from a narrower one."""
    above = {r['hpo_id']: r for r in read('tools', 'maps', 'hpo_broader.csv')}; names = {i: r['hpo_label'] for i, r in above.items()}; over = lambda i: set().union(*({b} | over(b) for b in above[i]['broader'].split('; ') if b != 'NR')) if i in above else set()
    broader = {names[i]: {names[b] for b in over(i)} for i in above}; makes = {**{k: (set(v), set()) for k, v in MAIN.items()}, **{k: (set(yes), {t for some in no for t in some}) for k, (yes, no, _) in WIDER.items()}, **{k: (set(own) | {t for some in ELSEWHERE for t in some}, set()) for k, own in REFLEXES.items()}}
    makes['walking'] = makes['loss_of_ambulation']; out = {'loss_of_ambulation': ['walking', 'motor_delay']}   # to have lost it is the last step of walking, and who never walked is late in walking too
    for t in broader:
        if some := [k for k, (yes, no) in makes.items() if t in yes | no or any(t in broader.get(u, ()) or u in broader[t] for u in yes)]: out[t] = some
    return out


def of_kind(key, part, name, states, values, **more):
    """One way to arrange people. values: for each person the place of a group in states, or several where many is set, or None when it is not told."""
    used = {x for v in values if v is not None for x in (v if more.get('many') else [v])}
    return {'key': key, 'part': part, 'name': name, 'states': [list(s) for s in states], 'values': values, **{k: v for k, v in more.items() if v}} if used else None


def by_size(sets, states, ids):
    """Groups that someone can be in several of, the largest first: sets holds the people of each."""
    order = sorted(states, key=lambda s: -len(sets[s[0]] & set(ids))); return order, [[k for k, s in enumerate(order) if i in sets[s[0]]] for i in ids]


@functools.cache
def ways():
    P = people_here(); ids = [p['record_id'] for p in P]; V = {v['key']: v for v in variables(P)}; out = {}
    for key, of, part, names, more in SAME:
        v = V[of]; states = [(names.get(s[0], s[0]), *s[1:]) for s in v['states']] + [s[:3] for s in more]; extra = {s[0]: len(v['states']) + k for k, s in enumerate(more)}; at = [s[0] for s in states]
        out[key] = of_kind(key, part, v['name'], states, [extra.get(p[of]) if x is None else x for x, p in zip(v['values'], P)] if more else v['values'], sized=key in ('change', 'paper'), of=of, gene=of in OF_THE_GENE, vague=[(extra[s[0]], [at.index(x) for x in s[3]]) for s in more],
                           silent='It could not be looked up' if key == 'clinvar' else '')
    times = seen(P)
    for key, of, part, name, bands in BANDS: out[key] = of_kind(key, part, name, [b[1:] for b in bands], [None if x is None else max(k for k, b in enumerate(bands) if x >= b[0]) for x in times.get(key, V[of]['values'])], of=of)
    out['ill'] = of_kind('ill', DISEASE, 'With signs of the disease, or without', [('yes', 'With signs', 'with signs of the disease'), ('no', 'Without signs', 'without signs of the disease'), ('not known', 'Not known', 'whose health is not known')], [{'yes': 0, 'no': 1}.get(p['affected'], 2) for p in P])
    called = [name for name, _ in collections.Counter(p['disease'] for p in P if p['disease'] != 'NR').most_common()]; out['disease'] = of_kind('disease', DISEASE, 'Name of the disease in the paper', [(d, brief(d), f'described as having {brief(d)}') for d in called], [called.index(p['disease']) if p['disease'] != 'NR' else None for p in P], sized=True)
    homes = [[] if p['country'] in (*NOT_ONE, 'NR') else p['country'].split('; ') for p in P]; lands = [c for c, _ in sorted(collections.Counter(c for some in homes for c in some).items(), key=lambda x: (-x[1], x[0]))]
    out['country'] = of_kind('country', WHO, 'Country', [(c, c, f"from {'the ' * c.startswith(('United', 'Netherlands', 'Czech'))}{c}") for c in lands], [[lands.index(c) for c in some] or None for some in homes], many=True, sized=True)
    rows = measured_by(); had = lambda table: {r['record_id'] for r in data(table)}; sets = {key: who for key, _, who in rows} | {'scores': had('scores'), 'blood_tests': had('blood_tests'), 'pictures': {i for v in data('pictures') for i in v['record_ids'].split('; ')}}
    states, values = by_size(sets, [(key, name, MEASURED[key]) for key, name, _ in rows] + [('scores', 'Any severity score', 'with a severity score'), ('blood_tests', 'Any blood test', 'with a blood test'), ('pictures', 'Pictures in the paper', 'with pictures in the paper')], ids)
    out['has'] = of_kind('has', KNOWN, 'What was measured', states, values, many=True, both=True, sized=True, silent='None of these')
    helped = collections.defaultdict(set)
    for r in data('walking'):
        if what := HELPED.get((r['fact'], r['value'])) or HELPED.get((r['fact'], None)): helped[what].add(r['record_id'])
    out['help'] = of_kind('help', SEVERITY, 'Help they have had, at any age', HELP, [[k for k, h in enumerate(HELP) if i in helped[h[0]]] for i in ids], many=True, both=True, open=True, silent='The paper names no help')
    studied = collections.defaultdict(set)   # the altered protein is what counts, whichever change in the DNA makes it, as in not_studied() in make_summaries.py
    for s in data('variant_summary'): studied[s['protein_change']] |= {k for k, (kind, *_) in enumerate(LABORATORY) if kind != 'none' and s[kind + '_studies'] != '0'}
    out['lab'] = of_kind('lab', KNOWN, 'Laboratory work on their gene change', LABORATORY, [None if p['protein_change'] == 'NR' else sorted(studied[p['protein_change']]) or [len(LABORATORY) - 1] for p in P], many=True, both=True, gene=True, silent='The change is not named')
    order = 'change region kind copies came clinvar sex country onset examined years ill illness type disease walks hands feet score help knee ankle has lab paper'.split()
    if {k for k, v in out.items() if v} != set(order): raise SystemExit(f'explorer.py: the order of the ways leaves out or adds {set(order) ^ {k for k, v in out.items() if v}}')
    return [out[k] for k in order]


def for_page(): return {'ids': [p['record_id'] for p in people_here()], 'ways': ways(), 'tied': tied()}


if __name__ == '__main__':
    for w in ways():
        counts = [sum(k in v if w.get('many') else k == v for v in w['values'] if v is not None) for k in range(len(w['states']))]
        print(f"{w['part']:14} {w['key']:9} {w['name'][:38]:38} told {sum(v not in (None, []) for v in w['values']):4}  " + ', '.join(f'{s[1]} {n}' for s, n in list(zip(w['states'], counts))[:7])[:170])
