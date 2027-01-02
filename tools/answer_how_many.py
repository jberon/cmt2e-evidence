"""How many people may have CMT2E? HOW_MANY.md and its chart, by way of make_answers.py.

No count of them for a whole country was found. Two things have been counted: how many people in a place have CMT of any type (data/cmt_counts.csv), and how many of those who were tested
have an NEFL change (data/cohorts.csv). One times the other is an estimate. It is worked out apart for Europe and for East Asia, because there both were counted. Which groups of patients
count stands in tools/maps/nefl_share.csv, with the reason for every one that does not.
"""
import collections, functools, math, random, re, statistics
from answer_walking import needed, soon
from answering import ORANGE, SEED, holds, made, student
from common import GNOMAD, GNOMAD_READ, data, link, number, plain, read, short, star
from make_figures import BLUE, Drawing, cells, interval, ruled_out
from make_summaries import PAGE, WARNING, copies, listed, people_here, read_there, table, word

MADE = made('answer_how_many.py')
EUROPE, ASIA, WORLD, DRAWS = 'Europe', 'East Asia', 'World', 200000
RECENT = 2010   # counts published in this year or later
ENOUGH = 300   # tested people or families, before one country gets an estimate of its own
POOLED = ('36631678', 17.69, 21)   # Ma 2023, a published overview: people with CMT and related neuropathies per 100,000, from 21 studies of all ages
SUSPECTED, UNSOLVED, CENTRES, PUT_BACK = ('if people sent for a test count too', 'if groups without the commoner causes count', 'if three Italian centres count instead of the register', 'if the commonest cause is put back')
REGISTER, SPLIT = '37170966-C1', '21326314-C1'   # the Italian register, and a Japanese group that says how many of its people have the commonest cause
TRIED = {EUROPE: (22, (1515, 805, 589, 438, 256, 81, 67)), ASIA: (2, (1143, 508, 435, 354, 82))}   # how many counts, and the sizes of the groups, when the ranges were last tried on made-up data (examples/how-many.py --try-ranges)
SURE = {'PMC2266590': 9}   # of the 17 people in this paper from Slovenia, only the family of nine is known to live there (Georgiou 2002)
Group = collections.namedtuple('Group', 'id row country region k n')


# ---------------------------------------------------------------- what was counted
@functools.cache
def places(): return {r['place']: (r['region'], int(r['people'])) for r in read('tools', 'maps', 'populations.csv')}


def union(): return {r['place'] for r in read('tools', 'maps', 'populations.csv') if r['in_eu'] == 'yes'}
def region(country): return places().get(country, ('elsewhere',))[0]
def home(row): return re.sub(r' \(.*\)', '', row['country'])   # without the part of the country that some rows name


@functools.cache
def cmt(where):
    """The counts of people with CMT of any type in one region, the lowest first."""
    return sorted((r for r in data('cmt_counts') if r['used'] == 'yes' and r['region'] == where), key=lambda r: float(r['per_100000']))


def rates(where): return [float(r['per_100000']) for r in cmt(where)]


@functools.cache
def cohorts(): return {c['cohort_id']: c for c in data('cohorts')}


def group(i): c = cohorts()[i]; return Group(i, c, home(c), region(home(c)), int(c['n_nefl']), int(c['n_tested']))


@functools.cache
def rule():
    """Whether each group of people with CMT from the two regions counts, and why not. The rule: a doctor had found CMT in them, of any type and at any age; they come from one country;
    the commonest cause is still in the count; it is not known that most of those without another known cause were never tested for NEFL; and of groups that may hold the same people only the
    largest counts."""
    rows, broken = {r['cohort_id']: r for r in read('tools', 'maps', 'nefl_share.csv')}, []; used = [i for i, r in rows.items() if r['used'] == 'yes']
    for i, c in cohorts().items():
        if i not in rows and c['condition'].startswith('CMT') and any(region(p) in (EUROPE, ASIA) for p in home(c).split('; ')): broken.append(f'{i} has no row')
    for i in used:
        c = cohorts()[i]
        if not (c['condition'] == 'CMT and related neuropathies' and region(home(c)) in (EUROPE, ASIA) and c['age_group'] != 'children' and ruled_out(c) == 'nothing' and None not in (number(c['n_tested']), number(c['n_nefl']))): broken.append(f'{i} counts, against the rule')
        if any(cohorts()[j]['source_id'] in {c['source_id'], *c['overlaps_with'].split('; ')} for j in used if j != i): broken.append(f'{i} may hold the same people as another group that counts')
    if broken: raise SystemExit('tools/maps/nefl_share.csv: ' + '; '.join(broken))
    return rows


def groups_where(test): return sorted((group(i) for i, r in rule().items() if test(r)), key=lambda g: -g.n)


@functools.cache
def groups(): return groups_where(lambda r: r['used'] == 'yes')


def tested(where): return [g for g in groups() if g.region == where]
def others(choice): return groups_where(lambda r: r['counts_if'] == choice)
def share(some): return sum(g.k for g in some) / sum(g.n for g in some)
def of(some): return f'{sum(g.k for g in some)} of {sum(g.n for g in some):,}'


# ---------------------------------------------------------------- one times the other, per million inhabitants
def per_million(rate, part): return 10 * rate * part


@functools.cache
def shares(where):
    """The share of those tested who have an NEFL change, the ends of its 95% range, and how uncertain it is (the standard error of its logarithm). Places differ by more than chance, so
    that comes from how far each group is from the share of all of them (the ratio estimate for clusters, Cochran 1977, section 6.13), and it is never less than chance alone would make it.
    The range is on a log scale, because a share cannot fall below nothing, and with Student's t, because the groups are few. Drawing whole groups again would not do: in most groups in
    Europe nobody has a change, so its range would start at nothing."""
    g = tested(where); p, n, G = share(g), sum(x.n for x in g), len(g); error = math.sqrt(max(G / (G - 1) * sum((x.k - p * x.n) ** 2 for x in g) / n ** 2, p * (1 - p) / n)) / p; wide = math.exp(student(G - 1) * error)
    return p, p / wide, p * wide, error


@functools.cache
def levels(where):
    """How common CMT of any type may be in the whole region: many samples of the counts, drawn with replacement, by turns with the middle count and with the average of the sample."""
    rng, C = random.Random(SEED), rates(where); return [(statistics.fmean if i % 2 else statistics.median)(rng.choices(C, k=len(C))) for i in range(DRAWS)]


@functools.cache
def estimate(where):
    """People with CMT2E per million, with a 95% range. The number takes the middle count of CMT, which one very high or low count cannot move. That is the count of a typical place. The people
    of a whole region need the average, and a few places with far more people pull that up. Nobody knows which of the two is closer to the truth, so the range is drawn half with one and half
    with the other, each times a share drawn from its own range. Where CMT was counted in only a few places, the range goes from the lowest count with the low end of the share to the highest
    count with the high end."""
    C, (part, low, high, error) = rates(where), shares(where); middle = per_million(statistics.median(C), part)
    if len(C) < 5: return middle, per_million(C[0], low), per_million(C[-1], high)
    rng, v = random.Random(SEED), len(tested(where)) - 1; t = lambda: rng.gauss(0, 1) / math.sqrt(rng.gammavariate(v / 2, 2 / v)); drawn = sorted(per_million(m, part * math.exp(error * t())) for m in levels(where))
    return middle, drawn[int(.025 * DRAWS)], drawn[-1 - int(.025 * DRAWS)]


