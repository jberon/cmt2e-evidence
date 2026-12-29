"""Work out the answers to bigger questions, and write a page for each in summaries/. Run after make_summaries.py.

ANSWERS.md     the questions, each with its answer in a few sentences
OVER_TIME.md   which test results are worse in people who have had the disease for longer

Every number is worked out from data/ with a fixed seed, so a second run gives the same ones. What the methods have in common:

* Each person counts once. Tests of the same person at another age stand apart, because they answer another question.
* Relatives resemble each other, and some families are large. So people from different families are compared with the same weight for each pair of
  families, whether two people carry it or twenty.
* The kind of gene change could explain a link. So people with the same change are compared once more on their own.
* The 95% range comes from drawing whole families again and again, with replacement (the cluster bootstrap). With few families such a range is too narrow, so
  it is widened (the expanded percentile interval, Hesterberg 2015).
* The words on a page are written by hand. holds() stops the build when new data no longer bear them out.
* The questions were chosen after the data had been read. The answers are leads for a study to test, and the pages say so.
"""
import bisect, collections, functools, itertools, math, os, random, statistics
from common import ROOT, data, link, many, number, plain, save, star
from make_analysis import STRENGTH, WEAKER
from make_figures import BLUE, Drawing, cells
from make_summaries import MADE as MADE_BY, PAGE, WARNING, listed, measured_rows, people_here, table, word

DRAWS, SEED = 2000, 2026
NORMAL = '[Ghahvechi Akbari 2023](https://brieflands.com/articles/ijp-137205)'   # median nerve: "reached the normal range of the adult population at 1-2-years-old"
MADE = MADE_BY.replace('make_summaries.py', 'make_answers.py')
SCORE, ARM, LEG = 'Scores and strength', 'Nerve tests in the arm', 'Nerve tests in the leg'
# column of analysis.csv: the name, the scale or the way it is measured, the unit, whether a higher value is worse (1) or a lower one (-1), and the group on the chart
MEASURES = {
    'fds': ('Disability score', 'FDS, 0 to 8', 'points', 1, SCORE),
    'cmtns': ('CMT neuropathy score', 'CMTNSv2, 0 to 36', 'points', 1, SCORE),
    'distal_arm_weakness': ('Hand strength', 'weakest hand muscle', 'steps', 1, SCORE),
    'distal_leg_weakness': ('Foot strength', 'weakest foot or ankle muscle', 'steps', 1, SCORE),
    'median_motor_velocity_m_s': ('Speed, median nerve', 'motor conduction velocity', 'm/s', -1, ARM),
    'ulnar_motor_velocity_m_s': ('Speed, ulnar nerve', 'motor conduction velocity', 'm/s', -1, ARM),
    'median_cmap_mv': ('Response, median nerve', 'motor, CMAP', 'mV', -1, ARM),
    'ulnar_cmap_mv': ('Response, ulnar nerve', 'motor, CMAP', 'mV', -1, ARM),
    'peroneal_cmap_mv': ('Response, peroneal nerve', 'motor, CMAP', 'mV', -1, LEG),
    'sural_snap_uv': ('Response, sural nerve', 'sensory, SNAP', 'µV', -1, LEG),
}
SCORES, ARMS, LEGS = ([k for k, m in MEASURES.items() if m[4] == group] for group in (SCORE, ARM, LEG))
RESPONSES = [k for k in ARMS + LEGS if 'velocity' not in k]
Row = collections.namedtuple('Row', 'person family paper change version years value')


def holds(page, claims):
    """Stop when the words of a page say more than the numbers do."""
    broken = [words for words, true in claims.items() if not true]
    if broken: raise SystemExit(f'{page}: the numbers no longer bear out these words, so write them again: ' + '; '.join(broken))


# ---------------------------------------------------------------- comparing people
def judged(a, b, worse):
    """1 if the one who has had it longer has the worse result, 0 if the better one, a half if both are alike. None if both have had it equally long."""
    if a.years == b.years: return None
    gap = (a.value - b.value) * worse * (1 if a.years > b.years else -1)
    return .5 if not gap else float(gap > 0)


