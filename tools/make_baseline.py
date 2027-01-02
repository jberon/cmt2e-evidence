"""Write data/baseline.csv and data/baseline_values.csv: for each measure that a study of CMT would use, who has a published value, and every one of these values with the words of its paper.

What a measure is and what counts as a value of it stands in trial.py and in tools/maps/framework.csv. The page on it is summaries/BASELINE.md. Run after make_analysis.py.
"""
import collections, re
from answer_baseline import nearest
from common import data, plain, write
from trial import ill, middle, summary, values

here = lambda x: 'NR' if x is None else plain(x)
counts = lambda some: '; '.join(f'{name} {n}' for name, n in sorted(some.items(), key=lambda t: (-t[1], t[0]))) or 'NR'


def measures():
    """One row for each measure."""
    near, _ = nearest(); out = []
    for s in summary():
        m, told = s['m'], s['told']; change = collections.Counter(s['changes'])
        out.append({'measure': m['measure'], 'group': m['group'], 'name': m['name'], 'what_it_is': m['what_it_is'], 'named_in_framework': m['named_there'], 'what_counts': m['what_counts'], 'people': len(s['people']), 'families': len(s['families']), 'gene_changes': len(change), 'papers': len(s['papers']),
                    'people_with_age': len(told), 'people_with_age_at_test': len(s['own']), 'age_lowest': here(min(told, default=None)), 'age_middle': here(middle(told)), 'age_highest': here(max(told, default=None)), 'people_under_18': sum(a < 18 for a in told), 'people_tested_again': len(s['again']),
                    'people_by_gene_change': counts(change), 'people_by_paper': counts(s['papers']), 'what_else_there_is': re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', near[m['measure']]) if near.get(m['measure']) else 'NR'})
    return [{k: str(v) for k, v in r.items()} for r in out]


def single_values():
    """One row for each value."""
    P, at = {p['record_id']: p for p in ill()}, {(r['source_id'], r['quote']): r for r in data('quote_places')}; out = []
    for v in values():
        p = P[v.person]; place = at[p['source_id'], v.quote]
        out.append({'measure': v.measure, 'record_id': v.person, 'source_id': p['source_id'], 'protein_change': p['protein_change'], 'dna_change': p['dna_change'], 'age_years': here(v.age), 'age_is_of': v.age_is_of, 'visit': v.visit or 'NR', 'what': v.what, 'value': v.value, 'unit': v.unit or 'NR', 'value_number': here(v.number), 'no_response': 'yes' if v.nothing else 'no' if v.measure == 'nerves' else 'NR',
                    'from_table': v.table, 'quote': v.quote, 'place': place['place'], 'link': place['link']})
    return out


if __name__ == '__main__':
    for name, rows in (('baseline', measures()), ('baseline_values', single_values())): write(f'data/{name}.csv', rows); print(f'data/{name}.csv: {len(rows)} rows')
