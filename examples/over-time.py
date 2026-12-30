"""Which test results are worse in people who have had the disease for longer? Works out the first table of
https://jberon.github.io/cmt2e-evidence/#/over-time from the public file, with other tools than the page itself used.

Needs Python 3 with pandas and numpy. Run it: python3 over-time.py [folder that holds analysis.csv]
Without a folder it reads the newest file from the web.
Add --try-ranges to see how often the 95% ranges hold the right answer in made-up data (a few seconds).
"""
import sys
import numpy as np
import pandas as pd

folder = next((a for a in sys.argv[1:] if not a.startswith('--')), 'https://raw.githubusercontent.com/jberon/cmt2e-evidence/main/data')
people = pd.read_csv(f'{folder}/analysis.csv', dtype=str, na_values='NR', keep_default_na=False)
people = people[(people.count_this_person == 'yes') & (people.affected == 'yes')]   # everyone once, and only people with signs

STEPS = {'none': 0, 'grade 4': 1, 'below grade 4': 2, 'reaches the upper arm or thigh': 3}
WORSE_WHEN_LOWER = ['median_motor_velocity_m_s', 'ulnar_motor_velocity_m_s', 'median_cmap_mv', 'ulnar_cmap_mv', 'peroneal_cmap_mv', 'sural_snap_uv']
number = lambda column: pd.to_numeric(column, errors='coerce')
Z = 1.959963984540054   # 95% of the normal curve lies within so many standard deviations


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


def estimate(some, same_change=False):
    """In how many of 100 pairs the one who has had it longer has the worse result, with the 95% range. People from different families, every two families weighing the same.
    Or people with the same gene change, related or not, every two people weighing the same.

    The range is method 5 of Newcombe (Stat Med 2006;25:559-573, doi 10.1002/sim.2324), with families in place of people in the first case, and wider where the families differ more
    than it says. It holds every true value from which the number seen is no more than 1.96 standard deviations away. Its two ends are roots of an equation of the fourth degree."""
    years, result = some.years.to_numpy(float), some.result.to_numpy(float); family = pd.get_dummies(some.family).to_numpy(float)   # one column for each family, with a 1 for its people
    longer, worse = years[:, None] > years[None, :], (np.sign(result[:, None] - result[None, :]) + 1) / 2                          # of the one in the row against the one in the column: 1, 0, or a half when both are alike
    if same_change: change = some.change.fillna('').to_numpy(object); weight = (change[:, None] == change[None, :]) & (change != '')[:, None]
    else: size = family @ family.sum(0); weight = (family @ family.T == 0) / np.outer(size, size)
    weight = weight * longer; weight = weight / weight.sum(); e = (weight * worse).sum()

    unit = np.eye(len(some)) if same_change else family; two = unit.T @ weight @ unit; more = weight.sum(1) - weight.sum(0)   # what counts as one: a person or a family. more: how much longer each person had it than the others
    A = (np.triu(two + two.T, 1) ** 2).sum(); B = max(0, sum(((unit.T @ np.maximum(sign * more, 0)) ** 2).sum() for sign in (1, -1)) / 2 - A)   # how much rests on the same two, and on the same one
    part = family.T @ (weight * (worse - e)) @ family; moves = part.sum(0) + part.sum(1) - np.diag(part); n = np.count_nonzero(family.T @ (weight + weight.T).sum(1))   # how far each family moves the number
    V = e * (1 - e) * (A + B * ((1 - e) / (2 - e) + e / (1 + e))); wider = float(max(1, n / (n - 1) * (moves ** 2).sum() / V)) if V else 1
    t = np.poly1d([1, 0]); ends = (Z ** 2 * wider * t * (1 - t) * (float(A) * (2 - t) * (1 + t) + float(B) * (1 + 2 * t - 2 * t * t)) - (float(e) - t) ** 2 * (2 - t) * (1 + t)).roots
    ends = ends[np.abs(ends.imag) < 1e-6].real; ends = ends[(ends > -1e-6) & (ends < 1 + 1e-6)]; return 100 * e, 100 * ends.min(), 100 * ends.max()


def try_ranges(times=1000):
    """Made-up results for the same families and gene changes, with and without a link to the years. A family and a change each shift the result of
    everyone who shares them. How often does the 95% range of one made-up study hold the average answer of all of them?"""
    rng = np.random.default_rng(2026)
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
                made = real.assign(years=years, result=result); seen.append((estimate(made), estimate(made, True)))
            seen = np.array(seen); right = seen[:, :, 0].mean(0); held = 100 * ((seen[:, :, 1] <= right) & (right <= seen[:, :, 2])).mean(0)
            print(f"{column:44}{'yes' if link else 'no':>7}{held[0]:22.0f}{held[1]:16.0f}")


print(f"{'of 100 pairs, how often longer means worse':44}{'people':>7}{'families':>10}{'different families':>22}{'same change':>16}")
for column in ['fds', 'cmtns', 'distal_arm_weakness', 'distal_leg_weakness', *WORSE_WHEN_LOWER]:
    some = rows(column); (a, low, high), (b, lower, upper) = estimate(some), estimate(some, True)
    print(f"{column:44}{len(some):7}{some.family.nunique():10}{f'{a:.0f} ({low:.0f} to {high:.0f})':>22}{f'{b:.0f} ({lower:.0f} to {upper:.0f})':>16}")
if '--try-ranges' in sys.argv: try_ranges()
