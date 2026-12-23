"""Release checks. Run from anywhere: python3 tools/check.py
Every check prints PASS or FAIL with what is at fault. A release needs every one to pass.

The papers' own texts are not redistributed. Put your copies in papers/<source_id>.txt to re-run the quote checks. Without
them those quotes are reported as SKIPPED, never as a pass."""
import collections, csv, glob, importlib, json, os, re, sys
from common import ABSENT, ROOT, counted, data, number, read

PAPERS = os.path.join(ROOT, 'papers')
fails, skipped = [], 0


def check(name, bad):
    bad = list(bad)
    if not bad: return print(f'PASS  {name}')
    fails.append(name)
    print(f'FAIL  {name}  ({len(bad)})')
    for b in bad[:12]: print('        ', b)
    if len(bad) > 12: print(f'         ... and {len(bad) - 12} more')


# ---- 1. quotes. Spaces and the several Unicode hyphens publishers use are made the same on both sides before
# comparing; nothing else about a quote is touched.
DASH = str.maketrans({c: '-' for c in '\u2010\u2011\u2012\u2013\u2014\u2212'})
same = lambda s: re.sub(r'\s+', ' ', s.translate(DASH)).strip()
texts = {}


def text(source_id):
    if source_id not in texts:
        found = [p for d in ('full', 'mac', 'restricted', 'therapy', 'abstracts', '.') if os.path.exists(p := f'{PAPERS}/{d}/{source_id}.txt')][:1]
        found += sorted(glob.glob(f'{PAPERS}/supplementary/{source_id}__*.txt'))   # supplementary files, converted to text
        texts[source_id] = ' '.join(same(open(p, encoding='utf-8', errors='replace').read()) for p in found)
    return texts[source_id]


def quotes(name, triples):
    """triples: (source_id, which row, quote)"""
    global skipped
    bad, n = [], 0
    for source_id, row, quote in triples:
        if quote.strip() in ('', 'NR'): continue
        if not text(source_id): skipped += 1; continue
        n += 1
        if same(quote) not in text(source_id): bad.append((row, quote[:70]))
    if n or bad: check(f'{name}: every quote is in its paper, word for word ({n} compared)', bad)


people, nerves, scores, families = data('individuals'), data('electrophysiology'), data('scores'), data('families')
variants, sources, models, cohorts = data('variants'), data('sources'), data('models_and_therapies'), data('cohorts')
images, biopsies, groups, counts = data('imaging'), data('biopsies'), data('group_results'), data('published_counts')
blood, strength = data('blood_tests'), data('strength')
of = lambda record_id: record_id.rsplit('-', 1)[0]
quotes('individuals.csv', ((r['source_id'], r['record_id'], r['quote']) for r in people))
quotes('electrophysiology.csv', ((of(r['record_id']), r['record_id'], r['quote']) for r in nerves))
quotes('scores.csv', ((of(r['record_id']), r['record_id'], r['quote']) for r in scores))
# A family can be in more than one paper, and the words can come from any of them.
quotes('families.csv', ((next((i for i in r['also_reported_in'].split('; ') if text(i) and same(r[c]) in text(i)), r['source_id']), r['family_key'], r[c]) for r in families for c in ('de_novo_quote', 'segregation_quote', 'shared_ancestor_quote')))
quotes('cohorts.csv', ((r['source_id'], r['cohort_id'], r[c]) for r in cohorts for c in ('quote_tested', 'quote_nefl')))
quotes('group_results.csv', ((r['source_id'], r['result_id'], r['quote']) for r in groups))
quotes('biopsies.csv', ((r['source_id'], r['record_id'], r['quote']) for r in biopsies))
quotes('blood_tests.csv', ((r['source_id'], r['record_id'], r['quote']) for r in blood))
quotes('strength.csv', ((r['source_id'], r['record_id'], r['quote']) for r in strength))
quotes('published_counts.csv', ((r['source_id'], r['variant_id'], r['quote']) for r in counts))
quotes('models_and_therapies.csv', ((re.search(r'PMC\d+', r['evidence_source'])[0] if 'PMC' in r['evidence_source'] else r['pmid'], r['study_row_id'], r['quote']) for r in models))