@functools.cache
def by_a_model(where):
    """The share worked out another way: the true share differs from group to group (a beta-binomial model, each mean and each amount of difference of a grid tried). Returns the
    most likely mean, and the lowest and the highest that still fit."""
    g, fits = tested(where), []; grid = [(1e-3 * 30 ** (i / 119), unlike) for i in range(120) for unlike in [.01] + [.05 + j * .05 for j in range(60)]]
    for mean, unlike in grid:
        size = (1 - mean) / mean / unlike ** 2 - 1; a, b = mean * size, (1 - mean) * size
        if min(a, b) > 0: fits.append((sum(math.lgamma(x.k + a) + math.lgamma(x.n - x.k + b) - math.lgamma(x.n + size) for x in g) + len(g) * (math.lgamma(size) - math.lgamma(a) - math.lgamma(b)), mean))
    best = max(fits); near = [m for f, m in fits if f > best[0] - statistics.NormalDist().inv_cdf(.975) ** 2 / 2]; return best[1], min(near), max(near)


def there(where): return sum(n for r, n in places().values() if r == where)


def expected(place):
    """How many people that would be, with the range. Outside the two regions with the numbers of Europe, because nothing better is known. The world is both kinds of places added up."""
    if place == WORLD: asia, everyone = there(ASIA), places()[WORLD][1]; return [(asia * a + (everyone - asia) * e) / 1e6 for a, e in zip(estimate(ASIA), estimate(EUROPE))]
    return [places()[place][1] / 1e6 * v for v in estimate(region(place) if region(place) in (EUROPE, ASIA) else EUROPE)]


@functools.cache
def alone():
    """The countries where both were counted, and enough people were tested, each with its own numbers: people per million, the counts and the groups."""
    out = []
    for country in places():
        C, G = [float(r['per_100000']) for r in data('cmt_counts') if r['used'] == 'yes' and r['country'] == country], [g for g in groups() if g.country == country]
        if C and sum(g.n for g in G) >= ENOUGH: out.append((per_million(statistics.median(C), share(G)), country, sorted(C), G))
    return sorted(out, key=lambda x: -x[0])


def own_numbers(country): return next(v for v, c, *_ in alone() if c == country) * places()[country][1] / 1e6   # people with CMT2E by the counts of that country alone


def put_back(g):
    """The group with the people who have the PMP22 duplication, which was ruled out first in the demyelinating forms: as many for each of the others as in another Japanese group, which counted them."""
    slow = int(re.search(r'(\d+) of the [\d,]+ had a demyelinating form', g.row['notes'])[1]); double, everyone = map(int, re.search(r'(\d+) of the (\d+) had the PMP22 duplication', cohorts()[SPLIT]['notes']).groups())
    return g._replace(n=g.n + round(slow * double / (everyone - double)))


@functools.cache
def other_ways():
    """What each region gives when one choice is made differently: {(region, choice): (people per million, what it was worked out from)}."""
    out = {}
    for where in (EUROPE, ASIA):
        C, G = rates(where), tested(where); part, middle = share(G), statistics.median(C); of_these = lambda some: (per_million(middle, share(some)), some)
        out[where, 'as above'] = of_these(G); without = sorted((*of_these([h for h in G if h is not g]), g) for g in G); out[where, 'without the highest'], out[where, 'without the lowest'] = without[0], without[-1]
        if where == ASIA: out[where, 'put back'] = of_these([*G, *map(put_back, others(PUT_BACK))]); continue
        out[where, 'sent'] = of_these([*G, *others(SUSPECTED)]); out[where, 'centres'] = of_these([g for g in G if g.id != REGISTER] + others(CENTRES)); out[where, 'unsolved'] = per_million(middle, share(others(UNSOLVED)) / 2), others(UNSOLVED)
        out[where, 'equal'] = per_million(middle, statistics.mean(g.k / g.n for g in G)), G; out[where, 'model'] = per_million(middle, by_a_model(where)[0]), G
        recent, by_country = [float(r['per_100000']) for r in cmt(where) if int(r['year']) >= RECENT], [statistics.median(float(r['per_100000']) for r in rows) for rows in cells(cmt(where), 'country').values()]
        for name, some, rate in (('average', C, statistics.mean(C)), ('countries', by_country, statistics.median(by_country)), ('recent', recent, statistics.median(recent)), ('pooled', [POOLED[1]], POOLED[1]), ('lowest', C[:1], C[0]), ('highest', C[-1:], C[-1])): out[where, name] = per_million(rate, part), some
    return out


# ---------------------------------------------------------------- what has been found
@functools.cache
def found():
    """For each country, how many people with CMT2E the papers name for certain: those described one by one, without anyone who may be a repeat, or those that one paper counted in a group,
    or those in the abstract of a paper that could not be used, whichever is most. With the paper that has most of them."""
    out, by_country = {}, collections.defaultdict(list)
    for p in people_here():
        if p['affected'] == 'yes' and p['possible_repeat'] == 'no': by_country[home(p)].append(p['source_id'])
    for country, papers in by_country.items(): out[country] = len(papers), 'one by one', collections.Counter(papers).most_common(1)[0][0]
    for c in data('cohorts'):
        n = max([int(number(c['n_nefl']) or 0)] + [int(x) for x in re.findall(r'(\d+) patients(?: in the \w+ families| with an NEFL change)|One family with (\d+) patients', c['notes']) for x in x if x])
        if n > out.get(home(c), (0,))[0]: out[home(c)] = n, 'in a group', c['source_id']
    for r in read('screening', 'not-included.csv'):
        said, country = re.match(r'(\d+) (?:people|children)', r['nefl_people']), r['centre'].rsplit(', ', 1)[-1]; n = SURE.get(r['id'], int(said[1]) if said else 0)
        if n > out.get(country, (0,))[0]: out[country] = n, 'in an abstract', r['id']
    return {k: v for k, v in sorted(out.items(), key=lambda x: -x[1][0] / places().get(x[0], (0, 1e12))[1]) if k in places()}


def reviewed(): return sum(people_in(r) for r in data('published_counts'))   # people whom the review of 2017 counted
def people_in(r): return sum(int(number(r[c]) or 0) for c in ('people_in_families', 'people_without_affected_relatives'))   # three changes are named there without a count


def at_least(place):
    """The fewest people who must have been found there. For the world the review of 2017 may have more than the countries together."""
    if place == WORLD: return max(reviewed(), sum(n for n, *_ in found().values()))
    return sum(n for k, (n, *_) in found().items() if k in union()) if place == 'European Union' else found().get(place, (0,))[0]


def clearly_found(enough=10, large=5e6):
    """The countries with ten people or more. The chart leaves out those with fewer than five million inhabitants: there one family makes many people in a million."""
    some = {k: v for k, v in found().items() if v[0] >= enough}; return {k: v for k, v in some.items() if places()[k][1] >= large}, {k: v for k, v in some.items() if places()[k][1] < large}


Carried = collections.namedtuple('Carried', 'families people reviewed_families reviewed_people countries')


