"""Works out the numbers beside any chart made at https://jberon.github.io/cmt2e-evidence/#/chart once more, from the link of the chart and the public files, with
other tools than the page itself uses.

Needs Python 3 with pandas and numpy. Run it, with the link in quotes:
    python3 any-chart.py "https://jberon.github.io/cmt2e-evidence/#/chart?show=onset&by=protein_change&pick=N98S" [folder that holds analysis.csv and families.csv]
Without a folder it reads the newest files from the web. Without a link it takes the one above.
Add --try-ranges to see how often the 95% range of this chart holds the right answer when nothing is going on, and when something is.
"""
import sys
from urllib.parse import parse_qs
import numpy as np
import pandas as pd

given = [a for a in sys.argv[1:] if not a.startswith('--')]
link = next((a for a in given if 'chart' in a and ('?' in a or '#' in a)), '#/chart?show=onset&by=protein_change&pick=N98S')
folder = next((a for a in given if a != link), 'https://raw.githubusercontent.com/jberon/cmt2e-evidence/main/data')
people = pd.read_csv(f'{folder}/analysis.csv', dtype=str, na_values='NR', keep_default_na=False)
people = people[(people.count_this_person == 'yes') & (people.affected == 'yes')].reset_index(drop=True)   # everyone once, and only people with signs
number = lambda column: pd.to_numeric(people[column], errors='coerce')
families = pd.read_csv(f'{folder}/families.csv', dtype=str); families = families[families.shared_ancestor == 'likely']; ANCESTOR = dict(zip(families.family_key, families.source_id))   # families of one paper that probably have one ancestor

WEAKER = ['none', 'grade 4', 'below grade 4', 'reaches the upper arm or thigh']; REFLEX = ['absent', 'reduced', 'normal', 'brisk']
STEPS = {'distal_arm_weakness': WEAKER, 'distal_leg_weakness': WEAKER, 'walking': ['without an aid', 'with braces', 'with an aid', 'wheelchair or bed'], 'knee_reflexes': REFLEX, 'ankle_reflexes': REFLEX, 'onset_group': ['under 2', '2 to 9', '10 to 19', '20 or over']}
KINDS = {'neuropathy_group': ['demyelinating', 'intermediate', 'axonal', 'mixed'], 'protein_region': ['head', 'rod', 'tail'], 'consequence': ['missense', 'nonsense', 'in-frame deletion', 'frameshift'], 'zygosity': ['homozygous', 'heterozygous'],
         'inheritance_group': ['dominant', 'de novo', 'recessive'], 'new_or_inherited': ['de novo', 'inherited'], 'sex': ['female', 'male'], 'illness': ['nerve', 'spastic', 'other'], 'clinvar_class': ['pathogenic', 'conflicting', 'uncertain', 'none'], 'protein_change': None, 'paper': None, 'country': None}
CLASS = {'Pathogenic': 'pathogenic', 'Likely pathogenic': 'pathogenic', 'Pathogenic/Likely pathogenic': 'pathogenic', 'Conflicting classifications of pathogenicity': 'conflicting', 'Uncertain significance': 'uncertain', 'not in ClinVar': 'none', 'listed, no class given': 'none'}
NERVE = ['median_motor_velocity_m_s', 'ulnar_motor_velocity_m_s', 'median_cmap_mv', 'ulnar_cmap_mv', 'peroneal_cmap_mv', 'sural_snap_uv', 'neuropathy_group']
OF_THE_GENE = ['protein_region', 'consequence', 'clinvar_class']   # everyone with the same gene change is alike in these
BEGAN = ['onset', 'onset_group', 'age_at_exam', 'years_at_exam']   # ages and years have no day of their own
FEWEST = 4    # so many families have to stand on each side of a comparison, and twice as many in all
YEARS = 5     # the two results of one person may be no more than so many years apart, and two people have had it "about as long" when they differ by no more than this
NEAR = 5      # a difference is not seen when a check comes within so many of 50 (or twice as many of 0), and rules out the first number
Z = 1.959963984540054
began = (number('onset_min_years') + number('onset_max_years')) / 2


