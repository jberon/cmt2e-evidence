"""Regenerate PHENOTYPES.md and CURATION.md from data/. Run from the dataset root: python3 -I make_summaries_md.py"""
import collections, csv, os, re, statistics
ROOT = os.path.dirname(os.path.abspath(__file__))
rd = lambda n: list(csv.DictReader(open(os.path.join(ROOT, 'data', n))))
people = [i for i in rd('individuals.csv') if not i['duplicate_of'].startswith('PMC')]
nerve, scores, variants = rd('electrophysiology.csv'), rd('scores.csv'), rd('variants.csv')
V = {v['variant_id']: v for v in variants}
by = collections.defaultdict(list)
for p in people: by[p['variant_id']].append(p)
nerves = collections.defaultdict(list)
for e in nerve: nerves[e['record_id']].append(e)
scored = collections.defaultdict(list)
for s in scores: scored[s['record_id']].append(s)

ABSENT = {'a', 'nr (no response)', 'nr (non-reactive)', 'no response', 'absent', '- (absent)', 'nonresponsive', 'unexcitable',
          'no excitability', 'not recordable', 'not measurable', 'no recordable responses', 'did not show sensory responses', '0'}
STUDY = lambda e: int(e['study_number']) if e['study_number'].isdigit() else 1
def number(x):
    return float(x) if re.fullmatch(r'\d+(\.\d+)?', x.strip()) else None
def fmt(x): return f'{x:.1f}'.rstrip('0').rstrip('.')
def spread(xs):
    if not xs: return '—'
    if len(xs) == 1: return f'{fmt(xs[0])} (n=1)'
    return f'{fmt(statistics.median(xs))} ({fmt(min(xs))}–{fmt(max(xs))}, n={len(xs)})'
def first_study(p, name, measure):
    es = [e for e in nerves[p['record_id']] if e['nerve'] == name and e['measure'] == measure]
    if not es: return []
    first = min(map(STUDY, es))
    return [e['value'].strip() for e in es if STUDY(e) == first]
def velocity(p):
    xs = [number(x) for x in first_study(p, 'median', 'motor nerve conduction velocity')]
    xs = [x for x in xs if x]
    return statistics.mean(xs) if xs else None
def absent(ps, name, measure):
    """People whose every recorded response on the first study is absent, out of those with a result."""
    got = [vals for p in ps if (vals := first_study(p, name, measure))]
    return f"{sum(all(x.lower() in ABSENT for x in vals) for vals in got)} of {len(got)}" if got else '—'
def kind(t):
    t = t.lower()
    a, d = 'axonal' in t, 'demyelinating' in t
    return 'NR' if t == 'nr' else 'intermediate' if 'intermediate' in t else 'mixed' if a and d else 'axonal' if a else 'demyelinating' if d else 'other'
def types(ps):
    c = collections.Counter(kind(p['neuropathy_type_reported']) for p in ps); c.pop('NR', None)
    return ', '.join(f'{k} {n}' for k, n in c.most_common()) or '—'
def hearing(ps):
    no = {'no', '−', '-', 'normal'}
    vals = [p['hearing_loss'].strip().lower() for p in ps if p['hearing_loss'] != 'NR']
    yes = sum(v not in no for v in vals)
    return f'{yes} yes, {len(vals) - yes} no' if vals else '—'
def cmtns(ps):
    xs = []
    for p in ps:
        s = [number(x['value']) for x in scored[p['record_id']] if x['scale'] in ('CMTNS', 'CMTNSv2')]
        s = [x for x in s if x is not None]
        if s: xs.append(s[0])
    return spread(xs)
def name(v):
    c = v['cdna_normalised'] if v['cdna_normalised'] not in ('', 'NR') else v['cdna_as_printed']
    p = v['protein_normalised'] if v['protein_normalised'] not in ('', 'NR') else v['protein_as_printed']
    return f'{p} ({c})'.replace('*', '\\*')
def count(ps):
    return f"{len(ps)}{' †' if any(p['duplicate_of'].startswith('possible') for p in ps) else ''}"
papers = lambda ps: sorted({p['source_id'] for p in ps})

order = sorted(by, key=lambda k: (-len(by[k]), k))
order = [k for k in order if k in V]
big = [k for k in order if len(by[k]) >= 3]
out = ['# What each variant looks like in published patients', '',
 'One line per variant with at least three people here. Use it to see which variants have enough published detail to',
 'compare, and where the detail runs out. Generated from `data/` by `make_summaries_md.py`; do not edit by hand.', '',
 '**These are not rates.** Papers pick unusual patients, relatives share a line, and a dash means no paper here says.',
 'Middle values are medians, with the lowest and highest in brackets, and `n` is the number of people behind them.',
 'No person has checked these values yet.', '',
 '| Variant | People | Papers | Age at onset, years | Type the papers give | Median motor velocity, m/s | Sural sensory response absent | Peroneal motor response absent | Hearing loss | CMTNS or CMTNSv2 |',
 '|---|---:|---:|---|---|---|---|---|---|---|']
