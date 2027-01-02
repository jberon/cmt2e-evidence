"""Write docs/index.html, the whole dataset as one web page, and docs/review.html, which shows one person at a time to be checked. Both load nothing from anywhere else, so they also work
offline. On the web the first one counts visits (count.js). The second one sends nothing and counts nothing.

Run after make_summaries.py. The parts are in tools/page/: page.html (the frame), style.css, app.js, basics.js, marks.js, check.js, list.js, answers.js, chart.js, ask.js, explore.js, fit.js, count.js and
the typeface. The second page is review.html, review.css and review.js, and it shares style.css, basics.js, marks.js and the typeface.
The pages in summaries/ are shown as they are, so the web page and GitHub never say different things.
"""
import base64, collections, datetime, functools, hashlib, html, json, os, re
from common import DOI, GNOMAD, JULIA, QUOTES, ROOT, SEARCHED_ON, arm_speed, by_people, coding, counted, data, number, place, read, short, tally, url, well_read
from make_questions import asked
from answer_baseline import baseline_chart
from answer_chart import for_page as own_chart
from answer_how_many import for_page as how_many
from answer_names import names_chart
from answer_one_copy import on_its_page, one_copy_chart
from answer_tried import tried_chart
from answer_over_time import over_time
from answer_walking import for_page as help_walking
from explorer import for_page as to_explore
from fit import choices, people as who_is_ill
from make_answers import PAGES as ANSWERS
from make_list import for_page as checking_lists, for_review
from make_figures import FIGURES, NARROW, STYLE, cells, mostly_spastic
from make_summaries import CLINVAR_READ, KINDS_OF_PICTURE, PAGE, PAGES, PROGRAMS, PUBMED, REPO_ONLY, RESULTS, SCORES, SIGNS, SILENCE, SPEEDS, WALK_HEADS, WARNING, about_people, behind, both_copies, came_from, clinvar, counting, found_by_sign, judged, listed, nerve_profile, new_again, one_origin, only_together, other_cause, people_here, predicted, rare, read_first, remark, review, reviewed_onset, shown_in, walk_words, ways, when
from make_trees import FIGURES as TREES, names as tree_names, parents, person, trees
from tables import COMMON, TABLES

REPO = 'https://github.com/jberon/cmt2e-evidence'
ROUTES = {'VARIANTS.md': ('changes', 'Every change'), 'PHENOTYPES.md': ('phenotypes', 'What each change looks like'), 'OUTCOMES.md': ('measures', 'What has been measured'), 'COHORTS.md': ('groups', 'Where people were tested'),
          'TREES.md': ('trees', 'Family trees'), 'MODELS.md': ('models', 'Laboratory studies'), 'CURATION.md': ('curators', 'For classifying variants'), 'LITERATURE.md': ('papers', 'The papers'), 'GAPS.md': ('gaps', 'What is still missing'),
          'ANSWERS.md': ('answers', 'Answers from the data'), 'BASELINE.md': ('baseline', 'Is there a baseline for a trial?'), 'OVER_TIME.md': ('over-time', 'Which test results are worse in people who have had it longer?'), 'HELP_WALKING.md': ('help-walking', 'When do people start to need help walking?'),
          'HOW_MANY.md': ('how-many', 'How many people may have CMT2E?'), 'TRIED.md': ('tried', 'What has been tried as a treatment, and did it help?'), 'ONE_COPY.md': ('one-copy', 'Does one cut-short copy of NEFL cause CMT2E?'), 'NAMES.md': ('names', 'Does a search for CMT2E find the people who have it?'), 'OWN_CHART.md': ('chart', 'Ask a question, get a chart')}
THREE = dict(zip('ARNDCQEGHILKMFPSTWYV', 'Ala Arg Asn Asp Cys Gln Glu Gly His Ile Leu Lys Met Phe Pro Ser Thr Trp Tyr Val'.split()))


# The three names that OMIM has for disease from changes in NEFL.
DISEASES = {'607684': 'Charcot-Marie-Tooth disease, axonal, type 2E', '607734': 'Charcot-Marie-Tooth disease, demyelinating, type 1F', '617882': 'Charcot-Marie-Tooth disease, dominant intermediate G'}


LEFT_OUT = ('record_id', 'source_id', 'paper', 'count_this_person', 'possible_repeat')  # the page has these under other names


def kept(row, *leave_out):
    """A row without its empty cells, to keep the page small."""
    return {k: v for k, v in row.items() if v not in ('NR', '') and k not in leave_out}