def homes_of(rows):
    out = collections.defaultdict(list)
    for r in rows: out[r.family].append(r)
    return list(out.values())


def apart(rows, worse, alike=lambda a, b: True):
    """People from different families: for every two families, how often longer means worse over the pairs of one person from each, and which share of
    those pairs can be judged. Every two families weigh the same. alike() can leave pairs out. Returns the number of families and the list."""
    homes, out = homes_of(rows), []
    for i, j in itertools.combinations(range(len(homes)), 2):
        seen = [judged(a, b, worse) for a, b in itertools.product(homes[i], homes[j]) if alike(a, b)]; told = [x for x in seen if x is not None]
        if told: out.append((i, j, sum(told) / len(seen), len(told) / len(seen)))
    return len(homes), out


def same_change(rows, worse):
    """People with the same gene change, related or not: every two of them weigh the same. Two people of one family stand under i = j."""
    place = {home[0].family: i for i, home in enumerate(homes_of(rows))}; out = collections.defaultdict(lambda: [0.0, 0])
    for a, b in itertools.combinations(rows, 2):
        if a.change == b.change != 'NR' and (x := judged(a, b, worse)) is not None: pair = out[tuple(sorted((place[a.family], place[b.family])))]; pair[0] += x; pair[1] += 1
    return len(place), [(i, j, *pair) for (i, j), pair in out.items()]


def of_100(pairs, weight=None):
    """In how many of 100 pairs longer means worse, or None without a pair. weight says how many times each family was drawn."""
    a = b = 0.0
    for i, j, worse, told in pairs:
        w = 1 if not weight else weight[i] * weight[j] if i != j else weight[i]
        a += w * worse; b += w * told
    return 100 * a / b if b else None


@functools.cache
def drawn(n):
    """The families of each bootstrap sample: how many times each of the n was drawn."""
    rng, out = random.Random(SEED), []
    for _ in range(DRAWS):
        weight = [0] * n
        for _ in range(n): weight[rng.randrange(n)] += 1
        out.append(weight)
    return out


@functools.cache
def tail(n):
    """The share of samples to leave out on each side for a 95% range from n families: 2.5% if they were many, less if they are few, by as much as Student's t is
    wider than the normal curve (Hesterberg, Am Stat 2015;69:371-386, doi 10.1080/00031305.2015.1089789). t comes from its usual expansion in 1 / (n - 1)."""
    v, z = n - 1, statistics.NormalDist().inv_cdf(.975)
    t = z + (z ** 3 + z) / (4 * v) + (5 * z ** 5 + 16 * z ** 3 + 3 * z) / (96 * v ** 2) + (3 * z ** 7 + 19 * z ** 5 + 17 * z ** 3 - 15 * z) / (384 * v ** 3)
    return statistics.NormalDist().cdf(-t * math.sqrt(n / v))


def middle_95(values, n):
    """The 95% range from what the samples of n families gave."""
    values = sorted(v for v in values if v is not None); cut = tail(n) * len(values); return values[int(cut)], values[-1 - int(cut)]


def ranged(n, pairs):
    """The estimate with its 95% range."""
    return (of_100(pairs), *middle_95((of_100(pairs, w) for w in drawn(n)), n))


# ---------------------------------------------------------------- 1. which results are worse in people who have had it longer
def result(p, column):
    """One result as a number, or None. A nerve that does not respond has a response of 0, and no speed."""
    value = p[column]
    if column in STRENGTH: return None if value == 'NR' else WEAKER.index(value)
    return 0.0 if value == 'absent' and 'velocity' not in column else number(value)


def years_with_it(p, column):
    """Years from the age when it began, the middle of what the paper allows, to the age at this test. Nerve tests have an age of their own."""
    age, first, last = (number(p[c]) for c in ('age_at_exam_years' if column in SCORES else 'age_at_nerve_study_years', 'onset_min_years', 'onset_max_years'))
    return None if None in (age, first, last) or age < (first + last) / 2 else age - (first + last) / 2


