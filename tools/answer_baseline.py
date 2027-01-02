"""Is there a baseline for a trial? BASELINE.md and its chart, by way of make_answers.py. What a value is, and who has one, stands in trial.py."""
import collections
from answering import ORANGE, holds, made
from common import data, plain, read, short, star, url
from make_figures import BLUE, GREY, SOFT, Drawing
from make_summaries import PAGE, WARNING, table, word
from trial import TOGETHER, again, first_ages, ill, in_groups, measures, middle, of, size, summary

MADE = made('answer_baseline.py')
years = lambda a: f'{round(a * 12)} months' if a < 2 else plain(a, 1)


def swarm(xs, near, taken=()):
    """How far above or below the line each dot stands, so that no two dots touch."""
    out, placed = [], list(taken)
    for x in xs:
        k = next(k for k in (s * n for n in range(99) for s in ((1,) if not n else (1, -1))) if all((x - a) ** 2 + (k * near / 2 - b) ** 2 >= near * near * .98 for a, b in placed)); placed.append((x, k * near / 2)); out.append(k * near / 2)
    return out


def baseline_chart(page=False, narrow=False):
    """One row for each measure and one dot for each person, at the age of the first test."""
    S, P = summary(), {p['record_id']: p for p in ill()}; none = [s for s in S if not s['people'] and s['m']['named_there'] == 'yes']
    W, left, right, r = (360, 4, 322, 3.4) if narrow else (1000, 318, 850, 4.2); near = 2 * r + .9; top = 0 if page else 34; X = lambda a: left + a / 80 * (right - left); untold = right + (20 if narrow else 38)   # untold: where those stand whose age is not given
    d = Drawing(W, 10, 'Who has a published value, and at what age?', f"{len([s for s in S if s['m']['named_there'] == 'yes'])} measures named in recommendations for trials in CMT, and {len(S) - len([s for s in S if s['m']['named_there'] == 'yes'])} other scores. In the {len(read_here())} papers read here, nobody with an NEFL change has a value for {len(none)} of them.", page)
    bold = lambda y, words: d.add('text', text=words, x=0, y=y, class_='ink', style='font-weight:650'); lanes = []; y = top + (72 if narrow else 66); group = ''
    for s in S:   # first how tall each row is
        m, some = s['m'], of(s['m']['measure']); ages, when = {}, {}
        for v in some:
            if v.age is not None: ages.setdefault(v.person, set()).add(v.age)
            if v.age is not None: when[v.person, v.age] = f'{v.what}, {v.value}' if m['measure'] == 'loss' else f"first steps at {years(v.age)}{'' if v.age < 2 else ' years'}" if m['measure'] == 'milestones' else f"{years(v.age)}{'' if v.age < 2 else ' years'} old {'at the test' if v.age_is_of == 'the test' else 'when examined'}"
        ageless = [i for i in s['people'] if i not in ages]
        twice = sorted((i for i in ages if i in s['again']), key=lambda i: min(ages[i])); once = sorted((i for i in ages if i not in s['again']), key=lambda i: (min(ages[i]), i)); at = {}
        taken = []
        for k, i in enumerate(twice): at[i] = (k - (len(twice) - 1) / 2) * near * 1.15; taken += [(X(a), at[i]) for a in ages[i]]
        at |= dict(zip(once, swarm([X(min(ages[i])) for i in once], near, taken))) | dict(zip(ageless, swarm([untold] * len(ageless), near))); reach = max([abs(k) for k in at.values()] + [0]) + r
        lanes.append((s, m, ages, twice, at, reach, when))
    start = y; body = []; child = next(s['people'] for s in S if s['m']['measure'] == 'balance')
    for s, m, ages, twice, at, reach, when in lanes:
        if m['group'] != group: group = m['group']; scaled = narrow and any(x['people'] for x in S if x['m']['group'] == group); body.append(('group', y, group, scaled)); y += 46 if scaled else 30   # on a phone the ages stand above each group, as the top of the chart is far away
        tall = (22 if not s['people'] else 24 + 2 * reach + 4) if narrow else max(25, 2 * reach + 9); body.append(('row', y, tall, s, m, ages, twice, at, reach, when)); y += tall
    end = y + 4
    if not narrow:
        d.add('rect', x=X(0), y=start + 7, width=X(18) - X(0), height=end - start - 7, fill='#f3f7fb')
        for a in range(0, 81, 10): d.line(X(a), start + 7, X(a), end); d.text(X(a), start - 2, str(a), 'number', 'middle')
        d.text(X(0), start - 20, 'Age in years. Shaded: under 18'); d.text(untold, start - 20, 'Age not', 'number', 'middle'); d.text(untold, start - 2, 'given', 'number', 'middle'); d.text(W, start - 2, 'People', anchor='end')
    # what the marks mean
    k = top + 9; d.dot(r + 1, k, r); x = 2 * r + 8; d.text(x, k + 4.5, 'one person, at the first test'); x += 196
    if narrow: k += 20; x = 0
    d.line(x + r, k, x + r + 26, k, None, stroke=ORANGE, stroke_width=2); d.dot(x + r, k, r, ORANGE); d.dot(x + r + 26, k, r, ORANGE); d.text(x + 2 * r + 34, k + 4.5, 'the same person, tested again a year or more later')
    if narrow: d.text(0, k + 24, 'From left to right: the age, from 0 to 80 years. Shaded: under 18.', 'number'); d.text(0, k + 38, 'At the far right: age not given.', 'number')
    for what, y, *more in body:
        if what == 'group':
            d.line(0, y + 7, W, y + 7); bold(y + 24, more[0])
            if more[1]: [d.text(X(a), y + 43, str(a), 'number', 'middle' if a else 'start') for a in range(0, 81, 20)]
            continue
        tall, s, m, ages, twice, at, reach, when = more; n = len(s['people']); line = y + (20 + reach + 2 if narrow else tall / 2); words = y + 15 if narrow else line + 4.5
        d.text(0, words, m['name'], 'ink', go='baseline?at=which-papers-have-the-values' if page and n else None, note=m['what_it_is'] + '.' if page else None); d.text(W, words, str(n) if n else 'nobody', 'ink' if n else None, 'end')
        if not n:
            if not narrow: d.line(left, line, right, line, None, stroke='#c6ced5', stroke_width=1.3, stroke_dasharray='2 5')
            continue
        if narrow: d.add('rect', x=X(0), y=line - reach - 1, width=X(18) - X(0), height=2 * reach + 2, fill='#eaf1f9'); [d.line(X(a), line - 3, X(a), line + 3) for a in range(0, 81, 20)]
        d.line(left, line, right, line)
        for i in twice: d.line(X(min(ages[i])), line + at[i], X(max(ages[i])), line + at[i], None, stroke=ORANGE, stroke_width=2)
        for i in sorted(at, key=lambda i: (i in twice, min(ages.get(i, [99])))):
            for a in sorted(ages.get(i, [None]), key=lambda a: a or 0): d.dot(untold if a is None else X(a), line + at[i], r, ORANGE if i in twice else BLUE, note=f"{P[i]['protein_change'] if P[i]['protein_change'] != 'NR' else 'Change not named'}, {'age not given' if a is None else when[i, a]}. {P[i]['paper']}, {i}", go='person/' + i)
        if s['people'] == child and not narrow: d.text(X(max(ages[child[0]])) + 12, line + 4, 'one child, as a part of the CMTPedS', 'number')
    d.height = end + 6; return d.svg()

