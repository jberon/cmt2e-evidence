"""Release checks. Run from anywhere: python3 tools/check.py
Every check prints PASS or FAIL with what is at fault. A release needs every one to pass.

The papers' own texts are not in this repository. fetch_papers.py downloads those that PubMed Central has, and says where the other four are.
A quote whose paper is not in papers/ is reported as SKIPPED, never as a pass."""
import collections, csv, glob, html, importlib, json, os, re, sys, unicodedata, urllib.parse, zipfile
from common import ABSENT, CODE, EXONS, PAIR, ROOT, coding, counted, data, evidence, number, quoted, read, read_in, url

PAPERS = os.path.join(ROOT, 'papers')
fails, skipped = [], 0


def check(name, bad):
    bad = list(bad)
    if not bad: return print(f'PASS  {name}')
    fails.append(name)
    print(f'FAIL  {name}  ({len(bad)})')
    for b in bad[:12]: print('        ', b)
    if len(bad) > 12: print(f'         ... and {len(bad) - 12} more')


# ---- 1. quotes. Three things depend on how a file is turned into text: spaces, the kind of hyphen, and the ; and | that stand between
# the cells of a table. They are left out, or made the same, on both sides. Nothing else about a quote is touched.
DASH = str.maketrans({c: '-' for c in '\u2010\u2011\u2012\u2013\u2014\u2212'})
same = lambda s: re.sub(r'(?<!\S)[;|](?!\S)|\s', '', s.translate(DASH))
texts = {}


def text(source_id):
    if source_id not in texts:
        found = [p for d in ('full', 'abstracts', '.') if os.path.exists(p := f'{PAPERS}/{d}/{source_id}.txt')][:1]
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
blood, strength, walking, pictures, cmt = data('blood_tests'), data('strength'), data('walking'), data('pictures'), data('cmt_counts')
of = lambda record_id: record_id.rsplit('-', 1)[0]
quotes('individuals.csv', ((r['source_id'], r['record_id'], r['quote']) for r in people))
quotes('electrophysiology.csv', ((of(r['record_id']), r['record_id'], r['quote']) for r in nerves))
quotes('scores.csv', ((of(r['record_id']), r['record_id'], r['quote']) for r in scores))
# A family can be in more than one paper, and the words can come from any of them.
quotes('families.csv', ((next((i for i in r['also_reported_in'].split('; ') if text(i) and same(r[c]) in text(i)), r['source_id']), r['family_key'], r[c]) for r in families for c in ('de_novo_quote', 'de_novo_basis_quote', 'segregation_quote', 'shared_ancestor_quote')))
quotes('cohorts.csv', ((r['source_id'], r['cohort_id'], r[c]) for r in cohorts for c in ('quote_tested', 'quote_nefl')))
quotes('group_results.csv', ((r['source_id'], r['result_id'], r['quote']) for r in groups))
quotes('biopsies.csv', ((r['source_id'], r['record_id'], r['quote']) for r in biopsies))
quotes('blood_tests.csv', ((r['source_id'], r['record_id'], r['quote']) for r in blood))
quotes('strength.csv', ((r['source_id'], r['record_id'], r['quote']) for r in strength))
quotes('walking.csv', ((r['source_id'], r['record_id'], r['quote']) for r in walking))
quotes('pictures.csv', ((r['source_id'], r['picture_id'], r['quote']) for r in pictures))
quotes('published_counts.csv', ((r['source_id'], r['variant_id'], r['quote']) for r in counts))
# Who else is known with a cut-short copy. The words of ClinVar's entries cannot be compared here. What another paper tells of someone stands in that paper, which the note names.
cut_short = read('tools', 'maps', 'cut_short.csv')
quotes('tools/maps/tried.csv', ((next(read_in(m)[0] for m in models if m['pmid'] == r['pmid']), r['pmid'], r['quote']) for r in read('tools', 'maps', 'tried.csv')))
quotes('tools/maps/cut_short.csv', ((re.search(r'words are those of .*?\((PMC\d+)\)', r['notes'])[1] if r['known_from'] == 'another paper' else r['source'], r['protein_short'], r['said']) for r in cut_short if r['known_from'] != 'ClinVar'))
# How common CMT is, where someone counted. The number stands in the paper itself, in its abstract, or in another paper that cites it.
quotes('cmt_counts.csv', (((re.search(r'PMC\d+', r['read_from']) or [r['pmcid'] if r['read_from'] == 'full text' else r['pmid']])[0], r['pmid'], r['quote']) for r in cmt))
quotes('models_and_therapies.csv', ((re.search(r'PMC\d+', r['evidence_source'])[0] if 'PMC' in r['evidence_source'] else r['pmid'], r['study_row_id'], r['quote']) for r in models))
quotes('models_and_therapies.csv, variant_named_in', ((r['variant_named_in'].split(',')[0].split(':')[0], r['study_row_id'], r['variant_named_in'].split('"', 1)[1][:-1]) for r in models if r['variant_named_in'] != 'same'))

# quote_places.csv says where each of them stands
import make_places
places, wanted = data('quote_places'), quoted()
by_hand = {(r['source_id'], r['link']) for r in read('tools', 'maps', 'places_by_hand.csv')}
check('quote_places.csv has a place for every quote', [q[:70] for papers, q in wanted if not {(i, q) for i in papers} & {(r['source_id'], r['quote']) for r in places}])
check('quote_places.csv has every place once, and none for words that are not quoted', [q[:70] for (i, q), n in collections.Counter((r['source_id'], r['quote']) for r in places).items() if n > 1 or not any(i in papers and q == words for papers, words in wanted)])
check('every link to a quote opens its own paper', [r['link'] for r in places if not r['link'].startswith(url(r['source_id'])) and (r['source_id'], r['link']) not in by_hand])
fetched = {(r['source_id'], r['file']) for r in read('tools', 'maps', 'supplementary_files.csv')}
check('fetch_papers.py gets every supplementary file in PubMed Central that a quote comes from', [(r['source_id'], m[1]) for r in places
      if r['source_id'].startswith('PMC') and (m := re.match(r'the supplementary file ([^\s,]+)', r['place'])) and (r['source_id'], m[1]) not in fetched])
