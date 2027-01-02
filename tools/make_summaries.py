"""Write the pages in summaries/ from data/. Run after make_figures.py and make_trees.py.

VARIANTS.md    every NEFL change that a paper or ClinVar names, and what is known about it
PHENOTYPES.md  what each change looks like in the people here
CURATION.md    the published evidence, for people who classify variants
COHORTS.md     where people with NEFL changes have been found, and how often
OUTCOMES.md    what has been measured, how it runs with age, and who was examined more than once
MODELS.md      animals, patient cells and laboratory tests, by change
LITERATURE.md  every paper, what it holds and why some are left out
TREES.md       the family trees that papers print, drawn again
GAPS.md        what is still missing: changes nobody has studied, measures nobody has taken

No page is edited by hand. Counts of people leave out anyone already counted from another paper.
"""
import collections, datetime, functools, os, re, statistics
from urllib.parse import quote
from common import GNOMAD, GNOMAD_READ, ROOT, by_people, counted, data, letters, link, many, middle, number, plain, read, save, short, star, tally, url
from common import place as in_paper
from make_analysis import results_for
from make_figures import WALKS, cells, dated, interval, measured_rows, ruled_out, screened, young
from make_genome_files import browser
from make_trees import about, counts, names, numbers, parents, trees

PAGE = 'https://jberon.github.io/cmt2e-evidence/'
CLINVAR_READ = '1 January 2027'
WARNING = by_people()['warns'] + ' Open the paper before you rely on a value.'
REPO_ONLY = ' <!-- not on the web page -->'
MADE = 'Written by `tools/make_summaries.py` from the files in `data/`. Do not edit by hand.' + REPO_ONLY
dash = lambda x: '—' if x in ('', 'NR', None) else x


def table(head, rows, right=()):
    """A Markdown table. `right` lists the columns of numbers."""
    return ['| ' + ' | '.join(head) + ' |', '|' + '|'.join('---:' if h in right else '---' for h in head) + '|'] + ['| ' + ' | '.join(str(c) for c in r) + ' |' for r in rows]


def change(v, page=True):
    """The short name, linked to the web page, with the DNA change."""
    short, dna = v.get('protein_short') or v['protein_change'], v.get('cdna_normalised') or v['dna_change']
    if short == 'NR': short, dna = dna, 'NR'
    name = f"[{star(short)}]({PAGE}#/change/{quote(short)})" if page else star(short)
    return name + (f' {dna}' if dna != 'NR' else '' if short.startswith('c.') else ' (DNA change not certain)')


def clinvar(v):
    kind = v['clinvar_class']
    if kind == 'NR': return 'cannot be looked up'
    if kind == 'not in ClinVar': return kind
    stars = {'criteria provided, multiple submitters, no conflicts': '2 stars', 'criteria provided, single submitter': '1 star', 'criteria provided, conflicting classifications': '1 star', 'reviewed by expert panel': '3 stars'}.get(v['clinvar_review_status'], '0 stars')
    words = kind.replace(' classifications of pathogenicity', '').replace('/Likely', ' or likely').replace('listed, no class given', 'listed without a class')
    text = f"{words}, {stars}"
    number_ = re.search(r'VCV0*(\d+)', v.get('clinvar_id', ''))
    return f'[{text}](https://www.ncbi.nlm.nih.gov/clinvar/variation/{number_[1]}/)' if number_ else text


def rare(v):
    """How often gnomAD found it, in its exomes and genomes together: as a share of chromosomes, and how many times it was seen."""
    if v['gnomad_exomes_alleles'] == 'NR': return '—'
    seen, of = copies(v), read_there(v['variant_id'])
    return f"about 1 in {float(f'{of / seen:.2g}'):,.0f} (seen {many(seen, 'time')}{', but gnomAD marks the place as hard to read' if v['variant_id'] in hard_to_read() else ''})" if seen else 'not seen'


@functools.cache
def hard_to_read(): return {r['variant_id'] for r in read('tools', 'maps', 'gnomad.csv') if 'marks this place as hard to read' in r['notes']}


def copies(v): return int(v['gnomad_exomes_alleles']) + int(v['gnomad_genomes_alleles'])


@functools.cache
def read_there(change=None):
    """How many chromosomes gnomAD read at the place of a change, or at most at any place here. It does not say so for a part in which the change is not listed. That part then counts with its most."""
    rows = read('tools', 'maps', 'gnomad.csv'); numbers = lambda part, some: [int(r[part]) for r in some if r[part] != 'NR']
    return sum(max(numbers(part, [r for r in rows if r['variant_id'] == change]) or numbers(part, rows)) for part in ('exomes_read', 'genomes_read'))


PROGRAMS = {'alphamissense': ('AlphaMissense', 3), 'esm1b': ('ESM1b', 1)}


def predicted(v, program):
    """The score of a prediction program, and how far it counts as evidence."""
    level = v[program + '_evidence']
    return '—' if level == 'NR' else f"{float(v[program]):.{PROGRAMS[program][1]}f} ({'counts neither way' if level == 'none' else level})".replace('-', '−')


def judged():
    """The missense changes that ClinVar has settled, one row for each change of the protein: disease-causing or likely so, first those that both
    programs give evidence for and then those that neither does, and harmless or likely so. Stops if the programs disagree on one of them."""
    sure = {v['protein_short']: v for v in data('variants') if v['alphamissense'] != 'NR' and not v['clinvar_class'].startswith('Conflicting')}.values()
    flags = lambda v: sum(v[p + '_evidence'].startswith('PP3') for p in PROGRAMS)
    harmful, harmless = ([v for v in sure if kind in v['clinvar_class']] for kind in ('athogenic', 'enign'))
    caught, missed = ([v for v in harmful if flags(v) == n] for n in (2, 0))
    if len(caught) + len(missed) != len(harmful) or any(map(flags, harmless)) or max(int(v['codon']) for v in missed) >= int(caught[0]['codon']):
        raise SystemExit('judged(): what the guides say about the prediction programs is no longer true')
    return caught, missed, harmless


def rank_correlation(pairs):
    """Spearman's: 1 if one always rises with the other, 0 if they are unrelated."""
    def ranks(v):
        first = {}
        for i, x in enumerate(sorted(v)): first.setdefault(x, []).append(i)
        return [statistics.mean(first[x]) for x in v]
    return statistics.correlation(*(ranks(v) for v in zip(*pairs)))


word = lambda n: 'no one two three four five six seven eight nine ten'.split()[n] if n <= 10 else f'{n:,}'


def people_here():
    return [p for p in data('analysis') if p['count_this_person'] == 'yes']


REVIEW = 'PMC5580821'


def review():
    """How many people and families a 2017 review counted up to July 2016, and how many people here are from papers of those years
    or are the review's own patients, whom it counted too."""
    total = lambda *columns: sum(int(r[c]) for r in data('published_counts') for c in columns if number(r[c]) is not None)
    year = {s['source_id']: int(s['year']) for s in data('sources')}
    return total('people_in_families', 'people_without_affected_relatives'), total('families'), sum(year[p['source_id']] <= 2016 or p['source_id'] == REVIEW for p in people_here())


def reviewed(s):
    """What the 2017 review counts for one change. It names three changes without counting anyone, and counts two changes of the DNA together that alter the protein in the same way."""
    if s['review_families_to_2016'] == 'NR': return 'named, not counted' if s['variant_id'] in {r['variant_id'] for r in data('published_counts')} else 'counted with ' + next(r['variant_id'].removeprefix('NEFL:') for r in data('published_counts') if s['dna_change'] in r['notes'])
    return f"{s['review_people_to_2016']} in {many(int(s['review_families_to_2016']), 'family', 'families')}" if s['review_families_to_2016'] != '0' else '—'


def laboratory(s):
    """How many papers studied one change, by kind."""
    n = {c: int(s[c + '_studies']) for c in ('mouse', 'patient_cell', 'patient_tissue', 'cell_and_protein')}
    return ', '.join(x for x in (many(n['mouse'], 'mouse study', 'mouse studies') if n['mouse'] else '', f"{n['patient_cell']} in patient cells" if n['patient_cell'] else '', f"{n['patient_tissue']} in patient tissue" if n['patient_tissue'] else '',
                                 f"{n['cell_and_protein']} in cells or on protein" if n['cell_and_protein'] else '') if x) or 'none found'


# ---------------------------------------------------------------- VARIANTS
def variants():
    V, S = {v['variant_id']: v for v in data('variants')}, data('variant_summary')
    here = sorted((s for s in S if s['why_listed'] in ('people here', 'second change of a person here')), key=lambda s: (-int(s['people']), int(s['codon'])))
    named = [s for s in S if s['why_listed'] == 'named in a paper']; only = [s for s in S if s['why_listed'] == 'ClinVar only']
    main = [s for s in here if s['people'] != '0']; proteins = cells(main, 'protein_change'); shared = [c for c, ss in proteins.items() if len(ss) > 1]
    nobody = sum(p['protein_change'] == 'NR' for p in people_here())
    out = ['# Every NEFL change on record', '',
           f'{len(S)} changes: {len(here)} carried by people described one by one here, {len(named)} more that a paper names or counts, and {len(only)} that only ClinVar lists as disease-causing.',
           f'Each name opens the page for that change on the [web page]({PAGE}), with every person, paper and quote.' + REPO_ONLY, '', WARNING, '',
           f'**On the genome:** open them all in the UCSC Genome Browser, on [GRCh38]({browser("hg38")}) or [GRCh37]({browser("hg19")}), or take them as [VCF and BED files](../docs/genome/README.md).', '',
           f'How many there are depends on what is counted. Of the {len(here)}, {word(len(here) - len(main))} are carried only beside another change. The other {len(main)} are changes in the DNA, and they make {len(proteins)} altered proteins, '
           f'because {" and ".join(star(c) for c in shared)} can each come from two changes in the DNA.', '',
           '![Every published person here, by gene change and the age when it began](figures/people-by-change.svg)', '',
           '## Changes carried by people here', '',
           '**The number of people here does not show how common a change is.** Only papers that allow reuse could be read in full. The columns "In papers not used" and '
           f'"In the 2017 review" show how much more there is. That review (Horga and colleagues, {link(REVIEW)}) counted {review()[0]} people published up to July 2016. Only {review()[2]} of the people here are among them.', '']
    rows = []
    for s in here:
        v = V[s['variant_id']]
        extra = f" +{s['people_with_it_as_second_change']} beside another change" if s['people_with_it_as_second_change'] != '0' else ''
        rows.append([change(v), v['domain'], s['people'] + (' †' if s['possible_repeats'] != '0' else '') + extra, s['families'], s['unaffected_carriers'], s['papers_not_readable_here'], reviewed(s), clinvar(v), rare(v), laboratory(s)])
    out += table(['Change', 'Part of the protein', 'People here', 'Families', 'Carriers without signs', 'In papers not used', 'In the 2017 review', 'ClinVar', 'In gnomAD', 'Laboratory studies'], rows, ('People here', 'Families', 'Carriers without signs', 'In papers not used'))
    silent = collections.Counter(p['protein_change'] for p in people_here() if p['only_in_family_tree'] == 'yes')
    out += ['', '† One or more may be the same person as someone else here. [`data/duplicates.csv`](../data/duplicates.csv) says who and why.',
            f'{word(sum(silent.values())).capitalize()} of the people here are known only from a drawing of their family, with nothing about how ill they are: {", ".join(f"{star(c)} ({n})" for c, n in silent.most_common())}.',
            f'{many(nobody, "person is", "people are")} not in this table, because the paper does not name the change.', '',
            '## Changes that a paper names or counts, with nobody described here', '']
    counted_only = lambda i: '; '.join(f"{r['people']} ({link(r['source_id'], short(r))})" for r in data('variant_literature') if r['variant_id'] == i and r['kind'] == 'counted or named only' and r['people'] != 'NR') or '—'
    out += table(['Change', 'Part of the protein', 'Papers not used that report people', 'Papers that only name or count it', 'People they count', 'In the 2017 review', 'ClinVar', 'In gnomAD', 'Laboratory studies'],
                 [[change(V[s['variant_id']]), V[s['variant_id']]['domain'], s['papers_not_readable_here'], s['papers_that_only_count_or_name_it'], counted_only(s['variant_id']), reviewed(s), clinvar(V[s['variant_id']]), rare(V[s['variant_id']]), laboratory(s)] for s in named],
                 ('Papers not used that report people', 'Papers that only name or count it'))
    out += ['', '## Disease-causing in ClinVar, and in no paper found', '',
            'A laboratory sent each of these to ClinVar as disease-causing or likely so. No published person was found for any of them.', '']
    out += table(['Change', 'Part of the protein', 'Effect', 'ClinVar', 'In gnomAD'], [[change(V[s['variant_id']]), V[s['variant_id']]['domain'], V[s['variant_id']]['consequence'], clinvar(V[s['variant_id']]), rare(V[s['variant_id']])] for s in only])
    odd = [v for v in V.values() if v['also_written_as'] != 'NR' or v['consistent'] == 'no']
    out += ['', '## Other names for the same change', '',
            'Older papers number NEFL differently. Mouse and rat proteins have one more amino acid from about position 268 on, so work in animals often prints a number one higher. Some papers on people do the same, and a few leave out the first '
            'amino acid and print one lower. Every name here is on NM_006158.5 and NP_006149.2.', '']
    out += table(['Change here', 'Also printed as', 'Note'], [[change(v), star(v['also_written_as']) if v['also_written_as'] != 'NR' else star(v['protein_as_printed']), star(v['normalisation_note']) if v['consistent'] == 'no' else ''] for v in odd])
    out += ['', '## How to read the columns', '',
            f'- **ClinVar** was read on {CLINVAR_READ}. The class is ClinVar\'s, not this dataset\'s. More stars mean more review: 1 star is one laboratory with stated criteria, 2 stars several that agree.',
            f'- **In gnomAD** is the share of chromosomes that carry it among {GNOMAD:,} people who were not chosen for having this disease, and how many times it was seen. gnomAD was read on {GNOMAD_READ} (version 4.1.2). "Not seen" means that it has no confirmed copy of the change. Figures from other collections are in [`data/variants.csv`](../data/variants.csv).',
            '- **In the 2017 review** has a dash where that review does not list the change.',
            '- **Laboratory studies** counts papers. [MODELS.md](MODELS.md) lists them.', '- [`data/variant_summary.csv`](../data/variant_summary.csv) has this table as a file, and [`data/variant_literature.csv`](../data/variant_literature.csv) names every paper behind it.', '', MADE]
    return out


# ---------------------------------------------------------------- PHENOTYPES
SIGNS = [('pes_cavus', 'High arches'), ('ataxia', 'Ataxia of any kind'), ('hearing_loss', 'Hearing loss'), ('motor_delay', 'Late motor milestones'), ('tremor', 'Tremor'), ('pyramidal_signs', 'Pyramidal signs'), ('scoliosis', 'Scoliosis'),
         ('facial_weakness', 'Facial weakness'), ('cognitive_or_learning_problem', 'Cognitive or learning problem'), ('loss_of_ambulation', 'Can no longer walk, or never could'), ('romberg_sign', 'Positive Romberg test'),
         ('sensory_ataxia', 'Sensory ataxia'), ('cerebellar_signs', 'Cerebellar signs'), ('cerebellar_atrophy', 'Cerebellar atrophy on MRI'), ('vibration_sense_reduced', 'Reduced sense of vibration'),
         ('foot_weakness', 'Weak feet or ankles'), ('hand_weakness', 'Weak hands'), ('sensory_loss', 'Loss of feeling')]
NERVES = [('median_motor_velocity_m_s', 'Median nerve, motor speed, m/s'), ('median_cmap_mv', 'Median nerve, motor response, mV'), ('ulnar_motor_velocity_m_s', 'Ulnar nerve, motor speed, m/s'), ('ulnar_cmap_mv', 'Ulnar nerve, motor response, mV'),
          ('peroneal_cmap_mv', 'Peroneal nerve, motor response, mV'), ('sural_snap_uv', 'Sural nerve, sensory response, µV')]


def ways(ps):
    """Of the people with signs, how many have the age when it began as one age, as a range, only as a word, and not at all."""
    n = collections.Counter(p['onset_known_as'] for p in ps if p['affected'] == 'yes')
    return [n[way] for way in ('one age', 'range', 'word', 'NR')]


def one_age(ps): return sorted(float(p['onset_min_years']) for p in ps if p['onset_known_as'] == 'one age')


def ages(ps):
    """The ages when it began: the numbers, and how many people have only a range or a word, or nothing."""
    one, ranges, words, none = ways(ps)
    if not one + ranges + words: return 'not given' if none else '—'
    return '; '.join(x for x in (middle(one_age(ps)) if one else '', f'a range in {ranges}' if ranges else '', f'only a word in {words}' if words else '', f'not given in {none}' if none else '') if x)


def home(ps):
    """How a sentence speaks of the papers behind some people: "the paper gives" and "it does" where all come from one, "the papers give" and "they do" otherwise."""
    return ('paper', 's', 'it', 'does') if len({p['source_id'] for p in ps}) == 1 else ('papers', '', 'they', 'do')


def when(ps):
    """Sentences on when the disease began in a group of people: what the papers give, and for how many of those with signs."""
    ill, a, (one, ranges, words, none) = [p for p in ps if p['affected'] == 'yes'], one_age(ps), ways(ps); n, (papers, s, they, do) = len(ill), home(ill or ps)
    if not one + ranges + words: return [f'The {papers} {do} not say when the disease began.'] if n else []
    pick, years = lambda way: [p for p in ill if p['onset_known_as'] == way], lambda x: 'birth' if x == 0 else f"{plain(x)} year{'s' if x != 1 else ''}"
    low, high = (f([float(p[c]) for p in pick('range')] or [0]) for f, c in ((min, 'onset_min_years'), (max, 'onset_max_years')))
    bounds = f'that ends by age {plain(high)}' if low < 1 else f'from {plain(low)} to {plain(high)} years'
    band = ' or '.join(sorted({p['onset_group'].replace('under 2', 'an age under 2').removesuffix(', age not given') for p in pick('word')}))
    if n == 1: return [f"The disease began at {'age ' if a[0] else ''}{plain(a[0]) if a[0] else 'birth'}." if one else f'The paper gives a range for when the disease began, {bounds}.' if ranges else f'The paper gives no age for when the disease began, only a word for {band}.']
    who = 'people' if n == len(ps) else 'people with signs'; unclear = {p['record_id'] for p in pick('NR')}
    span = '' if not one else years(a[0]) + ' in each' * (one > 1) if a[0] == a[-1] else f'{plain(a[0])} and {years(a[-1])}' if one == 2 else f'from {plain(a[0])} to {years(a[-1])}, with a median of {plain(statistics.median(a), 1)}'
    first = (f"The {papers} give{s} the age when the disease began for {'both' if n == 2 else f'all {n}'} {who}: {span}." if one == n else f'For {one} of the {n} {who}, the {papers} give{s} one age for when the disease began: {span}.' if one
             else f'The {papers} give{s} no single age for when the disease began.')
    of = lambda k, i: f'{k} more {they} give{s}' if one and not i else f"{'both' if k == n == 2 else f'{k} of the {n}'} {who} {they} give{s}" if not i else str(k)
    rest = [f'{of(ranges, 0)} a range {bounds}'] * bool(ranges) + [f'{of(words, bool(ranges))} only a word for {band}'] * bool(words)
    vague = ' or '.join(sorted({f"“{p['onset_text']}”" for p in data('individuals') if p['record_id'] in unclear and p['onset_text'] != 'NR'}))
    return [first] + [f"For {', and for '.join(rest)}."] * bool(rest) + [f"For the other {none if none > 1 else 'one'} {they} {do} not say{f', or say{s} only {vague}' if vague else ''}."] * bool(none)