@functools.cache
def carried():
    """By gene change: the families here, the people with signs here, the same two in the review of 2017, and the countries of the families here. The commonest change here first."""
    out, there = collections.defaultdict(lambda: [set(), 0, set()]), {r['protein_short']: r for r in data('published_counts')}
    for p in people_here():
        if p['protein_change'] == 'NR': continue
        s = out[p['protein_change']]; s[0].add(p['family_key']); s[1] += p['affected'] == 'yes'; s[2].add(home(p))
    rows = {c: Carried(len(out[c][0]) if c in out else 0, out[c][1] if c in out else 0, int(number(there[c]['families']) or 0) if c in there else 0, people_in(there[c]) if c in there else 0, sorted(out[c][2]) if c in out else []) for c in {*out, *there}}
    return dict(sorted(rows.items(), key=lambda x: (-x[1].families, -x[1].reviewed_families, x[0])))


@functools.cache
def in_all(): return Carried(*(sum(x[i] for x in carried().values()) for i in range(4)), None)


def parts(change):
    """The part of all CMT2E that one change makes up: the lowest and the highest of four, by families and by people, here and in the review."""
    some = [carried()[change][i] / in_all()[i] for i in range(4)]; return min(some), max(some)


def split():
    """The changes that can be split off: in three families or more, here or in the review, and not from one country alone. And the ones left out for that."""
    often = [c for c, x in carried().items() if max(x.families, x.reviewed_families) >= 3]; one = [c for c in often if len(carried()[c].countries) < 2 and not carried()[c].reviewed_families]
    return [c for c in often if c not in one], one


@functools.cache
def settled():
    """The changes of one building block that ClinVar lists as disease-causing or likely so and that people with signs here carry in one copy, with how many people do and how many copies gnomAD has."""
    V = {v['variant_id']: v for v in data('variants')}; out = collections.defaultdict(lambda: [0, 0])
    for p in people_here():
        v = V.get(p['variant_id'])
        if v and p['affected'] == 'yes' and p['zygosity'] != 'homozygous' and v['consequence'] == 'missense' and v['clinvar_class'].startswith(('Pathogenic', 'Likely pathogenic')): out[v['protein_short']][0] += 1; out[v['protein_short']][1] = copies(v)
    return dict(out)


def poisson(n, mean): return sum(math.exp(i * math.log(mean) - mean - math.lgamma(i + 1)) for i in range(n + 1))   # how likely n or fewer are, where so many are expected


def poisson_most(mean, sure=.95):
    """The most that chance alone would bring, with this certainty, where so many are expected."""
    n = 0
    while poisson(n, mean) < sure: n += 1
    return n


def poisson_least(n, sure=.95):
    """The fewest that can be expected, with this certainty, where n were seen."""
    low, high = 1e-9, float(n)
    for _ in range(60): middle = (low + high) / 2; low, high = (middle, high) if poisson(n - 1, middle) > sure else (low, middle)
    return low


Often = collections.namedtuple('Often', 'most part top limit alleles seen')


@functools.cache
def too_often(top=None):
    """How often a change can be seen in gnomAD and still be what makes most of its carriers ill (Whiffin 2017): the highest number of people with CMT2E that fits, the largest part of
    them that one change may have, and half of the carriers ill. Each of the three is set so that a change is not called too common too soon. Returns the most copies, that largest
    part, that highest number per million, how often the change can be, how many copies gnomAD read, and the changes that people with signs here carry in one copy: people, families, copies
    in gnomAD, the row in variants.csv, and the largest part of the carriers who can become ill."""
    alleles, everyone = read_there(), in_all()
    part = max(interval(x[i], everyone[i])[1] for x in carried().values() for i in (0, 2)); top = top or max(estimate(w)[2] for w in (EUROPE, ASIA)); limit = top / 1e6 / 2 * part / .5
    V, seen = {v['variant_id']: v for v in data('variants')}, collections.defaultdict(lambda: [0, set(), 0, '', 1])
    for p in people_here():
        v = V.get(p['variant_id'])
        if v is None or p['affected'] != 'yes' or p['zygosity'] == 'homozygous' or v['consequence'] not in ('missense', 'in-frame deletion'): continue
        s = seen[v['protein_short']]; s[0] += 1; s[1].add(p['family_key']); s[2], s[3] = copies(v), v
        if s[2]: s[4] = min(1, top / 1e6 * part / (2 * poisson_least(s[2]) / alleles))
    return Often(poisson_most(limit * alleles), part, top, limit, alleles, dict(seen))


def dutch():
    """Of the people found in the Netherlands, how many have T88P, how many of those an illness that began as spastic paraplegia, and in how many of these no neuropathy was found."""
    some = [p for p in people_here() if p['country'] == 'Netherlands' and p['affected'] == 'yes' and p['possible_repeat'] == 'no' and p['protein_change'] == 'T88P']; return len(some), sum('spastic paraplegia' in p['onset_is_of'] for p in some), sum(p['onset_is_of'] == 'spastic paraplegia' for p in some)


# ---------------------------------------------------------------- the chart for GitHub; the web page draws its own
def ranged(some): return f'{some[0]:.1f} ({some[1]:.1f} to {some[2]:.1f})'


def beside(known, small):
    """What stands under the chart, on GitHub and on the web page."""
    return [f'Of the {known["Netherlands"][0]} people in the Netherlands, {dutch()[0]} have T88P, which shows itself mainly in another way, as spastic paraplegia.',
            *(f'{c} is not drawn: it has {places()[c][1] / 1e6:.0f} million inhabitants, and {n} people are known there, which is {1e6 * n / places()[c][1]:.0f} in a million.' for c, (n, *_) in small.items())]


def how_many_chart(page=False):
    """People with CMT2E in a million: worked out for two regions, worked out for single countries, and those already found."""
    known, small = clearly_found(); W, left, right, high = 1000, 250, 150, 26; blocks = [('Worked out from the two counts, with a range', [(w, estimate(w)) for w in (EUROPE, ASIA)]), (f'The same with one country’s own counts, where at least {ENOUGH} were tested', [(c, (v,)) for v, c, *_ in alone()]),
              ('Already found, so at least this many (ten people or more, in countries with over five million inhabitants)', [(c, (1e6 * n / places()[c][1], n)) for c, (n, *_) in known.items()])]
    wide = math.ceil(max(max(some[:1] if len(some) == 2 else some) for _, rows in blocks for _, some in rows)); top = 62; end = top + sum(42 + high * len(rows) for _, rows in blocks)
    d = Drawing(W, end + 46 + 20 * len(beside(known, small)), 'How many people may have CMT2E?', 'People with CMT2E in every million inhabitants: worked out for Europe and East Asia, worked out for single countries, and already found.', page)
    X = lambda v: left + v / wide * (W - left - right)
    d.text(0, 38, 'People with CMT2E in every million inhabitants. No count of them was found for any country.')
    steps = [i / 2 for i in range(2 * wide + 1)]
    for v in steps: d.text(X(v), end + 20, plain(v, 1), None, 'middle')
    d.text(X(1), end + 38, 'one person in a million', 'ink', 'middle')
    y = top
    for title, rows in blocks:
        d.text(0, y + 26, title, 'ink', style='font-weight:650'); y += 42
        for v in steps: d.line(X(v), y - 4, X(v), y + high * len(rows), 'limit' if v == 1 else 'rule')
        for name, some in rows:
            middle = y + high / 2; d.text(left - 14, middle + 4.5, name, 'ink', 'end')
            if len(some) == 3:
                d.add('line', x1=X(some[1]), y1=middle, x2=X(some[2]), y2=middle, stroke=BLUE, stroke_width=3, opacity=.4, stroke_linecap='round'); d.dot(X(some[0]), middle, 7, BLUE); d.text(W, middle + 4.5, ranged(some), 'ink', 'end')
            elif len(some) == 1: d.dot(X(some[0]), middle, 5, '#fff', style=f'stroke:{BLUE};stroke-width:2'); d.text(W, middle + 4.5, f'{some[0]:.1f}', None, 'end')
            else: d.add('rect', x=left, y=middle - 6, width=X(some[0]) - left, height=12, fill=ORANGE, opacity=.85); d.text(W, middle + 4.5, f'{some[0]:.1f} ({some[1]} people)', None, 'end')
            y += high
    for i, words in enumerate(beside(known, small)): d.text(0, end + 62 + 20 * i, words)
    return d.svg()


