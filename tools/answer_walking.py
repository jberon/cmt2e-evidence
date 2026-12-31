"""When do people start to need help walking? HELP_WALKING.md and its chart, by way of make_answers.py.

Most papers say how someone walked on one day. That tells whether they used an aid by then, and not since when. So each person gives a span of years in which the
aid began (before that day, or after it), and a curve is fitted to all the spans (interval-censored data, Weibull). Where a paper says since when, the span is short.
"""
import collections, functools, itertools, math, operator
from answer_over_time import fat_rose, ten_years
from answering import SCANNED, drawn, holds, made, middle_95
from common import data, link, many, number, plain, read, star
from make_figures import Drawing, cells
from make_summaries import PAGE, WARNING, listed, people_here, table, word

MADE = made('answer_walking.py')
MAIN, NEVER = 'PMC8830812', math.inf   # the one large paper that says how each of its people walks
DRAWS, MORE = 10000, 40000   # samples of families; more for an aid in the large paper, because the upper end of so wide a range is slow to settle
AID, CHAIR = 'aid', 'wheelchair'
BRACES = 'with braces'   # not an aid here, because the large paper does not say who wears them
STATES = {'without an aid': 'without an aid', 'with braces': 'without an aid', 'with an aid': 'with an aid', 'wheelchair or bed': 'wheelchair', 'aid not stated': 'walks, aid not stated'}
# How the papers say since when, where they do not print an age: the ages it can mean.
AGES = {'From mid-50s': (53, 57), 'From high school': (14, 18), 'From early adolescence': (10, 14), 'From early childhood': (0, 5), '4-5 years ago': (35, 36)}
Walker = collections.namedtuple('Walker', 'person family paper change other recessive began age state aid wheelchair since')


# ---------------------------------------------------------------- the people
def onset(p):
    """The age when it began: the middle of what the paper allows. Infancy is taken as the first two years."""
    first, last = number(p['onset_min_years']), number(p['onset_max_years']); return (first + last) / 2 if first is not None else 1.0 if p['onset_group'] == 'under 2' else None


def walker(p, age, state, aid, chair, since=None):
    """other: the change shows itself mainly in another way that also affects walking (weak from birth, first taken for a muscle disease, or spastic paraplegia).
    recessive: both copies of the gene are changed."""
    return Walker(p['record_id'], p['family_key'], p['source_id'], p['protein_change'], p['onset_is_of'] not in ('a neuropathy', 'NR'), p['zygosity'] == 'homozygous', onset(p), age, state, aid, chair, since)


@functools.cache
def walkers():
    """Everyone with signs whose paper says how they walk, and at what age: the span of ages in which an aid and a wheelchair began."""
    facts, out = cells(data('walking'), 'record_id'), []
    for p in people_here():
        state, age = p['walking'], number(p['walking_age_years'])
        if p['affected'] != 'yes' or state == 'NR' or age is None: continue
        aid = None if state == 'aid not stated' else (age, NEVER) if STATES[state] == 'without an aid' else (0, age); chair = (0, age) if state == 'wheelchair or bed' else (age, NEVER); since = None
        for f in facts[p['record_id']]:
            if f['fact'] not in ('an aid since', 'a wheelchair since'): continue
            at, words = number(f['age_years']), f['age_as_printed']; begun = AGES[words] if at is None else (0, at) if words.startswith('by ') else (at, at + 1)
            if f['fact'] == 'a wheelchair since' or 'scooter' in f['value']: chair, aid = begun, (0, begun[1])
            else: aid = begun
            since = (*begun, f['value'], words)
        out.append(walker(p, age, state, aid, chair, since))
    return tuple(out)


@functools.cache
def silent():
    """Everyone with signs, an age and an age when it began, whose paper does not say which aid they use, taken as people who walk without one."""
    seen, out = {w.person: w for w in walkers()}, []
    for p in people_here():
        w = seen.get(p['record_id']); age = w.age if w else number(p['age_at_exam_years'])
        if p['affected'] == 'yes' and (not w or w.aid is None) and None not in (age, onset(p)) and age >= onset(p): out.append(walker(p, age, 'not said', (age, NEVER), (age, NEVER)))
    return tuple(out)


def years(w): return None if w.began is None else w.age - w.began


@functools.cache
def groups():
    """Who is counted: the one large paper; the same without the family that moves the number for an aid most; every paper that says it; the same without the
    recessive form; and everyone if silence means walking without an aid. Where a change shows itself mainly in another way, people are only counted in 'with others'."""
    W, quiet = walkers(), silent(); named = {q.person for q in quiet}; main = tuple(w for w in W if w.paper == MAIN)
    out = {'main': main, 'less': None, 'all': tuple(w for w in W if not w.other), 'one copy': tuple(w for w in W if not w.other and not w.recessive), 'silence': tuple(w for w in W if w.person not in named and not w.other) + tuple(q for q in quiet if not q.other), 'with others': W}
    out['less'] = max((tuple(w for w in main if w.family != family) for family in dict.fromkeys(w.family for w in main)), key=lambda some: abs(fitted(some, AID)[0] - fitted(main, AID)[0]))
    return out