# ---- 2. rows point at rows that exist
ids, vids, sids = {r['record_id'] for r in people}, {v['variant_id'] for v in variants}, {s['source_id'] for s in sources}
closed = {r['id'] for r in read('screening', 'not-included.csv')} | {r['pmid'] for r in read('screening', 'not-included.csv')}
for name, rows in (('electrophysiology', nerves), ('scores', scores), ('imaging', images), ('biopsies', biopsies), ('blood_tests', blood), ('strength', strength), ('phenotypes', data('phenotypes'))):
    check(f'{name}.csv: every record_id is a person in individuals.csv', sorted({r['record_id'] for r in rows} - ids))
check('every variant named in a table is in variants.csv',
      sorted({(n, r[c]) for n, rows, c in (('individuals', people, 'variant_id'), ('individuals', people, 'second_variant_id'), ('families', families, 'variant_id'), ('models_and_therapies', models, 'variant_id'),
              ('published_counts', counts, 'variant_id'), ('variant_mentions', read('screening', 'variant_mentions.csv'), 'variant_id')) for r in rows if r[c] not in vids | {'NR'}}))
check('every paper named in a table is in sources.csv, or in screening/not-included.csv for an abstract',
      sorted({(n, r['source_id']) for n, rows in (('individuals', people), ('families', families), ('cohorts', cohorts), ('group_results', groups), ('published_counts', counts), ('imaging', images), ('biopsies', biopsies), ('blood_tests', blood), ('strength', strength))
              for r in rows if r['source_id'] not in (sids | closed if r.get('read_from') == 'abstract only' else sids)}))
for name, rows, key in (('individuals', people, 'record_id'), ('families', families, 'family_key'), ('variants', variants, 'variant_id'), ('sources', sources, 'source_id'), ('cohorts', cohorts, 'cohort_id'),
                        ('models_and_therapies', models, 'study_row_id'), ('group_results', groups, 'result_id')):
    check(f'{name}.csv: {key} is unique', [k for k, n in collections.Counter(r[key] for r in rows).items() if n > 1])

# ---- 3. numbers and words are kept apart
bad = [(r['record_id'], f, r[f]) for r in people for f in ('age_at_onset_years', 'age_at_exam_years', 'age_at_last_followup_years', 'deceased_age') if r[f] != 'NR' and number(r[f]) is None]
bad += [(r['record_id'], 'age_at_study_years', r['age_at_study_years']) for r in nerves if r['age_at_study_years'] != 'NR' and number(r['age_at_study_years']) is None]
check('ages are numbers or NR', bad)
check('scores are numbers', [(r['record_id'], r['scale'], r['value']) for r in scores if number(r['value']) is None])
check('an onset given in words is not also recorded as a number', [(r['record_id'], r['onset_text']) for r in people if r['onset_text'] != 'NR' and r['age_at_onset_years'] != 'NR' and number(r['onset_text']) is None])
# NR means "the paper does not say". A nerve row exists because the paper printed a result, so a bare NR there is a paper's
# own abbreviation (no response, non-reactive) that must be spelled out.
check('no nerve finding has a bare NR as its value', [(r['record_id'], r['nerve'], r['measure']) for r in nerves if r['value'].strip() in ('', 'NR')])
check('value_number and no_response follow from the value as printed',
      [(r['record_id'], r['nerve'], r['value']) for r in nerves if (r['value_number'], r['no_response']) != (r['value'].strip() if re.fullmatch(r'\d+(\.\d+)?', r['value'].strip()) else 'NR', 'yes' if r['value'].strip().lower() in ABSENT else 'no')])
