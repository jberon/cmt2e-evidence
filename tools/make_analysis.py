"""Write data/analysis.csv: one row per person, with values grouped so they can be compared across papers.

Run after make_phenotypes.py. Every value is worked out from the other files in data/. Nothing here is a new reading of a
paper. The groupings of wording are in maps/analysis_groups.csv and maps/central_signs.csv. It stops if a wording has no group.

All nerve results in a row come from one study of that person, so the age beside them belongs to all of them. Where a person
was studied more than once, it is the study with the most of the six results, and the earliest of those.
"""
import collections, re, statistics, sys
from common import checked, counted, data, diseases, may_repeat, not_tested, number, plain, read, short, write

# A sign counts as present if any of its terms is present, and as absent if a term is absent and none is present. RULED_OUT_BY has the two exceptions.
SIGNS = {
    'hearing_loss': ('Hearing impairment', 'Sensorineural hearing impairment', 'Bilateral sensorineural hearing impairment', 'High-frequency sensorineural hearing impairment'),
    'pes_cavus': ('Pes cavus',),
    'scoliosis': ('Scoliosis', 'Kyphoscoliosis'),
    'tremor': ('Tremor', 'Hand tremor', 'Head tremor', 'Vocal tremor'),
    'ataxia': ('Ataxia', 'Gait ataxia', 'Limb ataxia', 'Sensory ataxia', 'Truncal ataxia'),
    'romberg_sign': ('Positive Romberg sign',),
    'pyramidal_signs': ('Babinski sign', 'Lower limb spasticity', 'Upper motor neuron dysfunction', 'Abnormal pyramidal sign'),
    'cognitive_or_learning_problem': ('Cognitive impairment', 'Intellectual disability', 'Mild intellectual disability', 'Dementia', 'Memory impairment', 'Specific learning disability'),
    'motor_delay': ('Motor delay', 'Delayed gross motor development', 'Delayed ability to walk', 'Inability to walk'),
    'loss_of_ambulation': ('Loss of ambulation', 'Inability to walk'),
    'facial_weakness': ('Weakness of facial musculature',),
    'vibration_sense_reduced': ('Impaired vibratory sensation',),
}
# For these two, one absent part is not enough. Someone has neither ataxia nor pyramidal signs only where the paper rules out the whole of it, or every sign of one group here.
RULED_OUT_BY = {
    'ataxia': (('Ataxia',), ('Gait ataxia', 'Limb ataxia')),
    'pyramidal_signs': (('Abnormal pyramidal sign',), ('Upper motor neuron dysfunction',), ('Babinski sign', 'Lower limb spasticity'), ('Babinski sign', 'Hyperreflexia')),
}
# Weak hands, weak feet and loss of feeling: papers word these in many ways, and some only grade the strength. Someone has the sign if any term of the first
# list is present, or if the grades show weakness. Someone does not have it if nothing shows it and every term of one group of the second list is absent, or
# the grades show full strength. Distal weakness counts for the hands or the feet only where the paper names the limb. Numbness and tingling are what someone
# feels, not what an examination finds, so they do not count as loss of feeling.
WIDER = {
    'hand_weakness': (('Distal upper limb muscle weakness', 'Hand muscle weakness', 'Wrist drop'),
                      (('Distal upper limb muscle weakness',), ('Distal muscle weakness',), ('Upper limb muscle weakness',), ('Muscle weakness',)), 'distal_arm_weakness'),
    'foot_weakness': (('Distal lower limb muscle weakness', 'Foot dorsiflexor weakness', 'Peroneal muscle weakness'),
                      (('Distal lower limb muscle weakness',), ('Distal muscle weakness',), ('Lower limb muscle weakness',), ('Muscle weakness',)), 'distal_leg_weakness'),
    'sensory_loss': (('Impaired vibratory sensation', 'Impaired pain sensation', 'Impaired temperature sensation', 'Impaired tactile sensation', 'Impaired distal tactile sensation',
                      'Impaired proprioception', 'Distal sensory impairment', 'Somatic sensory dysfunction'),
                     (('Somatic sensory dysfunction',), *(('Impaired vibratory sensation', other) for other in ('Impaired pain sensation', 'Impaired tactile sensation', 'Impaired distal tactile sensation'))), None),
}
# Tendon reflexes in the legs: absent, reduced and brisk. What is said of the knee or ankle itself counts first, then of the legs, then of the whole body.
REFLEXES = {
    'knee_reflexes': ('Absent patellar reflexes', 'Decreased patellar reflex', 'Hyperactive patellar reflex'),
    'ankle_reflexes': ('Absent Achilles reflex', 'Decreased Achilles reflex', 'Hyperactive Achilles reflex'),
}
ELSEWHERE = ('Areflexia of lower limbs', 'Hyporeflexia of lower limbs', 'Lower limb hyperreflexia'), ('Areflexia', 'Hyporeflexia', 'Hyperreflexia')
# What a paper says of the cerebellum, of the kind of ataxia and of scans of the brain. The standard terms do not keep these
# apart, so maps/central_signs.csv says what each wording means. A wording that this finds and the map does not have stops the script.
CENTRAL = re.compile(r'cerebell|brain|neuro-?imaging|white matter|small vessel|(sensory|sensitive|peripheral) ataxia|atax.*neuropathy', re.I)
NERVES = {
    'median_motor_velocity_m_s': ('median', 'motor nerve conduction velocity'),
    'median_cmap_mv': ('median', 'CMAP'),
    'ulnar_motor_velocity_m_s': ('ulnar', 'motor nerve conduction velocity'),
    'ulnar_cmap_mv': ('ulnar', 'CMAP'),
    'peroneal_cmap_mv': ('peroneal', 'CMAP'),
    'sural_snap_uv': ('sural', 'SNAP'),
}
# A paper may say only that no nerve, no sensory nerve or no nerve of the legs gave a response. That holds for each nerve of the group.
WHOLE = {'all nerves': ('median', 'ulnar', 'peroneal', 'sural'), 'all sensory nerves': ('sural',), 'lower limb (unspecified)': ('peroneal', 'sural')}
MOTOR, SENSORY = ('CMAP', 'motor nerve conduction velocity'), ('SNAP', 'sensory nerve conduction velocity')
# Where weakness shows first in this disease. The weakest of the parts listed decides. Where the hand or foot is weak, and the paper also grades the upper arm
# or the thigh and finds weakness there, the last step holds, as it does for the three plus signs of the papers that print steps.
STRENGTH = {
    'distal_arm_weakness': ('arm', ('hand muscles', 'finger extension and flexion', 'distal muscles', 'all other muscles'), ('arm abduction', 'arm flexion', 'proximal muscles')),
    'distal_leg_weakness': ('leg', ('ankle dorsiflexion', 'distal muscles'), ('hip flexion', 'knee extension', 'proximal muscles')),
}
WEAKER = ('none', 'grade 4', 'below grade 4', 'reaches the upper arm or thigh')