# ---------------------------------------------------------------- what the chart shows
def day(name):
    """The age on the day of a result, and the years that someone had had the disease by then. The examination, the nerve tests and walking each have a day of their own."""
    if name in BEGAN or name in KINDS and name not in NERVE: return None, None
    age = number('walking_age_years').where(people.walking.notna()) if name == 'walking' else number('age_at_nerve_study_years' if name in NERVE else 'age_at_exam_years')
    start = began.fillna(pd.Series(1.0, people.index).where(people.onset_group == 'under 2')) if name == 'walking' else began   # for walking, "infancy" without an age is taken as the first two years
    return age, (age - start).where(age >= start)


def column(name, shown):
    """What sort of thing this is (number, steps, yes or kinds), and the value of each person."""
    if name in ('age', 'years'): return 'number', day(shown)[name == 'years']
    if name == 'onset': return 'number', began
    if name in ('age_at_exam', 'years_at_exam'): return 'number', day('fds')[name == 'years_at_exam']
    if name == 'illness': return 'kinds', people.disease.map(lambda d: {'hereditary spastic paraplegia': 'spastic', 'neuromuscular disease': 'other', 'infantile spasms': 'other'}.get(d, 'nerve'), na_action='ignore')
    if name == 'paper': return 'kinds', people.source_id
    if name == 'clinvar_class': return 'kinds', people.clinvar_class.map(CLASS)
    if name == 'new_or_inherited': return 'kinds', people.inheritance_group.map({'de novo': 'de novo', 'dominant': 'inherited', 'recessive': 'inherited', 'inherited, mode not stated': 'inherited'})
    if name == 'country': return 'kinds', people.country.where(~people.country.str.contains('; |countries', na=False))   # one country, not one of several
    if name == 'cmtns_any': return 'number', number('cmtns')
    if name == 'cmtns': return 'number', number('cmtns').where(people.cmtns_version == 'CMTNSv2')   # the first version is another scale
    if name == 'fds': return 'number', number('fds')
    if 'velocity' in name: return 'number', number(name).where(~(number('age_at_nerve_study_years').fillna(number('age_at_exam_years')) < 5))   # nerves are still speeding up in small children
    if name.endswith(('_mv', '_uv')): return 'number', pd.to_numeric(people[name].replace('absent', '0'), errors='coerce')                             # no response counts as 0
    if name in STEPS: return 'steps', people[name].map({step: i for i, step in enumerate(STEPS[name])})
    if name in KINDS: return 'kinds', people[name] if KINDS[name] is None else people[name].where(people[name].isin(KINDS[name]))
    return 'yes', people[name]


