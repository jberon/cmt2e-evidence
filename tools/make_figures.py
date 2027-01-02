"""Draw the figures in summaries/figures/ from data/. The web page uses the same drawings, with a note on each mark.

Run after make_variant_tables.py. Each function returns one SVG drawing as text. Only values in data/ are drawn: a mark is a
person, or a group of people that a paper tested. Nothing is smoothed, fitted or filled in.

page=True draws for the web page, where the page itself shows the title. narrow=True draws the same marks for a phone.
"""
import collections, math, os, statistics, textwrap
from html import escape
from common import ROOT, data, number, plain, read, short

INK, SOFT, GRID, AXIS, BLUE, GREY = '#16222e', '#5b6875', '#e6e9ec', '#bcc4cb', '#2370cd', '#8896a4'
# One hue from dark to light, checked for colour-blind readers and against white. The lightest is too pale to stand on white by itself, so it gets an edge.
ONSET = {'under 2': ('#092a5a', 'before age 2'), '2 to 9': ('#1c5ab0', 'at 2 to 9'), '10 to 19': ('#3f8ae0', 'at 10 to 19'), '20 or over': ('#84b9f3', 'at 20 or later')}
EDGED = {'#84b9f3': '#3f7fd0', 'none': GREY, '#fff': GREY}
STYLE = ('svg.fig{font-family:system-ui,-apple-system,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif;font-size:13px;background:#fff}'
         f'svg.fig text{{fill:{SOFT}}}svg.fig .ink{{fill:{INK}}}svg.fig .title{{fill:{INK};font-size:17px;font-weight:600}}'
         f'svg.fig .rule{{stroke:{GRID};stroke-width:1}}svg.fig .axis{{stroke:{AXIS};stroke-width:1}}svg.fig .dot{{stroke:#fff;stroke-width:1.5}}'
         f'svg.fig .number{{font-size:11px}}svg.fig .record{{fill:{BLUE};font-weight:600}}'
         f'svg.fig .limit{{stroke:{SOFT};stroke-width:1.5;stroke-dasharray:6 4}}')

edge = lambda fill: {'style': f'stroke:{EDGED[fill]};stroke-width:1.5'} if fill in EDGED else {}


class Drawing:
    """Collects the parts of one SVG. With page=True each mark carries its note for the web page; otherwise it has a title."""

    def __init__(self, width, height, title, about, page, sized=False):
        self.width, self.height, self.page, self.sized, self.parts = width, height, page, sized, []
        self.title, self.about = title, about
        if not page: self.text(0, 16, title, 'title')

    def add(self, tag, note=None, go=None, text=None, **a):
        attrs = ''.join(f' {k.rstrip("_").replace("_", "-")}="{escape(str(v if not isinstance(v, float) else round(v, 1)))}"' for k, v in a.items() if v is not None)
        inside = escape(text) if text is not None else ''
        if note and self.page: attrs += f' data-tip="{escape(note)}"'
        elif note: inside += f'<title>{escape(note)}</title>'
        if go and self.page: attrs += f' data-go="{escape(go)}"'
        self.parts.append(f'<{tag}{attrs}>{inside}</{tag}>' if inside else f'<{tag}{attrs}/>')

    def text(self, x, y, words, cls=None, anchor=None, **a): self.add('text', text=words, x=x, y=y, class_=cls, text_anchor=anchor, **a)
    def line(self, x1, y1, x2, y2, cls='rule', **a): self.add('line', x1=x1, y1=y1, x2=x2, y2=y2, class_=cls, **a)
    def dot(self, x, y, r=4.5, fill=BLUE, note=None, go=None, **a): self.add('circle', cx=x, cy=y, r=r, fill=fill, class_='dot', note=note, go=go, **a)

    def svg(self):
        style = '' if self.page else f'<style>{STYLE}</style><rect width="100%" height="100%" fill="#fff"/>'
        pad = 0 if self.page else 16
        size = f'width="{self.width + 2 * pad:.0f}" height="{self.height + 2 * pad:.0f}" ' + (f'style="--wide:{self.width + 2 * pad:.0f}px" ' if self.page else '') if self.sized else ''  # without a size a drawing is as wide as the page
        return (f'<svg xmlns="http://www.w3.org/2000/svg" class="fig" role="img" aria-label="{escape(self.title + ". " + self.about)}" '
                f'{size}viewBox="{-pad} {-pad} {self.width + 2 * pad:.7g} {self.height + 2 * pad:.7g}">{style.replace("<rect ", f"<rect x=\"{-pad}\" y=\"{-pad}\" ")}{"".join(self.parts)}</svg>\n')