# ---------------------------------------------------------------- the curve
HALF, SHAPE = [3 * 1.02 ** i for i in range(213)], [.3 * 1.05 ** j for j in range(68)]   # half of the people after 3 to 200 years, and from flat to steep


def share(t, half, shape):
    """The share of people who need it after t years: the Weibull curve that passes one half after `half` years."""
    return 1.0 if t == NEVER else 1 - 2 ** -min((t / half) ** shape, 1000)


def spans(rows, need):
    """For each person who tells something, the family and the years with the disease between which the need began."""
    return tuple((w.family, max(0, span[0] - w.began), max(.5, span[1] - w.began)) for w in rows if (span := getattr(w, need)) is not None and w.began is not None)


def likely(low, high, half, shape): return math.log(max(share(high, half, shape) - share(low, half, shape), 1e-12))


def fitter(told):
    """The families, and a function that gives the point of the grid with the highest likelihood when each family has this weight. It starts in the middle and
    climbs in ever smaller steps."""
    homes = collections.defaultdict(list)
    for family, low, high in told: homes[family].append((low, high))

    @functools.cache
    def at(i, j): return [sum(likely(low, high, HALF[i], SHAPE[j]) for low, high in home) for home in homes.values()]

    def best(weight):
        i, j = len(HALF) // 2, len(SHAPE) // 2; top = sum(map(operator.mul, weight, at(i, j)))
        for step in (24, 12, 6, 3, 1):
            moved = True
            while moved:
                moved = False
                for a, b in ((i + x * step, j + y * step) for x in (-1, 0, 1) for y in (-1, 0, 1) if x or y):
                    if 0 <= a < len(HALF) and 0 <= b < len(SHAPE) and (here := sum(map(operator.mul, weight, at(a, b)))) > top + 1e-9: i, j, top, moved = a, b, here, True; break
        return HALF[i], SHAPE[j]

    def exact(weight):
        """The same between the points of the grid, in steps that shrink until they no longer matter."""
        (h, s), k = best(weight), .01; score = lambda h, s: sum(w * likely(low, high, h, s) for w, home in zip(weight, homes.values()) for low, high in home); top = score(h, s)
        while k > 1e-5:
            for a, b in ((h * (1 + x * k), s * (1 + 2 * y * k)) for x in (-1, 0, 1) for y in (-1, 0, 1) if x or y):
                if (here := score(a, b)) > top: h, s, top = a, b, here; break
            else: k /= 2
        return h, s
    return homes, best, exact


def fitted(rows, need):
    """The curve for these people."""
    homes, _, exact = fitter(spans(rows, need)); return exact([1] * len(homes))


def rises(group, need):
    """How much better the curve fits than a chance that stays the same every year: twice the difference in log-likelihood. Above 3.84 it is clearly better."""
    told = spans(groups()[group], need); score = lambda h, s: sum(likely(low, high, h, s) for _, low, high in told); return 2 * (score(*curve(group, need)[0]) - max(score(h, 1) for h in HALF))


@functools.cache
def curve(group, need):
    """The curve for a group, the curve when every family weighs the same, the one for each sample of its families, and how many people and families there are."""
    told = spans(groups()[group], need); homes, best, exact = fitter(told)
    return exact([1] * len(homes)), exact([1 / len(home) for home in homes.values()]), [best(weight) for weight in drawn(len(homes), MORE if (group, need) == ('main', AID) else DRAWS)], len(told), len(homes)


def half(group, need):
    """After how many years half of the people need it, with the 95% range."""
    (h, _), _, draws, _, n = curve(group, need); return h, *middle_95((d[0] for d in draws), n)


def shares(group, need, at):
    """The share after each of these years, with its 95% range, in percent."""
    fit, _, draws, _, n = curve(group, need); return [(100 * share(t, *fit), *(100 * v for v in middle_95((share(t, *d) for d in draws), n))) for t in at]


def pooled(rows, need, weight=None):
    """The share if nothing is assumed about the curve but that it never goes down: neighbours are pooled until it does not (exact when the only thing known is how
    each of them walked on one day). The blocks as (first year, last year, users, people), and the years between which the share passes one half."""
    blocks = []
    for t, some in itertools.groupby(sorted((years(w), getattr(w, need)[1] < NEVER, weight[w.family] if weight else 1) for w in rows), key=operator.itemgetter(0)):
        some = [(used * k, k) for _, used, k in some if k]
        if some: blocks.append((t, t, *map(sum, zip(*some))))
        while len(blocks) > 1 and blocks[-2][2] * blocks[-1][3] >= blocks[-1][2] * blocks[-2][3]: (a, _, u, n), (_, b, v, m) = blocks[-2:]; blocks[-2:] = [(a, b, u + v, n + m)]
    return blocks, (max((b for _, b, u, n in blocks if 2 * u < n), default=0), min((a for a, _, u, n in blocks if 2 * u > n), default=NEVER))


