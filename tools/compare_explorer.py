"""Set everything that the page Explore the people (#/explore) shows for some thousand choices made at random against the same numbers worked out here, from the files in data/ and with code of its
own. Not part of the build: it needs Node with Playwright, pandas and numpy. Run it when explore.js, explorer.py or chart.js has changed, after make_page.py:

    node tools/page/explored.js folder && python3 tools/compare_explorer.py folder

1. Who is in each group, for every way to arrange people. Nothing here comes from tools/explorer.py: the rules are written once more, from the words on the page and from SCHEMA.md.
2. Every view: how many people each step keeps, how many it turns away, of how many the papers say nothing, and every row, share, cell and count of families and papers.
3. What sets a group apart: the comparison with the people who are said not to fit, with all its checks, by examples/any-chart.py, which is a second program for the chart page already.
"""
import collections, glob, json, os, sys
import pandas as pd
from common import ROOT
from compare_charts import differs, program

# Groups that are not exact, and the groups that someone in them may belong to: of these people the papers do not say whether they do.
VAGUE = {'onset': ('childhood or adolescence, age not given', {'under 2', '2 to 9', '10 to 19'}), 'walks': ('aid not stated', {'without an aid', 'with braces', 'with an aid'})}
read = lambda name, folder='data': pd.read_csv(os.path.join(ROOT, folder, name + '.csv'), dtype=str, keep_default_na=False)