def cells(rows, key):
    out = collections.defaultdict(list)
    for r in rows: out[r[key]].append(r)
    return out


def apart(wanted, step):
    """The places nearest to the wanted ones, in the same order and with at least one step between neighbours (least squares)."""
    blocks = []
    for i, x in enumerate(wanted):
        blocks.append([x - i * step, 1])
        while len(blocks) > 1 and blocks[-2][0] > blocks[-1][0]:
            v, n = blocks.pop(); blocks[-1] = [(blocks[-1][0] * blocks[-1][1] + v * n) / (blocks[-1][1] + n), blocks[-1][1] + n]
    return [v + i * step for i, v in enumerate(v for v, n in blocks for _ in range(n))]


def began(p):
    a, b = p['onset_min_years'], p['onset_max_years']
    return {'NR': 'age when it began not given', 'word': f"only a word for when it began ({p['onset_group'].removesuffix(', age not given')})", 'one age': f'began at {a}', 'range': f'began between {a} and {b}'}[p['onset_known_as']]


def about(p):
    return f"{p['protein_change']}: {began(p)}. {p['paper']}, {p['record_id']}"


def mostly_spastic():
    """One sentence for every chart of ages: the gene changes in which most of the ages are those of spastic paraplegia, not of a nerve disease."""
    given = cells([p for p in data('analysis') if p['count_this_person'] == 'yes' and p['onset_min_years'] != 'NR' and p['protein_change'] != 'NR'], 'protein_change')
    return f"In most people with {' or '.join(c for c, ps in given.items() if len(ps) >= 3 and 2 * sum(p['onset_is_of'].startswith('spastic paraplegia') for p in ps) > len(ps))}, what began at that age was spastic paraplegia."


def people_by_change(page=False):
    """One column for each protein change, in order along the protein; one dot for each person."""
    people = [p for p in data('analysis') if p['count_this_person'] == 'yes']
    codon = {v['protein_short']: int(v['codon']) for v in data('variants')}
    groups = cells([p for p in people if p['protein_change'] != 'NR'], 'protein_change')
    order = sorted(groups, key=lambda c: (codon[c], c)); named = sum(map(len, groups.values()))
    W, step, gap = 1160, 26, 9.6
    place = lambda residue: 8 + (residue - .5) / 543 * (W - 16)
    xs = apart([place(codon[c]) for c in order], step)  # columns sit as near as they can to their place on the protein
    shift = min(0, W - 14 - xs[-1]); xs = [max(12, x + shift) for x in xs]
    for i in range(1, len(xs)): xs[i] = max(xs[i], xs[i - 1] + step)
    top = 62 if not page else 44
    base = top + max(map(len, groups.values())) * gap + 6
    d = Drawing(W, base + 176, 'Every published person here, by gene change and the age when it began',
                f'{named} {"" if named == len(people) else f"of the {len(people)} "}people, and {len(order)} altered proteins, in order along NEFL. Each dot is one person.', page)
    x, y = 6, top - 22
    for fill, words in list(ONSET.values()) + [('none', 'age not given')]:
        d.dot(x, y - 4.5, 4.3 if fill in EDGED else 5, fill, **edge(fill)); d.text(x + 11, y, ('Began ' if x == 6 else '') + words); x += 32 + 7 * len(words) + (40 if x == 6 else 0)
    rank = {g: i for i, g in enumerate(ONSET)}
    bar = base + 128
    for c, x in zip(order, xs):
        ps = sorted(groups[c], key=lambda p: (rank.get(p['onset_group'], 9), number(p['onset_min_years']) or 0))
        for i, p in enumerate(ps):
            fill = ONSET.get(p['onset_group'], ('#fff',))[0]
            d.dot(x, base - 6 - i * gap, 3.8 if fill in EDGED else 4.6, fill, note=about(p), go='person/' + p['record_id'], **edge(fill))
        if len(ps) >= 5: d.text(x, base - 6 - len(ps) * gap - 2, str(len(ps)), 'ink', 'middle')
        d.add('text', text=c, x=x, y=base + 8, transform=f'rotate(-90 {x:.1f} {base + 8:.1f})', text_anchor='end', dy=4, class_='ink', go='change/' + c,
              note=f"{c}: {len(ps)} {'person' if len(ps) == 1 else 'people'}, {len({p['family_key'] for p in ps})} {'family' if len({p['family_key'] for p in ps}) == 1 else 'families'}" if page else None)
        foot = base + 14 + len(c) * 7.4
        d.add('path', d=f'M{x:.1f} {foot:.1f}V{bar - 26:.1f}L{place(codon[c]):.1f} {bar - 6:.1f}V{bar:.1f}', fill='none', stroke=AXIS, stroke_width=1)
    for name, a, b, shade in (('Head', 1, 92, '#dfe5ea'), ('Rod', 93, 396, '#c6d0d9'), ('Tail', 397, 543, '#dfe5ea')):
        d.add('rect', x=place(a - .5) + 1, y=bar, width=place(b + .5) - place(a - .5) - 2, height=22, fill=shade)
        d.text((place(a) + place(b)) / 2, bar + 15.5, f'{name} ({a} to {b})', 'ink', 'middle')
    d.text(8, bar + 40, 'Position along the protein, 543 amino acids')
    if not page: d.text(W - 9, bar + 40, mostly_spastic(), anchor='end')  # the web page says it below the chart
    return d.svg()