if glob.glob(f'{PAPERS}/xml/*.xml'):
    found = make_places.build()[0]
    check(f'quote_places.csv is what make_places.py finds in the papers ({len(found)} compared)', [(r['source_id'], r['quote'][:70]) for r in found if r not in places])
    lines, missed = make_places.list_places()
    check(f'the words of every line of a checking list stand in its paper, where list_words.csv says ({len(lines)} compared)', missed + [(l['record_id'], l['words'][:70]) for l, held in zip(lines, read('tools', 'maps', 'list_words.csv'), strict=True) if l != held])
else: print('SKIP  the places of the quotes and the words of the checking lists not compared: papers/ is empty')

# ---- 2. rows point at rows that exist
ids, vids, sids = {r['record_id'] for r in people}, {v['variant_id'] for v in variants}, {s['source_id'] for s in sources}
closed = {r['id'] for r in read('screening', 'not-included.csv')} | {r['pmid'] for r in read('screening', 'not-included.csv')}
half_read = {r['id'] for r in read('screening', 'not-included.csv') if r['status'] == 'supplement not reached'}   # the paper itself is open and its counts are used, but the person with the change stands in a file that could not be reached
in_table = lambda r: (re.search(r'a table in (PMC\d+)$', r.get('read_from', '')) or ['', ''])[1]   # the paper whose table of earlier studies gives the number, where the group's own paper does not
earlier = {i: r for r in read('screening', 'not-included.csv') for i in (r['id'], r['pmid'])}


def from_table(path, groups):
    """The groups whose NEFL count comes from the table of PMC8329958, where that table says something else. It has a row for each paper, such as Dohrn et al.,2017 (Germany), and cells such as 0,6% (4)."""
    with open(path, encoding='utf-8') as f: rows = [line.rstrip('\n').split('\t') for line in f]
    column = next(r for r in rows if 'NEFL' in r).index('NEFL')
    named = [(m[1], int(m[2]), r[column]) for r in rows if (m := re.match(r'(\S+) et al\.,\s*(\d{4})', r[0]))]
    for c in groups:
        author, year = earlier[c['source_id']]['first_author'], int(earlier[c['source_id']]['year'])
        cell = min(((abs(y - year), said) for name, y, said in named if author.startswith(name[:4])), default=(9, 'no such row'))[1]
        if (re.search(r'\((\d+)\)', cell) or [cell, cell])[1] != c['n_nefl']: yield c['cohort_id'], c['n_nefl'], cell


def from_shares(path, groups):
    """The same for Table 2 of PMC9312503. It prints a line for each paper, such as China, 2021 (N = 435), and after it one for each gene, such as [0.7%]."""
    with open(path, encoding='utf-8') as f: lines = [line.strip(' ;|\n') for line in f]
    first = lines.index('PMP22 CNVs'); gene = lines.index('NEFL', first) - first
    for c in groups:
        name = f"{c['country']}, {earlier[c['source_id']]['year']} (N = {c['n_tested']})"; row = next((i for i, line in enumerate(lines) if line.startswith(name)), None)
        cell = 'no such row' if row is None else lines[row + 1 + gene]
        if f"[{100 * int(c['n_nefl']) / int(c['n_tested']):.1f}%]" not in cell: yield c['cohort_id'], c['n_nefl'], cell


def from_series(path, groups):
    """The same for Supplementary Table 6 of PMC4516002. It has a column for each earlier paper, such as 16 Gess et, and a row for each gene in each form of the disease, such as CMT1F NEFL 0%."""
    with open(path, encoding='utf-8') as f: lines = f.read().split('Supplementary Table 6')[1].split('\n')
    named = re.findall(r'\d\d ?([A-Z][a-z]+)', next(line for line in lines if 'Boerkoel' in line)); said = [re.findall(r'[\d.]+%|ND|\(\d+/\d+\)', line) for line in lines if re.match(r'(CMT1F|CMT2E) +NEFL ', line)]
    for c in groups:
        cells = [row[named.index(earlier[c['source_id']]['first_author'])] for row in said if len(row) == len(named)]
        if len(cells) != 2 or sorted(f'{float(x[:-1]):.1f}' for x in cells if x[-1] == '%' and float(x[:-1])) != ([f"{100 * int(c['n_nefl']) / int(c['n_tested']):.1f}"] if int(c['n_nefl']) else []): yield c['cohort_id'], c['n_nefl'], cells


for name, rows in (('electrophysiology', nerves), ('scores', scores), ('imaging', images), ('biopsies', biopsies), ('blood_tests', blood), ('strength', strength), ('walking', walking), ('phenotypes', data('phenotypes')), ('family_trees', [r for r in data('family_trees') if r['record_id'] != 'NR']), ('pictures', [{'record_id': i} for r in pictures for i in r['record_ids'].split('; ') if i != 'NR'])):
    check(f'{name}.csv: every record_id is a person in individuals.csv', sorted({r['record_id'] for r in rows} - ids))
check('every variant named in a table is in variants.csv',
      sorted({(n, r[c]) for n, rows, c in (('individuals', people, 'variant_id'), ('individuals', people, 'second_variant_id'), ('families', families, 'variant_id'), ('models_and_therapies', models, 'variant_id'),
              ('published_counts', counts, 'variant_id'), ('variant_mentions', read('screening', 'variant_mentions.csv'), 'variant_id')) for r in rows if r[c] not in vids | {'NR'}}))
