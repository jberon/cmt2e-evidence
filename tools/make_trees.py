"""Draw the family trees of the papers again from data/family_trees.csv, as summaries/figures/tree-*.svg. The web page uses the same drawings,
with a note on each person.

Run after make_figures.py. A tree is drawn from its rows in the table, with the usual symbols of genetics, and nothing is copied from the picture in
the paper. Everyone stands in the row and in the order that the paper gives them. Only the distances are worked out here.
"""
import functools, os
from common import ROOT, data, many
from make_figures import BLUE, INK, SOFT, Drawing, apart, cells

STEP, ROW, HALF = 46, 92, 11  # from one person to the next, from one row to the next, and half the size of a symbol
WORDS = {'male': ('man', 'men'), 'female': ('woman', 'women'), 'NR': ('person whose sex the picture does not show', 'people whose sex the picture does not show')}
ILL = {'yes': 'affected', 'no': 'not affected', 'suspected': 'suspected of being affected', 'unknown': 'not known whether affected'}


@functools.cache
def trees():
    """Every tree as the list of the people in it, in the order of the gene changes along the protein."""
    codon = {v['variant_id']: int(v['codon']) for v in data('variants')}; at = {f['family_key']: codon.get(f['variant_id']) for f in data('families')}
    found = cells(data('family_trees'), 'family_key')
    first = {}   # the papers stay in the order of the table, and the trees of one paper follow its figures
    for i, rows in enumerate(found.values()): first.setdefault(rows[0]['source_id'], i)
    return {key: found[key] for key in sorted(found, key=lambda k: (at[k], first[found[k][0]['source_id']], found[k][0]['figure']))}


def parents(p): return [p[k] for k in ('father', 'mother') if p[k] != 'NR']


def related(people, pair):
    """Whether two people of a tree have an ancestor in common who is drawn in it."""
    by = {p['person']: p for p in people}
    line = lambda i: {i}.union(*(line(q) for q in parents(by[i])))
    return bool(line(pair[0]) & line(pair[1]))


def stand(people):
    """How many steps from the left each person stands. Children go under the middle of their parents, and parents over the middle of their children,
    as far as the order in the rows allows."""
    rows = [[p['person'] for p in sorted(row, key=lambda p: int(p['place']))] for _, row in sorted(cells(people, 'generation').items())]
    homes = {}
    for p in people: homes.setdefault(tuple(parents(p)), []).append(p['person'])
    homes.pop((), None)
    x = {i: float(n) for row in rows for n, i in enumerate(row)}
    for _ in range(1500):
        move = dict.fromkeys(x, 0.0)
        for pair, children in homes.items():
            ends = [min(x[i] for i in children), max(x[i] for i in children)]
            off = sum(x[i] for i in pair) / len(pair) - sum(ends) / 2
            for i in children: move[i] += .25 * off
            for i in pair: move[i] -= .25 * off
            if len(pair) == 2:
                left, right = sorted(pair, key=x.get); wide = x[right] - x[left] - 1
                move[left] += .25 * wide; move[right] -= .25 * wide
        for row in rows: x |= zip(row, apart([x[i] + move[i] for i in row], 1))
    first = min(x.values())
    return {i: v - first for i, v in x.items()}


def result(p):
    """What the test showed, in the short form that stands under the symbol: how many of the two copies are changed. In brackets where the tree itself does not print it."""
    if p['carries_change'] == 'NR': return 'tested' if p['tested'] == 'yes' else ''
    short = {'0': '−/−', '1': '+/−', '2': '+/+', 'NR': '+'}[p['copies_of_change']]
    return short if p['result_known_from'] == 'tree' else f'({short})'


def tested(p):
    """The same in words."""
    if p['result_known_from'] == 'de novo statement': return 'taken as tested and without the change, because the paper calls the change of the child new'
    if p['carries_change'] == 'NR': return {'yes': 'tested, but the paper does not print the result', 'no': 'not tested', 'NR': 'the paper does not say whether tested'}[p['tested']]
    return {'0': 'tested, does not carry the change', '1': 'carries the change in one copy', '2': 'carries the change in both copies', 'NR': 'carries the change'}[p['copies_of_change']]