def chosen(link):
    """What the link of a chart asks for: the people, the value and the row of each, and what is compared."""
    asked = {k: v[0] for k, v in parse_qs(link.split('?', 1)[1]).items()}; show, by, pick, against = asked['show'], asked.get('by', 'none'), asked.get('pick'), asked.get('against')
    if show in ('protein_change', 'paper', 'country') or by == 'country': raise ValueError   # there are too many of these for a chart. People can be compared by the first two, and chosen by all three
    (kind, value), (sort, row), scale, rows = column(show, show), column(by, show) if by != 'none' else (None, people.record_id), show, by
    if kind in ('yes', 'kinds') and sort in ('number', 'steps'): kind, value, sort, row, scale, rows = sort, row, kind, value, by, show   # a sign or a kind makes the rows, and the number the scale
    states = STEPS.get(rows) or KINDS.get(rows) or (['yes', 'no'] if sort == 'yes' else []); pick = pick or (states[0] if len(states) == 2 else None)
    how = 'order' if sort == 'number' or (sort == 'steps' and not pick) else None if not sort or not pick else {'yes': 'share', 'kinds': 'shares'}.get(kind, 'group')
    years = None if scale in ('age', 'years') else day(scale)[1]; age, other = (day('fds')[0] if name in ('age_at_exam', 'years_at_exam') else None if name in ('age', 'years', 'none') else day(name)[0] for name in (scale, rows))   # the age at the examination is from its day
    among = people.record_id.notna() if age is None or other is None else ~((age - other).abs() > YEARS)
    def of(choice): what, which = choice.split(':'); return what, column(what, show)[1].eq(STEPS[what].index(which) if what in STEPS else which)   # such as "sex:female": what it is about, and who is in it
    wanted = {}
    for what, who in map(of, filter(None, asked.get('only', '').split(','))): wanted[what] = wanted.get(what, False) | who   # of several groups of one kind someone has to be in one, and of every kind in some
    for who in wanted.values(): among &= who
    for _, who in map(of, filter(None, asked.get('except', '').split(','))): among &= ~who
    if against: among &= row.isin([states.index(pick), states.index(against)] if sort == 'steps' else [pick, against])   # two groups side by side. Nobody else is then in the chart
    if 'without' in asked: among &= ~people.source_id.isin(asked['without'].split(','))
    all_ = pd.DataFrame({'value': value, 'row': row, 'family': people.family_key, 'paper': people.source_id, 'change': people.protein_change, 'years': np.nan if years is None else years, 'apart': column('illness', show)[1].isin(['spastic', 'other'])})[among]
    if how in ('group', 'share', 'shares'): group = states.index(pick) if sort == 'steps' else pick; all_['inside'] = all_.row == group
    quiet = None   # everyone once more, where silence about a sign means no
    if how == 'share': quiet = all_[all_.row.notna()].fillna({'value': 'no'})
    if how in ('group', 'shares') and sort == 'yes': quiet = all_[all_.value.notna()].fillna({'row': 'no'}); quiet['inside'] = quiet.row == pick
    if quiet is not None: quiet = quiet[people.only_in_family_tree[quiet.index] != 'yes']   # of these the papers say nothing at all
    return {'how': how, 'kind': kind, 'rows': rows, 'shown': scale, 'timed': years is not None and rows not in ('age', 'years', *BEGAN), 'mixed': 'illness' not in (show, by), 'kinds': KINDS.get(show), 'people': all_[all_.value.notna() & all_.row.notna()], 'quiet': quiet}


# ---------------------------------------------------------------- the numbers
def homes(some): return pd.get_dummies(some.family).to_numpy(float)   # one column for each family, with a 1 for the people in it


def pairs(some, by, alike=None, kin=False, each=False):
    """Every two people, as two matrices: the weight of the pair where the one in the row has more of what they are compared by, and whether that one also has more of the result: 1, 0, or a
    half when both are alike. People from different families, and every two families weigh the same. With each, every two people weigh the same, and with kin too, and there relatives are
    compared as well."""
    x, y = some[by].to_numpy(float), some.value.to_numpy(float); count = np.ones((len(x), len(x))) if alike is None else alike.astype(float); H = homes(some)
    if not kin: count = count * (H @ H.T == 0)
    if not kin and not each:
        with np.errstate(divide='ignore', invalid='ignore'): count = np.nan_to_num(count / (H @ (H.T @ count @ H) @ H.T))
    return count * (x[:, None] > x[None, :]), (np.sign(y[:, None] - y[None, :]) + 1) / 2