entries, shorter, tried = read('tools', 'maps', 'clinvar_open.csv'), read('tools', 'maps', 'clinvar_cut_short.csv'), read('tools', 'maps', 'searches.csv'); listed_ = lambda words: [] if words in ('none', 'NR', '') else words.split('; ')
check('the lists behind the answers name changes, papers and entries that exist, each entry once',
      [(r['name'], r['variant_id']) for r in entries if not any(v['variant_id'] == r['variant_id'] and v['protein_short'] == r['name'] for v in variants)] + [(r['protein_short'], r['variant_id']) for r in cut_short if r['variant_id'] not in vids | {'NR'}]
      + [(r['entry'], i) for r in entries for c in ('papers_out_before', 'sent_by_authors_of', 'cites_first_report_for') for i in listed_(r[c]) if i not in sids] + [(r['search_for'], i) for r in tried for i in listed_(r['papers_found']) if i not in sids]
      + [(r['search_for'], i) for r in tried for i in listed_(r['unused_found']) if i not in closed] + [r['source'] for r in cut_short if r['source'].startswith('SCV') and r['source'] not in {e['entry'] for e in shorter}]
      + [e for rows in (entries, shorter) for e, n in collections.Counter(r['entry'] for r in rows).items() if n > 1 or not re.fullmatch(r'SCV\d{9}', e)])
check('every paper named in a table is in sources.csv, or in screening/not-included.csv where only its abstract or its counts are used',
      sorted({(n, r['source_id']) for n, rows in (('individuals', people), ('families', families), ('cohorts', cohorts), ('group_results', groups), ('published_counts', counts), ('imaging', images), ('biopsies', biopsies), ('blood_tests', blood), ('strength', strength), ('walking', walking), ('family_trees', data('family_trees')), ('pictures', pictures))
              for r in rows if r['source_id'] not in (sids | closed if r.get('read_from') == 'abstract only' or in_table(r) else sids | half_read if rows is cohorts else sids)}))
for paper, compare, place in (('PMC8329958', from_table, 'supplementary/PMC8329958__*.txt'), ('PMC9312503', from_shares, 'full/PMC9312503.txt'), ('PMC4516002', from_series, 'supplementary/PMC4516002__*.txt')):
    there = [r for r in cohorts if in_table(r) == paper]
    if table := glob.glob(f'{PAPERS}/{place}'): check(f'the NEFL counts taken from a table in {paper} are what it says ({len(there)} compared)', compare(table[0], there))
    else: skipped += len(there)
check('every table that gives an NEFL count is one of these three', sorted({in_table(r) for r in cohorts} - {'', 'PMC8329958', 'PMC9312503', 'PMC4516002'}))
for name, rows, key in (('individuals', people, 'record_id'), ('families', families, 'family_key'), ('variants', variants, 'variant_id'), ('sources', sources, 'source_id'), ('cohorts', cohorts, 'cohort_id'),
                        ('models_and_therapies', models, 'study_row_id'), ('group_results', groups, 'result_id'), ('pictures', pictures, 'picture_id')):
    check(f'{name}.csv: {key} is unique', [k for k, n in collections.Counter(r[key] for r in rows).items() if n > 1])

# ---- 3. numbers and words are kept apart
bad = [(r['record_id'], f, r[f]) for r in people for f in ('age_at_onset_years', 'age_at_exam_years', 'age_at_last_followup_years', 'deceased_age') if r[f] != 'NR' and number(r[f]) is None]
bad += [(r['record_id'], 'age_at_study_years', r['age_at_study_years']) for r in nerves if r['age_at_study_years'] != 'NR' and number(r['age_at_study_years']) is None]
bad += [(r['record_id'], r['fact'], r['age_years']) for r in walking if r['age_years'] != 'NR' and number(r['age_years']) is None]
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
check('cohorts.csv uses the fixed words', [(r['cohort_id'], r['kind_of_count']) for r in cohorts if r['kind_of_count'] not in {'screened', 'screened unless solved', 'partly screened', 'solved only', 'chosen for NEFL', 'not given'}])
named = collections.defaultdict(str)
for c in cohorts: named[c['source_id']] += ' ' + c['nefl_variants']
check('a paper that has a tested group names there every change that its people carry', [(p['record_id'], p['protein_change']) for p in data('analysis') if p['source_id'] in named and p['protein_change'] != 'NR' and not re.search(r'(?<!\w)' + re.escape(p['protein_change']) + r'(?!\d)', named[p['source_id']])])
WALK = {'how they walk': {'without an aid', 'with braces', 'with an aid', 'aid not stated', 'wheelchair or bed'}, 'first steps': {'at the age given', 'late, no age given', 'never walked'}, 'braces': {'yes'}, 'foot or ankle surgery': {'yes', 'no'},
        'an aid since': {'support on one side', 'support on both sides', 'electric scooter'}, 'a wheelchair since': {'wheelchair', 'can no longer walk'}}
check('walking.csv uses the fixed words, with one row at most for each person and fact', [(r['record_id'], r['fact'], r['value']) for r in walking if r['value'] not in WALK.get(r['fact'], ())] + [k for k, n in collections.Counter((r['record_id'], r['fact']) for r in walking).items() if n > 1])
disability = {r['record_id']: int(r['value']) for r in scores if r['scale'] == 'FDS'}   # 0 to 3 is without an aid, 4 to 6 with one, 7 a wheelchair, 8 in bed
follows = lambda r: (n := disability.get(r['record_id'])) is not None and r['as_printed'].startswith(f'FDS {n}: ') and r['value'] == ('without an aid' if n < 4 else 'with an aid' if n < 7 else 'wheelchair or bed')
check('how a person walks follows from the FDS score, or stands in the quote', [(r['record_id'], r['fact'], r['as_printed']) for r in walking if not (follows(r) if r['known_from'] == 'FDS' else same(r['as_printed']) in same(r['quote']))])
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
    untested = sum(p['record_id'] in {r['record_id'] for r in m} and p['affected'] == 'yes' and p['tested'] == 'no' for p in data('family_trees'))
    want = (len(m), sum(r['affected'] == 'yes' for r in m) - untested, sum(r['affected'] == 'no' for r in m))
    if tuple(map(int, (f['people'], f['affected_carriers'], f['unaffected_carriers']))) != want: bad.append((f['family_key'], want))
    with_it = number(f['affected_relatives_with_it'])
    if with_it is not None and (with_it > max(want[1] - 1, 0) or f['de_novo'] == 'NR' and with_it < want[1] - 1 and f['segregation'] not in ('unclear', 'no', 'not tested', 'NR')): bad.append((f['family_key'], 'affected relatives', f['affected_relatives_with_it'], want))
    if (f['de_novo'] == 'NR') != (f['de_novo_basis'] == 'NR') or f['parents_confirmed'] != 'NR' and f['de_novo_basis'] == 'NR': bad.append((f['family_key'], 'how the change was shown to be new'))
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