def strip(rows, title, words, low, high, ticks, unit, page, narrow, limit=None, names=(62, 96), changes=True, below={}):
    """One row for each gene change, one dot for each person, an upright line at the median.
    rows: (name, [(lowest, highest, note, person, whether the dot is a ring)]). unit: what the axis shows, one line of text for each entry.
    names: how wide the column of names is, on a phone and elsewhere. changes: whether each name is a gene change and leads to its page. below: a few words under each name."""
    left, W, lane, radius = (names[0], 360, 7.6, 3.7) if narrow else (names[1], 1000, 9.6, 4.8)
    top = (44 if not page else 18) + (16 if limit else 0)
    right = 10 if narrow else 20
    X = lambda v: left + (v - low) / (high - low) * (W - left - right)
    laid, more = [], 5 * bool(below)
    for name, values in rows:
        dots, bars = [], [v for v in values if v[0] != v[1]]
        for v in sorted((v for v in values if v[0] == v[1]), key=lambda v: v[0]):
            level = next(n for n in range(99) if all(n != m or X(v[0]) - x >= lane for x, m, _ in dots))
            dots.append((X(v[0]), level, v))
        laid.append((name, values, dots, bars, max([m for _, m, _ in dots] + [0]) + 1))
    end = top + sum(18 + lane * n + 5 * bool(bars) + more for *_, bars, n in laid)
    d = Drawing(W, end + 30 + 18 * len(unit), title, words, page); y = top
    for t in ticks:
        d.line(X(t), top, X(t), end); d.text(X(t), end + 18, plain(t), anchor='middle')
    for i, text in enumerate(unit): d.text(0 if narrow else X(low), end + 40 + 18 * i, text)
    if limit:
        d.line(X(limit[0]), top - 4, X(limit[0]), end, 'limit'); d.text(X(limit[0]), top - 10, limit[1], anchor='middle')
    for name, values, dots, bars, levels in laid:
        tall = 18 + lane * levels + 5 * bool(bars) + more; foot = y + 9 + more / 2 + lane * (levels - .5)
        if y > top: d.line(left, y, W - right, y)
        across, middle_ = left - (8 if narrow else 12), (y + 9 + foot + lane / 2) / 2 + (-1.5 if name in below else 4.5)
        d.text(across, middle_, name, 'ink', 'end', go='change/' + name if changes else None, note=f'{name}: {len(values)} people' if page else None)
        if name in below: d.text(across, middle_ + 13, below[name], 'number', 'end')
        if len(dots) > 2:
            m = X(statistics.median(v[0] for *_, v in dots)); d.line(m, y + 3, m, foot + 9, None, stroke=INK, stroke_width=2)
        for low_, high_, note, person, _ in bars:
            d.add('line', x1=X(low_), y1=foot + 9, x2=X(high_), y2=foot + 9, stroke=GREY, stroke_width=3, stroke_linecap='round', note=note, go='person/' + person)
        for x, level, v in dots: d.dot(x, foot - level * lane, radius - .5 * v[4], '#fff' if v[4] else BLUE, note=v[2], go='person/' + v[3], **({'style': f'stroke:{BLUE};stroke-width:1.6'} if v[4] else {}))
        y += tall
    return d.svg()


