"""Write datapackage.json (every table described for software, in the Frictionless Data format) and SCHEMA.md (the same for people).

The meanings are in tables.py, and the version and its date in CITATION.cff. Run after every other table is final, because
datapackage.json holds the size and the fingerprint of each file.
"""
import csv, hashlib, json, os, re, sys
from common import ROOT, by_people, data, counted, save
from tables import COMMON, TABLES

PAGE, REPO = 'https://jberon.github.io/cmt2e-evidence/', 'https://github.com/jberon/cmt2e-evidence'
# A column of this name, in any other table, points at a row of this table.
LINKS = {'record_id': ('individuals', 'record_id'), 'variant_id': ('variants', 'variant_id'), 'second_variant_id': ('variants', 'variant_id'),
         'family_key': ('families', 'family_key'), 'source_id': ('sources', 'source_id')}
NAMES_NOT_NUMBERS = {'pmid', 'id', 'source_id', 'family_id', 'family_label', 'individual_label'}
MISSING = ('', 'NR')


def cited(field):
    """One line of CITATION.cff, where the version and its date are kept."""
    return re.search(rf'^{field}: *"?([^"\n]+)', open(os.path.join(ROOT, 'CITATION.cff'), encoding='utf-8').read(), re.M)[1].strip()


def kind(column, values):
    values = [v for v in values if v not in MISSING]
    if column in NAMES_NOT_NUMBERS or not values: return 'string'
    if all(re.fullmatch(r'-?\d+', v) for v in values): return 'integer'
    if all(re.fullmatch(r'-?\d+(\.\d+)?', v) for v in values): return 'number'
    return 'string'


def describe():
    """One entry per table: its path, what a row is, and its columns."""
    known, tables = {}, []
    for path, (row, how, meanings) in TABLES.items():
        with open(os.path.join(ROOT, path), newline='', encoding='utf-8') as f: header, *rows = csv.reader(f)
        unknown = [h for h in header if h not in meanings and h not in COMMON] + [c for c in meanings if c not in header]
        if unknown: sys.exit(f'{path} and tools/tables.py do not match: {unknown}')
        columns = {h: [r[i] for r in rows] for i, h in enumerate(header)}
        name = os.path.splitext(os.path.basename(path))[0]
        first = header[0]
        unique = len(set(columns[first])) == len(rows)
        known[name] = set(columns[first]) if unique else set()
        tables.append({'name': name, 'path': path, 'row': row, 'how': how, 'rows': len(rows), 'key': first if unique else None, 'columns': columns,
                       'fields': [{'name': h, 'type': kind(h, columns[h]), 'description': meanings.get(h) or COMMON[h]} for h in header]})
    for t in tables:
        t['links'] = [(c, home, key) for c, (home, key) in LINKS.items() if c in t['columns'] and t['name'] != home
                      and set(t['columns'][c]) - set(MISSING) <= known[home]]
    return tables


def package(tables):
    people = sum(map(counted, data('individuals')))
    papers = len({p['source_id'] for p in data('individuals')})
    resources = []
    for t in tables:
        body = open(os.path.join(ROOT, t['path']), 'rb').read()
        schema = {'fields': t['fields'], 'missingValues': list(MISSING)}
        if t['key']: schema['primaryKey'] = t['key']
        if t['links']: schema['foreignKeys'] = [{'fields': c, 'reference': {'resource': home, 'fields': key}} for c, home, key in t['links']]
        resources.append({'profile': 'tabular-data-resource', 'name': t['name'], 'path': t['path'], 'title': f"One row is {t['row']}", 'description': f"{t['how']}.", 'format': 'csv', 'mediatype': 'text/csv', 'encoding': 'utf-8',
                          'bytes': len(body), 'hash': 'sha256:' + hashlib.sha256(body).hexdigest(), 'rowCount': t['rows'], 'schema': schema})
    return {
        'profile': 'tabular-data-package', 'name': 'cmt2e-evidence', 'title': cited('title'),
        'description': f'{people} published people with a change in the gene NEFL (Charcot-Marie-Tooth disease type 2E, also reported as type 1F and as dominant intermediate G), from {papers} papers, '
                       'with the families, nerve results, strength, scores, scans and signs that the papers give for them, and what is published on each change. '
                       f'Read by AI at least twice, with the words behind each person. {by_people()["short"]} Not a registry and not medical advice.',
        'version': cited('version'), 'created': cited('date-released') + 'T00:00:00Z', 'homepage': PAGE, 'repository': REPO,
        'licenses': [{'name': 'CC-BY-4.0', 'title': 'Creative Commons Attribution 4.0 International', 'path': 'https://creativecommons.org/licenses/by/4.0/'}],
        'contributors': [{'title': 'Joshua Beron', 'role': 'author'}],
        'keywords': ['CMT2E', 'CMT1F', 'CMTDIG', 'NEFL', 'Charcot-Marie-Tooth', 'neurofilament light', 'rare disease', 'variant curation'],
        'reference_transcript': 'NM_006158.5 (MANE Select); protein NP_006149.2', 'resources': resources}


def schema(tables):
    cell = lambda x: x.replace('|', '\\|')
    out = ['# Every table and every column', '',
           'This page is written by `tools/make_datapackage.py` from `tools/tables.py`. `datapackage.json` holds the same for software. How to use the tables is in '
           '[`data/README.md`](data/README.md), and the rules they were filled by are in [`protocol/EXTRACTION.md`](protocol/EXTRACTION.md).', '',
           '`NR` means that the paper does not say. It never means normal, absent or zero. Every other word and number is as the paper prints it, unless the column says otherwise.', '',
           '| Table | One row is | Rows | How it was filled |', '|---|---|---|---|']
    for t in tables: out.append(f"| [`{t['path']}`](#{re.sub(r'[^a-z0-9_-]', '', t['path'])}) | {cell(t['row'])} | {t['rows']:,} | {t['how'].lower()} |")
    for t in tables:
        out += ['', f"## `{t['path']}`", '', f"One row is {t['row']}. {t['how']}. {t['rows']:,} rows.", '', '| Column | Holds | Meaning |', '|---|---|---|']
        out += [f"| `{f['name']}` | {({'string': 'words', 'integer': 'whole numbers', 'number': 'numbers'})[f['type']]} | {cell(f['description'])} |" for f in t['fields']]
    return out


if __name__ == '__main__':
    tables = describe()
    with open(os.path.join(ROOT, 'datapackage.json'), 'w', encoding='utf-8') as f: f.write(json.dumps(package(tables), indent=1, ensure_ascii=False) + '\n')
    save('SCHEMA.md', schema(tables))
    print('datapackage.json and SCHEMA.md:', len(tables), 'tables,', sum(len(t['fields']) for t in tables), 'columns')