def onset_group(x):
    return 'under 2' if x < 2 else '2 to 9' if x < 10 else '10 to 19' if x < 20 else '20 or over'


def known_as(group, first, last):
    """How a paper gives the age when the disease began. NR where it says nothing, or only something like "early-onset", which fits no band."""
    return 'one age' if first == last != 'NR' else 'range' if first != 'NR' else 'word' if group != 'NR' else 'NR'


def results_for(nerve, measure, study):
    """What one study says of one nerve. Without a result for the nerve and measure, any that says there was no response to measure.
    The sural nerve is only sensory, so its "response" needs no further name."""
    exact = [e for e in study if (e['nerve'], e['measure']) == (nerve, measure)]
    kind = SENSORY if nerve == 'sural' else MOTOR
    return exact or [e for e in study if e['nerve'] == nerve == 'sural' and e['measure'] == 'response (type not stated)'
                     or e['no_response'] == 'yes' and e['measure'] in (*kind, 'response (type not stated)') and (e['nerve'] == nerve or nerve in WHOLE.get(e['nerve'], ()))]


def nerve_result(results):
    """Mean of the numbers printed for the sides; 'absent' if every response is absent; 'NR' if there is no result."""
    if not results: return 'NR'
    # One paper gives each response at two points of stimulation. The one at the wrist or ankle is the usual measure.
    distal = [e for e in results if e['stimulation_site'] in ('wrist', 'ankle')]
    results = distal or results
    absent = [e['no_response'] == 'yes' for e in results]
    if all(absent): return 'absent'
    if any(absent): return 'absent on some sides'
    if all(e['value'] == 'normal' for e in results): return 'normal'
    numbers = [number(e['value_number']) for e in results]
    return plain(statistics.mean(numbers)) if None not in numbers else 'in words or a range'


def reflex(here, signs):
    """absent, reduced, brisk or normal. Where the two sides differ, the weaker one decides."""
    for terms in (here, *ELSEWHERE):
        for term, word in zip(terms, ('absent', 'reduced', 'brisk')):
            if 'present' in signs(term): return word
        if all('absent' in signs(term) for term in terms[:2]): return 'normal'
    return 'NR'


