"""The picture at the top of the web page: one ring for each person, packed like the fibres of a nerve cut across."""
import math, random
from html import escape


def pack(sizes, rounds=420):
    """Settle circles of these sizes into a round bundle."""
    reach = math.sqrt(sum(r * r for r in sizes)); n = len(sizes)
    spots = [[reach * math.sqrt((i + .5) / n) * f(i * 2.39996) for f in (math.cos, math.sin)] for i in range(n)]
    for k in range(rounds):
        pull = 1 - .05 * (1 - k / rounds) ** 2 - .008
        for p in spots: p[0] *= pull; p[1] *= pull
        for _ in range(2):
            for i, a in enumerate(spots):
                for j in range(i):
                    b = spots[j]; dx, dy, room = a[0] - b[0], a[1] - b[1], sizes[i] + sizes[j]
                    if abs(dx) < room and abs(dy) < room and (far := math.hypot(dx, dy) or .01) < room:
                        push = (room - far) / far / 2; a[0] += dx * push; a[1] += dy * push; b[0] -= dx * push; b[1] -= dy * push
    return spots


def nerve(people):
    """people: (record, what to say about it) for each. The sizes mean nothing, as in a real nerve every fibre has its own."""
    chance = random.Random(7); sizes = [chance.choice([.72, .85, 1, 1, 1.15, 1.35]) for _ in people]; spots = pack(sizes)
    scale = 192 / max(math.hypot(*p) + r for p, r in zip(spots, sizes)); rings = []
    for (record, says), (x, y), r in zip(people, spots, sizes):
        r *= scale * .97; band = r * .3; x, y = x * scale, y * scale
        rings.append(f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{r - band / 2 - .3:.1f}" ry="{(r - band / 2 - .3) * chance.uniform(.88, 1):.1f}" transform="rotate({chance.randint(0, 179)} {x:.1f} {y:.1f})" stroke-width="{band:.1f}" data-go="person/{escape(record)}" data-tip="{escape(says)}"/>')
    return f'<svg viewBox="-200 -200 400 400" role="img" aria-label="{len(people)} rings, one for each person here, packed like the fibres of a nerve."><circle r="200"/>{"".join(rings)}</svg>'