def without_doubtful(people, by):
    """The same middle ages without the people who may be in twice, and without those whom their paper counts but did not test."""
    def it(ps):
        all_, sure = (middle(one_age(some)) for some in (ps, [p for p in ps if p['possible_repeat'] == p['change_assumed'] == 'no']))
        return 'still ' * (all_.split()[0] == sure.split()[0]) + sure
    twice, untested = (sum(p[c] == 'yes' for p in people) for c in ('possible_repeat', 'change_assumed'))
    return (f"**Without the doubtful ones.** {word(twice).capitalize()} of the people may be the same as someone else here, and {word(untested)} was not tested for the change. Without them, the median for everyone is {it(people)}. "
            f"For N98S it is {it(by['N98S'])}, and for T88P {it(by['T88P'])}.")


@functools.cache
def groups_tested():
    """For each paper: the groups of people in which it found someone with an NEFL change. A paper on single people or families has none."""
    return cells([c for c in data('cohorts') if c['n_nefl'] != '0'], 'source_id')


def came_from(ps):
    """The papers behind a group of people, the largest first: its ID, its name, how many of the people it describes, and whom it looked at. Where a paper has more than
    one group, the first is the one that says whom it looked at."""
    return [[i, some[0]['paper'], len(some), next((c['who_was_tested'] for c in groups_tested().get(i, [])), 'NR')]
            for i, some in sorted(cells(ps, 'source_id').items(), key=lambda x: (-len(x[1]), x[1][0]['paper'], x[0]))]


@functools.cache
def on_record():
    """How much is on record for each person: the signs that the paper says are there or not, the nerve results, and one for each other kind of result."""
    out = collections.Counter(r['record_id'] for t in ('phenotypes', 'electrophysiology') for r in data(t))
    out.update(who for t in ('scores', 'strength', 'imaging', 'biopsies', 'blood_tests', 'walking') for who in {r['record_id'] for r in data(t)})
    return out


def read_first(ps):
    """Where more than three papers describe some people, up to three that tell the most about them: the ID, the name, and how many of the people it describes."""
    papers = {i: (sum(on_record()[p['record_id']] for p in some), some) for i, some in cells(ps, 'source_id').items()}
    return [[i, some[0]['paper'], len(some)] for i, (n, some) in sorted(papers.items(), key=lambda x: -x[1][0])[:3] if n >= 10] if len(papers) > 3 else []


def behind(ps):
    """Sentences on what the ages in when() rest on: which illness began then, where that was not simply a neuropathy, and how the people were found."""
    papers, _, _, do = home(ps); known = [p for p in ps if p['onset_is_of'] != 'NR']; other = collections.Counter(p['onset_is_of'] for p in known if p['onset_is_of'] != 'a neuropathy').most_common(); out = []
    if other:
        silent = sum(n for illness, n in other if 'nerve' not in illness)   # a disease of muscle and nerve did begin in the nerves too
        of = lambda n, first: f'all {n}' if n == len(known) else f'{n} of these {len(known)}' if first else str(n)
        out.append('The illness that began then was ' + (other[0][0] if len(known) == 1 else listed([f'{illness} in {of(n, not i)}' for i, (illness, n) in enumerate(other)])) + '.'
                   + (f" For {'this person' if silent == len(ps) == 1 else 'that person' if silent == 1 else f'those {silent}'} the {papers if silent > 1 else 'paper'} {do if silent > 1 else 'does'} not say when a nerve disease began." if silent else ''))
    if len(ps) < 3: return out
    (_, paper, n, whom), kin = came_from(ps)[0], {p['family_key'] for p in ps}
    if n >= 3 and 2 * n > len(ps):
        related = {f['family_key'] for f in data('families') if f['shared_ancestor'] == 'likely'} & kin
        out.append(f"{f'All {n}' if n == len(ps) else f'{n} of the {len(ps)}'} people come from one {'family, in ' if len(kin) == 1 else 'paper, '}{paper}" + (f', which looked at {whom}' if whom != 'NR' and len(kin) > 1 else '') + ('. Most of its families are related to each other.' if related else '.'))
    young_only = [p for p in ps if (g := groups_tested().get(p['source_id'])) and all(c['age_group'] == 'children' for c in g)]
    if len(young_only) > 1: out.append(f"{'All' if len(young_only) == len(ps) else f'{len(young_only)} of the'} {len(ps)} people come from papers that took in only children, or only disease that began in childhood. A late beginning could not show there.")
    return out


DECADES = ('first', 'second', 'third', 'fourth', 'fifth', 'sixth', 'seventh')