check('a printed blood result or strength grade stands in its quote', [(r['record_id'], r[c]) for rows, c in ((blood, 'value'), (strength, 'grade')) for r in rows if r[c] != 'NR' and same(r[c]) not in same(r['quote'])])
check('muscle fat grades are 0 to 4 and nerve areas are positive', [r['record_id'] for r in images if not (0 <= float(r['value']) <= 4 if 'grade' in r['unit'] else float(r['value']) > 0)])

# ---- 4. fixed vocabularies
VOCAB = {'sex': {'male', 'female', 'NR'}, 'zygosity': {'heterozygous', 'homozygous', 'compound heterozygous', 'hemizygous', 'NR'}, 'proband': {'yes', 'no', 'NR'}, 'affected': {'yes', 'no', 'NR'}, 'verified': {'yes', 'no'}}
check('sex, zygosity, proband, affected and verified use the fixed words', [(r['record_id'], f, r[f]) for r in people for f, allowed in VOCAB.items() if r[f] not in allowed])
FAM = {'de_novo': {'yes', 'assumed', 'from a mosaic parent', 'NR'}, 'segregation': {'yes', 'affected relatives carry it', 'no', 'unclear', 'not tested', 'NR'},
       'shared_ancestor': {'likely', 'no', 'NR'}}
check('families.csv uses the fixed words', [(r['family_key'], f, r[f]) for r in families for f, allowed in FAM.items() if r[f] not in allowed])
check('cohorts.csv uses the fixed words', [(r['cohort_id'], r['kind_of_count']) for r in cohorts if r['kind_of_count'] not in {'screened', 'partly screened', 'solved only', 'chosen for NEFL', 'not given'}])
mapped = {r['reported_verbatim']: r['normalised'] for r in read('tools', 'maps', 'classification_map.csv')}
check("a paper's class is grouped as maps/classification_map.csv says", [(r['record_id'], r['variant_classification_reported'], r['classification_normalised']) for r in people if mapped.get(r['variant_classification_reported']) != r['classification_normalised']])

# ---- 5. counts agree
per = collections.Counter(r['source_id'] for r in people)
check('individuals_extracted in sources.csv matches the rows present', [(r['source_id'], r['individuals_extracted'], per[r['source_id']]) for r in sources if r['individuals_extracted'] != str(per[r['source_id']])])
kin = collections.defaultdict(list)
for r in people: kin[r['family_key']].append(r)
bad = []
for f in families:
    m = [r for r in kin[f['family_key']] if counted(r)]
    want = (len(m), sum(r['affected'] == 'yes' for r in m), sum(r['affected'] == 'no' for r in m))
    if tuple(map(int, (f['people'], f['affected_carriers'], f['unaffected_carriers']))) != want: bad.append((f['family_key'], want))
    if any(r['variant_id'] != f['variant_id'] for r in m): bad.append((f['family_key'], 'more than one variant'))
check('families.csv matches the people in each family', bad + sorted(set(kin) - {f['family_key'] for f in families}))
check('nobody is a repeat of a repeat, and every confirmed repeat points at a person here', [(r['record_id'], r['duplicate_of']) for r in people if not counted(r) and (r['duplicate_of'] not in ids or not counted(next(p for p in people if p['record_id'] == r['duplicate_of'])))])
bad, marks, settled, unsettled = [], {r['record_id']: r['duplicate_of'] for r in people}, set(), set()
for d in data('duplicates'):
    sides = [d[c].split('; ') for c in ('first_records', 'second_records')]; compared = set(sum(sides, []))
    if d['verdict'] == 'same person':
        settled |= compared
        if not any(all(marks[i] in compared for i in side) for side in sides): bad.append((d['pair'], 'the same person, but both rows are counted'))
    elif d['verdict'].startswith('cannot tell'):
        unsettled |= compared
        if not any(marks[i].startswith('possible') for i in compared): bad.append((d['pair'], 'not settled, but no row is marked'))