def onset(page=False, narrow=False):
    people = [p for p in data('analysis') if p['count_this_person'] == 'yes' and p['onset_min_years'] != 'NR' and p['protein_change'] != 'NR']
    rows = [(c, [(float(p['onset_min_years']), float(p['onset_max_years']), about(p), p['record_id'], False) for p in ps]) for c, ps in cells(people, 'protein_change').items() if len(ps) >= 3]
    rows.sort(key=lambda r: statistics.median((a + b) / 2 for a, b, *_ in r[1])); ill = collections.Counter(p['protein_change'] for p in data('analysis') if p['count_this_person'] == p['affected'] == 'yes')
    return strip(rows, 'Age when it began, for changes with at least three people whose age is given', f'{sum(len(v) for _, v in rows)} people with {len(rows)} changes.', 0, 75, range(0, 71, 10),
                 ('Age in years. A dot is a person, the upright line is', 'the median of the dots, and a grey bar is an age given', 'only as a range, such as “second decade”. Under each', 'name: how many of its people with signs are shown.', 'The papers give no age for the others, or only a word.', *textwrap.wrap(mostly_spastic(), 54)) if narrow else
                 ('Age in years. A dot is a person, the upright line is the median of the dots, and a grey bar is an age given only as a range, such as “second decade”.',
                  'Under each name: how many of its people with signs are shown. For the others the papers give no age, or only a word.',
                  mostly_spastic()), page, narrow,
                 below={c: f'{len(v)} of {ill[c]}' for c, v in rows})


def young(p):
    """Known to be under 5 at the nerve test, or when examined where the paper gives no age at the test. Nerves are still speeding up at that age, so
    these speeds are left out of comparisons."""
    age = number(p['age_at_nerve_study_years' if dated(p) else 'age_at_exam_years'])
    return age is not None and age < 5


def dated(p):
    """Whether the paper gives the age at the nerve test. Where it does not, nobody can tell whether the person was a small child then."""
    return p['age_at_nerve_study_years'] != 'NR'


def velocity(page=False, narrow=False):
    people = [p for p in data('analysis') if p['count_this_person'] == 'yes' and number(p['median_motor_velocity_m_s']) is not None and p['protein_change'] != 'NR' and not young(p)]
    note = lambda p: f"{p['protein_change']}: {p['median_motor_velocity_m_s']} m/s, " + (f"at age {p['age_at_nerve_study_years']}" if dated(p) else 'age at the test not given') + f". {p['paper']}, {p['record_id']}"
    rows = [(c, [(float(p['median_motor_velocity_m_s']),) * 2 + (note(p), p['record_id'], not dated(p)) for p in ps]) for c, ps in cells(people, 'protein_change').items() if len(ps) >= 2]
    rows.sort(key=lambda r: statistics.median(v[0] for v in r[1])); rings = sum(v[4] for _, vs in rows for v in vs)
    return strip(rows, 'Motor conduction speed in the median nerve of the arm, by gene change', f'{sum(len(v) for _, v in rows)} people with {len(rows)} changes.', 10, 62, range(10, 61, 10),
                 ('Meters per second. A dot is a person, and the upright', 'line is the median of three or more. A ring is a', f'person whose age at the test is not given ({rings} here).') if narrow else
                 ('Meters per second. A dot is a person, and the upright line is the median of three or more.',
                  f'A ring is a person whose age at the test is not given ({rings} here). In a small child, nerves are still speeding up.'), page, narrow,
                 (38, '38, demyelinating below, axonal above' if narrow else '38 m/s, the usual line between demyelinating and axonal'))