# ---------------------------------------------------------------- the page
FRAMEWORK = '[Abrams 2026](https://pmc.ncbi.nlm.nih.gov/articles/PMC13438117/)'
MUL = '32979786'   # Mul 2020, the paper with nearly everyone who carries T88P
LARGEST = 'PMC8830812'   # Kim 2022, the paper with the most values
read_here = lambda: {p['source_id'] for p in data('individuals')}   # the papers that describe people
left_out = lambda: len(read('screening', 'not-included.csv'))
NERVES = (('ulnar CMAP', 'Ulnar nerve, moves the hand'), ('median CMAP', 'Median nerve, moves the hand'), ('tibial CMAP', 'Tibial nerve, moves the foot'), ('peroneal CMAP', 'Peroneal nerve, moves the foot'), ('ulnar SNAP', 'Ulnar nerve, feeling in the hand'), ('median SNAP', 'Median nerve, feeling in the hand'), ('sural SNAP', 'Sural nerve, feeling in the foot'))


def paper_names(): return {s['source_id']: f"[{short(s)}]({url(s['source_id'])})" for s in data('sources')}
def span(ages): return 'NR' if not ages else years(min(ages)) if min(ages) == max(ages) else f'{years(min(ages))} to {plain(max(ages), 1)}'
def ages_cell(s): return '–' if not s['people'] else 'not given' if not s['told'] else span(s['told']) if len(s['told']) < 4 else f"{plain(middle(s['told']), 1)} ({span(s['told'])})"