def groups():
    """{way: {group: the people in it}}, and for each way of whom the papers say anything (None where that is not asked), and for the signs who is said not to have each."""
    A = read('analysis'); A = A[A.count_this_person == 'yes'].set_index('record_id'); I = read('individuals').set_index('record_id').loc[A.index]; V = read('variants').set_index('variant_id'); everyone = set(A.index); G, told, lacks = {}, {}, {}
    def one(key, values):   # values: a Series with the group of each person, empty where it is not told
        values = values[values.notna() & (values != '')]; G[key] = {g: set(some.index) for g, some in values.groupby(values)}; told[key] = set(values.index)
    def bands(key, numbers, limits, names):
        x = pd.to_numeric(numbers, errors='coerce').dropna(); one(key, pd.cut(x, [*limits, float('inf')], right=False, labels=names).astype(str))
    short = I.variant_id.map(lambda v: V.protein_short.get(v, '')).replace('NR', ''); codon = I.variant_id.map(lambda v: V.codon.get(v, '')).replace('NR', ''); one('change', short)
    one('region', pd.to_numeric(codon, errors='coerce').map(lambda c: '' if pd.isna(c) else 'head' if c < 93 else 'rod' if c < 397 else 'tail')); one('kind', I.variant_id.map(lambda v: V.consequence.get(v, '')).replace('NR', ''))
    one('copies', I.zygosity.map(lambda z: {'homozygous': 'both', 'heterozygous': 'one'}.get(z, ''))); one('sex', I.sex.where(I.sex.isin(['male', 'female']), ''))
    one('came', A.inheritance_group.map(lambda h: 'new' if h == 'de novo' else 'inherited' if h in ('dominant', 'recessive', 'inherited, mode not stated') else ''))
    one('clinvar', I.variant_id.map(lambda v: V.clinvar_class.get(v, '')).replace('NR', '').map(lambda c: '' if not c else 'pathogenic' if c.lower().replace('likely ', '').split('/')[0] == 'pathogenic' else 'conflicting' if c.startswith('Conflicting') else 'uncertain' if c.startswith('Uncertain') else 'none'))
    G['country'] = collections.defaultdict(set); places = A.country.where(~A.country.str.contains('countries') & (A.country != 'NR'), ''); told['country'] = set(places[places != ''].index)
    for i, text in places.items():
        for land in filter(None, text.split('; ')): G['country'][land].add(i)
    # The age when seen: at the examination, else on the day when the paper tells how someone with signs walks, else at the nerve test. For the second of these a start in infancy counts as age 1.
    age = lambda column: pd.to_numeric(column, errors='coerce'); walked = read('walking'); walked = age(walked[walked.fact == 'how they walk'].set_index('record_id').age_years).reindex(A.index).where(I.affected == 'yes'); exam, nerve = age(I.age_at_exam_years), age(A.age_at_nerve_study_years)
    one('onset', A.onset_group.replace('NR', '')); bands('examined', exam.fillna(walked).fillna(nerve), [0, 18, 40, 60], ['under 18', '18 to 39', '40 to 59', '60 or over'])
    middle = (age(A.onset_min_years) + age(A.onset_max_years)) / 2; since = lambda day, start: (day - start).where(day >= start); years = since(exam, middle).fillna(since(walked, middle.fillna(A.onset_group.map({'under 2': 1.0})))).fillna(since(nerve, middle)); bands('years', years, [0, 10, 20, 30], ['under 10', '10 to 19', '20 to 29', '30 or more'])
    one('ill', I.affected.map(lambda a: a if a in ('yes', 'no') else 'not known')); one('disease', A.disease.replace('NR', '')); one('illness', A.disease.map(lambda d: '' if d == 'NR' else 'spastic' if 'spastic paraplegia' in d else 'other' if d in ('neuromuscular disease', 'infantile spasms') else 'nerve'))
    one('type', A.neuropathy_group.replace('NR', '')); one('walks', A.walking.replace('NR', '')); one('hands', A.distal_arm_weakness.replace('NR', '')); one('feet', A.distal_leg_weakness.replace('NR', '')); one('knee', A.knee_reflexes.replace('NR', '')); one('ankle', A.ankle_reflexes.replace('NR', ''))
    bands('score', A.cmtns, [0, 11, 21], ['0 to 10', '11 to 20', '21 or more']); one('paper', I.source_id)

    had = lambda table, keep=None: {r.record_id for r in read(table).itertuples() if keep is None or keep(r)} & everyone; full = lambda column, empty=('NR', 'no'): set(A.index[~A[column].isin(empty)])
    sittings = lambda table, number, age: {i for i, some in read(table).groupby('record_id') if some[number].nunique() > 1 and (age is None or some[age].nunique() > 1)}
    G['has'] = {'onset': full('onset_group', ('NR',)), 'exam': full('age_at_exam_years'), 'electrophysiology': had('electrophysiology'), 'walking': full('walking'), 'strength': had('strength'), 'cmtns': full('cmtns'), 'cmtes': had('scores', lambda r: r.scale.startswith('CMTES')),
                'hearing': full('hearing_loss', ('NR',)), 'fds': full('fds'), 'creatine-kinase': had('blood_tests', lambda r: r.test == 'creatine kinase'), 'imaging': had('imaging'), 'biopsies': had('biopsies'), 'neurofilament': had('blood_tests', lambda r: r.test == 'neurofilament light'),
                'again': (sittings('electrophysiology', 'study_number', 'age_at_study_years') | sittings('imaging', 'scan_number', None) | had('scores', lambda r: r.visit not in ('NR', 'first'))) & everyone,
                'cmtpeds': had('scores', lambda r: r.scale == 'CMTPedS'), 'scores': had('scores'), 'blood_tests': had('blood_tests'), 'pictures': {i for some in read('pictures').record_ids for i in some.split('; ')} & everyone}; told['has'] = everyone
    walk = read('walking'); walk = walk[walk.record_id.isin(everyone)]; of = lambda mask: set(walk[mask].record_id); how = walk.fact == 'how they walk'
    G['help'] = {'braces': of((walk.fact == 'braces') & (walk.value == 'yes') | how & (walk.value == 'with braces')), 'aid': of((walk.fact == 'an aid since') | how & (walk.value == 'with an aid')),
                 'wheelchair': of((walk.fact == 'a wheelchair since') | how & (walk.value == 'wheelchair or bed')), 'surgery': of((walk.fact == 'foot or ankle surgery') & (walk.value == 'yes'))}; told['help'] = everyone
    lab = read('models_and_therapies'); kinds = {'mouse model': 'mouse', 'patient cells': 'patient_cell', 'patient tissue': 'patient_tissue'}; studied = collections.defaultdict(set)
    for r in lab.itertuples():   # an entry names the variant, and what counts is the altered protein, whichever change in the DNA makes it
        for v in r.variant_id.split('; '):
            if V.protein_short.get(v, 'NR') != 'NR': studied[V.protein_short[v]].add(kinds.get(r.study_kind, 'cell_and_protein'))
    G['lab'] = collections.defaultdict(set); told['lab'] = told['change']
    for i, c in short[short != ''].items():
        for kind in studied[c] or {'none'}: G['lab'][kind].add(i)

    above = {r.hpo_id: [] if r.broader == 'NR' else r.broader.split('; ') for r in read('hpo_broader', 'tools/maps').itertuples()}; names = {r.hpo_id: r.hpo_label for r in read('hpo_broader', 'tools/maps').itertuples()}
    def over(term): return {term}.union(*(over(t) for t in above.get(term, [])))
    have, deny = collections.defaultdict(set), collections.defaultdict(set)
    for r in read('phenotypes').itertuples():
        if r.record_id in everyone: names.setdefault(r.hpo_id, r.hpo_label); {'present': have, 'absent': deny}.get(r.status, collections.defaultdict(set))[r.record_id].add(r.hpo_id)
    G['term'], lacks['term'] = collections.defaultdict(set), collections.defaultdict(set)
    for i in everyone:
        mine = {b for t in have[i] for b in over(t) if b == t or b not in deny[i]}
        for t in mine: G['term'][names[t]].add(i)
        for t in deny[i] - mine: lacks['term'][names[t]].add(i)
    main = list(A.columns[A.columns.get_loc('hearing_loss'):]); G['sign'] = {c: set(A.index[A[c] == 'yes']) for c in main}; lacks['sign'] = {c: set(A.index[A[c] == 'no']) for c in main}
    return G, told, lacks, A


