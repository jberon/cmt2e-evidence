"""Does a search for CMT2E find the people who have it? NAMES.md and its chart, by way of make_answers.py.

Papers call this disease by many names. This counts the people under each name, and what a few searches of PubMed and Europe PMC find of the papers that describe them.

data/                         the people, and what the papers call their disease, matched to standard names in tools/maps/disease_map.csv
screening/not-included.csv    the papers on people with an NEFL change that could not be used, as a second test of the searches
tools/maps/searches.csv       what each search finds, written by try_searches.py
"""
import collections, datetime, functools
from urllib.parse import quote
from answering import holds, made
from common import data, link, many, read, short, star
from make_figures import BLUE, Drawing, cells
from make_summaries import PAGE, WARNING, change, listed, people_here, table, word

MADE, CMT = made('answer_names.py'), 'Charcot-Marie-Tooth disease'
OMIM = {f'{CMT}, axonal, type 2E': 607684, f'{CMT}, demyelinating, type 1F': 607734, f'{CMT}, dominant intermediate G': 617882}   # the three names that OMIM has for disease from changes in NEFL
TWO_COPIES = f'{CMT} type 2B5'; OWN = (*OMIM, TWO_COPIES)   # Orphanet, and Mondo after it, have a fourth, for people with two changed copies. OMIM keeps those under type 1F
OLDER = 'NEFL, or its older names with Charcot-Marie-Tooth or neuropathy'
# Looked up in the texts: NEFL stands only in an extra file of these papers, and in the last paper itself, whose text Europe PMC does not hold.
ONLY_IN_A_FILE, NO_TEXT = {'PMC10876633', 'PMC12663307', 'PMC13438984', 'PMC5502059', 'PMC7086001', 'PMC8962085'}, {'32657593'}
OTHER = '#b9c3cc'
Search = collections.namedtuple('Search', 'where name words all found people unused link')   # found: the papers here that it finds. people: how many people with signs these describe. unused: how many it finds of the papers that could not be used


@functools.cache
def ill(): return [p for p in people_here() if p['disease'] != 'NR']
@functools.cache
def papers():
    """Every paper that describes someone with signs, with those people of ill() whom it describes. Someone in two papers is under both."""
    out, same = {}, {p['record_id']: p for p in ill()}
    for a in data('individuals'):
        if a['affected'] == 'yes': out.setdefault(a['source_id'], set()).add(a['duplicate_of'] if a['duplicate_of'] in same else a['record_id'])
    if set().union(*out.values()) != set(same): raise SystemExit('answer_names.py: the people of the papers are not the people with signs')
    return out


def people_in(some): return len(set().union(*(papers()[s] for s in some))) if some else 0
def unused(): return [r for r in read('screening', 'not-included.csv') if r['pmid'].isdigit() and r['nefl_people'] != 'none']
def called(): return sorted(cells(ill(), 'disease').items(), key=lambda x: (-len(x[1]), x[0]))
def brief(name): return 'CMT, no type given' if name == CMT else name.replace(f'{CMT}, dominant intermediate G', 'CMT, dominant intermediate type G').replace(f'{CMT}, axonal,', 'CMT').replace(f'{CMT}, demyelinating,', 'CMT').replace(CMT, 'CMT')
def under(name): return f'{PAGE}#/people?disease={quote(name)}'


@functools.cache
def searches():
    out, rows = {}, read('tools', 'maps', 'searches.csv')
    if {(int(r['papers_looked_for']), int(r['unused_looked_for'])) for r in rows} != {(len(papers()), len(unused()))}: raise SystemExit('answer_names.py: the papers on people with an NEFL change are not the same as when the searches were run. Run tools/try_searches.py again')
    for r in rows:
        found = set(r['papers_found'].split('; '))
        out[r['where'], r['search_for']] = Search(r['where'], r['search_for'], r['exact_words'], int(r['papers_in_all']), found, people_in(found), 0 if r['unused_found'] == 'none' else len(r['unused_found'].split('; ')), r['link'])
    return out


