"""Write data/analysis.csv: one row per person, with values grouped so they can be compared across papers.

Run from the dataset root, after make_phenotypes.py: python3 -I make_analysis.py
Every value is worked out from the other files in data/. Nothing here is a new reading of a paper. The groupings of
wording are in analysis_groups.csv, and data/README.md explains each column. It stops if a wording has no group.
"""
import collections, csv, os, re, statistics, sys
ROOT = os.path.dirname(os.path.abspath(__file__))
rd = lambda *p: list(csv.DictReader(open(os.path.join(ROOT, *p))))
ABSENT = {'a', 'nr (no response)', 'nr (non-reactive)', 'no response', 'absent', '- (absent)', 'nonresponsive', 'unexcitable',
          'no excitability', 'not recordable', 'not measurable', 'no recordable responses', 'did not show sensory responses',
          'no conduction', '0'}
# A sign counts as present if any of its terms is present, and as absent only if a term is absent and none is present.
SIGNS = {
    'hearing_loss': ('Hearing impairment', 'Sensorineural hearing impairment', 'Bilateral sensorineural hearing impairment'),
    'pes_cavus': ('Pes cavus',),
    'scoliosis': ('Scoliosis', 'Kyphoscoliosis'),
    'tremor': ('Tremor', 'Hand tremor', 'Head tremor'),
    'ataxia': ('Ataxia', 'Gait ataxia', 'Limb ataxia', 'Sensory ataxia', 'Truncal ataxia'),
    'pyramidal_signs': ('Babinski sign', 'Lower limb spasticity', 'Upper motor neuron dysfunction', 'Abnormal pyramidal sign'),
    'cerebellar_atrophy': ('Cerebellar atrophy',),
    'cognitive_or_learning_problem': ('Cognitive impairment', 'Mild intellectual disability', 'Dementia', 'Memory impairment', 'Specific learning disability'),
    'motor_delay': ('Motor delay', 'Delayed ability to walk', 'Inability to walk'),
    'loss_of_ambulation': ('Loss of ambulation', 'Inability to walk'),
    'facial_weakness': ('Weakness of facial musculature',),
}
UNAFFECTED = ('asymptomatic', 'healthy heterozygous carrier')
UNKNOWN = ('at-risk family member of unknown',)

def number(x):
    return float(x) if re.fullmatch(r'\d+(\.\d+)?', x.strip()) else None
def text(x):
    return 'NR' if x is None else f'{x:.2f}'.rstrip('0').rstrip('.')
def clinvar(v):
    """ClinVar's class for the variant, as copied into variants.csv on 2026-12-23."""
    if not v: return 'NR'
    if 'not found in ClinVar' in v['clinvar_ids']: return 'not in ClinVar'
    corrected = re.search(r'ClinVar holds [^,]+,\s*([A-Z][a-z]+)', v['normalisation_note'])
    if corrected: return corrected.group(1) + ' (for the corrected spelling)'
    m = re.search(r'ClinVar VCV\d+:\s*([^,|(]+)', v['normalisation_note'])
    return m.group(1).strip().replace('not provided', 'listed, no class given') if m else 'NR'
def onset_group(x):
    return 'under 2' if x < 2 else '2 to 9' if x < 10 else '10 to 19' if x < 20 else '20 or over'

