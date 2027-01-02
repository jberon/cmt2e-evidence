"""Set what the page How many people on record would fit a study? (#/fit) works out for some thousand choices made at random against the same numbers from examples/who-would-fit.py, a second program with code of its own. Not part
of the build: it needs Node with Playwright, and pandas. Run it when fit.js, fit.py, trial.py or the tables behind them have changed, after make_page.py:

    node tools/page/fitted.js folder && python3 tools/compare_fit.py folder

Compared for each view: each condition (how many fit, how many do not, of how many the papers do not say), who fits, who may fit, who has a value and which one from which age, the families, the papers, the middle and its range, who
was tested again, what is left without the largest paper, the verdict, and the numbers in the words of the verdict and of the column What was found.
"""
import collections, json, math, os, re, runpy, sys
from common import ROOT


def three(x):
    """A number as the page writes it: three figures at most, without zeros at the end. A half may go up or down, as the two languages differ there."""
    return {f'{x * nudge:.3g}' for nudge in (1, 1 + 1e-9, 1 - 1e-9)}


def in_words(r, x, steps):
    """Whether the verdict and the column What was found name the numbers that they must: the ends of the range, the middle, the lowest and the highest."""
    values = sorted(v for v in r['values'].number if v == v); told, out = x['text'] + ' ', []; forms = lambda v: {'no response'} if '-' in x['measure'] and v == 0 else three(v)
    if steps is None and values and len(values) > 5:
        if not any(x['found'].startswith(a if values[0] == values[-1] else f'{a} to {z}') for a in forms(values[0]) for z in forms(values[-1])): out.append(f"found {x['found']!r}, not {values[0]} to {values[-1]}")
        if r['range'] and ('middle' in x['found']) != (r['families'] >= 9) or r['families'] >= 9 and not any(f in x['found'] for f in forms(r['middle'])): out.append(f"found {x['found']!r}, the middle is {r['middle']} of {r['families']} families")
    if steps is not None and values:
        want = ', '.join(f"{values.count(k)} {'at ' if s[1].startswith('grade') else ''}{s[1]}" for k, s in enumerate(steps) if values.count(k))
        if want != x['found']: out.append(f"found {x['found']!r}, not {want!r}")
    if steps is None and r['range'] and r['families'] >= 6 and 'words and not numbers' not in told:
        for v in {*r['range'], *([r['middle']] if r['families'] >= 9 else [])}:
            if not any(f in told for f in forms(v)): out.append(f'the verdict does not name {v}: {told[:120]!r}')
    if r['range'] and r['families'] >= 9:
        most, left = r['papers'][0][1], r['without_most'][1]
        if x['head'] != ('This depends on one paper.' if left < 6 else 'Enough for a first estimate. Not enough to plan a trial.'): out.append(f"the page says {x['head']!r}, and {left} families are left without the largest paper")
        if (left >= 6 and most > len(r['values']) / 2) != ('More than half of these people' in told): out.append(f"{most} of {len(r['values'])} people are from one paper: {told[-160:]!r}")
    return out


def main(folder):
    theirs = runpy.run_path(os.path.join(ROOT, 'examples', 'who-would-fit.py'), run_name='second'); record = theirs['Record'](ROOT); near = lambda a, b: a is None and b is None or a is not None and b is not None and math.isclose(a, b, abs_tol=2e-4)
    seen, wrong, kinds = 0, [], collections.Counter()
    for line in open(os.path.join(folder, 'fitted.jsonl'), encoding='utf-8'):
        x = json.loads(line); wanted = theirs['study'](x['address']); x['measure'] = wanted['measure']; r = record.fit(**wanted); seen += 1; kinds[x['kind']] += 1; clean = lambda v: None if v is None or v != v else float(v)
        mine = {'steps': r['steps'], 'fitting': r['fitting'], 'maybe': r['maybe'], 'perhaps': r['perhaps'], 'families': r['families'], 'papers': [list(p) for p in r['papers']], 'again': r['again'], 'without_most': r['without_most'], 'published': r['published'], 'kind': theirs['verdict'](r)}
        bad = [f'{k}: the page {x[k]}, here {v}' for k, v in mine.items() if x[k] != v]; values = sorted([i, clean(a), clean(n)] for i, a, n in zip(r['values'].person, r['values'].age, r['values'].number))
        if len(values) != len(x['values']) or any(i != j or not near(a, clean(b)) or not near(n, clean(m)) for (i, a, n), (j, b, m) in zip(values, x['values'])): bad.append(f"values: the page {x['values'][:4]}, here {values[:4]}")
        if not near(r['middle'], x['middle']) or (r['range'] is None) != (x['range'] is None) or r['range'] and not all(map(near, r['range'], x['range'])): bad.append(f"middle and range: the page {x['middle']} {x['range']}, here {r['middle']} {r['range']}")
        bad += in_words(r, x, x['steps_named']); wrong += [(x['address'], b) for b in bad]
    for address, what in wrong[:12]: print(address, '\n   ', what[:400])
    print(f"{seen:,} views, {dict(kinds)}: " + (f'{len(wrong)} differences' if wrong else 'the page and the second program say the same')); sys.exit(bool(wrong))


if __name__ == '__main__':
    main(sys.argv[1])