def read_on(): (day,) = {r['read_on'] for r in read('tools', 'maps', 'searches.csv')}; return f'{(d := datetime.date.fromisoformat(day)).day} {d:%B %Y}'


def names_chart(page=False, narrow=False):
    """One bar for each name, as long as the number of people with signs who have it."""
    rows, most = called(), len(called()[0][1]); W, step, left = (360, 37, 0) if narrow else (1000, 26, 320)
    top = (0 if page else 34) + 34; X = lambda n: left + n * (W - left - 34) / most
    d = Drawing(W, top + step * len(rows) - (4 if narrow else 0), 'Under which names are people with NEFL changes described?', f"The number of people with signs under each name. CMT type 2E is the name for {len(dict(rows)[OWN[0]])} of {len(ill())}.", page)
    at = 0
    for fill, words in ((BLUE, 'a name for NEFL disease'), (OTHER, 'another name')):
        d.add('rect', x=at, y=top - 31, width=11, height=11, rx=2, fill=fill); d.text(at + 17, top - 21, words); at += 17 + len(words) * 6.6 + 18
    for k, (name, ps) in enumerate(rows):
        y, n = top + k * step, len(ps); tip = f"{brief(name)}: {many(n, 'person', 'people')} in {many(len({p['family_key'] for p in ps}), 'family', 'families')}, from {many(len({p['source_id'] for p in ps}), 'paper')}"
        own = {'class_': 'ink'} | ({'style': 'font-weight:650'} if name in OWN else {})
        if narrow: d.add('text', text=brief(name), x=0, y=y + 12, **own)
        else: d.add('text', text=brief(name), x=left - 12, y=y + 13, text_anchor='end', **own)
        bar = y + (18 if narrow else 3); d.add('rect', x=left, y=bar, width=max(X(n) - left, 3), height=13, rx=2, fill=BLUE if name in OWN else OTHER, note=tip, go=under(name).removeprefix(PAGE)); d.text(X(n) + 7, bar + 11, str(n), 'ink')
    return d.svg()


def bear_out(S):
    """The papers that no search for the gene finds, when the words of the page still hold."""
    P, E = (lambda name: S['PubMed', name]), (lambda name: S['Europe PMC', name]); tried = set(papers()); by = collections.defaultdict(set)
    for p in ill(): by[p['protein_change']].add(p['disease'])
    spastic = [p for p in ill() if p['disease'] == 'hereditary spastic paraplegia']; first = {s['source_id'] for s in data('sources') if s['found_in'] == 'first search'}
    holds('NAMES.md', {
        'it misses most of them': P('CMT2E').people < len(ill()) / 2 and len(P('CMT2E').found) < len(tried) / 2,
        'the gene finds more than the name, and full texts more than abstracts': len(P('CMT2E').found) < len(P('NEFL').found) < len(E('NEFL').found) and P('CMT2E').unused < P('NEFL').unused < E('NEFL').unused,
        'no search for the gene finds them all': all(s.found < tried for s in S.values()),
        'six papers name the gene only in an extra file, and Europe PMC does not hold the text of a seventh': tried - E('NEFL').found == ONLY_IN_A_FILE | NO_TEXT,
        'the older names find none here that NEFL does not, and more of the others': P(OLDER).found == P('NEFL').found and P(OLDER).unused > P('NEFL').unused,
        'E396K and N98S go by each of the three names that OMIM has': all(set(OMIM) <= by[c] for c in ('E396K', 'N98S')),
        'CMT type 2B5 is for people with two changed copies': all(p['zygosity'] == 'homozygous' for p in ill() if p['disease'] == TWO_COPIES),
        'nearly all the people with spastic paraplegia are from one paper': collections.Counter(p['source_id'] for p in spastic).most_common(1)[0][1] >= .9 * len(spastic),
        'most papers were first found by a search for NEFL': len(tried & first) > len(tried) / 2,
    })