def severity(page=False, narrow=False):
    """The CMT neuropathy score against age, and beside it against the years since the disease began."""
    people = [p for p in data('analysis') if p['count_this_person'] == 'yes' and number(p['cmtns']) is not None]
    many = [c for c, n in collections.Counter(p['protein_change'] for p in people).most_common(2)]
    left, wide, tall = (30, 326, 300) if narrow else (40, 420, 312)
    top = 92 if not page else 60 if not narrow else 80
    W, H = (360, top + 2 * (tall + 80) - 14) if narrow else (1000, top + tall + 46)
    d = Drawing(W, H, 'Severity, by age and by years since the disease began', f'{len(people)} people with a CMT neuropathy score. A higher score is worse.', page)
    colour = dict(zip(many, (BLUE, '#e8621e')))
    dot = lambda x, y, p, **more: d.dot(x, y, 5, colour.get(p['protein_change'], GREY), **more) if p['cmtns_version'] == 'CMTNSv2' else d.dot(x, y, 4.2, '#fff', style=f"stroke:{colour.get(p['protein_change'], GREY)};stroke-width:2", **more)
    x, y = 0, top - 50 - (20 if narrow else 0)
    for c, fill in list(colour.items()) + [('another change', GREY)]:
        d.dot(x + 5, y, 5, fill); d.text(x + 16, y + 4.5, c); x += 40 + 7.5 * len(c)
    if narrow: x, y = 0, y + 20
    d.dot(x + 5, y, 4.2, '#fff', style=f'stroke:{SOFT};stroke-width:2'); d.text(x + 16, y + 4.5, 'ring: the paper does not name the version of the score')
    for i, (column, longest, name) in enumerate((('age_at_exam_years', 80, 'Age when examined, years'), ('years_from_onset_to_exam', 60, 'Years since it began'))):
        start, head = (left, top + i * (tall + 80)) if narrow else (left + i * (wide + 40), top)
        X = lambda a: start + a / longest * wide
        Y = lambda v: head + tall - v / 36 * tall
        shown = [p for p in people if number(p[column]) is not None]
        for v in range(0, 37, 6):
            d.line(start, Y(v), start + wide, Y(v))
            if narrow or not i: d.text(left - 8, Y(v) + 4.5, str(v), anchor='end')
        for a in range(0, longest + 1, 10): d.text(W if narrow and a == longest else X(a), head + tall + 20, str(a), anchor='end' if narrow and a == longest else 'middle')
        for v in (11, 21): d.line(start, Y(v - .5), start + wide, Y(v - .5), 'limit')
        d.text(start, head + tall + 40, name); d.text(start, head - 14, f'{len(shown)} people', 'ink')
        for p in sorted(shown, key=lambda p: p['protein_change'] in colour):
            dot(X(float(p[column])), Y(float(p['cmtns'])), p, go='person/' + p['record_id'],
                note=f"{p['protein_change']}: {p['cmtns']}, {'second version' if p['cmtns_version'] == 'CMTNSv2' else 'version not named'}, at age {p['age_at_exam_years']}, {began(p)}. {p['paper']}, {p['record_id']}")
        if narrow or i:
            for low, high, words in ((0, 10, 'mild'), (11, 20, 'moderate'), (21, 36, 'severe')): d.text(W if narrow else W - 72, Y(high) + 14 if narrow else Y((low + high) / 2) + 4.5, words, anchor='end' if narrow else None)
    return d.svg()


WALKS = {'without an aid': 'Without an aid', 'with braces': 'With braces', 'with an aid': 'With an aid', 'aid not stated': 'Aid not stated', 'wheelchair or bed': 'Wheelchair or bed'}


def walking(page=False, narrow=False):
    """How people walk, and their age at the time. One dot for each person whose age is given."""
    people = {p['record_id']: p for p in data('analysis') if p['count_this_person'] == 'yes'}
    told = [w for w in data('walking') if w['fact'] == 'how they walk' and w['record_id'] in people and number(w['age_years']) is not None]
    note = lambda w, p: f"{p['protein_change']}: {w['value']} at age {w['age_years']}. {p['paper']}, {p['record_id']}"
    rows = [(name, [(float(w['age_years']),) * 2 + (note(w, people[w['record_id']]), w['record_id'], False) for w in told if w['value'] == value]) for value, name in WALKS.items()]
    return strip(rows, 'How people walk, by age', f'{len(told)} people, each at one age.', 0, 80, range(0, 81, 10),
                 ('Age in years. A dot is a person, and the upright', 'line is the median of three or more.') if narrow else ('Age in years. A dot is a person, and the upright line is the median of three or more.',),
                 page, narrow, names=(122, 140), changes=False)


def interval(k, n):
    """95% interval for a share (Wilson)."""
    z = 1.96; p = k / n; m = p + z * z / (2 * n); r = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)); q = 1 + z * z / n
    return max(0, (m - r) / q), (m + r) / q