check('repeats marked in individuals.csv are the ones that duplicates.csv judges', bad + [(i, m) for i, m in marks.items() if m != 'NR' and i not in (unsettled if m.startswith('possible') else settled)])
check('no more people have an NEFL change than were tested', [r['cohort_id'] for r in cohorts if number(r['n_nefl']) is not None and number(r['n_tested']) is not None and r['n_nefl_unit'] == r['n_tested_unit'] and float(r['n_nefl']) > float(r['n_tested'])])

# ---- 6. every row says where it came from
check('every person has a quote', [r['record_id'] for r in people if r['quote'] in ('', 'NR')])
check('every laboratory study has a quote, a PubMed ID and a year', [r['study_row_id'] for r in models if not r['quote'].strip() or not r['pmid'].isdigit() or not re.fullmatch(r'\d{4}', r['year'])])
check('every source has a year, a title and terms of reuse', [r['source_id'] for r in sources if 'NR' in (r['year'], r['title'], r['license'])])

# ---- 7. one finding is one nerve row, even if the two readings worded the measure differently
seen, bad = set(), []
for r in nerves:
    k = tuple(r[c] for c in ('record_id', 'nerve', 'side', 'stimulation_site', 'segment', 'value', 'unit', 'age_at_study_years', 'study_number', 'quote'))
    if 'one pass only' in r['agreement'] and k in seen: bad.append((r['record_id'], r['nerve'], r['measure']))
    seen.add(k)
    if r['measure'].startswith('other, ') and any(x is not r and x['record_id'] == r['record_id'] and x['nerve'] == r['nerve'] and x['side'] == r['side'] and x['measure'] == r['measure'][7:] for x in nerves): bad.append((r['record_id'], r['nerve'], r['measure']))
check('no nerve finding is recorded twice under two wordings', bad)

# ---- 8. the genetic code
CODE = dict(zip((a + b + c for a in 'TCAG' for b in 'TCAG' for c in 'TCAG'), 'FFLLSSSSYY**CC*WLLLLPPPPHHQQRRRRIIIMTTTTNNKKSSRRVVVVAAAADDEEGGGG'))
cds = ''.join(x.strip() for x in open(os.path.join(ROOT, 'tools', 'maps', 'NM_006158.5_cds.txt')) if not x.startswith('>'))
bad = []
for v in variants:
    m = re.fullmatch(r'c\.(\d+)([ACGT])>([ACGT])', v['cdna_normalised'])
    if not m: continue
    n = int(m[1]); start = (n - 1) // 3 * 3; codon = cds[start:start + 3]; new = codon[:(n - 1) % 3] + m[3] + codon[(n - 1) % 3 + 1:]
    if cds[n - 1] != m[2] or f"{CODE[codon]}{start // 3 + 1}{CODE[new]}" != v['protein_change' if 'protein_change' in v else 'protein_short']: bad.append((v['variant_id'], v['protein_short']))
check('every single-letter DNA change gives the protein change beside it, on NM_006158.5', bad)
# The exons of NM_006158.5 on chromosome 8, build GRCh38: the last coding base of each, and what to take a coding position from to get
# the place on the chromosome. The gene runs backwards. Build GRCh37 is 142,486 lower, and one more from c.1462 on.
EXONS, PAIR = ((1044, 24956516), (1170, 24955350), (1489, 24954965), (1632, 24954442)), dict(zip('ACGT', 'TGCA'))
bad = []
for v in variants:
    m = re.fullmatch(r'c\.(\d+)([ACGT])>([ACGT])', v['cdna_normalised'])
    if not m: continue
    n, a, b = int(m[1]), PAIR[m[2]], PAIR[m[3]]; g = next(top for last, top in EXONS if n <= last) - n
    want = (f'NC_000008.11:g.{g}{a}>{b}', f'NC_000008.10:g.{g - 142486 - (n >= 1462)}{a}>{b}', f'NC_000008.11:{g - 1}:{a}:{b}')
    if v['consistent'] == 'yes' and (v['genomic_grch38'], v['genomic_grch37'], v['spdi']) != want: bad.append((v['variant_id'], want))