def ranged(weight, says, H, kin=False):
    """Of 100 pairs, how often the one with more of one thing has more of the other, with the 95% range: Newcombe's method 5 (Stat Med 2006;25:559-573, doi 10.1002/sim.2324) with families in
    place of people, and wider where the families differ more than it says. The ends of the range are roots of an equation of the fourth degree."""
    if not weight.sum(): return {'few': [0, 0]}
    W = weight / weight.sum(); e = (W * says).sum(); net = W.sum(1) - W.sum(0); sides = [int((H.T @ (s * net > 1e-12) > 0).sum()) for s in (1, -1)]; taking = int((H.T @ (W + W.T) > 0).any(1).sum()); same = 100 * W[says == .5].sum()
    if min(sides) < FEWEST or taking < 2 * FEWEST: return {'few': sides, 'e': 100 * e, 'same': same}
    U = np.eye(len(W)) if kin else H; two = U.T @ W @ U; A = (np.triu(two + two.T, 1) ** 2).sum(); B = max(0, sum(((U.T @ np.maximum(s * net, 0)) ** 2).sum() for s in (1, -1)) / 2 - A)
    parts = H.T @ (W * (says - e)) @ H; moves = parts.sum(0) + parts.sum(1) - np.diag(parts); V = e * (1 - e) * (A + B * ((1 - e) / (2 - e) + e / (1 + e))); raised = max(1, taking / (taking - 1) * (moves ** 2).sum() / V) if V > 1e-15 else 1
    e, A, B, raised = map(float, (e, A, B, raised)); t = np.poly1d([1, 0]); ends = (Z ** 2 * raised * t * (1 - t) * (A * (2 - t) * (1 + t) + B * (1 + 2 * t - 2 * t * t)) - (e - t) ** 2 * (2 - t) * (1 + t)).roots
    ends = ends[np.abs(ends.imag) < 1e-6].real; ends = ends[(ends > -1e-6) & (ends < 1 + 1e-6)]; return {'of': (100 * e, 100 * ends.min(), 100 * ends.max()), 'families': sides, 'same': same}


def share(some, have):
    """How many have it in the group and among the others, and how many more that is in 100 people, with Newcombe's range for the gap between two shares (Stat Med 1998;17:873-890, method 10).
    Relatives count together: behind each share stand as many as if every family were one person, or fewer where one family is much larger."""
    two = [some[some.inside], some[~some.inside]]; yes = [side.value == have for side in two]; counts, families = [int(v) for y in yes for v in (y.sum(), len(y))], [side.family.nunique() for side in two]
    if min(families) < FEWEST or some.family.nunique() < 2 * FEWEST: return {'few': families, 'counts': counts} | ({'e': 100 * (yes[0].mean() - yes[1].mean())} if min(families) else {})
    def wilson(side, y):
        size = side.family.value_counts().to_numpy(float); m, p = size.sum() ** 2 / (size ** 2).sum(), y.mean(); middle, half = p + Z * Z / (2 * m), Z * np.sqrt(p * (1 - p) / m + Z * Z / (4 * m * m))
        return p, (middle - half) / (1 + Z * Z / m), (middle + half) / (1 + Z * Z / m)
    (p, low, high), (q, lower, upper) = map(wilson, two, yes); return {'of': tuple(100 * v for v in (p - q, p - q - np.hypot(p - low, upper - q), p - q + np.hypot(high - p, q - lower))), 'families': families, 'counts': counts}


def among(some, have, alike):
    """How many more have it in 100 people, among pairs who are alike in something: those in which only the one from the group has it, less those in which only the other one has it."""
    r = ranged(*pairs(some.assign(value=(some.value == have).astype(int)), 'inside', alike, each=True), homes(some)); turn = lambda v: 2 * v - 100
    return r | {k: turn(v) if k == 'e' else tuple(map(turn, v)) for k, v in r.items() if k in ('e', 'of')}


def side(r, still):
    """1 when the whole range, as it is printed, lies above no difference, -1 when it lies below, and 0 when the result is not clear."""
    low, high = np.floor(np.array(r['of'][1:]) + .5) if 'of' in r else (still, still); return int(low > still) - int(high < still)