def reviewed_onset(change, ps):
    """What the 2017 review says of when the disease began with one change, where that goes beyond the ages of the people here. Not all of them could be read here."""
    r = next((r for r in data('published_counts') if r['protein_short'] == change and r['onset_first_decade'] != 'NR'), None)
    if not r: return []
    first, last, young, n = int(r['onset_first_decade']), int(r['onset_last_decade']), number(r['onset_by_age_3']), int(r['people_in_families']) + int(r['people_without_affected_relatives'])
    dated, year = [p for p in ps if p['onset_min_years'] != 'NR'], {s['source_id']: int(s['year']) for s in data('sources')}; decade = lambda years: int(float(years) // 10) + 1
    if dated and min(decade(p['onset_min_years']) for p in dated) <= first and last <= max(decade(p['onset_max_years']) for p in dated): return []
    shared = any(year[p['source_id']] <= 2016 or p['source_id'] == REVIEW for p in ps)
    if young == n: began = 'by age 3' + ('' if n == 1 else ' in both' if n == 2 else ' in all of them')
    elif young: began = f'by age 3 in {plain(young)} of them, and in the {DECADES[last - 1]} decade of life at the latest'
    else: began = f'in the {DECADES[first - 1]} decade of life' if first == last else f'at ages from the {DECADES[first - 1]} to the {DECADES[last - 1]} decade of life'
    return [f"A review of everything published up to July 2016, {r['counted_by']}, counted {many(n, 'person', 'people')} with this change{', some of them also here' if shared and n > 1 else ''}. The disease began {began}."]


def listed(words, last=' and '): return words[0] if len(words) == 1 else ', '.join(words[:-1]) + last + words[-1]


@functools.cache
def papers_of():
    return {p['record_id']: p['paper'] for p in data('analysis')}


def may_be(p):
    """Who else here someone may be, in words."""
    others = p['possible_repeat_of'].split('; '); homes = list(dict.fromkeys(papers_of()[i] for i in others))
    return f"may be the same person as {listed(others, ' or ')}" if len(others) < 4 else f'may be one of {len(others)} people in {listed(homes)}'


def other_cause(p):
    """The sign that a paper puts down to a change in another gene, and that gene. Nothing for everyone else."""
    m = re.match(r'(\w+),.*the paper links the (.+) to these variants', p['other_genetic_findings'])
    if m and m[2] not in {name.lower() for _, name in SIGNS}: raise SystemExit(f"other_cause(): {p['record_id']}: {m[2]} is no sign here")
    return (m[2], m[1]) if m else None


def both_copies(ps):
    """Sentences on a change that someone here has in both copies of the gene, to stand before everything else: who is ill, and who is well with one changed copy. Nothing for all other changes. Who is known from elsewhere is in on_its_page() in answer_one_copy.py."""
    usual = 'Most other changes in this gene cause disease with one changed copy.'
    both, one, silent = ([p for p in ps if p['zygosity'] == k] for k in ('homozygous', 'heterozygous', 'NR')); kin = {p['record_id']: p['relationship'] for p in data('individuals')}
    if not both: return []
    whose = {p['family_key']: p['paper'][:1].upper() + p['paper'][1:] for p in ps}
    if silent or any(p['affected'] != 'yes' for p in both) or any(p['affected'] != 'no' for p in one): raise SystemExit(f"both_copies(): {both[0]['protein_change']}: the sentences do not fit these people")
    parents = 'both parents, ' if len(one) == 2 and all(kin[p['record_id']].startswith('parent') for p in one) and len({p['family_key'] for p in one}) == 1 else ''
    return [('The one person here who is ill has' if len(both) == 1 else f"{'The' if one else 'All'} {len(both)} people {'' if one else 'here '}who are ill have") + ' this change in both copies of the gene.',
            f'The {len(one)} who have it in one copy, {parents}have no signs of the disease.' if len(one) > 1 else 'The one who has it in one copy has no signs of the disease.' if one else ' '.join(['Nobody who has it in one copy only is described here.'] + [f['notes'].replace('The paper', whose[f['family_key']], 1) if len(set(whose.values())) > 1 else f['notes'] for f in data('families') if f['family_key'] in whose and f['notes'].startswith('The paper calls the parents')]), usual]


def remark(p):
    """What sets someone apart from the others in a list of people, in a few words each."""
    return [words for words, so in (('counted in another paper', p['count_this_person'] == 'no'), ('only in the family tree', p['only_in_family_tree'] == 'yes'), ('no signs', p['affected'] == 'no'), ('health not known', p['affected'] == 'NR'),
                                    ('not tested, but the paper counts this person as a carrier', p['change_assumed'] == 'yes')) if so] + ([may_be(p)] if p['possible_repeat_of'] != 'NR' else []) + ([f'{cause[0]} put down to another gene, {cause[1]}'] if (cause := other_cause(p)) else [])


def counting():
    """How many there are, by each rule: the table on the web page, which LIMITATIONS.md has as well."""
    t, people = tally(), people_here(); within = [(p['possible_repeat_of'], p['record_id']) for p in people if p['possible_repeat_of'].rsplit('-', 1)[0] == p['source_id']]
    return [['records, one for each person in each paper', t['records']], [f"people, without the {t['repeats']} records that repeat someone from another paper", t['people']], ['of these, people with signs of the disease', t['with signs']],
            *[[f'people, if {a} and {b} are one person', t['people'] - 1] for a, b in within], *[[f'people, without {p["record_id"]}, whom the paper counts but did not test', t['people'] - 1] for p in people if p['change_assumed'] == 'yes'],
            [f"people, if all {t['may be repeats']} possible repeats are repeats", t['people'] - t['may be repeats']]]


SILENCE = 'Papers mostly name a sign when it is there, so these numbers do not show how common a sign is.'
LOOKED_FOR = (('hearing|auditory', 'hearing loss'), ('spastic', 'spastic paraplegia'), ('lateral sclerosis', 'primary lateral sclerosis'), ('disability', 'delayed development or intellectual disability'), ('ataxia', 'ataxia'))


def found_by_sign(ps):
    """A sentence on the people whom a paper looked for because of a sign, by the condition in cohorts.csv, and one on those whose sign has another cause. Nothing where there are none."""
    why = sorted(((name, homes) for words, name in LOOKED_FOR if (homes := [p['source_id'] for p in ps if any(re.search(words, c['condition']) for c in groups_tested().get(p['source_id'], []))])), key=lambda x: -len(x[1]))
    said = [f"{len(homes)}{'' if i else f' of these {len(ps)} people ' + ('comes' if len(homes) == 1 else 'come')} from {'papers' if len(set(homes)) > 1 else 'a paper'} on {name}" for i, (name, homes) in enumerate(why)]
    others = collections.Counter(cause for p in ps if (cause := other_cause(p)))
    return ([listed(said) + ', where such signs are bound to turn up.'] if said and len(ps) > 2 else []) + [f'For {word(n)} of the people with {sign}, the paper puts it down to another gene, {gene}.' if sum(p[key] == 'yes' for p in ps) > 1 else f'The paper puts the {sign} down to another gene, {gene}.'
            for (sign, gene), n in others.items() for key, name in SIGNS if name.lower() == sign]


def nerve(ps, column):
    """One nerve result in a group of people: the numbers, and how many gave no response. Speeds of children known to be under 5 are left out. Where the
    paper gives no age at the test, nobody can tell whether the person was under 5: such a speed is counted, and the words say how many there are."""
    speed = column.endswith('_m_s'); mine = [p for p in ps if p[column] != 'NR' and not (speed and young(p))]; got = [p[column] for p in mine]
    numbers = [number(x) for x in got if number(x) is not None]; none, normal = got.count('absent'), got.count('normal'); ranges = sum(bool(re.fullmatch(r'[\d.]+ to [\d.]+', x)) for x in got); rest = len(got) - len(numbers) - none - normal - ranges
    undated = sum(number(p[column]) is not None and not dated(p) for p in mine) if speed else 0; for_ = f' for {undated}' if undated < len(numbers) else ' for any' if undated > 1 else ''
    return '; '.join(x for x in ((middle(numbers)[:-1] + f'; no test age{for_})' if undated else middle(numbers)) if numbers else '', f'no response in {none}' if none else '', f'normal in {normal}' if normal else '', f'as a range in {ranges}' if ranges else '', f'in words in {rest}' if rest else '') if x) or '—'


def test_ages(people, by, tested, name):
    """How often the papers give the age at the nerve test, and what the speeds are with only those tests."""
    speeds = [(c, label.split(',')[0]) for c, label in NERVES if c.endswith('_m_s')]; (first, called), _ = speeds
    got = [p for p in people if number(p[first]) is not None and not young(p)]; silent = [p for p in got if not dated(p)]; older = sum(number(p['age_at_exam_years']) is not None for p in silent)
    all_, some = (statistics.median(float(p[first]) for p in ps) for ps in (got, [p for p in got if dated(p)]))
    rows = [[name(c)] + [x or '—' for column, _ in speeds for x in (nerve(by[c], column), with_age(by[c], column))] for c in tested if sum(number(p[first]) is not None and not young(p) for p in by[c]) > 2 and 'no test age' in nerve(by[c], first)]
    return [f'In a small child, nerves are still speeding up, so a speed means little without the age at the test. The papers give that age for {len(got) - len(silent)} of the {len(got)} people with a number for the {called.lower()}. '
            f'Of the other {len(silent)}, {older} were 5 or older when examined, at a time that need not be that of the test, and for {len(silent) - older} the paper gives no age at all. The middle value is {plain(all_, 1)} for all {len(got)} and {plain(some, 1)} for the {len(got) - len(silent)} with an age.', '',
            'These changes have at least three people with a number for that nerve, one or more of them without an age at the test:', ''] + table(
            ['Change'] + [f'{nerve_}, {which}' for _, nerve_ in speeds for which in ('all tests', 'only tests with an age')], rows + [['Everyone here'] + [x for column, _ in speeds for x in (nerve(people, column), with_age(people, column))]])


def with_age(ps, column):
    """The same speed, only from tests whose age the paper gives. Empty where that leaves out nobody, or everybody."""
    mine = [p for p in ps if number(p[column]) is not None and not young(p)]; known = [float(p[column]) for p in mine if dated(p)]
    return middle(known) if 0 < len(known) < len(mine) else ''


def nerve_profile(ps):
    """How many of them have a nerve result, and what each nerve gave."""
    return [sum(any(p[c] != 'NR' for c, _ in NERVES) for p in ps)] + [nerve(ps, c) for c, _ in NERVES]


def missing(ps, column):
    got = [p[column] for p in ps if p[column] != 'NR']
    return f"{got.count('absent')} of {len(got)}" if got else '—'


def kinds(ps):
    c = collections.Counter(p['neuropathy_group'] for p in ps); c.pop('NR', None)
    return ', '.join(f'{n} {k}' for k, n in c.most_common()) or '—'


def severity(ps):
    """The CMT neuropathy score, in its second version. Its two versions are not the same scale. Scores whose version the paper does not name can be of
    either, so they stand apart and have no middle value: each of them is given, or the lowest and highest where there are more than six."""
    of = lambda version: sorted(float(p['cmtns']) for p in ps if p['cmtns_version'] == version and number(p['cmtns']) is not None); second, unnamed = of('CMTNSv2'), of('not named')
    return '; '.join(x for x in (middle(second) if second else '', f"version not named: {listed([plain(v) for v in unnamed]) if len(unnamed) < 7 else f'{plain(unnamed[0])} to {plain(unnamed[-1])}'} (n={len(unnamed)})" if unnamed else '') if x) or '—'


def on_scale(ps, *names):
    """The first score of each person on one scale, under any of the names that papers give it."""
    ids = {p['record_id'] for p in ps}
    return middle([float(s['value']) for s in data('scores') if s['record_id'] in ids and s['scale'] in names and s['visit'] in ('NR', 'first')])


# What a page on one change, and the comparison of two, say about nerve tests and severity. A row that is empty for a group is left out there.
RESULTS = [row for column, label in NERVES for row in [(label, lambda ps, c=column: nerve(ps, c))] + [(label + ', only tests with an age', lambda ps, c=column: with_age(ps, c))] * column.endswith('_m_s')] + [
    ('CMT neuropathy score (CMTNS)', severity), ('CMT examination score (CMTES)', lambda ps: on_scale(ps, 'CMTES', 'CMTESv2')), ('Functional disability scale (FDS)', lambda ps: on_scale(ps, 'FDS')), ('CMT score for children (CMTPedS)', lambda ps: on_scale(ps, 'CMTPedS'))]
SPEEDS = 'Speeds of children known to be under 5 are left out, because nerves are still speeding up at that age. Where the paper gives no age at the test, the speed is counted, and the table says for how many that is so.'
SCORES = ('On every scale, higher is worse. CMTNS runs from 0 to 36. It has two versions that are not the same scale: the middle value is of the second, and scores whose version the paper does not name stand apart. '
          'CMTES is its second version without the nerve tests, from 0 to 28. FDS runs from 0 to 8, and CMTPedS, for children, from 0 to 44.')


def line(ps): return [ages(ps), middle([float(p['age_at_exam_years']) for p in ps if number(p['age_at_exam_years']) is not None]), kinds(ps), severity(ps)]


def found_by_name():
    """How many of the papers with affected people PubMed finds for "CMT2E" and for "NEFL", from the searches of try_searches.py."""
    rows = {r['search_for']: r for r in read('tools', 'maps', 'searches.csv') if r['where'] == 'PubMed'}; day = datetime.date.fromisoformat(rows['NEFL']['read_on'])
    return {'read': f'{day.day} {day:%B %Y}', 'papers': int(rows['NEFL']['papers_looked_for'])} | {name: len(rows[name]['papers_found'].split('; ')) for name in ('CMT2E', 'NEFL')}


PUBMED = found_by_name()


def disease_names(people, *head):
    """What the papers call the disease: how many people have each standard name. In the text, the names for disease from NEFL come first."""
    ill = [p for p in people if p['disease'] != 'NR']; by, omim = cells(ill, 'disease'), collections.Counter(p['disease_id'] for p in ill if p['disease_id'].startswith('OMIM'))
    say, broad = lambda number_: omim[f'OMIM:{number_}'], len(by['Charcot-Marie-Tooth disease'])
    out = [*head, '', f"The disease from NEFL changes goes by many names. Of the {len(ill)} people with signs, the standard name closest to the paper's words is CMT type 2E for {say(607684)}, type 1F for {say(607734)} and dominant intermediate G for {say(617882)}, the three names that OMIM has for it. For {word(len(by['Charcot-Marie-Tooth disease type 2B5']))} with two changed copies it is type 2B5, a fourth name for the same. "
           f"It is hereditary spastic paraplegia for {len(by['hereditary spastic paraplegia'])}, and only CMT, without any type, for {broad}.", '']
    return out + [f"**These people are hard to find by name.** {PUBMED['papers']} papers describe them. On {PUBMED['read']}, a search of PubMed for \"CMT2E\" found {PUBMED['CMT2E']} of those, and one for \"NEFL\" found {PUBMED['NEFL']}. [All {len(by)} names, and which search finds what](NAMES.md).", '']


def phenotypes():
    people = people_here(); V = {v['protein_short']: v for v in data('variants')}
    by = cells([p for p in people if p['protein_change'] != 'NR'], 'protein_change')
    big = sorted((c for c in by if len(by[c]) >= 3), key=lambda c: (-len(by[c]), int(V[c]['codon'])))
    name = lambda c: f"[{star(c)}]({PAGE}#/change/{c.replace('*', '%2A')})"
    cols = ['Age when it began, years', 'Age when examined', 'Type the papers give', 'CMTNS']
    out = ['# What each change looks like', '',
           f'What papers say about the {len(people)} people here, by gene change. Numbers are medians, with the lowest and highest in brackets, and `n` is how many people are behind them.', '', WARNING, '',
           '**These are not rates.** Papers pick unusual patients, relatives are related cases, and a dash means that no paper here says.', '',
           '![Age when it began, by gene change](figures/onset.svg)', '', f'To compare the people with one change with everyone else, by any test or sign, [make your own chart]({PAGE}#/chart?show=onset&by=protein_change).', '', f'## The {len(big)} changes with at least three people', '']
    out += table(['Change', 'People', 'Families', 'Papers'] + cols, [[name(c), str(len(by[c])) + (' †' if any(p['possible_repeat'] == 'yes' for p in by[c]) else ''), len({p['family_key'] for p in by[c]}), len({p['source_id'] for p in by[c]})] + line(by[c]) for c in big], ('People', 'Families', 'Papers'))
    ill, (one, ranges, words, none) = [p for p in people if p['affected'] == 'yes'], ways(people); simple = lambda ps: collections.Counter(p['onset_is_of'] for p in ps if p['onset_is_of'] not in ('NR', 'a neuropathy')).most_common()
    out += ['', f'The other {len(by) - len(big)} altered proteins have one or two people each. [VARIANTS.md](VARIANTS.md) has them all.', '',
            '† One or more may be the same person as someone else here.', '', '## When it began, and how much is known about it', '',
            f'An age at the beginning is only as good as what the paper gives. Of the {len(ill)} people with signs, {one} have one age, {ranges} a range such as "second decade", and {words} only a word such as "infancy". For {none} the papers say nothing, or nothing that fits an age.', '']
    out += table(['Change', 'People with signs', 'One age given', 'Only a range', 'Only a word', 'Not given', 'Median, lowest and highest of the single ages', 'What began then, where it was not simply a neuropathy', 'Most people from one paper'],
                 [[name(c), sum(ways(by[c])), *(n or '—' for n in ways(by[c])), middle(one_age(by[c])), ', '.join(f'{illness} {n}' for illness, n in simple(by[c])) or '—', (lambda i, paper, n, _: f'{n} of {len(by[c])}, {link(i, paper)}')(*came_from(by[c])[0])] for c in big]
                 + [['Everyone here', len(ill), one, ranges, words, none, middle(one_age(people)), ', '.join(f'{illness} {n}' for illness, n in simple(people)), '—']], ('People with signs', 'One age given', 'Only a range', 'Only a word', 'Not given'))
    out += ['', without_doubtful(people, by), '', 'The two changes that differ most show why this matters.', '', *[f'- **{c}.** {" ".join(when(by[c]) + behind(by[c]) + reviewed_onset(c, by[c]))}' for c in ('N98S', 'T88P')], '',
            f'{one_founder()}', '',
            ] + disease_names(people, '## What the papers call the disease') + [
            '## Nerve tests, by gene change', '',
            f'All results of one person come from one examination. {sum(any(p[c] != "NR" for c, _ in NERVES) for p in people)} of the {len(people)} people have at least one of these six results.', '',
            '![Motor speed in the median nerve, by gene change](figures/nerve-speed.svg)', '']
    tested = sorted((c for c in by if nerve_profile(by[c])[0]), key=lambda c: (-nerve_profile(by[c])[0], int(V[c]['codon'])))
    out += table(['Change', 'People tested'] + [n for _, n in NERVES], [[name(c)] + nerve_profile(by[c]) for c in tested] + [['Everyone here'] + nerve_profile(people)], ('People tested',))
    out += ['', f"The sural nerve in the leg carries only feeling. It gave no response in {missing(people, 'sural_snap_uv')} people tested, and the peroneal nerve, which works the muscles that lift the foot, gave none in {missing(people, 'peroneal_cmap_mv')}.", '',
            '### Speeds without an age', ''] + test_ages(people, by, tested, name) + ['',
            '## Two ways to have NEFL disease', '',
            'Most people here have one changed copy of the gene that makes an altered protein. A smaller group has both copies changed so that little or no protein is made. [Does one cut-short copy cause the disease?](ONE_COPY.md)', '']
    cut = lambda p: p['consequence'] in ('nonsense', 'frameshift')
    other = lambda p: p['consequence'] in ('missense', 'in-frame deletion')
    one = [p for p in people if cut(p) and p['zygosity'] == 'heterozygous']
    groups = [('Altered protein, one copy changed', [p for p in people if other(p) and p['zygosity'] == 'heterozygous']), ('Altered protein, the paper does not say how many copies', [p for p in people if other(p) and p['zygosity'] == 'NR']),
              ('Altered protein, both copies changed', [p for p in people if other(p) and p['zygosity'] == 'homozygous']), ('Protein cut short, both copies changed', [p for p in people if cut(p) and p['zygosity'] == 'homozygous']),
              ('Protein cut short, one copy changed', one)]
    placed = {p['record_id'] for _, ps in groups for p in ps}
    groups.append(('Not known: the change, or how many copies of a cut-short protein', [p for p in people if p['record_id'] not in placed]))
    out += table(['Group', 'People', 'Families', 'Changes', 'With signs'] + cols[:3] + ['Median nerve, motor speed, m/s', 'Sural response absent', 'Peroneal response absent', 'CMTNS'],
                 [[g, len(ps), len({p['family_key'] for p in ps}), len({p['variant_id'] for p in ps} - {'NR'}), sum(p['affected'] == 'yes' for p in ps)] + line(ps)[:3] + [nerve(ps, 'median_motor_velocity_m_s'), missing(ps, 'sural_snap_uv'), missing(ps, 'peroneal_cmap_mv'), severity(ps)] for g, ps in groups if ps], ('People', 'Families', 'Changes', 'With signs'))
    say = {'yes': 'with signs', 'no': 'without signs', 'NR': 'not said whether they have signs'}
    lines = [f"- {star(ps[0]['protein_change'])}, {link(ps[0]['source_id'], ps[0]['paper'])}: " + ', '.join(f'{n} {say[a]}' for a, n in collections.Counter(p['affected'] for p in ps).items()) for ps in cells(one, 'family_key').values()]
    out += ['', 'One changed copy that cuts the protein short, by family. In two of them the carriers are parents of children with two changed copies. The third has muscle weakness from birth, with signs of both muscle and nerve disease.', ''] + lines + ['',
            '## Signs', '',
            f'How many of the {len(people)} people have each sign, how many are said not to, and for how many the paper is silent. **Silence is not a no.** ' + ' '.join([SILENCE] + found_by_sign(people)), '']
    rows = []
    for column, sign in SIGNS:
        c = collections.Counter(p[column] for p in people)
        top = collections.Counter(p['protein_change'] for p in people if p[column] == 'yes').most_common(4)
        rows.append([c['yes'], [sign, *(f'[{n}]({PAGE}#/people?{k}={column})' if n else 0 for k, n in (('sign', c['yes']), ('not', c['no']))), len(people) - c['yes'] - c['no'], ', '.join(f'{star(k)} {n}' for k, n in top)]])
    out += table(['Sign', 'Has it', 'Said not to', 'Paper silent', 'Mostly in people with'], [r for _, r in sorted(rows, key=lambda r: -r[0])], ('Has it', 'Said not to', 'Paper silent'))
    unsteady = [p for p in people if p['ataxia'] == 'yes']; open_ = [p for p in unsteady if p['sensory_ataxia'] != 'yes' and p['cerebellar_signs'] != 'yes']
    scans = collections.Counter(p['brain_mri'] for p in people if p['brain_mri'] not in ('NR', 'not done'))
    out += ['', f'**Ataxia means different things in different papers.** Unsteadiness can come from lost feeling in the feet or from the cerebellum. Of the {len(unsteady)} people with ataxia, '
            f'{sum(p["sensory_ataxia"] == "yes" for p in unsteady)} are said to have the sensory kind and {sum(p["cerebellar_signs"] == "yes" for p in unsteady)} to have cerebellar signs. For {len(open_)} the paper does not say which it is, or says it without saying of whom.', '',
            f'The result of a brain scan, an MRI where the paper names the kind, is reported for {sum(scans.values())} people: ' + ', '.join(f'{k} in {n}' for k, n in scans.most_common()) + '.', '',
            'Every sign in standard terms (Human Phenotype Ontology) is in [`data/phenotypes.csv`](../data/phenotypes.csv).', '', '## Reflexes in the legs', '',
            'Brisk reflexes point to the pathways in the brain and spinal cord, and lost ones to the nerves.', '']
    words = ('absent', 'reduced', 'normal', 'brisk'); spastic = ('T88P', 'D99A'); told = [p for p in people if p['knee_reflexes'] != 'NR' or p['ankle_reflexes'] != 'NR']
    many = lambda ps, column: [sum(p[column] == w for p in ps) or '—' for w in words]
    out += table(['Change', 'People'] + [f'{joint}: {w}' for joint in ('Knee', 'Ankle') for w in words], [[name, len(ps)] + many(ps, 'knee_reflexes') + many(ps, 'ankle_reflexes') for name, ps in
                 [(f"[{star(c)}]({PAGE}#/change/{quote(c)})", [p for p in told if p['protein_change'] == c]) for c in spastic] + [('All others', [p for p in told if p['protein_change'] not in spastic])]], ('People',) + tuple(f'{joint}: {w}' for joint in ('Knee', 'Ankle') for w in words))
    out += ['', '## How the columns are worked out', '',
            '- **Age when it began** uses single ages printed as numbers. Beside them stand how many people have only a range, such as "second decade", only a word, such as "infancy", or nothing that fits an age. The chart shows ranges as bars.',
            '- **What began** is the illness as the paper names it. For spastic paraplegia and primary lateral sclerosis the papers do not say when a nerve disease began. [`tools/maps/disease_map.csv`](../tools/maps/disease_map.csv) has the words behind each.',
            f'- **Nerve results** for a person all come from one examination, the one with the most results. {SPEEDS}',
            '- **No response** means that every side tested gave none.',
            f'- **CMTNS** is the CMT neuropathy score. {SCORES.replace("CMTNS runs", "It runs", 1)}',
            '- [`data/analysis.csv`](../data/analysis.csv) has the values for each person.', '', MADE]
    return out


# ---------------------------------------------------------------- CURATION
NEW_IN = ('yes', 'assumed', 'from a mosaic parent')
Cited = collections.namedtuple('Cited', 'rated mine named before never own others')   # of one change: the entries in ClinVar with a class, the papers that describe people here, those that an entry cites, the entries made after such a paper, those of them that say nobody was reported, the papers whose own authors' laboratory sent an entry, and the papers on other people that an entry cites


def new_again(families):
    """Of the families in which a change is new, those whose person may be the same as in another of them, seen in a second paper: two reports, but maybe one new change."""
    home_ = {p['record_id']: p['family_key'] for p in people_here()}; new = {f['family_key'] for f in families if f['de_novo'] in NEW_IN}
    return {p['family_key'] for p in people_here() if p['family_key'] in new and any(home_.get(i) in new - {p['family_key']} for i in p['possible_repeat_of'].split('; '))}


def in_families(V, papers, people):
    """How each change runs in families, and how it was shown to be new: what someone who weighs a change needs from data/families.csv."""
    F, kin = data('families'), cells(people, 'family_key'); place = lambda f: (int(V[f['variant_id']]['codon']) if V.get(f['variant_id'], {}).get('codon', 'NR').isdigit() else 999, f['variant_id'], f['family_key'])
    short, number_ = lambda f: star(V[f['variant_id']]['protein_short']) if f['variant_id'] in V else 'not named', lambda x: {'NR': '—'}.get(x, x)
    tells = [f for f in F if f['affected_relatives_with_it'] != '0' or f['affected_relatives_without_it'] not in ('0', 'NR') or f['unaffected_carriers'] != '0' or f['affected_carriers'] != '0' != f['carriers_health_unknown']]

    def remarks(f):
        notes = []
        if any(p['zygosity'] == 'homozygous' for p in kin[f['family_key']]): notes.append('recessive: affected people have two changed copies')
        if f['de_novo'] == 'from a mosaic parent': notes.append('the father has it in some of his cells only, and is mildly affected')
        if f['de_novo'] == 'yes': notes.append('new in the first person, and then passed on')
        if f['shared_ancestor'] == 'likely': notes.append(f'may be one of the {one_origin()["related"]} related families')
        if f['segregation'] == 'unclear': notes.append('the paper calls it unclear whether the change goes with the disease')
        if f['segregation'] == 'no': notes.append('the change does not go with the disease here' + (', and the authors say that some carriers may stay well or that another gene may be the cause' if 'another gene may be the cause' in f['notes'] else ''))
        if f['affected_relatives_with_it'] == 'NR': notes.append('the paper says that it goes with the disease, and gives no number')
        if f['carriers_health_unknown'] != '0': notes.append(f"{many(int(f['carriers_health_unknown']), 'carrier')} whose health is not known")
        if f['carriers_without_result'] not in ('none', 'NR'): notes.append('at least one more person must carry it, see [the tree](TREES.md)')
        return '; '.join(notes) or '—'
    rows = [[short(f), link(f['source_id'], papers[f['source_id']]) + (f", {f['family_label']}" if f['family_label'] not in ('NR', '') else ''), number_(f['affected_relatives_with_it']), number_(f['meioses']), number_(f['affected_relatives_without_it']), number_(f['unaffected_relatives_without_variant']), f['unaffected_carriers'], remarks(f)] for f in sorted(tells, key=place)]
    linked = [f for f in tells if f['shared_ancestor'] == 'likely']
    out = ['## How each change runs in families', '',
           f'{len(tells)} of the {len(F)} families tell something about whether the change goes with the disease. They are of all changes, not only of those that ClinVar leaves open. This page gives the numbers and no points, because the weight depends on how the disease behaves and on the rest of the evidence.', '',
           '- [The guidance that ClinGen published in 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC10806742/) counts affected relatives who carry the change (code PP1), and not the first person of the family. Where some carriers stay well, it counts affected people only. Families in which two changed copies are needed are counted in another way.',
           '- [An older method, from 2016](https://pmc.ncbi.nlm.nih.gov/articles/PMC4908147/), counts how often the change was passed on from parent to child between affected people (meioses).',
           '- **Families that share ancestors do not count as separate families.** ' + shared_words(linked, papers),
           f'- No paper here gives the age of a carrier without signs. The disease can begin late in life, so nobody can tell whether these people would have fallen ill later.',
           '- Papers mostly describe families in which the change goes with the disease. Evidence against a change is printed less often.', '']
    out += table(['Change', 'Family', 'Affected relatives who carry it', 'Times passed on (meioses)', 'Affected relatives without it', 'Well relatives tested, without it', 'Carriers without signs', 'What to know'], rows, ('Affected relatives who carry it', 'Times passed on (meioses)', 'Affected relatives without it', 'Well relatives tested, without it', 'Carriers without signs'))
    out += ['', 'The first person of each family is not counted. A dash means that the paper does not say. Quotes are in [`data/families.csv`](../data/families.csv).', '', *not_with_it(V, papers), '',
            '### New in the child (de novo)', '']
    new = [f for f in F if f['de_novo'] in ('yes', 'assumed')]; confirmed = sum(f['parents_confirmed'] == 'yes' for f in new)
    out += [f'The rules give more weight to a new change when tests confirm that the father and the mother are the parents (code PS2) than when they do not (code PM6). Only {confirmed} of these {len(new)} families have a paper that says so. Reading the genes of parents and child together (trio sequencing) usually shows it as well.', '']
    again = {i: n for i, fs in cells(sorted(new, key=place), 'variant_id').items() if (n := len(new_again(fs)))}; at_least = [f"{len([f for f in new if f['variant_id'] == i]) - n} for {star(V[i]['protein_short'])}" for i, n in again.items()]
    steps = ('both parents tested', 'trio sequencing', 'relatives tested', 'the paper only says so')
    if {f['de_novo_basis'] for f in new} - set(steps): raise SystemExit('in_families(): a new way of showing that a change is new')
    by = cells(sorted(new, key=place), 'variant_id')
    out += table(['Change', 'Families', 'How it was shown', 'Parents confirmed by tests', 'Papers'], [[star(V[i]['protein_short']) if i in V else 'not named', str(len(fs)) + ' †' * (i in again), ', '.join(f'{s}' + (f' ({n})' if len(fs) > 1 else '') for s in steps if (n := sum(f['de_novo_basis'] == s for f in fs))),
                 ', '.join(f'{w}' + (f' ({n})' if len(fs) > 1 else '') for v, w in (('yes', 'yes'), ('no', 'no'), ('NR', 'not said')) if (n := sum(f['parents_confirmed'] == v for f in fs))), ', '.join(link(s, papers[s]) for s in dict.fromkeys(f['source_id'] for f in fs))] for i, fs in by.items()], ('Families',))
    shown = lambda basis: sum(f['de_novo_basis'] == basis for f in new); first = [p for p in people_here() if p['inheritance_group'] == 'de novo']; said = [p for p in first if p['family_de_novo'] == 'yes']; mosaic = [f for f in F if f['de_novo'] == 'from a mosaic parent']
    more = [ps for ps in cells(first, 'family_key').values() if len(ps) > 1]
    if {p['family_key'] for p in first} != {f['family_key'] for f in new} or len(first) - len(said) != 1 or [len(ps) for ps in more] != [2] or not any(p['possible_repeat'] == 'yes' for ps in more for p in ps) or len(mosaic) != 1: raise SystemExit('in_families(): the line that adds up the new changes no longer fits the data')
    return out + ['', '"Relatives tested" means that the paper does not say which relatives.', '',
                  f"In all, both parents were tested in {shown('both parents tested')} of the {len(new)} families, and in {shown('trio sequencing')} more the genes of parents and child were read together. In these families the change was new in {len(first)} people: in [{len(said)}]({PAGE}#/people?denovo=yes) as the paper says it, and in one whose authors only assume it. Two of the {len(first)} are in one family and probably one person. One more family is not in the table, because the change there, {star(V[mosaic[0]['variant_id']]['protein_short'])}, came from a parent who has it in only part of the cells.", '', *([f'† Some of these are probably the same person in two papers. So to be careful, count only {listed(at_least)}. [`data/duplicates.csv`](../data/duplicates.csv) says why.', ''] if at_least else [])]


@functools.cache
def one_origin():
    """The families of one paper that hang together: how many are related, how many there are, and how many come from one region."""
    linked = [f for f in data('families') if f['shared_ancestor'] == 'likely']; found = {(f['source_id'], f['variant_id'], f['shared_ancestor_quote']) for f in linked}
    if len(found) != 1: raise SystemExit(f"one_origin(): {len(found)} papers say that their families hang together ({', '.join(sorted({s for s, *_ in found}))}). The sentences on the pages are written for one, so give each its own")
    (source, change_, words), = found
    related, families = map(int, re.search(r'showed (\d+) of (\d+) families to be related', words).groups())
    if families != len(linked) or not all(f'genealogy linked {related} of the {families}, and all but one of the {families} come from one region' in f['notes'] for f in linked): raise SystemExit('one_origin(): what the paper says about the linked families has changed')
    return {'paper': source, 'variant': change_, 'related': related, 'families': families, 'region': families - 1}


def one_founder():
    """The same in one sentence: what the paper shows, and what its authors make of it."""
    one = one_origin()
    return f"In the Dutch paper, {word(one['related'])} of the {one['families']} families with T88P are related, with shared ancestors three to six generations back, and all but one come from the same region. Its authors suggest that the change goes back to one founder, although they found no ancestor common to all."


def shared_words(linked, papers):
    """The families that hang together, and those that the same papers show to be separate."""
    F = data('families'); (source, change_), = {(f['source_id'], f['variant_id']) for f in linked}; all_ = [f for f in F if (f['source_id'], f['variant_id']) == (source, change_)]
    apart = [f for f in F if f['shared_ancestor'].startswith('no')]; found = {(f['source_id'], f['variant_id']) for f in apart}
    if len(found) != 1: raise SystemExit('shared_words(): the sentence names one paper that shows its families to be separate, and there are ' + str(len(found)))
    (other, second), = found
    one = one_origin()
    V = {v['variant_id']: v['protein_short'] for v in data('variants')}
    return f"In {link(source, papers[source])}, {one['related']} of the {len(all_)} families with {star(V[change_])} are related, with shared ancestors three to six generations back, and the paper does not say which. {one['region']} of the {len(all_)} come from one region, and its authors suggest one founder, although they found no ancestor common to all. So they cannot be counted as {len(all_)} separate families. The {word(len(apart))} families with {star(V[second])} in {link(other, papers[other])} are not related, because the DNA around the gene differs."


def not_with_it(V, papers):
    """The changes that a paper names because they did not go with the disease in a family that has no row here."""
    names_ = {}
    for r in data('variant_literature'):
        if re.search(r'did not (segregate|follow the disease)|relative with the disease does not carry it', r['note']): names_.setdefault(r['variant_id'], set()).add(r['source_id'])
    if not names_: raise SystemExit('not_with_it(): no change is named as not going with the disease')
    return ['Papers also say of changes that nobody here is listed with that they did **not** go with the disease in a family: ' + ', '.join(f"{star(V[i]['protein_short'])} ({', '.join(link(s, papers[s]) for s in sorted(ss))})" for i, ss in sorted(names_.items(), key=lambda x: int(V[x[0]]['codon']))) + '.']


SURE = ('both parents tested', 'trio sequencing')   # the ways of showing that a change is new that tested both parents


def cited(V, by, open_):
    """The changes that laboratories have rated in ClinVar and that it leaves open: what the entries say, and which of the papers that describe people here they cite."""
    pmid, out = {s['source_id']: s['pmid'] for s in data('sources')}, {}
    elsewhere = {(r['variant_id'], r['pmid']) for r in data('variant_literature') if r['kind'] == 'people, paper not readable here'}
    for i, entries in cells(read('tools', 'maps', 'clinvar_open.csv'), 'variant_id').items():
        if i not in open_: raise SystemExit(f'cited(): {i} is no longer among the open changes, so tools/maps/clinvar_open.csv is out of date')
        rated = [e for e in entries if e['class'] != 'not provided']
        if not rated: continue
        mine = {p['source_id'] for p in by[i]}; named = {x for e in entries for x in e['papers_it_cites'].split('; ')}
        before = [e for e in rated if set(e['papers_out_before'].split('; ')) & mine]
        direct = {s for s in mine if pmid[s] in named} | {e['cites_first_report_for'] for e in entries} & mine   # a paper, or the first report of the same people
        out[i] = Cited(rated, mine, direct, before, [e for e in before if e['says_nobody_reported'] == 'yes'], {e['sent_by_authors_of'] for e in entries} & mine, {x for x in named if (i, x) in elsewhere})
    if missing := [i for i in open_ if V[i]['clinvar_class'] not in ('NR', 'not in ClinVar', 'listed, no class given') and i not in out]: raise SystemExit(f'cited(): no entry of ClinVar is listed for {missing}')
    return out


def stands_out(V, by, fam, lab, papers, open_):
    """What someone who weighs these changes may want to see first. Rules pick the changes, so that nobody picks them by taste."""
    import answer_how_many as size
    name, them = lambda i: change(V[i]).split(') ')[0] + ')', lambda ids: listed([star(V[i]['protein_short']) for i in ids])
    C = cited(V, by, open_); blank = [i for i in C if not C[i].named]; late = [i for i in blank if C[i].before]; told = [(i, e) for i in blank for e in C[i].never]; own, others = [i for i in blank if C[i].own], [i for i in blank if C[i].others]
    day = lambda e: datetime.date.fromisoformat(e['last_looked_at']).strftime('%B %Y')
    def up_to(most, perhaps): return f'{word(most - perhaps)} or {word(most)}' if perhaps else word(most)   # where one person may be in two papers
    def described(i, e): out_ = set(e['papers_out_before'].split('; ')); them_ = [p for p in by[i] if p['source_id'] in out_]; return out_, up_to(len(them_), sum(p['duplicate_of'].startswith('possible') for p in them_))
    def said(i, e): out_, n = described(i, e); return f"on {name(i)}, from {day(e)}, when {word(len(out_))} paper{'s' * (len(out_) > 1)} had described {n} people with it ({', '.join(link(s, papers[s]) for s in sorted(out_, key=lambda s: papers[s]))})"
    fresh = lambda i: [f for f in fam[i] if f['de_novo'] == 'yes' and f['de_novo_basis'] in SURE]; least = lambda i: len(fresh(i)) - len(new_again(fresh(i)))
    helps = lambda i: [PROGRAMS[p][0] for p in PROGRAMS if 'PP3' in V[i][p + '_evidence']]
    follow = lambda i: sum(f['segregation'] in ('yes', 'affected relatives carry it') for f in fam[i])
    first = [i for i in open_ if len(fam[i]) > 1 and least(i) and rare(V[i]) == 'not seen' and helps(i)]; first.sort(key=lambda i: -len(by[i]))
    def of_it(i):
        n, sure = len(fresh(i)), least(i); again = [p for p in by[i] if p['duplicate_of'].startswith('possible')]; homes = sum(all(p in again for p in ps) for ps in cells(by[i], 'family_key').values())
        if sure < n: raise SystemExit(f'stands_out(): a new {V[i]["protein_short"]} may be told twice, and the sentence does not say so')
        return f"{name(i)} is carried by {up_to(len(by[i]), len(again))} people in {up_to(len(fam[i]), homes)} families: it was new in {word(n)} of them" + (f", and in {word(k)} it goes with the disease" if (k := follow(i)) else '')
    often = size.too_often(); common = [i for i in open_ if V[i]['gnomad_exomes_alleles'] != 'NR' and copies(V[i]) > often.most]; common.sort(key=lambda i: -copies(V[i])); far = [i for i in common if copies(V[i]) > size.too_often(10).most]
    without, healthy = [i for i in open_ if any(f['segregation'] == 'no' and f['affected_relatives_without_it'] not in ('0', 'NR') for f in fam[i])], [i for i in open_ if any(f['segregation'] == 'no' and f['unaffected_carriers'] != '0' for f in fam[i])]
    one = one_origin(); cut = [i for i in open_ if V[i]['consequence'] in ('nonsense', 'frameshift', 'splice site')]
    if [V[i]['protein_short'] for i in without] != ['M193I'] or [V[i]['protein_short'] for i in healthy] != ['R23G'] or one['variant'] not in open_ or any({m['pmid'] for m in lab[i]} for i in first) or len(told) != 2 or not own or not others or not any(p['duplicate_of'].startswith('possible') for i in first for p in by[i]) or not 1 < len(far) < len(common): raise SystemExit('stands_out(): the words no longer fit the data')
    return ['## What stands out', '',
            f"- **For {len(blank)} of the {len(C)} that laboratories have rated, no entry in ClinVar cites a paper that describes the people here.** For {word(len(late))} of them, {them(late)}, such a paper was already out when an entry was last looked at. ClinVar may know some of the cases all the same: for {them(own)} an entry comes from the laboratory of the paper's own authors, and for {them(others)} an entry cites a paper on other people with the change. [All {len(C)}](#what-clinvars-entries-cite).",
            f"- **Two entries say that nobody had been reported, when papers had described people.** They say that the change “has not been reported in the literature in individuals affected with NEFL-related conditions”. One is {said(*told[0])}. The other is {said(*told[1])}.",
            f"- **{them(first)} may be worth a look first.** Each was new in at least one family where both parents were tested, is carried in more than one family, has no confirmed copy in gnomAD, and has at least one prediction program on its side. No laboratory study of any of them was found. {'. '.join(of_it(i) for i in first)}. “Or” stands where one person may be in two papers. This says what to read first, and is not a class.",
            f"- **{star(V[one['variant']]['protein_short'])} has fewer separate families than it seems.** {len(by[one['variant']])} people in {len(fam[one['variant']])} families carry it. But in {link(one['paper'], papers[one['paper']])} {one['related']} of the {one['families']} families are related to each other, and it does not say which. Its authors suggest that the change goes back to one founder.",
            f"- **{them(common)} are seen in the general population more often than a cause of CMT2E should be, if at least half of its carriers become ill.** This is evidence and not a verdict. Only {them(far)} stay above the limit if ten people in a million have CMT2E, so the point is weakest for {them([i for i in common if i not in far])}. [By how much](HOW_MANY.md#how-common-a-single-gene-change-can-be). In one family an ill parent does not carry {star(V[without[0]]['protein_short'])}, and in another a mother without signs carries {star(V[healthy[0]]['protein_short'])}.",
            '- **A change that cuts the protein short is a case of its own.** What counts there is whether one copy of the gene was changed or both, and ClinVar seldom says it. [Does one cut-short copy cause the disease?](ONE_COPY.md)',
            f"- **A frameshift at codon 472 may be no change at all.** The older reference genome, GRCh37, has one letter too many there. {word(len(misread())).capitalize()} entries in ClinVar probably show that and no frameshift in a patient. [Codon 472](#codon-472-in-the-older-reference-genome).", '']


def what_they_cite(V, by, papers, open_):
    """The entries behind the first line of stands_out(), one row for each change."""
    C = cited(V, by, open_); year = lambda e: e['last_looked_at'][:4].replace('NR', 'no date')
    says = lambda rated: '; '.join(f"{k}: {', '.join(sorted(map(year, es)))}" for k, es in sorted(cells(rated, 'class').items(), key=lambda x: (-len(x[1]), x[0])))
    these = lambda ids: ', '.join(link(s, papers[s]) for s in sorted(ids, key=lambda s: papers[s]))
    def cites(c): return f'{len(c.named)} of {len(c.mine)}' if c.named else '; '.join(x for x in ('none', c.own and f'one entry is from the laboratory of the authors of {these(c.own)}', c.others and f'one entry cites {these(c.others)}, on other people') if x)
    rows = [[change(V[i]), says(c.rated), len(by[i]), these(c.mine), cites(c)] for i, c in sorted(C.items(), key=lambda x: (bool(x[1].named), -len(by[x[0]]), int(V[x[0]]['codon'])))]
    kinds = collections.Counter(V[i]['clinvar_class'] for i in open_ if i not in C); bare = [star(V[i]['protein_short']) for i in open_ if i not in C and V[i]['clinvar_class'] == 'listed, no class given']
    (i, e), = [(i, e) for i, c in C.items() for e in c.rated if e['cites_first_report_for'] != 'none']; first, = {r['pmid'] for r in data('variant_literature') if r['variant_id'] == i and r['kind'] == 'people, paper not readable here'} & set(e['papers_it_cites'].split('; '))
    silent, = [e for e in read('tools', 'maps', 'clinvar_open.csv') if 'PP1_Strong' in e['notes']]
    if set(kinds) != {'not in ClinVar', 'listed, no class given', 'NR'} or kinds['NR'] != 1 or silent['papers_it_cites'] != '25741868': raise SystemExit('what_they_cite(): the words no longer fit the data')
    return ["## What ClinVar's entries cite", '',
            f"Laboratories have rated {len(C)} of the {len(open_)} open changes in ClinVar. {word(len(bare)).capitalize()} more, {listed(bare)}, are listed there without a class, {word(kinds['not in ClinVar'])} are not in ClinVar, and one cannot be looked up. This table has the {len(C)}, with the papers that describe the people here. The years are those in which a laboratory last looked at its entry.", '',
            f"The last column counts these papers. An earlier report of the same people counts too: an entry on {star(V[i]['protein_short'])} cites {link(first, papers[first])}, most likely the first report of a family in {link(e['cites_first_report_for'], papers[e['cites_first_report_for']])}. A laboratory may know a paper that it does not name. One entry on {star(V[silent['variant_id']]['protein_short'])} counts affected relatives as strong evidence (code PP1) and names no paper. All entries, with the papers that they cite, are in [`tools/maps/clinvar_open.csv`](../tools/maps/clinvar_open.csv).", '',
            *table(['Change', 'What the entries say, and when', 'People here', 'Papers that describe them', 'Cited in ClinVar'], rows, ('People here',)), '']



def misread():
    """The entries of ClinVar that probably show the extra letter of the older reference genome, and no frameshift."""
    return [r for r in read('tools', 'maps', 'clinvar_cut_short.csv') if r['probably_no_frameshift'] == 'yes']


def codon_472():
    """A trap for anyone who reads a frameshift there. The numbers are in tools/maps/codon_472.csv, each with the place where it stands."""
    F = read('tools', 'maps', 'codon_472.csv'); fact = lambda words: next(r for r in F if r['what'].startswith(words)); n = lambda r: int(r['value']); lost, per = fact('copies without one of the letters'), lambda r: int(re.match(r'of (\d+) copies', r['more'])[1])
    same = [r for r in F if r['what'].startswith('entry on the same deletion')]; wrong = misread(); whole, swap = [r for r in wrong if 'no change at all' in r['notes']], [r for r in wrong if 'p.Ser472Pro' in r['notes']]
    real, = [r for r in read('tools', 'maps', 'clinvar_cut_short.csv') if r['cdna'] == 'c.1413dup']; record = lambda r, text: f"[{text}](https://www.ncbi.nlm.nih.gov/clinvar/variation/{int(re.match(r'VCV(\d+)', r)[1])}/)"
    old, new, own = n(fact('letters in GRCh37')), n(fact('letters in GRCh38')), n(fact('letters in the transcript'))
    if (old, new, own, len(whole), len(swap), len(same)) != (7, 6, 6, 1, 2, 3) or len({r['sent_by'] for r in wrong}) != 1 or any(r['someone_ill'] != 'yes' for r in wrong) or n(lost) < .9999 * per(lost) or not all('enign' in r['value'] for r in same) or real['class'] != 'Pathogenic': raise SystemExit('codon_472(): the words no longer fit the lists')
    return ['## Codon 472 in the older reference genome', '',
            f"The older human reference genome, GRCh37 (also called hg19), has one letter too many in NEFL, just before codon 472. It has {word(old)} equal letters in a row where the newer genome, GRCh38, and the transcript have {word(new)} (c.1408 to c.1413). Read against GRCh37, almost everyone seems to lack one letter: {n(lost):,} of {per(lost):,} copies of the gene in gnomAD 2.1.1, which was read that way. So a test that is read against GRCh37 can report a frameshift in someone who has none.", '',
            f"{word(len(wrong)).capitalize()} entries in ClinVar probably show that difference, and no frameshift in a patient. All three came from the {wrong[0]['sent_by']}, each from someone who was ill.", '',
            *table(['In ClinVar', 'Its class there', 'What it probably is'], [
                [record(whole[0]['record'], 'c.1413del') + ' (one entry)', whole[0]['class'], f"No change at all. {word(len(same)).capitalize()} laboratories list the same deletion as {' or '.join(sorted({r['value'].lower() for r in same}, key=len))} ({record(same[0]['where_it_stands'], same[0]['where_it_stands'].split(',')[0])})."],
                [record(swap[0]['record'], 'c.1414del') + ' (two entries)', swap[0]['class'], 'p.Ser472Pro, one building block of the protein for another. The rest of the protein stays as it is.']], ()), '',
            f"A real extra letter at this place is another matter. {real['sent_by'].split(' (')[0]} lists one as {real['class'].lower()} (c.1413dup, p.Ser472Leufs\\*2). ClinVar files that entry under {record(real['record'], 'c.1414=')}, which looks like no change.", '',
            'So if a report names a frameshift at codon 472, ask against which reference genome it was read. What this rests on is in [`tools/maps/codon_472.csv`](../tools/maps/codon_472.csv), and the entries are in [`tools/maps/clinvar_cut_short.csv`](../tools/maps/clinvar_cut_short.csv).', '']


def left_open(v):
    """The heading under which a change stands that ClinVar leaves open, or None."""
    return ('Uncertain significance' if v['clinvar_class'] == 'Uncertain significance' else 'Records in ClinVar disagree' if v['clinvar_class'].startswith('Conflicting')
            else 'Not in ClinVar, or listed without a class' if v['clinvar_class'] in ('not in ClinVar', 'listed, no class given') else 'NEFL change cannot be looked up' if v['clinvar_class'] == 'NR' else None)


def uncited():
    """For how many of the open changes that laboratories have rated no entry cites a paper that describes the people here, and how many such changes there are."""
    V, by = {v['variant_id']: v for v in data('variants')}, cells([p for p in data('individuals') if counted(p)], 'variant_id'); C = cited(V, by, [i for i in by if i != 'NR' and left_open(V[i])])
    return sum(not c.named for c in C.values()), len(C)


def curation():
    V, S = {v['variant_id']: v for v in data('variants')}, {s['variant_id']: s for s in data('variant_summary')}
    people, fam = [p for p in data('individuals') if counted(p)], cells(data('families'), 'variant_id')
    papers = {r['pmid']: short(r) for r in read('screening', 'not-included.csv')} | {s['source_id']: short(s) for s in data('sources')}
    by, lab = cells(people, 'variant_id'), cells(data('models_and_therapies'), 'variant_id')
    open_ = [i for i in by if i != 'NR' and left_open(V[i])]
    n = sum(len(by[i]) for i in open_)
    out = ['# For classifying variants: the published evidence', '',
           f'{len(open_)} of the {len([i for i in by if i != "NR"])} changes carried by people here are uncertain, disputed or missing in ClinVar (read {CLINVAR_READ}). Together {n} people here carry them. This page gathers what is published on each. The parts on families and on prediction programs also cover the changes that ClinVar has settled.', '',
           '**This page does not classify anything.** It gathers what papers report. It does not say that any of these changes causes disease.', '', WARNING, '', *stands_out(V, by, fam, lab, papers, open_)]
    paper_class = lambda ps: ', '.join(f'{k} {c}' for k, c in collections.Counter(p['classification_normalised'].replace('other scale', 'in other words') for p in ps if p['classification_normalised'] != 'NR').most_common()) or '—'
    for name in ('Uncertain significance', 'Records in ClinVar disagree', 'Not in ClinVar, or listed without a class', 'NEFL change cannot be looked up'):
        mine = sorted((i for i in open_ if left_open(V[i]) == name), key=lambda i: (-len(by[i]), int(V[i]['codon'])))
        if not mine: continue
        out += ['## ' + name, '']
        rows = []
        for i in mine:
            f = fam[i]
            new = [f'{n} {words}'.strip() for value, words in (('yes', ''), ('assumed', 'assumed'), ('from a mosaic parent', 'from a parent with it in some cells only')) if (n := sum(x['de_novo'] == value for x in f))]
            if twice := len(new_again(f)): new.append(f'maybe only {sum(x["de_novo"] in NEW_IN for x in f) - twice}')
            seg = [x for x in f if x['segregation'] in ('yes', 'affected relatives carry it')]; against = sum(x['segregation'] == 'no' for x in f)
            rows.append([change(V[i]), str(len(by[i])) + (' †' if any(p['duplicate_of'].startswith('possible') for p in by[i]) else ''), len(f), sum(p['affected'] == 'no' for p in by[i]),
                         ', '.join(new) or '—', ', '.join(x for x in (str(len(seg)) if seg else '', f'{against} against' if against else '') if x) or '—', rare(V[i]),
                         len({m['pmid'] for m in lab[i]}), *(predicted(V[i], p) for p in PROGRAMS), paper_class(by[i]), ', '.join(link(s, papers[s]) for s in sorted({p['source_id'] for p in by[i]}, key=lambda s: papers[s]))])
        out += table(['Change', 'People', 'Families', 'Carriers without signs', 'New in the family (de novo)', 'Goes with the disease (segregation)', 'In gnomAD', 'Laboratory studies', 'AlphaMissense', 'ESM1b', "The papers' own class, by person", 'Papers'], rows, ('People', 'Families', 'Carriers without signs', 'Laboratory studies')) + ['']
    out += what_they_cite(V, by, papers, open_) + codon_472() + in_families(V, papers, people)
    caught, missed, harmless = judged(); start = caught[0]['codon']
    names = lambda vs: re.sub(r', ([^,]+)$', r' and \1', ', '.join(star(v['protein_short']) for v in vs))
    own = cells(missed, 'alphamissense_class')
    out += ['## What prediction programs say', '',
            'AlphaMissense and ESM1b give a score to every possible change of one building block of a protein. [A study](https://pmc.ncbi.nlm.nih.gov/articles/PMC12208618/) worked out how far each score may count when a change is classified. The levels here follow it, and use the codes of the ACMG rules: PP3 speaks for disease, and BP4 against it. Three points lie between moderate and strong.', '',
            f'**Near the start of the protein, the programs give no evidence even for changes that are known to cause disease.** ClinVar lists {len(caught + missed)} changes of one building block as disease-causing or likely so. For the {len(caught)} from position {start} on, both scores count as evidence for disease. For the other {word(len(missed))}, {names(missed)}, neither does. So a score that does not speak for disease says little about a change near the start.', '',
            f'The study sets stricter limits than AlphaMissense itself does. The program\'s own class for {names(own["likely pathogenic"])} is likely pathogenic, for {names(own["ambiguous"])} ambiguous, and for {names(own["likely benign"])} likely benign.', '',
            f'Neither score speaks for disease in the {word(len(harmless))} changes that ClinVar lists as benign or likely benign, {names(harmless)}. ClinVar\'s own classes may rest in part on programs like these, so this is not an independent test.', '']
    out += table(['Change', 'Position', 'Part of the protein', 'ClinVar', 'AlphaMissense', 'ESM1b'], [[change(v), v['codon'], v['domain'], clinvar(v), *(predicted(v, p) for p in PROGRAMS)] for v in missed + caught + harmless], ('Position',))
    out += ['', 'If you use a program for this, choose it before you look, and use the same one for every change. Taking whichever score suits better counts chance as evidence. The scores of all changes are in [`data/variants.csv`](../data/variants.csv).', '',
            '## How to read the columns', '',
            '- **New in the family (de novo)** counts families in which the paper says that the change arose for the first time in the patient. The quote is in [`data/families.csv`](../data/families.csv).',
            '- **Goes with the disease (segregation)** counts families in which the paper says that affected relatives carry the change, or that it follows the disease in the family. "Against" means that it did not.',
            '- A dash means that no paper here reports it, not that it was looked for and ruled out.',
            f'- **In gnomAD** is the share of chromosomes among its {GNOMAD:,} people, read on {GNOMAD_READ}. "Not seen" means that gnomAD has no confirmed copy of the change. A change can also be [seen too often](HOW_MANY.md#how-common-a-single-gene-change-can-be) to be a likely cause.',
            '- **AlphaMissense and ESM1b** are [prediction programs](CURATION.md#what-prediction-programs-say). A dash stands where the change is not one building block for another.',
            '- **The papers\' own class** is what each paper calls the change. "In other words" means that it uses a scale of its own, or says only that the change causes the disease.',
            '- † One or more may be the same person as someone in another paper here. Do not count them as independent before reading [`data/duplicates.csv`](../data/duplicates.csv).',
            '- Papers that could not be used may hold more: see the column "In papers not used" in [VARIANTS.md](VARIANTS.md).', '',
            'Sending evidence to ClinVar is a matter for the laboratories and expert panels that classify variants, working from the papers themselves.', '', MADE]
    return out


# ---------------------------------------------------------------- COHORTS
def largest_groups():
    """The largest group with CMT in each country, because papers from one country often hold some of the same patients; those of them with
    150 people or more, and the share in each; and the largest group that still counts people with a commoner cause."""
    first = {}
    for c in screened():
        if c['country'] != 'several countries' and ';' not in c['country']: first.setdefault(c['country'], c)
    large = [c for c in first.values() if int(c['n_tested']) >= 150]
    return list(first.values()), large, [100 * int(c['n_nefl']) / int(c['n_tested']) for c in large], max((c for c in screened() if ruled_out(c) == 'nothing'), key=lambda c: int(c['n_tested']))


def cohorts():
    import answer_how_many as size   # here, because it needs this module itself
    papers = {s['source_id']: short(s) for s in data('sources')} | {r[k]: short(r) for r in read('screening', 'not-included.csv') for k in ('id', 'pmid')}
    C, people, shown = data('cohorts'), people_here(), screened()
    cite = lambda c: link(c['source_id'], papers[c['source_id']]) + (f", counted in {link(m[1], papers[m[1]])}" if (m := re.search(r'a table in (PMC\d+)$', c['read_from'])) else '' if c['read_from'] == 'full text' else ' (abstract)')
    tested = lambda c: f"{int(c['n_tested']):,} {c['n_tested_unit']}" if number(c['n_tested']) is not None else 'not given'
    found = lambda c: ('not given' if c['n_nefl'] == 'NR' else c['n_nefl'] + ('' if c['n_nefl_unit'] == c['n_tested_unit'] else ' ' + c['n_nefl_unit'])) + (f" (+{c['n_nefl_uncertain']} uncertain)" if c['n_nefl_uncertain'] not in ('NR', '0') else '')
    where = lambda c: c['country'] if c['country'] != 'NR' else 'not given'
    changes = lambda c: star(c['nefl_variants']) if c['nefl_variants'] != 'NR' else '—'

    def percent(c):
        k, n = int(c['n_nefl']), int(c['n_tested']); low, high = interval(k, n)
        return f'{100 * k / n:.1f}% ({100 * low:.1f} to {100 * high:.1f})'

    def share(c):
        """For a group outside the comparison: the share, or what it is at least where not everyone was tested for NEFL."""
        if not c['kind_of_count'].startswith(('screened', 'partly screened')) or None in (number(c['n_tested']), number(c['n_nefl'])) or c['n_tested_unit'] != c['n_nefl_unit']: return '—'
        part = 100 * int(c['n_nefl']) / int(c['n_tested'])
        if c['kind_of_count'].startswith('screened'): return f'{part:.1f}%' if part >= .1 or not part else f'{part:.2f}%'
        return f'at least {part:.1f}%' if part else '—'
    def together(region):
        some, (part, low, high, _) = size.tested(region), size.shares(region)
        return f'{sum(g.k for g in some)} of {sum(g.n for g in some):,} ({100 * part:.1f}%, 95% range {100 * low:.1f} to {100 * high:.1f})'
    main, large, shares, open_ = largest_groups()
    more = [c for c in shown if c not in main]
    out = ['# Where people with NEFL changes have been found', '',
           f'{len(C)} groups of patients from {len({c["source_id"] for c in C})} papers: who was tested, how, and how many had an NEFL change. It can help to judge how many people a study could reach, and where.', '',
           WARNING, '', '## How common NEFL changes are among people tested for CMT', '',
           f'In {len(shown)} groups everyone counted was tested for NEFL, or had another cause found first, so a share can be worked out. {sum(ruled_out(c) == "commoner causes" for c in shown)} of them left out people with a commoner cause, most often an extra copy of the PMP22 gene. '
           'That makes NEFL look more common than it is among everyone with CMT, so the chart keeps the two kinds apart.', '',
           f'- **All together:** {together(size.EUROPE)} in Europe and {together(size.ASIA)} in East Asia. That is from {len(size.tested(size.EUROPE) + size.tested(size.ASIA))} groups with CMT of any kind, in which the commoner causes are still in the count and nobody should be twice. In some of them not everyone was tested for NEFL. [Which groups they are, and why not the others](HOW_MANY.md#how-many-of-those-tested-had-an-nefl-change).',
           f'- **Largest group in each country:** in the {len(large)} with 150 people or more, {min(shares):.1f}% to {max(shares):.1f}% had a change that the authors blame for the disease. {sum(ruled_out(c) == "commoner causes" for c in large)} of the {len(large)} had left out people with a commoner cause.',
           f'- **Largest group with commoner causes in the count:** {where(open_)}, {open_["n_nefl"]} of {int(open_["n_tested"]):,} ({100 * int(open_["n_nefl"]) / int(open_["n_tested"]):.1f}%).', '',
           '![Share of people tested for CMT who had an NEFL change, by group](figures/share-by-group.svg)', '', f'### The largest group in each country ({len(main)})', '']
    head = ['Where', 'Tested', 'With an NEFL change', 'Share, with 95% range', 'Ruled out first', 'Who was tested', 'Changes named', 'Paper']
    row = lambda c: [where(c), tested(c), found(c), percent(c), dash(c['ruled_out_first']), c['who_was_tested'], changes(c), cite(c)]
    out += table(head, [row(c) for c in main], ('Tested', 'With an NEFL change'))
    twin = lambda c: ', '.join(link(x, papers[x]) for x in c['overlaps_with'].split('; ')) if c['overlaps_with'] != 'NR' else '—'
    out += ['', f'### Other groups ({len(more)})', '', 'Some hold patients who are also in a group above, so do not add these numbers up.', '']
    out += table(head[:-1] + ['Shares patients with', 'Paper'], [row(c)[:-1] + [twin(c), cite(c)] for c in more], ('Tested', 'With an NEFL change'))
    G = data('group_results'); split = [g for g in G if g['measure'] == 'share with an NEFL change']; early, late = (next(g for g in G if g['measure'] == m) for m in ('people with onset by age 20', 'people with onset at age 41 or later'))
    how_many = lambda g: int(re.match(r'That is (\d+) ', g['notes'])[1]); of = lambda g: percent({'n_nefl': how_many(g), 'n_tested': g['people']})
    out += ['', '### By the age when the disease began, and by nerve speed', '', f"The paper from Taiwan, {link(split[0]['source_id'], papers[split[0]['source_id']])}, also splits its patients. An NEFL change was most common where the disease began by age 2 ({how_many(split[0])} of {split[0]['people']} people). "
            f"By nerve speed it was most common in the fastest group, and none was found in the 53 people whose ulnar nerve ran at 15 m/s or less. In Japan, {early['value']} of the {early['people']} people with an NEFL change had fallen ill by age 20, and {late['value']} at 41 or later ({link(early['source_id'], papers[early['source_id']])}).", '']
    out += table(['Patients with CMT in Taiwan', 'People', 'With an NEFL change', 'Share, with 95% range'], [[g['group'].removeprefix('all patients with CMT and '), g['people'], how_many(g), of(g)] for g in split], ('People', 'With an NEFL change'))
    if any(of(g).split('%')[0] != g['value'] for g in split): raise SystemExit('cohorts(): a share worked out here is not the one the paper prints')
    whole = [g for g in G if g['measure'] == 'people with CMT2E in the population']
    if whole:
        everyone, some = whole
        out += ['', '## How common the disease is in a whole population', '',
                f"One figure was found, from {link(everyone['source_id'], papers[everyone['source_id']])}. Of {int(everyone['people']):,} people examined in the Karachay-Cherkess Republic in Russia, 1 in {everyone['value'].split(':')[1]} had CMT2E. All of them are from one family with "
                f"{star(everyone['variants'])}, and among the Karachays it is 1 in {some['value'].split(':')[1]}. So this says how common it is there, and not elsewhere. For other places there is only [an estimate](HOW_MANY.md)."]
    ids = {c['cohort_id'] for c in shown}
    rest = [('Groups of people with CMT where not everyone was tested for NEFL, or it is not clear', lambda c: c['condition'].startswith('CMT') and c['kind_of_count'].startswith(('partly screened', 'not given', 'screened')), 'The true share may be higher than the one here, by an unknown amount.'),
            ('Groups that only count people with a known genetic cause', lambda c: c['kind_of_count'] == 'solved only', 'These show how NEFL compares with other genes, not how common it is.'),
            ('Groups chosen because they have an NEFL change', lambda c: c['kind_of_count'] == 'chosen for NEFL', 'Everyone in these groups was picked because of an NEFL change, so they say nothing about how common the changes are.'),
            ('Found while testing for something else', lambda c: True, 'NEFL changes turn up in people sent for testing for hearing loss, spastic paraplegia, dystonia, delayed development and other conditions.')]
    for title, keep, note in rest:
        mine = [c for c in C if c['cohort_id'] not in ids and keep(c)]; ids |= {c['cohort_id'] for c in mine}
        same, known = all(c['condition'].startswith('CMT') for c in mine), any(share(c) != '—' for c in mine)
        out += ['', '## ' + title, '', note, '']
        out += table(['Where'] + ([] if same else ['Tested for']) + ['Counted', 'With an NEFL change'] + (['Share'] if known else []) + ['Who', 'Changes named', 'Paper'],
                     [[where(c)] + ([] if same else [c['condition']]) + [tested(c), found(c)] + ([share(c)] if known else []) + [c['who_was_tested'], changes(c), cite(c)] for c in sorted(mine, key=lambda c: (where(c),) if same else (c['condition'], where(c)))], ('Counted', 'With an NEFL change', 'Share'))
    out += [''] + centres()
    place, known = cells(people, 'country'), collections.Counter(p['country_known_from'] for p in people)
    out += ['', '## Where the people described one by one live or were seen', '',
            f'The paper gives a country for {known["person"]} of the {len(people)} people themselves. For {known["paper"]} it is where the paper says its patients come from, and for {known["authors\' addresses"]} it is the address of the authors.', '']
    out += table(['Country', 'People', 'Families', 'Changes'], [[k, len(ps), len({p['family_key'] for p in ps}), ', '.join(f'{star(c)} {n}' for c, n in collections.Counter(p['protein_change'] for p in ps).most_common())] for k, ps in sorted(place.items(), key=lambda x: (-len(x[1]), x[0]))], ('People', 'Families'))
    out += ['', 'The same tables as a file, with centers, dates, methods and quotes: [`data/cohorts.csv`](../data/cohorts.csv).', '', MADE]
    return out


def centre_rows():
    """The hospitals and institutes behind the papers that report anyone with an NEFL change: country, place, and its papers with how many people each reports."""
    with_people, gives, _ = shelves(); places, unsure = collections.defaultdict(list), {c['source_id']: c for c in data('cohorts') if c['n_nefl'] == 'NR' or number(c['n_nefl_uncertain'])}

    def reports(s):
        c, n = unsure.get(s['source_id']), s['individuals_reported']
        if n == 'NR': return 'number not given'
        if c and s not in with_people and number(c['n_nefl']): return f"{many(int(c['n_nefl']), 'person', 'people')}, and {c['n_nefl_uncertain']} with an uncertain change"
        return many(int(n), 'person', 'people') + (' with a change of any class' if 'any class' in s['cohort_only_data'] else '')
    for s in with_people + gives:
        for c in s['centre'].split('; '): places[c].append((link(s['source_id'], short(s)), reports(s)))
    for r in read('screening', 'not-included.csv'):
        for c in r['centre'].split('; '):
            if c != 'NR' and r['nefl_people'] != 'none': places[c].append((f"[{short(r)}]({url(r['pmid'])})", re.sub(r'^one person$', '1 person', r['nefl_people']) if r['nefl_people'] != 'NR' else 'number not in the abstract'))
    rows = ((c.rsplit(', ', 1)[1], c.rsplit(', ', 1)[0], sorted(ps, key=lambda x: -reported(x))) for c, ps in places.items())
    return sorted(rows, key=lambda r: (r[0] == 'several countries', r[0], -reported(r[2][0]), r[1]))


def reported(paper):
    """How many people a paper of centre_rows() reports, to sort by. Only a number at the start counts them: “rare” among 251 patients is not 251 people."""
    return int(m[0]) if (m := re.match(r'\d+', paper[1])) else 1 if re.match('one|two', paper[1]) else 0


def centres():
    rows = centre_rows()
    lost = [f"[{short(r)}]({url(r['pmid'])})" for r in read('screening', 'not-included.csv') if r['centre'] == 'NR' and r['status'] != 'preprint or thesis']
    most = collections.defaultdict(list)
    for a, b, ps in rows:
        for p in ps:
            if reported(p) >= 10 and 'any class' not in p[1]: most[p].append((b, a))
    largest = [f"{reported(p)} people in {p[0]}: {', and '.join(b for b, a in bs)} ({' and '.join(sorted({a for b, a in bs}))})" for p, bs in sorted(most.items(), key=lambda x: -reported(x[0]))]
    return ['## Hospitals and institutes that have published people with NEFL changes', '',
            f'{len(rows)} places in {len({r[0] for r in rows} - {"several countries"})} countries or regions, with how many people who have an NEFL change each paper reports. Papers that could not be used here are included, because the people are there all the same.', '',
            '- A place is where the paper says that the patients were seen or tested. Where it does not say, and for the papers that could not be used, it is the address of the corresponding or first author, so some patients were seen elsewhere.',
            '- Papers from one place often describe some of the same people, so do not add the numbers up.',
            f"- No address was found for {' and '.join(lost)}.", '',
            f'{len(largest)} papers report ten people or more:', ''] + [f'- {x}' for x in largest] + [''] + table(['Country', 'Hospital or institute', 'Papers, and the people they report'], [[a, b, '; '.join(f'{p}: {n}' for p, n in ps)] for a, b, ps in rows])


# ---------------------------------------------------------------- OUTCOMES
WALK_HEADS = {'how they walk': 'How the person walks', 'first steps': 'First steps', 'braces': 'Braces', 'an aid since': 'An aid since', 'a wheelchair since': 'Wheelchair, or no longer walks, since', 'foot or ankle surgery': 'Foot or ankle surgery'}


def walk_words(w):
    """What one row of walking.csv says, in a few words."""
    when = w['age_as_printed'] if w['age_as_printed'] != 'NR' else ''
    if w['fact'] == 'how they walk': return w['value'] + (f', at age {w["age_years"]}' if w['age_years'] != 'NR' else ', age not given')
    if w['fact'] == 'first steps': return when or w['value']
    if w['value'] == 'no': return 'none'
    if w['fact'] == 'braces' and number(when) is not None: return f'worn at {when}'   # the age of the examination, not of the first pair
    return (w['value'] + ', ' if w['fact'] == 'an aid since' else '') + (when or 'age not given')


def walking_section(people, papers):
    """How people walk at which age, and when that changed."""
    ids, facts = {p['record_id']: p for p in people}, data('walking')
    now = [w for w in facts if w['fact'] == 'how they walk' and w['record_id'] in ids]
    from_scale, oldest = sum(w['known_from'] == 'FDS' for w in now), ('40 or over', 40, 200)
    bands = (('under 10', 0, 10), ('10 to 19', 10, 20), ('20 to 39', 20, 40), oldest)
    inside = lambda w, low, high: number(w['age_years']) is not None and low <= number(w['age_years']) < high
    sitting = [w for w in now if inside(w, *oldest[1:]) and w['value'] == 'wheelchair or bed']
    out = ['## Walking', '', '![How people walk, by age](figures/walking.svg)', '',
           f'How a person walks was found for {len(now)} people. For {from_scale} of them it comes from the functional disability scale (FDS), and for the others from the words of the paper.', '']
    rows = []
    for words, low, high in bands + (('not given', None, None),):
        c = collections.Counter(w['value'] for w in now if (number(w['age_years']) is None if low is None else inside(w, low, high)))
        rows.append([words, sum(c.values())] + [c[value] for value in WALKS])
    out += table(['Age', 'People'] + list(WALKS.values()), rows, ['People'] + list(WALKS.values()))
    out += ['', f'An aid is a cane, crutches, a walker, or the arm of another person. The FDS does not record braces, so some people in the first group may wear them. Where the aid is not stated, the paper says only that the person walks, or describes the gait.', '',
            f'**This is not the course of the disease in one person.** Each person was seen at one age, and people of one family are alike: the {len(sitting)} people of 40 or over who use a wheelchair or stay in bed come from {word(len({ids[w["record_id"]]["family_key"] for w in sitting}))} families.', '',
            '### When walking changed', '', 'Everything that a paper dates, or only mentions, for one person.', '']
    dated = {}
    for w in facts:
        if w['fact'] != 'how they walk' and w['record_id'] in ids: dated.setdefault(w['record_id'], {})[w['fact']] = w
    changed = [f for f in WALK_HEADS if f != 'how they walk']
    out += table(['Person', 'Change'] + [WALK_HEADS[f] for f in changed], [[f'[{i}]({PAGE}#/person/{i})', star(ids[i]['protein_change'])] + [walk_words(ws[f]) if f in ws else '—' for f in changed] for i, ws in dated.items()])
    return out + ['', 'Every row, with the words of the paper, is in [`data/walking.csv`](../data/walking.csv).']


# In the order of the lists.
KINDS_OF_PICTURE = ('photographs', 'video', 'MRI of leg muscles', 'brain MRI', 'X-ray and CT', 'nerve biopsy', 'muscle biopsy', 'nerve test curves')


def shown_in(picture, people):
    """The rows of the people in a picture. Where the paper names only the family, everyone here from it."""
    if picture['record_ids'] != 'NR': return [people[i] for i in picture['record_ids'].split('; ')]
    return [p for p in people.values() if p['family_key'] == picture['family_key'] != 'NR']


def figures(pictures):
    """How many figures and how many videos a list of pictures holds. "Figures S4 to S6" are three figures."""
    films = sum(p['kind'] == 'video' for p in pictures); ends = [[int(re.sub(r'\D', '', x)) for x in p['picture'].split(' to ')] for p in pictures if ' to ' in p['picture']]
    return len(pictures) - films + sum(last - first for first, last in ends), films


def pictures_section(people, papers):
    """Where the papers show people, their scans, nerve tests and tissue."""
    P, V, S = sorted(data('pictures'), key=lambda p: KINDS_OF_PICTURE.index(p['kind'])), {v['variant_id']: v for v in data('variants')}, {s['source_id']: s for s in data('sources')}
    still, films = figures(P); whole = {i for p in P for i in p['record_ids'].split('; ')} - {'NR'}
    def who(p):
        names = ', '.join(f"[{q['record_id']}]({PAGE}#/person/{q['record_id']})" for q in shown_in(p, people))
        return names if p['record_ids'] != 'NR' else f'The paper does not say who of these is shown: {names}' if names else 'A group'
    out = ['## Pictures and videos', '', f'{still} figures and {word(films)} video{"s" if films > 1 else ""} in {len({p["source_id"] for p in P})} papers show people with NEFL changes, their scans, nerve tests or tissue. At least {len(whole)} of the people here are in them. Each link opens the paper at the picture; none is copied here.', '',
           'The pictures in all the papers used here were looked through for this list. [Family trees](TREES.md) have their own page, and the numbers in charts are with the group results below.', '']
    out += table(['Kind', 'Change', 'What can be seen', 'People', 'Where', 'License of the paper'], [[p['kind'][0].upper() + p['kind'][1:], ', '.join(dict.fromkeys(star(V[i]['protein_short']) for i in p['variant_ids'].split('; '))) if p['variant_ids'] != 'NR' else '—', p['shows'], who(p),
                 f"[{p['picture']}]({p['picture_link']}), {papers[p['source_id']]}", S[p['source_id']]['license']] for p in P])
    return out + ['', 'Pictures in the papers without a Creative Commons license may not be used again without permission. A license covers the picture and not the wishes of the person in it, so take care with the photographs and the video.'
                  '  Quotes and notes are in [`data/pictures.csv`](../data/pictures.csv).']


def group_value(g):
    if g['statistic'] == 'count': return f"{g['value']} of {g['people']}" if g['people'] != 'NR' else g['value']
    if g['statistic'] == 'in words': return g['value']
    if g['statistic'] == 'each value': return g['value'].replace('; ', ', ')
    spread = '' if g['spread'] == 'NR' else f" (95% interval {g['spread']})" if g['spread_kind'].startswith('95%') else f" ({g['spread_kind']} {g['spread'].replace('/', ' and ')})" if 'quartile' in g['spread_kind'] else f" ± {g['spread']}" + (' (standard error)' if g['spread_kind'] == 'SEM' else '')
    reach = f"{g['low']} to {g['high']}" if g['low'] != 'NR' else ''
    return (f"{g['value']}{spread}" + (f' ({reach})' if reach else '') if g['value'] != 'NR' else reach).replace('-', '−')


SERIES = (r'(?P<what>hearing threshold.*, (?:left|right) ear), (?P<which>.+)', r'(?P<what>people with .+ present), (?P<which>(?:left|right) ear)', r'(?P<what>part of the) (?P<which>\w+) (?P<rest>cerebellar peduncle with .+)', r'(?P<what>ataxia score \(SARA\) against the part of the) (?P<which>\w+) (?P<rest>cerebellar peduncle .+)')


def group_results(gs):
    """The results of one group. Those that differ only in the tone, the ear or the place in the brain stand together."""
    unit = lambda g: '' if g['unit'] in ('NR', 'people', 'biopsies') or g['statistic'] == 'each value' and g['unit'] == 'points' else g['unit'] if g['unit'].startswith('%') else ' ' + g['unit']; lines = {}
    for g in gs:
        m = next((m for s in SERIES if (m := re.fullmatch(s, g['measure']))), None); ends = unit(g) + {'median': ' (median)', 'each value': ' (each person)'}.get(g['statistic'], '')
        what = ' '.join(x for x in (m['what'], m.groupdict().get('rest')) if x) if m else g['measure']
        lines.setdefault((what, ends), []).append((m['which'] + ' ' if m else '') + group_value(g))
    return '; '.join([f"{what}: {', '.join(values)}{ends}" for (what, ends), values in lines.items()] + ['the paper does not say what its ± stands for'] * any('not explained' in g['spread_kind'] for g in gs))


@functools.cache
def grouped():
    """The results that papers give only for several people together: the rows of each group, by paper, group and gene changes."""
    whole = collections.defaultdict(list)
    for g in data('group_results'):
        if g['statistic'] != 'share of people' or g['variants'] != 'NR': whole[g['source_id'], g['group'], g['variants']].append(g)
    return whole


def only_together(name):
    """The groups in which everyone has this change, or one of at most two others that the paper names beside it. mine: how many of them have this one, where the paper counts each change of the group."""
    names = {s['source_id']: short(s) for s in data('sources')} | {r['pmid']: short(r) for r in read('screening', 'not-included.csv')}
    counts = {(r['source_id'], r['protein_change']): int(r['people']) for r in data('variant_literature') if r['kind'] == 'counted or named only' and r['people'].isdigit()}
    def mine(source, changes, people):
        each = [counts.get((source, c)) for c in changes]; return counts[source, name] if None not in each and sum(each) == people else 0
    return [{'paper': names[source], 'url': url(source), 'group': group, 'with': [c for c in changes.split('; ') if c != name], 'people': (n := int(max(number(g['people']) or 0 for g in gs))), 'mine': mine(source, changes.split('; '), n), 'ill': int(all(g['people_are'] == 'with an NEFL change' for g in gs)),
             'here': gs[0]['people_listed_here'], 'results': group_results(gs), 'read': '' if gs[0]['read_from'] == 'full text' else gs[0]['read_from'],
             'quotes': [[words, in_paper(next(g for g in gs if g['quote'] == words))] for words in dict.fromkeys(g['quote'] for g in gs if g['quote'] != 'NR')] if len(gs) < 5 else [], 'notes': list(dict.fromkeys(g['notes'] for g in gs if g['notes'] != 'NR')) if len(gs) < 5 else []}
            for (source, group, changes), gs in grouped().items() if name in changes.split('; ') and changes.count(';') < 3]


def outcomes():
    people = people_here(); ids = {p['record_id']: p for p in people}
    scores, nerves, groups, blood = data('scores'), data('electrophysiology'), data('group_results'), data('blood_tests')
    papers = {s['source_id']: short(s) for s in data('sources')} | {r['pmid']: short(r) for r in read('screening', 'not-included.csv')}
    rows_, total = measured_rows(); again = dict(rows_)['Examined more than once, with results']
    second, unnamed = ([p for p in people if p['cmtns_version'] == version and number(p['cmtns']) is not None] for version in ('CMTNSv2', 'not named'))
    points = lambda paper: {s['record_id'] for s in scores if s['record_id'] in ids and s['scale'] == 'CMTNS' and paper in s['version_evidence']}   # what a paper without a version cites for the scale
    aged, lived = ([(float(p[c]), float(p['cmtns'])) for p in second if number(p[c]) is not None] for c in ('age_at_exam_years', 'years_from_onset_to_exam'))
    (source, most), = collections.Counter(p['source_id'] for p in second).most_common(1)
    out = ['# What has been measured', '',
           'For anyone planning a study: which measures have been used in people with NEFL changes, what they showed, and where nothing has been published.', '', WARNING, '',
           '![Number of people here with each kind of information](figures/what-was-measured.svg)', '',
           f'**The largest gap is change over time.** Results from more than one examination were found for {again} of {total} people. No published study was found that follows a group of people with NEFL changes and reports them separately.', '',
           f'To set two results against each other, or one result against the gene change or the years someone has had the disease, [make your own chart]({PAGE}#/chart).', '',
           '## Severity scores', '', '![Severity against age](figures/severity-and-age.svg)', '',
           'The CMT neuropathy score (CMTNS) has two versions that are not the same scale. No median mixes them here. '
           f'With the second version, the score tends to be higher the longer someone has had the disease (rank correlation {plain(rank_correlation(lived))}, {len(lived)} people), and less so with age alone ({plain(rank_correlation(aged))}, {len(aged)} people). '
           f'{most} of those {len(second)} people come from one paper ({link(source, papers[source])}).', '',
           f'For the other {len(unnamed)} people, in {len({p["source_id"] for p in unnamed})} papers, the version is not named. For {len(points("Shy 2005"))} of them the paper cites the article that describes the first version, for {word(len(points("Murphy 2011")))} the one that describes the second, and for {word(len(points("no reference")))} none. '
           'A reference is a hint and not proof, so they are listed as “version not named”. [`data/scores.csv`](../data/scores.csv) has the words behind each, and the table cell or sentence where each score stands.', '',
           'Each of these people has one score, and they carry different changes. This does not show how fast one person gets worse.', '']
    names = {'CMTNSv2': 'CMT neuropathy score, second version (0 to 36)', 'CMTNS': 'CMT neuropathy score, version not named (0 to 36)', 'FDS': 'Functional disability scale (0 to 8)', 'CMTES': 'CMT examination score, no nerve tests, part of the second version of the CMTNS (0 to 28)', 'CMTESv2': 'CMT examination score, named as the second version (0 to 28)', 'CMTPedS': 'CMT score for children (0 to 44)'}
    rows = []
    for scale, ss in sorted(cells([s for s in scores if s['record_id'] in ids and ' part: ' not in s['scale']], 'scale').items(), key=lambda x: -len({s['record_id'] for s in x[1]})):
        rows.append([names.get(scale, scale), len({s['record_id'] for s in ss}), severity([ids[s['record_id']] for s in ss]).removeprefix('version not named: ').replace(f'n={len(ss)}', many(len(ss), 'score') + ', no median: the versions may be mixed') if scale == 'CMTNS' else middle([float(s['value']) for s in ss]).replace(f'n={len(ss)}', many(len(ss), 'score')), ', '.join(link(x, papers[x]) for x in sorted({s['record_id'].rsplit('-', 1)[0] for s in ss}))])
    out += table(['Scale', 'People', 'Median, lowest and highest', 'Papers'], rows, ('People',))
    out += ['', 'Higher is worse on every scale. Values are in [`data/scores.csv`](../data/scores.csv), with the eleven parts of the children\'s score for one child.', ''] + walking_section(people, papers) + ['', '## Muscle strength', '']
    grades, steps = data('strength'), ('none', 'grade 4', 'below grade 4', 'reaches the upper arm or thigh')
    out += [f'Doctors grade strength from 0 (no movement) to 5 (normal). Grades were found for {len({g["record_id"] for g in grades} & ids.keys())} people, more than have any single severity score. This table takes the weakest muscle of the hands, and of the feet and ankles.', '']
    ages_ = (('under 10', 0, 10), ('10 to 19', 10, 20), ('20 to 39', 20, 40), ('40 or over', 40, 200))
    rows = []
    for column, name in (('distal_arm_weakness', 'Hands'), ('distal_leg_weakness', 'Feet and ankles')):
        for words, low, high in ages_ + (('not given', None, None),):
            c = collections.Counter(p[column] for p in people if p[column] != 'NR' and (number(p['age_at_exam_years']) is None if low is None else number(p['age_at_exam_years']) is not None and low <= number(p['age_at_exam_years']) < high))
            if c: rows.append([name, words, sum(c.values())] + [c[s] for s in steps])
    out += table(['Where', 'Age when examined', 'People', 'Normal', 'Grade 4', 'Below grade 4', 'Weakness reaches the upper arm or thigh'], rows, ('People', 'Normal', 'Grade 4', 'Below grade 4', 'Weakness reaches the upper arm or thigh'))
    out += ['', 'Three papers give only steps, defined by the same grades. Every grade, with the muscle and the side, is in [`data/strength.csv`](../data/strength.csv).', '', '## People examined more than once', '']
    rows = []
    compared = (('median', 'motor nerve conduction velocity', 'm/s', 'median nerve, motor speed'), ('ulnar', 'motor nerve conduction velocity', 'm/s', 'ulnar nerve, motor speed'), ('median', 'CMAP', 'mV', 'median nerve, motor response'),
                ('ulnar', 'CMAP', 'mV', 'ulnar nerve, motor response'), ('median', 'sensory nerve conduction velocity', 'm/s', 'median nerve, sensory speed'), ('ulnar', 'sensory nerve conduction velocity', 'm/s', 'ulnar nerve, sensory speed'))
    for i, es in cells(nerves, 'record_id').items():
        studies = {int(n): x for n, x in cells(es, 'study_number').items()}; age = {n: x[0]['age_at_study_years'] for n, x in studies.items()}
        if i not in ids or len(set(age.values())) < 2: continue
        when = lambda n: f'age {plain(float(age[n]))}' if age[n] != 'NR' else 'four years later' if any(e['quote'].startswith('Four years later') for e in studies[n]) else 'age not given'
        def told(nerve, measure, study):
            """What one study says, as printed. A speed that the paper calls neither motor nor sensory stands in for the motor one, and says so."""
            exact = [e for e in study if (e['nerve'], e['measure']) == (nerve, measure)] if 'sensory' in measure else results_for(nerve, measure, study)
            loose = [] if exact or measure != 'motor nerve conduction velocity' else [e for e in study if e['nerve'] == nerve and 'not stated' in e['measure'] and 'velocity' in e['measure']]
            values = list(dict.fromkeys('no response' if e['no_response'] == 'yes' else e['value'] for e in exact or loose))
            return values and values[:-1] + [values[-1] + (' (motor or sensory not stated)' if loose else '')]
        for nerve, measure, unit, name in compared:
            seen = [(when(n), values) for n in sorted(studies) if (values := told(nerve, measure, studies[n]))]
            if len(seen) > 1 and any(v != 'no response' for _, values in seen for v in values):
                rows.append([f"[{i}]({PAGE}#/person/{i})", star(ids[i]['protein_change']), name + ', ' + unit, '; '.join(f"{words}: {', '.join(values)}" for words, values in seen)])
    for i, ss in cells([s for s in scores if s['visit'] != 'NR'], 'record_id').items():
        for scale, two in cells(ss, 'scale').items():
            if i in ids and len(two) > 1 and ' part: ' not in scale: rows.append([f"[{i}]({PAGE}#/person/{i})", star(ids[i]['protein_change']), names.get(scale, scale), '; '.join(f"{s['visit']}: {s['value']}" for s in sorted(two, key=lambda s: s['visit'] != 'first'))])
        parts = {s['scale'].partition(' part: ')[2]: {} for s in ss if ' part: ' in s['scale']}
        for s in ss:
            if ' part: ' in s['scale']: parts[s['scale'].partition(' part: ')[2]][s['visit']] = s['value']
        moved = [f"{k} {v['first']} to {v['one year later']}" for k, v in parts.items() if v['first'] != v['one year later']]
        if moved: rows.append([f"[{i}]({PAGE}#/person/{i})", star(ids[i]['protein_change']), 'the parts of that score that changed (0 to 4 each)', '; '.join(moved)])
    fat = cells([m for m in data('imaging') if 'grade' in m['unit']], 'record_id')
    for i, ms in fat.items():
        scans = sorted({(float(m['age_at_scan_years']), m['scan_number']) for m in ms})
        if len(scans) > 1:
            key = lambda m: (m['body_part'], m['level'], m['structure'], m['side'])
            first, last = ({key(m): float(m['value']) for m in ms if m['scan_number'] == n} for n in (scans[0][1], scans[-1][1])); both = first.keys() & last.keys()
            for part in ('thigh', 'calf'):
                k = [x for x in both if x[0] == part]
                rows.append([f"[{i}]({PAGE}#/person/{i})", star(ids[i]['protein_change']), f'{part}, fat in muscle on MRI (0 to 4), average of {len(k)} readings', f'age {plain(scans[0][0])}: {plain(statistics.mean(first[x] for x in k))}; age {plain(scans[-1][0])}: {plain(statistics.mean(last[x] for x in k))}'])
    out += table(['Person', 'Change', 'Measured', 'Results'], rows)
    out += ['', 'The average of fat grades is worked out here. The single grades are in [`data/imaging.csv`](../data/imaging.csv).', '', '## Neurofilament light in the blood', '',
            'Neurofilament light is the usual blood marker of nerve damage, and it is the protein that NEFL makes. Whether it rises in CMT2E therefore matters for any trial. **Two reports were found, and they do not agree.**', '']
    nfl, single = ([g for g in groups if g['measure'] == 'blood neurofilament light' and (g['statistic'] == 'each value') == alone] for alone in (False, True)); one = [b for b in blood if b['test'] == 'neurofilament light']
    score = lambda b: m[1].removeprefix('= ') if (m := re.search(r'Z-Score ([=>] [\d.]+)\)', b['quote'].split(' ; ')[1 + one.index(b)])) else 'not printed'
    out += table(['Paper', 'People', 'NEFL change', 'Result', 'Raised?'], [[link(g['source_id'], papers[g['source_id']]), g['people'], 'not named', f"median {g['value']} {g['unit']} ({g['low']} to {g['high']}) in plasma. One by one, from the chart: {', '.join(single[0]['value'].split('; '))}. 25 healthy people had a median of 7.54 (4.52 to 15.8)", 'no (P = .939)'] for g in nfl] +
                 [[link(one[0]['source_id'], papers[one[0]['source_id']]), len(one), ', '.join(dict.fromkeys(star(ids[b['record_id']]['protein_change']) for b in one)), '; '.join(f"{b['value']} {b['unit']} at age {ids[b['record_id']]['age_at_exam_years']} (Z-score {score(b)})" for b in one) + ' in serum', 'yes, for their age, the paper says']], ('People',))
    out += ['', f'Neither can stand for everyone with NEFL disease. The first does not say which changes its nine people carry. The three people in the second are from {word(len({ids[b["record_id"]]["family_key"] for b in one}))} families with one change, L97I, which ClinVar calls uncertain. '
            'The two also used different tests, one on plasma and one on serum, so their numbers cannot be compared. The authors of the first give two possible reasons for the low values: less of the protein in the nerve fibres, or a changed protein that the antibodies in the test no longer recognize.', '',
            'Other blood tests of single people are in [`data/blood_tests.csv`](../data/blood_tests.csv): ' + ', '.join(f'{t} ({len({b["record_id"] for b in bs})})' for t, bs in cells([b for b in blood if b['test'] != 'neurofilament light'], 'test').items()) + '.', '',
            '## Biopsies', '']
    out += table(['Person', 'Change', 'Tissue', 'Age', 'What was seen', 'Paper'], [[f"[{b['record_id']}]({PAGE}#/person/{b['record_id']})", star(ids[b['record_id']]['protein_change']), (b['site'] + ' ' if b['site'] != 'NR' else '') + b['tissue'], dash(b['age_at_biopsy_years']), b['findings'], link(b['source_id'], papers[b['source_id']])] for b in data('biopsies')])
    out += [''] + pictures_section(ids, papers) + ['', '## Results given only for a group', '', 'These papers report NEFL as a group, so the people cannot be told apart. A few of them may also be here one by one.', '']
    named = lambda words: re.sub(r'(PMC\d+|\b\d{8}\b)(?:-G\d+(?: to G\d+)?)?', lambda m: link(m[1], papers[m[1]]), words) if words != 'NR' else '—'
    seen_in = lambda gs: '' if not (places := [x for x in dict.fromkeys(g['read_from'] for g in gs) if x != 'full text']) else f" ({', '.join(places).replace(' only', '')})"
    out += table(['Group', 'People', 'Results', 'Paper', 'Holds people who are also in'], [[name + (f' ({star(changes)})' if changes != 'NR' else ''), f'{n:,.0f}' if (n := max(number(g['people']) or 0 if not g['people_are'].startswith('not people') else 0 for g in gs)) else '—', group_results(gs), link(source, papers.get(source, source)) + seen_in(gs), named(gs[0]['overlaps_with'])] for (source, name, changes), gs in grouped().items()], ('People',))
    out += ['', 'A number after ± is the standard deviation, unless the table says otherwise. A standard error is much smaller than a standard deviation, so do not compare the two. Numbers in brackets are the lowest and highest. Averages are means unless they say median. Where a figure is named beside the paper, the numbers were read from that figure.', '', '**Do not add up groups that share people.** The last column names them.']
    out += ['', 'Quotes and notes are in [`data/group_results.csv`](../data/group_results.csv).', '', '## What each measure covers', '',
            f'- **Nerve tests**: {len(nerves):,} results from {len({e["record_id"] for e in nerves})} people, each with nerve, side, place and age where given: [`data/electrophysiology.csv`](../data/electrophysiology.csv).',
            f'- **MRI**: {len(data("imaging")):,} readings from {len({m["record_id"] for m in data("imaging")})} people in one Korean paper: fat in {len({m["structure"] for m in data("imaging") if "grade" in m["unit"]})} muscles of the thigh and calf, and the size of the sciatic nerve.' if any(m['measure'] == 'cross-sectional area' for m in data('imaging')) else '',
            '- **Not found for single people with NEFL changes**: walking distance or speed, grip measured with a device, quality of life, and data from wearable sensors. One child has a walking test and grip as parts of the children\'s score. This is what these papers print, not proof that nobody has measured more.', '', MADE]
    return out


# ---------------------------------------------------------------- MODELS
def not_studied():
    """Changes carried by people here with no laboratory study. The altered protein is what counts, whichever DNA change makes it."""
    S = data('variant_summary')
    studied = {s['protein_change'] for s in S if laboratory(s) != 'none found'}
    here = [s for s in S if s['people'] != '0']
    return here, sorted((s for s in here if s['protein_change'] not in studied), key=lambda s: (-int(s['people']), int(s['codon'])))


def tried(m):
    """What a laboratory study tested to change the course, to stand beside its result. Without it, the words of a paper on a failed test would read like words on the disease."""
    return re.sub('^none', 'nothing', m['intervention_tested'])


def models():
    M, V = data('models_and_therapies'), {v['variant_id']: v for v in data('variants')}
    here = collections.Counter(p['variant_id'] for p in people_here()); by = cells(M, 'variant_id')
    changes, bare = not_studied()
    tested = [m for m in M if not m['intervention_tested'].startswith('none')]
    paper = lambda m: f"[{short(m)}]({url(m['pmcid']) if m['pmcid'] != 'NR' else url(m['pmid'])})"
    out = ['# Models and laboratory studies', '',
           f'{len(M)} entries from {len({m["pmid"] for m in M})} papers: animals, patient cells, and tests of the altered protein in cells or on its own. A paper has one entry for each change and each kind of model that it studied. This is a list of what exists, not a judgment of it. Several papers can use cells from the same person, so more papers are not always more people. The notes say where that is known.', '',
           f'Of the {len(changes)} changes in the DNA carried by people here, {len(changes) - len(bare)} have at least one such study, and {len(bare)} have none that was found. {sum(int(s["people"]) for s in bare)} of the {sum(here.values())} people carry one of those {len(bare)}. [GAPS.md](GAPS.md) lists them.', '',
           'It covers published papers only. Work that a company or charity has announced but not published is not here, and that says nothing about whether the work continues. Most entries were read from the abstract. “Read from” says which ones.', '', WARNING, '', '## How much there is, by change', '',
           'Each number counts papers, and one paper can stand in more than one column. Changes with people here and no paper at all are in [GAPS.md](GAPS.md).', '']
    kinds_ = (('In mice', 'mouse model'), ('In zebrafish', 'zebrafish model'), ('In patient cells', 'patient cells'), ('In patient tissue', 'patient tissue'), ('In other cells', 'cell assay'), ('On the protein alone', 'protein assay'))
    papers_in = lambda ms, keep=lambda m: True: len({m['pmid'] for m in ms if keep(m)})
    proteins = cells([m | {'short': V[m['variant_id']]['protein_short']} for m in M if m['variant_id'] != 'NR'], 'short'); carried = collections.Counter(p['protein_change'] for p in people_here())
    out += table(['Change', 'People here', 'Papers'] + [h for h, _ in kinds_] + ['Something tested to change the course'],
                 [[f"[{star(c)}]({PAGE}#/change/{quote(c)})", carried[c], papers_in(ms)] + [papers_in(ms, lambda m: m['study_kind'] == k) for _, k in kinds_] + [papers_in(ms, lambda m: not m['intervention_tested'].startswith('none'))] for c, ms in sorted(proteins.items(), key=lambda x: (-papers_in(x[1]), -carried[x[0]], x[0]))],
                 ('People here', 'Papers', *(h for h, _ in kinds_), 'Something tested to change the course'))
    out += ['', '## Anything tested as a treatment, or to change the course', '', 'All of this was done in animals, in cells or on the protein alone, and not in people. [What came of it, sorted by idea](TRIED.md).', '']
    out += table(['What was tested', 'Change', 'In', 'What the paper says', 'Paper', 'Read from'], [[m['intervention_tested'], change(V[m['variant_id']]) if m['variant_id'] != 'NR' else star(m['variant_as_printed']), m['model'], f"“{star(m['quote'])}”", paper(m), 'full text' if m['evidence_source'].startswith('full') else 'abstract'] for m in sorted(tested, key=lambda m: m['year'])])
    order = sorted((i for i in by if i != 'NR'), key=lambda i: (int(V[i]['codon']), i))
    names = {'mouse model': 'Mouse', 'zebrafish model': 'Zebrafish', 'patient cells': 'Patient cells', 'patient tissue': 'Patient tissue', 'cell assay': 'Cells', 'protein assay': 'Protein'}
    out += ['', '## Everything, by change', '']
    for i in order + ['NR']:
        same = carried[V[i]['protein_short']] - here[i] if i != 'NR' else 0   # people in whom another change of the DNA alters the protein in the same way
        out += ['### ' + (f"{change(V[i])}, {many(here[i], 'person', 'people') if here[i] else 'nobody'} here" + (f' ({same} more {"has" if same == 1 else "have"} {star(V[i]["protein_short"])} from another change of the DNA)' if same else '') if i != 'NR' else 'Not one change found in a patient, or the abstract does not say which'), '']
        some = any(m in tested for m in by[i])   # the column stands only where one of the studies tested something
        out += table(['Kind', 'Model', *(['Tested to change the course'] if some else []), 'What the paper says', 'Paper', 'Read from'], [[names[m['study_kind']], m['model'] + (f" (printed as {star(m['variant_as_printed'])})" if i == 'NR' else ''), *([tried(m)] if some else []), f"“{star(m['quote'])}”" + (f" {m['notes']}" if m['notes'] != 'NR' else ''), paper(m), ('full text' if m['evidence_source'].startswith('full') else 'abstract') + f" ([check or correct it]({PAGE}#/check?card={quote(m['study_row_id'])}))"] for m in sorted(by[i], key=lambda m: (list(names).index(m['study_kind']), m['year']))]) + ['']
    out += ['The same list as a file: [`data/models_and_therapies.csv`](../data/models_and_therapies.csv).', '', MADE]
    return out


# ---------------------------------------------------------------- TREES
def tested_without_it(people):
    """The people of a tree who were tested and do not carry the change: the parents of someone in whom it is new, those who married in, and the other relatives."""
    by, clear = {p['person']: p for p in people}, lambda p: p['carries_change'] == 'no'
    new = {q for p in people if p['carries_change'] == 'yes' and len(parents(p)) == 2 and all(clear(by[q]) for q in parents(p)) for q in parents(p)}
    rest = [p for p in people if clear(p) and p['person'] not in new]
    wed = [p for p in rest if p['relation_to_index'].split()[-1] in ('husband', 'wife', 'partner')]
    return [by[q] for q in new], wed, [p for p in rest if p not in wed]


def about_people(people):
    """What a tree has to say about single people, each note once, with their numbers in the drawing."""
    return [[', '.join(p['person'] for p in ps), note] for note, ps in cells([p for p in people if p['notes'] != 'NR'], 'notes').items()]


def without_signs(T, N, homes):
    """What the trees and the other families say about people without signs who carry the change, or must or may do so, and the affected people who do not."""
    V, by = {v['variant_id']: v['protein_short'] for v in data('variants')}, cells(people_here(), 'family_key'); papers = {s['source_id']: short(s) for s in data('sources')}
    lines, name = [], lambda key: f"{star(N[key][1])}, [{N[key][0]}]({T[key][0]['figure_link']})"
    for key, people in T.items():
        words = []
        if any(p['must_carry'] == 'one of the two parents' for p in people):
            pairs = [p for p in people if p['must_carry'] == 'one of the two parents']; drawn = 'both are drawn without signs' if all(p['affected'] == 'no' for p in pairs) else 'one is drawn as affected' if any(p['affected'] == 'yes' for p in pairs) else 'the paper does not say whether they were ill'
            words.append(f"one of the parents {pairs[0]['person']} and {pairs[1]['person']} must carry it, in all cells or in some, because more than one of their children does. No result is printed for them, and {drawn}")
        if sure := [p for p in people if p['must_carry'] == 'yes']:
            words.append(f"{' and '.join(re.sub(r', ([^,]+)$', r' and \1', ', '.join(p['person'] for p in ps)) + ' must carry it, and ' + {'yes': 'is affected' if len(ps) == 1 else 'are affected', 'no': 'has no signs' if len(ps) == 1 else 'have no signs', 'unknown': 'the paper does not say whether ' + ('this person was' if len(ps) == 1 else 'they were') + ' ill'}[ill_] for ill_, ps in cells(sure, 'affected').items())}")
        if unsure := [p for p in people if p['carries_change'] == 'yes' and p['affected'] not in ('yes', 'no')]: words.append(f"{unsure[0]['person']} carries it, and the paper says that it is not known whether this person is ill")
        if open_ := [p['person'] for p in people if p['tested'] == 'yes' and p['carries_change'] == 'NR']:
            if people[0]['source_id'] != 'PMC3242783': raise SystemExit('without_signs(): the words about a tested person without a printed result are for one paper only')
            words.append(f"{' and '.join(open_)} were tested, and no result is printed for them. One sentence of the paper can be read as saying that they carry it")
        if homes[key]['segregation'] == 'unclear': words.append('the paper itself calls it unclear whether the change goes with the disease here')
        if words: lines.append(f"- {name(key)}: {'; '.join(words)}.")
    for key, f in homes.items():
        if key in T or f['unaffected_carriers'] == '0' and f['affected_relatives_without_it'] in ('0', 'NR'): continue
        n = int(f['unaffected_carriers']); two_ = any(p['zygosity'] == 'homozygous' for p in by[key])
        lines.append(f"- {star(V[f['variant_id']])}, a family without a printed tree in {link(f['source_id'], papers[f['source_id']])}: " + (f"{many(n, 'relative')} without signs {'carries' if n == 1 else 'carry'} it" + (' in one copy, and the affected people have it in both' if two_ else '') if n else f"{many(int(f['affected_relatives_without_it']), 'affected relative')} was tested and does not carry it") + '.')
    return lines


def family_trees():
    T, N = trees(), names(); everyone = [p for people in T.values() for p in people]
    total = lambda ps: sum(int(p['people']) for p in ps)
    split = {key: tested_without_it(people) for key, people in T.items()}; new, wed, kin = ([p for s in split.values() for p in s[k]] for k in range(3))
    ill, well = ([p for p in everyone if p['affected'] == k] for k in ('yes', 'no')); unsure = [p for p in everyone if p['affected'] in ('suspected', 'unknown')]
    carry = lambda ps: total(p for p in ps if p['carries_change'] == 'yes')
    if any(p['carries_change'] == 'no' for p in ill): raise SystemExit('family_trees(): someone affected does not carry the change, and the text says otherwise')
    two = [key for key, people in T.items() if any(p['copies_of_change'] == '2' for p in people)]; carriers = [(key, p) for key, people in T.items() for p in people if p['affected'] == 'no' and p['carries_change'] == 'yes']
    if [key for key, _ in carriers] != two * 2: raise SystemExit('family_trees(): the people without signs who carry the change are no longer the two parents of the recessive family')
    row = lambda name, ps: [name, carry(ps), total(p for p in ps if p['carries_change'] == 'no'), total(p for p in ps if p['tested'] == 'yes' and p['carries_change'] == 'NR'), total(p for p in ps if p['tested'] == 'no'), total(p for p in ps if p['tested'] == 'NR'), total(ps)]
    others = [p for p in well if p not in new]; homes = {f['family_key']: f for f in data('families')}
    related_, dominant_ = (sum(int(homes[key]['affected_relatives_with_it']) for key in keys) for keys in (T, [key for key in T if key not in two]))
    if related_ != carry(ill) - sum(any(p['affected'] == 'yes' and p['carries_change'] == 'yes' for p in people) for people in T.values()): raise SystemExit('family_trees(): families.csv and the trees do not have the same number of affected relatives')
    silent = without_signs(T, N, homes); unread, = (s for s in data('sources') if s['supplement'].startswith('not read') and 'family trees' in s['supplement'])
    out = ['# Family trees', '', f'{len(T)} family trees with an NEFL change are printed in {len({p["source_id"] for p in everyone})} of the papers here. They show {total(everyone)} people, and {total(ill)} of them are affected. All are drawn again here in one style, from [`data/family_trees.csv`](../data/family_trees.csv). '
           'Nothing is copied from the pictures in the papers, and the name of each tree leads to the original.', '',
           f'There are more. {link(unread["source_id"], short(unread))} has family trees in a supplementary file that the open copy lacks, and the papers that could not be used here print others.', '', WARNING, '', '## Who carries the change', '',
           f'**All {related_} affected relatives with a known result carry the change.** {dominant_} of them are in families where one changed copy is enough, and {related_ - dominant_} in the one family where two are needed. '
           f'Another {carry(ill) - related_} affected people with a known result are the first person of their family. They were found because they carry the change, so they do not show that it goes with the disease.', '']
    out += table(['People in the trees', 'Carry the change', 'Tested, do not carry it', 'Tested, result not printed', 'Not tested', 'Paper does not say', 'All'],
                 [row('Affected', ill), row('Not affected: both parents of someone in whom the change is new *', new), row('Not affected: everyone else', others), row('Suspected of being affected, or not known', unsure)], ('All', 'Carry the change', 'Tested, do not carry it', 'Tested, result not printed', 'Not tested', 'Paper does not say'))
    out += ['', f'\\* The papers call the change of these {word(sum(bool(s[0]) for s in split.values()))} people new (de novo), and print no result for the parents. So the {total(new)} parents are taken as tested and without it.', '',
            f'The {total(kin) + total(wed)} others who were tested and do not carry it are {total(kin)} blood relatives and {total(wed)} people who married into the family. The {len(carriers)} people without signs who carry it are the parents in the one recessive family ({star(N[two[0]][1])}). They have one changed copy each, and their affected children have two.', '',
            '**Not every family fits that picture.** The numbers are those in the drawings below.', '', *silent, '',
            'Papers seldom test the relatives who are well, and they print the trees of families in which the change goes with the disease. So these trees cannot show how often a carrier stays well.', '', '## The families', '']
    out += table(['Change', 'Family tree', 'People', 'Affected', 'Affected and known to carry it', 'Blood relatives without signs, tested, do not carry it', 'New in the family (de novo)'],
                 [[f"[{star(N[key][1])}]({PAGE}#/change/{quote(N[key][1])})", f"[{N[key][0]}]({people[0]['figure_link']})", *counts(people), carry(p for p in people if p['affected'] == 'yes'), total(split[key][2]), f"yes ({homes[key]['de_novo_basis']})" if homes[key]['de_novo'] == 'yes' else '—'] for key, people in T.items()],
                 ('People', 'Affected', 'Affected and known to carry it', 'Blood relatives without signs, tested, do not carry it'))
    out += ['', 'To weigh a change by how it runs in families, use the table [How each change runs in families](CURATION.md#how-each-change-runs-in-families). It counts the affected relatives without the first person, and names the families that are related to each other.', '', '## How to read the drawings', '',
            '- A square is a man, a circle a woman, and a diamond someone whose sex the picture does not show.', '- Filled means affected, and empty means not affected. What a half filled symbol means stands under its tree. A question mark means that it is not known, or only suspected.',
            '- A line through a symbol means that the person has died. A number inside is how many people it stands for. The arrow points at the person through whom the family was found. A double line joins relatives who had children together.',
            '- Under a symbol, +/− means one changed copy of the gene, +/+ two, and −/− none. A + alone means that the paper does not say how many. In brackets, the result comes from the words of the paper and not from its picture. “Tested” means that the paper does not print the result.',
            '- The small number beside a symbol is the number of the person in the table. The blue number under it is the last part of the record of someone who is described here: 26 in a tree of PMC8830812 is PMC8830812-26.', '',
            f'For programs that read pedigrees, all trees are in one [PED file]({PAGE}genome/nefl-family-trees.ped).', '', '## The trees', '']
    for change_, keys in cells([{'change': N[key][1], 'key': key} for key in T], 'change').items():
        out += [f'### {star(change_)}', '']
        for key in (k['key'] for k in keys):
            people = T[key]
            out += [f"[{N[key][0]}]({people[0]['figure_link']}): {about(people)}{REPO_ONLY}", '', f"![Family tree with {star(change_)} from {N[key][0]}](figures/tree-{key}.svg)", '']
            if notes := about_people(people): out += [f'- {numbers(who)}: {note}{REPO_ONLY}' for who, note in notes] + ['']
    return out + [MADE]


# ---------------------------------------------------------------- LITERATURE
def shelves():
    """The papers used here, by what they give: people one by one, people only as a group, or nobody with NEFL disease."""
    none, S = {c['source_id'] for c in data('cohorts') if c['n_nefl'] == '0'}, data('sources')
    people = sorted((s for s in S if s['individuals_extracted'] != '0'), key=lambda s: (-int(s['individuals_extracted']), s['year']))
    others = sorted((s for s in S if s['individuals_extracted'] == '0'), key=lambda s: (s['year'], s['first_author']))
    gives = lambda s: s['cohort_only_data'] != 'NR' and s['source_id'] not in none
    return people, [s for s in others if gives(s)], [s for s in others if not gives(s)]


WHY_NOT = {'excluded on rights grounds': 'Free to read, but without permission for this use', 'subscription only': 'Behind a subscription, and no free copy found',
           'supplement not reached': 'The NEFL results are in a file that could not be reached', 'not online': 'Not online', 'preprint or thesis': 'Preprints and theses'}


def where(r):
    """The address of a paper that could not be used."""
    return url(r['pmid']) if r['pmid'] != 'NR' else 'https://doi.org/' + r['doi'] if r['doi'] != 'NR' else re.search(r'https://\S+', r['note'])[0]


def literature():
    S, N = data('sources'), read('screening', 'not-included.csv')
    with_people, gives, nothing = shelves()
    other = {t: {(r['source_id'] if 'source_id' in r else r['record_id'].rsplit('-', 1)[0]) for r in data(t)} for t in ('electrophysiology', 'scores', 'strength', 'imaging', 'biopsies', 'blood_tests', 'pictures', 'family_trees', 'group_results', 'cohorts')}
    words = {'electrophysiology': 'nerve tests', 'scores': 'scores', 'strength': 'muscle strength', 'imaging': 'MRI', 'biopsies': 'biopsies', 'blood_tests': 'blood tests', 'pictures': 'pictures', 'family_trees': 'family trees', 'group_results': 'results for a group', 'cohorts': 'numbers tested'}
    title = lambda s: s['title'].replace('|', '/'); shown = {s['pmid'] for s in S + N}; lab = {m['pmid'] for m in data('models_and_therapies')}
    away = lambda studied: listed(sorted(f"{r['first_author']} {r['year']}{r['letter']}" for r in read('tools', 'maps', 'paper_letters.csv') if r['pmid'] not in shown and (r['pmid'] in lab) == studied))
    out = ['# The papers', '', f'A reading list for NEFL disease in people: {len(S)} papers used here, and {len(N)} that belong here but could not be used. Laboratory studies are in [MODELS.md](MODELS.md).', '',
           f'Where papers share a first author and a year, each has a letter, the same one on every page. Here these are {listed(sorted(short(s) for s in S + N if letters().get(s["pmid"])))}. {away(False)} are in [HOW_MANY.md](HOW_MANY.md), and {away(True)} in [MODELS.md](MODELS.md).', '',
           f'The search behind it, and what it may have missed, is in [METHODS.md](../METHODS.md). What was decided about every paper looked at is in [`screening/`](../screening/).', '',
           f'To keep these papers and the laboratory studies in Zotero, EndNote or another program, [download them as a reading list]({PAGE}reading-list.ris). Each comes with keywords for how it is used here and which changes it names.', '',
           f'## Papers with people described one by one ({len(with_people)})', '']
    holds = lambda s: ', '.join(words[t] for t in words if s['source_id'] in other[t]) or '—'
    mark = lambda s: ' *' if s['individuals_reported'] != s['individuals_extracted'] else ''
    out += table(['Paper', 'People with an NEFL change that the paper reports', 'Records here', 'Country', 'Also holds', 'Title'], [[link(s['source_id'], short(s)), s['individuals_reported'], s['individuals_extracted'] + mark(s), s['country'] if s['country'] != 'NR' else '—', holds(s), title(s)] for s in with_people], ('People with an NEFL change that the paper reports', 'Records here'))
    out += ['', f'The {tally()["records"]} records are {tally()["people"]} people, because {tally()["repeats"]} records repeat someone from another paper.', '', '\\* Not the number that the paper reports:', '']
    out += [f"- {link(s['source_id'], short(s))}: {s['why_numbers_differ'].rstrip('.')}." for s in with_people if mark(s)] + ['']
    says = lambda s: (s['cohort_only_data'] if s['cohort_only_data'] != 'NR' else s['notes']).replace('Read in full once, not twice. ', '')
    rows = lambda some: [[link(s['source_id'], short(s)), s['country'] if s['country'] != 'NR' else '—', says(s), title(s)] for s in some]
    out += [f'## Papers that count or describe people only as a group ({len(gives)})', ''] + table(['Paper', 'Country', 'What it gives', 'Title'], rows(gives))
    out += ['', f'## Papers read in full that turned out to hold no one with NEFL disease ({len(nothing)})', '', 'They tested the gene and found nothing in it, found a change that the authors do not blame, or do not give a result for it.', ''] + table(['Paper', 'Country', 'What was found', 'Title'], rows(nothing))
    out += ['', f'## Papers that belong here but could not be used ({len(N)})', '', 'What their abstracts, or a table in another paper, say about NEFL, so that anyone with access knows where to look. A dash means that neither says, and “none” that a group was tested and nobody had a change. If you wrote one of them, you can [give its facts yourself](../CONTRIBUTING.md).', '']
    for status, heading in WHY_NOT.items():
        mine = [r for r in N if r['status'] == status]
        if mine: out += [f'### {heading} ({len(mine)})', ''] + table(['Paper', 'People with an NEFL change', 'Changes named', 'Title'], [[f"[{short(r)}]({where(r)})", dash(r['nefl_people']), star(dash(r['nefl_changes'])), title(r)] for r in sorted(mine, key=lambda r: (r['year'], r['first_author']))]) + ['']
    out += ['The reason for each is in [`screening/not-included.csv`](../screening/not-included.csv).', '', MADE]
    return out


# ---------------------------------------------------------------- GAPS
def most_studied():
    """The change in the most laboratory papers with those that come second, how many papers take up any of them, and how many papers there are."""
    papers, studies = collections.defaultdict(set), data('models_and_therapies')
    for m in studies:
        if m['protein'] != 'NR': papers[m['protein'].replace('p.', '')].add(m['pmid'])
    second = sorted(map(len, papers.values()))[-2]; top = sorted((c for c in papers if len(papers[c]) >= second), key=lambda c: (-len(papers[c]), c))
    return top, len(set().union(*map(papers.get, top))), len({m['pmid'] for m in studies})


def gaps():
    V = {v['variant_id']: v for v in data('variants')}
    people, N = people_here(), read('screening', 'not-included.csv')
    here, bare = not_studied()
    top, on_top, papers = most_studied()
    out = ['# What is still missing', '',
           'For anyone deciding what to study next. Everything here is counted from the papers in this dataset, so a gap means that no paper we may use reports it. It does not mean that nobody has done it.', '', WARNING, '',
           '## Changes found in people, with no laboratory study', '',
           f'{len(bare)} of the {len(here)} changes in the DNA carried by people here have no published study in mice, patient cells or tissue, other cells or on the protein that we found. {sum(int(s["people"]) for s in bare)} of the {len(people)} people here carry one of them. '
           f'The studies that exist sit on a few changes: {on_top} of the {papers} papers in [MODELS.md](MODELS.md) look at {listed(top, " or ")}.', '']
    out += table(['Change', 'Part of the protein', 'People here', 'Families', 'In the 2017 review', 'ClinVar'],
                 [[change(V[s['variant_id']]), s['protein_region'], s['people'] + (' †' if s['possible_repeats'] != '0' else ''), s['families'], reviewed(s), clinvar(V[s['variant_id']])] for s in bare], ('People here', 'Families'))
    rows, total = measured_rows()
    few = sorted((r for r in rows if r[1] < total / 4), key=lambda r: r[1])
    gone, shown = [p for p in data('individuals') if p['deceased_age'] != 'NR'], {p['record_id']: p['protein_change'] for p in people}
    drawn = sum(int(t['people']) for t in data('family_trees') if t['drawn_as_deceased'] == t['affected'] == 'yes' and t['record_id'] not in {p['record_id'] for p in gone})
    kinds_by = cells([p for p in people if p['neuropathy_group'] != 'NR' and p['protein_change'] != 'NR'], 'protein_change')
    split = sorted(((c, collections.Counter(p['neuropathy_group'] for p in ps)) for c, ps in kinds_by.items() if len({p['neuropathy_group'] for p in ps}) > 1), key=lambda x: -sum(x[1].values()))
    out += ['', '† One or more may be the same person as someone else here.', '', '## Rarely measured in people', '',
            f'Of the {total} people here, this many have each result. [OUTCOMES.md](OUTCOMES.md) has all of them.', ''] + [f'- {name}: {n}' for name, n in few]
    out += ['- A walking test in meters or seconds, grip in kilograms, quality of life, and data from wearable sensors: none found. For three people the paper says roughly how far they can walk',
            f"- How long people with an NEFL change live: no paper used here has studied it. They give the age at death of {'only one person' if len(gone) == 1 else many(len(gone), 'person', 'people')} with such a change: {listed([p['deceased_age'] for p in gone])}, with {listed(sorted({star(shown[p['record_id']]) for p in gone}))}. The family trees show {drawn} more ill relatives as deceased, without an age", '',
            'No published study was found that follows a group of people with NEFL changes over time and reports them separately.', '',
            '## What papers leave out about a person', '',
            f'How many of the {len(people)} people have each of these. Anyone who writes up a new person can add most by giving the ones at the bottom. Beside each stands what would let others compare the person with those here.', '',
            f'[A form in Excel]({PAGE}new-patient.xlsx) asks for all of this, in the same words as the tables here, with the signs and the nerve tests that papers report most. It stays on your computer, and it can go into the supplement of your paper.', '']
    given = [('Sex', 'sex', 'For each person, also in a table of many'), ('Age when examined', 'age_at_exam_years', 'In years, beside each test result'),
             ('Whether the change is new, or how it is passed on', 'inherited', 'Which relatives were tested, and what each test showed'), ('Age when it began, as a number', 'age_at_onset_years', 'A number instead of a word such as "childhood", and what came first'),
             ('Type of nerve disease', 'neuropathy_type_reported', 'With the motor speed that it rests on, and in which nerve it was measured'), ('One or two copies changed', 'zygosity', 'Also when it is one copy'),
             ('Brain and spinal cord, normal or not', 'cns_involvement', 'Also when all is normal: reflexes, muscle tone, MRI'), ('Hearing, normal or not', 'hearing_loss', 'Also when it is normal, and how it was tested'),
             ('How the person walks', 'walking', 'Alone, with which aid, or not at all, and since what age'), ('Ancestry', 'ancestry', 'As the person describes it'), ('Country, for this person', 'country', 'Where the person was seen')]
    # That nobody else in the family is ill does not say whether the change is new, so an isolated case counts as not known.
    more = {p['record_id']: {'walking': p['walking'], 'hearing_loss': p['hearing_loss'], 'inherited': p['inheritance_group'].replace('isolated case', 'NR')} for p in people}; whole = [p | more[p['record_id']] for p in data('individuals') if counted(p)]; says = {c: sum(p[c] != 'NR' for p in whole) for _, c, _ in given}; again = dict(rows)['Examined more than once, with results']
    out += table(['What', 'People', 'Share', 'What makes it useful to others'], [[name, says[c], f'{100 * says[c] / len(whole):.0f}%', how] for name, c, how in sorted(given, key=lambda x: -says[x[1]])] + [['Results from more than one examination', again, f'{100 * again / len(whole):.0f}%', 'The same tests again, with the age each time']], ('People', 'Share'))
    closed = sum(r['status'] in ('subscription only', 'excluded on rights grounds') for r in N)
    cut = [p for p in people if p['consequence'] in ('nonsense', 'frameshift', 'splice site') and p['zygosity'] == 'heterozygous']; ill = [p for p in cut if p['affected'] == 'yes']
    if len({(p['protein_change'], p['family_key']) for p in ill}) != 1 or {p['protein_change'] for p in ill} & {p['protein_change'] for p in cut if p['affected'] == 'no'}: raise SystemExit('gaps(): the sentence on one cut-short copy does not fit the data')
    called = cells([p for p in people if p['disease'] != 'NR'], 'disease'); by_change = [len({p['disease'] for p in ps if p['disease'] != 'NR'}) for ps in cells(people, 'protein_change').values()]
    out += ['', 'Two more things help:', '',
            f"- **Say whether the person or the family was in an earlier paper.** {sum(p['duplicate_of'].startswith('possible') for p in whole)} people here may be the same as someone else here, and the papers do not say so.",
            f'- **Publish under an open license**, or post a copy that has one. Of the {len(N)} papers that belong here but could not be used, {closed} are behind a subscription or do not clearly allow their reuse.', '', '## Reports that do not agree', '',
            '- **Neurofilament light in the blood.** One paper found it no higher than in healthy people (9 people, changes not named), and another found it raised (3 people, all with L97I). They used different tests. The numbers are in [OUTCOMES.md](OUTCOMES.md).',
            '- **The type of nerve disease.** Papers give more than one type for the same change, so a study that takes one type only would leave out some of the people who carry it: ' + '; '.join(f"{star(c)} ({', '.join(f'{n} {k}' for k, n in ks.most_common())})" for c, ks in split) + '.',
            f"- **Whether one cut-short copy of the gene is enough.** {word(len(ill)).capitalize()} people of one family are ill with {star(ill[0]['protein_change'])} in one of their two copies. The parents known to have another cut-short copy are well. [Who is ill, who is well, and what would settle it](ONE_COPY.md).",
            f'- **What the disease is called.** The papers describe these people under {len(called)} names, and people with the same change under up to {word(max(by_change))}. [All the names, and which search finds what](NAMES.md).',
            f"- **What ClinVar says.** Its records disagree for {' and '.join(star(V[i]['protein_short']) for i in dict.fromkeys(s['variant_id'] for s in sorted(here, key=lambda s: -int(s['people']))) if V[i]['clinvar_class'].startswith('Conflicting'))}. [CURATION.md](CURATION.md) has the evidence for every change that ClinVar leaves open.", '']
    named = sorted({w for c in data('cohorts') for w in re.sub(r' \(.*?\)', '', c['country']).split('; ') if not re.search(r'^\d|several|NR', w)})
    out += ['## Where groups have been tested', '',
            f'Groups of patients in which NEFL was tested, or was found, come from {len(named)} named countries: {", ".join(named)}. A few studies cover many countries without naming them. [COHORTS.md](COHORTS.md) has the numbers.', '',
            '## Papers that could add the most people', '',
            'These describe the most people with NEFL changes among the papers that could not be used here. The reason for each is in [LITERATURE.md](LITERATURE.md). If you wrote one of them, you can [give its facts yourself](../CONTRIBUTING.md).', '']
    size = lambda r: next((int(x) for x in re.findall(r'\d+', re.sub(r'(?:among|of|in) (?:the )?\d+', '', r['nefl_people']))), 0)   # not the number of people tested
    most = [r for r in N if size(r) >= 3 or re.search(r'famil', r['nefl_people'])]
    out += table(['Paper', 'People with an NEFL change', 'Changes named', 'Title'], [[f"[{short(r)}]({url(r['pmid'])})", r['nefl_people'], star(dash(r['nefl_changes'])), r['title'].replace('|', '/')] for r in sorted(most, key=lambda r: (-size(r), r['year']))])
    return out + ['', MADE]


PAGES = {'VARIANTS.md': variants, 'PHENOTYPES.md': phenotypes, 'CURATION.md': curation, 'COHORTS.md': cohorts, 'OUTCOMES.md': outcomes, 'MODELS.md': models, 'TREES.md': family_trees, 'LITERATURE.md': literature, 'GAPS.md': gaps}


def build(): return {name: '\n'.join(page()).rstrip('\n') + '\n' for name, page in PAGES.items()}


if __name__ == '__main__':
    for name, text in build().items():
        save('summaries/' + name, text.split('\n')); print(f'summaries/{name}: {text.count(chr(10))} lines')
