"""What has been tried as a treatment, and did it help? TRIED.md and its chart, by way of make_answers.py.

data/models_and_therapies.csv   every laboratory study, with what it tested and the paper's own words
tools/maps/tried.csv            the idea behind each test and what came of it, in plain words, with the paper's words where those in the data say something else. AI sorted them by what the papers say
"""
import collections, functools
from urllib.parse import quote
from answering import holds, made
from common import data, read, short, star, url
from explorer import ways
from make_figures import BLUE, SOFT, Drawing
from make_summaries import PAGE, WARNING, listed, people_here, table, word

MADE = made('answer_tried.py')
IDEAS = {'copy': ('Switch off the altered copy', 'of the gene'), 'protein': ('Help the cell cope with', 'the altered protein'), 'fibers': ('Protect the nerve fibers',), 'missing': ('Bring back', 'the missing protein')}   # each in the lines of the chart
PLACES = {'cell assay': ('In other cells', 'other cells'), 'patient cells': ('In cells grown from patients', 'cells of patients'), 'mouse model': ('In mice', 'mice'), 'people': ('In people', 'people')}   # the nearest to a patient last
ABOUT = {'copy': 'Most people with CMT2E have one altered copy of the gene and one healthy copy. These papers removed the altered copy, or kept the cell from using it.',
         'protein': 'The altered protein tends to clump, and it disturbs the cell. These papers gave cells more of the proteins that keep others in shape, or something else that acts on the protein.',
         'fibers': 'Two proteins that take part when injured nerve fibers break down are DLK and SARM1. Each of these papers blocked one of them.',
         'missing': 'In some families both copies of the gene are cut short, and the protein is missing. These papers tried to make the cell produce it after all.'}
TRIALS = 'https://clinicaltrials.gov/search?cond=Charcot-Marie-Tooth%20Disease'
RESULTS = {'helped': 'helped', 'in part': 'helped in part', 'did not help': 'did not help'}; A_TEST = 'laboratory test'
Test = collections.namedtuple('Test', 'pmid name idea result tried came where changes model words read link')


@functools.cache
def tests():
    """One for each paper, from its entries in the data. What was tested in the laboratory and is no treatment stands apart in the table, and not in the numbers."""
    short_of = {v['variant_id']: v['protein_short'] for v in data('variants')}; entries = collections.defaultdict(list)
    for m in data('models_and_therapies'):
        if not m['intervention_tested'].startswith('none'): entries[m['pmid']].append(m)
    notes = {r['pmid']: r for r in read('tools', 'maps', 'tried.csv')}
    if set(notes) != set(entries): raise SystemExit(f'answer_tried.py: tools/maps/tried.csv and the tests in models_and_therapies.csv are not the same papers: {sorted(set(notes) ^ set(entries))}')
    out = []
    for pmid, r in notes.items():
        some = entries[pmid]; (where,) = {m['study_kind'] for m in some}; m = some[0]
        if r['idea'] not in IDEAS or r['result'] not in (*RESULTS, A_TEST) or where not in PLACES: raise SystemExit(f'answer_tried.py: no such idea, result or place: {pmid}')
        out.append(Test(pmid, short(m), r['idea'], r['result'], r['tried'], r['came_of_it'], where, tuple(dict.fromkeys(short_of[x['variant_id']] for x in some if x['variant_id'] != 'NR')), m['model'], (r['quote'],) if r['quote'] != 'NR' else tuple(dict.fromkeys(x['quote'] for x in some)), m['evidence_source'].split(' (')[0], url(m['pmcid'] if m['pmcid'] != 'NR' else pmid)))
    return sorted(out, key=lambda t: (list(IDEAS).index(t.idea), t.result == A_TEST, list(PLACES).index(t.where), t.name.split()[-1], t.name))


def counted(): return [t for t in tests() if t.result != A_TEST]
def carried(): return collections.Counter(p['protein_change'] for p in people_here() if p['protein_change'] != 'NR')
def named(idea): return ' '.join(IDEAS[idea])
def gene(c): return f"[{star(c)}]({PAGE}#/change/{quote(c)})"
def cite(pmid): (t,) = [t for t in tests() if t.pmid == pmid]; return f'[{t.name}]({t.link})'
def said(t): return t.name + (f", {', '.join(t.changes)}" if t.changes else '')


def given():
    """How many people had which help, as the page for exploring the people counts it, and the hearing aids, which it leaves out."""
    help_ = next(w for w in ways() if w['key'] == 'help'); n = collections.Counter(k for v in help_['values'] for k in v)
    return [(name, n[k], f'{PAGE}#/explore?help={key}') for k, (key, name, _) in enumerate(help_['states'])]


def hears_with_aids(): said_ = {p['record_id']: p['hearing_loss'] for p in data('individuals')}; return [p for p in people_here() if 'hearing aid' in said_[p['record_id']] and 'not use' not in said_[p['record_id']]]


def with_people(): return len({p['source_id'] for p in data('individuals')})