# ---- pictures and videos in the papers
KINDS, person_ = {'photographs', 'video', 'MRI of leg muscles', 'brain MRI', 'X-ray and CT', 'nerve biopsy', 'muscle biopsy', 'nerve test curves'}, {r['record_id']: r for r in people}
bad = []
for r in pictures:
    shown = [person_[i] for i in r['record_ids'].split('; ') if i in person_]; changes, home = r['variant_ids'].split('; '), {p['family_key'] for p in shown}
    if r['kind'] not in KINDS or not r['picture_link'].startswith(url(r['source_id']) + '#'): bad.append((r['picture_id'], 'kind or link'))
    if any(p['source_id'] != r['source_id'] for p in shown) or shown and {p['variant_id'] for p in shown} != set(changes) or not set(changes) <= vids | {'NR'}: bad.append((r['picture_id'], 'people or changes'))
    if r['family_key'] != 'NR' and (r['family_key'] not in {p['family_key'] for p in people} or shown and home != {r['family_key']}) or shown and len(home) == 1 and r['family_key'] == 'NR': bad.append((r['picture_id'], 'family'))
    if 'biopsy' in r['kind'] and any((p['record_id'], r['kind'].split()[0]) not in {(b['record_id'], b['tissue']) for b in biopsies} for p in shown): bad.append((r['picture_id'], 'a biopsy that biopsies.csv does not have'))
check('pictures.csv uses the fixed kinds, opens the paper it names, and fits the people, the families, the changes and the biopsies in the other tables', bad)

# ---- the family trees
from make_genome_files import as_ped
from make_summaries import tested_without_it
from make_trees import parents, stand, trees
DRAWN = {'index_person': {'yes', 'no', 'NR'}, 'drawn_shape': {'square', 'circle', 'diamond'}, 'drawn_fill': {'filled', 'half filled', 'empty', 'question mark'}, 'drawn_as_deceased': {'yes', 'no'}, 'sex': {'male', 'female', 'NR'}, 'affected': {'yes', 'no', 'suspected', 'unknown'},
         'tested': {'yes', 'no', 'NR'}, 'carries_change': {'yes', 'no', 'NR'}, 'copies_of_change': {'0', '1', '2', 'NR'}, 'result_known_from': {'tree', 'text', 'de novo statement', 'NR'}, 'must_carry': {'yes', 'one of the two parents', 'NR'}}
T, F = trees(), {f['family_key']: f for f in families}
drawn = [(key, p, {q['person']: q for q in P}) for key, P in T.items() for p in P]; at_fault = lambda wrong: [(key, p['person']) for key, p, by in drawn if wrong(p, by)]
check('family_trees.csv uses the fixed words, with one row for each symbol of a tree', at_fault(lambda p, by: any(p[c] not in words for c, words in DRAWN.items())) + [k for k, n in collections.Counter((key, p['person']) for key, p, _ in drawn).items() if n > 1] + [k for k, n in collections.Counter((key, p['generation'], p['place']) for key, p, _ in drawn).items() if n > 1])
check('every family tree is of a family here, and a link to the figure opens its paper', [key for key, P in T.items() if any(p['source_id'] != F[key]['source_id'] or p['figure'] != F[key]['family_tree'] or not p['figure_link'].startswith((url(p['source_id']), 'https://doi.org/' + next(s['doi'] for s in sources if s['source_id'] == p['source_id']))) for p in P)] + [f['family_key'] for f in families if (f['family_tree'] != 'NR') != (f['family_key'] in T)])
check('the parents of a person in a tree stand one row higher, the father is not a woman and the mother not a man', at_fault(lambda p, by: any(q not in by or int(by[q]['generation']) != int(p['generation']) - 1 for q in parents(p)) or by.get(p['father'], p)['sex'] == 'female' != p['sex'] or by.get(p['mother'], p)['sex'] == 'male' != p['sex']))
check('the drawing of a symbol and what is said about the person fit, or a note says why not', at_fault(lambda p, by: p['notes'] == 'NR' and (p['drawn_fill'], p['affected']) not in {('filled', 'yes'), ('empty', 'no'), ('question mark', 'unknown'), ('question mark', 'suspected')} or p['notes'] == 'NR' and {'square': 'male', 'circle': 'female', 'diamond': 'NR'}[p['drawn_shape']] != p['sex']))
check('a result in a tree has a source, and only someone who was tested has one', at_fault(lambda p, by: (p['carries_change'] == 'NR') != (p['result_known_from'] == 'NR') or p['carries_change'] != 'NR' and p['tested'] != 'yes' or (p['carries_change'] == 'no') != (p['copies_of_change'] == '0') or p['carries_change'] == 'NR' and p['copies_of_change'] != 'NR'))
check('everyone in a tree who carries the change is a person here, with the same sex, illness and number of copies', at_fault(lambda p, by: p['record_id'] == 'NR' and p['carries_change'] == 'yes') + [(key, p['person'], p['record_id']) for key, p, _ in drawn if (r := person_.get(p['record_id'])) and (
    r['family_key'] != key or r['sex'] not in (p['sex'], 'NR') or r['affected'] not in (p['affected'], 'NR') or {'heterozygous': '1', 'homozygous': '2'}.get(r['zygosity'], 'NR') not in (p['copies_of_change'], 'NR') and p['tested'] == 'yes')])