def check_groups(page, G, lacks):
    bad = []
    for key, got in page.items():
        for side, mine in (('holds', G[key]), *([('lacks', lacks[key])] if 'lacks' in got else [])):
            theirs = {name: set(some) for name, some in zip(got['states'], got[side])}
            for name in {*theirs, *(mine if side == 'holds' and key not in ('sign', 'term') else ())}:
                a, b = theirs.get(name, set()), mine.get(name, set())
                if a != b: bad.append(f'{key}, {name}, {side}: {len(a)} on the page and {len(b)} here. Only on the page: {sorted(a - b)[:4]}. Only here: {sorted(b - a)[:4]}')
    missing = {k for k in G if k not in page}; return bad + [f'the page has no way called {k}' for k in missing]


def says(s, i, G, told, lacks):
    """Whether someone stays in a step: True, False, or None where the papers do not say."""
    key, mine = s['key'], any(i in G[s['key']].get(g, ()) for g in s['at'])
    if key in ('sign', 'term'): return (not s['not']) if mine else s['not'] if i in lacks[key].get(s['at'][0], ()) else None
    if i not in told[key] or not mine and (key == 'help' or key in VAGUE and VAGUE[key][1] & set(s['at']) and i in G[key].get(VAGUE[key][0], ())): return None
    return mine != s['not']


def sides(steps, G, told, lacks, A):
    """Who fits in every step, who is said not to fit in one of them, and the rest, of whom the papers do not say it."""
    all_ = {i: [says(s, i, G, told, lacks) for s in steps] for i in A.index}; inside = {i for i, x in all_.items() if all(x)}; outside = {i for i, x in all_.items() if False in x}; return inside, outside, set(all_) - inside - outside