def bear_out(T):
    """The words below are written by hand. They hold for these papers."""
    of = lambda idea: [t for t in T if t.idea == idea]; one = lambda pmid: next(t for t in T if t.pmid == pmid); here, used = carried(), {c for t in T for c in t.changes}
    holds('TRIED.md', {
        'None of the tests was done in people': all(t.where != 'people' for t in tests()),
        'It helped in all papers that tried to switch off the altered copy, in mice and in cells of patients': all(t.result == 'helped' for t in of('copy')) and {t.where for t in of('copy')} == {'mouse model', 'patient cells'},
        'The papers in cells of patients did it for N98S, and one also for E396K': all('N98S' in t.changes for t in of('copy') if t.where == 'patient cells') and [t.pmid for t in of('copy') if 'E396K' in t.changes] == ['41267399'],
        'Only these two papers worked with mice': {t.pmid for t in T if t.where == 'mouse model'} == {'20421365', '40833344'},
        'Two papers tried something that did not help, and they stand in the text': {t.pmid for t in T if t.result == 'did not help'} == {'40833344', '35237613'},
        'The two papers on which change matters had two changes and a result in part': all(len(one(x).changes) == 2 and one(x).result == 'in part' for x in ('19458545', '23618875')),
        'The most common changes without a test': [c for c, _ in here.most_common() if c not in used][:3] == ['T88P', 'I384F', 'P440L'],
        'AI read 50 papers and found no medicine against the disease that was given to someone. Look for one in every new paper, and then change this number': with_people() == 50})


def tried_page():
    T = counted(); bear_out(T); here, used = carried(), {c for t in T for c in t.changes}; n = collections.Counter(t.result for t in T); copy = [t for t in T if t.idea == 'copy']; people, papers = len(people_here()), with_people()
    abstract = sum(t.read == 'abstract' for t in T); bare = [c for c, _ in here.most_common() if c not in used][:3]; dua, aids = cite('41267399'), hears_with_aids()
    out = ['# What has been tried as a treatment, and did it help?', '',
           f"In people, the papers here tell only of support and surgery, such as braces, walking aids and operations on the feet. In the laboratory, {len(T)} papers tried something in mice or in cells. {word(n['helped']).capitalize()} report that it helped, {word(n['in part'])} that it helped in part, and {word(n['did not help'])} that it did not. Switching off the altered copy of the gene has the most behind it: it helped in all {word(len(copy))} papers that tried it, in mice and in cells grown from patients.", '',
           WARNING, '', '![What has been tried as a treatment?](figures/tried.svg)', '',
           '## What it means for a study', '',
           f"- **In mice, the signs could be reversed after the disease had begun.** That was with P22S, when the altered gene was switched off ({cite('20421365')}). The mice had been built with a switch for it. So they show that the damage can be undone, and not how to do it in people.",
           f"- **In cells of patients, the altered copy was the target, and not the healthy one.** {word(len(copy) - 1).capitalize()} papers did this for N98S, with gene editing or an antisense drug, and one of them also for E396K. It matters how well people do with one healthy copy. Most seem to be well, and [this page has the evidence on both sides](ONE_COPY.md). Without any healthy copy, everyone on record is ill.",
           f"- **Nothing was tried for most people’s change.** The {word(len(used))} changes in these tests are carried by {sum(here[c] for c in used)} of the {people} people here. For {listed([f'{gene(c)} ({here[c]} people)' for c in bare])}, no paper tried anything. One paper cut at common differences beside the gene, and not at the change itself. Its authors argue that one cut could in principle serve people with different changes ({dua}). [What exists for each change](MODELS.md#how-much-there-is-by-change).",
           f"- **What helps with one change may not help with another.** Of two helper proteins, each worked with only one of the two changes that were tested, P8R and Q332P ({cite('19458545')}). With celastrol, the change decided which kind of nerve cell it helped ({cite('23618875')}).",
           f"- **Two ideas did not help.** SARM1 takes part when injured nerve fibers break down. When it was blocked in newborn mice with N98S, they became neither better nor worse. Its authors write that it may remain an option for some other forms of CMT ({cite('40833344')}). And three drugs meant to bring back the missing protein did not bring back enough to be found, and harmed the cells ({cite('35237613')}).", '',
           '## What people were given', '', f'None of the {papers} papers tells of a medicine against the disease itself. They tell of the help below, mostly when someone had it. So the real numbers are probably higher.', '']
    out += table(['Help', 'People'], [[f'[{name}]({to})', k] for name, k, to in given()] + [['Hearing aids', len(aids)]], ('People',))
    out += ['', f"How well it worked is not in this dataset. [When do people start to need help walking?](HELP_WALKING.md) shows at what age it began.", '',
            '## How sure can we be?', '', '**These are early tests. None of them shows that a person would get better.** All were done with mice or with cells in a dish.', '',
            '- **“Helped” means better in what the paper measured,** such as clumps of the protein or markers of damage. Only the two papers with mice could see how a body moves. “In part” means that it helped only some of the changes or cells that were tested, or that things became only partly better.',
            f"- **What fails is published less often.** So {n['helped'] + n['in part']} of {len(T)} says little about how often such ideas work.",
            f'- **AI sorted the results,** by the words of each paper, which stand in the tables below. {word(abstract).capitalize()} of the {len(T)} papers were read only in their abstract.',
            f'- **Only published work is here.** Trials are listed at [ClinicalTrials.gov]({TRIALS}), and plans and talks at meetings are not counted.', '',
            '## The tests, one by one', '', f'One row for each paper. One of the {len(tests())} was a laboratory test and no treatment, so it is not in the numbers above. Work that changed something in a cell only to learn how the protein behaves is not here. “Other cells” are cells that were given the altered gene in the laboratory. Q333P in a quote is Q332P: older papers, and the proteins of mice and rats, count it one higher.', '']
    for idea in IDEAS:
        some = [t for t in tests() if t.idea == idea]
        out += [f'### {named(idea)}', '', ABOUT[idea], '']
        out += table(['What was tried', 'Gene change', 'In', 'What came of it', 'In the paper’s words', 'Paper'], [[t.tried, ', '.join(map(gene, t.changes)) or 'not named', PLACES[t.where][1], f"**{RESULTS[t.result].capitalize()}.** {t.came}" if t.result in RESULTS else t.came, ' '.join(f'“{star(w)}”' for w in t.words), f'[{t.name}]({t.link})'] for t in some]) + ['']
    return out + ['[Models and laboratory studies](MODELS.md) has every study, also those that tested no treatment. The sorting is in [`tools/maps/tried.csv`](../tools/maps/tried.csv).', '', MADE]