check('everyone here whose family has a tree is in it, and what individuals.csv has from trees is for them', [i for i, r in person_.items() if (r['family_key'] in T or r['read_from_tree'] != 'NR') and not any(p['record_id'] == i for p in T.get(r['family_key'], ()))] + [(i, c) for i, r in person_.items() if r['read_from_tree'] != 'NR' for c in r['read_from_tree'].split('; ') if c != 'whole row' and r.get(c, 'NR') == 'NR'])
check('families.csv counts the same people as the trees', [(key, F[key]['affected_carriers'], F[key]['unaffected_relatives_without_variant']) for key, P in T.items() if F[key]['affected_carriers'] != str(sum(p['record_id'] != 'NR' and p['affected'] == 'yes' and p['tested'] != 'no' for p in P)) or int(F[key]['unaffected_relatives_without_variant'].replace('NR', '0')) != sum(int(p['people']) for p in tested_without_it(P)[2])])
bad = []
for key, P in T.items():   # the line over the children of one couple must not run into that of another
    x, homes = stand(P), collections.defaultdict(list)
    for p in P: homes[p['generation'], tuple(parents(p))].append(x[p['person']])
    spans = [(row, min(own + [middle]), max(own + [middle])) for (row, pair), own in homes.items() if pair for middle in [sum(x[q] for q in pair) / len(pair)]]
    bad += [(key, a, b) for i, a in enumerate(spans) for b in spans[i + 1:] if a[0] == b[0] and a[1] < b[2] + .2 and b[1] < a[2] + .2]
check('no line in the drawing of a tree runs into another', bad)
ped = [line.split('\t') for line in as_ped()[1:]]; sexes = {line[1]: line[4] for line in ped}
check('the PED file has everyone once, with both parents or none, a man as father and a woman as mother', [k for k, n in collections.Counter(line[1] for line in ped).items() if n > 1] + [line[1] for line in ped if (line[2] == '0') != (line[3] == '0') or line[2] != '0' and (sexes.get(line[2]), sexes.get(line[3])) != ('1', '2')])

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
cds, bad = coding(), []
for v in variants:
    m = re.fullmatch(r'c\.(\d+)([ACGT])>([ACGT])', v['cdna_normalised'])
    if not m: continue
    n = int(m[1]); start = (n - 1) // 3 * 3; codon = cds[start:start + 3]; new = codon[:(n - 1) % 3] + m[3] + codon[(n - 1) % 3 + 1:]
    if cds[n - 1] != m[2] or f"{CODE[codon]}{start // 3 + 1}{CODE[new]}" != v['protein_change' if 'protein_change' in v else 'protein_short']: bad.append((v['variant_id'], v['protein_short']))
check('every single-letter DNA change gives the protein change beside it, on NM_006158.5', bad)
check('every change of one building block has the scores of the prediction programs, and the level of evidence that goes with each', [
    v['variant_id'] for v in variants if any((number(v[p]) is None) == (v['consequence'] == 'missense') or v[p + '_evidence'] != evidence(p, v[p]) for p in ('alphamissense', 'esm1b'))])
from make_genome_files import on_37
bad = []
for v in variants:
    m = re.fullmatch(r'c\.(\d+)([ACGT])>([ACGT])', v['cdna_normalised'])
    if not m: continue
    n, a, b = int(m[1]), PAIR[m[2]], PAIR[m[3]]; g = next(top for last, top in EXONS if n <= last) - n
    want = (f'NC_000008.11:g.{g}{a}>{b}', f'NC_000008.10:g.{on_37(g)}{a}>{b}', f'NC_000008.11:{g - 1}:{a}:{b}')
    if v['consistent'] == 'yes' and (v['genomic_grch38'], v['genomic_grch37'], v['spdi']) != want: bad.append((v['variant_id'], want))
check('every single-letter DNA change has its place on both builds of the genome', bad)
places = lambda text: [int(n) for n in re.findall(r'(?<=[._])\d{7,}', text.split(':', 1)[1])]
check('every other DNA change has the same place on both builds', [v['variant_id'] for v in variants if v['spdi'] != 'NR' and [on_37(n) for n in places(v['genomic_grch38'])] != places(v['genomic_grch37'])])
from make_phenopackets import vcf
looked_up = {g['variant_id']: g for g in read('tools', 'maps', 'gnomad.csv')}
check('every change with a place on the genome was looked up in gnomAD, at that place', sorted(looked_up.keys() ^ {v['variant_id'] for v in variants if v['spdi'] != 'NR'}) + [
    i for v in variants if (i := v['variant_id']) in looked_up and looked_up[i]['place'] != '8-{pos}-{ref}-{alt}'.format(**vcf(v['spdi']))])
seen = lambda g, kind: (g[f'{kind}_alleles'], int(g[f'{kind}_alleles']) and int(g[f'{kind}_alleles']) / int(g[f'{kind}_read']))
check('variants.csv says what gnomAD had: how often each change was seen, and the share', [
    (v['variant_id'], kind) for v in variants if v['variant_id'] in looked_up for kind in ('exomes', 'genomes')
    if v[f'gnomad_{kind}_alleles'] != (times := seen(looked_up[v['variant_id']], kind))[0] or abs(float(v[f'gnomad_{kind}_af']) - times[1]) > .006 * times[1]])
check('every variant with a wrong or impossible printed form says so', [v['variant_id'] for v in variants if v['consistent'] == 'no' and v['normalisation_note'] == 'NR'])

# ---- 9. the tables and pages worked out from the others are up to date
def fresh(module, function='build'): return getattr(importlib.import_module(module), function)()
for table, module, function in (('phenotypes', 'make_phenotypes', 'build'), ('analysis', 'make_analysis', 'build'), ('variant_literature', 'make_variant_tables', 'literature'), ('variant_summary', 'make_variant_tables', 'summary'), ('baseline', 'make_baseline', 'measures'), ('baseline_values', 'make_baseline', 'single_values')):
    check(f'{table}.csv is what {module}.py builds from the other files', [] if data(table) == fresh(module, function) else [f'run tools/{module}.py'])