def screened():
    """Groups of patients with CMT where everyone counted was tested for NEFL or had another cause found first, so the share means something. Largest first."""
    paper = {s['source_id']: short(s) for s in data('sources')} | {r['id']: short(r) for r in read('screening', 'not-included.csv')}
    rows = [c | {'paper': paper[c['source_id']]} for c in data('cohorts') if c['kind_of_count'].startswith('screened') and c['condition'].startswith('CMT') and number(c['n_nefl']) is not None and number(c['n_tested']) is not None and c['n_nefl_unit'] == c['n_tested_unit']]
    return sorted(rows, key=lambda c: -int(c['n_tested']))


RULED_OUT = {'nothing': 'People with a commoner cause are in the count', 'commoner causes': 'Commoner causes were ruled out before counting', 'not said': 'Not said whether commoner causes were ruled out'}


def ruled_out(c):
    """Whether people with a commoner cause of CMT were taken out before the group was counted. That makes NEFL look more common than it is."""
    return 'not said' if c['ruled_out_first'] == 'NR' else 'nothing' if c['ruled_out_first'].startswith('nothing') else 'commoner causes'


def part_of(c, rows):
    """A larger group among these rows that holds some of the same people, or None."""
    shares = lambda a, b: b['source_id'] in a['overlaps_with'].split('; ')
    return next((d for d in rows if int(d['n_tested']) > int(c['n_tested']) and (shares(c, d) or shares(d, c))), None)


def share(page=False, narrow=False):
    rows = screened()
    blocks = [(title, some) for key, title in RULED_OUT.items() if (some := [c for c in rows if ruled_out(c) == key])]
    left, W, h, right = (6, 360, 37, 10) if narrow else (300, 1000, 23, 90)
    top = (46 if not page else 8) + (44 if narrow else 22); end = top + len(rows) * h + 32 * len(blocks) - 4
    foot = ('Share of those tested. Each line is the 95% range that', 'chance alone allows. One that reaches the edge goes on', 'past it.') if narrow else ('Share of those tested. Each line is the 95% range that chance alone allows. One that reaches the edge goes on past it.',)
    d = Drawing(W, end + 28 + 18 * len(foot), 'How many people tested for CMT turned out to have an NEFL change', f'{len(rows)} groups of patients.', page)
    X = lambda v: left + min(v, .2) / .2 * (W - left - right)
    d.dot(5, top - 22 - (18 if narrow else 0), 5, BLUE); d.text(16, top - 17.5 - (18 if narrow else 0), 'a group of patients')
    x, y = (5, top - 22) if narrow else (155, top - 22)
    d.dot(x, y, 4.2, '#fff', style=f'stroke:{BLUE};stroke-width:2'); d.text(x + 11, y + 4.5, 'a group that shares patients with a larger one here')
    for t in (0, .05, .1, .15, .2): d.line(X(t), top, X(t), end); d.text(*((X(t), end + 18, f'{t:.0%}', None, 'middle') if not narrow or 0 < t < .2 else (0, end + 18, '0%') if not t else (W, end + 18, '20%', None, 'end')))
    for i, text in enumerate(foot): d.text(0, end + 40 + 18 * i, text)
    y = top
    for title, some in blocks:
        d.text(0, y + 18, title, 'ink', style='font-weight:650'); y += 28
        for c in some:
            k, n, twin = int(c['n_nefl']), int(c['n_tested']), part_of(c, rows); low, high = interval(k, n)
            middle_ = y + (27 if narrow else h / 2)
            d.text(0 if narrow else left - 14, y + 14 if narrow else middle_ + 4.5, f"{c['country'] if c['country'] != 'NR' else 'country not given'}, {c['paper']}", 'ink', None if narrow else 'end')
            d.add('line', x1=X(low), y1=middle_, x2=X(high), y2=middle_, stroke=BLUE, stroke_width=2, opacity=.45, stroke_linecap='round')
            d.dot(X(k / n), middle_, 4.2 if twin else 5, '#fff' if twin else BLUE, go='cohorts', **({'style': f'stroke:{BLUE};stroke-width:2'} if twin else {}),
                  note=f"{c['country']}, {c['paper']}: {k} of {n:,} {c['n_tested_unit']}, {100 * k / n:.1f}%. {c['who_was_tested'][:1].upper() + c['who_was_tested'][1:]}." + (f" Shares patients with {twin['paper']}." if twin else ''))
            d.text(W, y + 14 if narrow else middle_ + 4.5, f'{k} of {n:,}', anchor='end')
            y += h
        y += 4
    return d.svg()


