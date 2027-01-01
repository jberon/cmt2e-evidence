"""Set the numbers of every chart on the web page (#/chart) against those of examples/any-chart.py, which works them out with other tools. Not part of the build: it needs
Node with Playwright, pandas and numpy. Run it when chart.js or any-chart.py has changed, after make_page.py:

    node tools/page/charts.js folder && python3 tools/compare_charts.py folder

The first number of AGREED in answer_chart.py is from everyone, as above. The second is from these rounds, one folder each, given to charts.js after the folder:
    '[{"only": ["sex:female"]}, {"only": ["protein_region:head"], "without": ["PMC8830812"]}]'
    '[{"without": ["PMC8830812"]}, {"only": ["illness:nerve"]}]'
    '[{"against": true}]'   (two groups, one against the other)
    '[{"only": ["neuropathy_group:axonal", "neuropathy_group:intermediate", "sex:male"], "except": ["country:South Korea"]},
      {"except": ["protein_change:T88P", "clinvar_class:uncertain"]},
      {"against": true, "only": ["hearing_loss:yes", "hearing_loss:no"], "except": ["protein_change:N98S"], "without": ["PMC8830812"]}]'
    '[{"only": ["new_or_inherited:inherited"]}, {"only": ["paper:PMC8830812", "paper:32979786"], "except": ["sex:male"]}]'

The short answers of answer_chart.py are compared too, when their charts are in the folder. With --try-ranges it tries the 95% ranges of a sample of the comparisons on made-up results
instead, and prints the numbers that the page gives for that (TRIED in answer_chart.py, from the charts of all rounds: put their files into one folder, as charts-b0.jsonl and so on).
"""
import collections, glob, json, os, random, runpy, statistics, sys
from concurrent.futures import ProcessPoolExecutor
from answer_chart import STARTS, compared
from common import ROOT

NEAR = .001   # the points by which two results may differ
SAMPLE = {'group': 120, 'order': 60, 'share': 60, 'shares': 60}   # how many comparisons of each sort to try on made-up results. In a chart of kinds, each kind is one


def program(): sys.argv = ['any-chart.py', os.path.join(ROOT, 'data')]; return runpy.run_path(os.path.join(ROOT, 'examples', 'any-chart.py'))


def differs(a, b, name):
    """What is not the same in two results: whether there are enough families, how many there are, who was left out, how many have it, and every number."""
    if a is None or b is None: return [f"{name}: only {'in the other program' if a is None else 'on the page'}"]
    few = 'few' in a; out = [f'{name}: {a} and {b}'] if few != ('few' in b) else []; families = b.get('families', b.get('few'))
    out += [f'{name}, {k}: {x} and {y}' for k, x, y in (('families', a['families'], families), ('without', a.get('without'), b.get('without')), ('counts', a.get('counts'), b.get('counts'))) if x != y and [x, y] != [None, None]]
    pairs = [*zip(a.get('of', []), b.get('of', [])), *((a[k], b[k]) for k in ('e', 'same') if None not in (a.get(k), b.get(k)))]
    return out + [f'{name}: {a} and {b}'] if any(abs(x - y) > NEAR for x, y in pairs) else out


def compare(file):
    work, bad, n, numbers = program()['work'], [], 0, 0
    for line in open(file, encoding='utf-8'):
        a = json.loads(line); b = work(a['address']); n += 1; say = [f'{k}: {a[k]} and {b[k]}' for k in ('people', 'families', 'papers', 'kind') if a[k] != b[k]]; mine, theirs = a['results'], b['results']
        theirs = {k: r for k, r in theirs.items() if a['kind'] != 'shares' or theirs[k.split(', ')[0]]['counts'][::2] != [0, 0]}   # the page leaves out the kinds that nobody has
        for name in dict.fromkeys([*mine, *theirs]): say += differs(mine.get(name), theirs.get(name), name); numbers += 1
        if say: bad.append(f"{a['address']}  {'; '.join(say)}")
    return n, bad, numbers


def short(files):
    """The short answers come from a third program, answer_chart.py, because the build has no browser. What is not the same there."""
    page, bad, n = {a['address'].split('?', 1)[1]: a['results'] for file in files for a in map(json.loads, open(file, encoding='utf-8'))}, [], 0
    for start in STARTS:
        got = compared(start[1]); on_page = page.get(start[1]) or page.get(f"{start[1]}&pick={got['R'].get('states', [['']])[0][0]}")
        if not on_page: continue
        as_page = lambda r, without=None: {**({'few': True} if r.low is None else {'of': r[:3]}), 'families': list(r.sides), **({'without': without} if without else {}), **({'counts': list(r.counts)} if hasattr(r, 'counts') else {'same': r.same, 'e': r.e})}
        mine = {name: as_page(r) for name, r in {'main': got['main'], **got['checks']}.items()} | {name: as_page(got[name][1], got[name][0]) for name in ('one', 'gene') if got[name]}; n += 1
        bad += [f'{start[1]}  {words}, in the short answers' for name in dict.fromkeys([*mine, *on_page]) for words in differs(on_page.get(name), mine.get(name), name)]
    return n, bad


def tried(some):
    held = program()['held']; return [(sort, address, held(address, 200, kind=kind)) for sort, address, kind in some]


if __name__ == '__main__':
    files = sorted(glob.glob(os.path.join(sys.argv[1], 'charts-*.jsonl')))
    with ProcessPoolExecutor(4) as pool:
        if '--try-ranges' in sys.argv:
            charts, by, rng = [json.loads(line) for file in files for line in open(file, encoding='utf-8')], collections.defaultdict(list), random.Random(7)
            for c in charts:
                for name in ['main'] if c['kind'] in ('group', 'order', 'share') else [name for name in c['results'] if ', ' not in name]:
                    if 'of' in c['results'][name]: by[c['kind']].append((c['kind'], c['address'], None if name == 'main' else name))
            some = [c for kind, n in SAMPLE.items() for c in rng.sample(by[kind], min(n, len(by[kind])))]; got = [x for part in pool.map(tried, [some[k::4] for k in range(4)]) for x in part]
            for kinds in [[kind] for kind in SAMPLE] + [list(SAMPLE)]:
                here = [(min(two), statistics.mean(two), address) for kind, address, two in got if kind in kinds]; worst = min(here); print(f"{' and '.join(kinds)}: {len(here)} comparisons. The right answer is in the range in {statistics.mean(x[1] for x in here):.1f} of 100 tries on average, and in {worst[0]:.0f} for {worst[2]}")
            sys.exit()
        got = list(pool.map(compare, files))
    answers, wrong = short(files); bad = [line for _, some, _ in got for line in some] + wrong; print('\n'.join(line[:600] for line in bad[:40]))
    print(f"{sum(n for n, *_ in got):,} charts with {sum(n for *_, n in got):,} comparisons, and {answers} short answers: {len(bad)} with a number that is not the same"); sys.exit(bool(bad))