def by_nerve():
    """For each nerve the people whose response was measured, at the first test, and in whom none came back."""
    out = {}
    for nerve, _ in NERVES:
        first = collections.defaultdict(list)
        for v in of('nerves'):
            if nerve in v.parts: first[v.person].append(v)
        for i, some in first.items(): young = min((v.age for v in some if v.age is not None), default=None); first[i] = [v for v in some if v.age == young]
        silent = {i for i, some in first.items() if all(v.nothing for v in some)}; child = {i for i, some in first.items() if some[0].age is not None and some[0].age < 18}; grown = {i for i, some in first.items() if some[0].age is not None and some[0].age >= 18}
        out[nerve] = {'people': set(first), 'silent': silent, 'child': child, 'grown': grown}
    return out


def to_compare():
    """Who could stand in a comparison group: the people of whom more and more is on record."""
    P, of_ = {p['record_id']: p for p in ill()}, {s['m']['measure']: set(s['people']) for s in summary()}
    age, walk = {i for i, p in P.items() if p['age_at_exam_years'] != 'NR'}, {i for i, p in P.items() if p['walking'] not in ('NR', '')}; steps = [('Everyone with signs of the disease', set(P)), ('The age when they were seen', age), ('and how they walk', age & walk)]
    for words, key in (('and the CMT neuropathy score', 'cmtns'), ('and the size of nerve responses', 'nerves'), ('and strength', 'strength')): steps.append((words, steps[-1][1] & of_[key]))
    return steps