def for_page():
    """What the chart and the calculator on the web page need. For the world, the numbers of the two regions are weighted by how many people live in East Asia and elsewhere."""
    regions = {w: {'rate': [round(v, 4) for v in estimate(w)], 'cmt': rates(w), 'middle': statistics.median(rates(w)), 'share': [round(100 * v, 4) for v in shares(w)[:3]], 'tested': sum(g.n for g in tested(w)), 'found': sum(g.k for g in tested(w))} for w in (EUROPE, ASIA)}
    millions = places()[WORLD][1] / 1e6; middle = sum(statistics.median(rates(w)) * n for w, n in ((ASIA, there(ASIA)), (EUROPE, places()[WORLD][1] - there(ASIA)))) / places()[WORLD][1]
    rate = [v / millions for v in expected(WORLD)]; regions[WORLD] = {'rate': [round(v, 4) for v in rate], 'middle': round(middle, 2), 'share': [round(10 * rate[0] / middle, 4)]}
    return {'regions': regions, 'alone': [[c, round(v, 2), C, sum(g.k for g in G), sum(g.n for g in G)] for v, c, C, G in alone()], 'found': [[c, n, how, source] for c, (n, how, source) in clearly_found()[0].items()],
            'places': [[k, WORLD if k == WORLD else r if r in (EUROPE, ASIA) else '', n, at_least(k)] for k, (r, n) in places().items()], 'changes': [[c, *(round(100 * x, 1) for x in parts(c))] for c in split()[0]], 'beside': beside(*clearly_found())}


# ---------------------------------------------------------------- the page
def about(n):
    """A number of people, to two digits."""
    return f'{n:.0f}' if n < 10 else f'{float(f"{n:.2g}"):,.0f}'


def roughly(n): return f'{float(f"{n:.1g}"):,.0f}'
def many_people(some): return f'{about(some[0])} ({about(some[1])} to {about(some[2])})'
def percent(x, places=2): return f'{100 * x:.{places}f}%'
def tenfold(x): m, e = f'{x:.1e}'.split('e'); return f"{m} × 10{str(int(e)).translate(str.maketrans('-0123456789', '⁻⁰¹²³⁴⁵⁶⁷⁸⁹'))}"


SHOWN = ('United States', 'European Union', 'United Kingdom', 'Germany', 'France', 'Italy', 'Spain', 'Netherlands', 'Canada', 'Australia', 'Brazil', 'Japan', 'South Korea', 'Taiwan', 'China', WORLD)
HUGHES = '[Hughes 1996](https://pubmed.ncbi.nlm.nih.gov/8845721/)'
ORPHANET = '[Orphanet](https://www.orpha.net/en/disease/detail/99939)'
OVERVIEW = f"[{short({'first_author': 'Ma', 'year': '2023', 'pmid': POOLED[0]})}](https://pubmed.ncbi.nlm.nih.gov/{POOLED[0]}/)"
WHIFFIN = '[Whiffin 2017](https://pmc.ncbi.nlm.nih.gov/articles/PMC5563454/)'
FDA = '[Rare Disease Evidence Principles](https://www.fda.gov/industry/fda-rare-disease-innovation-hub/cdercber-rare-disease-evidence-principles-rdep)'
EMA = '[5 in 10,000 people](https://www.ema.europa.eu/en/human-regulatory-overview/orphan-designation-overview)'
RARE = '[Nguengang Wakap 2020](https://pmc.ncbi.nlm.nih.gov/articles/PMC6974615/)'
GNOMAD_LINK = '[gnomAD](https://gnomad.broadinstitute.org/gene/ENSG00000277586?dataset=gnomad_r4)'
KOREAN = .00087   # Kim 2022, Table 1: the part of the gene copies in the Korean Reference Genome Database that carry Y443N


@functools.cache
def papers(): return {r[k]: short(r) for r in read('screening', 'not-included.csv') for k in ('id', 'pmid')} | {s['source_id']: short(s) for s in data('sources')}


def earlier(source): return next(r for r in read('screening', 'not-included.csv') if source in (r['id'], r['pmid']))
def paper(source): return link(source, papers()[source])
def note(row, words): return [int(x.replace(',', '')) for x in re.search(words, row['notes']).groups()]


