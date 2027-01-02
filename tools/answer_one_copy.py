"""Does one cut-short copy of NEFL cause CMT2E? ONE_COPY.md and its chart, by way of make_answers.py.

Some changes make a cell stop reading a copy of the gene too early: nonsense, frameshift and splice-site changes. This counts who is ill with one such copy, and who with two.

data/                               the people whom the papers here describe
tools/maps/cut_short.csv            people who have no row there: known only from the summary of a paper, from another paper, from a laboratory's entry in ClinVar, or parents whose result is not told
tools/maps/clinvar_cut_short.csv    what laboratories and research groups sent ClinVar on such changes, whether they say how many copies were changed, and which entries are probably no frameshift
tools/maps/gnomad_cut_short.csv     every such change in gnomAD, with the number of its copies and, where they do not count, why
tools/maps/genebass.csv             what a British study of 394,841 people found on them: every diagnosis of nerves, muscles, paralysis, deformed limbs or spine and hearing loss, what people told about these, tests of nerves and operations on them, and falls and grip
"""
import collections, functools, re, statistics
from answer_how_many import ASIA, EUROPE, estimate, places
from answering import ORANGE, holds, made
from common import GNOMAD, data, link, many, number, plain, read, short, star
from make_figures import AXIS, BLUE, GREY, Drawing, apart, interval
from make_summaries import PAGE, WARNING, change, listed, people_here, table, word

MADE, CUT = made('answer_one_copy.py'), ('nonsense', 'frameshift', 'splice site')
READ_ON = '1 January 2027'   # the day on which gnomAD, ClinVar and the British study were read for this page
LENGTH, PARTS, EXONS = 543, (('Head', 1, 92), ('Rod', 93, 396), ('Tail', 397, 543)), ((1, 1, 348), (2, 349, 390), (3, 391, 497), (4, 498, 543))
FINNS = 17, 63912      # copies of R367* in the Finnish group of gnomAD, and all copies of the gene that were read there
LOST = 2, 464297       # people in gnomAD who lack a whole copy of the gene, and the people who were looked at for that
WEIGHT = 25            # Genebass: how much one person with such a rare change counts for (the density of Beta(1, 25) at nothing)
SCANS = {'people': 16497, 'measures': 48, 'lower': 48, 'clear': 25, 'now': 100000}   # Genebass: people with a scan of the brain, its measures of how densely the nerve fibres are packed (ICVF), those that are lower with such a copy, and those with p under 0.05. now: the scans that UK Biobank had made by July 2025
WHOLE = {'results': 4524, 'rare': 2911, 'whole': 2835}   # Genebass: all results on such changes, those on yes or no with fewer than one person expected, and how many of these come out within 0.1 of a whole number of people
GENEBASS = '[Genebass](https://app.genebass.org/gene/ENSG00000277586)'
KARCZEWSKI = '[Karczewski 2022](https://doi.org/10.1016/j.xgen.2022.100168)'
UKB_SCANS = '[100,000 scans](https://www.ukbiobank.ac.uk/discoveries-and-impact/major-achievements/the-worlds-largest-imaging-project-reaches-milestone-of-100000-scans/)'
GNOMAD_LINK = '[gnomAD](https://gnomad.broadinstitute.org/gene/ENSG00000277586?dataset=gnomad_r4)'
CLINVAR = '[ClinVar](https://www.ncbi.nlm.nih.gov/clinvar/?term=NEFL%5Bgene%5D)'
ABE, LEUNG, ANDRIGO, FU, DUA = (f'[{name}]({url})' for name, url in (('Abe 2009', 'https://pubmed.ncbi.nlm.nih.gov/19158810/'), ('Leung 2006', 'https://pubmed.ncbi.nlm.nih.gov/16619203/'), ('Andrigo 2005', 'https://pubmed.ncbi.nlm.nih.gov/15654615/'), ('Fu 2018', 'https://pubmed.ncbi.nlm.nih.gov/29191368/'), ('Dua 2026', 'https://pmc.ncbi.nlm.nih.gov/articles/PMC12974165/')))
Group = collections.namedtuple('Group', 'change copies ill people families rows away')   # people with one change, in one or both copies, ill or well. rows: from data/. away: a row of cut_short.csv


# ---------------------------------------------------------------- who has one such copy, and who has two
@functools.cache
def cut():
    """The rows of variants.csv for changes that cut the protein short."""
    return [v for v in data('variants') if v['consequence'] in CUT]


@functools.cache
def groups():
    """Everyone whose number of changed copies is told: the people described here, then those known from elsewhere."""
    here, names = collections.defaultdict(list), {v['protein_short'] for v in cut()}
    for p in people_here():
        if p['protein_change'] in names and p['zygosity'] != 'NR': here[p['protein_change'], 'two' if p['zygosity'] == 'homozygous' else 'one', p['affected'] == 'yes'].append(p)
    out = [Group(*key, len(ps), len({p['family_key'] for p in ps}), ps, None) for key, ps in here.items()]
    out += [Group(r['protein_short'], r['copies_changed'], r['state'] == 'ill', number(r['people']), int(r['families']), [], r) for r in read('tools', 'maps', 'cut_short.csv')]
    return sorted(out, key=lambda g: (codon(g.change), g.change, g.away is not None))


@functools.cache
def codon(name): return int(re.match(r'[A-Z](\d+)', name)[1])
def some(copies, ill, away=None): return [g for g in groups() if g.copies == copies and g.ill == ill and away in (None, g.away is not None)]
def heads(gs): return int(sum(g.people or 0 for g in gs))
def seen(gs): return [p for g in gs for p in g.rows]
def brief(name): return re.sub(r'[A-Z]?fs\*\d+$', 'fs', name)   # T21fs for T21Afs*83, where there is little room