def nearest():
    """What else the papers have on a measure, where few people or none have a value. And the people behind it."""
    P = {p['record_id']: p for p in ill()}; few = lambda key: {v.person for v in of(key)}; talk = lambda key: next(m['mentioned_in'] for m in measures() if m['measure'] == key).split('; '); names = paper_names(); W = lambda n: word(n).capitalize()
    fat = collections.defaultdict(set); before = {r['record_id'] for r in data('walking') if r['fact'] == 'an aid since' and r['age_years'] != 'NR'} & set(P) - few('loss')   # help that a child needed before it walked alone
    for r in data('imaging'):
        if 'Goutallier' in r['measure'] and r['record_id'] in P: fat[r['record_id']].add(float(r['age_at_scan_years']))
    who = {'fat': fat, 'scan in words': {i for i, p in P.items() if p['muscle_mri'] == 'in words'}, 'steps': {r['record_id'] for r in data('strength') if r['scale'] != 'MRC, 0 to 5'} & set(P), 'nerves': {r['record_id'] for r in data('electrophysiology') if r['measure'] in ('CMAP', 'SNAP')} & set(P) - few('nerves'), 'romberg': {i for i, p in P.items() if p['romberg_sign'] == 'yes'},
           'walks': {i for i, p in P.items() if p['walking'] not in ('NR', '')}, 'loss': {r['record_id'] for r in data('walking') if r['fact'] in ('an aid since', 'a wheelchair since')} & set(P) - few('loss') - before, 'before': before, 'milestones': {r['record_id'] for r in data('walking') if r['fact'] == 'first steps'} & set(P) - few('milestones')}
    n = {k: len(x) for k, x in who.items()}
    return {'fom': f"Nothing. {W(len(talk('fom')))} papers mention it and give no result", 'inf': 'Nothing', 'peds': 'Nothing', 'strength': 'No force measured with a device, outside the CMTPedS', 'balance': f"{n['romberg']} people swayed or fell with their eyes closed (Romberg sign)", 'mobility': f"How {n['walks']} people walk, in words or on the FDS",
            'nerves': f"{n['nerves']} more people, only in words", 'hi': f"Nothing. {names[talk('hi')[0]]} writes that future studies should use it", 'daily': f"Nothing. {W(len(talk('daily')))} papers mention quality of life or daily activities, and give no score", 'loss': f"{n['loss']} more people, only in words. {W(n['before'])} child needed help before it walked alone", 'milestones': f"{n['milestones']} more people, only in words",
            'nfl': '9 people, as a group', 'fat': f"{n['fat']} people with fat graded by eye from 0 to 4, {word(sum(len(a) > 1 for a in fat.values()))} of them twice. {W(n['scan in words'])} more {'person' if n['scan in words'] == 1 else 'people'}, only in words", 'sensors': 'Nothing'}, who


def grouped_rows():
    """What papers print for a group only. One row for each paper and measure."""
    names = paper_names(); rows = []
    for some in in_groups().values():
        for g in some:
            if g['statistic'] == 'each value': continue
            out = f"{g['statistic']} {g['value']}" + (f" ± {g['spread']}" if g['statistic'] == 'mean' and g['spread'] != 'NR' else '') + (f" ({g['low']} to {g['high']})" if g['low'] != 'NR' else '') + f" {g['unit'].replace('uV', 'µV')}"
            rows.append((names[g['source_id']], int(g['people']), g['measure'].split(' (CMT')[0].split(' (functional')[0], out))
    return sorted(rows, key=lambda r: (r[0], r[2]))