# ---------------------------------------------------------------- Markdown to HTML, for the forms that make_summaries.py writes
def inline(text):
    text = html.escape(text.replace('\\*', '\x01').replace('\\|', '|'), quote=False)
    text = re.sub(r'`([^`]+)`', r'<code>\1</code>', text)
    text = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', text)

    def anchor(m):
        words, to = m[1], html.unescape(m[2]); file, _, part = to.partition('#')
        if to == PAGE or to.startswith(PAGE + '#'): to = '#' + to[len(PAGE):].lstrip('#') if '#' in to else '#/'
        elif file in ROUTES: words, to = ROUTES[file][1] if words == to else words, '#/' + ROUTES[file][0] + (f'?at={part}' if part else '')
        elif to.startswith('../'): to = f"{REPO}/{'tree' if to.endswith('/') else 'blob'}/main/{to[3:]}"
        return f'<a href="{html.escape(to)}">{words}</a>'
    return re.sub(r'\[([^\]]*)\]\(((?:[^()\s]|\([^()\s]*\))+)\)', anchor, text).replace('\x01', '*')


def to_html(lines):
    out, i = [], 0
    while i < len(lines):
        line = lines[i]
        if not line or line == WARNING or REPO_ONLY.strip() in line: i += 1
        elif line.startswith('#'):
            level, words = re.match(r'(#+) (.*)', line).groups()
            slug = re.sub(r'[^a-z0-9]+', '-', words.lower()).strip('-')
            out.append(f'<h{len(level)} id="{slug}">{inline(words)}</h{len(level)}>'); i += 1
        elif line.startswith('!['):
            name = re.search(r'figures/([\w-]+)\.svg', line)[1]
            out.append(f'<figure data-figure="{name}"></figure>'); i += 1
        elif line.startswith('|'):
            rows = []
            while i < len(lines) and lines[i].startswith('|'):
                rows.append([c.strip() for c in re.split(r'(?<!\\)\|', lines[i])[1:-1]]); i += 1
            right = [c.endswith(':') for c in rows[1]]
            cell = lambda tag, j, c: f'<{tag}{" class=n" if right[j] else ""}>{inline(c)}</{tag}>'
            out.append('<table><thead><tr>' + ''.join(cell('th', j, c) for j, c in enumerate(rows[0])) + '</tr></thead><tbody>'
                       + ''.join('<tr>' + ''.join(cell('td', j, c) for j, c in enumerate(r)) + '</tr>' for r in rows[2:]) + '</tbody></table>')
        elif line.startswith('- '):
            items = []
            while i < len(lines) and lines[i].startswith('- '): items.append(f'<li>{inline(lines[i][2:])}</li>'); i += 1
            out.append('<ul>' + ''.join(items) + '</ul>')
        else: out.append(f'<p>{inline(line)}</p>'); i += 1
    return '\n'.join(out)


# ---------------------------------------------------------------- the gene changes, by name of the altered protein
def spelled(short):
    """N98S as Asn98Ser. Other forms come back as they are."""
    m = re.fullmatch(r'([A-Z])(\d+)([A-Z]?)(\*|del|fs|)(.*)', short)
    return short if not m or m[1] not in THREE else THREE[m[1]] + m[2] + THREE.get(m[3], '') + m[4] + m[5]


def names(v):
    """Everything that someone might type to find this change. The page compares them without spaces, brackets, p., c. or the transcript."""
    out = [v['variant_id'].split(':', 1)[1], v['cdna_as_printed'], v['protein_as_printed'], v['protein_normalised'], v['dbsnp'], v['clinvar_id'], v['spdi']] + v['also_written_as'].split('; ')
    if v['clinvar_id'].startswith('VCV'): out.append(v['clinvar_id'].lstrip('VC0'))
    if v['protein_short'] != 'NR': out += [v['protein_short'], spelled(v['protein_short'])]
    for column, build in (('genomic_grch38', 'NC_000008.11'), ('genomic_grch37', 'NC_000008.10')):
        out.append(v[column]); m = re.fullmatch(build + r':g\.(\d+)([ACGT])>([ACGT])', v[column])
        if m: out += [f'8-{m[1]}-{m[2]}-{m[3]}', f'chr8:{m[1]}{m[2]}>{m[3]}', f'chr8:{m[1]}', m[1]]
    return [x for x in dict.fromkeys(out) if x and x not in ('NR', 'not in ClinVar')]


def called(p): return p['protein_change'] if p['protein_change'] != 'NR' else p['dna_change']


def profile(ps):
    """The nerve tests and the severity scores of some people, in the words of the summary pages. Empty when no paper gives any for them."""
    results = [show(ps) for _, show in RESULTS]
    return [nerve_profile(ps)[0], *results] if any(r not in ('—', '') for r in results) else []   # a row that repeats another is empty