@functools.cache
def without_a_curve(need):
    """The same for the large paper, and the 95% range of the year at which the share passes one half (the middle of the gap between the two people around it)."""
    main = groups()['main']; homes = list(dict.fromkeys(w.family for w in main)); blocks, gap = pooled(main, need)
    return blocks, gap, middle_95((sum(pooled(main, need, dict(zip(homes, weight)))[1]) / 2 for weight in drawn(len(homes))), len(homes))


# ---------------------------------------------------------------- what a trial would see
def soon(group, ahead):
    """Of 100 people who walk without an aid, how many begin to need one within so many years. Averaged over those people in the group, with the 95% range."""
    rows = [w for w in groups()[group] if w.aid is not None and w.began is not None]; homes = list(dict.fromkeys(w.family for w in rows)); fit, _, draws, *_ = curve(group, AID)
    able = [(homes.index(w.family), max(.5, years(w))) for w in rows if w.aid[1] == NEVER]
    def average(fit, weight=None):
        h, s = fit; some = [(weight[f] if weight else 1, 1 - 2 ** -min(((t + ahead) / h) ** s - (t / h) ** s, 1000)) for f, t in able]; n = sum(w for w, _ in some)
        return 100 * sum(w * x for w, x in some) / n if n else None
    return average(fit), *middle_95((average(d, w) for d, w in zip(draws, drawn(len(homes), len(draws)))), len(homes)), len(able)


def needed(events, cut=.5):
    """People per group for an 80% chance of showing that a treatment cuts this share by `cut`, at the usual two-sided 5% level (two proportions, normal approximation)."""
    p, q = events / 100, events / 100 * (1 - cut); return (1.96 + .8416) ** 2 * (p * (1 - p) + q * (1 - q)) / (p - q) ** 2


# ---------------------------------------------------------------- the chart for GitHub; the web page draws its own
INKS = {'without an aid': '#c9d8e8', 'walks, aid not stated': '#ffffff', 'with an aid': '#4a8fd4', 'wheelchair': '#123a6b'}
EDGES = {'without an aid': '#6f8fb0', 'walks, aid not stated': '#8a97a3', 'with an aid': '#4a8fd4', 'wheelchair': '#123a6b'}
LINES = {AID: '#4a8fd4', CHAIR: '#123a6b'}


def rows_of(group, at_least=4):
    """The rows of the chart: each gene change with that many people, the largest first, and the others together. Only people whose years are known."""
    known = [w for w in groups()[group] if w.began is not None]; by = cells([w._asdict() for w in known], 'change'); large = sorted((c for c, some in by.items() if len(some) >= at_least), key=lambda c: (-len(by[c]), c))
    return [(c, [w for w in known if w.change == c]) for c in large] + [('others', [w for w in known if w.change not in large])]


def spread(at, gap):
    """How many steps up or down each dot moves so that no two touch: 0, 1, -1, 2 and so on."""
    placed = []
    for t in at:
        k = 0
        while any(abs(t - other) < gap and lane == k for other, lane in placed): k = -k if k > 0 else 1 - k
        placed.append((t, k))
    return [k for _, k in placed]


def walking_chart(page=False):
    """The largest study, in which a score says how each patient walks."""
    rows, W, left, right, wide, step = rows_of('main'), 1000, 130, 20, 60, 11; top, tall = 74, 230; people = groups()['main']; paper = next(p['paper'] for p in people_here() if p['source_id'] == MAIN)
    lanes = [(c, some, spread([years(w) for w in some], .9)) for c, some in ((c, sorted(some, key=years)) for c, some in rows)]; heights = [24 + step * (max(k) - min(k)) for *_, k in lanes]; start = top + tall + 112; end = start + sum(heights)
    d = Drawing(W, end + 40, 'When do people start to need help walking?', f'The share of the {len(people)} people in the largest study who use an aid or depend on a wheelchair, by years since the disease began, and how each of them walks.', page)
    X = lambda v: left + v / wide * (W - left - right); Y = lambda v: top + tall - v / 100 * tall
    d.text(0, 38, f'The share of people who use an aid or depend on a wheelchair, by years since it began, in the largest study ({paper}). The bands are the 95% range.')
    for v in (0, 25, 50, 75, 100): d.line(left, Y(v), W - right, Y(v)); d.text(left - 14, Y(v) + 4.5, f'{v}%', None, 'end')
    at = range(0, 51, 2); high, low = (Y(shares('main', need, at)[-1][0]) for need in (AID, CHAIR)); apart = max(0, 18 - (low - high)) / 2   # the two names never touch
    for need in (AID, CHAIR):
        some = shares('main', need, at); way = lambda points: ' L'.join(f'{X(t):.1f} {Y(v):.1f}' for t, v in points)
        d.add('path', d=f"M{way(zip(at, (low for _, low, _ in some)))} L{way(reversed(list(zip(at, (high for *_, high in some)))))} Z", fill=LINES[need], opacity=.14)
        d.add('path', d=f'M{way(zip(at, (v for v, *_ in some)))}', fill='none', stroke=LINES[need], stroke_width=2.5)
        d.text(X(50) + 10, high + 5 - apart if need == AID else low + 5 + apart, {AID: 'aid or wheelchair', CHAIR: 'wheelchair'}[need], 'ink', style='font-weight:650')
    d.text(0, start - 58, f'Each dot is one of these {len(people)} people, on the day that the paper describes. It does not say who wears braces.'); x = 0
    for state, words in (('without an aid', 'walks without an aid'), ('with an aid', 'with a cane, crutches or a walker'), ('wheelchair', 'depends on a wheelchair, or in bed')):
        d.dot(x + 6, start - 34, 5, INKS[state], style=f'stroke:{EDGES[state]};stroke-width:1.5'); d.text(x + 18, start - 29.5, words); x += 44 + 6.6 * len(words)
    y = start
    for (change, some, steps), high in zip(lanes, heights):
        middle = y + high / 2 - step * (max(steps) + min(steps)) / 2; d.line(0, y, W - right, y); d.text(left - 14, y + high / 2 + 4.5, f'{len({w.change for w in some})} other changes' if change == 'others' else change, 'ink', 'end')
        for w, k in zip(some, steps):
            state = STATES[w.state]
            d.dot(X(years(w)), middle + step * k, 5, INKS[state], f"{w.change}, {plain(years(w), 0)} years after it began, aged {plain(w.age, 0)}: {'depends on a wheelchair, or in bed' if state == 'wheelchair' else 'walks ' + state}. {w.person}", f'person/{w.person}', style=f'stroke:{EDGES[state]};stroke-width:1.5')
        y += high
    d.line(0, y, W - right, y)
    for v in range(0, wide, 10): d.text(X(v), end + 18, str(v), None, 'middle'); d.text(X(v), top + tall + 18, str(v), None, 'middle')
    d.text(W - right, end + 36, 'years since the disease began', None, 'end')
    return d.svg()