def bear_out(S, N, who):
    """The words of this page are written by hand. This stops the build when new data no longer bear them out."""
    s, P = {x['m']['measure']: x for x in S}, {p['record_id']: p for p in ill()}; named = [x for x in S if x['m']['named_there'] == 'yes']; again_ = {i for x in S for i in x['again']}; top = collections.Counter(p['protein_change'] for p in P.values()).most_common(1)[0][0]; few = lambda some: len(some) == 1
    holds('BASELINE.md', {
        'of the 16 measures six have nobody and six rest on one or two people': len(named) == 16 and sum(not x['people'] for x in named) == 6 and sorted(k for k in s if 0 < len(s[k]['people']) < 3) == ['arms', 'balance', 'legs', 'loss', 'mobility', 'peds'],
        'only strength and nerve responses were measured in more than a few people': {k for k in s if s[k]['m']['named_there'] == 'yes' and len(s[k]['people']) > 6} == {'strength', 'nerves'},
        'the parts of the score for children come from one child': few(set().union(*(s[k]['people'] for k in ('arms', 'legs', 'balance', 'mobility')))),
        'six people were tested again, five of them with both copies cut short': len(again_) == 6 and sum(P[i]['zygosity'] == 'homozygous' and P[i]['consequence'] in ('nonsense', 'frameshift', 'splice site') for i in again_) == 5,
        'the sixth is a child with L94F, and the score went from 32 to 26': [P[i]['protein_change'] for i in again_ if P[i]['zygosity'] != 'homozygous'] == ['L94F'] and [v.number for v in of('peds') if v.person in again_] == [32, 26],
        'of the six only the child with L94F has a paper that does not say how many copies are altered': [P[i]['zygosity'] for i in again_ if P[i]['zygosity'] != 'homozygous'] == ['NR'],
        'nearly everyone with T88P comes from one paper': (t := collections.Counter(p['source_id'] for p in P.values() if p['protein_change'] == 'T88P')).most_common(1)[0] == (MUL, sum(t.values()) - 1),
        'two of the three people with L97I have a second change in the same copy': sum(P[i]['second_variant_id'] != 'NR' for i in s['nfl']['people']) == 2,
        'one child needed help before it walked alone': len(who['before']) == 1,
        'strength was graded by hand in all but one': {v.person for v in of('strength') if v.table != 'strength'} == set(s['peds']['again']),
        'the largest paper is Kim 2022, and nobody in it carries N98S or T88P': {s[k]['papers'].most_common(1)[0][0] for k in ('strength', 'nerves', 'cmtns', 'fds')} == {LARGEST} and not {P[i]['protein_change'] for i in P if P[i]['source_id'] == LARGEST} & {'N98S', 'T88P'},
        'the most common gene change is T88P and has no value of any measure': top == 'T88P' and not any(x['changes'].get('T88P') for x in S),
        'the nerves that move the hand nearly always answered, and those of the foot often did not': all(len(N[n]['silent']) <= .07 * len(N[n]['people']) for n in ('ulnar CMAP', 'median CMAP')) and len(N['peroneal CMAP']['silent']) > .4 * len(N['peroneal CMAP']['people']) and all(len(N[n]['silent']) > .5 * len(N[n]['people']) for n in ('ulnar SNAP', 'median SNAP', 'sural SNAP')),
        'under 18 the peroneal nerve mostly answered': len(N['peroneal CMAP']['silent'] & N['peroneal CMAP']['child']) < .25 * len(N['peroneal CMAP']['child']),
        'nine people were measured in a group for the blood test, and three one by one, all with L97I': {int(g['people']) for g in in_groups()['nfl']} == {9} and len(s['nfl']['people']) == 3 and set(s['nfl']['changes']) == {'L97I'},
        'two people had their muscles scanned twice': sum(len(a) > 1 for a in who['fat'].values()) == 2})


def probable():
    """The pairs of records that are probably one person, in the words of data/duplicates.csv. Only the sure ones count once."""
    P = {p['record_id'] for p in ill()}; return [(a, b) for d in data('duplicates') if 'probably the same person' in d['verdict'] for a, b in [(d['first_records'], d['second_records'])] if {a, b} <= P]


def one(people):
    """These people, if each probable pair were one person."""
    first = {b: a for a, b in probable()}; return {first.get(i, i) for i in people}


def wider():
    """The people with a nerve that counts as silent only because the paper speaks of several nerves at once, or has no speed of it."""
    named = {(r['record_id'], f"{r['nerve']} {r['measure']}") for r in data('electrophysiology') if r['measure'] in ('CMAP', 'SNAP') and r['nerve'] not in TOGETHER and (r['no_response'] == 'yes' or size(r) is not None)}
    return {v.person for v in of('nerves') for t in v.parts if t in dict(NERVES) and (v.person, t) not in named}