# ---------------------------------------------------------------- the general population
@functools.cache
def gnomad():
    """The changes of gnomAD that count, each with the number of its copies, its place along the protein and its name. Nobody has two of them, so a copy is a person."""
    out = []
    for r in read('tools', 'maps', 'gnomad_cut_short.csv'):
        n = int(r['copies_that_count'])
        if int(r['people_with_two']): raise SystemExit(f"gnomad_cut_short.csv: someone has {r['cdna']} in both copies, so a copy is no longer a person")
        at = re.match(r'c\.(\d+)', r['cdna'])[1]
        if n: out.append((n, min(LENGTH, (int(at) + 2) // 3), r))
    return out


def carriers(): return sum(n for n, *_ in gnomad())
def one_in(n, everyone): return everyone / n
def known_there(name):
    """How many people in gnomAD have a change that is in variants.csv, by its short name."""
    dna = {v['cdna_normalised'] for v in cut() if v['protein_short'] == name}; return sum(n for n, _, r in gnomad() if r['cdna'] in dna)



# ---------------------------------------------------------------- the British study
STUDY = {'people': 394841, 'changes': 37, 'carriers': 60, 'not_cut': 4}   # not_cut: copies in two people in whom two such changes stand on the same copy and cut nothing short (see gnomad_cut_short.csv)


def expected(r): return STUDY['carriers'] * int(r['people_with_it']) / STUDY['people']
def among(r):
    """How many of those with such a copy are in this group of people. The study does not give the number, but a p-value and the size of an effect. The effect is what the group has more than expected, times 25, divided by its spread,
    and p comes from the same two. Put together the spread drops out: more than expected = z * z / (25 * effect). In groups with fewer than one person expected this gives whole numbers, as it should."""
    z, effect = statistics.NormalDist().inv_cdf(float(r['p']) / 2), float(r['effect']); return expected(r) + (1 if effect > 0 else -1) * z * z / (WEIGHT * abs(effect))


@functools.cache
def british(): return [(r, among(r)) for r in read('tools', 'maps', 'genebass.csv') if r['people_without_it']]
@functools.cache
def measured(): return {r['code']: r for r in read('tools', 'maps', 'genebass.csv') if not r['people_without_it']}


# ---------------------------------------------------------------- what laboratories wrote
@functools.cache
def entries(): return read('tools', 'maps', 'clinvar_cut_short.csv')


def unsaid(): return [r for r in entries() if r['someone_ill'] == 'yes' and r['copies_changed'] == 'not told' and r['probably_no_frameshift'] == 'no']


# ---------------------------------------------------------------- the chart
def note(g, i=None):
    what = f"{g.change}, {'both copies' if g.copies == 'two' else 'one copy'}, {'ill' if g.ill else 'well'}"
    if g.rows: p = g.rows[i]; return f"{what}. {p['paper']}, {p['record_id']}"
    return f"{what}: {g.away['who']}. {told(g.away, False)}"


def told(r, linked=True):
    """Where someone without a row in data/ is known from."""
    names = {'19158810': ABE, '16619203': LEUNG, '15654615': ANDRIGO, '29191368': FU}
    if r['known_from'] == 'ClinVar' and r['source'].startswith('SCV'): words = f"[{r['source']}]({r['link']}) in ClinVar"
    elif r['source'] in names: words = names[r['source']] + {'abstract': ', from its summary', 'abstract and ClinVar': ', from its summary and ClinVar', 'another paper': ', as told by Yum 2009', 'ClinVar': ', as told in ClinVar'}[r['known_from']]
    else: words = link(r['source'], papers()[r['source']])
    return words if linked else re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', words)


@functools.cache
def papers(): return {s['source_id']: short(s) for s in data('sources')}


def on_its_page(name, ps):
    """For the page of one change that cuts the protein short: who has one changed copy, who is known from elsewhere, and the way to the answer. In pieces, each a text and an address or nothing. ps: the people here with it."""
    kind = {v['protein_short'] if v['protein_short'] != 'NR' else v['cdna_normalised']: v['consequence'] for v in cut()}.get(name)
    if kind is None: return []
    away, one, silent = [r for r in read('tools', 'maps', 'cut_short.csv') if r['protein_short'] == name], [p for p in ps if p['zygosity'] == 'heterozygous' and p['affected'] == 'yes'], [p for p in ps if p['zygosity'] == 'NR']
    if one and (one != ps or len({p['family_key'] for p in ps}) != 1) or silent and len(ps) != 1: raise SystemExit(f'on_its_page(): the sentences do not fit the people with {name}')
    words = ([f'All {len(ps)} people here have one changed copy of the gene, and all are ill. They are one family, too small to prove that this change is the cause.'] if one else []) + ['The paper does not say whether one copy of the gene is changed or both.'] * bool(silent)
    if away: words.append('Known from elsewhere: ' + '; '.join(f"{r['who']}, {r['state']} with {'both copies' if r['copies_changed'] == 'two' else 'one copy'} changed ({told(r)})" for r in away) + '.')
    words.append(f"This change {'probably cuts' if kind == 'splice site' else 'cuts'} the protein short, and then it matters whether one copy of the gene is changed or both: [does one cut-short copy cause CMT2E?]({PAGE}#/one-copy)")
    bits = re.split(r'\[([^\]]*)\]\(([^)]*)\)', ' '.join(words)); return [[text, ''] for text in bits[:1]] + [x for i in range(1, len(bits), 3) for x in ([bits[i], bits[i + 1]], [bits[i + 2], '']) if x[0]]


def one_copy_chart(page=False, narrow=False):
    """A column for each change, in order along the protein, and a dot for each person. Below the protein a bar for each place at which people in the general population have such a change."""
    lanes = [('Both copies cut short', f"{heads(some('two', True))} people, all ill", some('two', True)), ('One copy cut short, and ill', f"{heads(some('one', True))} people", some('one', True)),
             ('One copy cut short, and well', f"{heads(some('one', False))} parents, and a family\nwhose number is not told", some('one', False))]
    names = sorted({g.change for g in groups()}, key=lambda c: (codon(c), c)); W, left, right = (360, 0, 0) if narrow else (1000, 232, 0); step, gap, r = (26, 13, 5) if narrow else (56, 14, 5.5)
    place = lambda residue: left + (residue - .5) / LENGTH * (W - left - right); edge = 12 if narrow else 24; xs = apart([place(codon(c)) for c in names], step)
    if xs[-1] > W - edge: xs = [W - edge - (len(xs) - 1 - i) * step if x > W - edge - (len(xs) - 1 - i) * step else x for i, x in enumerate(xs)]
    if xs[0] < left + edge: xs = [max(x, left + edge + i * step) for i, x in enumerate(xs)]
    at, known = dict(zip(names, xs)), {v['protein_short'] for v in cut()}; top = (20 if page else 46) + (45 if narrow else 24); tall = [max(collections.Counter({g.change: 0 for g in gs} | {c: sum(int(g.people or 1) for g in gs if g.change == c) for c in {g.change for g in gs}}).values()) * gap + 18 for *_, gs in lanes]
    more = 24 if narrow else 0; end = top + sum(tall) + more * len(lanes); foot = end + (58 if narrow else 24); band = foot + 26; most = max(n for n, *_ in gnomad()); long = 2.6; below = band + 22 + 4 + most * long
    d = Drawing(W, below + (74 if narrow else 14), 'Who is ill with one cut-short copy of NEFL, and who with two?',
                f"Each dot is a person with a copy of the gene that is cut short. Both copies: {heads(some('two', True))} people, all ill. One copy: {heads(some('one', True))} ill and {heads(some('one', False))} well. In the general population {carriers()} of {GNOMAD:,} people have one.", page)
    x, y = 6, top - (45 if narrow else 24); ring = lambda colour: {'style': f'stroke:{colour};stroke-width:2'}
    for fill, words in ((ORANGE, 'ill'), (BLUE, 'well')): d.dot(x, y - 4.5, r, fill); d.text(x + 11, y, words); x += 44 if fill == ORANGE else 58
    d.dot(x, y - 4.5, r - .8, '#fff', **ring(GREY)); d.text(x + 11, y, 'a ring: known only from a few words,' if narrow else 'a ring: known only from a few words, such as a laboratory\u2019s entry')
    if narrow: d.text(x + 11, y + 17, 'such as a laboratory\u2019s entry')
    y = top
    for c in names: d.line(at[c], top + more, at[c], end, 'rule')
    for (head, count, gs), high in zip(lanes, tall):
        if y > top: d.line(0, y, W, y, 'rule')
        if narrow: d.add('rect', x=0, y=y + 2, width=W, height=20, fill='#fff'); d.add('text', text=head, x=0, y=y + 17, class_='ink', style='font-weight:650'); d.text(W, y + 17, count.split(',')[0] + (', all ill' if 'all ill' in count else ' or more' if 'family' in count else ''), anchor='end'); y += more
        else:
            d.text(0, y + 22, head, 'ink', style='font-weight:650')
            for i, line in enumerate(count.split('\n')): d.text(0, y + 40 + 17 * i, line)
        level = collections.Counter()
        for g in gs:
            for i in range(int(g.people or 1)):
                colour = ORANGE if g.ill else BLUE; where = at[g.change], y + high - 12 - gap * level[g.change]; level[g.change] += 1; go = 'person/' + g.rows[i]['record_id'] if g.rows else 'change/' + g.change if g.change in known else None
                d.dot(*where, r if g.rows else r - .8, colour if g.rows else '#fff', note=note(g, i), go=go, **({} if g.rows else ring(colour)))
                if g.people is None: d.text(where[0] + (-9 if narrow else 9), where[1] + 4.5, '?', 'ink', 'end' if narrow else 'start')
        y += high
    for c in names:
        go = 'change/' + c if c in known else None
        if narrow: d.add('text', text=brief(c), x=at[c], y=end + 5, transform=f'rotate(-90 {at[c]:.1f} {end + 5:.1f})', text_anchor='end', dy=4, class_='ink', go=go)
        else: d.text(at[c], end + 17, brief(c), 'ink', 'middle', go=go)
        d.add('path', d=f'M{at[c]:.1f} {foot - (2 if narrow else 0):.1f}V{foot + 4:.1f}L{place(codon(c)):.1f} {band - 5:.1f}V{band:.1f}', fill='none', stroke=AXIS, stroke_width=1)
    for name, a, b in PARTS:
        d.add('rect', x=place(a - .5) + 1, y=band, width=place(b + .5) - place(a - .5) - 2, height=22, fill='#c6d0d9' if name == 'Rod' else '#dfe5ea'); d.text((place(a) + place(b)) / 2, band + 15.5, name if narrow else f'{name} ({a} to {b})', 'ink', 'middle')
    spots = collections.defaultdict(list)
    for n, c, row in gnomad(): spots[c].append((n, row))
    for c, rows in spots.items():
        n = sum(k for k, _ in rows); tip = ', '.join(f"{row['protein'] if row['protein'] != 'NR' else row['cdna']}: {many(k, 'person', 'people')}" for k, row in rows)
        d.add('rect', x=place(c) - 1.1, y=band + 24, width=2.2, height=n * long, fill=GREY, note=f'General population. {tip}')
    big = place(codon('R367*')); d.text(big - 8, band + 24 + most * long - 2, f'R367*: {most}, {FINNS[0]} of them Finnish' if narrow else f'{most} people with R367*, {FINNS[0]} of them Finnish', None, 'end')
    about = ['One copy, health not told', f'{carriers()} of {GNOMAD:,} people', 'in the general population']
    if narrow: d.text(0, below + 26, about[0], 'ink', style='font-weight:650'); d.text(0, below + 44, ' '.join(about[1:])); d.text(0, below + 62, 'A longer bar is more people with a change at that place.')
    else:
        d.text(0, band + 15.5, 'The protein, 543 building blocks'); d.text(0, band + 46, about[0], 'ink', style='font-weight:650')
        for i, line in enumerate(about[1:]): d.text(0, band + 64 + 17 * i, line)
    return d.svg()



# ---------------------------------------------------------------- the page
def span(values): low, high = min(values), max(values); return plain(low) if low == high else f'{plain(low)} to {plain(high)}'


def speeds(ps):
    """The motor speeds in the median and the ulnar nerve of these people, whichever was measured."""
    return [float(p[k]) for p in ps for k in ('median_motor_velocity_m_s', 'ulnar_motor_velocity_m_s') if number(p[k]) is not None]


def began(g):
    """When it began, for the table: the ages that the papers give, or the words."""
    if g.away: return g.away['when_it_began'] if g.away['when_it_began'] != 'NR' else 'not told'
    ages = [float(p['onset_min_years']) for p in g.rows if p['onset_known_as'] == 'one age']; words = [p for p in g.rows if p['onset_known_as'] == 'word']; silent = len(g.rows) - len(ages) - len(words)
    if [p for p in g.rows if p['onset_known_as'] == 'range'] or {p['onset_group'] for p in words} - {'under 2'}: raise SystemExit(f'answer_one_copy.py: began() has no words for when it began in people with {g.change}')
    return '; '.join(([span(ages)] if ages else []) + (['under 2'] if words else []) + ([f'not told for {silent}'] if silent and (ages or words) else ['not told'] if silent else []))


def early():
    """Of those with both copies cut short, how many papers say when it began, and whether it was before the age of ten in all of them."""
    own = [p for p in seen(some('two', True)) if p['onset_known_as'] != 'NR']; away = [g for g in some('two', True, True) if g.away['when_it_began'] != 'NR']
    fits = all(p['onset_group'] in ('under 2', '2 to 9') for p in own) and {g.away['when_it_began'] for g in away} == {'before 10 in one', 'in the first ten years'}; return len(own) + len(away), fits


CALLED = {'Charcot-Marie-Tooth disease type 4': 'CMT type 4', 'Charcot-Marie-Tooth disease type 2B5': 'CMT type 2B5', 'Charcot-Marie-Tooth disease, demyelinating, type 1F': 'CMT type 1F', 'Charcot-Marie-Tooth disease': 'only CMT'}
SAME_PART = EXONS[2]   # the part of the gene with R421*
JOINT = 1489           # the last letter of exon 3: the last joint between two exons comes after it
SPEED = {'normal': (49, 'PMC5053678'), 'line': (38, 'PMC10381926')}   # meters per second in the median nerve, and the paper here that says so


def there(part): return [(k, r) for k, c, r in gnomad() if part[1] <= c <= part[2]]
def can_be_ill(people): return max(estimate(w)[2] for w in (EUROPE, ASIA)) * GNOMAD / 1e6 / people   # the largest part of so many people in gnomAD who can have CMT2E
def p_(r): return f"{float(r['p']):.{2 if float(r['p']) >= .1 else 3}f}"
def related():
    """Of the families described here with both copies cut short: in how many the parents are related, and in how many the paper says anything on it."""
    kin = {p['record_id']: p['consanguinity'] for p in data('individuals')}; said = collections.defaultdict(list)
    for p in seen(some('two', True)): said[p['family_key']].append(kin[p['record_id']].lower())
    yes = [f for f, ws in said.items() if any(w.startswith('yes') or 'consanguineous' in w or 'first-cousin' in w for w in ws)]; return len(yes), len(said)


@functools.cache
def under_cmt2e():
    """Of the people described here with both copies cut short: how many are in a paper that a search for CMT2E finds, in PubMed and in Europe PMC."""
    from answer_names import searches
    return [sum(p['source_id'] in searches()[where, 'CMT2E'].found for p in seen(some('two', True))) for where in ('PubMed', 'Europe PMC')]


KINDS = {'neuropathy': 'A neuropathy', 'other nerves': 'Other trouble of nerves', 'motor nerve cells and coordination': 'Motor nerve cells and coordination', 'muscles': 'Muscles', 'paralysis': 'Paralysis', 'deformed limbs or spine': 'Deformed limbs or spine', 'hearing': 'Hearing loss', 'tests of nerves': 'Tests of nerves', 'operations on nerves': 'Operations on nerves'}


def british_table():
    """A line for each kind of trouble: how many groups, how many people with such a copy one would expect in them by chance, and the groups that have any."""
    out = []
    for kind, words in KINDS.items():
        rows = [(r, k) for r, k in british() if r['kind'] == kind]; some_ = sorted(((r, k) for r, k in rows if k > .5), key=lambda x: -x[1]); parts = []
        for r, k in some_:
            how = 'at least one' if k < 1.5 else 'two or three' if .3 < k % 1 < .7 else f'about {word(round(k))}'
            p = f'p = {p_(r)}' if float(r['p']) < .05 else ''; parts.append(f"{how}: " + (re.sub(r'\)$', f', {p})', r['name']) if p and r['name'].endswith(')') else r['name'] + (f' ({p})' if p else '')))
        e = sum(expected(r) for r, _ in rows); out.append([words, len(rows), f'{e:.1f}', '; '.join(parts) or 'nobody'])
    return out


def bear_out():
    """Stop the build when the data no longer bear out the words of the page."""
    both, ill, well = some('two', True), some('one', True), some('one', False); kin = {p['record_id']: p['relationship'] for p in data('individuals')}; walks = {p['record_id']: p['ambulation'] for p in data('individuals')}; rows = british(); r421 = seen([g for g in ill if g.change == 'R421*'])
    same = {g.change for g in both if SAME_PART[1] <= codon(g.change) <= SAME_PART[2]}; fell, grip = measured()['2296'], measured()['hand_grip_strength_custom']; of = lambda kind: [k for r, k in rows if r['kind'] == kind]; lone = [(int(r['people_with_it']), float(r['p'])) for r, k in rows if .9 < k < 1.1]
    if {r['kind'] for r, _ in rows} != set(KINDS): raise SystemExit('answer_one_copy.py: genebass.csv has a kind of trouble that KINDS does not name')
    holds('ONE_COPY.md', {
        'nobody with both copies cut short is well': not some('two', False),
        'it began before the age of ten in everyone whose age is told': early()[1],
        'about one person in 6,700 has such a copy': 6500 < one_in(carriers(), GNOMAD) < 6900 and 6300 < STUDY['people'] / STUDY['carriers'] < 7100,
        'probably no more than about two in a hundred of them have CMT2E': .015 < can_be_ill(carriers()) < .025,
        'everyone who is well with one such copy is a parent, or belongs to the family whose number is not told': all(kin[p['record_id']].startswith(('parent', 'mother', 'father')) for p in seen(well)) and [g.change for g in well if g.people is None] == ['E525fs'],
        'six people are ill with one such copy, four of them in one family': heads(ill) == 6 and [(g.change, g.people, g.families) for g in ill if g.people > 1] == [('R421*', 4, 1)],
        'the other two are a man of 71 and an entry of a laboratory': sorted(g.change for g in ill if g.away) == ['T21Afs*83', 'Y6*'],
        'the nerves of the arm are slow in all of them who were tested': max(speeds(seen(both)) + [float(g.away['arm_speed_m_s']) for g in both if g.away and number(g.away['arm_speed_m_s']) is not None]) < SPEED['line'][0],
        'the papers call it CMT type 4, CMT type 2B5, CMT type 1F or only CMT, and never CMT2E': {p['disease'] for p in seen(both)} == set(CALLED),
        'a search of PubMed for CMT2E finds none of them, and one of Europe PMC some': under_cmt2e()[0] == 0 < under_cmt2e()[1] < len(seen(both)),
        'the four with R421* were weak from birth, and came to depend on a wheelchair: the sons between early childhood and high school, the mother in her mid-50s':
            {p['onset_min_years'] for p in r421} == {'0'} and sorted((kin[p['record_id']], re.search(r'from (mid-50s|early childhood|high school|early adolescence)', walks[p['record_id']])[1]) for p in r421) == [('mother', 'mid-50s'), ('son', 'early adolescence'), ('son', 'early childhood'), ('son', 'high school')],
        'everyone who is well has a copy that is cut before R421*, or close to the very end': all(codon(g.change) < SAME_PART[1] or codon(g.change) > 520 for g in well),
        'two people have both copies cut short in the same part of the gene as R421*': same == {'R399*', 'E453*'} and heads([g for g in both if g.change in same]) == 2,
        'Y6* and Y18* both stop within the first 102 letters': codon('Y18*') * 3 <= 102 and {'Y6*', 'Y18*'} <= {g.change for g in groups()},
        'the parents of those with E210* are well, and nobody in that family is ill with one such copy': heads([g for g in well if g.change == 'E210*']) == 2 and not [g for g in ill if g.change == 'E210*'],
        'in the British study nobody with such a copy has a neuropathy, a hearing loss or a test of the nerves': all(abs(k) < .1 for kind in ('neuropathy', 'hearing', 'tests of nerves') for k in of(kind)),
        'about seven have trouble of a single nerve in the arm, where three would be expected': all(6.5 < k < 7.5 and 2.5 < expected(r) < 3.5 for r, k in rows if r['code'] == '131074'),
        'in a group of fewer than about 600 people one person is enough for a p-value under 0.05': all((p < .05) == (n < 600) for n, p in lone) and len(lone) > 4,
        'they fell more often, and their grip is not clearly weaker': float(fell['effect']) > 0 and float(fell['p']) < .05 < float(grip['p']),
        'two laboratories list R421* in someone who is ill and do not say how many copies were changed': sum(r['protein_short'] == 'R421*' for r in unsaid()) == 2,
        'an entry that gives one allele can be about someone with two such copies': {r['copies_changed'] for r in entries() if r['alleles_told'] == '1'} == {'two', 'not told'},
        'the only people here who are ill and whose number of copies is not told has L254Ffs*34': [p['protein_change'] for p in people_here() if p['consequence'] in CUT and p['zygosity'] == 'NR'] == ['L254Ffs*34']})


def one_copy_page():
    bear_out(); both, ill, well = some('two', True), some('one', True), some('one', False); n, paper = len(entries()), lambda i: link(i, papers()[i]); told_age, _ = early(); rows = british(); by = {r['code']: (r, k) for r, k in rows}; out_of_reach = {r['id']: r for r in read('screening', 'not-included.csv')}
    fast = speeds(seen(both)) + [float(g.away['arm_speed_m_s']) for g in both if g.away and number(g.away['arm_speed_m_s']) is not None]; names = collections.Counter(CALLED[p['disease']] for p in seen(both)); fell, grip = measured()['2296'], measured()['hand_grip_strength_custom']; neuropathy = [int(r['people_with_it']) for r, _ in rows if r['kind'] == 'neuropathy']
    finns = FINNS[1] / FINNS[0] / 2; finland = places()['Finland'][1] / finns; miss = 100 * (1 - .025 ** (1 / STUDY['carriers'])); chance = 1 / (carriers() / 2 / GNOMAD) ** 2; results = read('tools', 'maps', 'genebass.csv'); low = sum(float(r['p']) < .05 for r in results); all_expected, all_found = sum(expected(r) for r, _ in rows), sum(k for _, k in rows)
    away_both, away_ill = heads(some('two', True, True)), heads(some('one', True, True)); repeats = sum(p['possible_repeat'] == 'yes' for p in seen(both)); said = [r for r in entries() if r['copies_changed'] != 'not told']; doubt = [r for r in entries() if r['probably_no_frameshift'] == 'yes']; pubmed, europe = under_cmt2e()
    yum, sainio, agrawal, molaei = (paper(i) for i in ('PMC4439312', 'PMC5991776', 'PMC4227917', 'PMC12663307')); near = sum(k for k, _ in there(SAME_PART)); kin, families = related(); y6 = next(told(g.away) for g in ill if g.change == 'Y6*'); away = lambda i: link(i, short(out_of_reach[i])); in_data = {v['protein_short'] for v in cut()}
    variation = lambda r: f"https://www.ncbi.nlm.nih.gov/clinvar/variation/{int(r['record'][3:])}/"
    out = ['# Does one cut-short copy of NEFL cause CMT2E?', '',
           f"Mostly not, as far as can be told. Everyone has two copies of the NEFL gene, and some changes (nonsense, frameshift and splice-site changes) cut a copy short, so that it gives a shortened protein or none. All {heads(both)} people on record with both copies cut short are ill, and it began before the age of ten in everyone whose age is told. About one person in {round(one_in(carriers(), GNOMAD), -2):,.0f} has only one such copy, and probably no more than about {word(round(100 * can_be_ill(carriers())))} in a hundred of them have CMT2E that doctors recognize. The {word(heads(well))} parents whose health is told are well. But {word(heads(ill))} people with only one such copy are ill, four of them in one family, and nobody knows yet why.", '',
           WARNING, '', '![Who is ill with one cut-short copy of NEFL, and who with two?](figures/one-copy.svg)', '',
           '## What it means for a study', '',
           f'- **One such copy is seldom enough to explain CMT2E.** Someone with a neuropathy and one such copy may have a second change that was missed, such as a lost piece of the other copy, or another cause altogether. Testing the relatives helps to tell. In a study from Iran, {word(17)} people had one harmful change in a gene where it takes two (other genes than NEFL), and one of them had indeed lost a piece of the other copy ({molaei}). R421\\* is the open case: one family speaks for it, so it should neither be dismissed nor taken as proven.',
           f"- **Write down how many copies were changed.** In {CLINVAR}, where laboratories share what they find, “pathogenic” does not say how many copies it takes. It has {n} entries on {len({r['record'] for r in entries()})} changes listed as cutting NEFL short, and only {word(len(said))} of them say how many copies the person had. In {len(unsaid())} entries someone is ill and the number is missing. Those {len(unsaid())} answers would show whether more people fall ill with one such copy. [The entries](#entries-that-could-settle-it).",
           f"- **People with both copies cut short are a group of their own.** They have no normal copy, it begins early, and the nerves of the arm carry signals at {min(fast):.0f} to {max(fast):.0f} meters per second. The normal speed there is {SPEED['normal'][0]} or more ({paper(SPEED['normal'][1])}), and {SPEED['line'][0]} divides CMT type 1, with the slower nerves, from type 2 ({paper(SPEED['line'][1])}). By the closest standard name, the papers call it {listed([f'{name} in {word(k)}' for name, k in names.most_common()])} of the {len(seen(both))} described here, and never CMT2E. In PubMed a search for that name finds none of them. In Europe PMC, which also searches inside the papers, it finds {word(europe)}. A study that mixes them with the others mixes two ways of falling ill.",
           f"- **Their parents can answer an open question.** Nobody knows whether one such copy brings a mild nerve disease late in life. One team wrote in 2009 that it will be important to find out “whether the heterozygous parents of our children develop an axonal neuropathy as they age” ({yum}). No paper here reports on it, and none says how old the healthy parents were. More people with one such copy should be easiest to find in Finland, where about one person in {round(finns, -2):,.0f} has R367\\*. That is about {round(finland, -3):,.0f} people.",
           f'- **It says something about everyone else with CMT2E.** Most of them have one copy that gives an altered protein of full length. If they were ill only because a good copy is missing (haploinsufficiency), people with one cut-short copy would be just as ill. So it is most likely the altered protein itself that does the harm. Work on turning off only the changed copy builds on this ({DUA}).', '',
           '## Does it matter where the copy stops?', '',
           f'It may, but nobody has shown it. One laboratory goes by it. It counts a cut near the end of the protein as harmful even in one copy. Where the cell destroys the message of a cut copy (nonsense-mediated decay), it counts the change as harmful only in both copies ({y6}).', '',
           f"- **What speaks for it.** Everyone who is well has a copy that stops before R421\\*, or close to the very end (E525fs, {ANDRIGO}). A cell usually destroys the message of a copy that stops too early, and it does so with R367\\* ({sainio}). In a muscle of the family with R421\\* it did not ({agrawal}). So a shortened protein may be made there and disturb the normal one. That team suspects it. It looked for the protein, but a muscle holds too little of it to tell.",
           f"- **What speaks against it.** The man with T21Afs\\*83 is ill, although his copy stops early. And a shortened protein can be there without harm: in a boy with E210\\* in both copies it was seen in the nerve fibres, and both his parents, with one such copy each, are well ({yum}). By the usual rule the message of R421\\* should be destroyed as well: its stop lies {JOINT - 3 * codon('R421*')} letters before the last joint between two exons, and 50 to 55 is the usual limit. In the general population {near} people have a cut in the same part of the gene, and probably no more than about {word(round(100 * can_be_ill(near)))} in a hundred of them have CMT2E. The laboratory thinks that the message of Y6\\* may escape too, because it stops so near the start. But Y18\\* lies in the same stretch, and two parents with one such copy are well.",
           f"- **What would show it.** Two people have both copies cut short in the same part of the gene as R421\\*, by R399\\* and by E453\\*. Each of their parents should have one such copy, and whether they are well is not told. ClinVar also has two more entries on R421\\* in someone who is ill, and they do not say how many copies were changed. One of them names two studies behind a subscription that may tell more: {away('31069529')}, on 1,012 people in India, and {away('32376792')}, on 2,517 people in Canada.", '',
           '## How sure can we be?', '',
           '**It is fairly sure that one such copy seldom leads to CMT2E as doctors know it. Whether it leads to a mild nerve disease late in life is not known.**', '',
           f"- **Nobody examined the people in the general population.** {GNOMAD_LINK} holds the genes of {GNOMAD:,} people, and {carriers()} of them have one such copy. All that is known is that CMT2E is far rarer: [about one person in a million](HOW_MANY.md) is thought to have it, and hardly more than {word(round(max(estimate(w)[2] for w in (EUROPE, ASIA))))}. Even if every one of them had such a copy, that would be {word(round(100 * can_be_ill(carriers())))} in a hundred of those who do. CMT2E that nobody recognized is not in that number. And it is about people in general, not about someone who already has a neuropathy.",
           f"- **One study could look, and saw no neuropathy.** Of {STUDY['people']:,} volunteers in the United Kingdom about {STUDY['carriers']} have such a copy. None of them is in any of the {word(len(neuropathy))} groups with a neuropathy, which hold {min(neuropathy):,} to {max(neuropathy):,} people each. But with so few people, what happens to fewer than about {word(round(miss))} in a hundred could be missed. They were 40 to 69 years old when they joined, and a mild neuropathy often gets no entry. In all {len(rows)} groups with trouble of nerves, muscles, limbs or hearing together, such a copy turns up about {round(all_found)} times, where {round(all_expected)} would be expected by chance. [All groups](#the-british-study). These volunteers are in gnomAD as well, so this is no second count.",
           f"- **The same study holds hints of something milder.** About {word(round(by['131074'][1]))} of the {STUDY['carriers']} had trouble of a single nerve in the arm, such as carpal tunnel syndrome, where {word(round(expected(by['131074'][0])))} would be expected (p = {p_(by['131074'][0])}). They told of more falls than others (p = {p_(fell)}). In scans of the brain all {SCANS['lower']} measures of how densely the nerve fibres are packed are lower. But by chance only about {word(round(SCANS['people'] * STUDY['carriers'] / STUDY['people'] + .5))} of those who were scanned would have such a copy. All this can be chance, and it is worth checking. UK Biobank has {UKB_SCANS} by now, {word(round(SCANS['now'] / SCANS['people']))} times as many as this study used.",
           f"- **Six people do not fit.** Four are a mother and her three sons with R421\\*, weak from birth, with signs of both muscle and nerve disease. All came to depend on a wheelchair, the sons between early childhood and high school, the mother in her mid-50s ({agrawal}). The family is too small to prove that this change is the cause: its linkage score is 0.59, and 3 is the usual bar. The fifth is a man of 71 whose neuropathy began late ({LEUNG}, as told by {yum}). The sixth is the laboratory's entry on Y6\\*, which gives no signs and no age. Another laboratory found the same change in both copies of someone who is ill.",
           f"- **Only people who were ill were tested for two such copies.** So this cannot show that everyone who has them falls ill. In gnomAD nobody has two, and by chance only about one person in {round(chance / 1e6, -1):.0f} million would. In {word(kin)} of the {word(families)} families described here the parents are related.",
           f"- **Some of it rests on few words.** {word(away_both).capitalize()} of the {heads(both)} people with both copies and {word(away_ill)} of the {word(heads(ill))} who are ill with one are known only from the summary of a paper, from another paper or from a laboratory's entry.{' One of the others may be described twice.' if repeats == 1 else ''}",
           f"- **The idea is not new.** {ABE} and {yum} wrote that such changes do harm when both copies have them. ClinGen, which rates whether losing one copy of a gene causes disease, last looked at NEFL in September 2018 and had no evidence. What is new here is the count of both sides, and the question was chosen after the data had been read.", '',
           '## The numbers', '', '### Both copies cut short', '', f"{heads(both)} people in {sum(g.families for g in both)} families. It began before the age of ten in all {told_age} whose age is told.", '']
    line = lambda g: [f'[{star(g.change)}]({PAGE}#/change/{g.change})' if g.change in in_data else g.change, next(name for name, a, b in PARTS if a <= codon(g.change) <= b).lower()]
    from_ = lambda g: told(g.away) if g.away else ', '.join(dict.fromkeys(paper(p['source_id']) for p in g.rows)); fast_ = lambda g: (span(speeds(g.rows)) if speeds(g.rows) else '—') if g.rows else g.away['arm_speed_m_s'] if g.away['arm_speed_m_s'] != 'NR' else '—'
    out += table(['Change', 'Part of the protein', 'People', 'Families', 'Age when it began', 'Nerve speed in the arm, m/s', 'Known from'], [line(g) + [int(g.people), g.families, began(g), fast_(g), from_(g)] for g in both], ('People', 'Families'))
    say = {('R421*', True): 'weak from birth; came to depend on a wheelchair', ('T21Afs*83', True): 'a man of 71, began late', ('Y6*', True): 'no signs or age given', ('E525fs', False): 'members of one family, number not told'}
    health = lambda g: say.get((g.change, g.ill)) or ('both parents, examined, with normal nerve tests' if g.rows else 'both parents, not tested as far as is told')
    out += ['', 'The speeds are from one visit for each person, the one with the most results.', '', '### One copy cut short', '', 'Everyone whose health is told. A parent of someone with two such copies must have one, even where nobody says that it was tested.', '']
    out += table(['Change', 'Part of the protein', 'People', 'Health', 'What is told', 'Known from'], [line(g) + [int(g.people) if g.people else '?', 'ill' if g.ill else 'well', health(g), from_(g)] for g in ill + well], ('People',))
    shared = [(c, known_there(c)) for c in dict.fromkeys(g.change for g in both + ill)]; short_ = lambda x: f'{round(x, -2):,.0f}'; cuts = read('tools', 'maps', 'gnomad_cut_short.csv'); failed, gone = ([r for r in cuts if r['why_not_counted'].startswith(w)] for w in ('does not pass', 'gnomAD confirms')); pair = next(r for r in cuts if r['cdna'] == 'c.1440del')
    out += ['', '### In the general population', '', f"{GNOMAD_LINK}, version 4.1.2, read on {READ_ON}: {len(gnomad())} changes that cut NEFL short, in one copy each in {carriers()} of {GNOMAD:,} people. They are spread over the whole gene.", '']
    out += table(['Part of the gene', 'Building blocks', 'Changes', 'People', 'One person in'], [[f'exon {part[0]}', f'{part[1]} to {part[2]}', len(there(part)), sum(k for k, _ in there(part)), short_(one_in(sum(k for k, _ in there(part)), GNOMAD))] for part in EXONS], ('Changes', 'People', 'One person in'))
    out += ['', f"- Of the changes that people who are ill have, these are there too: {listed([f'{star(c)} ({k})' for c, k in sorted(shared, key=lambda x: -x[1]) if k])}. {listed([star(c) for c, k in shared if not k])} are not.",
            f'- R367\\* is the most common. {FINNS[0]} of the {known_there("R367*")} people with it are Finnish, among {FINNS[1] // 2:,} Finns.',
            f"- **gnomAD counts some that are not cut short.** It counts each change by itself. But {word(int(pair['exomes_alleles']) + int(pair['genomes_alleles']))} people have both c.1437_1438insA and c.1440del, on the same copy of the gene, as gnomAD's own reads show. One adds a letter and the other takes one away, so together they only swap one building block (E480R), and they are not counted here.",
            f'- Losing a whole copy of the gene is rarer still. gnomAD looked for that in {LOST[1]:,} people and found {word(LOST[0])}. In one of them the lost piece holds NEFL and hardly more, in the other it is thousands of times as long.', '',
            '### The British study', '', f"{STUDY['people']:,} volunteers of UK Biobank, as worked out by {GENEBASS} ({KARCZEWSKI}). {STUDY['changes']} changes that cut NEFL short were found in about {STUDY['carriers']} people, one copy each. Looked at here: every diagnosis it has of nerves, muscles, paralysis, deformed limbs or spine and hearing loss, what the people themselves told about these, tests of nerves and operations on them, and also falls and grip strength. That makes {len(results)} results.", '']
    out += table(['What was looked at', 'Groups', 'With a cut-short copy, expected by chance', 'With a cut-short copy, found'], british_table() + [['Falls', 'everyone', '', f"more falls than others (p = {p_(fell)})"], ['Grip strength', 'everyone', '', f"not clearly weaker (p = {p_(grip)})"]], ('Groups', 'With a cut-short copy, expected by chance'))
    out += ['', f"- {word(low).capitalize()} of the {len(results)} results have a p-value under 0.05. By chance alone it would be about {word(round(len(results) / 20))}. In a group of fewer than about 600 people one person with such a copy is enough for that.", f"- In all the study has {WHOLE['results']:,} results on such changes, and none is strong enough to count once their number is allowed for. Among the strongest are measures of the white matter of the brain, from {SCANS['people']:,} people. All {SCANS['lower']} measures of how densely its fibres are packed are lower, {SCANS['clear']} of them with a p-value under 0.05. They go up and down together, so they are not {SCANS['measures']} separate signs.", '',
            '### Entries that could settle it', '', f'{len(unsaid())} entries in ClinVar on someone who is ill and has such a change. None of them says in words whether one copy was changed or both.', '']
    out += table(['Change', 'DNA change', 'Sent by', 'Class', 'Entry'], [[star(r['protein_short']) if r['protein_short'] != 'NR' else 'splice site', r['cdna'], r['sent_by'], r['class'].lower(), f"[{r['entry']}]({variation(r)})"] for r in unsaid()])
    counted = [r for r in unsaid() if r['alleles_told'] != 'NR']; with_two = [r for r in entries() if r['alleles_told'] == '1' and r['copies_changed'] == 'two']; london = [r for r in unsaid() if 'London Health Sciences' in r['sent_by']]
    out += ['', f"- {word(len(counted)).capitalize()} of them give a number of alleles ({listed([star(r['protein_short']) + ' ' + r['alleles_told'] for r in counted])}). That is no answer: the entries on {listed([star(r['protein_short']) for r in with_two])} say 1 as well, and there both copies were changed.",
            f"- Some are probably about people who are counted above, or in a study that could not be read. The entry on W279\\* comes from the laboratory of {molaei}, and that person has two such copies. The one on L254Ffs\\*34 fits {paper('PMC11043192')}. {word(len(london)).capitalize()} come from the center of {away('32376792')}.",
            f"- The one on Y412\\* may be a reading error. None of the {next(r for r in cuts if r['cdna'] == 'c.1236C>A')['copies_that_failed']} copies of it in gnomAD passes the checks there.",
            f"- {word(len(doubt)).capitalize()} more entries of this kind are left out, on c.1413del and c.1414del. They are probably no frameshifts at all, because [the older reference genome has one letter too many there](CURATION.md#codon-472-in-the-older-reference-genome).", '', '### Where the numbers come from', '',
            f"- **Who counts.** Everyone with a nonsense, frameshift or splice-site change whose number of changed copies is told, each person once. Left out, because the papers do not tell it: someone with hearing loss and L254Ffs\\*34 ({paper('PMC11043192')}), E330\\* in one person ({away('35562614')}), K259Rfs\\*29 ({paper('PMC11754811')}), and E186\\* and R421\\* in the list of a laboratory ({paper('PMC4303222')}). The person with E330\\* is counted there among those with CMT type 1, for which one copy is enough, so this may be a seventh who is ill with one. The people who have no row in the data are in [`tools/maps/cut_short.csv`](../tools/maps/cut_short.csv), with the words that tell of them.",
            f'- **gnomAD.** All {len(cuts)} such changes are in [`tools/maps/gnomad_cut_short.csv`](../tools/maps/gnomad_cut_short.csv), and for each one that is not counted, why. {word(len(failed)).capitalize()} do not pass the checks of gnomAD ({sum(int(r["copies_that_failed"]) for r in failed)} copies, {max(int(r["copies_that_failed"]) for r in failed)} of them of c.1044+2T>G), and it confirms no copy of {len(gone)} more. Changes of the first building block are not in the list.',
            f'- **{word(round(100 * can_be_ill(carriers()))).capitalize()} in a hundred** is the highest number of people with CMT2E that [the estimate](HOW_MANY.md) allows, divided by the number with such a copy (the penetrance). The {word(round(100 * can_be_ill(near)))} in a hundred for one part of the gene are worked out in the same way.',
            f"- **The British study** does not say how many people with such a copy are in a group. It follows from the p-value and the size of the effect, both in [`tools/maps/genebass.csv`](../tools/maps/genebass.csv). This was checked on its {WHOLE['rare']:,} rarer groups: {WHOLE['whole']:,} of them come out at a whole number of people, as they should. {word(STUDY['not_cut']).capitalize()} of the {STUDY['carriers']} copies are two such pairs in two people, and so not cut short. They cannot be taken out of the results. Summary statistics generated from the UK Biobank resource (under application 26041 and 48511), CC BY 4.0.",
            f'- **ClinVar** was read on {READ_ON}. [`tools/maps/clinvar_cut_short.csv`](../tools/maps/clinvar_cut_short.csv) has all {n} entries. Those that only repeat a paper (from OMIM and two collections of papers) are left out. One of the {n}, [SCV003024778]({variation(next(r for r in entries() if r["entry"] == "SCV003024778"))}), stands there under c.1414=, which would be no change. It is c.1413dup.', '', MADE]
    return out

if __name__ == '__main__':
    import sys
    if len(sys.argv) < 2: print('\n'.join(one_copy_page())); sys.exit()
    for narrow in (False, True): open(sys.argv[1] + ('-narrow' if narrow else '') + '.svg', 'w', encoding='utf-8').write(one_copy_chart(False, narrow))
