"""How many people may have CMT2E? Works out the numbers of
https://jberon.github.io/cmt2e-evidence/#/how-many from the public files, with other tools than the page itself used.

Needs Python 3 with pandas and numpy. Run it: python3 how-many.py [folder that holds the whole dataset]
Without a folder it reads the newest files from the web. It takes a few seconds.
Add --try-ranges to see how often the ranges hold the right answer in made-up data (about half a minute more).
"""
import re
import sys
from math import exp, lgamma
from statistics import NormalDist
import numpy as np
import pandas as pd

folder = next((a for a in sys.argv[1:] if not a.startswith('--')), 'https://raw.githubusercontent.com/jberon/cmt2e-evidence/main')
table = lambda name: pd.read_csv(f'{folder}/{name}.csv', dtype=str, na_values='NR', keep_default_na=False)
numbers = lambda text, pattern: [int(x.replace(',', '')) for x in re.search(pattern, text).groups()]
places = table('tools/maps/populations').set_index('place'); lives = places.people.astype(int)
rng = np.random.default_rng(2026)
EUROPE, ASIA = 'Europe', 'East Asia'


# ---------------------------------------------------------------- the two numbers that were counted
def counts():
    """How many people in 100,000 have CMT of any type: one row for each count that is used."""
    some = table('data/cmt_counts').query('used == "yes"'); return some.assign(rate=some.per_100000.astype(float), year=some.year.astype(int))


def groups():
    """People tested because of CMT: one row for each group that counts, or that counts if one choice is made differently (counts_if)."""
    some = table('tools/maps/nefl_share').set_index('cohort_id').join(table('data/cohorts').set_index('cohort_id')); some['country'] = some.country.str.replace(r' \(.*\)', '', regex=True)
    some[['n', 'k']] = some[['n_tested', 'n_nefl']].apply(pd.to_numeric); some['region'] = some.country.map(places.region); return some[some.used.eq('yes') | some.counts_if.notna()]


def with_the_duplication(big, small):
    """The large Japanese group left out the PMP22 duplication in the demyelinating forms. A smaller one counted it, so the same share is put back."""
    slow, _ = numbers(big.notes, r'([\d,]+) of the ([\d,]+) had a demyelinating form'); double, everyone = numbers(small.notes, r'([\d,]+) of the ([\d,]+) had the PMP22 duplication'); return big.n + round(slow * double / (everyone - double))


# ---------------------------------------------------------------- one times the other
def student(v):
    """The point below which 97.5% of Student's t lies, read off its own curve."""
    x = np.linspace(0, 100, 2_000_001); density = (1 + x * x / v) ** (-(v + 1) / 2); return x[np.searchsorted(np.cumsum(density) / density.sum(), .95)]


T = {v: student(v) for v in range(2, 12)}


def share(n, k):
    """The share with an NEFL change, and how uncertain its logarithm is: from how far each group is from the share of all, but never less than chance alone makes it."""
    p, G = k.sum() / n.sum(), len(n); between = G / (G - 1) * ((k - p * n) ** 2).sum() / n.sum() ** 2; return p, np.sqrt(max(between, p * (1 - p) / n.sum())) / p


def estimate(rate, n, k, draws=200_000):
    """The share with an NEFL change, and the people with CMT2E in a million, each with its range. The number takes the middle count of CMT. In the range every other
    sample of the counts gives its average instead, because a few places with far more people pull the average of a whole region up."""
    rate, n, k = (np.asarray(x, float) for x in (rate, n, k)); (p, error), v = share(n, k), len(n) - 1; low, high = p * np.exp([-T[v] * error, T[v] * error])
    if len(rate) < 5: return (p, low, high), (10 * np.median(rate) * p, 10 * rate.min() * low, 10 * rate.max() * high)   # with two counts: from the lower one to the higher one
    drawn = rng.choice(rate, (draws, len(rate))); level = np.where(np.arange(draws) % 2, drawn.mean(1), np.median(drawn, 1)); return (p, low, high), (10 * np.median(rate) * p, *np.percentile(10 * level * p * np.exp(error * rng.standard_t(v, draws)), [2.5, 97.5]))


