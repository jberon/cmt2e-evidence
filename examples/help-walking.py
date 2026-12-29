"""When do people start to need help walking? Works out the numbers of
https://jberon.github.io/cmt2e-evidence/#/help-walking from the public files, with other tools than the page itself used.

Needs Python 3 with pandas and numpy. Run it: python3 help-walking.py [folder that holds analysis.csv and walking.csv]
Without a folder it reads the newest files from the web. It takes about ten seconds.
Add --try-ranges to see how often the 95% ranges hold the right answer in made-up data (about 40 seconds more).
"""
import sys
from statistics import NormalDist
import numpy as np
import pandas as pd

folder = next((a for a in sys.argv[1:] if not a.startswith('--')), 'https://raw.githubusercontent.com/jberon/cmt2e-evidence/main/data')
people, walking = (pd.read_csv(f'{folder}/{name}.csv', dtype=str, na_values='NR', keep_default_na=False) for name in ('analysis', 'walking'))
people = people[(people.count_this_person == 'yes') & (people.affected == 'yes')].set_index('record_id')   # everyone once, and only people with signs
rng = np.random.default_rng(2026)
LARGEST = 'PMC8830812'
# Ages that a paper gives in words, as the span of ages they can mean.
IN_WORDS = {'From mid-50s': (53, 57), 'From high school': (14, 18), 'From early adolescence': (10, 14), 'From early childhood': (0, 5), '4-5 years ago': (35, 36), 'by the age of 27': (0, 27)}


# ---------------------------------------------------------------- one span of years for each person
def began(p):
    """The age when it began: the middle of what the paper allows, and 1 where it only says infancy."""
    return ((pd.to_numeric(p.onset_min_years) + pd.to_numeric(p.onset_max_years)) / 2).where(p.onset_min_years.notna() | (p.onset_group != 'under 2'), 1)


def spans():
    """For each person: the years with the disease between which the need for an aid, and for a wheelchair, began. Infinity: not yet on the day the paper describes."""
    out, start = [], began(people)
    for person, facts in walking.groupby('record_id'):
        if person not in people.index: continue
        by = facts.set_index('fact')
        if 'how they walk' not in by.index: continue
        how, age = by.loc['how they walk', 'value'], float(by.loc['how they walk', 'age_years'])
        chair = [0, age] if how == 'wheelchair or bed' else [age, np.inf]
        aid = [np.nan, np.nan] if how == 'aid not stated' else [0, age] if how in ('with an aid', 'wheelchair or bed') else [age, np.inf]   # braces are not an aid here
        for fact in ('an aid since', 'a wheelchair since'):
            if fact in by.index:
                row = by.loc[fact]; since = IN_WORDS.get(row.age_as_printed) or (float(row.age_years), float(row.age_years) + 1)
                if fact == 'a wheelchair since' or row.value == 'electric scooter': chair, aid = since, (0, since[1])
                else: aid = since
        out.append([person, age, start[person], *aid, *chair])
    told = pd.DataFrame(out, columns=['person', 'age', 'began', 'aid_from', 'aid_to', 'chair_from', 'chair_to'])
    quiet = people[~people.index.isin(told.person[told.aid_to.notna() & told.age.notna()])]   # the paper does not say which aid
    age = pd.to_numeric(quiet.walking_age_years).fillna(pd.to_numeric(quiet.age_at_exam_years))
    quiet = pd.DataFrame({'person': quiet.index, 'age': age, 'began': began(quiet), 'aid_from': age, 'aid_to': np.inf, 'chair_from': age, 'chair_to': np.inf}).query('age >= began')
    def years(some):
        some = some.assign(**{c: (some[c] - some.began).clip(lower=0 if c.endswith('from') else .5) for c in some.columns if c.endswith(('from', 'to'))}).dropna(subset=['age', 'began']).reset_index(drop=True)
        about = people.loc[some.person].reset_index(drop=True); some = some.assign(family=about.family_key, paper=about.source_id, both_copies=about.zygosity == 'homozygous', years=some.age - some.began)
        return some[about.onset_is_of.fillna('a neuropathy') == 'a neuropathy']   # in the others the change shows itself mainly in another way that also affects walking
    return years(told), years(pd.concat([told[~told.person.isin(quiet.person)], quiet]))