def tried_chart(page=False, narrow=False):
    """Ideas from top to bottom, and how near to a patient from left to right. One mark for each paper."""
    T = counted(); d = Drawing(360 if narrow else 1000, 10, 'What has been tried as a treatment?', f"{len(T)} papers: {sum(t.result == 'helped' for t in T)} found that it helped, {sum(t.result == 'in part' for t in T)} that it helped in part, and {sum(t.result == 'did not help' for t in T)} that it did not. None was done in people.", page)
    bold = lambda x, y, words: d.add('text', text=words, x=x, y=y, class_='ink', style='font-weight:650')
    def mark(x, y, result):
        if result == 'did not help': return d.add('path', d=f'M{x - 4.5} {y - 4.5}l9 9m0 -9l-9 9', fill='none', stroke=SOFT, stroke_width=2.4, stroke_linecap='round')
        d.add('circle', cx=x, cy=y, r=5.6, fill=BLUE if result == 'helped' else '#fff', stroke=BLUE, stroke_width=2)
        if result == 'in part': d.add('path', d=f'M{x} {y - 5.6}a5.6 5.6 0 0 0 0 11.2z', fill=BLUE)
    def paper(x, y, t, wide):
        d.add('text', text=said(t), x=x + 20, y=y, class_='ink'); mark(x + 7, y - 4.5, t.result)
        d.add('rect', x=x - 2, y=y - 16, width=wide, height=23, fill='transparent', note=f'{t.name}, {PLACES[t.where][1]}. {t.tried}. {RESULTS[t.result].capitalize()}. {t.came}.', go=f"tried?at={named(t.idea).lower().replace(' ', '-')}")
    y = 0 if page else 34; x = 0
    for result, words in RESULTS.items(): mark(x + 7, y + 8, result); d.text(x + 20, y + 12.5, words); x += 40 + 6.6 * len(words)
    y += 30
    if narrow:
        for idea in IDEAS:
            d.line(0, y, 360, y); bold(0, y + 21, named(idea)); y += 30
            for t in (t for t in T if t.idea == idea): d.text(360, y + 13, PLACES[t.where][1], anchor='end'); paper(0, y + 13, t, 362); y += 24
            y += 10
        d.line(0, y, 360, y); bold(0, y + 21, 'In people: none of these'); d.height = y + 30; return d.svg()
    at = {'cell assay': 218, 'patient cells': 470, 'mouse model': 722, 'people': 906}
    for where, (head, _) in PLACES.items(): bold(at[where], y + 12, head)
    y += 24
    for idea, lines in IDEAS.items():
        d.line(0, y, 1000, y); rows = 0
        for k, line in enumerate(lines): bold(0, y + 22 + 17 * k, line)
        for where in PLACES:
            some = [t for t in T if t.idea == idea and t.where == where]; rows = max(rows, len(some))
            for k, t in enumerate(some): paper(at[where], y + 22 + 24 * k, t, 30 + 6.9 * len(said(t)))
            if not some: d.text(at[where], y + 22, 'none')
        y += max(24 * rows, 17 * len(lines) + 6) + 12
    d.line(0, y, 1000, y); d.height = y + 2; return d.svg()


if __name__ == '__main__':
    import sys
    if len(sys.argv) < 2: print('\n'.join(tried_page())); sys.exit()
    for narrow in (False, True): open(sys.argv[1] + ('-narrow' if narrow else '') + '.svg', 'w', encoding='utf-8').write(tried_chart(False, narrow))