def without_one(names, main, still, again):
    """A clear result once more without one paper or one gene change: the one on which most hangs, and among those the one without which the least is left."""
    s = side(main, still); near = NEAR if still else 2 * NEAR
    if not s or len(names) < 2: return {}
    def loss(name):   # how much hangs on it, from 0 (still clear) to 4 (nobody is left), and how far the rest goes the other way
        r = again(name); e = r['of'][0] if 'of' in r else r.get('e')
        if e is None: return 4, np.inf, r
        left = round((e - still) * s, 9); now = side(r, still)
        if 'of' not in r: much = 2 if left < near else 1
        elif now: much = 0 if now == s else 3
        else: much = 2 if r['of'][1] <= main['of'][0] <= r['of'][2] or left >= near else 3
        return much, -left, r
    tried = [(name, *loss(name)) for name in names]; name, _, _, r = max(tried, key=lambda t: t[1:3]); return r | {'without': name}


def compared(c):
    """The comparison, and the same once more with only those pairs that are alike in something else, without the people in whom the change shows itself mainly in another way than as a nerve
    disease, with silence as a no, with the families of one ancestor as one, without one paper, and without one gene change."""
    how, rows, some = c['how'], c['rows'], c['people']; most = lambda by: sorted(some[by].dropna().unique(), key=lambda v: (-(some[by] == v).sum(), v)); of_gene = {'protein_change', *OF_THE_GENE}
    same = lambda v: v[:, None] == v[None, :]; change = same(some.change.fillna('').to_numpy(object)) & some.change.notna().to_numpy()[:, None]; years = some.years.to_numpy(float); like = {}
    if some.paper.nunique() > 1 and rows != 'paper': like['paper'] = same(some.paper.to_numpy(object))
    if c['timed']: like['years'] = np.nan_to_num(np.abs(years[:, None] - years[None, :]), nan=99) <= YEARS
    if how != 'order' and not of_gene & {rows, c['shown']}: like['change'] = change
    def checked(still, again, only):   # again() makes the comparison with some of the people, and only() with some of the pairs
        out = {'main': again(some)} | {name: only(which) for name, which in like.items()}; main = out['main']
        if c['mixed'] and some.apart.any() and 'of' in main: out['nerve'] = again(some[~some.apart])
        if c['quiet'] is not None and 'of' in main: out['silence'] = again(c['quiet'])
        of = some.family.map(ANCESTOR); many = of.map(some.family.groupby(of).nunique()) >= 3
        if many.any() and 'of' in main: out['ancestor'] = again(some.assign(family=some.family.mask(many, of)))
        if rows != 'paper': out['one'] = without_one(most('paper'), main, still, lambda v: again(some[some.paper != v]))
        if rows in OF_THE_GENE and how != 'order': out['gene'] = without_one(most('change'), main, still, lambda v: again(some[some.change != v]))
        return {name: r for name, r in out.items() if r}
    if how in ('share', 'shares'):
        of = {kind: checked(0, lambda part, kind=kind: share(part, kind), lambda which, kind=kind: among(some, kind, which)) for kind in (['yes'] if how == 'share' else c['kinds'])}
        return of['yes'] if how == 'share' else {kind if name == 'main' else f'{kind}, {name}': r for kind, results in of.items() for name, r in results.items()}
    by = 'row' if how == 'order' else 'inside'; again = lambda part, alike=None, kin=False: ranged(*pairs(part, by, alike, kin), homes(part), kin); out = checked(50, again, lambda which: again(some, which))
    return out | ({'kin': again(some, change, True)} if how == 'order' else {})


def work(link):
    """Everything that stands beside the chart of this link."""
    c = chosen(link); some = c['people']; return {'people': len(some), 'families': some.family.nunique(), 'papers': some.paper.nunique(), 'kind': c['how'], 'results': compared(c) if c['how'] else {}}