# ---------------------------------------------------------------- the curve: half need it after h years, and the slope s says how steep it is
def left(t, h, s): return np.where(np.isinf(t), 0, 2 ** -np.minimum((np.where(np.isinf(t), 1, t) / h) ** s, 1000))


def fit(low, high, weight):
    """The most likely curve: a coarse search, then ever smaller steps around the best point."""
    def score(h, s): return weight @ np.log(np.maximum(left(low[:, None], h, s) - left(high[:, None], h, s), 1e-12))
    h, s = (g.ravel() for g in np.meshgrid(np.geomspace(3, 200, 30), np.geomspace(.3, 8, 16))); k = np.argmax(score(h, s)); at = np.log([h[k], s[k]]); step = np.array([.12, .2])
    moves = np.array([(x, y) for x in (-1, 0, 1) for y in (-1, 0, 1)])
    while step[0] > 5e-4:
        near = at + moves * step; near = np.clip(near, np.log([3, .3]), np.log([200, 8])); best = np.argmax(score(*np.exp(near).T) - 1e-9 * np.abs(moves).sum(1))
        if (moves[best] == 0).all(): step /= 2
        at = near[best]
    return np.exp(at)


def tail(n):
    """With few families the middle 95% of the samples is too narrow. So less than 2.5% is left out on each side, by as much as Student's t is wider than the
    normal curve (Hesterberg 2015, the expanded percentile interval). t is read off its own curve."""
    x = np.linspace(0, 100, 2_000_001); density = (1 + x * x / (n - 1)) ** (-n / 2); t = x[np.searchsorted(np.cumsum(density) / density.sum(), .95)]
    return 100 * NormalDist().cdf(-t * (n / (n - 1)) ** .5)


H, S = (g.ravel() for g in np.meshgrid(np.geomspace(3, 200, 181), np.geomspace(.3, 8, 51)))   # for the samples, every curve of this grid is tried