for k in big:
    ps = by[k]
    onset = [x for x in (number(p['age_at_onset_years']) for p in ps) if x is not None]
    vel = [x for x in map(velocity, ps) if x]
    out.append(f"| {name(V[k])} | {count(ps)} | {len(papers(ps))} | {spread(onset)} | {types(ps)} | {spread(vel)} "
               f"| {absent(ps, 'sural', 'SNAP')} | {absent(ps, 'peroneal', 'CMAP')} | {hearing(ps)} | {cmtns(ps)} |")
rest = [k for k in order if len(by[k]) < 3]
out += ['', f'{len(big)} variants are shown, carried by {sum(len(by[k]) for k in big)} people. The other {len(rest)} have one or two '
        'people each and are in [VARIANTS.md](VARIANTS.md).', '',
        '† At least one of these people may be the same person reported in another paper here.', '',
        'p.T88P stands apart: 22 of its 23 people come from one paper that describes mainly hereditary spastic paraplegia.', '', '## How the columns are worked out', '',
 '- **Age at onset** uses numbers only. Onset given in words, such as "infancy", is left out, so early onset is under-counted.',
 '- **Nerve results** use each person\'s first study. Where a paper gives several velocities for the nerve, they are averaged. A response counts as absent when every',
 '  recorded side is absent or printed as 0.',
 '- **CMTNS and CMTNSv2** are two versions of one severity score, and higher is worse. They are shown together here but are not',
 '  identical; `data/scores.csv` keeps them apart.',
 '- **Hearing loss** counts what a paper says about that person. Silence is not counted as normal hearing.',
 '- Someone reported in two papers is counted once where that is confirmed. See [`data/duplicates.csv`](data/duplicates.csv).']
open(os.path.join(ROOT, 'PHENOTYPES.md'), 'w').write('\n'.join(out) + '\n')

def clinvar(v):
    if 'Uncertain significance' in v['normalisation_note']: return 'Uncertain significance'
    if v['clinvar_ids'].startswith('not found'): return 'Not in ClinVar'
rows = [k for k in order if clinvar(V[k])]
def link(sid):
    url = f'https://pmc.ncbi.nlm.nih.gov/articles/{sid}/' if sid.startswith('PMC') else f'https://pubmed.ncbi.nlm.nih.gov/{sid}/'
    return f"[{sid}]({url})"
other = [v for v in variants if clinvar(v) and v['variant_id'] not in by]
SECOND = ('Carried here only as a second variant, beside another NEFL variant: ' + ', '.join(f'{name(v)}, {clinvar(v).lower()}' for v in other) + '.') if other else ''
cur = ['# Variants that may be worth another look in ClinVar', '',
 'These variants have published patients here, but on 23 December 2026 (UTC) ClinVar listed them as of uncertain significance or',
 'did not list them. This page gathers the published evidence for people who classify variants.', '',
 '**It is not a classification.** It does not say that any of these variants causes disease. Generated from `data/` by',
 '`make_summaries_md.py`; do not edit by hand.', '',
 '| Variant | ClinVar | People | Papers | Recorded as de novo | Segregation reported | With nerve data |', '|---|---|---:|---|---:|---:|---:|']
for k in rows:
    ps = by[k]; v = V[k]
    dn = sum('de novo' in p['inheritance_reported'].lower() for p in ps)
    seg = sum(p['segregation_confirmed'] == 'yes' for p in ps)
    cur.append(f"| {name(v)} | {clinvar(v)} | {count(ps)} | {', '.join(map(link, papers(ps)))} | {dn} | {seg} | {sum(bool(nerves[p['record_id']]) for p in ps)} |")
cur += ['', f'{len(rows)} variants, {sum(len(by[k]) for k in rows)} people. The last three columns count people. Zero means that no',
        'paper here reports it, not that it was tested and ruled out. "De novo" is the paper\'s word; `segregation_method` in',
        '`data/individuals.csv` says how it was confirmed, where the paper does.', '',
        '† At least one of these people may be the same person reported in another paper here, so do not count them as',
        'independent without checking [`data/duplicates.csv`](data/duplicates.csv).', '',
        SECOND, '',
        'The rows behind each line are in `data/individuals.csv`: filter `variant_id`. Submitting to ClinVar is a decision for the',
        'laboratories and expert panels that classify variants, working from the original papers.']
open(os.path.join(ROOT, 'CURATION.md'), 'w').write('\n'.join(cur) + '\n')
print(f'PHENOTYPES.md: {len(big)} variants; CURATION.md: {len(rows)} variants')