def check_view(v, G, told, lacks, A):
    now, bad = set(A.index), []; say = lambda what, a, b: bad.append(f"{v['address']}  {what}: {a} on the page and {b} here") if a != b else None
    for s in v['steps']:
        said = [says(s, i, G, told, lacks) for i in now]; say('before', s['before'], len(now)); now = {i for i in now if says(s, i, G, told, lacks)}; say(f"kept by {s['key']}", s['n'], len(now)); say(f"turned away by {s['key']}", s['out'], said.count(False)); say(f"not told by {s['key']}", s['silent'], said.count(None))
    say('the people', v['people'], sorted(now)); say('families', v['families'], A.family_key[sorted(now)].nunique()); say('papers', sorted(map(tuple, v['papers'])), sorted(collections.Counter(A.source_id[sorted(now)]).items()))
    by = v['by']; single = by not in ('sign', 'term', 'has', 'help', 'lab'); own = [s for s in v['steps'] if s['key'] == by and not s['not']] if single else []; say('whether the other groups stay in sight', v['own'], bool(own))
    shown, others, unsure = sides([s for s in v['steps'] if s not in own[:1]], G, told, lacks, A); signed = by in ('sign', 'term'); say('people who are said not to fit', v['others'], len(others)); say('people of whom it is not said', v['unsure'], len(unsure))
    of = lambda g, some: len(some & (G[by].get(g, set()) | lacks[by].get(g, set()))) if signed else len(some) if by == 'help' else len(some & told[by] - (G[by].get(VAGUE[by][0], set()) if by in VAGUE and g in VAGUE[by][1] else set()))
    tone = None if v['color'] == 'none' else v['color']; order = PAGE[tone]['states'] if tone in PAGE else None; seen = set()
    if order and len(order) > 5:   # so many colors cannot be told apart: only those that are there, and none at all when these are more than five
        order = [g for g in order if shown & G[tone].get(g, set())]; tone = tone if len(order) <= 5 else None
    def part(k, some):   # who of some people has the color of column k, and the last column is for those of whom it is not told
        if order is not None: return some & G[tone].get(order[k], set()) if k < len(order) else some - set().union(*G[tone].values())
        yes, no = G['sign'][tone], lacks['sign'][tone]; return some & (yes if k == 0 else no) if k < 2 else some - yes - no
    for r in v['rows']:
        g = r['value']; mine, no = shown & G[by].get(g, set()), shown & lacks[by].get(g, set()) if signed else set(); seen |= mine | no
        say(f'{g}, people', r['yes'], len(mine)); say(f'{g}, said not to', r['no'], len(no)); say(f'{g}, of whom it is told', r['of'], of(g, shown)); say(f'{g}, the others', r['theirs'], len(others & G[by].get(g, set()))); say(f'{g}, of the others it is told', r['ofThem'], of(g, others))
        say(f'{g}, by color', r['cells'], [[len(part(k, mine)), len(part(k, mine)) + len(part(k, no)) if signed else len(mine)] for k in range(len(order) + 1 if order is not None else 3)] if tone else [])
    everywhere = [g for g in G[by] if shown & G[by][g]]; say('groups without a row', sorted(set(everywhere) - {r['value'] for r in v['rows']}) if by not in ('sign',) else [], []); say('people without a row', v['rest'], len(shown - seen)); say('lines of the file', v['csv'], len(v['rows'])); return bad


def check_beside(lines, G, told, lacks, A):
    """The comparison with the people who are said not to fit. The group gets a column of its own in the public program for a moment, which is empty for those of whom the papers do not say it."""
    space = program()['work'].__globals__; work, people = space['work'], space['people']; space['KINDS']['chosen'] = ['yes', 'no']; bad, n = [], 0
    for b in lines:
        inside, outside, _ = sides(b['steps'], G, told, lacks, A); people['chosen'] = people.record_id.map(lambda i: 'yes' if i in inside else 'no' if i in outside else None)
        if inside != set(b['people']): bad.append(f"{b['address']}  not the same people"); continue
        got = work(f"#/chart?show={b['show']}&by=chosen&pick=yes"); mine, theirs = b['results'], got['results']
        if b['kind'] != got['kind']: bad.append(f"{b['address']}  {b['show']}: {b['kind']} on the page and {got['kind']} here"); continue
        theirs = {k: r for k, r in theirs.items() if b['kind'] != 'shares' or theirs[k.split(', ')[0]]['counts'][::2] != [0, 0]}
        for name in dict.fromkeys([*mine, *theirs]): n += 1; bad += [f"{b['address']}  {b['show']}, {words}" for words in differs(mine.get(name), theirs.get(name), name)]
    return bad, n


if __name__ == '__main__':
    folder = sys.argv[1]; PAGE = json.load(open(os.path.join(folder, 'groups.json'), encoding='utf-8')); lines = lambda name: [json.loads(line) for file in sorted(glob.glob(os.path.join(folder, name))) for line in open(file, encoding='utf-8') if line.strip()]
    G, told, lacks, A = groups(); bad = check_groups(PAGE, G, lacks); print(f"{sum(len(w['states']) for w in PAGE.values())} groups in {len(PAGE)} ways to arrange {len(A)} people: {len(bad) or 'none'} differ"); views = lines('views-*.jsonl')
    wrong = [b for b in (check_view(v, G, told, lacks, A) for v in views) if b]; print(f'{len(views)} views: {len(wrong) or "none"} differ'); beside = lines('beside-*.jsonl'); other, n = check_beside(beside, G, told, lacks, A)
    print(f'{len(beside)} comparisons of a group with the others, {n} with their checks: {len(other) or "none"} differ'); bad += [words for b in wrong for words in b] + other
    print('\n'.join(bad[:40])); sys.exit(bool(bad))
