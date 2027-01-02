"""Write data/variant_literature.csv (one row per gene change per publication) and data/variant_summary.csv (one row per gene change).

Run after make_analysis.py. Both are worked out from the other files; nothing is typed here.
"""
import collections, re
from common import counted, data, read, write

KINDS = ['people here', 'people, paper not readable here', 'second change of a person here', 'counted or named only', 'counted in a review', 'laboratory study']

READ_IN = {'full text': 'Named in the full text.', 'abstract': 'Only the abstract could be read.', 'title': 'Only the title names it.', 'supplementary data': 'Named in the supplementary data.',
           'ClinVar cites it for this change': 'ClinVar cites the paper for this change.', 'cited for this change in PMC8830812, Table 1': 'Table 1 of PMC8830812 cites the paper for this change.',
           'a table of the paper': 'A table of the paper names it.'}
WHY = {'subscription only': 'Not used here: behind a subscription.', 'excluded on rights grounds': 'Not used here for rights reasons.', 'supplement not reached': 'Not used here: its supplement could not be reached.',
       'preprint or thesis': 'Not used here: a preprint or a thesis.', 'not online': 'Not used here: not online.'}


def literature():
    variants = {v['variant_id']: v for v in data('variants')}
    sources = {s['source_id']: s for s in data('sources')}
    outside = {i: r for r in read('screening', 'not-included.csv') for i in (r['id'], r['pmid']) if i != 'NR'}
    rows = []

    def add(vid, source_id, kind, about, people='NR', families='NR', printed='NR', note='NR'):
        rows.append({'variant_id': vid, 'protein_change': variants[vid]['protein_short'], 'kind': kind, 'source_id': source_id,
                     'pmid': about['pmid'], 'doi': about['doi'] or 'NR', 'year': about['year'], 'first_author': about['first_author'],
                     'people': str(people), 'families': str(families), 'variant_as_printed': printed, 'note': note})

    here = collections.defaultdict(list)
    for p in data('individuals'):
        here[p['variant_id'], p['source_id']].append(p)
        if p['second_variant_id'] != 'NR':
            add(p['second_variant_id'], p['source_id'], 'second change of a person here', sources[p['source_id']], 1, 1, note=f"beside {variants[p['variant_id']]['protein_short']} in {p['record_id']}")
    for (vid, sid), people in here.items():
        if vid == 'NR': continue
        repeats = sum(not counted(p) for p in people)
        note = f"{repeats} of them also reported in another paper here" if repeats else 'NR'
        add(vid, sid, 'people here', sources[sid], len(people), len({p['family_key'] for p in people}), note=note)
    for m in read('screening', 'variant_mentions.csv'):
        kind = 'people, paper not readable here' if m['kind'] == 'people not readable here' else m['kind']
        about = sources.get(m['source_id']) or outside.get(m['source_id']) or m
        note = ' '.join(x for x in (WHY.get(outside.get(m['source_id'], {}).get('status'), 'NR'), READ_IN.get(m['known_from'], m['known_from']), m['note']) if x != 'NR')
        add(m['variant_id'], m['source_id'], kind, {**about, 'pmid': m['pmid'], 'doi': m['doi'], 'year': m['year'], 'first_author': m['first_author']}, m['people'], m['families'], m['variant_as_printed'], note or 'NR')
    for c in data('published_counts'):
        people = int(c['people_in_families']) + int(c['people_without_affected_relatives']) if c['people_in_families'].isdigit() and c['people_without_affected_relatives'].isdigit() else 'NR'
        add(c['variant_id'], c['source_id'], 'counted or named only' if people == 'NR' else 'counted in a review', sources[c['source_id']], people, c['families'], c['variant_as_printed'],
            '. '.join(x for x in ('all families and people published up to July 2016' if people != 'NR' else 'NR', c['notes']) if x != 'NR'))
    studies = collections.defaultdict(list)
    for m in data('models_and_therapies'):
        if m['variant_id'] != 'NR': studies[m['variant_id'], m['pmid']].append(m)
    for (vid, pmid), ms in studies.items():
        m = ms[0]
        add(vid, m['pmcid'] if m['pmcid'] != 'NR' else pmid, 'laboratory study', m, printed=m['variant_as_printed'], note='; '.join(dict.fromkeys(x['study_kind'] for x in ms)))
    rows.sort(key=lambda r: (int(variants[r['variant_id']]['codon']), r['variant_id'], KINDS.index(r['kind']), r['year'], r['source_id']))
    return rows


