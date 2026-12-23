"""Score the dataset against a scripted parse of Tables 2 and 3 of PMC8830812 (every patient, every printed cell)."""
import csv, os, sys
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(H, '..', '..', '..'))
rd = lambda *p: list(csv.DictReader(open(os.path.join(*p))))
dash = lambda s: s.replace('\u2010', '-').strip()
people = {dash(r['individual_label']): r for r in rd(ROOT, 'data', 'individuals.csv') if r['source_id'] == 'PMC8830812'}
variants = {v['variant_id']: v for v in rd(ROOT, 'data', 'variants.csv')}
scores = {(s['record_id'], s['scale']): s['value'] for s in rd(ROOT, 'data', 'scores.csv')}
nerves = {}
for e in rd(ROOT, 'data', 'electrophysiology.csv'):
    nerves.setdefault((e['record_id'], e['study_number'], e['nerve'], e['measure']), []).append(e)
out, bad = 0, []
def cmp(who, what, printed, held):
    global out
    out += 1
    if printed != held: bad.append((who, what, printed, held))
seen = set()
for r in rd(H, 'PMC8830812-table2.csv'):
    p = people[r['patient']]; f = [x.strip() for x in p['features'].split(';')]
    cmp(r['patient'], 'variant', r['amino_acid_change'], variants[p['variant_id']]['protein_as_printed'])
    cmp(r['patient'], 'sex', {'M': 'male', 'F': 'female'}[r['sex']], p['sex'])
    cmp(r['patient'], 'age at exam', r['age_at_exam'], p['age_at_exam_years'])
    cmp(r['patient'], 'age at onset', r['age_at_onset'], p['age_at_onset_years'])
    for scale in ('FDS', 'CMTNSv2'): cmp(r['patient'], scale, r[scale], scores.get((p['record_id'], scale), 'ND'))   # "ND", not done, is stored as no score at all
    for label, column in (('distal weakness of arm', 'arm'), ('distal weakness of leg', 'leg'), ('muscle atrophy', 'atrophy'),
                          ('sensory loss', 'sensory'), ('knee/ankle jerks', 'jerks'), ('pes cavus', 'pes_cavus'), ('other findings:', 'other')):
        held = [x[len(label):].strip() for x in f if x.lower().startswith(label)]
        cmp(r['patient'], label, r[column], held[0] if held else '—' if column == 'other' else 'missing')   # a dash there means no other findings, and the data then has no entry
for r in rd(H, 'PMC8830812-table3.csv'):
    p = people[r['patient']]
    for column in r:
        if '|' not in column: continue
        key = (p['record_id'], r['study'], *column.split('|')); held = nerves.get(key, []); seen.add(key)
        cmp(r['patient'], column, r[column], held[0]['value'] if len(held) == 1 else f'{len(held)} rows')
        if held: cmp(r['patient'], column + ' age', r['age'], held[0]['age_at_study_years'])
extra = [k for k in nerves if k[0].startswith('PMC8830812-') and k not in seen]
for b in bad: print('DIFFERS', *b, sep=' | ')
print(f'{out - len(bad)} of {out} comparisons match; {len(extra)} nerve rows in the data that the table does not have')
sys.exit(bool(bad or extra))
