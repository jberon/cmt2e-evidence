"""Which test results are worse in people who have had the disease for longer? Works out the first table of
https://jberon.github.io/cmt2e-evidence/#/over-time from the public file, with other tools than the page itself used.

Needs Python 3 with pandas and numpy. Run it: python3 over-time.py [folder that holds analysis.csv]
Without a folder it reads the newest file from the web.
Add --try-ranges to see how often the 95% ranges hold the right answer in made-up data (about a minute).
"""
import sys
from statistics import NormalDist
import numpy as np
import pandas as pd

folder = next((a for a in sys.argv[1:] if not a.startswith('--')), 'https://raw.githubusercontent.com/jberon/cmt2e-evidence/main/data')
people = pd.read_csv(f'{folder}/analysis.csv', dtype=str, na_values='NR', keep_default_na=False)
people = people[(people.count_this_person == 'yes') & (people.affected == 'yes')]   # everyone once, and only people with signs

STEPS = {'none': 0, 'grade 4': 1, 'below grade 4': 2, 'reaches the upper arm or thigh': 3}
WORSE_WHEN_LOWER = ['median_motor_velocity_m_s', 'ulnar_motor_velocity_m_s', 'median_cmap_mv', 'ulnar_cmap_mv', 'peroneal_cmap_mv', 'sural_snap_uv']
number = lambda column: pd.to_numeric(column, errors='coerce')
rng = np.random.default_rng(2026)
CUTS = {}   # what tail() gives for each number of families


def rows(column):
    """One row per person: family, gene change, years with the disease at this test, and the result with a sign that makes higher worse."""
    value = people[column]
    if column.startswith('distal'): result = value.map(STEPS)
    elif 'velocity' in column: result = number(value)                        # a nerve without a response has no speed
    else: result = number(value.replace('absent', '0'))                      # and a response of size 0
    if column == 'cmtns': result = result.where(people.cmtns_version == 'CMTNSv2')   # the first version is another scale
    age = number(people.age_at_nerve_study_years if column in WORSE_WHEN_LOWER else people.age_at_exam_years)
    began = (number(people.onset_min_years) + number(people.onset_max_years)) / 2
    out = pd.DataFrame({'family': people.family_key, 'change': people.protein_change, 'years': age - began, 'result': -result if column in WORSE_WHEN_LOWER else result})
    return out.dropna(subset=['family', 'years', 'result']).query('years >= 0')


def compare(some):
    """For all pairs of people: did the one who has had it longer have the worse result (1), the better one (0) or the same (0.5), and is one of the two longer."""
    years, result = (some[c].to_numpy(float)[:, None] - some[c].to_numpy(float)[None, :] for c in ('years', 'result'))
    return np.where(years == 0, 0, (np.sign(years) * np.sign(result) + 1) / 2), (years != 0).astype(float)


def tail(n):
    """With few families the middle 95% of the samples is too narrow. So less than 2.5% is left out on each side, by as much as Student's t is wider than the
    normal curve (Hesterberg 2015, the expanded percentile interval). t is read off its own curve."""
    x = np.linspace(0, 100, 2_000_001); density = (1 + x * x / (n - 1)) ** (-n / 2); t = x[np.searchsorted(np.cumsum(density) / density.sum(), .95)]
    return 100 * NormalDist().cdf(-t * (n / (n - 1)) ** .5)


def estimate(worse, longer, draws):
    """In how many of 100 pairs longer means worse, with a 95% range from drawing whole families again. Two matrices, family by family, hold the pairs."""
    n = len(worse); weight = np.vstack([np.ones(n), rng.multinomial(n, [1 / n] * n, size=draws)])
    def total(m): inside = np.diag(m); return np.einsum('di,ij,dj->d', weight, m - np.diag(inside), weight) + weight @ inside
    with np.errstate(invalid='ignore'): drawn = 100 * total(worse) / total(longer)
    CUTS[n] = cut = CUTS.get(n) or tail(n); return drawn[0], *np.nanpercentile(drawn[1:], [cut, 100 - cut])


def different_families(some, draws=2000):
    """People from different families. Every two families weigh the same."""
    family = pd.get_dummies(some.family).to_numpy(float); family = family / family.sum(0)
    worse, longer = (family.T @ m @ family for m in compare(some))
    for m in (worse, longer): np.fill_diagonal(m, 0)
    return estimate(worse, longer, draws)


def same_change(some, draws=2000):
    """People with the same gene change, related or not. Every two people weigh the same."""
    family = pd.get_dummies(some.family).to_numpy(float); change = some.change.to_numpy(object)
    alike = (change[:, None] == change[None, :]) & some.change.notna().to_numpy()[:, None]
    return estimate(*(family.T @ (m * alike) @ family for m in compare(some)), draws)


def try_ranges(times=400):
    """Made-up results for the same families and gene changes, with and without a link to the years. A family and a change each shift the result of
    everyone who shares them. How often does the 95% range of one made-up study hold the average answer of all of them?"""
    print(f"\n{'95% ranges that hold the right answer, of 100':44}{'link':>7}{'different families':>22}{'same change':>16}")
    for column in ('fds', 'distal_arm_weakness', 'median_cmap_mv'):
        real = rows(column)
        shift = lambda label: label.map(dict(zip(label.unique(), rng.normal(0, .45, label.nunique()))))
        for link in (0, .8):
            seen = []
            for _ in range(times):
                years = rng.gamma(2, 12, len(real)).round()
                result = link * (years - 24) / 17 + shift(real.family) + shift(real.change.fillna('NR')) + rng.normal(0, .77, len(real))
                if column.startswith('distal'): result = np.digitize(result, [-.7, 0, .7])
                made = real.assign(years=years, result=result); seen.append((different_families(made, 500), same_change(made, 500)))
            seen = np.array(seen); right = seen[:, :, 0].mean(0); held = 100 * ((seen[:, :, 1] <= right) & (right <= seen[:, :, 2])).mean(0)
            print(f"{column:44}{'yes' if link else 'no':>7}{held[0]:22.0f}{held[1]:16.0f}")


print(f"{'of 100 pairs, how often longer means worse':44}{'people':>7}{'families':>10}{'different families':>22}{'same change':>16}")
for column in ['fds', 'cmtns', 'distal_arm_weakness', 'distal_leg_weakness', *WORSE_WHEN_LOWER]:
    some = rows(column); (a, low, high), (b, lower, upper) = different_families(some), same_change(some)
    print(f"{column:44}{len(some):7}{some.family.nunique():10}{f'{a:.0f} ({low:.0f} to {high:.0f})':>22}{f'{b:.0f} ({lower:.0f} to {upper:.0f})':>16}")
if '--try-ranges' in sys.argv: try_ranges()