@functools.cache
def tested(column, every_version=False):
    """Everyone with signs of the disease, this result and both ages. The two versions of the CMTNS differ, so only the second is used unless every one is asked for."""
    return tuple(Row(p['record_id'], p['family_key'], p['source_id'], p['protein_change'], p['cmtns_version'], years, value) for p in people_here()
                 if p['affected'] == 'yes' and (every_version or column != 'cmtns' or p['cmtns_version'] == 'CMTNSv2') and (value := result(p, column)) is not None and (years := years_with_it(p, column)) is not None)


@functools.cache
def over_time():
    """For each result: who is behind it, and how often longer means worse in people from different families, in people with the same change, in the largest paper alone and without it."""
    out = {}
    for column, (name, scale, unit, worse, group) in MEASURES.items():
        rows = tested(column); (paper, most), = collections.Counter(r.paper for r in rows).most_common(1); n, same = same_change(rows, worse)
        others = [r for r in tested(column, True) if r.paper != paper]   # versions are only compared with themselves, so a version without a name can stay
        out[column] = {'name': name, 'scale': scale, 'unit': unit, 'worse': worse, 'group': group, 'rows': rows, 'families': n, 'papers': len({r.paper for r in rows}),
                       'apart': ranged(*apart(rows, worse)), 'same': ranged(n, same), 'same pairs': sum(pair[3] for pair in same), 'paper': paper, 'most': most,
                       'alone': ranged(*apart([r for r in rows if r.paper == paper], worse)), 'other rows': others,
                       'others': ranged(*apart(others, worse, lambda a, b: a.version == b.version or column != 'cmtns')) if len(others) >= 10 and len({r.value for r in others}) > 1 else None}
    return out


@functools.cache
def against(one, other, way=apart):
    """Two tests in the same people: how many people, the two estimates, and their difference with its 95% range."""
    both = {r.person for r in tested(one)} & {r.person for r in tested(other)}
    (n, a), (m, b) = (way(sorted((r for r in tested(k) if r.person in both), key=lambda r: r.person), MEASURES[k][3]) for k in (one, other))
    gaps = (x - y for w in drawn(n) if (x := of_100(a, w)) is not None and (y := of_100(b, w)) is not None)
    return len(both), of_100(a), of_100(b), of_100(a) - of_100(b), *middle_95(gaps, n)


@functools.cache
def ten_years(column):
    """How much higher the result is for each ten more years with the disease: the middle of the slopes between two people of different families, every two
    families weighing the same (Theil and Sen), with its 95% range. And how far people are apart when the years are taken out (standard deviation)."""
    homes, slopes = homes_of(tested(column)), []
    for i, j in itertools.combinations(range(len(homes)), 2):
        some = [(a.value - b.value) / (a.years - b.years) * 10 for a, b in itertools.product(homes[i], homes[j]) if abs(a.years - b.years) >= 1]
        slopes += [(s, 1 / len(some), i, j) for s in some]
    slopes.sort()
    def middle_(weight=None):
        run = list(itertools.accumulate(w * (weight[i] * weight[j] if weight else 1) for _, w, i, j in slopes)); return slopes[bisect.bisect_left(run, run[-1] / 2)][0]
    slope = middle_()
    return slope, *middle_95((middle_(w) for w in drawn(len(homes))), len(homes)), statistics.stdev(r.value - slope / 10 * r.years for r in tested(column))


BANDS = ((0, 10, 'under 10 years'), (10, 20, '10 to 19 years'), (20, 200, '20 years or more'))


def gone(column):
    """How many people have no response left, by years since it began: [(without, all), ...]."""
    return [(sum(r.value == 0 for r in some), len(some)) for low, high, _ in BANDS for some in [[r for r in tested(column) if low <= r.years < high]]]


AGAIN = {('median', 'motor nerve conduction velocity'): 'speed, median nerve, m/s', ('median', 'CMAP'): 'response, median nerve, mV', ('tibial', 'CMAP'): 'response, tibial nerve, mV'}