def changes():
    S, G = ({r['variant_id']: r for r in rows} for rows in (data('variant_summary'), read('tools', 'maps', 'gnomad.csv')))
    out, by, start = {}, cells([p | {'change': called(p)} for p in people_here()], 'change'), int(judged()[0][0]['codon'])
    for v in data('variants'):
        s, key = S[v['variant_id']], v['protein_short'] if v['protein_short'] != 'NR' else v['cdna_normalised']
        c = out.setdefault(key, {'name': key, 'protein': v['protein_normalised'], 'kind': v['consequence'], 'region': v['domain'], 'codon': int(v['codon']), 'predicted': [f'{name} {predicted(v, p)}' for p, (name, _) in PROGRAMS.items() if v[p] != 'NR'], 'early': int(v['codon']) < start, 'find': [], 'dna': [], 'nerves': profile(by[key]) if key in by else [],
                                'copies': both_copies(by.get(key, [])), 'cut': [[text, to.removeprefix(PAGE)] for text, to in on_its_page(key, by.get(key, []))], 'began': ways(by.get(key, [])), 'when': when(by.get(key, [])), 'behind': behind(by.get(key, [])), 'reviewed': reviewed_onset(key, by.get(key, [])), 'sought': found_by_sign(by.get(key, [])), 'from': [[i, n, whom.replace('NR', '')] for i, _, n, whom in came_from(by.get(key, []))], 'first': [[i, n] for i, _, n in read_first(by.get(key, []))], 'grouped': only_together(key)})
        c['find'] += [n for n in names(v) if n not in c['find']]
        words = re.match(r'\[(.*?)\]', clinvar(v)); n = lambda column: 0 if s[column] == 'NR' else int(s[column]); g = G.get(v['variant_id'], {'listed': 'no', 'notes': 'NR'})
        frequencies = [[name, v[f'{column}_af'], v[f'{column}_alleles']] for column, name in (('gnomad_exomes', 'gnomAD exomes'), ('gnomad_genomes', 'gnomAD genomes')) if v[f'{column}_af'] not in ('NR', '')]
        c['dna'].append(kept({
            'id': v['variant_id'], 'dna': v['cdna_normalised'], 'printed': v['cdna_as_printed'] if v['cdna_normalised'] == 'NR' else 'NR', 'g38': v['genomic_grch38'], 'g37': v['genomic_grch37'], 'spdi': v['spdi'], 'rs': v['dbsnp'],
            'vcv': v['clinvar_id'].lstrip('VC0') if v['clinvar_id'].startswith('VCV') else 'NR', 'class': words[1] if words else clinvar(v), 'review': v['clinvar_review_status'],
            'rare': rare(v) if rare(v) != '—' else 'NR', 'gnomad': g['place'] if g['listed'] == 'yes' and 'apart' not in g['notes'] else 'NR', 'other': '; '.join(x for x in (v['other_frequencies'], g['notes'] if rare(v) != 'not seen' else 'NR') if x != 'NR') or 'NR', 'also': v['also_written_as'], 'note': v['normalisation_note'] if v['consistent'] == 'no' or 'numbers from' in v['normalisation_note'] else 'NR'})
            | {'frequencies': frequencies, 'why': s['why_listed'], 'people': n('people'), 'repeats': n('possible_repeats'), 'families': n('families'), 'second': n('people_with_it_as_second_change'), 'affected': n('affected'), 'well': n('unaffected_carriers'),
               'papers': n('papers_here'), 'closed': n('papers_not_readable_here'), 'review_people': n('review_people_to_2016'), 'review_families': n('review_families_to_2016')})
    return out


# ---------------------------------------------------------------- everything else the page needs
def people():
    more, out = {p['record_id']: p for p in data('individuals')}, []
    has = {t: {r['record_id'] for r in data(t)} for t in ('electrophysiology', 'scores', 'walking', 'strength', 'imaging', 'biopsies', 'blood_tests')} | {'pictures': {i for v in data('pictures') for i in v['record_ids'].split('; ')}}
    for a in data('analysis'):
        p = more[a['record_id']]; twin = p['duplicate_of']
        out.append({'id': a['record_id'], 'paper': a['source_id'], 'change': called(a), 'counted': int(counted(p)),
                    'remark': '; '.join(remark(a)), 'repeat': 'sure' if not counted(p) else 'maybe' if twin.startswith('possible') else '', 'has': [t for t in has if a['record_id'] in has[t]],
                    **({'elsewhere': [next(k for k, name in SIGNS if name.lower() == blamed[0]), blamed[1]]} if (blamed := other_cause(a)) else {}),   # a sign that the paper puts down to another gene
                    **({'arm': arm} if number(a['median_motor_velocity_m_s']) is None and (arm := arm_speed(a)) else {}),   # where the median nerve gave no number
                    'analysis': kept(a, *LEFT_OUT),
                    'printed': kept(p, 'record_id', 'source_id', 'adjudication', 'verified', 'core_fields_agreement', 'family_key', 'variant_id')})
    return out