def summary():
    books, people, families = literature(), data('individuals'), data('families')
    counts = {c['variant_id']: c for c in data('published_counts')}
    beside = {v['variant_id'] for v in data('variants') for c in counts.values() if v['protein_short'] == c['protein_short'] and v['variant_id'] not in counts and v['cdna_normalised'] in c['notes']}   # the review counts these together with another change of the DNA
    lab = collections.defaultdict(list)
    for m in data('models_and_therapies'): lab[m['variant_id']].append(m)
    rows = []
    for v in data('variants'):
        vid = v['variant_id']
        mine = [p for p in people if p['variant_id'] == vid and counted(p)]
        second = [p for p in people if p['second_variant_id'] == vid and counted(p)]
        kin = [f for f in families if f['variant_id'] == vid]
        named = [b for b in books if b['variant_id'] == vid]
        papers = lambda kind: len({b['source_id'] for b in named if b['kind'] == kind})
        c, studies = counts.get(vid, {}), lab[vid]
        kinds = lambda *ks: len({m['pmid'] for m in studies if m['study_kind'] in ks})
        tested = list(dict.fromkeys(m['intervention_tested'] for m in studies if not m['intervention_tested'].startswith('none')))
        rows.append({
            'variant_id': vid, 'protein_change': v['protein_short'], 'dna_change': v['cdna_normalised'], 'consequence': v['consequence'],
            'protein_region': v['domain'], 'codon': v['codon'],
            'why_listed': 'people here' if mine else 'second change of a person here' if second else 'named in a paper' if named else 'ClinVar only',
            'people': str(len(mine)), 'possible_repeats': str(sum(p['duplicate_of'].startswith('possible') for p in mine)),
            'families': str(len(kin)), 'affected': str(sum(p['affected'] == 'yes' for p in mine)), 'unaffected_carriers': str(sum(p['affected'] == 'no' for p in mine)),
            'people_with_it_as_second_change': str(len(second)),
            'families_de_novo': str(sum(f['de_novo'] in ('yes', 'assumed') for f in kin)), 'families_segregation_shown': str(sum(f['segregation'] == 'yes' for f in kin)),
            'papers_here': str(papers('people here')), 'papers_not_readable_here': str(papers('people, paper not readable here')), 'papers_that_only_count_or_name_it': str(papers('counted or named only')),
            'review_families_to_2016': 'NR' if vid in beside else c.get('families', '0'), 'review_people_to_2016': 'NR' if vid in beside or c.get('families') == 'NR' else next((b['people'] for b in named if b['kind'] == 'counted in a review'), '0'),
            'clinvar_class': v['clinvar_class'], 'clinvar_review_status': v['clinvar_review_status'],
            'mouse_studies': str(kinds('mouse model')), 'patient_cell_studies': str(kinds('patient cells')), 'patient_tissue_studies': str(kinds('patient tissue')), 'cell_and_protein_studies': str(kinds('cell assay', 'protein assay')),
            'interventions_tested': '; '.join(tested) or 'none found',
        })
    return rows


if __name__ == '__main__':
    books = literature(); write('data/variant_literature.csv', books)
    rows = summary(); write('data/variant_summary.csv', rows)
    print('variant_literature.csv:', len(books), 'rows from', len({b['source_id'] for b in books}), 'publications;', 'variant_summary.csv:', len(rows), 'changes,', sum(r['people'] != '0' for r in rows), 'with people')