@functools.cache
def tested_again():
    """Everyone with results from more than one examination, and the first and the last of them: [(record, test, (when, result), (when, result)), ...].
    None stands for no response. A nerve without a motor response has no speed either."""
    who, out = {p['record_id'] for p in people_here()}, []
    for i, es in cells(data('electrophysiology'), 'record_id').items():
        seen = collections.defaultdict(dict)
        for e in es:
            age, silent = number(e['age_at_study_years']), e['no_response'] == 'yes'
            if age is None or not silent and number(e['value']) is None: continue
            for measure in {e['measure']} | ({'motor nerve conduction velocity'} if silent and e['measure'] == 'CMAP' else set()): seen[e['nerve'], measure].setdefault(age, None if silent else number(e['value']))
        for test, name in AGAIN.items():
            if i in who and len(seen[test]) > 1 and any(v is not None for v in seen[test].values()): out.append((i, name, min(seen[test].items()), max(seen[test].items())))
    for i, ss in cells([s for s in data('scores') if s['visit'] != 'NR' and ' part: ' not in s['scale']], 'record_id').items():
        if i in who and len(ss) > 1: out.append((i, 'CMT score for children (0 to 44)', *((s['visit'], number(s['value'])) for s in sorted(ss, key=lambda s: s['visit'] != 'first'))))
    for i, ms in cells([m for m in data('imaging') if 'grade' in m['unit']], 'record_id').items():
        place = lambda m: (m['body_part'], m['level'], m['structure'], m['side']); ages = sorted({float(m['age_at_scan_years']) for m in ms})
        if i not in who or len(ages) < 2: continue
        first, last = ({place(m): float(m['value']) for m in ms if float(m['age_at_scan_years']) == age} for age in (ages[0], ages[-1])); both = first.keys() & last.keys()
        for part in ('thigh', 'calf'): out.append((i, f'fat in the muscles of the {part}, MRI grade (0 to 4)', *((age, statistics.mean(scan[k] for k in both if k[0] == part)) for age, scan in ((ages[0], first), (ages[-1], last)))))
    return out


# ---------------------------------------------------------------- the chart for GitHub; the web page draws its own, with the people behind each line
ORANGE = '#c2410c'


def over_time_chart(page=False):
    rows = over_time(); left, W, h, right = 330, 1000, 44, 150; groups = [SCORE, ARM, LEG]; top = 118; end = top + len(rows) * h + 38 * len(groups)
    d = Drawing(W, end + 48, 'Does the person who has had it longer have the worse result?', 'Of 100 pairs of people, how often that person’s result is the worse one. At 50 the years make no difference.', page)
    X = lambda v: left + v / 100 * (W - left - right)
    d.text(0, 38, 'Take two people, one of whom has had the disease for longer. The dot says how often, in 100 such pairs, that person’s result is the worse one.')
    d.dot(6, 62, 6, BLUE); d.text(18, 66.5, 'people from different families'); d.dot(222, 62, 5, '#fff', style=f'stroke:{ORANGE};stroke-width:2.5'); d.text(234, 66.5, 'people with the same gene change'); d.text(500, 66.5, 'The line is the 95% range.')
    for v in (0, 25, 50, 75, 100): d.line(X(v), top - 14, X(v), end - 6, 'limit' if v == 50 else 'rule'); d.text(X(v), end + 14, str(v), None, 'middle')
    d.text(X(50), top - 22, 'no difference', None, 'middle'); d.text(X(100), top - 22, 'always worse', None, 'middle'); d.text(X(0), top - 22, 'never worse', None, 'middle'); d.text(W, top - 22, 'of 100 pairs', None, 'end')
    y = top
    for group in groups:
        d.text(0, y + 12, group, 'ink', style='font-weight:650'); y += 26
        for r in (r for r in rows.values() if r['group'] == group):
            d.text(left - 24, y + 17, r['name'], 'ink', 'end'); d.text(left - 24, y + 32, r['scale'], 'number', 'end')
            for (value, low, high), colour, at in ((r['apart'], BLUE, 13), (r['same'], ORANGE, 29)):
                d.add('line', x1=X(low), y1=y + at, x2=X(high), y2=y + at, stroke=colour, stroke_width=3, opacity=.35, stroke_linecap='round')
                d.dot(X(value), y + at, 6 if colour == BLUE else 5, colour if colour == BLUE else '#fff', note=f"{r['name']}, {'people from different families' if colour == BLUE else 'people with the same gene change'}: {value:.0f} of 100 pairs, 95% range {low:.0f} to {high:.0f}", **({} if colour == BLUE else {'style': f'stroke:{colour};stroke-width:2.5'}))
                d.text(W, y + at + 4, f'{value:.0f} ({low:.0f} to {high:.0f})', 'ink' if colour == BLUE else None, 'end')
            y += h
        y += 12
    return d.svg()