# Which papers name a measure of a trial, by the words in tools/maps/framework.csv: looked up again in every paper that has people in it.
def written_in(s):
    """All that a paper and its supplements say, as one line of text. Empty where the paper is not here."""
    texts = [f'{PAPERS}/{d}/{s}.txt' for d in ('full', 'abstracts', '.')]
    return ' '.join(re.sub(r'\s+', ' ', open(p, encoding='utf-8', errors='replace').read()) for p in [p for p in texts if os.path.exists(p)][:1] + sorted(glob.glob(f'{PAPERS}/supplementary/{s}__*.txt')))
written = {s: written_in(s) for s in sorted({p['source_id'] for p in people})}
if all(written.values()):
    named = lambda m: sorted(s for s, x in written.items() if re.search(m['looked_for'], x, re.I))
    check(f'the papers that name a measure of a trial are the ones in framework.csv ({len(written)} papers searched)', [(m['measure'], named(m)) for m in read('tools', 'maps', 'framework.csv') if m['looked_for'] != 'NR' and named(m) != sorted(x for x in m['mentioned_in'].split('; ') if x != 'NR')])

for folder, module in (('summaries', 'make_summaries'), ('summaries/figures', 'make_figures')):
    built = fresh(module) | (fresh('make_trees') | fresh('make_answers', 'charts') if folder.endswith('figures') else fresh('make_answers'))
    def kept(name):
        path = os.path.join(ROOT, folder, name)
        return open(path, encoding='utf-8').read() if os.path.exists(path) else None
    stray = {os.path.basename(p) for p in glob.glob(os.path.join(ROOT, folder, '*.*'))} - set(built)
    check(f'{folder}/ is what {module}.py' + (', make_trees.py and make_answers.py build' if folder.endswith('figures') else ' and make_answers.py build') + ' from data/', [n for n, body in built.items() if kept(n) != body] + sorted(stray))

kept = lambda name: open(os.path.join(ROOT, name), encoding='utf-8').read()
import answer_chart as own
import make_change_pages, make_datapackage, make_genome_files, make_list, make_page, make_phenopackets, make_questions, make_reading_list
tables = make_datapackage.describe()
check('datapackage.json and SCHEMA.md are what make_datapackage.py builds', [n for n, now in (('datapackage.json', json.dumps(make_datapackage.package(tables), indent=1, ensure_ascii=False) + '\n'), ('SCHEMA.md', '\n'.join(make_datapackage.schema(tables)) + '\n')) if kept(n) != now])
known = {(about, kind, value if '{}' in words else words) for about, _, kind, words, value, _ in make_questions.facts()}
check('every question of the quick check is about a fact that is still in the data', [q['says'] for q in make_questions.asked()['questions'] if (q['about'], q['kind'], q['value']) not in known])
for name, lines in make_list.lists().items():   # it stops when a value on one of these people has no line
    check(f'the checking list for {name} is what make_list.py builds: {len(lines)} lines, one or more for everything that analysis.csv has on these people', [] if read('accuracy', f'list-{name.lower()}.csv') == [{k: str(v) for k, v in l.items()} for l in lines] else ['run tools/make_list.py'])
    studied = collections.Counter(short for short, _ in {(v['protein_short'], m['pmid']) for m in models for v in variants if v['variant_id'] == m['variant_id']})
    check(f'more laboratory papers look at {name} than at any other change, as the page says', [(c, n) for c, n in studied.items() if c != name and n >= studied[name]])
    aged = [a for a in read('data', 'analysis.csv') if a['protein_change'] == name and a['onset_max_years'] != 'NR' and a['onset_known_as'] in ('one age', 'range')]
    check(f'{name} began by age two in everyone whose paper gives an age, as the page says: {len(aged)} people', [(a['record_id'], a['onset_max_years']) for a in aged if float(a['onset_max_years']) > 2] + ([] if aged else ['nobody has an age']))
lines = make_list.everyone()
check(f'the checking list for everyone is what make_list.py builds: {len(lines):,} lines, one or more for everything that analysis.csv has on the {len({l["record_id"] for l in lines})} people', [] if read('accuracy', 'list-everyone.csv') == [{k: str(v) for k, v in l.items()} for l in lines] else ['run tools/make_list.py'])
check('review.js takes a line apart in the order in which make_list.py gives it', [] if re.findall(r"'(\w+)'", re.search(r'const LINE = \[(.*?)\]', kept('tools/page/review.js'))[1]) == [*make_list.FOR_REVIEW, 'marks'] else ['LINE is not FOR_REVIEW'])
check('list.js takes a line apart in the order in which make_list.py gives it', [] if ['line', *re.findall(r"'(\w+)'", re.search(r'const LINE = \[(.*?)\]', kept('tools/page/list.js'))[1])[1:]] == list(make_list.PARTS) else ['LINE is not PARTS'])
page = make_page.build(); part = lambda view: page.split(f'id="view-{view}"')[-1].split('</template>')[0]
check('docs/index.html is what make_page.py builds', [] if kept('docs/index.html') == page else ['run tools/make_page.py'])
check('docs/review.html is what make_page.py builds', [] if kept('docs/review.html') == make_page.to_review() else ['run tools/make_page.py'])
# app.js and check.js take rows apart by position, and the last part, k, says where the quote stands. A new column that one of them misses would move k.
held, taken = make_page.everything(), [(name, m[2], m[1].count(',') + 1) for name in ('app.js', 'check.js') for m in re.finditer(r"\[([\w, ]*, k)\]\)? (?:=>|of) .*?'(\w+)'(?:, k\b|\)\[k\])", kept(f'tools/page/{name}'), re.S)]
check(f'the web page takes every row apart into as many columns as it has ({len(taken)} places)', [t for t in taken if {len(r) for rows in held[t[1]].values() for r in rows} != {t[2]}] if len(taken) == 12 else ['12 places expected'])
# Make your own chart: each value is the one in analysis.csv, or is left out for a reason: it is not a number, a nerve that does not respond has no speed, small children, scores of an unknown version, and
# a country that is one of several. The years to the examination are there too where the table has none because the paper gives a range for the start: the chart takes its middle.
offered, ill = own.for_page(), own.known(); names = {*own.ONLY, *own.OF_THE_GENE} | {k for one, some, _ in own.MADE_TOGETHER for k in (one, *some)}
left_out = lambda p, key: p[key] in own.SILENT | {'in words or a range'} or (key == 'cmtns' and p['cmtns_version'] != 'CMTNSv2') or ('velocity' in key and (p[key] == 'absent' or own.small(p))) or (key == 'country' and ('; ' in p[key] or p[key] in own.NOT_ONE))
as_shown, in_table = lambda v, x: v['states'][x][v['key'] == 'paper'] if 'states' in v else x, lambda v, printed: own.CLASSES.get(printed, printed) if v['key'] == 'clinvar_class' else printed if 'states' in v else number(printed.replace('absent', '0'))
column, by_range = lambda key: {'age_at_exam': 'age_at_exam_years', 'years_at_exam': 'years_from_onset_to_exam'}.get(key, key), lambda p, key: key == 'years_from_onset_to_exam' and p[key] == 'NR' and p['onset_min_years'] != p['onset_max_years']
check('"Make your own chart" has every value of data/analysis.csv, and everything that its lists name', sorted(names - {v['key'] for v in offered['variables']}) + [
    (v['key'], p['record_id']) for v in offered['variables'] if (key := column(v['key'])) in ill[0] for p, x in zip(ill, v['values']) if (not left_out(p, key) if x is None else as_shown(v, x) != in_table(v, p[key]) and not by_range(p, key))])