def measured_by():
    """What has been recorded, and for whom: a short name, the words for it, and the people."""
    people = [p for p in data('analysis') if p['count_this_person'] == 'yes']; ids = {p['record_id'] for p in people}
    had = lambda table, keep=lambda r: True: {r['record_id'] for r in data(table) if keep(r)} & ids
    visits = collections.defaultdict(set)
    for e in data('electrophysiology'): visits[e['record_id']].add((e['study_number'], e['age_at_study_years']))
    # Two sets of numbers at the same age, with no label in the paper, are not two visits.
    again = {i for i, seen in visits.items() if len({n for n, _ in seen}) > 1 and len({age for _, age in seen}) > 1} | {s['record_id'] for s in data('scores') if s['visit'] not in ('NR', 'first')}
    for i, scans in cells(data('imaging'), 'record_id').items():
        if len({s['scan_number'] for s in scans}) > 1: again.add(i)
    known = lambda c, no=('NR', 'no'): {p['record_id'] for p in people if p[c] not in no}
    return [('onset', 'Age when it began, at least roughly', known('onset_group', ('NR',))), ('exam', 'Age when examined', known('age_at_exam_years')), ('electrophysiology', 'Any nerve test result', had('electrophysiology')),
            ('walking', 'How the person walks', known('walking')), ('strength', 'Muscle strength in grades (MRC scale)', had('strength')), ('cmtns', 'CMT neuropathy score (CMTNS)', known('cmtns')), ('cmtes', 'CMT examination score (CMTES)', had('scores', lambda r: r['scale'].startswith('CMTES'))), ('hearing', 'Hearing, normal or not', known('hearing_loss', ('NR',))), ('fds', 'Functional disability scale (FDS)', known('fds')),
            ('creatine-kinase', 'Blood creatine kinase', had('blood_tests', lambda r: r['test'] == 'creatine kinase')), ('imaging', 'MRI of leg muscles or nerves, measured', had('imaging')), ('biopsies', 'Nerve or muscle biopsy', had('biopsies')),
            ('again', 'Examined more than once, with results', again & ids), ('neurofilament', 'Blood neurofilament light', had('blood_tests', lambda r: r['test'] == 'neurofilament light')), ('cmtpeds', 'CMT score for children (CMTPedS)', had('scores', lambda r: r['scale'] == 'CMTPedS'))]


def measured_rows():
    """What has been recorded, and for how many people: (what, how many)."""
    return [(name, len(who)) for _, name, who in measured_by()], sum(p['count_this_person'] == 'yes' for p in data('analysis'))


def measured(page=False, narrow=False):
    rows, total = measured_rows(); rows = sorted(rows, key=lambda r: -r[1])
    left, W, h, right = (0, 360, 44, 40) if narrow else (300, 1000, 30, 60)
    top = 40 if not page else 8
    d = Drawing(W, top + len(rows) * h + (0 if narrow else 16), f'What has been published about the {total} people here', 'Number of people with each kind of information.', page)
    for i, (name, n) in enumerate(rows):
        y = top + i * h + (18 if narrow else 0); w = n / total * (W - left - right)
        d.text(0 if narrow else left - 12, y - 2 if narrow else y + 16, name, 'ink', None if narrow else 'end')
        d.add('rect', x=left, y=y + 4, width=W - left - right, height=16, fill='#eef1f4')
        d.add('path', d=f'M{left} {y + 4}h{max(w - 4, 0):.1f}q4 0 4 4v8q0 4 -4 4h-{max(w - 4, 0):.1f}z', fill=BLUE, note=f'{name}: {n} of {total} people')
        d.text(W if narrow else left + w + 8, y + 16.5, str(n), 'ink', 'end' if narrow else None)
    return d.svg()


FIGURES = {'people-by-change': people_by_change, 'onset': onset, 'severity-and-age': severity, 'walking': walking, 'nerve-speed': velocity, 'share-by-group': share, 'what-was-measured': measured}
NARROW = {name: draw for name, draw in FIGURES.items() if name != 'people-by-change'}  # the web page draws that one itself on a phone


def build(): return {name + '.svg': draw() for name, draw in FIGURES.items()}


if __name__ == '__main__':
    os.makedirs(os.path.join(ROOT, 'summaries', 'figures'), exist_ok=True)
    for name, drawing in build().items():
        with open(os.path.join(ROOT, 'summaries', 'figures', name), 'w', encoding='utf-8') as f: f.write(drawing)
        print(f'summaries/figures/{name}: {len(drawing) // 1024 + 1} KB')