def baseline_page():
    S = summary(); s, P, names, N, steps = {x['m']['measure']: x for x in S}, {p['record_id']: p for p in ill()}, paper_names(), by_nerve(), to_compare(); near, who = nearest(); bear_out(S, N, who)
    n = {k: len(x['people']) for k, x in s.items()}; kim = {k: s[k]['papers'][LARGEST] for k in s}; child = lambda k: sum(a < 18 for a in s[k]['told']); some = set().union(*(x['people'] for x in S)); changes = collections.Counter(p['protein_change'] for p in P.values() if p['protein_change'] != 'NR')
    graded = {v.person for v in of('strength') if v.unit == 'grade (MRC, 0 to 5)'}; course = collections.defaultdict(list)   # the four children of one family, and the response of their median nerve
    for v in of('nerves'):
        if 'median CMAP' in v.parts and v.person in s['nerves']['again'] and v.person.startswith('PMC4439312'): course[v.person].append((v.age, v.number))
    first, last, gap = [min(m)[1] for m in course.values()], [max(m)[1] for m in course.values()], [max(m)[0] - min(m)[0] for m in course.values()]; between = lambda x: f'{plain(min(x), 1)} to {plain(max(x), 1)}'
    of_ = lambda nerve: f"{len(N[nerve]['silent'])} of {len(N[nerve]['people'])}"; young = f"{len(N['peroneal CMAP']['silent'] & N['peroneal CMAP']['child'])} of {len(N['peroneal CMAP']['child'])}"; hand = N['ulnar CMAP']
    behind = lambda m: f"[{m['name']}](https://pubmed.ncbi.nlm.nih.gov/{m['described_in']}/)" if m['described_in'] != 'NR' else m['name']
    out = ['# Is there a baseline for a trial?', '',
           f"Not yet. A 2026 paper with recommendations for trials in CMT ({FRAMEWORK}) names 16 kinds of measure. For six of them, the {len(read_here())} papers read here have no value for anyone with an NEFL change. For six more, only one or two people have one. Strength ({n['strength']} people) and the size of nerve responses ({n['nerves']} people) are the only ones that were measured in more than a few, and nearly all of these people were tested once.", '',
           f"{left_out()} more papers belong here and could not be used, most of them because of their rights. So this page says what {len(read_here())} papers hold, and not all that was ever measured.", '',
           WARNING, '', '![Who has a published value, and at what age?](figures/baseline.svg)', '',
           'A baseline is what a measure says before a treatment begins, and how it changes without one. A trial needs it to know how many people to ask, and to tell a real effect from chance.', '',
           '## What it means for a study', '',
           f"- **These papers do not show how fast the disease moves.** Only six people were tested again after a year or more. Five of them have both copies of the gene cut short, the rarer form of the disease. The sixth is a child with L94F, whose score on the scale for children (CMTPedS) went from 32 to 26 in a year. Less is better there, and the 20 children of the same study, with several types of CMT, got worse by 1.0 ± 3.4 points on average ({names['PMC13227709']}). Apart from this child, whose paper does not say how many copies are altered, nobody with one altered copy was tested twice with any of these measures.",
           f"- **The longest course is that of one family.** Four children with E210\\* in both copies had their nerves tested over {plain(min(gap), 0)} to {plain(max(gap), 0)} years. The response of the median nerve was {between(first)} mV at first and {between(last)} mV at the last test ({names['PMC4439312']}).",
           f"- **In the foot, nerves often no longer answer.** The peroneal nerve gave no response in {of_('peroneal CMAP')} people, and the sural nerve, which is for feeling, in {of_('sural SNAP')}. Such a test cannot show that someone gets worse. In the hand, the ulnar nerve still moved a muscle in {len(hand['people']) - len(hand['silent'])} of {len(hand['people'])} people. Under 18, the peroneal nerve was silent in only {young}.",
           f"- **Strength was graded by hand, and mostly in a few steps.** {len(graded)} people have grades from 0 to 5 for single muscles. {len(who['steps'])} more, {sum(P[i]['source_id'] == LARGEST for i in who['steps'])} of them from {names[LARGEST]}, have only steps that the paper made of these grades: no weakness, grade 4, below grade 4, or weak up to the thigh or the upper arm. No paper prints a force that was measured with a device. One child has it as points within the scale for children.",
           f"- **Much of it comes from one paper.** {names[LARGEST]}, from South Korea, has {kim['strength']} of the {n['strength']} people with strength, {kim['nerves']} of the {n['nerves']} with nerve responses, {kim['cmtns']} of the {n['cmtns']} with a CMT neuropathy score (CMTNS) and {kim['fds']} of the {n['fds']} on the functional disability scale (FDS). Nobody in it carries N98S or T88P.",
           f"- **Few of them were children.** The recommendations see a strong case for treating early. Of the people with a known age, {child('strength')} of {len(s['strength']['told'])} were under 18 when their strength was tested, and {child('nerves')} of {len(s['nerves']['told'])} when their nerves were.",
           f"- **For the change that most people here carry there is nothing.** {changes['T88P']} people carry T88P, {changes['T88P'] - 1} of them from one paper ({names[MUL]}). No paper gives a value of any of these measures for one of them.",
           f"- **Neurofilament light is not a sure marker here.** It is the protein that NEFL makes. Three people with L97I, two of them with a second change in the same copy, had high values for their age ({names['PMC13100818']}). Nine others were not higher as a group than healthy people, and one reason may be that the test does not catch a changed protein ({names['34851050']}). The two papers used different tests, so their numbers cannot be set side by side.", '',
           '## The table to cite', '', f"Each of the {len(P)} people with signs of the disease counts once. A value is a number, or a step on a fixed scale, that a paper prints for one person. The age is the one at the first test. For a lost ability and a milestone it is the age when that happened. The last three rows are scores that the recommendations do not name.", '']
    rows = []
    for x in S:
        told = bool(x['people']); rows.append([behind(x['m']), len(x['people']), len(x['families']) if told else '–', len(x['changes']) if told else '–', ages_cell(x), sum(a < 18 for a in x['told']) if x['told'] else '–', len(x['again']) if told else '–', len(x['papers']) if told else '–'])
    out += table(['Measure', 'People', 'Families', 'Gene changes', 'Age in years: middle (youngest to oldest)', 'Under 18', 'Tested again a year or more later', 'Papers'], rows, ('People', 'Families', 'Gene changes', 'Under 18', 'Tested again a year or more later', 'Papers'))
    out += ['', f"{len(some)} of the {len(P)} people have at least one value. The table is in [`data/baseline.csv`](../data/baseline.csv). Every single value, with the words of its paper, is in [`data/baseline_values.csv`](../data/baseline_values.csv). To choose a gene change, an age or a way of walking, and to see who is left, open [How many people on record would fit a study?]({PAGE}#/fit).", '',
            '## Nerve by nerve', '', f"In how many people a nerve gave no response at the first test. What is silent already cannot show a loss. For {len(wider())} people the paper speaks of several nerves at once, as in “all sensory nerves were nonresponsive”, or has no speed because nothing came back. That counts for each such nerve. Where a paper gives no age, the person is only in the first two columns.", '']
    silent = lambda x, k: f"{len(x['silent'] & x[k])} of {len(x[k])}"
    out += table(['Nerve', 'People', 'No response', 'Under 18', '18 or older'], [[f"[{words}]({PAGE}#/fit?measure={nerve.lower().replace(' ', '-')})", len(x['people']), len(x['silent']), silent(x, 'child'), silent(x, 'grown')] for nerve, words in NERVES for x in (N[nerve],)], ('People', 'No response', 'Under 18', '18 or older'))
    brief = {'peds': 'CMTPedS', 'strength': 'Strength', 'nerves': 'Nerve responses', 'loss': 'Ability lost', 'milestones': 'Milestone', 'nfl': 'NfL', 'cmtns': 'CMTNS', 'cmtes': 'CMTES', 'fds': 'FDS'}
    out += ['', '## By gene change', '', 'How many people have a value. These are the changes that at least six people carry.', '']
    out += table(['Gene change', 'People'] + list(brief.values()), [[f"[{star(c)}]({PAGE}#/change/{c.replace('*', '%2A')})", k] + [s[m]['changes'].get(c, 0) for m in brief] for c, k in changes.most_common() if k >= 6], ['People'] + list(brief.values()))
    out += ['', '## To compare with people in a trial', '', 'A trial can do without a placebo group when it is set against people from earlier records. The recommendations allow that where the course of a disease is well known, and lean toward a placebo group where little is known. Such a trial mostly convinces only when the effect is large, they say, and people with another type of CMT may serve as well if the disease takes a similar course. The people from earlier records should match in age, in the starting value of the main measure, in disability, and in the care and medicines they had. This is how many people here have that on record:', '']
    out += table(['On record', 'People', 'Families', 'Of these from Kim 2022'], [[words, len(w), len({P[i]['family_key'] for i in w}), sum(P[i]['source_id'] == LARGEST for i in w)] for words, w in steps], ('People', 'Families', 'Of these from Kim 2022'))
    out += ['', 'This dataset does not record medicines. Help such as braces is named for some people, mostly without a date.', '',
            '## What would close the gap', '',
            f"- **Results that clinics may already have.** {names['PMC4516002']}, from a natural history study in several countries, counts 11 people with an NEFL change. The Italian register had 12 ({names['37170966']}). The change in their scores from one year to the next, printed for the group or for each person, would be the first for this gene.",
            f"- **A second visit.** One paper gives a CMT neuropathy score for {kim['cmtns']} people, each once. The same score again would tell more about change than all papers so far.",
            f"- **The measures made for trials, at the first visit.** A paper on a new person could give the CMT-FOM, the CMTPedS or the CMTInfS, and the CMT-HI. [The form for a new person]({PAGE}#/contribute) has a place for each.",
            f"- **Numbers in place of words.** For {len(who['nerves'])} people the papers say only that the responses were small or missing, and for {len(who['loss'])} only that they came to need help.", '',
            '## What counts as a value, and what comes nearest', '', 'The recommendations set no list of required measures. The 16 are the ones that their text names, as we read it. The names in this table are ours.', '']
    out += table(['Measure', 'What counts here', 'What else the papers have'], [[f"**{x['m']['name']}.** {x['m']['what_it_is']}", x['m']['what_counts'], near.get(x['m']['measure'], '–')] for x in S])
    out += ['', 'The text also names the protein PMP22, which belongs to another type of CMT, and what a new gene makes after gene therapy. Neither applies here. It cites articles on the CMTNS and the CMTES, and does not name these scores itself.', '',
            '## Measured in a group only', '', 'These results belong to no single person, so they are not in the numbers above. Some of these people may be counted there as well.', '']
    out += table(['Paper', 'People', 'Measure', 'Result'], [list(r) for r in grouped_rows()], ('People',))
    out += ['', '## Which papers have the values', '']
    out += table(['Measure', 'Papers, with the number of people'], [[x['m']['name'], ', '.join(f'{names[i]} ({k})' for i, k in x['papers'].most_common())] for x in S if x['people']])
    at_exam = [i for i, a in s['nerves']['ages'].items() if a is not None and i not in s['nerves']['own']]
    out += ['', '## How sure can we be?', '',
            f"- **“Nobody” means nobody in these papers.** {left_out()} more papers could not be used. What clinics and registers hold unpublished was not looked at.",
            f"- **We searched for the names of the measures** in all {len({p['source_id'] for p in data('individuals')})} papers with people, and in their supplements where these could be used. Which papers name one stands in [`tools/maps/framework.csv`](../tools/maps/framework.csv).",
            f"- **Not every age is the one at the test.** For {len(at_exam)} of the {len(s['nerves']['told'])} people with nerve responses and a known age, the paper gives only the age at the examination, so that one is used.",
            f"- **Grades of strength are not all alike.** For {len(who['steps'])} people the papers print steps that they made from the usual grades of 0 to 5.",
            f"- **A person may stand in two papers.** Where two papers surely describe one person, the person counts once. {word(len(probable())).capitalize()} more pairs are probably one person each, and count twice here. If they are, {len(one(s['strength']['people']))} people have a value for strength, and {len(one(some))} of {len(one(P))} have any.",
            '- **AI read the papers.** Each value stands beside the words it came from, so anyone can check it.', '', MADE]
    return out


if __name__ == '__main__':
    import sys
    for name, how in (('wide', {}), ('narrow', {'narrow': True})):
        with open(f'{sys.argv[1]}/{name}.svg', 'w', encoding='utf-8') as f: f.write(baseline_chart(**how))