FIGURES = {'over-time': over_time_chart}


# ---------------------------------------------------------------- the pages
def over_time_page():
    R, people = over_time(), {p['record_id']: p for p in people_here()}; papers = {p['source_id']: p['paper'] for p in people.values()}; sick = [p for p in people.values() if p['affected'] == 'yes']
    signed = lambda v, places=1: plain(v, places).replace('-0', '0' if not round(v, places) else '-0').replace('-', '−'); span = lambda low, high: f'{signed(low, 0)} to {signed(high, 0)}'; whole = lambda some: f'{some[0]:.0f} ({some[1]:.0f} to {some[2]:.0f})'
    slope = {k: ten_years(k) for k in MEASURES}; lost = {k: gone(k) for k in RESPONSES}; fds, cmtns, hand, foot, median, ulnar = (R[k] for k in [*SCORES, *ARMS[:2]]); main = fds['paper']
    arm, leg = ([against(one, other) for one in SCORES for other in some] for some in (ARMS, LEGS)); pair, kin = against('fds', ARMS[0]), against('fds', ARMS[0], same_change)
    used = {r.person for k in MEASURES for r in tested(k)}; near, crossed = (sum(v[4] <= 0 for v in some) for some in (arm, leg)); common = [k for k, _ in collections.Counter(r.change for r in fds['rows']).most_common(2)]; twins = sum(pair[3] for pair in same_change([r for r in fds['rows'] if r.change in common], 1)[1]); unnamed = sum(r.version != 'CMTNSv2' for r in cmtns['other rows'])
    silent = [p for p in sick if p['median_cmap_mv'] == 'absent' and number(p['median_motor_velocity_m_s']) is None]; vague = {p['record_id'] for p in sick for k in MEASURES if p[k] == 'in words or a range'}
    twice = tested_again(); again = list(dict.fromkeys(t[0] for t in twice)); home = [t for t in twice if t[0].rsplit('-', 1)[0] == twice[0][0].rsplit('-', 1)[0]]; kids = list(dict.fromkeys(t[0] for t in home))
    shrunk = [100 * last / first for _, test, (_, first), (_, last) in home if 'median nerve, mV' in test]; tibial = [last for _, test, _, (_, last) in home if 'tibial' in test]; speeds = [(first, last) for _, test, first, last in home if 'speed' in test]; baby = min(first for first, _ in speeds)
    holds('OVER_TIME.md', {
        'the disability score is higher and hands and feet are weaker in people who have had it longer, also with the same gene change': all(R[k][way][1] > 50 for k in ('fds', *SCORES[2:]) for way in ('apart', 'same')),
        'the CMT neuropathy score points the same way': cmtns['apart'][1] > 50 and cmtns['same'][0] > 60,
        'no clear link for nerve speed and the size of the responses': all(R[k]['apart'][1] < 50 < R[k]['apart'][2] for k in ARMS + LEGS),
        'every score is ahead of every nerve test of the arm, and only one of the ranges reaches zero': min(v[3] for v in arm) > 5 and near == 1 and kin[4] > 0,
        'against the nerves of the leg the difference is smaller and less sure': 0 < crossed < len(leg) and max(v[3] for v in leg) < max(v[3] for v in arm),
        'all FDS scores come from one paper, and most of the CMTNSv2': fds['papers'] == 1 and cmtns['paper'] == main and cmtns['most'] > .8 * len(cmtns['rows']),
        'outside it the CMT neuropathy score does not rise with the years, and strength is not settled': cmtns['others'][0] < 50 and all(R[k]['others'][1] < 50 < R[k]['others'][0] for k in SCORES[2:]),
        'ten years add less than the usual distance between two people': all(abs(s[0]) < s[3] for s in slope.values()),
        'more than half have no response in the leg': all(2 * sum(none for none, _ in lost[k]) > len(R[k]['rows']) for k in LEGS),
        'responses in the leg are lost more often after ten years': all(lost[k][0][0] / lost[k][0][1] < .5 < lost[k][1][0] / lost[k][1][1] for k in LEGS),
        'the siblings: the median response ended lower and the tibial one was lost in all': max(shrunk) < 100 and len(tibial) == len(kids) == len(shrunk) and not any(tibial),
        'everyone tested again is in the table': len(again) == dict(measured_rows()[0])['Examined more than once, with results'],
        'the speeds of the siblings moved a little in both directions, and the youngest rose': {last[1] > first[1] for first, last in speeds} == {True, False} and all(abs(last[1] - first[1]) < 5 for first, last in speeds) and baby[0] < 1 and dict(speeds)[baby][1] > baby[1],
        'the child with L94F got better': [(people[t[0]]['protein_change'], t[3][1] < t[2][1]) for t in twice if 'children' in t[1]] == [('L94F', True)],
        'most pairs with the same change carry one of two changes': twins > .8 * fds['same pairs']})
    out = ['# Which test results are worse in people who have had it longer?', '',
           'The disability score is higher, and hands and feet are weaker, in people who have had the disease for longer. The speed of their nerves shows no clear link with the years. Each person was seen once, so this compares people. It does not show how fast one person changes.', '', WARNING, '',
           '![Does the person who has had it longer have the worse result?](figures/over-time.svg)', '',
           '## What it means for a study', '',
           '- **Disability and strength are the first to try.** If a study wants a measure that moves with the disease, the disability score (FDS) and the strength of hands and feet are the best leads here. '
           f"The link holds in people from different families, and in people with the same gene change. Whether these measures move within a year or two is not known.",
           f"- **Nerve speed is a poor lead.** In 100 pairs, the one who has had it longer has the slower nerve in {median['apart'][0]:.0f} (median nerve) and {ulnar['apart'][0]:.0f} (ulnar nerve). A coin would give the same, though the ranges leave room for a modest link.",
           f"- **In the arm, the size of the response is an open question.** {'Both nerves come out at ' + a if (a := f"{R[ARMS[2]]['apart'][0]:.0f}") == (b := f"{R[ARMS[3]]['apart'][0]:.0f}") else f'The two nerves come out at {a} and {b}'} of 100, and the ranges leave room for a link either way.",
           f"- **In the leg, test early.** The peroneal nerve no longer responded in {lost['peroneal_cmap_mv'][0][0]} of {lost['peroneal_cmap_mv'][0][1]} people in their first ten years with the disease, and in {lost['peroneal_cmap_mv'][1][0]} of {lost['peroneal_cmap_mv'][1][1]} in the next ten. For the sural nerve it was {lost['sural_snap_uv'][0][0]} of {lost['sural_snap_uv'][0][1]}, then {lost['sural_snap_uv'][1][0]} of {lost['sural_snap_uv'][1][1]}. What is gone cannot show further loss.",
           f"- **Follow the same people.** Two people who have had it equally long usually differ by more than ten extra years would add ([the numbers](#what-ten-more-years-add)). So comparing people is a weak way to see change. Yet only {word(len(again))} people here were [tested more than once](#the-same-people-tested-again).", '',
           '## How sure can we be?', '',
           '**In one hospital group the link with disability and strength is clear. In the other papers there are too few people to confirm it.**', '',
           f"- **It holds in the same people.** In the {pair[0]} people with both results, the FDS was worse with more years in {pair[1]:.0f} of 100 pairs, and the speed of the median nerve in {pair[2]:.0f}. That is a difference of {pair[3]:.0f} (95% range {span(*pair[4:])}). "
           f"All {len(arm)} comparisons of a score or strength with a nerve test of the arm came out this way, by {min(v[3] for v in arm):.0f} to {max(v[3] for v in arm):.0f}, and only {word(near)} of their ranges reaches zero. Against the two nerves of the leg the difference is {min(v[3] for v in leg):.0f} to {max(v[3] for v in leg):.0f}, and {crossed} of {len(leg)} ranges reach zero.",
           f"- **The kind of gene change does not explain it.** In people with the same change, the FDS was worse with more years in {whole(fds['same'])} of 100 pairs. For the FDS against the speed of the median nerve the difference is {kin[3]:.0f} ({span(*kin[4:])}). {twins} of the {fds['same pairs']} pairs carry one of two changes, {listed([star(k) for k in common])}.",
           f"- **Most of the numbers come from one paper.** {link(main, papers[main])}, from South Korea, has all {len(fds['rows'])} FDS scores and {cmtns['most']} of the {len(cmtns['rows'])} CMTNSv2 scores. In the other papers strength leans the same way, but the ranges are wide: hands {whole(hand['others'])}, feet {whole(foot['others'])}. The 95% ranges say how much depends on which families were seen. They cannot say what another hospital would find.",
           f"- **The CMT neuropathy score is not confirmed outside it.** In {len(cmtns['other rows'])} people from other papers the score was, if anything, lower in those who had had the disease longer: {whole(cmtns['others'])} of 100 pairs. For {unnamed} of them the paper does not name the version, so people are only compared within a version.",
           '- **Age may be part of it.** People who have had the disease for longer are also older, and these numbers cannot tell the two apart.',
           f'- **A nerve without a response has no speed.** That is {many(len(silent), "person", "people")} for the median nerve. If the worst nerves drop out, some slowing stays hidden.',
           f'- **Many people are missing.** Of the {len(sick)} people here with signs, {len(used)} have a result and both ages. Papers also describe the people who came to a clinic, and mild cases are published less often.',
           '- **The question was chosen after the data had been read.** Take the answer as a lead that a study could test, not as proof.', '',
           '## The numbers', '',
           'How often, in 100 pairs of people, the one who has had the disease longer has the worse result, with the 95% range. At 50 the years make no difference.', '']
    everyone_else = lambda r: f"{whole(r['others'])}, {len(r['other rows'])} people" if r['others'] else 'nobody' if not r['other rows'] else f"all {len(r['other rows'])} without a response" if not any(x.value for x in r['other rows']) else 'too few to tell'
    out += table(['Test', 'People', 'Families', 'Papers', 'People from different families', 'People with the same gene change', f'{papers[main]} alone', 'All other papers'],
                 [[f"{r['name']} ({r['scale']})", len(r['rows']), r['families'], r['papers'], whole(r['apart']), f"{whole(r['same'])}, {r['same pairs']} pairs", f"{whole(r['alone'])}, {r['most']} people", everyone_else(r)] for r in R.values()], ('People', 'Families', 'Papers'))
    out += ['', '## What ten more years add', '',
            'The first number is the difference between two people who are ten years apart in the disease, with its 95% range. The second is how far people usually are from what their years would suggest (the standard deviation). The last three columns count the people whose nerve no longer responds. For the two nerves of the leg that is more than half of all, so a difference in size says nothing there.', '']
    out += table(['Test', 'Ten more years', 'Usual distance', *(f'No response, {words}' for *_, words in BANDS)],
                 [[f"{r['name']}, {r['unit']}", *(('—', '—') if k in LEGS else (f'{signed(slope[k][0])} ({signed(slope[k][1])} to {signed(slope[k][2])})', signed(slope[k][3]))), *([f'{none} of {all_}' for none, all_ in lost[k]] if k in lost else ['—'] * len(BANDS))] for k, r in R.items()])
    out += ['', 'Strength is counted in steps: normal, grade 4, below grade 4, and weakness that reaches the upper arm or thigh.', '', '## The same people, tested again', '',
            f'Only {word(len(again))} people here have results from more than one examination, and no published study was found that follows a group with NEFL changes and reports them separately. This is the largest gap in what is known. The table gives the first and the last result. Every result in between is in [What has been measured](OUTCOMES.md#people-examined-more-than-once).', '']
    says = lambda when, value: ('no response' if value is None or value == 0 else plain(value, 2 if value < 10 else 0)) + (f', age {plain(when, 1)}' if not isinstance(when, str) else f', {when} visit' if when == 'first' else f', {when}')
    out += table(['Person', 'Change', 'Test', 'First', 'Last'], [[f'[{i}]({PAGE}#/person/{i})', star(people[i]['protein_change']), name, says(*first), says(*last)] for i, name, first, last in twice])
    out += ['', f"The first {word(len(kids))} are siblings ({link(home[0][0].rsplit('-', 1)[0], papers[home[0][0].rsplit('-', 1)[0]])}). In all of them the response of the median nerve ended lower, at {min(shrunk):.0f}% to {max(shrunk):.0f}% of its first size, and the tibial nerve stopped responding. "
            f"Their speeds moved by a few m/s in both directions. The youngest was {plain(baby[0] * 12, 0)} months old at the first test, when the speed of healthy nerves is still low: it reaches adult values at one to two years of age ({NORMAL}), so the rise from {plain(baby[1])} m/s is no surprise. The child with L94F had a better score a year later. This is too little to say how fast the disease moves.", '', '## How it was worked out', '',
            '- **Who is in it.** People with signs of the disease, a result, an age at the test and an age when the disease began. Each person counts once, with one examination. Where a paper gives a range for the age when it began, the middle is used. '
            f'Results that a paper gives in words or as a range are left out ({many(len(vague), "person", "people")}).',
            '- **People from different families.** For every pair, the one who has had the disease longer has the worse result, the better one, or the same, which counts as half. This is the concordance index, or (Somers’ D + 1) / 2. Every two families weigh the same, however many people they hold, so a large family cannot decide the answer.',
            '- **People with the same gene change**, related or not, are counted the same way, but every pair of people weighs the same.',
            f'- **The 95% range** comes from {DRAWS:,} samples of families, drawn with replacement. With so few families it would be too narrow, so it is widened ([Hesterberg 2015](https://pmc.ncbi.nlm.nih.gov/articles/PMC4784504/)). In made-up results for the same families, with and without a link to the years, it held the right answer in 94 to 98 of 100 tries.',
            '- **Ten more years.** The middle one of the slopes between two people of different families (Theil and Sen).',
            '- **Two of the nine parts of the CMTNSv2** are nerve test results themselves.', '',
            'The code is in [`tools/make_answers.py`](../tools/make_answers.py). [`examples/over-time.py`](../examples/over-time.py) works out the first table from the public files with other tools, and tries the ranges on made-up data.', '', MADE]
    return out


def answers_page():
    return ['# Answers from the data', '', 'Questions that matter for research on CMT2E, answered from the people in these papers. Each answer says how sure it is and what could be done with it.', '', WARNING, '',
            '## [Which test results are worse in people who have had it longer?](OVER_TIME.md)', '', over_time_page()[2], '', MADE]


PAGES = {'ANSWERS.md': answers_page, 'OVER_TIME.md': over_time_page}


def build(): return {name: '\n'.join(page()).rstrip('\n') + '\n' for name, page in PAGES.items()}
def charts(): return {name + '.svg': draw() for name, draw in FIGURES.items()}


if __name__ == '__main__':
    for name, text in build().items(): save('summaries/' + name, text.split('\n')); print(f"summaries/{name}: {text.count(chr(10))} lines")
    for name, drawing in charts().items():
        with open(os.path.join(ROOT, 'summaries', 'figures', name), 'w', encoding='utf-8') as f: f.write(drawing)