class Curve:
    """The curve for these people and this need, and one for each sample of their families."""
    def __init__(self, some, need, draws=20000):
        some = some.dropna(subset=[f'{need}_to']); self.low, self.high = some[f'{need}_from'].to_numpy(float), some[f'{need}_to'].to_numpy(float); home = pd.factorize(some.family)[0]; n = home.max() + 1
        self.people, self.cut = len(some), tail(n); self.best = fit(self.low, self.high, np.ones(len(some))); self.even = fit(self.low, self.high, 1 / np.bincount(home)[home])   # and every family once
        by_home = np.zeros((n, len(H))); np.add.at(by_home, home, np.log(np.maximum(left(self.low[:, None], H, S) - left(self.high[:, None], H, S), 1e-12)))
        drawn = rng.multinomial(n, np.full(n, 1 / n), draws); best = np.concatenate([(some @ by_home).argmax(1) for some in np.array_split(drawn.astype(float), draws // 500)]); self.weights, self.many = drawn[:, home], np.column_stack([H[best], S[best]])

    def ranged(self, values): return np.nanpercentile(values, [self.cut, 100 - self.cut])

    def soon(self, ahead):
        """Of 100 people who walk without an aid, how many begin to need one within so many years, with the 95% range."""
        able = np.isinf(self.high); start = self.low[able].clip(.5); keep = self.weights[:, able].sum(1) > 0
        risk = lambda curve, weight=None: 100 * np.average(1 - left(start + ahead, *curve) / np.maximum(left(start, *curve), 1e-300), weights=weight)
        return risk(self.best), *self.ranged([risk(c, w) for c, w in zip(self.many[keep], self.weights[keep][:, able])])


def without_a_curve(some, need):
    """The years between which the share passes one half if it is only not allowed to go down (isotonic regression, by its max-min formula)."""
    by = some.assign(used=np.isfinite(some[f'{need}_to'])).groupby('years').used.agg(['sum', 'count']); used, n = (np.concatenate([[0], np.cumsum(by[c])]) for c in ('sum', 'count')); k = len(by)
    share = np.array([max(min((used[b + 1] - used[a]) / (n[b + 1] - n[a]) for b in range(i, k)) for a in range(i + 1)) for i in range(k)]); return by.index[share < .5].max(), by.index[share > .5].min()


def needed(events, cut):
    """People per group for an 80% chance of showing that a treatment cuts this share by `cut` (two-sided 5% level)."""
    p, q = events / 100, events / 100 * (1 - cut); z = NormalDist().inv_cdf(.975) + NormalDist().inv_cdf(.8); return z ** 2 * (p * (1 - p) + q * (1 - q)) / (p - q) ** 2


def try_ranges(told, tries=1000, draws=500):
    """How often the ranges hold the right answer. Everyone keeps their family and their years, and only whether they need help is made up: from a curve that passes
    one half after h years with slope s, and a pace that relatives share. alike says how much families differ. Their paces are spread evenly around the middle,
    or half of the families are fast and the other half slow."""
    H, S = (g.ravel() for g in np.meshgrid(np.geomspace(3, 400, 110), np.geomspace(.3, 8, 34))); home = pd.factorize(told.family)[0]; n = home.max() + 1; cut = tail(n)
    seen = told.years.to_numpy(float).clip(.5); not_yet = left(seen[:, None], H, S); logs = np.log(np.maximum(np.stack([not_yet, 1 - not_yet]), 1e-12))
    around, fast_or_slow = rng.normal, lambda size: rng.choice([-1, 1], size)
    for need, h, s, alike, paces in (('aid', 24, 1.5, .25, around), ('aid', 24, 2, .5, around), ('aid', 24, 3, .75, around), ('aid', 24, 3, .5, fast_or_slow), ('aid', 26, 3, .6, fast_or_slow), ('aid', 28, 4, .7, fast_or_slow), ('chair', 41, 4, .1, around), ('chair', 41, 4, .25, around), ('chair', 41, 4, .25, fast_or_slow)):
        everyone = lambda pace: h * np.exp(alike * pace) * (-np.log2(1 - rng.random(len(pace)))) ** (1 / s); true, held = np.median(everyone(paces(size=400000))), 0
        for _ in range(tries):
            used = everyone(paces(size=n)[home]) <= seen; by_home = np.zeros((n, len(H))); np.add.at(by_home, home, np.where(used[:, None], logs[1], logs[0]))
            low, high = np.percentile(H[(rng.multinomial(n, np.full(n, 1 / n), draws) @ by_home).argmax(1)], [cut, 100 - cut]); held += low <= true <= high
        kinds = f'families differ by {alike}' if paces is around else f'fast and slow families, half after {h * np.exp(-alike):.0f} or {h * np.exp(alike):.0f}'
        print(f'  {need:6} half after {true:.0f} years, slope {s}, {kinds}: held in {100 * held / tries:.0f} of 100 tries')


if __name__ == '__main__':
    told, silence = spans(); largest = told[told.paper == LARGEST]; sizes = largest.family.value_counts()
    print('How many of the people in the largest study used an aid, and a wheelchair, by years since it began')
    for low, high in ((0, 10), (10, 20), (20, 30), (30, 40), (40, 99)):
        some = largest[largest.years.between(low, high, inclusive='left')]; print(f'  {low:2} to {high:2}: {np.isfinite(some.aid_to).sum()} and {np.isfinite(some.chair_to).sum()} of {len(some)}')
    print('\nHalf of the people need it after so many years, with the 95% range. The ends of a range move a little with the random samples')
    for name, some in (('largest study', largest), ('without its largest family', largest[largest.family != sizes.index[0]]), ('all papers', told), ('without the recessive form', told[~told.both_copies]), ('no aid named means none', silence)):
        for need in ('aid', 'chair'):
            c = Curve(some, need); low, high = c.ranged(c.many[:, 0]); print(f'  {name:28}{need:7}{c.people:4} people  {c.best[0]:5.1f} ({low:.0f} to {high:.0f}), and {c.even[0]:.1f} if each family counts once')
            if name == 'largest study': print('      without a curve: between years', *(f'{x:.0f}' for x in without_a_curve(some, need)))
            if need == 'aid':
                for ahead in ((1, 2, 3, 5) if name == 'largest study' else (2,)):
                    risk, low, high = c.soon(ahead); print(f'      of 100 people without an aid, {risk:.1f} begin to need one within {ahead} years ({low:.0f} to {high:.0f}); to show a cut by half {needed(risk, 1 / 2):,.0f} people per group, by a third {needed(risk, 1 / 3):,.0f}')
    if '--try-ranges' in sys.argv:
        print('\nHow often the 95% range holds the right answer, in made-up data for the people of the largest study'); try_ranges(largest)