def for_page():
    """What the chart on the web page needs: the two curves for the largest study and for all papers, and each person whose years are known: how they walk, the
    years on that day, the year at which the aid or the wheelchair began and the paper's words for it, and whether they are left out of the curves."""
    def begun(w): low, high, _, words = w.since; return max(0, round((high if words.startswith('by ') else (low + high) / 2) - w.began, 1))
    return {'main': MAIN, 'groups': {g: {need: {'half': [round(v) for v in half(g, need)], 'people': curve(g, need)[3], 'curve': [[t, *(round(v, 1) for v in some)] for t, some in zip(range(0, 51, 2), shares(g, need, range(0, 51, 2)))]} for need in (AID, CHAIR)} for g in ('main', 'all')},
            'people': [[w.person, w.state if w.state == BRACES else STATES[w.state], round(years(w), 2), *((begun(w), w.since[3]) if w.since else (round(years(w), 2), '')), int(w.other)] for w in walkers() if w.began is not None]}


# ---------------------------------------------------------------- the page
BANDS = ((0, 10, 'under 10'), (10, 20, '10 to 19'), (20, 30, '20 to 29'), (30, 40, '30 to 39'), (40, 200, '40 or more'))
LIVES = ((0, 20, 'under 20'), (20, 40, '20 to 39'), (40, 60, '40 to 59'), (60, 200, '60 or older'))
AHEAD = (1, 2, 3, 5)


def seen(rows, need, low, high, clock=years):
    """Of the people seen between these years, how many already used it: (users, all)."""
    some = [w for w in rows if getattr(w, need) is not None and clock(w) is not None and low <= clock(w) < high]; return sum(getattr(w, need)[1] < NEVER for w in some), len(some)