def by_person(table, columns):
    """The rows of each person. The last item of a row that has a quote is which of the places in where() the quote is in."""
    out = collections.defaultdict(list)
    for r in data(table): out[r['record_id']].append(['' if r[c] == 'NR' else r[c] for c in columns] + ([where()[r['record_id']][PARTS[table]].index(spot(r))] if table in PARTS else []))
    return out


@functools.cache
def pictures():
    """Where the papers show people, their scans, nerve tests and tissue. sure is 0 where the paper names only the family or the group."""
    rows, names = {p['record_id']: p for p in data('individuals')}, {v['variant_id']: v['protein_short'] for v in data('variants')}
    licence = {s['source_id']: s['license'] for s in data('sources')}
    return [{'paper': v['source_id'], 'licence': licence[v['source_id']], 'name': v['picture'], 'link': v['picture_link'], 'kind': v['kind'], 'shows': v['shows'], 'sure': int(v['record_ids'] != 'NR'), 'people': [p['record_id'] for p in shown_in(v, rows)],
             'changes': list(dict.fromkeys(names[i] for i in v['variant_ids'].split('; ') if i != 'NR')), 'note': '' if v['notes'] == 'NR' else v['notes']} for v in sorted(data('pictures'), key=lambda v: KINDS_OF_PICTURE.index(v['kind']))]


def comparisons():
    """For each person who was compared with someone else here: with whom, and what the papers show."""
    out = collections.defaultdict(list)
    for d in data('duplicates'):
        sides = d['first_records'].split('; '), d['second_records'].split('; ')
        for mine, others in (sides, sides[::-1]):
            for r in mine: out[r].append({'papers': d['papers'], 'others': others, 'verdict': d['verdict'], 'evidence': d['evidence'], 'settle': '' if d['what_would_settle_it'] == 'Nothing more needed' else d['what_would_settle_it']})
    return out


def walking():
    """For each person: what is known, in a few words, then the words of the paper, the note, and which of the places in where() it is from."""
    out = collections.defaultdict(list)
    for w in data('walking'): out[w['record_id']].append([WALK_HEADS[w['fact']], walk_words(w) + (f" ({w['as_printed']})" if w['known_from'] == 'FDS' else ''), w['quote'] if w['known_from'] != 'FDS' else '', '' if w['notes'] == 'NR' else w['notes'], where()[w['record_id']]['walking'].index(spot(w))])
    return out


PARTS = {'individuals': 'person', 'electrophysiology': 'nerves', 'scores': 'scores', 'strength': 'strength', 'walking': 'walking', 'biopsies': 'biopsies', 'blood_tests': 'blood'}


def spot(row):
    """A place in a paper: what it is called, and the part of the link after the paper's address."""
    name, to = place(row)
    return [name, to.removeprefix(url(row['record_id'].rsplit('-', 1)[0]))]


@functools.cache
def where():
    """For each person and each part of the record: the places in the paper, in order."""
    out = collections.defaultdict(dict)
    for table, part in PARTS.items():
        for r in data(table):
            if spot(r) not in out[r['record_id']].setdefault(part, []): out[r['record_id']][part].append(spot(r))
    return out


def runs(family):
    """What the papers show of a change in one family: that it is inherited, because someone else there has it or they say so, that someone else there has the disease without it, only the word dominant or recessive, which may be about the disorder, that the person is alone with the disease, or nothing."""
    key = family['family_key']; mine = [a for a in data('analysis') if a['family_key'] == key]; printed = {p['record_id']: p['inheritance_reported'] for p in data('individuals')}; said = ' ; '.join(printed[a['record_id']] for a in mine); ways = {a['inheritance_group'] for a in mine}
    carry = sum(number(family[c]) or 0 for c in ('affected_carriers', 'unaffected_carriers', 'carriers_health_unknown')); ill = sum(number(p['people']) or 0 for p in trees().get(key, []) if p['affected'] == 'yes')
    if family['segregation'] in ('yes', 'affected relatives carry it') or max(carry, ill) > 1 or 'inherited, mode not stated' in ways or re.search('inherited|Fam/', said): return 'inherited'
    if (number(family['affected_relatives_without_it']) or 0) > 0: return 'without'
    if 'isolated case' in ways or 'sporadic' in said: return 'alone'
    return next((w for w in ('dominant', 'recessive') if w in ways), 'open')


def pedigrees():
    """The family trees: where each is printed, what is said about single people, everyone in words, and what can be checked against the picture."""
    return {key: {'paper': P[0]['source_id'], 'name': tree_names()[key][0], 'figure': P[0]['figure'], 'change': tree_names()[key][1], 'link': P[0]['figure_link'], 'notes': about_people(P),
                  'people': [[p['person'], person(p), listed(parents(p)) if parents(p) else '', p['record_id'].replace('NR', '')] for p in P], 'facts': tree_facts(key)} for key, P in trees().items()}


