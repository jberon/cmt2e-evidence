"""Write docs/reading-list.ris: every paper of the reading list, for Zotero, EndNote, Mendeley and other programs that keep references.

The keywords of a reference say how it is used here and which NEFL changes it names, so a program can sort by them.
The names of all authors, the volume and the pages are in tools/maps/bibliography.csv. Run after make_variant_tables.py.
"""
import collections, os, re
from common import ROOT, data, read, url
from make_datapackage import PAGE
from make_summaries import WHY_NOT, shelves, where

KINDS = {'preprint': 'UNPB', 'doctoral thesis, University College London': 'THES'}  # the rest are journal articles


def author(name):
    """Kim HJ as Kim, H. J. A closing comma tells the programs that a name is a group and not a person."""
    if name.endswith(' (group)'): return name.removesuffix(' (group)') + ','
    m = re.fullmatch(r'(.+?) (\S+)( Jr| Sr)?', name)
    letters = re.findall(r'[^\W\d_](?:[a-zß-ÿ]+)?', m[2])
    return f"{m[1]}, {' '.join(x + '.' for x in letters)}" + (f',{m[3]}.' if m[3] else '')


def references():
    """One entry per paper: its columns, and the keywords and notes that say what it is used for here."""
    out = {}

    def add(paper, address, keyword, note):
        key = paper['pmid'] if paper['pmid'] != 'NR' else paper['id']
        entry = out.setdefault(key, {'paper': paper, 'address': address, 'keywords': [], 'notes': []})
        entry['keywords'].append('NEFL: ' + keyword)
        entry['notes'].append(note)

    people, groups, nobody = shelves()
    for s in people:
        n = int(s['individuals_extracted'])
        add(s, url(s['source_id']), 'people described one by one', f"Holds {n} {'person' if n == 1 else 'people'} of the CMT2E evidence dataset: {PAGE}#/people?paper={s['source_id']}")
    for s in groups: add(s, url(s['source_id']), 'people only as a group', f"In the CMT2E evidence dataset for this: {s['cohort_only_data']}")
    for s in nobody: add(s, url(s['source_id']), 'read, nobody with NEFL disease', 'Read in full for the CMT2E evidence dataset. It gives nobody with NEFL disease.')
    studies = collections.defaultdict(list)
    for m in data('models_and_therapies'): studies[m['pmid']].append(m)
    for rows in studies.values():
        models = '; '.join(dict.fromkeys(m['model'] for m in rows))
        add(rows[0], url(rows[0]['pmcid']) or url(rows[0]['pmid']), 'laboratory study', f'Laboratory study in the CMT2E evidence dataset. Studied in: {models}')
    for r in read('screening', 'not-included.csv'):
        why = r['note'] if r['status'] == 'preprint or thesis' else WHY_NOT[r['status']] + '.'
        add(r, where(r), 'not used here', f'Belongs in the CMT2E evidence dataset but could not be used. {why}')
    named = collections.defaultdict(list)
    for r in data('variant_literature'):
        if r['protein_change'] != 'NR': named[r['pmid']].append('NEFL ' + r['protein_change'])
    for key, entry in out.items(): entry['keywords'] += sorted(set(named[key]), key=lambda k: (int(re.search(r'\d+', k)[0]), k))
    return out


def build():
    more, lines = {b['id']: b for b in read('tools', 'maps', 'bibliography.csv')}, []
    for key, entry in references().items():
        paper, extra = entry['paper'], more[key]
        first, _, last = extra['pages'].partition('-')
        kind = KINDS.get(paper['journal'], 'JOUR')
        fields = [('TY', kind)] + [('AU', author(a)) for a in extra['authors'].split('; ')] + [('TI', re.sub(r'<[^>]+>', '', paper['title']).rstrip('.')), ('PY', paper['year'])]
        fields += [('T2', paper['journal']), ('J2', extra['journal_short'])] if kind == 'JOUR' else [('PB', extra['journal_short'])]
        fields += [('VL', extra['volume']), ('IS', extra['issue']), ('SP', first), ('EP', last or 'NR'), ('DO', paper['doi']), ('AN', key if key.isdigit() and paper['pmid'] != 'NR' else 'NR'), ('UR', entry['address'])]
        fields += [('KW', k) for k in entry['keywords']] + [('N1', n) for n in entry['notes']]
        lines += [f'{tag}  - {value}' for tag, value in fields if value != 'NR'] + ['ER  - ', '']
    return '\r\n'.join(lines)


if __name__ == '__main__':
    text = build()
    with open(os.path.join(ROOT, 'docs', 'reading-list.ris'), 'w', encoding='utf-8', newline='') as f: f.write(text)
    print(f"docs/reading-list.ris: {text.count('TY  - ')} papers")