def names_page():
    S, rows, title = searches(), called(), {s['source_id']: short(s) for s in data('sources')}; bear_out(S); N, tried, shut = len(ill()), len(papers()), len(unused())
    P, E = (lambda name: S['PubMed', name]), (lambda name: S['Europe PMC', name]); by = dict(rows); own = [len(by[n]) for n in OWN]; fewest = 5
    both = E('NEFL with Charcot-Marie-Tooth or neuropathy'); cite = lambda some: listed([link(s, title[s]) for s in sorted(some, key=lambda s: title[s])])
    changes_ = {c: ps for c, ps in cells(ill(), 'protein_change').items() if c != 'NR'}; V = {v['protein_short']: v for v in data('variants')}; names = lambda c: {p['disease'] for p in changes_[c]}
    largest = max(P('CMT2E').found, key=lambda s: len(papers()[s])); one, many_ = collections.Counter(p['source_id'] for p in by['hereditary spastic paraplegia']).most_common(1)[0]
    first = sum(s['found_in'] == 'first search' and s['source_id'] in papers() for s in data('sources')); only = N - people_in(set(papers()) - ONLY_IN_A_FILE)
    out = ['# Does a search for CMT2E find the people who have it?', '',
           f"It misses most of them. Papers describe people with NEFL changes under {len(rows)} names, and CMT2E is the name for only {own[0]} of the {N} who are ill. In PubMed, “CMT2E” finds {word(len(P('CMT2E').found))} of the {tried} papers that describe them, with {P('CMT2E').people} of the people. The name of the gene, NEFL, finds {len(P('NEFL').found)}. In Europe PMC, which also searches full texts, it finds {len(E('NEFL').found)}.", '',
           WARNING, '', '![Under which names are people with NEFL changes described?](figures/names.svg)', '',
           '## What it means for a study', '',
           f"- **Search for the gene, and search full texts.** In Europe PMC, [NEFL together with Charcot-Marie-Tooth or neuropathy]({both.link}) gives {both.all:,} papers, and {len(both.found)} of the {tried} are among them. In PubMed, [NEFL]({P('NEFL').link}) gives {P('NEFL').all:,}, with {len(P('NEFL').found)} of the {tried}. Put it in quotation marks there, or PubMed adds other words of its own. Or start from [the list of papers here](LITERATURE.md), which can be opened in Zotero and EndNote.",
           f"- **Ask for the gene, not for the name.** A register or a trial that asks for people with CMT2E can miss those whose letter says CMT type 1F, dominant intermediate CMT type G, spastic paraplegia or only CMT. The {len(changes_['E396K'])} people with E396K go by {word(len(names('E396K')))} names, and the {len(changes_['N98S'])} with N98S by {word(len(names('N98S')))}.",
           f"- **Four of the names mean disease from NEFL.** OMIM, the catalogue of inherited diseases, has {listed([f'[{brief(n)}](https://omim.org/entry/{i})' for n, i in OMIM.items()])}, which differ in how fast the nerves carry signals. Orphanet, the list of rare diseases, has a fourth for people with two changed copies, [{brief(TWO_COPIES)}](https://www.orpha.net/en/disease/detail/228374). Together the four are the names for {sum(own)} of the {N} people.",
           f"- **If you write about someone with an NEFL change, name the gene in the title or the abstract.** PubMed does not find {tried - len(P('NEFL').found)} of the {tried} papers by the gene, and so passes over {N - P('NEFL').people} people. {word(len(ONLY_IN_A_FILE)).capitalize()} papers name it only in an extra file, which neither search reads. {word(only).capitalize()} people are in those alone: {cite(ONLY_IN_A_FILE)}.", '',
           '## How sure can we be?', '',
           f"**It is sure for these {tried} papers. Of all the papers that exist, each search finds a smaller share than it does here.** Papers that nobody has found yet are missing from the count, and they are the hardest to find.", '',
           f"- **Compare the names with each other, and do not read a number as the share that a search finds.** {first} of the {tried} papers were first found by [searching Europe PMC for NEFL](../protocol/SCREENING.md), so it is no surprise that NEFL finds most of them there. Embase and Scopus, two databases behind a subscription, were not tried.",
           f"- **Papers that could not be used show the same.** {shut} more papers on people with an NEFL change are [behind a subscription or keep their rights](LITERATURE.md). In PubMed, “CMT2E” finds {P('CMT2E').unused} of them and NEFL {P('NEFL').unused}. Older ones write NF-L or neurofilament light, and with [these names as well]({P(OLDER).link}) PubMed finds {P(OLDER).unused}.",
           f"- **One large paper decides much.** {len(papers()[largest])} of the {P('CMT2E').people} people whom “CMT2E” finds in PubMed are in {link(largest, title[largest])}. And {many_} of the {len(by['hereditary spastic paraplegia'])} people with hereditary spastic paraplegia are in {link(one, title[one])}.",
           '- **The names are the closest standard ones.** Papers use words of their own. AI matched them to the names in Mondo, a list of diseases, and [`tools/maps/disease_map.csv`](../tools/maps/disease_map.csv) shows every match.',
           f"- **The searches are of {read_on()}.** They will find more later, here and in all.", '',
           '## The numbers', '', f'### The {len(rows)} names', '', f'Of the {N} people with signs. Each has one name here, the standard name closest to the paper’s words. The short forms in the chart leave out “axonal” and “demyelinating”.', '']
    out += table(['Name', 'People', 'Families', 'Papers', 'Mostly in people with'], [[f'[{name}]({under(name)})', len(ps), len({p['family_key'] for p in ps}), len({p['source_id'] for p in ps}), ', '.join(f'{star(k)} {c}' for k, c in collections.Counter(p['protein_change'] for p in ps if p['protein_change'] != 'NR').most_common(6))] for name, ps in rows], ('People', 'Families', 'Papers'))
    out += ['', '### What each search finds', '', f'{tried} papers describe people with signs, and {shut} more on people with an NEFL change could not be used. A search that gives more papers in all leaves more to read.', '']
    heads = ('Papers it gives in all', f'Of the {tried} papers here', f'Of the {N} people', f'Of the {shut} papers not used')
    out += table(['Where', 'Search for', *heads], [[s.where, f'[{s.name}]({s.link})', f'{s.all:,}', len(s.found), s.people, s.unused] for s in S.values()], heads)
    out += ['', f'### One change, many names', '', f'The changes with at least {word(fewest)} people with signs.', '']
    some = sorted((c for c in changes_ if len(changes_[c]) >= fewest), key=lambda c: (-len(changes_[c]), int(V[c]['codon'])))
    out += table(['Change', 'People with signs', 'Names', 'Which, with the number of people'], [[change(V[c]), len(changes_[c]), len(names(c)), ', '.join(f'{brief(k)} ({n_})' for k, n_ in collections.Counter(p['disease'] for p in changes_[c]).most_common())] for c in some], ('People with signs', 'Names'))
    out += ['', '### Where the numbers come from', '',
            '- **Who counts.** Everyone with signs, each person once. Someone who is in two papers is found when either of them is. People without signs have no name for their disease.',
            '- **PubMed** searches titles, abstracts and index words. **Europe PMC** also searches the full text of the papers that it holds. Here it was asked only for papers that are in PubMed too.',
            '- **The exact words** of each search, and the papers that it finds, are in [`tools/maps/searches.csv`](../tools/maps/searches.csv). [`tools/try_searches.py`](../tools/try_searches.py) runs them again.', '', MADE]
    return out


if __name__ == '__main__':
    import sys
    if len(sys.argv) < 2: print('\n'.join(names_page())); sys.exit()
    for narrow in (False, True): open(sys.argv[1] + ('-narrow' if narrow else '') + '.svg', 'w', encoding='utf-8').write(names_chart(False, narrow))