def tree_facts(key):
    """Sentences about a family tree that are right or wrong. Those that do not come from the picture itself have the places in the paper where they do."""
    family, printed = next(f for f in data('families') if f['family_key'] == key), {p['record_id']: p for p in data('individuals')}
    out = [['The drawing has the same people as the picture in the paper, in the same places and joined by the same lines.']]

    def add(keep, one, several, at=()):
        ps = [p for p in trees()[key] if keep(p)]
        if ps: out.append([(one if len(ps) == 1 else several).format(listed([p['person'] for p in ps])), *at])
    add(lambda p: p['drawn_fill'] == 'filled', 'Number {} is filled.', 'Numbers {} are filled.')
    add(lambda p: p['drawn_fill'] == 'half filled', 'Number {} is half filled.', 'Numbers {} are half filled.')
    add(lambda p: p['drawn_fill'] == 'question mark' or '2?' in p['notes'], 'A question mark stands in number {}.', 'Question marks stand in numbers {}.')
    for n in ('2', '3'): add(lambda p: p['people'] == n, f'Number {{}} stands for {n} people.', f'Numbers {{}} stand for {n} people each.')
    add(lambda p: p['index_person'] == 'yes', 'The family was found through number {}' + ('.' if any('no arrow' in p['notes'] for p in trees()[key]) else ', where the arrow is.'), '')
    add(lambda p: p['drawn_as_deceased'] == 'yes', 'Number {} has died: a line or a cross goes through the symbol.', 'Numbers {} have died: a line or a cross goes through each symbol.')
    for source, start in (('tree', 'The picture says that'), ('text', 'The words of the paper, not the picture, say that')):
        for copies, words in (('1', ' in one copy'), ('2', ' in both copies'), ('NR', '')):
            mine = [p for p in trees()[key] if p['result_known_from'] == source and p['carries_change'] == 'yes' and p['copies_of_change'] == copies]
            said = [list(dict.fromkeys(place(printed[p['record_id']]) for p in mine if p['record_id'] in printed))] if source == 'text' else []
            add(lambda p: p in mine, f'{start} number {{}} carries the change{words}.', f'{start} numbers {{}} carry the change{words}.', said)
        said = [[x for c in ('de_novo_quote', 'segregation_quote') if (x := place(family, c))]] if source == 'text' else []
        add(lambda p: p['result_known_from'] == source and p['carries_change'] == 'no', f'{start} number {{}} was tested and does not carry the change.', f'{start} numbers {{}} were tested and do not carry the change.', said)
    add(lambda p: p['result_known_from'] == 'de novo statement', 'The paper calls the change of the child new, so number {} is taken as tested and without it.', 'The paper calls the change of the child new, so numbers {} are taken as tested and without it. No result is printed for them.', [[place(family, 'de_novo_quote')]])
    add(lambda p: p['tested'] == 'yes' and p['carries_change'] == 'NR', 'Number {} was tested, and the paper does not print the result.', 'Numbers {} were tested, and the paper does not print the results.')
    add(lambda p: p['tested'] == 'no', 'Number {} was not tested.', 'Numbers {} were not tested.')
    return out


def cards():
    """What a visitor can check against the papers, in the order to do it: seven people, two groups, one laboratory study and one family tree at a
    time. The order comes from a hash of each ID, so nobody chose it, and it stays the same when something is added."""
    mixed = lambda ids: iter(sorted(ids, key=lambda i: hashlib.sha256(i.encode()).hexdigest()))
    kinds = mixed(p['record_id'] for p in people_here()), mixed(c['cohort_id'] for c in data('cohorts') if place(c, 'quote_tested') or place(c, 'quote_nefl')), mixed(m['study_row_id'] for m in data('models_and_therapies')), mixed(trees())
    out, left = [], True
    while left:
        left = [i for kind in (0, 1, 0, 3, 0, 2, 0, 0, 1, 0, 0) if (i := next(kinds[kind], None))]
        out += left
    return out


def signs():
    out = collections.defaultdict(list)
    for r in data('phenotypes'): out[r['record_id']].append([r['hpo_id'], r['hpo_label'], r['status'], r['wording']])
    return out


def papers():
    out = {s['source_id']: {'name': short(s), 'title': s['title'], 'journal': s['journal'], 'year': s['year'], 'pmid': s['pmid'], 'doi': s['doi'], 'url': url(s['source_id']), 'people': int(s['individuals_extracted']), 'licence': s['license']} for s in data('sources')}
    for r in read('screening', 'not-included.csv'):
        out.setdefault(r['id'], {'name': short(r), 'title': r['title'], 'journal': r['journal'], 'year': r['year'], 'pmid': r['pmid'], 'doi': r['doi'], 'url': url(r['pmid']) or (f"https://doi.org/{r['doi']}" if r['doi'] != 'NR' else ''), 'people': 0, 'closed': r['status']})
    return {k: kept(v) for k, v in out.items()}


