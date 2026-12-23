"""Write docs/index.html, a page for browsing the dataset by gene change.

Run from the dataset root, after make_analysis.py: python3 -I make_page.py
The page holds its own copy of the data and loads nothing from anywhere else.
"""
import collections, csv, json, os, re
ROOT = os.path.dirname(os.path.abspath(__file__))
rd = lambda n: list(csv.DictReader(open(os.path.join(ROOT, 'data', n + '.csv'))))
THREE = dict(zip('ARNDCQEGHILKMFPSTWYV', 'Ala Arg Asn Asp Cys Gln Glu Gly His Ile Leu Lys Met Phe Pro Ser Thr Trp Tyr Val'.split()))
people, derived = rd('individuals'), {a['record_id']: a for a in rd('analysis')}
nerves, scores = collections.defaultdict(list), collections.defaultdict(list)
for e in rd('electrophysiology'):
    place = ', '.join(x for x in (e['stimulation_site'], e['segment']) if x != 'NR')
    unit = '' if e['unit'] == 'NR' or not re.match(r'[<>≤≥~∼]?\s?\d', e['value']) else ' ' + e['unit']
    nerves[e['record_id']].append([e['nerve'], e['side'], e['measure'] + (f' ({place})' if place else ''), e['value'] + unit, e['age_at_study_years']])
for s in rd('scores'): scores[s['record_id']].append(f"{s['scale']} {s['value']}")
sources = {s['source_id']: {'title': s['title'], 'author': s['first_author'], 'journal': s['journal'], 'year': s['year'],
    'url': f"https://pmc.ncbi.nlm.nih.gov/articles/{s['pmcid']}/" if s['pmcid'] != 'NR' else f"https://pubmed.ncbi.nlm.nih.gov/{s['pmid']}/"} for s in rd('sources')}

def person(p):
    a = derived[p['record_id']]
    repeat = ('This person is also in another paper, so they are not counted here.' if a['count_this_person'] == 'no' else
              'This person may also be in another paper here. The papers do not say enough to tell.' if a['possible_repeat'] == 'yes' else '')
    return {'source': p['source_id'], 'sex': p['sex'], 'onset': p['age_at_onset_years'] if p['age_at_onset_years'] != 'NR' else p['onset_text'],
            'exam': p['age_at_exam_years'], 'phenotype': p['phenotype_reported'], 'type': p['neuropathy_type_reported'], 'first': p['first_symptom'],
            'walking': p['ambulation'], 'hearing': p['hearing_loss'], 'cns': p['cns_involvement'], 'features': p['features'],
            'inheritance': p['inheritance_reported'], 'zygosity': p['zygosity'], 'other': p['other_genetic_findings'],
            'scores': ', '.join(scores[p['record_id']]), 'notes': p['notes'], 'quote': p['quote'], 'repeat': repeat, 'nerves': nerves[p['record_id']]}

variants = []
for v in rd('variants') + [None]:
    vid = v['variant_id'] if v else 'NR'
    rows = [p for p in people if p['variant_id'] == vid]
    if not rows: continue  # carried only as somebody's second variant
    counted = [p for p in rows if derived[p['record_id']]['count_this_person'] == 'yes']
    a = derived[rows[0]['record_id']]
    short = a['protein_change'].replace('p.', '')
    codon = re.search(r'codon (\d+)', v['domain']) if v else None
    long = re.sub(r'^([A-Z])(\d+)([A-Z])?', lambda m: THREE[m[1]] + m[2] + (THREE[m[3]] if m[3] else ''), short) if re.match(r'[A-Z]\d', short) else short
    clinvar = re.search(r'VCV0*(\d+)', v['clinvar_ids']) if v else None
    variants.append({'id': vid, 'name': f"{short} ({a['dna_change']})" if v else 'Not named in the paper', 'short': short, 'codon': int(codon[1]) if codon else 0,
        'search': re.sub(r'\s', '', f"{short}|{long}|p.{short}|p.{long}|{a['dna_change']}|{v['cdna_as_printed']}|{v['protein_as_printed']}".lower()) if v else 'notnamed',
        'n': len(counted), 'papers': len({p['source_id'] for p in rows}), 'second': sum(p['second_variant_id'] == vid for p in people) if v else 0,
        'dna': a['dna_change'], 'region': f"{a['protein_region']}, position {codon[1]} of 543" if codon else 'NR',
        'clinvar': a['clinvar_class'], 'clinvarUrl': f'https://www.ncbi.nlm.nih.gov/clinvar/variation/{clinvar[1]}/' if clinvar else '',
        'mouse': v['has_mouse_model'].replace('none found', 'None published') if v else 'NR',
        'therapy': ('None published for this change' if v['targeted_by'].startswith('no published') else v['targeted_by']) if v else 'NR',
        'note': v['normalisation_note'] if v and v['consistent'] == 'no' else '', 'people': [person(p) for p in rows]})
variants.sort(key=lambda v: (-v['n'], v['codon']))
data = {'people': sum(v['n'] for v in variants), 'variants': variants, 'sources': {k: s for k, s in sources.items() if any(p['source_id'] == k for p in people)}}
version = json.load(open(os.path.join(ROOT, 'data', 'datapackage.json')))['version']
page = open(os.path.join(ROOT, 'page_template.html')).read().replace('__VERSION__', version).replace('__DATA__', json.dumps(data, ensure_ascii=False).replace('<', '\\u003c'))
open(os.path.join(ROOT, 'docs', 'index.html'), 'w').write(page)
print(f"docs/index.html: {data['people']} people, {len(variants)} entries, {len(page) // 1024} KB")