check('every single-letter DNA change has its place on both builds of the genome', bad)
check('every variant with a wrong or impossible printed form says so', [v['variant_id'] for v in variants if v['consistent'] == 'no' and v['normalisation_note'] == 'NR'])

# ---- 9. the tables and pages worked out from the others are up to date
def fresh(module, function='build'): return getattr(importlib.import_module(module), function)()
for table, module, function in (('phenotypes', 'make_phenotypes', 'build'), ('analysis', 'make_analysis', 'build'), ('variant_literature', 'make_variant_tables', 'literature'), ('variant_summary', 'make_variant_tables', 'summary')):
    check(f'{table}.csv is what {module}.py builds from the other files', [] if data(table) == fresh(module, function) else [f'run tools/{module}.py'])

for folder, module in (('summaries', 'make_summaries'), ('summaries/figures', 'make_figures')):
    built = fresh(module)
    def kept(name):
        path = os.path.join(ROOT, folder, name)
        return open(path, encoding='utf-8').read() if os.path.exists(path) else None
    stray = {os.path.basename(p) for p in glob.glob(os.path.join(ROOT, folder, '*.*'))} - set(built)
    check(f'{folder}/ is what {module}.py builds from data/', [n for n, body in built.items() if kept(n) != body] + sorted(stray))

kept = lambda name: open(os.path.join(ROOT, name), encoding='utf-8').read()
import make_datapackage, make_page
tables = make_datapackage.describe()
check('datapackage.json and SCHEMA.md are what make_datapackage.py builds', [n for n, now in (('datapackage.json', json.dumps(make_datapackage.package(tables), indent=1, ensure_ascii=False) + '\n'), ('SCHEMA.md', '\n'.join(make_datapackage.schema(tables)) + '\n')) if kept(n) != now])
check('docs/index.html is what make_page.py builds', [] if kept('docs/index.html') == make_page.build() else ['run tools/make_page.py'])
try: from openpyxl import load_workbook
except ImportError: print('SKIP  cmt2e-evidence.xlsx not compared with the tables: openpyxl is not installed')
else:
    book, bad = load_workbook(os.path.join(ROOT, 'cmt2e-evidence.xlsx'), read_only=True), []
    for t in tables:
        if t['name'] not in book.sheetnames: continue
        with open(os.path.join(ROOT, t['path']), newline='', encoding='utf-8') as f: want = list(csv.reader(f))
        got = [['' if x is None else x for x in row] for row in book[t['name']].iter_rows(values_only=True)]
        if len(got) != len(want) or any(x != y and (number(y) is None or isinstance(x, str) or float(y) != x) for a, b in zip(got, want) for x, y in zip(a, b)): bad.append(t['name'])
    check(f'cmt2e-evidence.xlsx holds the same as the {len(book.sheetnames) - 2} tables it copies', bad)

# ---- 10. the guides
import guides
check('every number in the guides is the number in the data, or is listed in guides.py with the reason', guides.problems())
pages = [p for p in glob.glob(os.path.join(ROOT, '**', '*.md'), recursive=True) if '/papers/' not in p]
check('every link in the guides and pages to a file here leads to one',
      [(os.path.relpath(p, ROOT), to) for p in pages for to in re.findall(r'\]\((?!https?:|#|mailto:)([^)#\s]+)', open(p, encoding='utf-8').read()) if not os.path.exists(os.path.join(os.path.dirname(p), to))])

if skipped: print(f'SKIP  {skipped:,} quotes not compared: their papers are not in papers/')
print('\nRESULT:', f'{len(fails)} check(s) failed' if fails else 'all checks pass' + (' (quote check incomplete, see SKIP above)' if skipped else ''))
sys.exit(1 if fails else 0)