def checked_by_people():
    """What people compared with the papers, by record: the fact, what they said of it, the day, who they are, and what a second look at it found."""
    day = lambda d: datetime.date.fromisoformat(d).strftime('%d %B %Y').lstrip('0')
    return {about: [[r['fact'], r['answer'], day(r['date']), r['checked_by'], r['second_look']] for r in rows] for about, rows in cells(read('accuracy', 'human-check.csv'), 'about').items()}


def meanings():
    """What each column of the people that can be downloaded means, in the words of tables.py."""
    of = TABLES['data/analysis.csv'][2]; there = [c for c in data('analysis')[0] if c not in LEFT_OUT]
    first = {'record_id': COMMON['record_id'].replace('. Links to individuals.csv', ''), 'paper': of['paper'], 'source_id': COMMON['source_id'].replace('. Links to sources.csv', ''), 'counted': of['count_this_person'], 'possible_repeat': of['possible_repeat']}
    last = {'individual_label': TABLES['data/individuals.csv'][2]['individual_label'], 'features': 'Other findings, separated by semicolons, in the paper’s words', 'quote': COMMON['quote']}
    return [list(x) for x in (first | {c: of.get(c) or COMMON[c] for c in there} | last).items()]


def answered():
    """What the charts of the pages that answer a question need: for each test the two estimates with their ranges, and the people behind them."""
    whole = lambda of: [round(v) for v in of[:3]]
    return {'time': [{'key': k, 'name': r['name'], 'scale': r['scale'], 'unit': r['unit'], 'worse': r['worse'], 'group': r['group'], 'families': r['families'], 'apart': whole(r['apart']), 'same': whole(r['same']), 'pairs': r['same pairs'],
                      'points': [[x.person, round(x.years, 2), x.value] for x in r['rows']]} for k, r in over_time().items()], 'walking': help_walking(), 'many': how_many(), 'chart': own_chart()}


def to_fit():
    """What the page #/fit chooses from: everyone with signs of the disease, and for each measure the values of these people. The last two items of a value say where it stands in the paper, as in by_person()."""
    k = lambda i, v: [PARTS[v.table], where()[i][PARTS[v.table]].index(spot({'record_id': i, 'source_id': i.rsplit('-', 1)[0], 'quote': v.quote}))]
    return {'people': who_is_ill(), 'measures': [{x: y for x, y in c.items() if x != 'visits'} | {'visits': {i: [[v.age, v.own, v.number, v.words, v.printed, *k(i, v)] for v in some] for i, some in c['visits'].items()}} for c in choices()]}