def build():
    groups = {(g['column'], g['wording']): g for g in rd('analysis_groups.csv')}
    people, variants = rd('data', 'individuals.csv'), {v['variant_id']: v for v in rd('data', 'variants.csv')}
    missing = {(c, p[c]) for p in people for c in ('inheritance_reported', 'neuropathy_type_reported', 'onset_text') if (c, p[c]) not in groups}
    if missing: sys.exit(f'not in analysis_groups.csv: {sorted(missing)}')
    nerves, scores, signs = (collections.defaultdict(list) for _ in range(3))
    for e in rd('data', 'electrophysiology.csv'): nerves[e['record_id']].append(e)
    for s in rd('data', 'scores.csv'): scores[s['record_id']].append(s)
    for s in rd('data', 'phenotypes.csv'): signs[s['record_id'], s['hpo_label']].append(s['status'])

    def nerve(person, name, measure):
        """First study only. Mean of the numbers printed; 'absent' if every result is absent; 'NR' if there is none."""
        found = [e for e in nerves[person] if e['nerve'] == name and e['measure'] == measure]
        if not found: return 'NR'
        first = min(int(e['study_number']) for e in found)
        values = [e['value'].strip() for e in found if int(e['study_number']) == first]
        if all(v.lower() in ABSENT for v in values): return 'absent'
        if any(v.lower() in ABSENT for v in values): return 'absent on some sides'
        numbers = [number(v) for v in values]
        return text(statistics.mean(numbers)) if all(n is not None for n in numbers) else 'in words or a range'
    def score(person, *scales):
        for scale in scales:
            for s in scores[person]:
                if s['scale'] == scale and number(s['value']) is not None: return s['value'], scale
        return 'NR', 'NR'

    rows = []
    for p in people:
        i, v = p['record_id'], variants.get(p['variant_id'], {})
        onset, exam = number(p['age_at_onset_years']), number(p['age_at_exam_years'])
        words = groups['onset_text', p['onset_text']]
        protein = next((x for x in (v.get('protein_normalised', 'NR'), v.get('protein_as_printed', 'NR')) if x not in ('', 'NR')), 'NR')
        described = p['phenotype_reported'].lower()
        severity, version = score(i, 'CMTNSv2', 'CMTNS')
        row = {
            'record_id': i, 'source_id': p['source_id'],
            'count_this_person': 'no' if p['duplicate_of'].startswith('PMC') else 'yes',
            'possible_repeat': 'yes' if p['duplicate_of'].startswith('possible') else 'no',
            'family': f"{p['source_id']}:{p['family_id']}" if p['family_id'] != 'NR' else 'NR',
            'variant_id': p['variant_id'], 'protein_change': protein,
            'dna_change': v.get('cdna_normalised', 'NR') if v.get('cdna_normalised', 'NR') != 'NR' else v.get('cdna_as_printed', 'NR'),
            'clinvar_class': clinvar(v),
            'protein_region': v.get('domain', 'NR').split(' (')[0],
            'zygosity': p['zygosity'], 'other_genetic_findings': p['other_genetic_findings'],
            'inheritance_group': groups['inheritance_reported', p['inheritance_reported']]['group'],
            'affected': 'no' if any(w in described for w in UNAFFECTED) else 'NR' if any(w in described for w in UNKNOWN) else 'yes',
            'sex': p['sex'],
            'onset_group': onset_group(onset) if onset is not None else words['group'],
            'onset_min_years': text(onset) if onset is not None else words['onset_min_years'],
            'onset_max_years': text(onset) if onset is not None else words['onset_max_years'],
            'age_at_exam_years': p['age_at_exam_years'],
            'years_from_onset_to_exam': text(exam - onset) if onset is not None and exam is not None else 'NR',
            'neuropathy_group': groups['neuropathy_type_reported', p['neuropathy_type_reported']]['group'],
            'median_motor_velocity_m_s': nerve(i, 'median', 'motor nerve conduction velocity'),
            'median_cmap_mv': nerve(i, 'median', 'CMAP'),
            'ulnar_motor_velocity_m_s': nerve(i, 'ulnar', 'motor nerve conduction velocity'),
            'ulnar_cmap_mv': nerve(i, 'ulnar', 'CMAP'),
            'peroneal_cmap_mv': nerve(i, 'peroneal', 'CMAP'),
            'sural_snap_uv': nerve(i, 'sural', 'SNAP'),
            'cmtns': severity, 'cmtns_version': version,
            'fds': score(i, 'FDS')[0],
        }
        for sign, terms in SIGNS.items():
            seen = {s for t in terms for s in signs[i, t]}
            row[sign] = 'yes' if 'present' in seen else 'conflicting' if 'conflicting' in seen else 'no' if 'absent' in seen else 'NR'
        rows.append(row)
    return rows

if __name__ == '__main__':
    rows = build()
    with open(os.path.join(ROOT, 'data', 'analysis.csv'), 'w', newline='') as f:
        w = csv.DictWriter(f, list(rows[0]), quoting=csv.QUOTE_ALL, lineterminator='\n'); w.writeheader(); w.writerows(rows)
    print(len(rows), 'rows,', len(rows[0]), 'columns')
