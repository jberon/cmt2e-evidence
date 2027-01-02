"""Write docs/change/: a plain page for each gene change, and a list of them. Also docs/sitemap.xml, which tells search engines about them and about the two web pages.

They are for people who come from a web search, print a page or send a link. They need no JavaScript, and the web page (docs/index.html) has more.
Run after make_datapackage.py. Every number comes from the same functions as the pages in summaries/.
"""
import collections, functools, html, json, os, re, shutil, urllib.parse
from common import GNOMAD, ROOT, arm_speed, data, many, middle, number, place, read, short, url
from make_figures import STYLE, cells
from make_genome_files import browser, letters
from make_page import called, changes, pictures
from make_summaries import CLINVAR_READ, PAGE, RESULTS, REVIEW, SCORES, SIGNS, SILENCE, SPEEDS, WARNING, about_people, ages, behind, both_copies, came_from, found_by_sign, kinds, listed, new_again, one_origin, only_together, people_here, read_first, remark, reviewed_onset, severity, tried, when
from make_trees import about, names, numbers, parents, person, tree, trees

HOME, REPO = '../', 'https://github.com/jberon/cmt2e-evidence'
FOLDER, FONTS = os.path.join(ROOT, 'docs', 'change'), ('atkinson-latin.woff2', 'atkinson-latin-ext.woff2', 'OFL.txt')
ICON = re.search(r'<link rel="icon"[^\n]+', open(os.path.join(ROOT, 'tools', 'page', 'page.html'), encoding='utf-8').read())[0]
file_name = lambda change: re.sub(r'\W+', '_', change.replace('*', 'ter')) + '.html'
esc = lambda text: html.escape(str(text), quote=False)
cap = lambda text: text[:1].upper() + text[1:]
count_word = lambda n: ('no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine')[n] if n < 10 else str(n)
known = lambda *values: [v for v in values if v not in ('', 'NR', None)]


def a(to, words): return f'<a href="{html.escape(to)}">{esc(words)}</a>' if to else esc(words)
def on_page(kind, name): return f"{HOME}#/{kind}/{urllib.parse.quote(name, safe='')}"
def quoted(row, column='quote'):
    """The words of the paper, and a link that opens it there. Nothing if the row has none."""
    if not known(row[column]): return ''
    name, to = place(row, column)
    return '<div class="quote">“' + esc(re.sub(r'[\s;|]+$', '', re.sub(r'\s+;\s+', '; ', row[column]))) + '” ' + a(to, name) + '</div>'


def table(columns, rows, lines=False):
    """columns: names, with a > in front of those that hold numbers. Cells are HTML already, and an empty one becomes a dash. The first cell of a row names it.
    A table without links can only be scrolled with the arrow keys if it can have the focus. lines: keep every row on one line."""
    right = [c.startswith('>') for c in columns]; mark = lambda j: ' class="n"' if right[j] else ''
    still = '' if any('<a ' in str(x) for r in rows for x in r) else ' tabindex="0" role="group" aria-label="Table"'
    return (f'<div class="scroll fit{' lines' if lines else ''}"{still}><table><thead><tr>' + ''.join(f'<th scope="col"{mark(j)}>{esc(c.lstrip(">"))}</th>' for j, c in enumerate(columns)) + '</tr></thead><tbody>'
            + ''.join('<tr>' + ''.join(f'<td{mark(j)}>{x or "—"}</td>' if j else f'<th scope="row"{mark(j)}>{x or "—"}</th>' for j, x in enumerate(r)) + '</tr>\n' for r in rows) + '</tbody></table></div>')


def fact(name, value, small=''): return f'<div><dt>{esc(name)}</dt><dd>{value}{f"<small>{small}</small>" if small else ""}</dd></div>'


SWIPE = "if (matchMedia('(max-width: 47.5em)').matches) for (const box of document.querySelectorAll('.scroll')) if (box.scrollWidth > box.clientWidth + 8) { const p = document.createElement('p'); p.className = 'hint'; p.textContent = 'Swipe sideways to see the rest'; box.before(p); }"   # a table that is wider than a phone says so
COUNT = open(os.path.join(ROOT, 'tools', 'page', 'count.js'), encoding='utf-8').read().strip()  # counts visits, as on the main page