def everything():
    literature = [kept(r, 'variant_id', 'pmid', 'doi', 'first_author', 'year') | {'name': short(r), 'url': url(r['source_id']) or url(r['pmid'])} for r in data('variant_literature') if r['kind'] != 'people here']
    dna = {v['variant_id']: v['protein_short'] if v['protein_short'] != 'NR' else v['cdna_normalised'] for v in data('variants')}
    package = json.load(open(os.path.join(ROOT, 'datapackage.json'), encoding='utf-8')); again = {key for fs in cells(data('families'), 'variant_id').values() for key in new_again(fs)}; terms = read('tools', 'maps', 'hpo_broader.csv'); called_ = {t['hpo_id']: t['hpo_label'] for t in terms}
    return {
        'version': package['version'], 'year': package['created'][:4], 'repo': REPO, 'doi': DOI, 'julia': JULIA, 'human': by_people(), 'checked': checked_by_people(), 'read': well_read(), 'meanings': meanings(), 'site': PAGE, 'clinvarRead': CLINVAR_READ, 'gnomad': GNOMAD, 'searched': SEARCHED_ON, 'pubmed': PUBMED, 'review': dict(zip(('people', 'families', 'here'), review())),
        'changes': changes(), 'people': people(), 'papers': papers(),
        'nerves': by_person('electrophysiology', ('study_number', 'age_at_study_years', 'nerve', 'side', 'measure', 'stimulation_site', 'segment', 'value', 'unit')),
        'scores': by_person('scores', ('scale', 'value', 'visit', 'where_printed', 'version_evidence')), 'walking': walking(), 'strength': by_person('strength', ('limb', 'part', 'side', 'grade', 'scale', 'weakness', 'notes')),
        'imaging': by_person('imaging', ('scan_number', 'age_at_scan_years', 'body_part', 'level', 'structure', 'side', 'measure', 'value', 'unit')),
        'biopsies': by_person('biopsies', ('site', 'tissue', 'age_at_biopsy_years', 'findings', 'quote')), 'blood': by_person('blood_tests', ('test', 'value', 'unit', 'reference_as_printed', 'raised')), 'signs': signs(),
        'families': {f['family_key']: kept(f, 'family_key') | {'change': dna.get(f['variant_id'], 'NR'), 'runs': runs(f)} | ({'again': 1} if f['family_key'] in again else {}) | {c.replace('_quote', '_place'): place(f, c) for c in QUOTES['families'] if place(f, c)} for f in data('families')},
        'literature': literature, 'groups': [kept(c, 'overlaps_with', 'read_from', 'centre', 'period', 'method', 'notes') | {k: place(c, q) for k, q in (('tested_place', 'quote_tested'), ('nefl_place', 'quote_nefl')) if place(c, q)} for c in data('cohorts')], 'cards': cards(), 'quick': [{k: v for k, v in q.items() if k != 'value'} for q in asked()['questions']],
        'models': [kept(m, 'pmcid', 'doi', 'journal', 'first_author', 'year') | {'name': short(m), 'change': dna.get(m['variant_id'], 'NR'), 'url': url(m['pmcid']) or url(m['pmid']), 'place': place(m)} for m in data('models_and_therapies')],
        'trees': pedigrees(), 'pictures': pictures(), 'compared': comparisons(), 'where': where(), 'results': [name for name, _ in RESULTS], 'notes': {'speeds': SPEEDS, 'scores': SCORES, 'silence': SILENCE}, 'tally': tally(), 'counting': counting(), 'spastic': mostly_spastic(), 'everyone': profile(people_here()), 'columns': [c for c in data('analysis')[0] if c not in LEFT_OUT],
        'origin': one_origin(), 'mainSigns': SIGNS, 'words': {r['sign']: [r[k].split('; ') if r[k] else [] for k in ('words', 'less', 'more', 'without', 'also')] for r in read('tools', 'maps', 'sign_words.csv')}, 'broader': {t['hpo_label']: [[i, called_[i]] for i in t['broader'].split('; ')] for t in terms if t['broader'] != 'NR'}, 'tested': collections.Counter(x for c in data('cohorts') for x in c['country'].split('; ') if x != 'NR' and not re.match(r'\d|several', x)),
        'cds': coding(), 'answers': answered(), 'explore': to_explore(), 'fit': to_fit(), 'lists': checking_lists(),
    }


