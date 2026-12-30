"""What the answers to the bigger questions have in common. Each answer has a script of its own, answer_*.py, and make_answers.py writes their pages.

* Each person counts once. What is known of the same person at another age stands apart, because it answers another question.
* Relatives resemble each other, and some families are large. So the 95% range comes from drawing whole families again and again, with replacement (the
  cluster bootstrap). With few families such a range is too narrow, so it is widened (the expanded percentile interval, Hesterberg 2015).
* Every number is worked out from data/ with a fixed seed, so a second run gives the same ones.
* The words on a page are written by hand. holds() stops the build when new data no longer bear them out.
* The questions were chosen after the data had been read. The answers are leads for a study to test, and the pages say so.
"""
import functools, math, random
from statistics import NormalDist
from make_summaries import MADE as MADE_BY

DRAWS, SEED = 2000, 2026
ORANGE = '#c2410c'
SCANNED = '[Doherty 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC10963306/)'   # MRI of the leg muscles one year apart, in three other types of CMT


def made(script): return MADE_BY.replace('make_summaries.py', script)


def holds(page, claims):
    """Stop when the words of a page say more than the numbers do."""
    broken = [words for words, true in claims.items() if not true]
    if broken: raise SystemExit(f'{page}: the numbers no longer bear out these words, so write them again: ' + '; '.join(broken))


@functools.cache
def drawn(n, draws=DRAWS):
    """The families of each bootstrap sample: how many times each of the n was drawn."""
    rng, out = random.Random(SEED), []
    for _ in range(draws):
        weight = [0] * n
        for _ in range(n): weight[rng.randrange(n)] += 1
        out.append(weight)
    return out


def student(v):
    """The 97.5% point of Student's t with v degrees of freedom, from its usual expansion in 1 / v."""
    z = NormalDist().inv_cdf(.975)
    return z + (z ** 3 + z) / (4 * v) + (5 * z ** 5 + 16 * z ** 3 + 3 * z) / (96 * v ** 2) + (3 * z ** 7 + 19 * z ** 5 + 17 * z ** 3 - 15 * z) / (384 * v ** 3)


@functools.cache
def tail(n):
    """The share of samples to leave out on each side for a 95% range from n families: 2.5% if they were many, less if they are few, by as much as Student's t is
    wider than the normal curve (Hesterberg, Am Stat 2015;69:371-386, doi 10.1080/00031305.2015.1089789)."""
    return NormalDist().cdf(-student(n - 1) * math.sqrt(n / (n - 1)))


def middle_95(values, n):
    """The 95% range from what the samples of n families gave."""
    values = sorted(v for v in values if v is not None); cut = tail(n) * len(values); return values[int(cut)], values[-1 - int(cut)]