# ---------------------------------------------------------------- trying the range
def held(link, times=300, seed=2026, kind=None):
    """The results of this chart, dealt out again among its families, so that nothing is going on: a family gets the results of a family drawn at random. And once more so that the difference stays:
    the families are drawn from the same side, or from those with about as much of what is compared by. Of 100 such studies, how many have a 95% range that holds the right answer? In a chart of kinds, for one of them."""
    c = chosen(link); some = c['people'].reset_index(drop=True)
    if kind: some, c['how'] = some.assign(value=np.where(some.value == kind, 'yes', 'no')), 'share'
    rng = np.random.default_rng(seed); how = c['how']; H = homes(some); members = [np.flatnonzero(h) for h in H.T]; value = some.value.to_numpy(object); out = []
    x = some.row.to_numpy(float) if how == 'order' else some.inside.to_numpy(float); of = lambda made: share(made, 'yes') if how == 'share' else ranged(*pairs(made, 'row' if how == 'order' else 'inside'), H)
    if 'of' not in of(some): return None
    place = np.array([x[m].mean() for m in members]); order = np.argsort(place)
    for linked in (False, True):
        seen = []
        for _ in range(times):
            made = value.copy()
            for f, own in enumerate(members):
                for level in np.unique(x[own]) if how != 'order' else [None]:
                    who = own if level is None else own[x[own] == level]
                    if not linked: pool = value[members[rng.integers(len(members))]]
                    elif level is None: near = order[np.argsort(np.abs(place[order] - place[f]))[:max(4, len(members) // 4)]]; pool = value[members[rng.choice(near)]]
                    else: side_ = [m[x[m] == level] for m in members if (x[m] == level).any()]; pool = value[side_[rng.integers(len(side_))]]
                    made[who] = rng.choice(pool, len(who))
            r = of(some.assign(value=made if how == 'share' else made.astype(float)))
            if 'of' in r: seen.append(r['of'])
        seen = np.array(seen); right = seen[:, 0].mean() if linked else 0 if how == 'share' else 50; out.append(100 * ((seen[:, 1] <= right + 1e-9) & (right - 1e-9 <= seen[:, 2])).mean())
    return out


if __name__ == '__main__':
    NAMES = {'main': 'everyone in the chart', 'paper': 'only pairs from the same paper', 'years': 'only pairs who have had it about as long', 'change': 'only pairs with the same gene change', 'kin': 'people with the same gene change, related or not',
             'nerve': 'only people described mainly with a nerve disease', 'silence': 'where the paper says nothing, taken as no', 'ancestor': 'families with one likely ancestor, as one', 'one': 'the paper that matters most', 'gene': 'the gene change that matters most'}
    try: found = work(link)
    except (KeyError, IndexError, ValueError): sys.exit('This link does not name a chart. Copy it with the button "Copy a link to this chart" on the page.')
    print(f"{link.split('?', 1)[1]}\n{found['people']} people from {found['families']} families, in {found['papers']} paper{'s' * (found['papers'] != 1)}")
    if found['kind'] in ('group', 'order'): print('Of 100 pairs, how often the one ' + ('from the group' if found['kind'] == 'group' else 'with more of what is compared by') + ' has more of what is shown, with the 95% range. At 50 there is no difference.\nWhere that is less than 50, the page says it the other way round: 100 less the number.')
    if found['kind'] in ('share', 'shares'): print('How many have it in the group and among the others, and how many more that is in 100 people, with the 95% range. At 0 there is no difference.')
    for name, r in found['results'].items():
        *kind, check = name.split(', '); words = NAMES.get(check, check); words = f"without {r['without']}, {words}" if 'without' in r else words
        print(f"  {'  ' * len(kind)}{words:60}" + ('{} of {}, {} of {}   '.format(*r['counts']) if 'counts' in r else '') + ('{:.0f} ({:.0f} to {:.0f})'.format(*r['of']) if 'of' in r else 'too few families'))
    for kind in ([] if '--try-ranges' not in sys.argv or not found['kind'] else [name for name in found['results'] if ', ' not in name] if found['kind'] == 'shares' else [None]):
        if tried := held(link, kind=kind): print((f'{kind}. ' if kind else '') + 'The same results, dealt out again among the families: the 95% range holds the right answer in {:.0f} of 100 tries when nothing is going on, and in {:.0f} when something is.'.format(*tried))