changes = make_change_pages.build(); there = {os.path.basename(p) for p in glob.glob(os.path.join(ROOT, 'docs', 'change', '*'))}
check('every link to a part of the web page finds it', [(view, spot) for view, spot in re.findall(r'#/(\w*)\?at=([\w-]+)', page + ''.join(changes.values())) if f'id="{spot}"' not in part(view) and f"id: '{spot}'" not in page])
check('docs/change/ and docs/sitemap.xml are what make_change_pages.py builds', sorted(there ^ (set(changes) | set(make_change_pages.FONTS))) + [n for n, body in changes.items() if n in there and kept('docs/change/' + n) != body] + (['docs/sitemap.xml'] if kept('docs/sitemap.xml') != make_change_pages.sitemap(changes) else []))
files = make_genome_files.build(); there_ = {os.path.basename(p) for p in glob.glob(os.path.join(ROOT, make_genome_files.FOLDER, '*'))}
check('docs/genome/ is what make_genome_files.py builds', sorted(there_ ^ set(files)) + [n for n, body in files.items() if n in there_ and kept(f'{make_genome_files.FOLDER}/{n}') != body])
known = {('change', n) for n in make_page.changes()} | {('person', p['record_id']) for p in people} | {(f'contribute?about={n}',) for n in (*make_page.changes(), *re.findall(r"const ANY = '([\w-]+)'", page))}   # the last ones report a mistake
check('every link in docs/change/ leads to a page that exists', [(n, to) for n, body in changes.items() if n.endswith('.html') for to in map(html.unescape, re.findall(r'href="([^"]*)"', body))
      if not (to.startswith(('https://', 'data:', '#main')) or to in ('../', './', '../#/about', '../#/one-copy', '../#/trees?at=how-to-read-the-drawings') or to in there or tuple(urllib.parse.unquote(to).removeprefix('../#/').split('/', 1)) in known)])
with open(os.path.join(ROOT, 'docs', 'reading-list.ris'), encoding='utf-8', newline='') as f: check('docs/reading-list.ris is what make_reading_list.py builds', [] if f.read() == make_reading_list.build() else ['run tools/make_reading_list.py'])
listed, bare = {b['id']: b['authors'] for b in read('tools', 'maps', 'bibliography.csv')}, lambda name: re.sub(r'\W', '', unicodedata.normalize('NFKD', name)).lower()
check('the first author of every paper is the first one in the reading list', [(r['first_author'], names) for table in (data('sources'), data('models_and_therapies'), read('screening', 'not-included.csv')) for r in table
      if not bare(names := listed[r['pmid'] if r['pmid'] != 'NR' else r['id']]).startswith(bare(r['first_author']))])
signs, broader = collections.defaultdict(lambda: collections.defaultdict(set)), {r['hpo_id']: r['broader'].split('; ') for r in read('tools', 'maps', 'hpo_broader.csv')}
for r in data('phenotypes'): signs[r['record_id']][r['status']].add(r['hpo_id'])
check('hpo_broader.csv has every sign, and disease_map.csv every name that a paper gives the disease', sorted({i for s in signs.values() for some in s.values() for i in some} - set(broader)) + sorted(
    {(p['source_id'], p['phenotype_reported']) for p in people} - {(p['source_id'], p['phenotype_reported']) for p in people for m in read('tools', 'maps', 'disease_map.csv') if m['phenotype_reported'] == p['phenotype_reported'] and m['source_id'] in ('any', p['source_id'])}))
# The search takes other words for a sign from sign_words.csv. A word that stood for two signs would lead to only one of them.
known_signs, flat, stands_for = {r['hpo_label'] for r in read('tools', 'maps', 'hpo_broader.csv')} | set(data('analysis')[0]), lambda w: re.sub('[^a-z0-9]+', ' ', w.lower()).strip(), collections.defaultdict(set)
words_for = read('tools', 'maps', 'sign_words.csv')
for r in words_for:
    for w in '; '.join(r[k] for k in ('words', 'less', 'more', 'without')).split('; '): stands_for[flat(w)].add(r['sign'])   # `also` only brings a sign up, so there a word may stand for several
