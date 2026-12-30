"""What the answers to the bigger questions have in common. Each answer has a script of its own, answer_*.py, and make_answers.py writes their pages.

* Each person counts once. What is known of the same person at another age stands apart, because it answers another question.
* People are compared two by two: in how many of 100 pairs has the one with more of one thing also more of the other? Relatives resemble each other, and some families
  are large. So people are only compared with people from other families, and every two families weigh the same.
* The 95% range of such a number comes from ranged(). For what has no formula, such as a slope or the gap between two tests, it comes from drawing whole families again
  and again, with replacement (the cluster bootstrap). With few families that range is too narrow, so it is widened (the expanded percentile interval, Hesterberg 2015).
* Every number is worked out from data/ with a fixed seed, so a second run gives the same ones.
* The words on a page are written by hand. holds() stops the build when new data no longer bear them out.
* The questions were chosen after the data had been read. The answers are leads for a study to test, and the pages say so.
"""
import collections, functools, itertools, math, random
from statistics import NormalDist
from make_summaries import MADE as MADE_BY

DRAWS, SEED = 2000, 2026
Z = NormalDist().inv_cdf(.975)
LEAST = 4   # so many families have to stand on each side of a comparison, and twice as many in all
ORANGE = '#c2410c'
SCANNED = '[Doherty 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC10963306/)'   # MRI of the leg muscles one year apart, in three other types of CMT
NEWCOMBE = '[Newcombe 2006](https://pubmed.ncbi.nlm.nih.gov/16217835/)'         # the range of a share of pairs, method 5


def made(script): return MADE_BY.replace('make_summaries.py', script)


def holds(page, claims):
    """Stop when the words of a page say more than the numbers do."""
    broken = [words for words, true in claims.items() if not true]
    if broken: raise SystemExit(f'{page}: the numbers no longer bear out these words, so write them again: ' + '; '.join(broken))


# ---------------------------------------------------------------- comparing people two by two
Pair = collections.namedtuple('Pair', 'a b weight says')   # a has more than b of what they are compared by. says: 1 when a also has more of the result, 0 when less, a half when both are alike
Range = collections.namedtuple('Range', 'e low high same sides families')   # of 100 pairs. low and high are None when too few families can be compared


def homes_of(rows):
    """The people of each family."""
    homes = collections.defaultdict(list)
    for r in rows: homes[r.family].append(r)
    return list(homes.values())


def pairs_of(rows, worse=1, alike=None, kin=False, each=False):
    """Every two people who can be compared, by .years (or whatever stands there), and by their .value. worse = -1 turns a result round for which less is worse. alike() can leave pairs out.
    People from different families, and every two families weigh the same, whether they hold two people or twenty. With each, every two people weigh the same, and with kin too, and there
    relatives are compared as well."""
    out = []
    for both in [itertools.combinations(rows, 2)] if kin else [itertools.product(*two) for two in itertools.combinations(homes_of(rows), 2)]:
        some = [(a, b) for a, b in both if not alike or alike(a, b)]
        for a, b in some:
            if a.years < b.years: a, b = b, a
            if a.years != b.years: gap = (a.value - b.value) * worse; out.append(Pair(a, b, 1 if kin or each else 1 / len(some), float(gap > 0) if gap else .5))
    return out


def of_100(pairs): return 100 * sum(p.weight * p.says for p in pairs) / sum(p.weight for p in pairs)