def frame(name, title, about, body, on='a-mistake'):
    """A whole page. about: what a search engine or a message shows below the title. on: the gene change, for whoever finds a mistake."""
    version = json.load(open(os.path.join(ROOT, 'datapackage.json'), encoding='utf-8'))['version']; here = PAGE + 'change/' + (name if name != 'index.html' else '')
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{html.escape(about)}">
<link rel="canonical" href="{here}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(about)}">
<meta property="og:type" content="article">
<meta property="og:url" content="{here}">
{ICON}
<link rel="stylesheet" href="page.css">
</head>
<body>
<a class="skip button" href="#main">Skip to the content</a>
<header class="top"><div class="wide"><a class="mark" href="{HOME}">CMT2E evidence</a><a href="./">Every change</a></div></header>
<aside class="caution" aria-label="Caution"><p class="wide">{WARNING} <a href="{HOME}#/about">How it was made</a></p></aside>
<main id="main" class="wide">
{body}
</main>
<footer class="wide"><p>Version {version}. Free to use under <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>, with credit. <a href="{REPO}">Files and method on GitHub</a>. Found a mistake? <a href="{on_page('contribute?about=', on).replace('=/', '=')}">Tell us</a>, by email or on GitHub. Not medical advice.</p><p class="on-paper">This page is {here}</p></footer>
<script>
{SWIPE}
{COUNT}
</script>
</body>
</html>
'''


def drawn(key):
    """A family tree: the drawing of the web page without what only a program uses, the notes on single people, and everyone in words."""
    people, svg = trees()[key], re.sub(r'<circle [^>]*class="ring"[^>]*/>| data-[a-z]+="[^"]*"', '', tree(key, page=True))
    everyone = ''.join(f"<li>{p['person']}. {esc(person(p))}{' Parents: ' + ' and '.join(parents(p)) + '.' if parents(p) else ''}</li>" for p in people)
    return (f'<figure class="tree"><figcaption>{a(people[0]["figure_link"], names()[key][0])}<span>{about(people)}</span></figcaption><div class="scroll" tabindex="0" role="group" aria-label="Family tree">{svg}</div>'
            + (f'<ul class="small">{"".join(f"<li>{numbers(who)}: {esc(note)}</li>" for who, note in about_people(people))}</ul>' if about_people(people) else '')
            + f'<details class="small"><summary>Everyone in this tree, in words</summary><ul>{everyone}</ul></details></figure>')


STUDIED = {'mouse model': 'in mice', 'patient cells': 'in patient cells', 'patient tissue': 'in patient tissue', 'cell assay': 'in cells', 'protein assay': 'on the protein alone'}
FOR_FAMILIES = '''<p class="note">If you or someone close to you has this change: the people here are the ones whom doctors chose to write about, and those are often the unusual or the more severe ones. They do not show how it will go for you.
Questions about your own results belong with your doctor or a genetic counsellor.</p>'''


RELATED = ' (most of them related to each other)'
AIDS = (('without an aid', 'without an aid'), ('with braces', 'with braces'), ('with an aid', 'with an aid'), ('wheelchair or bed', 'in a wheelchair or bed'), ('aid not stated', 'walking, help not stated'))


def walks(some):
    """How many walk with which help, and at what ages, as on the web page."""
    out = []
    for key, words in AIDS:
        mine = [p for p in some if p['walking'] == key]; ages_ = sorted(float(p['walking_age_years']) for p in mine if number(p['walking_age_years']) is not None)
        if mine: out.append(f'{len(mine)} {words}' + (f" (at {(' and ' if len(ages_) == 2 else ' to ').join(dict.fromkeys(f'{x:g}' for x in (ages_[0], ages_[-1])))})" if ages_ else ''))
    return ', '.join(out)


@functools.cache
def shelf():
    """The papers that a page can lead to, by their addresses, each as a reference to print."""
    more, out = {b['id']: b for b in read('tools', 'maps', 'bibliography.csv')}, {}
    for r in data('sources') + data('models_and_therapies') + read('screening', 'not-included.csv'):
        b = more.get(r['pmid']) or more.get(r.get('source_id') or r.get('id')) or {}; at = lambda k: b[k] if known(b.get(k)) else ''; names = at('authors').split('; ') if at('authors') else [r['first_author']]
        issue = (f";{at('volume')}" + (f"({at('issue')})" if at('issue') else '') if at('volume') else '') + (':' + at('pages') if at('pages') else '')
        words = f"<strong>{esc(short(r))}</strong>. {esc(', '.join(names[:3]) + (', et al' if len(names) > 3 else ''))}. {esc(r['title'].rstrip('.'))}. {esc(at('journal_short') or r['journal'])} {r['year']}{esc(issue)}. "
        out |= {address: (short(r), words + a(address, f"PubMed {r['pmid']}" if known(r['pmid']) else r.get('source_id') or r.get('id'))) for address in {url(x) for x in (r['pmid'], r['pmcid'], r.get('source_id', 'NR')) if known(x)} if address}
    return out


def references(body):
    """The papers that a page leads to, in full, so that a printed page can be followed up."""
    found = dict(shelf()[to] for to in dict.fromkeys(re.sub(r'[?#].*', '', html.unescape(x)) for x in re.findall(r'href="(https://(?:pmc|pubmed)\.ncbi\.nlm\.nih\.gov/[^"]+)"', body)) if to in shelf())
    return f'<h2 id="papers">The papers</h2>\n<ul class="references small">' + ''.join(f'<li>{words}</li>\n' for _, words in sorted(found.items())) + '</ul>' if found else ''


def others(g): return f"{(n := g['people'] - g['mine'])} who {'has' if n == 1 else 'have'} {' or '.join(g['with'])}"


def opening(c, ps, total):
    """A few sentences that answer the first questions: who has been published with it, and when the disease began."""
    if ps: return ' '.join([f"The papers read here describe {many(len(ps), 'person', 'people')} with this change in the NEFL gene, from {many(total('families'), 'family', 'families')}."] + when(ps))
    if total('people_with_it_as_second_change'): return 'The papers read here describe nobody whose main NEFL change this is. It was found beside another change.'
    if (groups := [g for g in only_together(c['name']) if g['here'] == 'no' and g['ill'] and (g['mine'] if g['with'] else g['people'])]):
        g = groups[0]; return f"Papers name this change in the NEFL gene. None that could be read here describes anyone with it one by one, but {g['paper']} reports " + (f"{many(g['mine'], 'person', 'people')} with it, together with {others(g)}: " if g['with'] else f"{many(g['people'], 'person', 'people')} together: ") + g['group'] + '.'
    if any(d['why'] == 'named in a paper' for d in c['dna']): return 'Papers name this change in the NEFL gene, but none that could be read here describes a person with it.'
    return 'No published person with this change in the NEFL gene was found. A laboratory has sent it to ClinVar as disease-causing or likely so.'


def page(c, S, ps, more, labels, papers, families, other, studies, beside):
    """One gene change. S: its rows in variant_summary, ps: the people, more: their rows in individuals."""
    total = lambda column: sum(int(s[column]) for s in S if s[column] != 'NR'); name, dna = c['name'], [d.get('dna', 'printed as ' + d.get('printed', '')) for d in c['dna']]
    several = len(c['dna']) > 1; each = lambda show, some=c['dna']: '<br>'.join(f'{show(d)}' + (f' <small>{esc(d.get("dna", ""))}</small>' if several else '') for d in some if show(d))
    look = lambda d: a(f"https://www.ncbi.nlm.nih.gov/clinvar/variation/{d['vcv']}/", cap(d['class'])) if 'vcv' in d else esc(cap(d['class']))
    also = [x for d in c['dna'] for x in d.get('also', '').split('; ') if x]; new_in = [f['de_novo'] for f in families if f['de_novo'] in ('yes', 'assumed', 'from a mosaic parent')]; fresh = len(new_in); twice = len(new_again(families))
    untested, lab = sum(p['change_assumed'] == 'yes' for p in ps), collections.Counter(m['study_kind'] for m in {(m['pmid'], m['study_kind']): m for m in studies}.values())
    out = [f'<div class="name"><div><h1>NEFL {esc(name)}</h1><p>{esc(", ".join(known(c["protein"], *[d for d in dna if d != name])))}</p>',
           f'<p class="soft small">{esc(cap(c["kind"]))}, in the {esc(c["region"])} of the protein, position {c["codon"]} of 543.{" Also printed as " + esc(", ".join(also)) + "." if also else ""}</p></div></div>',
           f'<p class="lead">{esc(opening(c, ps, total))}</p>', *[f'<p>{esc(" ".join(said))} {a(PAGE + "#/phenotypes?at=two-ways-to-have-nefl-disease", "Two ways to have NEFL disease")}</p>' for said in [both_copies(ps)] if said], *[f'<p>{"".join(a(HOME + to if to.startswith("#") else to, text) if to else esc(text) for text, to in c["cut"])}</p>' for _ in range(bool(c['cut']))], *[f'<p>{esc(" ".join(said))}</p>' for said in (behind(ps), reviewed_onset(name, ps)) if said], f'<div class="actions"><a class="button" href="{html.escape(on_page("change", name))}">Open it on the full web page, with charts and downloads</a></div>', FOR_FAMILIES, '<dl class="facts">']
    out.append(fact('People described here', many(len(ps), 'person', 'people') if ps else 'nobody', '; '.join(x for x in (f"{many(total('families'), 'family', 'families')}{RELATED if any(f['shared_ancestor'] == 'likely' for f in families) else ''}, {many(len({p['source_id'] for p in ps}), 'paper')}" if ps else '', f"{many(total('unaffected_carriers'), 'carrier')} without signs" if total('unaffected_carriers') else '', f"{total('possible_repeats')} may be the same person as another" if total('possible_repeats') else '', f'{untested} was not tested, but the paper counts this person as a carrier' if untested else '') if x)))
    together = only_together(name); apart = [g for g in together if g['here'] == 'no' and g['ill']]; ours = lambda g: g['mine'] or g['people']
    whom = lambda g: esc(g['group'] + ('' if not g['with'] else f', together with {others(g)}' if g['mine'] else f", with {' and '.join([name, *g['with']])}") + (f" ({many(ours(g), 'person', 'people')})" if g['people'] and len(apart) > 1 else ''))
    if apart: out.append(fact('Reported only as a group', many(ours(apart[0]), 'person', 'people') if len(apart) == 1 and apart[0]['people'] else f'{len(apart)} groups', '; '.join(f"{a(g['url'], g['paper'])}: {whom(g)}" for g in apart) + '. What was found is further down'))
    reviewed = total('review_people_to_2016'); year = {s['source_id']: int(s['year']) for s in data('sources')}; early = sum(p['affected'] == 'yes' and (p['source_id'] == REVIEW or year[p['source_id']] <= 2016) for p in ps)
    out.append(fact('Everyone published up to July 2016', many(reviewed, 'person', 'people') if reviewed else 'not in that count', ('in ' + many(total('review_families_to_2016'), 'family', 'families') + ', counted by ' if reviewed else 'The count is by ') + a(url(REVIEW), 'Horga 2017') + (f". Not to be added to the people here: {f'{many(early, 'person', 'people')} with signs of the disease here {'is' if early == 1 else 'are'} from papers of those years too, and ' if early else ''}newer papers can describe the same people again" if reviewed and ps else '')))
    closed = total('papers_not_readable_here'); out.append(fact('Papers we could not use', many(closed, 'more paper') if closed else 'none found', 'They report people with it, and are listed below' if closed else 'that report people with it'))
    out.append(fact('ClinVar', each(look, [d for d in c['dna'] if d['class'] != 'cannot be looked up']) or 'Cannot be looked up', f'Read {CLINVAR_READ}'))
    rare = each(lambda d: esc(cap(d.get('rare', '')))); out.append(fact('In the general population', rare or 'Cannot be looked up', f"{'Among' if all(d.get('rare', 'not seen') == 'not seen' for d in c['dna']) else 'Share of chromosomes among'} the {GNOMAD:,} people in gnomAD"))
    if c['predicted']: out.append(fact('Prediction programs', '<br>'.join(map(esc, c['predicted'])), 'PP3 speaks for disease, BP4 against it. ' + ('Near the start of the protein, a score that does not speak for disease says little. ' if c['early'] else '') + a(f'{PAGE}#/curators?at=what-prediction-programs-say', 'What this means')))
    if families: out.append(fact('New in the family (de novo)', f"{fresh} of {many(len(families), 'family', 'families')}" if fresh else 'not reported', '. '.join(words for words, said in (
        (f"<strong>{cap(count_word(twice))} of these may be the same {'person as another one' if twice == 1 else 'people as others'}, so it may be only {fresh - twice}</strong>", twice), (('The paper says' if len({f['source_id'] for f in families if f['de_novo'] in ('yes', 'assumed')}) == 1 else 'The papers say') + ' that neither parent has it, or assume' + 's' * (len({f['source_id'] for f in families if f['de_novo'] in ('yes', 'assumed')}) == 1) + ' so', set(new_in) & {'yes', 'assumed'}), ('It arose in a parent, who has it in only part of the cells (a mosaic)', 'from a mosaic parent' in new_in)) if said)))
    for source, fs in cells([f for f in families if known(f['shared_ancestor'])], 'source_id').items():
        words = f"“{esc(fs[0]['shared_ancestor_quote'])}” {a(url(source), papers[source])}"
        if fs[0]['shared_ancestor'] == 'likely': one = one_origin(); out.append(fact('Related families', f"{one['related']} of {one['families']}", f"{words}. The paper does not say which {one['related']}. {one['region']} of the {one['families']} come from one region, and it suggests that the change goes back to one founder, although it found no ancestor common to all."))
        else: out.append(fact('One shared ancestor', f"no, in {many(len(fs), 'family', 'families')}", words))
    out += [fact('Laboratory studies', many(len({m['pmid'] for m in studies}), 'paper') if studies else 'none found', esc(', '.join(f'{lab[k]} {where}' for k, where in STUDIED.items() if lab[k]))), '</dl>', *[f'<p class="note">{esc(d.get("dna") or d["printed"])}: {esc(d["note"])}</p>' for d in c['dna'] if known(d.get('note'))]]
    if ps:
        everyone = people_here()
        examined = lambda some: middle([float(p['age_at_exam_years']) for p in some if number(p['age_at_exam_years']) is not None])
        lines = [('Age when it began, years', ages), ('Age when examined, years', examined), ('Type of nerve disease', kinds), *RESULTS, ('Walking, and at what age', walks)]
        out += ['<h2>What was found</h2>', '<p class="soft">Numbers are medians, with the lowest and the highest in brackets, and n is the number of people behind them. One or two numbers stand as they are. A dash means that no paper says.</p>',
                table(['Measure', name, 'Everyone here'], [[esc(label), esc(mine), esc(show(everyone))] for label, show in lines if (mine := show(ps)) not in ('—', '')]),
                *[f'<p class="soft small">{" ".join(said)}</p>' for said in [[words for words, found in ((SPEEDS, any('speed' in label and show(ps) not in ('—', '') for label, show in lines)), (SCORES, severity(ps) != '—')) if found]] if said]]
        names = collections.Counter(p['disease'] for p in ps if p['disease'] != 'NR').most_common()
        if names: out.append('<p>What the papers call the disease, by the closest standard name: ' + '; '.join(f'{esc(name)} ({n})' for name, n in names) + '.</p>')
        signs = [[esc(sign), n['yes'] or '0', n['no'] or '0', len(ps) - n['yes'] - n['no'] or '0'] for column, sign in SIGNS if (n := collections.Counter(p[column] for p in ps))['yes'] + n['no']]
        reflexes = [(name, [f'{word} in {n}' for word in ('absent', 'reduced', 'normal', 'brisk') if (n := sum(p[column] == word for p in ps))]) for column, name in (('knee_reflexes', 'Knee reflexes'), ('ankle_reflexes', 'Ankle reflexes'))]
        reflexes = ' '.join(f"{name}: {', '.join(found)}." for name, found in reflexes if found)
        if signs or reflexes: out.append('<h2>Signs</h2>')
        if signs: out += [f'<p class="soft">{" ".join([SILENCE] + found_by_sign(ps))}</p>', table(['Sign', '>Has it', '>Said not to', '>Paper silent'], sorted(signs, key=lambda r: -int(r[1])))]
        if reflexes: out.append(f'<p>{reflexes}</p>')
        began = lambda i: next(iter(known(more[i]['age_at_onset_years'], more[i]['onset_text'])), '')
        cell = lambda x: '' if x == 'NR' else esc(x)
        first = [f"{a(url(i), name)} ({many(n, 'person', 'people')})" for i, name, n in read_first(ps)]
        out += ['<h2>The people</h2>'] + ([f'<p>These papers tell the most about them: {listed(first)}.</p>'] if first else []) + [table(['Person', 'Sex', 'Began at', '>Examined at', 'Type of nerve disease', '>Arm motor speed, m/s', '>CMTNS', 'Walks, at age', 'Country', 'Paper'], [[
            a(on_page('person', p['record_id']), p['record_id']) + (f'<br><small>{"; ".join(words)}</small>' if (words := remark(p)) else ''), cell(p['sex']), esc(began(p['record_id'])), cell(p['age_at_exam_years']), cell(p['neuropathy_group']), esc(arm_speed(p)), cell(p['cmtns']) + ' *' * (p['cmtns_version'] == 'not named'), cell(p['walking']) + (f", at {p['walking_age_years']}" if known(p['walking']) and known(p['walking_age_years']) else ''), cell(p['country']),
            a(url(p['source_id']), p['paper']) + (f' “{esc(labels[p["record_id"]])}”' if labels[p['record_id']] != 'NR' else '')] for p in ps]),
            '<p class="soft small">Ages are in years unless the paper’s words say otherwise. ' + 'A star marks a CMTNS whose version the paper does not name. ' * any(p['cmtns_version'] == 'not named' for p in ps) + 'Each name leads to everything that the paper says about that person.</p>']
        if any(whom != 'NR' for *_, whom in came_from(ps)): out += ['<h2>Where these people come from</h2>', '<p class="soft">Whom a paper looked at decides what it can find.</p>', table(['Paper', '>People here', 'Whom the paper looked at'],
            [[a(url(i), name), n, esc(cap(whom)) if whom != 'NR' else '<span class="soft">Single people or families, not a tested group</span>'] for i, name, n, whom in came_from(ps)])]
        seen, ours = [v for v in pictures() if name in v['changes']], {p['record_id'] for p in ps}
        shown = lambda v: ('' if v['sure'] else 'some of ') + ', '.join(a(on_page('person', i), i) for i in v['people'] if i in ours)
        if seen: out += ['<h2>Pictures and videos</h2>', '<p class="soft">The papers show these. Each link opens the paper at the picture.</p>', table(['Where', 'Kind', 'What can be seen', 'People with this change', 'License of the paper'],
            [[a(v['link'], v['name']) + ', ' + esc(papers[v['paper']]), esc(cap(v['kind'])), esc(v['shows']) + (f'<div class="soft">{esc(v["note"])}</div>' if v['note'] else ''), shown(v), esc(v['licence'])] for v in seen])]
        kin = [f['family_key'] for f in families if f['family_key'] in trees()]
        if kin: out += [f'<h2>Family tree{"s" if len(kin) > 1 else ""}</h2>', '<p class="soft">Squares are men, circles are women, and filled means affected. Under a symbol, +/− means one changed copy of the gene, +/+ two, and −/− none, in brackets where only the words of the paper say so. The blue number is the last part of the person’s record. '
                        + a(HOME + '#/trees?at=how-to-read-the-drawings', 'How to read the rest') + '</p>', '<div class="trees">' + ''.join(map(drawn, kin)) + '</div>']
        told = [f for f in families if known(f['de_novo_quote'], f['segregation_quote'])]
        if told: out += ['<h2>What the papers say about inheritance</h2>', table(['Family', 'New in the family', 'Goes with the disease', 'What the paper says'], [[
            a(url(f['source_id']), papers[f['source_id']]) + (f', {esc(f["family_label"])}' if f['family_label'] != 'NR' else ''), cell(f['de_novo']), cell(f['segregation']), quoted(f, 'de_novo_quote') + quoted(f, 'segregation_quote')] for f in told])]
    if together: out += ['<h2>Reported only as a group</h2>', '<p class="soft">Here a paper gives one result for several people together, so nobody can tell which of them it belongs to. These results are not in the counts and tables above.</p>', table(['Group', '>People', 'What was found', 'Paper', 'Also here one by one'], [[
        esc(cap(g['group'])) + (f'<div class="soft">With {esc(" or ".join([name, *g["with"]]))}</div>' if g['with'] else ''), (f"{g['people']:,}" if g['people'] else '') + (f'<div class="soft">{g["mine"]} with {esc(name)}</div>' if g['mine'] else ''), esc(cap(g['results'])) + ''.join(f'<div class="soft">{esc(n)}</div>' for n in g['notes']), a(g['url'], g['paper']) + (f'<div class="soft">{esc(g["read"])}</div>' if g['read'] else ''), cap(g['here']) if g['ill'] else ''] for g in together])]
    if beside: out += ['<h2>Carried beside another change</h2>', table(['Person', 'Main change', 'Paper'], [[a(on_page('person', p['record_id']), p['record_id']), a(file_name(called(p)), called(p)), a(url(p['source_id']), p['paper'])] for p in beside])]
    holds = {'people, paper not readable here': 'people, in a paper we could not use', 'counted or named only': 'names or counts it', 'counted in a review': 'a review that counts families'}
    if other: out += ['<h2>Other papers that name it</h2>', table(['Paper', 'What it holds', '>People', '>Families', 'Written as', 'Note'], [[a(url(r['source_id']) or url(r['pmid']), short(r)), esc(holds.get(r['kind'], r['kind']))] + ['' if r[k] == 'NR' else esc(r[k]) for k in ('people', 'families', 'variant_as_printed', 'note')] for r in other])]
    if studies: out += ['<h2>Laboratory studies</h2>', table(['Paper', 'Kind', 'What was used', *(['Tested to change the course'] if (some := any(not m['intervention_tested'].startswith('none') for m in studies)) else []), 'What the paper says'], [[a(url(m['pmcid']) or url(m['pmid']), short(m)), esc(m['study_kind']), esc(m['model']), *([esc(tried(m))] if some else []), quoted(m) + (f'<div class="soft">{esc(m["notes"])}</div>' if known(m['notes']) else '')] for m in studies])]
    out.append('<h2>Names and genome positions</h2>')
    for d in c['dna']:
        lines = [('DNA, NM_006158.5', d.get('dna') or f"not certain; the paper prints {d.get('printed')}"), ('Protein, NP_006149.2', c['protein']), ('Also printed as', d.get('also')), ('Genome, GRCh38', d.get('g38')), ('Genome, GRCh37', d.get('g37')), ('SPDI', d.get('spdi')), ('dbSNP', d.get('rs')), ('ClinVar', d.get('vcv') and f"VCV{d['vcv'].zfill(9)}"), ('Note', d.get('note'))]
        out.append('<dl class="said">' + ''.join(f'<dt>{k}</dt><dd>{esc(v)}</dd>' for k, v in lines if known(v)) + '</dl>')
        if known(d.get('spdi')): out.append('<p>See it in the UCSC Genome Browser: ' + ' or '.join(a(browser(b, *letters(d[k])), t) for b, k, t in (('hg38', 'g38', 'GRCh38'), ('hg19', 'g37', 'GRCh37'))) + '.</p>')
    return '\n'.join([*out, references('\n'.join(out))])


def build():
    """Every file for docs/change/, by name, except the fonts."""
    C, S, more = changes(), {s['variant_id']: s for s in data('variant_summary')}, {p['record_id']: p for p in data('individuals')}
    people, papers = cells([p | {'change': called(p)} for p in people_here()], 'change'), {s['source_id']: short(s) for s in data('sources')}
    families, studies, literature = cells(data('families'), 'variant_id'), cells(data('models_and_therapies'), 'variant_id'), [r for r in data('variant_literature') if r['kind'] not in ('people here', 'laboratory study', 'second change of a person here')]
    labels, out, listed = {i: p['individual_label'] for i, p in more.items()}, {}, []
    for name, c in C.items():
        ids = [d['id'] for d in c['dna']]; mine = [S[i] for i in ids]; ps = sorted(people.get(name, []), key=lambda p: (p['paper'], p['source_id'], int(p['record_id'].rsplit('-', 1)[1])))
        beside = [p for p in people_here() if more[p['record_id']]['second_variant_id'] in ids]
        dna = ', '.join(d.get('dna', '') or 'printed as ' + d['printed'] for d in c['dna'] if d.get('dna') != name); full = ', '.join(known(c['protein'], dna)); long = f'{name} ({full})' if full else name
        title, any_ = f"NEFL {', '.join(known(name, c['protein'], dna))}: published people and evidence", lambda column, *no: any(p[column] not in ('NR', '0', *no) for p in ps)
        holds = [words for words, there in (('when the disease began', any_('onset_group')), ('nerve tests', any_('nerve_studies')), ('how they walk', any_('walking')), ('laboratory studies', any(studies.get(i) for i in ids)), ("ClinVar's class", True)) if there]
        about = f"{many(len(ps), 'person', 'people')} with the NEFL gene change {long} in published papers on Charcot-Marie-Tooth disease type 2E and 1F: {', '.join(holds)}, and a link to every paper." if ps else \
            f"The NEFL gene change {long}: " + ('the papers that name it, ' if any(d['why'] != 'ClinVar only' for d in c['dna']) else 'no published person was found. ') + "ClinVar's class, how rare it is, and its other names and genome positions."
        out[file_name(name)] = frame(file_name(name), title, about, page(c, mine, ps, more, labels, papers, [f for i in ids for f in families.get(i, [])], [r for r in literature if r['variant_id'] in ids], sorted((m for i in ids for m in studies.get(i, [])), key=lambda m: (m['study_kind'], m['year'])), beside), name)
        listed.append([a(file_name(name), name), esc(dna), esc(c['kind']), len(ps) or '', sum(int(s['families']) for s in mine) or '', '<br>'.join(esc(cap(d['class'])) for d in c['dna'])])
    out['index.html'] = frame('index.html', 'Every NEFL gene change on record: published people and evidence', f'A page for each of {len(S)} changes in the NEFL gene (Charcot-Marie-Tooth disease type 2E and 1F): who has been published with it, what was found, and what ClinVar says.',
        f'<h1>Every NEFL change on record</h1>\n<p class="lead">A plain page for each of the {len(S)} changes that papers or ClinVar name, in order along the protein. {cap(count_word(sum(len(c['dna']) > 1 for c in C.values())))} pages hold two or more changes of the DNA that alter the protein in the same way.</p>\n'
        + table(['Change', 'DNA, NM_006158.5', 'Kind', '>People here', '>Families', f'ClinVar, read {CLINVAR_READ}'], [r for _, r in sorted(zip(((c['codon'], n) for n, c in C.items()), listed), key=lambda x: x[0])], lines=True))
    style = open(os.path.join(ROOT, 'tools', 'page', 'style.css'), encoding='utf-8').read()
    for mark, font in (('__LATIN__', FONTS[0]), ('__LATIN_EXT__', FONTS[1])): style = style.replace(f'data:font/woff2;base64,{mark}', font)
    return out | {'page.css': style + STYLE.replace('system-ui,', 'inherit,system-ui,') + '\n'}


def sitemap(pages):
    day = json.load(open(os.path.join(ROOT, 'datapackage.json'), encoding='utf-8'))['created'][:10]
    places = ['', 'review.html'] + ['change/' + (n if n != 'index.html' else '') for n in sorted(pages) if n.endswith('.html')]
    return '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'<url><loc>{PAGE}{p}</loc><lastmod>{day}</lastmod></url>\n' for p in places) + '</urlset>\n'


if __name__ == '__main__':
    pages = build(); shutil.rmtree(FOLDER, ignore_errors=True); os.makedirs(FOLDER)
    for name, text in pages.items():
        with open(os.path.join(FOLDER, name), 'w', encoding='utf-8') as f: f.write(text)
    for name in FONTS: shutil.copyfile(os.path.join(ROOT, 'tools', 'page', 'fonts', name), os.path.join(FOLDER, name))
    with open(os.path.join(ROOT, 'docs', 'sitemap.xml'), 'w', encoding='utf-8') as f: f.write(sitemap(pages))
    print(f'docs/change/: {len(pages) - 2} pages and a list of them, {sum(len(t.encode()) for t in pages.values()) // 1024} KB')