check('sign_words.csv names each sign once, by a name that the data use, and no word stands for two of them', [r['sign'] for r in words_for if r['sign'] not in known_signs] + [s for s, n in collections.Counter(r['sign'] for r in words_for).items() if n > 1] + [(w, sorted(s)) for w, s in stands_for.items() if w and len(s) > 1])
# In PMC5580821-4 the sense of position is normal and the sense of vibration is not. HPO counts both as proprioception.
check('nobody lacks a sign and has a more exact form of it', [(who, i) for who, s in signs.items() if who != 'PMC5580821-4' for i in s['absent'] & {b for j in s['present'] for b in broader[j]}])
# A grade below full strength is weakness, so the person has the term for it. The three plus signs of one scale mean that weakness reaches the upper arm or thigh.
WEAK = {'arm': 'upper', 'leg': 'lower'}
UPPER = {'arm abduction', 'arm flexion', 'proximal muscles', 'hip flexion', 'knee extension'}
label = {r['hpo_id']: r['hpo_label'] for r in read('tools', 'maps', 'hpo_broader.csv')}
has = {who: {label.get(b, b) for i in s['present'] for b in (i, *broader[i])} for who, s in signs.items()}
def weak(s):
    ends = ('Proximal',) if s['grade'] == '+++' or s['part'] in UPPER else ('Distal',)
    return {f'{end} {limb}muscle weakness' for end in ends for limb in (f"{WEAK[s['limb']]} limb ", '')} | ({'Shoulder girdle muscle weakness'} if 'Proximal' in ends and s['limb'] == 'arm' else set())
check('a muscle grade below full strength comes with the sign for weakness of that part', [(s['record_id'], s['limb'], s['part'], s['grade']) for s in strength if s['grade'] not in ('5', '-') and s['part'] != 'all other muscles' and not weak(s) & has.get(s['record_id'], set())])
packets, zipped = make_phenopackets.build(), zipfile.ZipFile(os.path.join(ROOT, 'docs', 'phenopackets.zip'))
for name, held in (('phenopackets/', {os.path.basename(p): open(p, encoding='utf-8').read() for p in glob.glob(os.path.join(ROOT, 'phenopackets', '*.json'))}), ('docs/phenopackets.zip', {os.path.basename(n): zipped.read(n).decode() for n in zipped.namelist()})):
    check(f'{name} is what make_phenopackets.py builds', sorted(n for n in packets.keys() | held.keys() if packets.get(n) != held.get(n)))
try: from phenopackets.schema.v2 import Phenopacket; from google.protobuf.json_format import MessageToDict, Parse
except ImportError: print('SKIP  the Phenopackets not read with the phenopackets package: it is not installed')
else:
    plain = lambda x: {k: plain(v) for k, v in x.items() if v not in ('UNKNOWN_SEX', 'UNKNOWN_STATUS', 'UNKNOWN_PROGRESS', 'NOT_PROVIDED', 'UNKNOWN_ACTIONABILITY')} if isinstance(x, dict) else [plain(v) for v in x] if isinstance(x, list) else x   # the package leaves these words out, as they are the default
    check('the phenopackets package reads every Phenopacket and gives it back unchanged', [n for n, body in packets.items() if plain(json.loads(body)) != plain(MessageToDict(Parse(body, Phenopacket())))])
try: from openpyxl import load_workbook
except ImportError: print('SKIP  the two Excel files not compared with the tables: openpyxl is not installed')
else:
    book, bad = load_workbook(os.path.join(ROOT, 'cmt2e-evidence.xlsx'), read_only=True), []
    for t in tables:
        if t['name'] not in book.sheetnames: continue
        with open(os.path.join(ROOT, t['path']), newline='', encoding='utf-8') as f: want = list(csv.reader(f))
        got = [['' if x is None else x for x in row] for row in book[t['name']].iter_rows(values_only=True)]
        if len(got) != len(want) or any(x != y and (number(y) is None or isinstance(x, str) or float(y) != x) for a, b in zip(got, want) for x, y in zip(a, b)): bad.append(t['name'])
    check(f'cmt2e-evidence.xlsx holds the same as the {len(book.sheetnames) - 2} tables it copies', bad)
    import make_form; want, got = (make_form.content(b) for b in (make_form.build(), load_workbook(os.path.join(ROOT, make_form.FILE))))
    check(f'{make_form.FILE} is what make_form.py builds', [name for name in want.keys() | got.keys() if want.get(name) != got.get(name)])
    check('every place that the form names is a column here', [q[3] for q in make_form.QUESTIONS if len(q) > 1 and q[3] and q[3].split('.')[1] not in data(q[3].split('.')[0])[0]])

# ---- 10. the guides
import guides
check('every number in the guides is the number in the data, or is listed in guides.py with the reason', guides.problems())
pages = [p for p in glob.glob(os.path.join(ROOT, '**', '*.md'), recursive=True) if '/papers/' not in p]
check('every link in the guides and pages to a file here leads to one',
      [(os.path.relpath(p, ROOT), to) for p in pages for to in re.findall(r'\]\((?!https?:|#|mailto:)([^)#\s]+)', open(p, encoding='utf-8').read()) if not os.path.exists(os.path.join(os.path.dirname(p), to))])

# ---- 11. what the numbers mean: versions of a score, what the papers do not say, who is counted
import check_meaning
for name, bad in check_meaning.checks(): check(name, bad)

if skipped: print(f'SKIP  {skipped:,} quotes not compared: their papers are not in papers/')
print('\nRESULT:', f'{len(fails)} check(s) failed' if fails else 'all checks pass' + (' (quote check incomplete, see SKIP above)' if skipped else ''))
# The video on the start page keeps the numbers of the version it was made for. Where the data have moved on, this says so, and no check fails.
now = guides.filmed(); moved = [r for r in read('tools', 'maps', 'video.csv') if str(now[r['what']]) != r['as_filmed']]
if moved: print('NOTE   the video on the start page', 'needs a new cut:' if any(r['how'] == 'spoken' for r in moved) else 'has small numbers that are out of date, which can wait for its next cut:',
                '; '.join(f"{r['what']}: {r['as_filmed']} in the video, {now[r['what']]} now" for r in moved))
sys.exit(1 if fails else 0)