def person(p):
    """One person of a tree in words."""
    n, kin = int(p['people']), p['relation_to_index']
    who = f'{n} {WORDS[p["sex"]][1]}' if n > 1 else WORDS[p['sex']][0]
    who = f'{who}, {kin} of the index person' if kin not in ('NR', 'index person') else f'{who}, the index person' if kin == 'index person' else who
    return f'{who[0].upper() + who[1:]}. ' + ', '.join([ILL[p['affected']]] + ['has died'] * (p['drawn_as_deceased'] == 'yes') + [tested(p)]).capitalize() + '.'


@functools.cache
def names():
    """For each tree: the paper with the figure, and the gene change."""
    paper = {s['source_id']: f"{s['first_author']} {s['year']}" for s in data('sources')}
    short = {v['variant_id']: v['protein_short'] for v in data('variants')}; change = {f['family_key']: short.get(f['variant_id']) for f in data('families')}
    return {key: (f"{paper[P[0]['source_id']]}, {P[0]['figure']}", change[key]) for key, P in trees().items()}


def numbers(who): return f'Number{"s" if "," in who else ""} {who}'


def counts(people):
    """How many people a tree shows, and how many of them are affected."""
    total = lambda keep=lambda p: True: sum(int(p['people']) for p in people if keep(p))
    return total(), total(lambda p: p['affected'] == 'yes')


def about(people):
    """How large a tree is, and how many are affected. Where the picture fills the symbol of someone who is not, a note under the tree says why."""
    more = sum(p['drawn_fill'] == 'filled' and p['affected'] != 'yes' for p in people)
    return f'{many(counts(people)[0], "person", "people")} in {many(len({p["generation"] for p in people}), "generation")}, {counts(people)[1]} of them affected' + (f', although {many(more, "more symbol is", "more symbols are")} filled' if more else '') + '.'