def described():
    """The dataset in the form that Google Dataset Search and other catalogues read (schema.org)."""
    package = json.load(open(os.path.join(ROOT, 'datapackage.json'), encoding='utf-8'))
    raw = f"{REPO.replace('github.com', 'raw.githubusercontent.com')}/main/"
    download = lambda name, kind, path: {'@type': 'DataDownload', 'name': name, 'encodingFormat': kind, 'contentUrl': raw + path}
    return {
        '@context': 'https://schema.org/', '@type': 'Dataset', 'name': package['title'], 'alternateName': ['CMT2E evidence', package['name']], 'description': package['description'],
        'url': PAGE, 'identifier': f'https://doi.org/{DOI}', 'sameAs': REPO, 'version': package['version'], 'dateModified': package['created'][:10], 'license': package['licenses'][0]['path'], 'isAccessibleForFree': True,
        'creator': {'@type': 'Person', 'name': package['contributors'][0]['title'], 'url': 'https://github.com/jberon'}, 'keywords': package['keywords'],
        'about': [{'@type': 'Gene', 'name': 'NEFL', 'sameAs': 'https://identifiers.org/hgnc:7739'}] + [{'@type': 'MedicalCondition', 'name': name, 'sameAs': f'https://omim.org/entry/{number}'} for number, name in DISEASES.items()],
        'measurementTechnique': 'Published papers read by AI models, each paper with people in it at least twice, with the words of the paper kept beside each person',
        'variableMeasured': ['gene change', 'age when the disease began', 'nerve conduction', 'CMT neuropathy score', 'walking and walking aids', 'muscle strength', 'signs and symptoms (Human Phenotype Ontology)', 'muscle and nerve MRI', 'nerve and muscle biopsy', 'family and inheritance'],
        'distribution': [download('Every table in one Excel file', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', 'cmt2e-evidence.xlsx')] + [download(r['title'], 'text/csv', r['path']) for r in package['resources'] if r['path'].startswith('data/')]
                        + [{**download('One Phenopacket for each person (GA4GH, version 2.0)', 'application/zip', ''), 'contentUrl': PAGE + 'phenopackets.zip'}, {**download('The papers, as a reading list', 'application/x-research-info-systems', ''), 'contentUrl': PAGE + 'reading-list.ris'}]
                        + [{**download(f'The NEFL changes as a VCF file ({b})', 'text/plain', ''), 'contentUrl': f'{PAGE}genome/nefl-changes.{b}.vcf'} for b in ('GRCh38', 'GRCh37')],
        'isBasedOn': [url(s['source_id']) for s in data('sources')],
    }


part = lambda name, mode='r': open(os.path.join(ROOT, 'tools', 'page', name), mode, **({} if 'b' in mode else {'encoding': 'utf-8'})).read()
font = lambda name: base64.b64encode(part('fonts/' + name, 'rb')).decode()
look = lambda: part('style.css').replace('__LATIN__', font('atkinson-latin.woff2')).replace('__LATIN_EXT__', font('atkinson-latin-ext.woff2'))
script = lambda what: json.dumps(what, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')


def filled(page, **parts):
    """A page from its frame, with each part at its place."""
    for mark, text in parts.items():
        mark = f'<!--{mark}-->' if mark in ('WARNING', 'VIEWS', 'FIGURES') else f'/*{mark}*/'
        assert page.count(mark) == 1, mark
        page = page.replace(mark, text)
    return page


QUIET = re.compile(r"""//[^\n]*|/\*.*?\*/|'(?:\\.|[^'\\\n])*'|"(?:\\.|[^"\\\n])*"|`(?:\\.|[^`\\])*`|(?<=[(,=:\[!&|?{};]) ?/(?:\\.|\[(?:\\.|[^\]\\\n])*\]|[^/\\\n\[])+/""", re.S)   # comments, strings and patterns


def declared(app):
    """Every name that the top of a script declares. One const or let can hold several: const a = 1, b = [2, 3]."""
    bare = QUIET.sub("''", app); names = re.findall(r'^(?:async )?(?:function|class) (\w+)', bare, re.M)
    for start in re.finditer(r'^(?:const|let)(?= )', bare, re.M):
        deep, rest = 0, bare[start.end():]
        for m in re.finditer(r'[(\[{]|[)\]}]|;|(?:^|,)\s*(\w+)(?= *(?:=(?!=)|[,;]))', rest):
            if m[0] in '([{': deep += 1
            elif m[0] in ')]}': deep -= 1
            elif deep == 0 and m[0] == ';': break
            elif deep == 0 and m[1]: names.append(m[1])
    return names


def no_twins(app, beside=''):
    named = declared(app + beside)
    if twice := {name for name in named if named.count(name) > 1}: raise SystemExit(f'make_page.py: the scripts of the page share their names, and {" and ".join(sorted(twice))} stands there twice, so one would take the place of the other or the page would not start. Rename one.')
    return app


def build():
    views = ''.join(f'<template id="view-{route}">\n{to_html((PAGES | ANSWERS)[name]())}\n</template>\n' for name, (route, _) in ROUTES.items())
    both_ways = {'baseline': baseline_chart, 'one-copy': one_copy_chart, 'names': names_chart, 'tried': tried_chart}   # drawn in two widths by one function each
    figures = ''.join(f'<template id="figure-{name}">{draw(page=True)}</template>\n' for name, draw in (FIGURES | TREES | both_ways).items()) + ''.join(f'<template id="figure-{name}-narrow">{draw(page=True, narrow=True)}</template>\n' for name, draw in (NARROW | both_ways).items())
    style = look() + STYLE.replace('system-ui,', 'inherit,system-ui,')
    app = part('app.js').replace('/*BASICS*/', part('basics.js')).replace('/*CHECK*/', part('marks.js') + part('check.js') + part('list.js')).replace('/*ANSWERS*/', part('answers.js')).replace('/*CHART*/', part('chart.js') + part('ask.js')).replace('/*EXPLORE*/', part('explore.js') + part('fit.js'))
    return filled(part('page.html'), STYLE=style, WARNING=WARNING, VIEWS=views, FIGURES=figures, DATASET=script(described()), DATA=script(everything()), COUNT=part('count.js'), APP=no_twins(app, part('count.js')))


def to_review():
    """docs/review.html, which shows one person at a time to someone who knows the disease. It stands alone, so that it can be sent as a file."""
    people = data('analysis'); here = {p['source_id'] for p in people}
    held = {'version': described()['version'], 'site': PAGE, 'human': {k: by_people()[k] for k in ('says', 'lay')}, 'papers': {i: {k: p[k] for k in ('name', 'title', 'url')} for i, p in papers().items() if i in here},
            'order': sorted((p['record_id'] for p in people), key=lambda i: hashlib.sha256(i.encode()).hexdigest()), 'people': for_review()}
    return filled(part('review.html'), STYLE=look() + part('review.css'), DATA=script(held), SCRIPT=no_twins(part('review.js').replace('/*BASICS*/', part('basics.js')).replace('/*MARKS*/', part('marks.js'))))


if __name__ == '__main__':
    for name, make in (('index', build), ('review', to_review)):
        page = make()
        with open(os.path.join(ROOT, 'docs', f'{name}.html'), 'w', encoding='utf-8') as f: f.write(page)
        print(f'docs/{name}.html: {len(page.encode()) // 1024} KB')