def ranged(pairs, kin=False):
    """In how many of 100 pairs the one with more of one thing has more of the other, with the 95% range.

    The people of one family may be as alike as copies, so the range counts families in place of people (with kin, where relatives are compared as well, it counts people). For a
    true share t of the pairs the spread of the number is taken to be V(t) = t (1 - t) (A + B ((1 - t) / (2 - t) + t / (1 + t))). A is what separate pairs would give, and B is added because each
    family takes part in many pairs. When one group is set against another this is the formula of Hanley and McNeil (1982), and the range holds every t from which the number
    seen is no more than 1.96 spreads away: Newcombe 2006, method 5. Where the families differ more than V says, it is raised to what they show."""
    all_ = sum(p.weight for p in pairs)
    if not all_: return Range(None, None, None, None, (0, 0), 0)
    e = sum(p.weight * p.says for p in pairs) / all_; own, two, moves = (collections.Counter() for _ in range(3)); unit = lambda r: r.person if kin else r.family
    for a, b, weight, says in pairs:
        w = weight / all_; own[a] += w; own[b] -= w; two[frozenset((unit(a), unit(b)))] += w
        for family in {a.family, b.family}: moves[family] += w * (says - e)
    sides = [collections.Counter(), collections.Counter()]   # who has more, and who has less, on the whole
    for r, w in own.items():
        if abs(w) > 1e-12: sides[w < 0][unit(r)] += abs(w)
    many = tuple(len({r.family for r, w in own.items() if (w > 1e-12, w < -1e-12)[side]}) for side in (0, 1)); k = len(moves); same = 100 * sum(p.weight for p in pairs if p.says == .5) / all_
    if min(many) < LEAST or k < 2 * LEAST: return Range(100 * e, None, None, same, many, k)
    A = sum(w * w for w in two.values()); B = max(0, sum(w * w for side in sides for w in side.values()) / 2 - A); V = lambda t: t * (1 - t) * (A + B * ((1 - t) / (2 - t) + t / (1 + t)))
    raised = max(1, k / (k - 1) * sum(move * move for move in moves.values()) / V(e)) if V(e) > 1e-15 else 1
    def lowest(e):   # the smallest t that is not too far below the number seen
        low, high = 0, e
        for _ in range(60):
            t = (low + high) / 2
            if t + Z * math.sqrt(raised * V(t)) < e: low = t
            else: high = t
        return high
    return Range(100 * e, 100 * lowest(e), 100 * (1 - lowest(1 - e)), same, many, k)


# ---------------------------------------------------------------- drawing whole families again
@functools.cache
def drawn(n, draws=DRAWS):
    """The families of each bootstrap sample: how many times each of the n was drawn."""
    rng, out = random.Random(SEED), []
    for _ in range(draws):
        weight = [0] * n
        for _ in range(n): weight[rng.randrange(n)] += 1
        out.append(weight)
    return out


def of_draws(pairs, families):
    """In how many of 100 pairs, once more for each sample of families: None for a sample without a pair."""
    place, two = {f: i for i, f in enumerate(families)}, collections.defaultdict(lambda: [0, 0]); out = []
    for a, b, weight, says in pairs: both = two[tuple(sorted((place[a.family], place[b.family])))]; both[0] += weight * says; both[1] += weight
    for times in drawn(len(families)):
        more = all_ = 0
        for (i, j), (x, y) in two.items(): w = times[i] * times[j] if i != j else times[i]; more += w * x; all_ += w * y
        out.append(100 * more / all_ if all_ else None)
    return out


def student(v):
    """The 97.5% point of Student's t with v degrees of freedom, from its usual expansion in 1 / v."""
    z = Z
    return z + (z ** 3 + z) / (4 * v) + (5 * z ** 5 + 16 * z ** 3 + 3 * z) / (96 * v ** 2) + (3 * z ** 7 + 19 * z ** 5 + 17 * z ** 3 - 15 * z) / (384 * v ** 3)


@functools.cache
def tail(n):
    """The share of samples to leave out on each side for a 95% range from n families: 2.5% if they were many, less if they are few, by as much as Student's t is
    wider than the normal curve (Hesterberg, Am Stat 2015;69:371-386, doi 10.1080/00031305.2015.1089789)."""
    return NormalDist().cdf(-student(n - 1) * math.sqrt(n / (n - 1)))


def middle_95(values, n):
    """The 95% range from what the samples of n families gave."""
    values = sorted(v for v in values if v is not None); cut = tail(n) * len(values); return values[int(cut)], values[-1 - int(cut)]