def bear_out(trial, looked, states, korea):
    """Stop the build when the data no longer bear out the words of the page."""
    E, A, C, ways, often = estimate(EUROPE), estimate(ASIA), rates(EUROPE), other_ways(), too_often(); known, G, sure = found(), tested(EUROPE), settled(); m = sorted(levels(EUROPE)); spread = m[int(.975 * DRAWS)] / m[int(.025 * DRAWS)]
    of_them = sum(carried()[c].families for c in sure) / in_all().families; inside = lambda n: n * GNOMAD / 1e6 * of_them; too = {c for c, s in often.seen.items() if s[2] > often.most}; trees = {r['family_key']: r for r in data('families')}; dutch_, spastic, _ = dutch(); (patients, all_patients) = korea[1:]
    now = lambda w: (len(rates(w)), tuple(g.n for g in tested(w)))
    holds('HOW_MANY.md', {
        'about one person in a million, in both regions': all(.8 < x[0] < 1.4 for x in (E, A)),
        'less than half as many, or nearly three times as many, would fit too': .38 < E[1] / E[0] < .5 and 2.5 < E[2] / E[0] < 3 and .38 < A[1] / A[0] < .5 and A[2] / A[0] < 3,
        'it may be half of one in a million, or three times that': .42 < E[1] < .58 and 2.7 < E[2] < 3.3,
        'the average of the counts gives more than the middle one, and the range holds both': E[0] < ways[EUROPE, 'average'][0] < E[2],
        'most of the people that the estimate gives for South Korea and Taiwan have been found already': all(.55 < known[c][0] / expected(c)[0] < 1 for c in ('South Korea', 'Taiwan')),
        'a trial that waits for a walking aid needs more people than there are in the United States and the European Union': trial > expected('United States')[0] + expected('European Union')[0],
        'the share with an NEFL change is the less certain number': shares(EUROPE)[2] / shares(EUROPE)[1] > spread,
        'in most groups in Europe not everyone was tested for NEFL': 2 * sum(g.row['kind_of_count'] == 'partly screened' for g in G) > len(G),
        'the estimate for the United States is well below 1,000 people, and only the top of the range reaches it': expected('United States')[0] < 500 and 1000 <= expected('United States')[2] < 1200,
        'no count of CMT comes from America or South Asia, and one of three from Africa is used': sorted((r['country'], r['used']) for r in data('cmt_counts') if r['region'] == 'elsewhere') == [('Egypt', 'no'), ('Libya', 'yes'), ('New Zealand', 'yes'), ('Nigeria', 'no')],
        'the highest count comes from the survey in which one doctor examined everyone, and even with it there are fewer than ten in a million': cmt(EUROPE)[-1]['pmid'] == '20482598' and ways[EUROPE, 'highest'][0] < 7,
        'in two places where everyone was looked for nobody was found, and at one in a million that is no surprise': not any(g.k for g, _ in looked) and math.exp(-E[0] * sum(n for _, n in looked) / 1e6) > .2,
        'gnomAD has no copy of a settled change, and about half of the families here have one': not any(n for _, n in sure.values()) and .4 < of_them < .6,
        'gnomAD speaks against eight people in a million, and not against three': math.exp(-inside(8)) < .055 and math.exp(-inside(3)) > .2,
        'the group from the United States is one, and its share is close to that of Europe': len(states) == 1 and abs(states[0].k / states[0].n - shares(EUROPE)[0]) < .003,
        'in South Korea the share of people is higher than the share of families': patients / all_patients > korea[0].k / korea[0].n,
        'the changes seen too often are the five, and nobody here with another one is seen more than once': too == {'M193I', 'Y443N', 'R23G', 'A102S', 'P440L'} and all(s[2] <= 1 for c, s in often.seen.items() if c not in too),
        'at the highest count the five are still too common, and at ten in a million two are': {c for c, s in often.seen.items() if s[2] > too_often(ways[EUROPE, 'highest'][0]).most} == too and {c for c, s in often.seen.items() if s[2] > too_often(10).most} == {'M193I', 'Y443N'},
        'a mother without signs carries R23G, and a parent who is ill does not carry M193I': [trees[next(iter(often.seen[c][1]))][k] for c, k in (('R23G', 'unaffected_carriers'), ('M193I', 'affected_relatives_without_it'))] == ['1', '1'],
        'the Dutch people mostly have T88P and spastic paraplegia': known['Netherlands'][0] > expected('Netherlands')[0] and dutch_ * 5 >= known['Netherlands'][0] * 4 and spastic * 5 >= dutch_ * 4,
        'one family of nine in Slovenia is more than the estimate gives for the whole country, and what is known in Austria is more too': known['Slovenia'][::2] == (9, 'PMC2266590') and earlier('PMC2266590')['nefl_people'] == '17 people in two families' and all(known[c][0] > expected(c)[0] for c in ('Slovenia', 'Austria')),
        'in South Korea more people are known than its own counts would give': known['South Korea'][0] > own_numbers('South Korea'),
        'the changes left out of the table are about a fifth of the families and of the people': all(.17 < sum(carried()[c][i] for c in split()[1]) / in_all()[i] < .23 for i in (0, 1)),
        'other choices, but for the two extreme counts, stay between half and one and a half times': all(.55 < v[0] / estimate(w)[0] < 1.5 for (w, k), v in ways.items() if k not in ('lowest', 'highest')),
        'East Asia has two counts of CMT: a register in South Korea, and 19 people in two Japanese towns': [(r['pmid'], r['people']) for r in cmt(ASIA)] == [('31995800', cmt(ASIA)[0]['people']), ('12207153', '19')],
        'the ranges were tried on made-up data with these counts and groups (run examples/how-many.py --try-ranges, and renew the numbers in the text)': all(now(w) == TRIED[w] for w in TRIED)})