def tree(key, page=False):
    people, x = trees()[key], stand(trees()[key]); title, change = names()[key]
    left, top = HALF + 20, 30 + (0 if page else 26)
    at = {p['person']: (left + x[p['person']] * STEP, top + (int(p['generation']) - 1) * ROW) for p in people}
    below = {p['person']: [(w, c, g) for w, c, g in ((result(p), 'ink', None), (p['record_id'].rsplit('-', 1)[-1] if p['record_id'] != 'NR' else '', 'record', f"person/{p['record_id']}")) if w] for p in people}
    width, height = max(x for x, _ in at.values()) + HALF + 20, max(y + HALF + max(9 + 15 * len(below[i]), 17) for i, (_, y) in at.items())
    d = Drawing(width if page else max(width, 9.4 * len(f'{title}, {change}')), height, f'{title}, {change}', about(people), page, sized=True)
    pen = dict(stroke=INK, stroke_width=1.5, fill='none')

    # The lines first, so that the symbols cover their ends.
    homes = {}
    for p in people: homes.setdefault(tuple(parents(p)), []).append(p)
    homes.pop((), None)
    for pair, children in homes.items():
        (x1, y), (x2, _) = at[pair[0]], at[pair[-1]]; middle = (x1 + x2) / 2; bar = at[children[0]['person']][1] - HALF - 15
        double = len(pair) == 2 and related(people, pair)
        for shift in (-2.5, 2.5) if double else (0,):
            if len(pair) == 2: d.add('path', d=f'M{x1:.1f} {y + shift:.1f}H{x2:.1f}', **pen)
        # Twins hang from one point.
        hang = {c['person']: (at[c['person']][0] + at[c['twin_of']][0]) / 2 if c['twin_of'] != 'NR' else at[c['person']][0] for c in children}
        ends = [middle, *hang.values()]
        d.add('path', d=f'M{middle:.1f} {y + (2.5 if double else 0):.1f}V{bar:.1f}' + (f'M{min(ends):.1f} {bar:.1f}H{max(ends):.1f}' if max(ends) - min(ends) > .5 else '')
              + ''.join(f'M{hang[c["person"]]:.1f} {bar:.1f}L{at[c["person"]][0]:.1f} {at[c["person"]][1]:.1f}' for c in children), **pen)

    for p in people:
        cx, cy = at[p['person']]; here = p['record_id'] != 'NR'; note, go = f"{p['person']}. {person(p)}", f"person/{p['record_id']}" if here else None
        full = INK if p['drawn_fill'] == 'filled' else '#fff'
        shape = {'square': f'M{cx - HALF:.1f} {cy - HALF:.1f}h{2 * HALF}v{2 * HALF}h{-2 * HALF}z', 'circle': f'M{cx - 11.5:.1f} {cy:.1f}a11.5 11.5 0 1 1 23 0a11.5 11.5 0 1 1 -23 0z', 'diamond': f'M{cx - 14:.1f} {cy:.1f}l14 -14l14 14l-14 14z'}[p['drawn_shape']]
        half = {'square': f'M{cx:.1f} {cy - HALF:.1f}h{HALF}v{2 * HALF}h{-HALF}z', 'circle': f'M{cx:.1f} {cy - 11.5:.1f}a11.5 11.5 0 0 1 0 23z', 'diamond': f'M{cx:.1f} {cy - 14:.1f}l14 14l-14 14z'}[p['drawn_shape']]
        if here and page: d.add('circle', cx=cx, cy=cy, r=18.5, class_='ring', data_of=p['record_id'])  # the web page shows it on the page of this person
        d.add('path', d=shape, stroke=INK, stroke_width=1.5, fill=full, class_='symbol', note=note, go=go)
        if p['drawn_fill'] == 'half filled': d.add('path', d=half, fill=INK, pointer_events='none')
        inside = p['people'] if p['people'] != '1' else '?' if p['drawn_fill'] == 'question mark' else ''
        if p['drawn_as_deceased'] == 'yes':   # white inside a filled symbol, and with a gap where something is written in it
            gap = 7.5 if inside else 0; edge = 8.1 if p['drawn_shape'] == 'circle' else 7 if p['drawn_shape'] == 'diamond' else HALF
            line = lambda a, b: f'M{cx + a:.1f} {cy - a:.1f}L{cx + b:.1f} {cy - b:.1f}'
            d.add('path', d=line(-16, -gap) + line(gap, 16), pointer_events='none', **pen)
            if p['drawn_fill'] == 'filled': d.add('path', d=line(-edge, edge), pointer_events='none', **pen | {'stroke': '#fff'})
        if inside: d.text(cx, cy + 4.5, inside, 'ink', 'middle', pointer_events='none')
        if p['index_person'] == 'yes':  # the arrow, on the side where no line goes down to children
            s = 1 if any(at[i][0] < cx for pair in homes if p['person'] in pair for i in pair) else -1
            d.add('path', d=f'M{cx + 28 * s:.1f} {cy + 25:.1f}L{cx + 17.5 * s:.1f} {cy + 14.5:.1f}m{6.5 * s} .8l{-6.5 * s} -.8l{.8 * s} 6.5', pointer_events='none', **pen)
        s = 1 if p['twin_of'] != 'NR' and at[p['twin_of']][0] < cx else -1  # the number, away from the slanting line of a twin
        d.text(cx + (HALF + 6) * s, cy - HALF, p['person'], 'number', 'end' if s < 0 else None)
        for n, (words, kind, to) in enumerate(below[p['person']]): d.text(cx, cy + HALF + 18 + 15 * n, words, kind, 'middle', go=to)
    return d.svg()


FIGURES = {f'tree-{key}': functools.partial(tree, key) for key in trees()}


def build(): return {name + '.svg': draw() for name, draw in FIGURES.items()}


if __name__ == '__main__':
    drawings = build()
    for name, drawing in drawings.items():
        with open(os.path.join(ROOT, 'summaries', 'figures', name), 'w', encoding='utf-8') as f: f.write(drawing)
    print(f'summaries/figures/tree-*.svg: {len(drawings)} family trees, {sum(map(len, drawings.values())) // 1024} KB')