def by_a_model(n, k):
    """The share worked out another way: the true share differs from group to group (a beta-binomial model). Returns the most likely mean, the lowest and the
    highest that still fit, and how much the groups then differ (the standard deviation, as a part of the mean)."""
    log_gamma = np.vectorize(lgamma); mean, unlike = (g.ravel() for g in np.meshgrid(np.geomspace(1e-3, 3e-2, 120), np.r_[.01, np.linspace(.05, 3, 60)])); size = (1 - mean) / mean / unlike ** 2 - 1; keep = size > 0; mean, unlike, size = mean[keep], unlike[keep], size[keep]; a, b = mean * size, (1 - mean) * size
    fits = sum(log_gamma(x + a) + log_gamma(m - x + b) - log_gamma(m + size) for m, x in zip(n, k)) + len(n) * (log_gamma(size) - log_gamma(a) - log_gamma(b)); best = fits.argmax(); near = fits > fits[best] - NormalDist().inv_cdf(.975) ** 2 / 2
    return mean[best], mean[near].min(), mean[near].max(), unlike[best]


# ---------------------------------------------------------------- how common one gene change can be
def too_common(most_people):
    """How many copies of one change gnomAD can hold if it makes at least half of its carriers ill and causes no more of CMT2E than it may (Whiffin 2017)."""
    people, seen = table('data/analysis'), table('tools/maps/gnomad'); people = people[people.count_this_person.eq('yes') & people.protein_change.notna()]
    here = people.groupby('protein_change').family_key.nunique(); there = table('data/published_counts').set_index('protein_short').families.astype(int)
    def wilson(k, n, z=NormalDist().inv_cdf(.975)): p = k / n; return (p + z * z / 2 / n + z * np.sqrt(p * (1 - p) / n + z * z / 4 / n / n)) / (1 + z * z / n)
    part = max(wilson(here, here.sum()).max(), wilson(there, there.sum()).max()); read = pd.to_numeric(seen.exomes_read).max() + pd.to_numeric(seen.genomes_read).max()
    def chance(n, mean): return sum(exp(i * np.log(mean) - mean - lgamma(i + 1)) for i in range(n + 1))
    often = most_people / 1e6 / 2 * part / .5; most = next(n for n in range(100) if chance(n, often * read) >= .95)
    ill = people[people.affected.eq('yes') & people.zygosity.ne('homozygous')]; ill = ill[ill.consequence.isin(['missense', 'in-frame deletion'])]
    copies = seen.set_index('variant_id')[['exomes_alleles', 'genomes_alleles']].apply(pd.to_numeric).sum(axis=1); ill = ill.assign(copies=ill.variant_id.map(copies))
    by = ill.groupby('protein_change').copies.first(); known = ill[ill.clinvar_class.str.match('Pathogenic|Likely pathogenic', na=False) & ill.consequence.eq('missense')]
    def can_be_ill(n):   # the largest part of its carriers, with the fewest copies that could be expected where n were read
        mean = np.linspace(1e-3, n, 20001); fewest = mean[np.searchsorted([1 - chance(int(n) - 1, m) for m in mean], .05)]; return most_people / 1e6 * part * read / 2 / fewest
    return part, often, most, by, known.groupby('protein_change').copies.first(), int(read), {c: can_be_ill(n) for c, n in by[by > most].items()}


def try_ranges(C, G, tries=5000, draws=2000):
    """How often a range holds the right answer. The groups keep their sizes and the counts their number. What is made up is how common CMT is in each place that was
    counted, and how large the share is in each group. Both differ from place to place, by about as much as the real ones do, or by less or more. There are two
    right answers for the people per million: that of a typical place, and that of the whole region, which is higher because some places have far more people with CMT."""
    for where, ways in ((EUROPE, ((.8, .5), (.8, 1.2), (.8, 2))), (ASIA, ((.5, .1), (.5, .5), (.8, .5)))):
        rate, some = C[C.region == where].rate.to_numpy(), G[G.region == where]; n, true = some.n.to_numpy(int), some.k.sum() / some.n.sum()
        for spread, unlike in ways:
            held, above, size = np.zeros(3), np.zeros(2), (1 - true) / true / unlike ** 2 - 1; typical, average = 100 * true, 100 * true * np.exp(spread ** 2 / 2)
            for _ in range(tries):
                found = rng.binomial(n, rng.beta(true * size, (1 - true) * size, len(n)))
                if not found.any(): continue   # nobody in any group: no estimate, and so no range that is right
                (_, low, high), (_, least, most) = estimate(np.exp(rng.normal(np.log(10), spread, len(rate))), n, found, draws); held += [low <= true <= high, least <= typical <= most, least <= average <= most]; above += [typical > most, average > most]
            held, above = 100 * held / tries, 100 * above / tries; print(f'  {where:10} counts differ by {spread}, shares by {unlike}: the range of the share was right in {held[0]:.0f} of 100 tries, that of the people per million in {held[1]:.0f} for a typical place and in {held[2]:.0f} for the whole region (the right answer was above it in {above[0]:.0f} and in {above[1]:.0f})')


