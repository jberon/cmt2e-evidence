"""Write data/phenotypes.csv: each person's signs and symptoms as Human Phenotype Ontology (HPO) terms.

maps/phenotype_map.csv holds every wording found in individuals.csv and the HPO term or terms it was given, so each
decision can be read and corrected there. This script only applies that map. It stops if a wording is missing.
Where one paper says both that a person has a sign and that they do not, the status is `conflicting`.
"""
import sys
from common import data, read, write

FIELDS = ('hearing_loss', 'features', 'cns_involvement', 'ambulation', 'first_symptom')
COLUMNS = ['record_id', 'hpo_id', 'hpo_label', 'status', 'field', 'wording']


def build():
    mapping = {}
    for m in read('tools', 'maps', 'phenotype_map.csv'):
        mapping.setdefault((m['field'], m['wording']), []).append(m)
    rows, missing = [], set()
    for person in data('individuals'):
        found = {}
        for field in FIELDS:
            for wording in (x.strip() for x in person[field].split(';')):
                if wording in ('', 'NR'): continue
                if (field, wording) not in mapping:
                    missing.add((field, wording))
                    continue
                for m in mapping[field, wording]:
                    if m['hpo_id'] != 'not coded':
                        found.setdefault((m['hpo_id'], m['hpo_label'], m['status']), (field, wording))
        both = {t[0] for t in found if t[2] == 'present'} & {t[0] for t in found if t[2] == 'absent'}
        found = {(t[0], t[1], 'conflicting') if t[0] in both else t: where for t, where in found.items()}
        rows += [dict(zip(COLUMNS, (person['record_id'], *term, *where))) for term, where in found.items()]
    if missing: sys.exit('not in maps/phenotype_map.csv: ' + '; '.join(f'{f}: {w}' for f, w in sorted(missing)))
    return rows


if __name__ == '__main__':
    rows = build()
    write('data/phenotypes.csv', rows, COLUMNS)
    print('phenotypes.csv:', len(rows), 'rows for', len({r['record_id'] for r in rows}), 'people')