def build():
    groups = {(g['column'], g['wording']): g for g in read('tools', 'maps', 'analysis_groups.csv')}
    people = data('individuals')
    variants = {v['variant_id']: v for v in data('variants')}
    families = {f['family_key']: f for f in data('families')}
    sources = {s['source_id']: s for s in data('sources')}
    missing = {(c, p[c]) for p in people for c in ('inheritance_reported', 'neuropathy_type_reported', 'onset_text') if (c, p[c]) not in groups}
    if missing: sys.exit(f'not in maps/analysis_groups.csv: {sorted(missing)}')
    central = collections.defaultdict(list)
    for m in read('tools', 'maps', 'central_signs.csv'): central[m['wording']].append((m['sign'], m['value']))
    said = {p['record_id']: [w for c in ('features', 'cns_involvement', 'phenotype_reported') for w in p[c].split('; ')] for p in people}
    missing = {w for ws in said.values() for w in ws if CENTRAL.search(w) and w not in central}
    if missing: sys.exit(f'not in maps/central_signs.csv: {sorted(missing)}')
    nerves, scores, strength, signs = (collections.defaultdict(list) for _ in range(4))
    for e in data('electrophysiology'): nerves[e['record_id']].append(e)
    for s in data('scores'): scores[s['record_id']].append(s)
    for s in data('strength'): strength[s['record_id'], s['limb'], s['part']].append(s['weakness'])
    for s in data('phenotypes'): signs[s['record_id'], s['hpo_label']].append(s['status'])
    scanned = {i['record_id'] for i in data('imaging')}
    biopsied = {b['record_id'] for b in data('biopsies')}
    facts = collections.Counter(about for about, _ in checked())
    walks, called, twins = {w['record_id']: w for w in data('walking') if w['fact'] == 'how they walk'}, diseases(), may_repeat()

    def nerve_study(person):
        """The study number, the age at it and the six results."""
        studies = collections.defaultdict(list)
        for e in nerves[person]: studies[int(e['study_number'])].append(e)
        if not studies: return 'NR', 'NR', {c: 'NR' for c in NERVES}
        results = {n: {c: nerve_result(results_for(*which, es)) for c, which in NERVES.items()} for n, es in studies.items()}
        best = min(studies, key=lambda n: (-sum(v != 'NR' for v in results[n].values()), n))
        ages = {e['age_at_study_years'] for e in studies[best]} - {'NR'}
        return str(best), ages.pop() if len(ages) == 1 else 'NR', results[best]

    def score(person, *scales):
        for scale in scales:
            for s in scores[person]:
                if s['scale'] == scale and number(s['value']) is not None: return s['value'], scale
        return 'NR', 'NR'

    def weakness(person, limb, ends, upper):
        """How far weakness goes in one limb, by the grades of its muscles. Without a grade for the hand or foot it is not known."""
        distal = [w for part in ends for w in strength[person, limb, part]]
        if not distal: return 'NR'
        worst = max(distal, key=WEAKER.index)
        return WEAKER[-1] if worst != 'none' and any(w != 'none' for part in upper for w in strength[person, limb, part]) else worst

    def told(person, sign):
        """What the wordings in maps/central_signs.csv say of one sign. A result counts for more than its absence."""
        values = {value for w in said[person] for name, value in central[w] if name == sign} - {'NR'}
        values = values - {'not done'} or values
        return '; '.join(sorted(values)) or 'NR'

    rows = []
    for p in people:
        i, v, family, source = p['record_id'], variants.get(p['variant_id'], {}), families[p['family_key']], sources[p['source_id']]
        onset, exam = number(p['age_at_onset_years']), number(p['age_at_exam_years'])
        words = groups['onset_text', p['onset_text']]; began = onset if onset is not None else number(words['onset_min_years']) if words['onset_min_years'] == words['onset_max_years'] else None   # words such as "2-year ago" can give one age too
        first, last = (plain(onset),) * 2 if onset is not None else (words['onset_min_years'], words['onset_max_years'])
        band = onset_group(onset) if onset is not None else words['group']; as_ = known_as(band, first, last)
        severity, version = score(i, 'CMTNSv2', 'CMTNS')
        used, age_at_study, results = nerve_study(i)
        others = [f"{s['scale']} {s['value']}" + (f" ({s['visit']} visit)" if s['visit'] == 'first' else f" ({s['visit']})" if s['visit'] != 'NR' else '')
                  for s in scores[i] if s['scale'] not in ('CMTNS', 'CMTNSv2', 'FDS') and ' part: ' not in s['scale']]
        row = {
            'record_id': i, 'source_id': p['source_id'], 'paper': short(source),
            'family_key': p['family_key'],
            'count_this_person': 'yes' if counted(p) else 'no',
            'possible_repeat': 'yes' if p['duplicate_of'].startswith('possible') else 'no', 'possible_repeat_of': '; '.join(twins.get(i, [])) or 'NR',
            'affected': p['affected'], 'only_in_family_tree': 'yes' if p['read_from_tree'] == 'whole row' else 'no',
            'verified': p['verified'], 'facts_checked': str(facts[i]),
            'variant_id': p['variant_id'], 'protein_change': v.get('protein_short', 'NR'), 'dna_change': v.get('cdna_normalised', 'NR'),
            'consequence': v.get('consequence', 'NR'), 'protein_region': v.get('domain', 'NR'),
            'clinvar_class': v.get('clinvar_class', 'NR'),
            'change_assumed': 'yes' if i in not_tested() else 'no',
            'zygosity': p['zygosity'], 'second_variant_id': p['second_variant_id'], 'other_genetic_findings': p['other_genetic_findings'],
            'inheritance_group': groups['inheritance_reported', p['inheritance_reported']]['group'], 'family_de_novo': family['de_novo'],
            'sex': p['sex'],
            'country': p['country'] if p['country'] != 'NR' else source['country'],
            'country_known_from': 'person' if p['country'] != 'NR' else source['country_from'],
            'onset_group': band, 'onset_min_years': first, 'onset_max_years': last, 'onset_known_as': as_,
            'onset_is_of': called[i]['onset_is_of'] if as_ != 'NR' and p['affected'] == 'yes' else 'NR',
            'age_at_exam_years': p['age_at_exam_years'],
            'years_from_onset_to_exam': plain(exam - began) if began is not None and exam is not None else 'NR',
            **{c: called[i][k] if p['affected'] == 'yes' else 'NR' for c, k in (('disease', 'disease_label'), ('disease_id', 'disease_id'))},
            'neuropathy_group': groups['neuropathy_type_reported', p['neuropathy_type_reported']]['group'],
            'nerve_studies': str(len({e['study_number'] for e in nerves[i]})), 'nerve_study_used': used, 'age_at_nerve_study_years': age_at_study,
            **results,
            'cmtns': severity, 'cmtns_version': {'CMTNS': 'not named'}.get(version, version), 'fds': score(i, 'FDS')[0], 'other_scores': '; '.join(others) or 'NR',
            'walking': walks.get(i, {}).get('value', 'NR'), 'walking_age_years': walks.get(i, {}).get('age_years', 'NR'),
            **{c: weakness(i, *where) for c, where in STRENGTH.items()},
            'muscle_mri': 'yes' if i in scanned else 'in words' if re.search(r'(?i)\b(leg|thigh|calf|muscle) MRI\b', p['features'] + ' ' + p['notes']) else 'no', 'biopsy': 'yes' if i in biopsied else 'no',
        }
        ruled_out = lambda groups: any(all('absent' in signs[i, t] for t in group) for group in groups)
        for sign, terms in SIGNS.items():
            seen = {s for t in terms for s in signs[i, t]}
            row[sign] = 'yes' if 'present' in seen else 'conflicting' if 'conflicting' in seen else 'no' if ruled_out(RULED_OUT_BY.get(sign) or [(t,) for t in terms]) else 'NR'
        for sign, (shows, clears, grades) in WIDER.items():
            seen, grade = {s for t in shows for s in signs[i, t]}, row[grades] if grades else 'NR'
            row[sign] = ('yes' if 'present' in seen or grade not in ('none', 'NR') else 'conflicting' if 'conflicting' in seen
                         else 'no' if grade == 'none' or ruled_out(clears) else 'NR')
        for column, terms in REFLEXES.items(): row[column] = reflex(terms, lambda term: signs[i, term])
        scan = told(i, 'brain_mri')
        # Someone without ataxia of any kind has no sensory ataxia either.
        rows.append(row | {'sensory_ataxia': 'no' if row['ataxia'] == 'no' else told(i, 'sensory_ataxia'), 'cerebellar_signs': told(i, 'cerebellar_signs'), 'brain_mri': scan,
                           'cerebellar_atrophy': 'NR' if scan in ('NR', 'not done') else 'yes' if 'cerebellar atrophy' in scan else 'no'})
    return rows


if __name__ == '__main__':
    rows = build()
    write('data/analysis.csv', rows)
    print('analysis.csv:', len(rows), 'rows,', len(rows[0]), 'columns')