if __name__ == '__main__':
    C, every = counts(), groups(); G = every[every.used == 'yes']; result = {}
    print('People with CMT in 100,000, the share of them with an NEFL change, and people with CMT2E in a million')
    for where in (EUROPE, ASIA):
        rate, some = C[C.region == where].rate, G[G.region == where]; part, people = result[where] = estimate(rate, some.n, some.k)
        print(f'  {where:10} {rate.median():.2f} ({rate.min():.1f} to {rate.max():.1f}, {len(rate)} counts)   {some.k.sum():.0f} of {some.n.sum():,.0f} = {100 * part[0]:.2f}% ({100 * part[1]:.2f} to {100 * part[2]:.2f}, {len(some)} groups)   {people[0]:.2f} ({people[1]:.2f} to {people[2]:.2f})')
        model = by_a_model(some.n, some.k); print('             the share by a model in which it differs from group to group: {:.2f}% ({:.2f} to {:.2f}); the groups then differ by {:.1f}, and the logarithms of the counts by {:.1f}'.format(*(100 * v for v in model[:3]), model[3], np.log(rate).std()))
    print('\nHow many people that would be. For places outside East Asia with the numbers of Europe, and for the world with both')
    both = {p: np.array(result[ASIA if places.region[p] == ASIA else EUROPE][1]) * lives[p] / 1e6 for p in ('United States', 'European Union', 'Germany', 'Netherlands', 'Japan', 'South Korea', 'Taiwan', 'China')}
    asia = lives[places.region == ASIA].sum(); both['World'] = (np.array(result[ASIA][1]) * asia + np.array(result[EUROPE][1]) * (lives['World'] - asia)) / 1e6
    for place, some in both.items(): print(f'  {place:16}', '{:,.0f} ({:,.0f} to {:,.0f})'.format(*some))
    print('\nWith the numbers of one country, people in a million')
    alone = pd.concat([C.groupby('country').rate.median(), G.groupby('country')[['k', 'n']].sum()], axis=1).dropna().query('n >= 300')
    print('  ' + ', '.join(f'{c} {v:.1f}' for c, v in (10 * alone.rate * alone.k / alone.n).sort_values(ascending=False).items()))
    for where in (EUROPE, ASIA):
        c, g, other = C[C.region == where], G[G.region == where], every[(every.region == where) & (every.used == 'no')]; middle, part = c.rate.median(), g.k.sum() / g.n.sum(); print(f'\n{where}, with one choice made differently')
        million = lambda some, of_all=1: 10 * middle * some.k.sum() / some.n.sum() * of_all; without = {i: million(g.drop(index=i)) for i in g.index}; ways = [('without one group, the lowest', min(without.values())), ('without one group, the highest', max(without.values()))]
        if where == EUROPE:
            italy, choice = g.drop(index='37170966-C1'), lambda words: other[other.counts_if.str.contains(words)]
            ways += [('people sent for a test count too', million(pd.concat([g, choice('sent for a test')]))), ('three Italian centres for the register', million(pd.concat([italy, choice('Italian')]))), ('only groups without the commoner causes', million(choice('commoner causes'), .5)), ('every group weighs the same', 10 * middle * (g.k / g.n).mean()),
                     ('the average of the counts', 10 * part * c.rate.mean()), ('one count for each country', 10 * part * c.groupby('country').rate.median().median()), ('only counts published since 2010', 10 * part * c.rate[c.year >= 2010].median()), ('the lowest count of CMT', 10 * part * c.rate.min()), ('the highest count of CMT', 10 * part * c.rate.max())]
        else: big = other.loc['PMC9312503-C1']; ways += [('the largest Japanese group counts too', 10 * middle * (g.k.sum() + big.k) / (g.n.sum() + with_the_duplication(big, g.loc['21326314-C1'])))]
        for words, v in ways: print(f'  {words:44}{v:.2f}')
    part, often, most, by, known, read, ill = too_common(max(r[1][2] for r in result.values()))
    print(f'\nOne gene change: no more than {100 * part:.0f}% of CMT2E, so no more often than {often:.1e}, which is up to {most} of the {read:,} copies that gnomAD read')
    print(f'  Of {len(by)} changes that people with signs carry in one copy, {by.eq(0).sum()} have no confirmed copy there. Seen more often than fits, and how many of 100 carriers could still become ill:', ', '.join(f'{c} {n:.0f} ({100 * ill[c]:.1f})' for c, n in by[by > most].sort_values(ascending=False).items()))
    print(f'  Copies in gnomAD of the {len(known)} changes that ClinVar lists as disease-causing: {known.sum():.0f}')
    if '--try-ranges' in sys.argv:
        print('\nHow often the ranges hold the right answer, in made-up data'); try_ranges(C, G)