def how_many_page():
    E, C, G, ways, known, everyone, often = estimate(EUROPE), rates(EUROPE), tested(EUROPE), other_ways(), found(), in_all(), too_often(); part = shares(EUROPE)[0]; US, EU, world = (expected(p) for p in ('United States', 'European Union', WORLD))
    begin = soon('main', 2); trial, fewest, most = (2 * needed(x) for x in (begin[0], begin[2], begin[1])); at_home = sum(p['affected'] == 'yes' for p in people_here()); n98s = carried()['N98S']; kept, one_country = split()
    korea = next(g for g in groups() if g.country == 'South Korea'); sick, all_sick = note(korea.row, r'have (\d+) patients with an NEFL change, of ([\d,]+) patients'); states = [group(i) for i, c in cohorts().items() if home(c) == 'United States' and c['condition'] == 'CMT and related neuropathies' and c['who_was_tested'].startswith('patients with CMT')]
    county, island = (next(g for g in G if words in g.row['who_was_tested']) for words in ('general population', 'island')); whole = next(r for r in cmt(EUROPE) if r['pmid'] == island.row['source_id']); looked = [(county, note(county.row, r'had ([\d,]+) inhabitants')[0]), (island, 1e5 * int(whole['people']) / float(whole['per_100000']))]
    none, lots = max((g for g in G if not g.k), key=lambda g: g.n), max((g for g in G if g.n > 100), key=lambda g: g.k / g.n); dutch_, spastic, no_nerves = dutch(); german = group('23743332-C1'); tested_there = note(german.row, r'no more than (\d+) were tested')[0]; republic = next(g for g in data('group_results') if g['measure'] == 'people with CMT2E in the population'); one_in = republic['value'].split(':')[1]
    sure = settled(); of_them = sum(carried()[c].families for c in sure) / everyone.families; ten = 10 * GNOMAD / 1e6 * of_them; too = dict(sorted(((c, s) for c, s in often.seen.items() if s[2] > often.most), key=lambda x: -x[1][2])); once = [c for c, s in often.seen.items() if 0 < s[2] <= often.most]; looser = too_often(ways[EUROPE, 'highest'][0]); register = group(REGISTER)
    bear_out(trial, looked, states, (korea, sick, all_sick)); rounded = lambda n: f'{round(n, -2):,.0f}'
    out = ['# How many people may have CMT2E?', '',
           f'About one person in a million, as far as can be told. CMT is a group of inherited nerve diseases, and CMT2E is the kind that comes from a change in the NEFL gene. No count of people with CMT2E was found for any country, and {ORPHANET}, the European database of rare diseases, lists the number as unknown. But two other things have been counted: how many people have CMT of any kind, and how many of those tested have an NEFL change. Multiplied, they give roughly {about(US[0])} people in the United States and {about(EU[0])} in the European Union. Less than half as many, or nearly three times as many, would fit these counts too.', '',
           WARNING, '', '![How many people may have CMT2E?](figures/how-many.svg)', '',
           '## What it means for a study', '',
           f'- **One country is too small for a large trial.** A study that reached one in five of the people in the United States would have about {roughly(US[0] / 5)}, of every age and with every gene change. In the European Union it would have about {roughly(EU[0] / 5)}. A two-year trial that [counts who begins to need a walking aid](HELP_WALKING.md#what-a-trial-would-see) would need about {rounded(trial)} people who still walk without one ({rounded(fewest)} to {rounded(most)}), to show that a treatment halves that number. By this estimate that is more than everyone with CMT2E in both together. [Other places](#in-other-places).',
           f"- **For one gene change there are far fewer.** N98S is carried by {n98s.families} of the {everyone.families} families here whose change is named, and by {n98s.reviewed_people} of the {everyone.reviewed_people} people in a review of 2017. Going by those two shares, {' to '.join(about(x * US[0]) for x in parts('N98S'))} of the {about(US[0])} people in the United States have it. With the doubt about the {about(US[0])} as well, it could be anything from {about(parts('N98S')[0] * US[1])} to {about(parts('N98S')[1] * US[2])}. [The other changes](#which-gene-changes-they-would-carry).",
           f'- **Most of them are probably in no paper.** The papers here describe {at_home} people with signs of the disease, and the review of 2017 counted {everyone.reviewed_people}. If CMT2E is as common everywhere as in Europe and East Asia, about {roughly(world[0])} people in the world have it.',
           f'- **It is far below the legal limit for a rare disease.** In the European Union that limit is {EMA}, hundreds of times as many. Most rare diseases are far below it too: of 3,585 that one analysis could place, 84.5% were put at fewer than one person in a million, most of them because only single cases or families have been reported ({RARE}).',
           f'- **It is probably small enough for the FDA’s process for very small groups.** That process is for treatments of, in general, fewer than 1,000 people in the United States ({FDA}). The estimate is well below that, and only the top of the range reaches it. There are other conditions too. The disease must get worse in a way that leads to rapid or significant disability or death in a relatively short time, there must be no adequate treatment yet, and the new one must correct the gene defect itself, or replace a protein that is missing because of it. The first may be the hardest to meet: in the largest study most people [walked for decades](HELP_WALKING.md) before they depended on a wheelchair. Whether CMT2E meets these conditions is for the FDA to say.',
           '- **One careful count would narrow the doubt.** The less certain of the two numbers is the share of people with CMT who have an NEFL change. It would help most if a laboratory or a register tested everyone for it and said how many it tested, even if it found nobody. It takes a whole country: among ten million inhabitants there would be about ten people with CMT2E, and by chance alone even a count of ten leaves room for half or nearly twice the true rate.',
           f'- **It shows which gene changes may be too common to be the cause.** Of the changes that people with signs here carry in one copy, {word(len(too))} are seen more often in the general population than fits. [Which ones](#how-common-a-single-gene-change-can-be).', '',
           '## How sure can we be?', '',
           '**It is fairly sure that fewer than one person in 100,000 has CMT2E. Whether it is one in a million, half of that, or three times that, these counts cannot tell.**', '',
           '- **It is an estimate, not a count.** Its two numbers come from different people, places and years. The range covers how much the counts and the groups differ from each other, but not a mistake that they have in common. And one country can differ from its region.',
           f"- **If the real number is outside the range, it is more likely higher.** The estimate takes the middle one of the counts of CMT, so it stands for a typical place. A few places have far more people with CMT, and they pull the average of a whole region up. With the average of the counts it would be {ways[EUROPE, 'average'][0]:.1f} per million, about {about(ways[EUROPE, 'average'][0] * places()['United States'][1] / 1e6)} people in the United States. The range allows for both.",
           f"- **The share with an NEFL change is the less certain number.** In Europe {of(G)} tested had one ({percent(part)}), but it goes from none of {none.n:,} in a group from {none.country} to {lots.k} of {lots.n:,} in one from {lots.country}. In {word(sum(g.row['kind_of_count'] == 'partly screened' for g in G))} of the {word(len(G))} groups not everyone was tested for NEFL, or the paper leaves it open. In the group from {german.country} it was no more than {tested_there} of {german.n} ({paper(german.row['source_id'])}). That may hide some people.",
           f"- **Doctors who looked harder found more people with CMT.** In the {len(C)} counts from Europe it goes from {C[0]:.0f} to {C[-1]:.0f} per 100,000, and the middle one is {statistics.median(C):.0f}. The highest comes from part of a county in Norway, where one doctor examined everyone with CMT who could be found. With that count alone, the estimate would be {ways[EUROPE, 'highest'][0]:.1f} per million. Many of the others come from records, which miss people who never saw a specialist.",
           f"- **What has been found already is a floor.** In South Korea {known['South Korea'][0]} people are known from these papers, and the estimate gives {about(expected('South Korea')[0])} in all. With South Korea's own counts it would be about {about(own_numbers('South Korea'))}, which is fewer than are known. In Taiwan {known['Taiwan'][0]} are known and the estimate gives {about(expected('Taiwan')[0])}, and in Austria it is {known['Austria'][0]} and {about(expected('Austria')[0])}. It is unlikely that so many of them are in papers, so the real number in these places is probably higher. Some of the reports are old, so a few of these people may no longer be alive.",
           f"- **Some things pull the other way.** The people who were tested came to clinics, registers and laboratories, which see unusual and severe cases more often. {word(register.k).capitalize()} of the {sum(g.k for g in G)} people found in Europe are in Italy's register, which people join themselves ({paper(register.row['source_id'])}). And a group in which nobody had an NEFL change is less likely to be published, or to say so.",
           f"- **Places differ.** In the Netherlands {known['Netherlands'][0]} people are known, and the estimate gives {about(expected('Netherlands')[0])}. But {dutch_} of them have T88P, which most of their families have from shared ancestors. {spastic} of these {dutch_} have spastic paraplegia, and {word(no_nerves)} of the {spastic} have no nerve damage, so a count of CMT would miss at least those {word(no_nerves)}. In Slovenia the estimate gives {about(expected('Slovenia')[0])} people, and one family alone has {word(known['Slovenia'][0])} ({paper(earlier(known['Slovenia'][2])['pmid'])}). In one republic in Russia 1 in {one_in} people has CMT2E, [all from one family](COHORTS.md#how-common-the-disease-is-in-a-whole-population). In two places where the people with CMT were both counted and tested, nobody had an NEFL change: on the island of Gran Canaria ({island.n} people, {paper(island.row['source_id'])}) and in part of a county in Norway ({county.n} families, {paper(county.row['source_id'])}). Together they have about {sum(n for _, n in looked) / 1e6:.1f} million inhabitants, so at one in a million that is no surprise.",
           f"- **Most of the world has not been counted.** No count of CMT was found from North or South America or South Asia, and of three from Africa only one could be used. For those places the numbers of Europe are used. In the one group of patients with CMT from the United States, {of(states)} had an NEFL change ({percent(share(states))}, {paper(states[0].row['source_id'])}). That is close to Europe's share, but it rests on {word(states[0].k)} people. East Asia has only two counts of CMT, South Korea's register and {cmt(ASIA)[-1]['people']} people in two Japanese towns. So its range is a rough one, and the number for China rests on counts made elsewhere.",
           f"- **A second way of looking fits.** {GNOMAD_LINK} holds the genes of {GNOMAD:,} people who were not chosen for having CMT. {of_them:.0%} of the families here have one of {len(sure)} changes that ClinVar lists as disease-causing, and gnomAD has no confirmed copy of any of them. If ten people in a million had CMT2E, about {word(round(ten))} people in gnomAD should have one, and finding none would be unlikely (about {round(100 * math.exp(-ten))} in 100). So this speaks against eight in a million or more, but it cannot tell one from three. It is not fully independent either. gnomAD left out groups of patients with a disease of childhood, people who are ill may take part in research less often, and a change is more readily listed as disease-causing when nobody in gnomAD has it.",
           '- **The question and the rules were chosen after the data had been read.** Take the answer as a lead that a study could test, not as proof.', '',
           '## The numbers', '']
    row = lambda w: [w, f'{plain(statistics.median(rates(w)), 1)} ({plain(rates(w)[0], 1)} to {plain(rates(w)[-1], 1)})', len(rates(w)), of(tested(w)), f'{percent(shares(w)[0])} ({percent(shares(w)[1])} to {percent(shares(w)[2])})', len(tested(w)), ranged(estimate(w))]
    out += table(['Region', 'People with CMT per 100,000: the middle count, the lowest and the highest', 'Counts', 'With an NEFL change, of those tested', 'Share, with 95% range', 'Groups', 'People with CMT2E per million'], [row(EUROPE), row(ASIA)], ('Counts', 'Groups'))
    out += ['', '### In other places', '', 'Places in East Asia get the numbers of East Asia, and every other place gets those of Europe. For the world the two are added up. The last column is how many people are known from the papers here: described one by one, counted in a group, or counted in the abstract of a paper that could not be used, whichever is most, and for the world those whom the review of 2017 counted. The real number can hardly be lower than that.', '']
    out += table(['Place', 'Inhabitants, in millions', 'People with CMT2E, by this estimate', 'Already found, at least'], [[p, f'{places()[p][1] / 1e6:,.0f}', many_people(expected(p)), at_least(p)] for p in SHOWN], ('Inhabitants, in millions', 'Already found, at least'))
    out += ['', '### One country at a time', '', f'Where both were counted in the same country, and at least {ENOUGH} people or families were tested. With fewer, one person more or less changes the answer too much. Where there are several counts, the middle one is used.', '']
    out += table(['Country', 'People with CMT per 100,000', 'With an NEFL change, of those tested', 'People with CMT2E per million'], [[c, ', '.join(plain(v, 1) for v in some), of(theirs), f'{v:.1f}'] for v, c, some, theirs in alone()], ('People with CMT2E per million',))
    model = by_a_model(EUROPE); which = lambda k: next(x for x in ways[k][2:]); name = lambda g: f"{g.country}, {papers()[g.row['source_id']]}"; counts_of = lambda k: f'{len(ways[EUROPE, k][1])}'
    choices = [(EUROPE, 'as above', 'As above'), (EUROPE, 'sent', f"Everyone sent for a CMT test counts too, whether or not they have CMT ({of(ways[EUROPE, 'sent'][1])})"), (EUROPE, 'centres', f"Three Italian centres count instead of Italy's register ({of(ways[EUROPE, 'centres'][1])})"),
               (EUROPE, 'unsolved', f"Only groups in which the commoner causes had been ruled out first, if those causes are half of all CMT ({of(ways[EUROPE, 'unsolved'][1])})"), (EUROPE, 'without the highest', f"Without the group that raises it most ({name(which((EUROPE, 'without the highest')))})"), (EUROPE, 'without the lowest', f"Without the group that lowers it most ({name(which((EUROPE, 'without the lowest')))})"),
               (EUROPE, 'equal', 'Every group weighs the same, however large'), (EUROPE, 'model', f'The share from a model in which it differs from group to group ({percent(model[0])}, {percent(model[1])} to {percent(model[2])})'), (EUROPE, 'average', f'The average of the counts of CMT instead of the middle one ({statistics.mean(C):.1f} per 100,000)'),
               (EUROPE, 'countries', f"One count of CMT for each country ({counts_of('countries')} countries, the middle one is {statistics.median(ways[EUROPE, 'countries'][1]):.1f})"), (EUROPE, 'recent', f"Only counts of CMT published since {RECENT} ({counts_of('recent')})"), (EUROPE, 'pooled', f'A published overview of {POOLED[2]} studies of CMT and related neuropathies ({POOLED[1]} per 100,000, {OVERVIEW})'),
               (EUROPE, 'lowest', f'The lowest count of CMT ({plain(C[0], 1)} per 100,000)'), (EUROPE, 'highest', f'The highest count of CMT ({plain(C[-1], 1)} per 100,000)'), (ASIA, 'as above', 'As above'), (ASIA, 'put back', f"The largest Japanese group counts too, with the commonest cause put back into it ({of(ways[ASIA, 'put back'][1])})"),
               (ASIA, 'without the highest', f"Without the group that raises it most ({name(which((ASIA, 'without the highest')))})"), (ASIA, 'without the lowest', f"Without the group that lowers it most ({name(which((ASIA, 'without the lowest')))})")]
    out += ['', '### What other choices would give', '', 'With one choice made differently at a time.', ''] + table(['Region', 'Choice', 'People with CMT2E per million'], [[w, words, f'{ways[w, k][0]:.2f}'] for w, k, words in choices], ('People with CMT2E per million',))
    where = lambda c: f"{star(c)} ({carried()[c].families} families, all in {'the ' if carried()[c].countries == ['Netherlands'] else ''}{carried()[c].countries[0]})"
    out += ['', '### Which gene changes they would carry', '', f'By the shares of families and of people, here and in the review of 2017. The last two columns take the lowest and the highest of those four shares, first of the number that the estimate gives for the United States, and then with its range too. {listed([where(c) for c in one_country])} are left out: all of the families here come from one country, so nothing says how common the change is elsewhere. Their families still count in the total, so the shares of the other changes here may be too low by about a fifth. P440L is seen [more often in the general population](#how-common-a-single-gene-change-can-be) than fits.', '']
    out += table(['Change', 'Families here', 'People here', 'Families in the review', 'People in the review', f'Of {about(US[0])} people in the United States', f'Of {about(US[1])} to {about(US[2])}'], [['All', *everyone[:4], about(US[0]), f'{about(US[1])} to {about(US[2])}']] + [[star(c), *carried()[c][:4], *(' to '.join(dict.fromkeys((about(low * parts(c)[0]), about(high * parts(c)[1])))) for low, high in ((US[0], US[0]), (US[1], US[2])))] for c in kept], ('Families here', 'People here', 'Families in the review', 'People in the review'))
    out += ['', '## How common a single gene change can be', '',
            f'For people who classify variants. Say that no more than {often.top:.1f} people in a million have CMT2E (the top of the range), that no change causes more than {often.part:.0%} of it, and that at least half of those who carry a change become ill. Then a change that causes it should be no more frequent than about {tenfold(often.limit)}, and gnomAD, which read {often.alleles / 1e6:.1f} million copies of the gene, should hold no more than {word(often.most)} copies of it. The method is that of {WHIFFIN}.', '',
            f'Of the {len(often.seen)} changes of one or a few building blocks of the protein that people with signs here carry in one copy, {sum(not s[2] for s in often.seen.values())} have no confirmed copy in gnomAD, and {listed([star(c) for c in once])} has one. {word(len(too)).capitalize()} have more than {word(often.most)}:', '']
    out += table(['Change', 'Copies in gnomAD', 'If it is a cause, at most this many of its carriers become ill', 'People here with signs who carry it', 'Families', 'In ClinVar'], [[f'[{star(c)}]({PAGE}#/change/{c})', s[2], f'{100 * s[4]:.{0 if s[4] > .02 else 1}f} in 100', s[0], len(s[1]), f"[{s[3]['clinvar_class']}](https://www.ncbi.nlm.nih.gov/clinvar/variation/{int(s[3]['clinvar_id'].removeprefix('VCV'))}/)"] for c, s in too.items()], ('Copies in gnomAD', 'People here with signs who carry it', 'Families'))
    out += ['', f"If you have one of these changes, this does not mean that your diagnosis is wrong. Your genetics clinic can tell you what it means for you.", '',
            f"This is evidence and not a verdict. A change that is seen more often can still cause the disease if it makes few of its carriers ill, and the third column says how few. With the highest count of CMT from Europe the limit would be {word(looser.most)} copies, and all {word(len(too))} would still be above it. If ten people in a million had CMT2E it would be {word(too_often(10).most)}, and only M193I and Y443N would. [In their families](TREES.md), a mother without signs carries R23G, and a parent who is ill does not carry M193I. For P440L and Y443N one paper points both ways ({paper('PMC8830812')}): it says that each was new in the patient, which speaks for them, but it also found Y443N in a Korean database, in about one person in {round(1 / (2 * KOREAN), -1):.0f}. The limit does not hold for the recessive form, in which healthy people carry one changed copy. [What else is known about the changes that ClinVar leaves open](CURATION.md).", '',
            '## The counts behind it', '', '### How many people have CMT of any kind', '', f"{sum(r['used'] == 'yes' for r in data('cmt_counts'))} counts, the lowest first in each region. For {sum(r['read_from'] == 'abstract' and r['used'] == 'yes' for r in data('cmt_counts'))} of them only the free abstract was read. The words of each paper are in [`data/cmt_counts.csv`](../data/cmt_counts.csv).", '']
    line = lambda r: [(w := r['place'] if r['country'] in r['place'] else f"{r['place']}, {r['country']}")[0].upper() + w[1:], plain(float(r['per_100000']), 1) + (f" ({plain(float(r['low']), 1)} to {plain(float(r['high']), 1)})" if r['low'] != 'NR' else ''), r['how_found'] if r['how_found'] != 'NR' else 'not said', link(r['pmcid'] if r['pmcid'] != 'NR' else r['pmid'], short(r))]
    out += table(['Where', 'People with CMT per 100,000, with 95% range', 'How they were found', 'Paper'], [line(r) for w in (EUROPE, ASIA, 'elsewhere') for r in cmt(w)])
    out += ['', 'Not used:', ''] + table(['Where', 'Per 100,000', 'Why not', 'Paper'], [[*line(r)[:2], r['why_not'].replace(' in PMC8435741', f" of {link('PMC8435741', 'Zinchenko 2021')}"), line(r)[3]] for r in data('cmt_counts') if r['used'] == 'no'])
    out += ['', f"There may be one more. A study of all inherited diseases of muscles and nerves in Northern Ireland ({HUGHES}) found 543 people. Its abstract does not say how many of them had CMT, and the paper itself could not be read."]
    unit = lambda g: g.row['n_tested_unit']; rest = cells([r for r in rule().values() if r['used'] == 'no'], 'reason'); tests = {'screened': 'yes', 'screened unless solved': 'yes, unless another cause was found first'}
    out += ['', '### How many of those tested had an NEFL change', '', 'The groups that count. [All groups, with who was tested and how](COHORTS.md).', '']
    out += table(['Region', 'Where', 'With an NEFL change, of those tested', 'Was everyone tested for NEFL?', 'Paper'], [[w, g.country, f'{g.k} of {g.n:,} {unit(g)}', tests.get(g.row['kind_of_count'], 'no, or not clear'), paper(g.row['source_id'])] for w in (EUROPE, ASIA) for g in tested(w)])
    out += ['', f'{sum(map(len, rest.values()))} other groups of people with CMT from Europe and East Asia do not count. [`tools/maps/nefl_share.csv`](../tools/maps/nefl_share.csv) has more on each.', '']
    out += table(['Why not', 'Groups', 'Papers'], [[why[0].upper() + why[1:], len(rows), ', '.join(dict.fromkeys(paper(cohorts()[r['cohort_id']]['source_id']) for r in rows))] for why, rows in sorted(rest.items(), key=lambda x: -len(x[1]))], ('Groups',))
    out += ['', f"One paper that could not be read might change this. A laboratory in Germany tested 1,206 people who were sent to it because of CMT ({paper('25850958')}). Its abstract gives no number for NEFL."]
    return out + ['', '## How it was worked out', '',
            '- **What counts as CMT2E.** CMT of any kind that comes from a change in NEFL. Some papers call it CMT1F or CMTDIG.',
            f'- **How common CMT is.** Counts of people with CMT of any kind in a whole area, of all ages or of adults, found by any method. They come from [searches of Europe PMC](../protocol/SCREENING.md#the-search-for-counts-of-cmt) on 29 December 2026. Each survey counts once. Counts of children or of one type of CMT are not used, and neither are those that found fewer than ten people. The middle one of the counts is taken, because it does not depend on the extremes.',
            f'- **The share with an NEFL change.** A group counts if a doctor had found CMT in its people, of any kind, and if they come from one country. The commonest cause, an extra copy of the PMP22 gene, must still be in the count, because the share is that of everyone with CMT. Groups of children do not count, and neither does one in which most of the people without another known cause were never tested for NEFL. Of groups that may hold the same people only the largest counts. The share is everyone with a change that the authors hold responsible, divided by everyone tested.',
            f"- **People and families.** Some groups count people and some count one person for each family, but the counts of CMT are all of people. That makes no difference if families with CMT2E are as large as the others. In South Korea, where one paper gives both, {korea.k} of {korea.n:,} families had an NEFL change ({percent(korea.k / korea.n, 1)}), and {sick} of {all_sick:,} people ({percent(sick / all_sick, 1)}). Some groups also hold people with related diseases such as HNPP, which most counts of CMT leave out. That makes the share a little too low.",
            f"- **The 95% range.** For the share it comes from how far the groups are from each other. That is a ratio estimate on a log scale, with Student's t because the groups are few. For Europe the counts of CMT were then drawn again {DRAWS:,} times, with replacement. The middle one of each draw, or every other time the average, was multiplied by a share drawn from its range. East Asia has only two counts of CMT. There the range goes from the lower count with the low end of the share to the higher count with the high end. For the world the ends of the two ranges are added up.",
            '- **How often the range is right.** That was tried on made-up data. Where places differ about as much as these do, the range for the people per million held the right answer for a typical place in 91 of 100 tries for Europe, and that for the whole region in 89. For East Asia it was 92 and 91. Where they differ much more, it was 81 to 88. So read it as a 90% range rather than a 95% one. For a whole region most of the misses were above the range. For a typical place they were about as often below it.',
            f"- **One group was made whole again for one of the other choices.** The largest Japanese group had ruled out the PMP22 duplication first in the demyelinating forms. Another Japanese group found it in {note(cohorts()[SPLIT], r'(\d+) of the (\d+) had the PMP22 duplication')[0]} of {note(cohorts()[SPLIT], r'(\d+) of the (\d+) had the PMP22 duplication')[1]} people with those forms. So {sum(put_back(g).n - g.n for g in others(PUT_BACK))} people were added to the {sum(g.n for g in others(PUT_BACK)):,} who were tested.",
            '- **How many people live in a place:** the United Nations, World Population Prospects 2024, for 1 July 2023.',
            f'- **What has been found.** The largest of three numbers: people with signs whom the papers here describe one by one, without those who may be repeats, those that one paper counts in a group, and those in the abstract of one paper that could not be used. They are not added up, because they can hold the same people. For the last kind the country is that of the authors. A paper from Slovenia describes two families, and only one of them is known to be Slovenian ([Georgiou 2002](https://pubmed.ncbi.nlm.nih.gov/12481988/)), so only that one counts.',
            f'- **gnomAD** was read on {GNOMAD_READ} (version 4.1.2). The changes counted there are those of one building block that ClinVar lists as pathogenic or likely pathogenic and that people with signs here carry in one copy. {sum(n for n, _ in sure.values())} people here have one.', '',
            'The code is in [`tools/answer_how_many.py`](../tools/answer_how_many.py). [`examples/how-many.py`](../examples/how-many.py) works out the same numbers from the public files with other tools, and tries the ranges on made-up data.', '', MADE]