def walking_page():
    G, people = groups(), {p['record_id']: p for p in people_here()}; papers = {p['source_id']: p['paper'] for p in people.values()}; sick = [p for p in people.values() if p['affected'] == 'yes']; W, main = walkers(), G['main']; rest = [w for w in G['all'] if w.paper != MAIN]
    whole = lambda some: f'{some[0]:.0f} ({some[1]:.0f} to {some[2]:.0f})'; of = lambda pair: f'{pair[0]} of {pair[1]}' if pair[1] else 'nobody'; group = lambda n: f'{round(n, -1):,.0f}'; uses = lambda w: w.aid[1] < NEVER; lost = lambda w: w.wheelchair[1] < NEVER
    H = {(g, need): half(g, need) for g in G for need in (AID, CHAIR)}; even = {(g, need): curve(g, need)[1][0] for g in ('main', 'all', 'silence') for need in (AID, CHAIR)}; blocks, free, loose = without_a_curve(AID); _, chair, _ = without_a_curve(CHAIR); flat = max(blocks, key=lambda b: b[3])
    early, late, first, later = seen(main, CHAIR, 0, 30), seen(main, CHAIR, 30, 200), seen(main, AID, 0, 10), seen(main, AID, 10, 20); sooner, after = seen(main, AID, 0, 30), seen(main, AID, 30, 200); T = {a: soon('main', a) for a in AHEAD}; other = {g: soon(g, 2)[0] for g in ('less', 'all', 'silence')}
    unsaid = sum(p['walking'] == 'NR' for p in sick); vague = sum(p['walking'] == 'aid not stated' for p in sick); dated = [w for w in W if w.since]; quiet = sum(p['walking'] in ('NR', 'aid not stated') for p in sick); silence = silent(); elsewhere = [q for q in silence if q.other]
    muscle = [w for w in W if 'muscle' in people[w.person]['onset_is_of']]; spastic = [w for w in W if w.other and w not in muscle]; young = [w for w in muscle if lost(w) and w.since[1] <= 18]; soonest = min((w for w in rest if lost(w) and w.since), key=lambda w: w.since[0])
    n98s = [p for p in sick if p['protein_change'] == 'N98S']; grown = [w for w in W if w.change == 'N98S' and w.age >= 18]; seated = sorted((w for w in grown if lost(w)), key=lambda w: w.age); alone = {w.family for w in main} - {w.family for w in G['less']}; gone = [w for w in main if w.family in alone]
    homes = [some for some in cells([w._asdict() for w in main], 'family').values() if len(some) > 1]; one_mind = sum(len({w['aid'][1] < NEVER for w in some}) == 1 for some in homes); common = collections.Counter(w.change for w in main if uses(w)).most_common(1)[0][0]
    quick, slow = min((w for w in main if w.change == common and uses(w)), key=years), max((w for w in main if w.change == common and not uses(w)), key=years); able = [w for w in main if not uses(w)]; hard = sum(f['as_printed'].startswith('FDS 3') for f in data('walking') if f['record_id'] in {w.person for w in able} and f['fact'] == 'how they walk')
    walks = sum(w.aid is None for w in G['all'] if w.began is not None); extra = curve('silence', AID)[3] - curve('all', AID)[3]; worn = [w for w in rest if w.state == BRACES]; beside = [w for w in rest if w.aid and w.began is not None]; two = [w for w in beside if w.recessive]
    chairs = [w for w in main if lost(w)]; slower = [w for w in main if people[w.person]['cognitive_or_learning_problem'] == 'yes']; points = ten_years('fds')[0]
    unused = read('screening', 'not-included.csv'); nobody = sum(r['nefl_people'] == 'none' for r in unused); review = next(r for r in data('published_counts') if r['protein_short'] == 'P22S'); counted, here = int(review['people_in_families']) + int(review['people_without_affected_relatives']), sum(p['protein_change'] == 'P22S' for p in people.values())
    holds('HELP_WALKING.md', {
        'nobody in the main study depended on a wheelchair in the first 30 years, and half of the others did': early[0] == 0 and late[0] * 2 == late[1],
        'a wheelchair for half of the people after about 40 years, however people are counted': all(38 <= H[g, CHAIR][0] <= 45 for g in G),
        'the number for an aid is loose': H['main', AID][2] > 5 * H['main', AID][1] and H['main', CHAIR][2] < 2 * H['main', CHAIR][1],
        'an aid can come much sooner than a wheelchair': later[0] * 2 > later[1] and H['main', AID][0] < .7 * H['main', CHAIR][0] and sooner[0] >= 5,
        'nobody used an aid in the first ten years': first[0] == 0,
        'three relatives, weak from birth, needed a wheelchair as children or teenagers': len(young) == 3 and len({w.family for w in muscle}) == 1 and all(w.other and w.began == 0 for w in muscle),
        'one person with the recessive form stopped walking at 25': (soonest.since[0], soonest.since[2]) == (25, 'can no longer walk') and soonest.recessive and not soonest.other,
        'the others outside the curves have spastic paraplegia, and one of them primary lateral sclerosis': all('spastic paraplegia' in people[w.person]['onset_is_of'] for w in spastic) and {w.change for w in spastic} == {'T88P'} and len({w.change for w in muscle}) == 1 and [people[w.person]['onset_is_of'] for w in elsewhere if 'spastic paraplegia' not in people[w.person]['onset_is_of']] == ['primary lateral sclerosis'] and {w.change for w in elsewhere} == {'T88P', 'D99A'},
        'the main paper says how each of its patients walks, on one day, and nothing about braces': all(w.aid and not w.since and not w.other and w.state != BRACES for w in main) and str(len(main)) == next(s['individuals_reported'] for s in data('sources') if s['source_id'] == MAIN),
        'nobody there has N98S or the recessive form, and two of the adults with N98S depend on a wheelchair': not any(w.change == 'N98S' or w.recessive for w in main) and len(seated) == 2 < len(grown),
        'its three patients with dementia are among those who depend on a wheelchair': len(slower) == 3 and all(map(lost, slower)),
        'the other papers that say it describe one to four people each': max(collections.Counter(w.paper for w in rest if w.aid).values()) == 4,
        'most of the people in other papers have the recessive form': 2 * len(two) > len(beside) and 2 * sum(map(uses, two)) > sum(map(uses, beside)),
        'one family moves the number for an aid most, and nobody in it uses one': len(alone) == 1 and not any(map(uses, gone)) and H['less', AID][0] < .8 * H['main', AID][0],
        'the curve and the data without one do not agree on the aid, and do on the wheelchair': free[0] > H['main', AID][0] + 5 and chair[0] < H['main', CHAIR][0] + 1 and chair[1] > H['main', CHAIR][0] - 5,
        'without a curve the number for an aid is as loose': loose[1] > 4 * loose[0],
        'the share stays the same for two decades': flat[1] - flat[0] >= 20 and flat[0] < 15,
        'a chance that stays the same every year fits the use of an aid about as well': rises('main', AID) < 2,
        'most families are of one mind': one_mind * 4 >= 3 * len(homes) and quick.family != slow.family and years(quick) < 15 and years(slow) > 40,
        'people ten years apart differ by about one point of the disability score': .5 < points < 1.5,
        'the fat in the leg muscles rose in the two people who were scanned twice, five years apart': fat_rose(),
        'one of the people with P22S is here': here == 1,
        'even at the top of the range a trial needs more people than there are here': needed(T[2][2]) * 2 > len(sick)})
    out = ['# When do people start to need help walking?', '',
           f'It differs a lot between people. In the largest study, most people walked for decades before they depended on a wheelchair: none of the {early[1]} seen in their first 30 years with the disease did, and {late[0]} of the {late[1]} seen later did. A cane, crutches or a walker can come much sooner: {sooner[0]} of those {sooner[1]} already used one. Nobody in that study has N98S, which begins in the first years of life. In other papers, one person with the rarer recessive form, in which both copies of the gene are changed, stopped walking at {plain(soonest.since[0], 0)}. Three relatives, weak from birth and first taken to have a muscle disease, needed a wheelchair as children or teenagers.', '',
           WARNING + ' People in papers are often the more severe cases, so for most people it may come later than these numbers say. The numbers cannot tell how it will go for one person.', '',
           '![When do people start to need help walking?](figures/help-walking.svg)', '',
           '## What it means for a study', '',
           f'- **In a short trial, too few people would start to need an aid.** By the numbers of the largest study, of 100 people who still walk without one, about {T[2][0]:.0f} would begin to need one within two years (95% range {T[2][1]:.0f} to {T[2][2]:.0f}). To show that a treatment halves that, a trial would need about {group(needed(T[2][0]))} people in each group. This dataset has {len(sick)} people with signs of the disease in all. [Other lengths of time](#what-a-trial-would-see).',
           f'- **So a trial needs a measure that moves sooner, and these papers cannot name one yet.** The disability score (FDS) counts the same steps, such as walking with a cane, and people ten years apart in the disease [differ by about one point](OVER_TIME.md#what-ten-more-years-add). A scan of the leg muscles is worth a look. In three other types of CMT, the fat in the calf muscles rose within one year, more clearly than the scores did ({SCANNED}). In the two people here who were scanned twice, five years apart, [the fat in the leg muscles rose](OVER_TIME.md#the-same-people-tested-again) as well.',
           f'- **These data cannot say which years to watch.** In the largest study, none of the {first[1]} people seen in their first ten years used an aid, but {later[0]} of the {later[1]} seen in the next ten did. The paper does not say since when.',
           f'- **One line in a paper would settle much of this:** which aid someone uses, and since what age. For {unsaid} of the {len(sick)} people with signs the paper does not say how they walk, and for {vague} more it does not say whether they use an aid. For only {word(len(dated))} does it say since when. Of the {len(n98s)} people with N98S, {sum(p["walking"] in ("NR", "aid not stated") for p in n98s)} are among those without an answer.', '',
           '## How sure can we be?', '',
           '**It is fairly sure that most people in the largest study walked for decades before they depended on a wheelchair. When a cane or a walker is first needed is much less clear.**', '',
           f"- **The wheelchair number rests on one study.** {link(MAIN, papers[MAIN])}, from South Korea, gives a disability score for each of its {len(main)} patients, and the score says how they walk. By the curve, half of them depend on a wheelchair after {H['main', CHAIR][0]:.0f} years (95% range {H['main', CHAIR][1]:.0f} to {H['main', CHAIR][2]:.0f}). With the other papers it is {H['all', CHAIR][0]:.0f}, but they add only {word(sum(lost(w) for w in rest if w.began is not None))} people who do. The authors write that people were thought to keep walking all their lives, but that {word(len(chairs))} of their patients depended on a wheelchair or were in bed. All three patients with dementia are among those {word(len(chairs))}.",
           f"- **Nobody in that study has N98S.** Of the {word(len(grown))} adults here with N98S whose paper says how they walk, two depend on a wheelchair or a scooter, at {' and '.join(plain(w.age, 0) for w in seated)}. So do not carry the numbers over to them.",
           f"- **The other papers describe one to four people each,** and unusual or severe cases are more likely to be written up. Of the {len(beside)} people in them whose aid and years are known, {len(two)} have the rarer recessive form, among them {sum(map(uses, two))} of the {sum(map(uses, beside))} who use an aid or a wheelchair. Without the recessive form, the numbers for all papers are {H['one copy', AID][0]:.0f} years for an aid and {H['one copy', CHAIR][0]:.0f} for a wheelchair.",
           f"- **For a cane or a walker the number is loose.** By the curve, half of the people in the largest study need one after about {H['main', AID][0]:.0f} years, but anything from {H['main', AID][1]:.0f} to {H['main', AID][2]:.0f} years fits. Of those seen between years {plain(flat[0], 0)} and {plain(flat[1], 0)}, {flat[2]} of {flat[3]} used one, without a clear rise, so the answer depends on the shape of the curve. From the counts alone, without a curve, it is {plain(free[0], 0)} to {plain(free[1], 0)} years, and just as loose ({loose[0]:.0f} to {loose[1]:.0f}). If everyone whose paper names no aid walks without one, it is {H['silence', AID][0]:.0f} ({H['silence', AID][1]:.0f} to {H['silence', AID][2]:.0f}).",
           f"- **One family moves that number most.** In a family with {gone[0].change}, none of {len(gone)} people used an aid, {plain(min(map(years, gone)), 0)} to {plain(max(map(years, gone)), 0)} years after it began. Without them, half of the others need one after {H['less', AID][0]:.0f} years ({H['less', AID][1]:.0f} to {H['less', AID][2]:.0f}).",
           f"- **Relatives are alike.** In {one_mind} of the {len(homes)} families with more than one person in that study, everyone used an aid or nobody did. Whether the gene change is the reason cannot be told. With {common}, one person used an aid {plain(years(quick), 0)} years after it began, and someone from another family walked without one after {plain(years(slow), 0)}.",
           '- **The papers say how each person walked on one day.** If someone walks without an aid on that day, the need starts later. If they use one, it started earlier. The curve is worked out from that, as if the day had nothing to do with walking. If people come to a clinic because walking gets harder, aids look more common than they are.',
           '- **When it began is often a memory,** and the years are counted from there.',
           f'- **Many people are missing.** {len(unused)} papers that belong here could not be used, {word(nobody)} of them on groups in which nobody had a change. Of the {counted} people with P22S that a review of 2017 counted, one is here.',
           '- **The question was chosen after the data had been read.** Take the answer as a lead that a study could test, not as proof.', '',
           '## The numbers', '',
           f'How many of the people seen at each stage used an aid, and how many depended on a wheelchair. Braces do not count as an aid, because the largest study does not say who wears them. In other papers, {word(len(worn))} people walk with braces and no other aid.', '']
    heads = [f'{who}: {what}' for who in ('Largest study', 'Other papers') for what in ('an aid or a wheelchair', 'a wheelchair')]
    out += table(['Years since it began', *heads], [[words, *(of(seen(rows, need, low, high)) for rows in (main, rest) for need in (AID, CHAIR))] for low, high, words in BANDS])
    out += [''] + table(['Age', *heads], [[words, *(of(seen(rows, need, low, high, lambda w: w.age)) for rows in (main, rest) for need in (AID, CHAIR))] for low, high, words in LIVES])
    out += ['', 'By the curve, after how many years half of the people need it, with the 95% range.', '']
    names = {'main': 'Largest study', 'less': f'Largest study, without the family of {len(gone)} with {gone[0].change}', 'all': 'All papers here that say it', 'one copy': 'All papers here that say it, without the recessive form', 'silence': 'All papers here, if everyone whose paper names no aid walks without one'}
    out += table(['Who is counted', 'People', 'An aid or a wheelchair', 'People ', 'A wheelchair'], [[name, curve(g, AID)[3], whole(H[g, AID]), curve(g, CHAIR)[3], whole(H[g, CHAIR])] for g, name in names.items()], ('People', 'People '))
    out += ['', f'The two counts of people differ where a paper says that someone walks, but not whether with an aid. Such people ({walks} here) only count for the wheelchair.', '',
            '### By gene change', '', f'Changes with at least three people whose aid is known. The table shows who was seen, not what a change does: most of these people are relatives of each other. The people with {star(muscle[0].change)} were weak from birth, and are in no other table but the next.', '']
    known = [w for w in W if w.aid is not None]; by = cells([w._asdict() for w in known], 'change'); steps = {'Without an aid': 'without an aid', 'With braces only': BRACES, 'With an aid': 'with an aid', 'Wheelchair or bed': 'wheelchair or bed'}
    out += table(['Change', 'People', 'Families', *steps, 'Years since it began, on that day'],
                 [[star(c), len(some), len({w['family'] for w in some}), *(sum(w['state'] == s for w in some) for s in steps.values()), (plain(min(t), 0) if len(t) == 1 else f"{plain(min(t), 0)} to {plain(max(t), 0)}") + ('' if len(t) == len(some) else f', for {len(t)} of them') if (t := [w['age'] - w['began'] for w in some if w['began'] is not None]) else 'not known']
                  for c, some in sorted(by.items(), key=lambda x: (-len(x[1]), x[0])) if len(some) >= 3], ('People', 'Families', *steps))
    out += ['', '### Since when', '', f'The {word(len(dated))} people whose paper says since when they have used an aid or a wheelchair, and the ages that its words are taken to mean here.', '']
    meant = lambda w: f'up to {w.since[1]:.0f}' if w.since[3].startswith('by ') else f'{w.since[0]:.0f}' if w.since[3] not in AGES else f'{w.since[0]} to {w.since[1]}'
    began = lambda w: 'not given' if w.began is None else 'birth' if w.began == 0 else plain(w.began, 1) if number(people[w.person]['onset_min_years']) is not None else 'infancy'
    out += table(['Person', 'Change', 'What', 'Since, in the words of the paper', 'Taken as age', 'The disease began at'], [[f'[{w.person}]({PAGE}#/person/{w.person})', star(w.change), w.since[2], w.since[3], meant(w), began(w)] for w in sorted(dated, key=lambda w: (w.since[1], w.person))])
    out += ['', '## What a trial would see', '',
            f'By the curve of the largest study: of 100 people like the {T[2][3]} in it who walk without an aid, how many would begin to need one, and how many people a trial would need in each group to show that a treatment cuts that by half or by a third (80% power at the two-sided 5% level, two proportions, nobody dropping out).', '']
    out += table(['Followed for', 'Begin to need an aid, of 100', 'People in each group, to show a cut by half', 'To show a cut by a third'], [[many(a, 'year'), whole(T[a]), f'{group(needed(T[a][0]))} ({group(needed(T[a][2]))} to {group(needed(T[a][1]))})', f'{group(needed(T[a][0], 1 / 3))} ({group(needed(T[a][2], 1 / 3))} to {group(needed(T[a][1], 1 / 3))})'] for a in AHEAD])
    out += ['', f"Within two years it is {other['all']:.0f} of 100 with all papers here that say it, {other['silence']:.0f} if everyone whose paper names no aid walks without one, and {other['less']:.0f} without the family of {len(gone)}. A trial would probably choose people who already find walking hard, as {hard} of these {T[2][3]} do. More of them would come to need an aid. How many more, these papers cannot say.", '', '## How it was worked out', '',
            f"- **Who is in it.** People with signs of the disease, not relatives who only carry the change, whose paper says how they walk and at what age. That is {len(W)} people, {sum(w.began is not None for w in W)} of them with an age when it began. Each person counts once. Where a paper gives a range for that age, the middle is used, and “infancy” counts as the first two years.",
            f"- **Who is left out of the curves.** In {len(muscle) + len(spastic)} of them the change shows itself mainly in another way that also affects walking. {word(len(muscle)).capitalize()} relatives ({star(muscle[0].change)}) were weak from birth and first taken to have a muscle disease, though the paper concludes that the weakness comes from the nerves. {word(len(spastic)).capitalize()} people ({star(spastic[0].change)}) have spastic paraplegia. With them, the numbers for all papers would be {H['with others', AID][0]:.0f} years for an aid and {H['with others', CHAIR][0]:.0f} for a wheelchair.",
            f'- **If everyone whose paper names no aid walks without one.** This adds {extra} people whose paper gives both ages but does not name an aid. Another {len(elsewhere)} with spastic paraplegia or primary lateral sclerosis (T88P and D99A) stay out. For {quiet - len(silence)} more there is no age when they were seen, or none when it began, so nothing can be said even then.',
            '- **The curve.** Someone seen without an aid gives the years after that day, in which the need may begin, and someone seen with one the years before. Where the paper says since when, that is used. A Weibull curve is fitted to all these spans by maximum likelihood (interval-censored data). A chance that stays the same every year fits the use of an aid in the largest study about as well as one that rises.',
            f"- **The 95% range** comes from {DRAWS:,} samples of families, drawn with replacement, and from {MORE:,} for an aid in the largest study. With so few families it would be too narrow, so it is widened ([Hesterberg 2015](https://pmc.ncbi.nlm.nih.gov/articles/PMC4784504/)). In made-up data for the same families it held the right answer in about 93 of 100 tries. For an aid it was 84 to 89 if half of the families are fast and the others slow. With nine other sets of samples, the upper end for an aid in the largest study came out between 61 and 62 years. If each family counts once, whatever its size, half need an aid after {even['main', AID]:.0f} years in the largest study, {even['all', AID]:.0f} in all papers, and {even['silence', AID]:.0f} if everyone whose paper names no aid walks without one. For a wheelchair it is {even['main', CHAIR]:.0f}, {even['all', CHAIR]:.0f} and {even['silence', CHAIR]:.0f}.",
            f'- **Without a curve,** the share is only not allowed to go down with the years. In the largest study it passes one half between years {plain(free[0], 0)} and {plain(free[1], 0)} for an aid, and between years {plain(chair[0], 0)} and {plain(chair[1], 0)} for a wheelchair.', '',
            'The code is in [`tools/answer_walking.py`](../tools/answer_walking.py). [`examples/help-walking.py`](../examples/help-walking.py) works out the same numbers from the public files with other tools, and tries the ranges on made-up data.', '', MADE]
    return out
