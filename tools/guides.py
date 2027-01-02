"""The numbers in the written guides. check.py uses this to see that each one is the number in the data.

pieces() gives, for each guide, the pieces of text that hold a number, with the number worked out from the data. TOLD holds the pieces whose
numbers the data cannot give, such as how many papers a search returned. A guide passes if every piece stands in it word for word, and if no
other number is left in it apart from dates, versions, names of changes and IDs of papers.
"""
import collections, json, os, re, statistics, subprocess, sys
import answer_chart as own
import answer_how_many as size
import answer_names as names
import answer_one_copy as one
import answer_tried
import trial
import answer_walking as walking
import make_list
from add_answers import MAKER
from common import AGAIN, FURTHER, GNOMAD, GNOMAD_READ, JULIA, QUOTES, ROOT, SEARCHED_ON, SENTENCES, VALUES, by_people, checked as by_fact, counted, data, number, read, read_in, tally, well_read, word
from answer_over_time import over_time
from make_figures import dated, measured_rows, young
from make_page import cards
from make_questions import asked as quick_check
from make_phenopackets import packets
from make_reading_list import references
from make_summaries import CLINVAR_READ, PUBMED, counting, figures, judged, listed, most_studied, not_studied, people_here, review, uncited, ways

Word = lambda n: word(n).capitalize()
REFERENCE = {'family': ('PMC6859411', 'PMC13033916'), 'kim': ('PMC8830812',), 'prose': ('PMC5580821',), 'parsed': ('32979786',)}   # the papers in accuracy/gold/
THIRD = ('a table of 23 European studies in PMC8329958', 'a table of earlier studies in PMC9312503', 'the search for counts of CMT', 'cited by PMC4870185')   # how the third search found the papers that were on no list
LATEST = 'the remarks of the entries in ClinVar'   # and how the papers of 1 January 2027 were found
RANGE = 'Less than half as many, or nearly three times as many, would fit these counts too.'   # tools/answer_how_many.py says the same, and stops the build when it is no longer so


def gold(name):
    """The numbers that a script in accuracy/gold/ prints, in order."""
    script = os.path.join(ROOT, 'accuracy', 'gold', name, 'score.py')
    return [int(x) for x in re.findall(r'\b\d+\b', subprocess.run([sys.executable, script], capture_output=True, text=True, check=True).stdout)]


def begun(change):
    """The ages when it began in the people with a change, where the paper prints a single age."""
    return [float(p['onset_min_years']) for p in people_here() if p['protein_change'] == change and p['onset_known_as'] == 'one age']


def known_begun(change):
    """Of the people with a change: all, those with a single age, those with an age or a range that ends by age two, those with only a word, and those
    without an age. Then how many of the single ages are of a neuropathy alone."""
    ps = [p for p in people_here() if p['protein_change'] == change]; one, _, word_, none = ways(ps)
    return len(ps), one, sum(p['onset_known_as'] in ('one age', 'range') and float(p['onset_max_years']) <= 2 for p in ps), word_, none, sum(p['onset_known_as'] == 'one age' and p['onset_is_of'] == 'a neuropathy' for p in ps)


def filmed():
    """What the video on the web page says or shows, worked out from the data as they are now. maps/video.csv has it as it was filmed."""
    (carried, bare), n98s, t88p = not_studied(), begun('N98S'), begun('T88P'); yes = lambda x: 'yes' if x else 'no'
    other = sum(p['protein_change'] == 'T88P' and p['onset_known_as'] == 'one age' and 'spastic paraplegia' in p['onset_is_of'] for p in people_here())
    return {'people': len(people_here()), 'papers that describe them': len({r['source_id'] for r in data('individuals')}),
            'N98S usually starts by age two': yes(sum(age <= 2 for age in n98s) > len(n98s) / 2), 'T88P starts closer to fifty': yes(45 <= statistics.median(t88p) <= 55), 'T88P often looks different: mostly spastic paraplegia': yes(other > len(t88p) / 2),
            'about half of the changes have no laboratory study': yes(.4 <= len(bare) / len(carried) <= .6),
            'people with N98S': sum(p['protein_change'] == 'N98S' for p in people_here()), 'changes that people carry': len(carried), 'of these, without a laboratory study': len(bare),
            'changes on record': len(data('variants')), 'family trees': len({t['family_key'] for t in data('family_trees')}),
            'facts checked by a person': by_people()['facts']}


def pieces():
    rows, people, sources, families = data('individuals'), people_here(), data('sources'), data('families')
    nerves, scores, strength, imaging, cohorts, studies = (data(t) for t in ('electrophysiology', 'scores', 'strength', 'imaging', 'cohorts', 'models_and_therapies'))
    variants, pairs = data('variants'), data('duplicates')
    closed, looked, second = (read('screening', f) for f in ('not-included.csv', 'screened.csv', 'second-search.csv'))
    for_trial = {s['m']['measure']: s for s in trial.summary()}; asked_for = [s for s in for_trial.values() if s['m']['named_there'] == 'yes']; no_value = word(sum(not s['people'] for s in asked_for)); again_ = len(set().union(*(s['again'] for s in for_trial.values())))   # what a trial would measure
    count = collections.Counter; tests = answer_tried.counted(); came = count(t.result for t in tests)
    quick = {(q['about'], q['says']) for q in quick_check()['questions']}; by_hand, person_says = {k: v for k, v in by_fact().items() if k in quick}, by_people(); verdicts = count(by_hand.values()); off = verdicts['wrong']; sure = off + verdicts['right']   # what people said in the quick check, each fact once
    z, off = 1.96, off / sure; most = 100 * (off + z * z / 2 / sure + z * (off * (1 - off) / sure + (z / 2 / sure) ** 2) ** .5) / (1 + z * z / sure)   # the upper end of the 95% Wilson range
    P, maybe, papers = len(people), sum(p['possible_repeat'] == 'yes' for p in people), len({r['source_id'] for r in rows})
    kim = next(s for s in sources if s['source_id'] == 'PMC8830812')
    T, (young_all, young_one, young_two, young_word, young_none, _), (late_all, late_one, *_, late_alone) = tally(), known_begun('N98S'), known_begun('T88P')
    now, now_in = count(p['protein_change'] for p in people), count(p['source_id'] for p in people)
    here, bare = not_studied()
    famous, on_famous, lab = most_studied()
    unsettled = [s for s in here if s['clinvar_class'].startswith(('Uncertain', 'Conflicting', 'not in', 'listed', 'NR'))]
    one_paper = max(count(p['source_id'] for p in people if p['protein_change'] == 'T88P').values())
    measured = dict(measured_rows()[0]); again = measured['Examined more than once, with results']
    reviewed, reviewed_families, early = review()
    reviewed_young = next(r['onset_by_age_3'] for r in data('published_counts') if r['protein_short'] == 'N98S')
    in_review = {r['protein_short']: int(r['people_in_families']) + int(r['people_without_affected_relatives']) for r in data('published_counts') if number(r['people_in_families']) is not None}
    why = count(r['status'] for r in closed); licences = [s['license'] for s in sources if s['license'].startswith('CC')]
    paid, fixed = sum('NC' in x for x in licences), sum('NC' in x and 'ND' in x for x in licences)
    only_drawn = {r['record_id'] for r in rows if r['read_from_tree'] == 'whole row'}
    by_reference = sum(p['source_id'] in sum(REFERENCE.values(), ()) and p['record_id'] not in only_drawn for p in people); third = P - by_reference - len(only_drawn)
    trees, seen, groups = data('family_trees'), data('pictures'), data('group_results'); in_trees = lambda some: sum(int(t['people']) for t in some)
    drawn = lambda state: [t for t in trees if t['affected'] == state]; known = lambda some: in_trees(t for t in some if t['carries_change'] in ('yes', 'no'))
    assert all(t['carries_change'] == 'yes' for t in drawn('yes') if t['carries_change'] != 'NR')   # README says so
    lacking = sum(s['supplement'].startswith('not read') for s in sources); from_charts = sum(g['read_from'].startswith('Figure') for g in groups)
    still, films = figures(seen); one_tree = len({t['family_key'] for t in trees})
    filled = lambda c: f'{100 * sum(r[c] != "NR" for r in rows if counted(r)) / P:.0f}%'
    told = {r['record_id'] for t in ('phenotypes', 'electrophysiology', 'scores', 'strength') for r in data(t)}
    little = [p for p in people if p['onset_group'] == p['age_at_exam_years'] == 'NR' and p['record_id'] not in told]
    wordings = {(r['field'], r['wording']): r['hpo_id'] for r in read('tools', 'maps', 'phenotype_map.csv')}
    brought = count(m[1] for r in looked if (m := re.match(r'Reversed on (\S+):', r['note'])))   # papers that the first screen had excluded, by the day on which they were brought back
    forward, back, late = sum(r['decision'] != 'exclude' for r in looked), sum(brought.values()), brought['2026-12-29']
    of_23, others = [r for r in second if r['found_by'] == THIRD[0]], [r for r in second if r['found_by'] in THIRD[1:]]; newest = [r for r in second if r['found_by'] == LATEST]; second = [r for r in second if r['found_by'] not in (*THIRD, LATEST)]   # the later searches are listed there too
    shorter = [sum(f'a table in {i}' in c['read_from'] for c in cohorts) for i in ('PMC9312503', 'PMC4516002')]; countries = len(size.places()) - 2   # two shorter tables of earlier studies, and the places of the calculator without the European Union and the world
    result, found = count(r['result'] for r in second), count(s['found_in'] for s in sources)
    went = {r['id'] for r in looked if r['decision'] != 'exclude'}; tongue = {r['pmid'] for r in looked if r['reason'] == 'language'}
    how_found = lambda p: 'first' if {p.get('source_id'), p.get('id'), p['pmid'], p['pmcid']} & went else 'language' if p['pmid'] in tongue else 'second'; used, unused = count(map(how_found, sources)), count(map(how_found, closed))
    revived = sum(how_found(s) == 'first' and s['found_in'] == 'third search' for s in sources)   # papers in use that the first screen had excluded, and the third search brought back
    with_people = count(s['found_in'] for s in sources if s['source_id'] in {r['source_id'] for r in rows})
    late_rows = [r for r in rows if next(s['found_in'] for s in sources if s['source_id'] == r['source_id']) == 'second search']
    log = read('accuracy', 'adjudication-log.csv'); apart = [d for d in log if not d['why'].startswith('from the supplementary file')]; differed = lambda column: len({d['record_id'] for d in apart if d['field'] == column})   # both readings had what a supplement says: there the first column holds the value before
    blank = sum('NR' in (d['pass_a'].strip(), d['pass_b'].strip()) for d in apart if d['field'] == 'inheritance_reported')
    why_here = count(v['why_listed'] for v in data('variant_summary'))
    agreed = count(e['agreement'].split()[0] for e in nerves)
    repeats, both = sum(not counted(r) for r in rows), sum(d['judged'] == 'twice' for d in pairs)
    abstracts = sum(m['evidence_source'] == 'abstract' for m in studies)
    from_pmc = sum(s['full_text_source'] == 'PMC XML' for s in sources)
    package = json.load(open(os.path.join(ROOT, 'datapackage.json'), encoding='utf-8'))
    files = packets().values(); calls = [(x['id'], g) for x in files for g in x['interpretations'][0]['diagnosis']['genomicInterpretations']]
    named = [(who, g['variantInterpretation']['variationDescriptor']) for who, g in calls if 'variantInterpretation' in g]; stated = sum('allelicState' in d for _, d in named)
    taken = lambda how: len({who for who, g in calls if g['interpretationStatus'] == how}); placed = {who for who, d in named if 'vcfRecord' in d}
    another = [x for x in files if 'not when a nerve disease did.' in x['interpretations'][0]['summary']]; undatable = [x for x in another if 'onset' not in x['diseases'][0]]
    ill = [p for p in people if p['disease'] != 'NR']; called = count(p['disease_id'].split(':')[-1] if p['disease_id'].startswith('OMIM') else p['disease'] for p in ill)
    walks, steps = sum(p['walking'] != 'NR' for p in people), data('walking'); scale = sum(w['known_from'] == 'FDS' for w in steps)
    # Hearing loss by its main name alone, in the table of signs and in the files for genetics software, and with every narrower name. That is a trap for anyone who counts by name.
    has = lambda sign: len({p['record_id'] for p in people} & {r['record_id'] for r in data('phenotypes') if r['hpo_label'] == sign and r['status'] == 'present'})
    hears, main = 'hearing impairment', 'Hearing impairment'; heard = [r for r in data('phenotypes') if hears in r['hpo_label'].lower() and r['status'] == 'present']; deaf = {p['record_id'] for p in people} & {r['record_id'] for r in heard}
    by_name = len(deaf & {r['record_id'] for r in heard if r['hpo_label'] == main}); in_files = sum(any(s['type']['label'] == main and not s.get('excluded') for s in x.get('phenotypicFeatures', [])) for x in files)
    assert deaf == {p['record_id'] for p in people if p['hearing_loss'] == 'yes'}, 'the guides say that hearing_loss has the same people as the names do'
    vague = [p['record_id'] for p in people for value in p.values() if value == 'in words or a range']; silent = word(well_read()['silent'])
    asked = count(r['judged'] for r in read('accuracy', 'statement-check.csv')); doubted = read('accuracy', 'value-check.csv'); unseen = sum(any(w in r['decision'] for w in ('family tree', 'supplement', 'a later paper')) for r in doubted)
    unnamed = sum(s['version_printed'] == 'not named' for s in scores); timed = [p for p in people if number(p['median_motor_velocity_m_s']) is not None and not young(p)]; undated = sum(not dated(p) for p in timed)
    quoted = [(read_in(row)[0], row[c]) for table, columns in QUOTES.items() for row in data(table) for c in columns if row[c] not in ('', 'NR')]
    outside = {s['source_id'] for s in sources if s['full_text_source'] != 'PMC XML'}; elsewhere = sum(i in outside for i, _ in quoted)
    spots = data('quote_places'); exact = sum(':~:text=' in r['link'] for r in spots)
    caught, missed, _ = judged(); swaps = sum(v['alphamissense'] != 'NR' for v in variants)
    longer = lambda test: f'{over_time()[test]["apart"][0]:.0f}'   # of 100 pairs of people from different families
    in_30, past_30 = (walking.seen(walking.groups()['main'], walking.CHAIR, *years) for years in ((0, 30), (30, 200))); aided = walking.seen(walking.groups()['main'], walking.AID, 0, 30); soon = walking.soon('main', 2)   # who depended on a wheelchair in the largest study, and of how many
    cmt, looked_up, day = data('cmt_counts'), read('tools', 'maps', 'gnomad.csv'), GNOMAD_READ.removesuffix(' 2026'); absent = sum({g['exomes_alleles'], g['genomes_alleles']} <= {'0', 'NR'} for g in looked_up); at_home, in_eu, in_korea = (size.about(size.expected(p)[0]) for p in ('United States', 'European Union', 'South Korea'))
    with_nefl = lambda region: f'{sum(g.k for g in size.tested(region))} of {sum(g.n for g in size.tested(region)):,}'; share_of = lambda region: f'({100 * size.shares(region)[0]:.1f}%)'
    tried, E = names.searches(), 'Europe PMC'; no_text = set(names.papers()) - tried[E, 'NEFL'].found; only_file = names.ONLY_IN_A_FILE; two_cut, one_cut = one.some('two', True), one.some('one', True); nobody, rated = uncited(); entries = read('tools', 'maps', 'clinvar_open.csv')   # for the three parts that came with 0.32.0
    checked = make_list.lists()['N98S']; reports, hard = len({l['record_id'] for l in checked}), sum(l['why'] != '' for l in checked)   # the checking list for N98S, and the one for everyone
    every = make_list.everyone(); weighed, quoting, twice = sum(l['why'] != '' for l in every), sum(l['words'] != '' for l in every), sum(not l['words'] and l['columns'] != 'sex' and 'inheritance_group' not in l['columns'] for l in every); child = sum(not l['words'] and l['columns'] == 'sex' for l in every)
    f, c, k, r, t = (gold(name) for name in ('family', 'cohort', 'kim', 'prose', 'parsed')); answers = [x[4] for x in own.short_answers()]
    return {
        'README.md': [f'names {len(asked_for)} kinds of measure. For {no_value} of them, the {len({p["source_id"] for p in data("individuals")})} papers read here have no value for anyone with an NEFL change. Strength ({len(for_trial["strength"]["people"])} people) and nerve responses ({len(for_trial["nerves"]["people"])} people) are the only ones', f'only {word(again_)} people were tested again after a year or more.',
            by_people()['says'], f'Of {len(tests)} papers, {came["helped"]} report that it helped, {came["in part"]} that it helped in part, and {came["did not help"]} that it did not.', f'helped in all {word(sum(t.idea == "copy" for t in tests))} papers that tried it.', f'A link opens the paper, in {sum(":~:text=" in l["link"] for l in every):,} of the {len(every):,} lines at the exact words. It starts with the {reports} reports of people with N98S, {len(checked)} lines for one sitting.', f'[short answers to {word(len(answers))} common questions](summaries/OWN_CHART.md)', f'The last search for new papers was on {SEARCHED_ON}.', f'[Donate to Team Julia]({JULIA})',
            by_people()['unread'],
            f'{len(rows)} records from {papers} papers. {Word(T["repeats"])} of them repeat someone from another paper, which leaves {P} people with {len(here)} different NEFL changes: {T["with signs"]} with signs of the disease, {T["without signs"]} without, and {word(T["health not known"])} whose health the paper does not know. {Word(maybe)} of the {P} may be repeats too. The count is {P - maybe} if all of them are, and [LIMITATIONS.md](LIMITATIONS.md) (5) has it by every rule.',
            f'A review of 2017 counted {in_review["N98S"]} people with N98S, some of them the same, and the disease began by age 3 in {reviewed_young}.',
            f'In {longer("fds")} of 100 such pairs, the one who has had the disease for longer has the worse disability score, and in {longer("median_motor_velocity_m_s")} the slower median nerve.',
            f'None of the {in_30[1]} seen in their first 30 years with the disease did, and {past_30[0]} of the {past_30[1]} seen later did.', f'{aided[0]} of those {aided[1]} already used one.', f'about {soon[0]:.0f} of 100 people who walk without an aid (95% range {soon[1]:.0f} to {soon[2]:.0f}) would begin to need one within two years.',
            f'how {walks} of them walk', f'{PUBMED["papers"]} papers describe the {len(ill)} affected people. A search of PubMed for "CMT2E" finds {word(PUBMED["CMT2E"])} of them, and one for "NEFL" finds {PUBMED["NEFL"]}.',
            f'is type 2E for {called["607684"]} people, type 1F for {called["607734"]}, dominant intermediate G for {called["617882"]} and hereditary spastic paraplegia for {called["hereditary spastic paraplegia"]}.',
            f'[all {len(references())} as one file]', f'compares {len(quoted) - elsewhere:,} of the {len(quoted):,} quotes with them', f'The other {elsewhere} quotes come from {word(len(sources) - from_pmc)} papers that', f'There are also {len(cards())} cards on',
            f'{len(nerves):,} nerve test results, {len(scores)} severity scores, {len(strength)} muscle strength grades and {len(imaging):,} MRI measurements',
            f'{one_tree} family trees with {in_trees(trees)} people in them', f'links to {still} figures and {word(films)} video in the papers',
            f'In the family trees, all {sum(int(f["affected_relatives_with_it"]) for f in families if f["family_tree"] != "NR")} affected relatives with a known result carry the change.', f'in {word(sum(f["segregation"] == "no" and f["family_tree"] == "NR" for f in families))} families without a tree the change does not go with the disease', f'of the {in_trees(drawn("no"))} people drawn as well, only {known(drawn("no"))} have a known result.',
            f'{len(variants)} NEFL changes: {len(variants) - why_here["ClinVar only"]} that papers name, and {why_here["ClinVar only"]} that only ClinVar lists as disease-causing.', f'{len(cohorts)} groups of patients who were tested', f'{len(studies)} laboratory entries from {lab} papers, one for each change',
            f'The {swaps} that swap one building block of the protein for another also have the scores of two', f'ClinVar lists {len(caught + missed)} changes of one building block as disease-causing or likely so. For the {len(caught)} from position {caught[0]["codon"]} on, the scores', f'For {listed([v["protein_short"] for v in missed])}, [neither does]',
            f'Of the {young_all} people with the change N98S, {young_two} have an age or a range that puts the beginning by age two, and {word(young_word)} more began in infancy. For the other {young_none} the papers do not say.',
            f'the first signs came at about {statistics.median(begun("T88P")):.0f}, in the {late_one} of {late_all} people whose age is given. But {one_paper} of the {late_all} come from one paper', f'only {late_alone} of the {late_one} ages are given for a nerve disease alone.',
            f'That is {len(bare)} of the {len(here)}, carried by {sum(int(s["people"]) for s in bare)} people. Of the {lab} laboratory papers, {on_famous} look at {listed(famous, " or ")}.',
            f'That is {len(unsettled)} of the {len(here)}, carried by {sum(int(s["people"]) for s in unsettled)} people.',
            f'{Word(again)} people were examined more than once with results, {word(measured["MRI of leg muscles or nerves, measured"])} had a measured MRI, and {word(measured["Blood neurofilament light"])} have a printed blood neurofilament value.',
            f'In Europe {with_nefl(size.EUROPE)} people and families had one {share_of(size.EUROPE)}, and in East Asia {with_nefl(size.ASIA)} {share_of(size.ASIA)}.',
            f'{len(cmt)} published counts of how many people in one place have CMT of any type', f'gives roughly {at_home} people in the United States and {in_eu} in the European Union. {RANGE}', f'[how many people may have CMT2E, for {countries} countries]', f'In South Korea it gives {in_korea}, and {size.found()["South Korea"][0]} are already known from these papers,', f'gnomAD on {day}, and ClinVar again on {CLINVAR_READ}.', f'are those of [Genebass](https://app.genebass.org), read on {one.READ_ON}.',
            f'All {one.heads(two_cut)} people on record with both cut short are ill. About one person in {round(one.one_in(one.carriers(), GNOMAD), -2):,.0f} has only one such copy', f'But {word(one.heads(one_cut))} people with only one are ill',
            f'In full texts "NEFL" finds {len(tried[E, "NEFL"].found)}, and {word(len(only_file))} of the other {word(len(no_text))} name the gene only in an extra file. The people go by {len(names.called())} names:', f'For {nobody} of the {rated} that laboratories have rated, no entry there cites a paper that describes the people here.',
            f'Then {third} of the {P} people were read a third time by a stronger model that was not shown the results, and {by_reference} were compared', f'The other {len(only_drawn)} are only in family trees',
            f'It called {asked["wrong"]} wrong, and they are corrected. None of those gave a person a wrong gene change, sex, age, sign or test result, but {silent} said that a paper does not give', f'compared {SENTENCES[0]:,} sentences made from it with the papers', f'{SENTENCES[1]} mistakes had been hidden in the list. It caught {SENTENCES[2]}.',
            f'gaps and took back {FURTHER} values that said more than their paper. Of the last {VALUES[0]:,} values none was wrong.', f'and {word(sum(f.endswith(".py") for f in os.listdir(os.path.join(ROOT, "examples"))) - 1)} that work out an answer for a second time',
            f'A 2017 review counted {reviewed} people published up to July 2016. This dataset has only {early} of the people published in those years',
            f'and {P - early} from later papers. [The {len(closed)} papers that belong here',
            f'{len(licences)} have a Creative Commons license, of which {paid} forbid commercial use and {fixed} of those also forbid changed versions. The other {len(sources) - len(licences)} have a notice', f'**{why["excluded on rights grounds"]} papers were left out for rights reasons'],
        'LIMITATIONS.md': [
            by_people()['says'],
            f'`verified` is `no` on all {sum(r["verified"] == "no" for r in rows)} rows,', '(32979786-3)', *[f'| {words} | {n} |' for words, n in counting()], f'{P - maybe} to {P} shows what the rule does to the count.',
            f'counts {kim["individuals_reported"]} patients, and {kim["individuals_extracted"]} records are from it. Its table of signs has all {kim["individuals_reported"]}.',
            f'A 2017 review counted {reviewed} people published up to July 2016, in {reviewed_families} families if each', f'This dataset has {early} people of those years, from the review itself or from papers that may be reused, and {P - early} from later papers.',
            f'{len(closed)} papers that belong here could not be used: {why["subscription only"]} are behind a subscription and {why["excluded on rights grounds"]} were left out for rights reasons', f'{Word(sum(r["nefl_people"] == "none" for r in closed))} of the {len(closed)} only tell of groups in which nobody had a change', f'For {word(sum("a table in" in c["read_from"] for c in cohorts))} groups the number comes from a table in another paper', f'from gnomAD on {day}, and from ClinVar on {CLINVAR_READ}, and they change.',
            f'P22S has {in_review["P22S"]} people in the 2017 review and {now["P22S"]} here. L268P has {in_review["L268P"]} there and {now["L268P"]} here.',
            f'for the {P} people:',
            f'| sex | {filled("sex")} |', f'| age when examined | {filled("age_at_exam_years")} |', f'| whether the change is new, or how it is passed on | {100 * sum(p["inheritance_group"] not in ("NR", "isolated case") for p in people) / P:.0f}% |', f'| age when it began, as a number | {filled("age_at_onset_years")} |',
            f'| type of neuropathy | {filled("neuropathy_type_reported")} |', f'| one or two copies changed | {filled("zygosity")} |', f'| brain or spinal cord | {filled("cns_involvement")} |',
            f'| hearing | {100 * sum(p["hearing_loss"] != "NR" for p in people) / P:.0f}% |', f'| walking | {100 * walks / P:.0f}% |', f'| ancestry | {filled("ancestry")} |',
            f'{len(little)} people are known by little more than their change', f'{len(only_drawn)} of them are only in a family tree, where a filled symbol', f'{sum(r["affected"] == "no" for r in people)} people here do, and in the tree', f'the disease can begin at {max(float(r["age_at_onset_years"]) for r in rows if number(r["age_at_onset_years"]) is not None):.0f}.', f'{lacking} papers have a supplement that their open copy lacks',
            f'Of the {in_trees(drawn("no"))} people drawn as well, {known(drawn("no"))} have a known result.', f'Two papers supply {sum(n for _, n in now_in.most_common(2))} of the {P} people',
            f'{again} people were examined more than once with results.', f'The {found["second search"]} papers of the second search and the {word(found["third search"])} of the third', f'{why["excluded on rights grounds"]} papers were left out under this rule', f'12 of the {why["excluded on rights grounds"]} had been read for early versions',
            f'{sum(i == "not coded" for i in wordings.values())} of the {len(wordings):,} wordings have no standard name', f'It has {len(studies)} entries from {lab} papers, one for each change and kind of model in a paper, so entries are not studies. {abstracts} of them were read from the abstract alone.', f'found {asked["wrong"]} wrong, most of them about groups or in notes'],
        'METHODS.md': [f'the names of these measures in the {answer_tried.with_people()} papers with people', by_people()['says'], f'It also looked through the {answer_tried.with_people()} papers with people for a medicine', f'holds on all {len(rows)} records, in {len(every):,} lines', f'has the {len(checked)} lines on the {reports} reports of people with this change', f'which is so for {weighed} lines, {hard} of them on people with N98S', f'both gave the same numbers for all {own.AGREED[1]:,} charts with everyone in them, and for {own.AGREED[2]:,} with only some people or without one paper.',
            f"asks the page {len(read('tools', 'maps', 'questions.csv')):,} questions ([the list](tools/maps/questions.csv))",
            f'The 95% ranges were last tried in version {own.TRIED[3]}, on {own.TRIED[0]} comparisons drawn at random, with the results dealt out again among the families. On average they held the right answer in {own.TRIED[1]} of 100 tries, and in the worst of them in {own.TRIED[2]}.', f'The last search for new papers was on {SEARCHED_ON}.', f'asks about {len(quick_check()["questions"])} facts, one at a time', f'{quick_check()["facts_that_fit_the_rule"]:,} facts fit that rule', 
            f'has the {len(doubted)} that they questioned, and what was decided.', f'It returned {len(looked)} records.', f'{forward - back} went forward and {len(looked) - forward + back} did not.', f'the full text of 371 of the {len(looked) - forward + back} papers that had been excluded',
            f'**{Word(back - late)} of them belonged after all**, which makes {forward - late} papers that went forward', f'The second search turned up {len(second)} papers.', f'{Word(late)} more papers belong here after all, which makes {forward} that went forward', f'So it gave the number for {word(sum("a table in PMC8329958" in c["read_from"] for c in cohorts))} other groups', f'{Word(len(of_23))} papers in that table were on no list here before.', f'gave the number for {word(shorter[0] + shorter[1])} more groups, {word(shorter[0])} in PMC9312503 and {word(shorter[1])} in the supplement of PMC4516002.', f'led to {word(len(others))} more papers that were on no list.', 
            f'{found["second search"]} are used, {result["cannot be used"]} belong here but could not be used, {result["frequency added"]} gave a frequency, and {result["not used"]} had nothing to add.',
            f'| **Used** | **{len(sources)}** |', f'| with people described one by one | {papers} |', f'| with numbers only, or with NEFL changes only named | {len(sources) - papers} |', f'| **Belong here but could not be used** | **{len(closed)}** |',
            f'| behind a subscription | {why["subscription only"]} |', f'| left out for rights reasons | {why["excluded on rights grounds"]} |', f'| a preprint of a paper that is used (2), or a thesis (1) | {why["preprint or thesis"]} |',
            f'| the supplement that holds the person could not be reached | {why["supplement not reached"]} |', f'| not online | {why["not online"]} |',
            f'| Went forward from the first search ({forward}) | {used["first"]} | {unused["first"]} |', f'| Found only by a later search | {used["second"]} | {unused["second"]} |', f'| Set aside at first for their language | {used["language"]} | {unused["language"]} |',
            f'{len({m["pmid"] for m in studies} & {r["pmid"] for r in looked})} of the {lab} came up in the first search', f'{word(len(newest)).capitalize()} of these papers belong here and were on no list. {word(sum(r["result"] == "cannot be used" for r in newest)).capitalize()} tested patients, but are behind a subscription, and their abstracts do not name NEFL. {word(sum(r["result"] == "laboratory entry added" for r in newest)).capitalize()} are laboratory studies ([section 6](#6-the-other-tables)).',
            f'The terms of the {from_pmc} papers taken from PubMed Central', f'The terms of the other {len(sources) - from_pmc} were read on the page', f'PubMed marks none of the {len(sources)} papers as retracted.',
            f'Of the {len(sources)} papers, {len(licences)} have a Creative Commons license: {len(licences) - paid} allow any use with credit, and {paid} forbid commercial use, of which {fixed} also forbid changed versions. The other {len(sources) - len(licences)} have',
            f'| First search, with people described one by one | {with_people["first search"]} | In full, twice, except two papers of which the first two readings covered the supplementary tables and the passages that name NEFL (PMC11043192 and PMC13227709). Then 36 were read a third time, those two among them, and {len(sum(REFERENCE.values(), ()))} were compared with a separate reference |',
            f'| First search, without such people | {found["first search"] - with_people["first search"]} | In full, 6 of them twice. The other {found["first search"] - with_people["first search"] - 6} were first searched',
            f'| Second search, with people described one by one | {with_people["second search"]} |', f'| Second search, without such people | {found["second search"] - with_people["second search"]} |', f'| Third search, without such people | {found["third search"]} |', f'{Word(back - late + revived)} of the {used["first"]} had first been set aside. The second search brought back {word(back - late)} of them, and the third search {word(revived)}.', f'section 4 has {found["first search"]} papers from the first search, {found["second search"]} from the second and {found["third search"]} from the third.',
            f'It covered {papers - len(sum(REFERENCE.values(), ()))} of the {papers} papers with people. The people in the other {len(sum(REFERENCE.values(), ()))} were compared', f'The {word(result["people added"])} people of the second search', f'Of the {len(nerves):,} nerve results, {agreed["both"]:,} were recorded by both of the first two readings and {agreed["one"]} by one of them. Another {agreed["third"]} come from the third reading, {agreed["later"]} from the comparison of the gaps for version 0.28.0, and {agreed["added"]} from',
            f'For {lacking} papers the open copy lacks the supplement', f'They have {one_tree} family trees with an NEFL change, and charts from which {from_charts} results for groups were read', f'The trees added {word(len(only_drawn))} people',
            f'Then 64 of the {len(cohorts)} groups were read a third time', f'has the {len(cmt)} counts that were found', f'Read once by Claude Opus, {sum(r["read_from"] == "abstract" for r in cmt)} of the {len(cmt)} counts from the free abstract.',
            f'It holds {GNOMAD:,} people who were not chosen', f'Of the {len(looked_up)} changes with a place on the genome, {absent} have no confirmed copy.', f'the {len(pairs)} judgments are in', f'{Word(repeats)} rows are confirmed repeats of a person in another paper, so {len(rows)} rows are {P} people. {Word(maybe)} of the {P} may be repeats too, which cannot be settled from what is printed. [LIMITATIONS.md](LIMITATIONS.md) (5)',
            f'The first {word(both)} judgments were made twice', f'For {scale} people, worked out by script from the score',
            f'each of the {sum(v["spdi"] != "NR" for v in variants)} changes in them gives', f'for the {swaps} changes of one building block into another', f'On {PUBMED["read"]}, [`tools/try_searches.py`](tools/try_searches.py) put {word(len(tried))} searches to PubMed and Europe PMC, and looked how many of the {PUBMED["papers"]} papers with affected people each one finds. In PubMed, "CMT2E" finds {PUBMED["CMT2E"]} of them and "NEFL" {PUBMED["NEFL"]}.', f'and again on {CLINVAR_READ}. No change had another class the second time.', f'For the {len({e["variant_id"] for e in entries})} open changes that ClinVar has an entry on, [`tools/maps/clinvar_open.csv`](tools/maps/clinvar_open.csv) lists the {len(entries)} entries', f'were read on {one.READ_ON}.', f'{exact} of the {len(spots)} different quotes have such a link.', f'all {len(quoted) - elsewhere:,} quotes from papers in PubMed Central or from free abstracts matched. The other {elsewhere} come from the {word(len(sources) - from_pmc)} papers', f'called {asked["wrong"]} of the other 4,110 wrong',
            f'They also look up all {len(scores)} scores in the tables', f'For N98S, {young_one} of {young_all} people have a single age. For T88P, {late_one - late_alone} of the {late_one} ages are of', f'| Yes. {maybe} of the people may be in twice, and one was not tested',
            f'| Yes, for {unnamed} scores in five papers.', f'| Yes, for {undated} of {len(timed)} people |', f'It counts 38 records from PMC8830812, and there are {kim["individuals_extracted"]},', f'which version of the scale the {unnamed} scores used'],
        'data/README.md': [f'`0` means that gnomAD has no confirmed copy of the change among its {GNOMAD:,} people.',
            f'{Word(len(only_drawn))} of the people who are ill are known only from a filled symbol', f'{sum(t["record_id"] == "NR" for t in trees)} of the {len(trees)} rows have none', f'the {len(trees)} rows stand for {in_trees(trees)}.',
            f'`tested` is `no` for {sum(int(t["people"]) for t in trees if t["tested"] == "no")} people, {sum(int(t["people"]) for t in trees if t["tested"] == "no" and t["source_id"] == "PMC4367087")} of them in one paper (PMC4367087)',
            f'The {len(rows)} rows are {P} people.', f'leave out the {repeats} rows of `individuals.csv`', f'{Word(maybe)} of the {P} may be repeats too', f'The {P} people belong to {len(families)} families.',
            f'`affected` is `no` for {sum(p["affected"] == "no" for p in people)} people who carry a change without signs, and `NR` for {word(sum(p["affected"] == "NR" for p in people))} whose', f'P22S has {in_review["P22S"]} people in the 2017 review and {now["P22S"]} here.',
            f'{sum(r["age_at_onset_years"] != "NR" or r["onset_text"] != "NR" for r in rows if counted(r))} of the {P} people have one or the other.', f'For {scale} people it comes from the functional disability scale',
            f'"Hearing impairment" alone finds {by_name} of the {len(deaf)} people with hearing loss.', f'That is so for {len(vague)} results of {len(set(vague))} people'],
        'phenopackets/README.md': [f'"Hearing impairment" alone finds {in_files} of the {len(deaf)} people with hearing loss. The other {len(deaf) - in_files} have "Sensorineural',
            f'one file for each of the {P} people', f'They say it for {stated} of the {len(named)} changes in these files. For the other {len(named) - stated},', f'The {P} people belong to {len(families)} families',
            f'says so for {maybe} of them. The {repeats} people who are in two papers', f'For {sum(p["affected"] == "no" for p in people)} people who carry a change without signs', f'`CAUSATIVE` ({taken("CAUSATIVE")} people)', f'`CANDIDATE` ({taken("CANDIDATE")} people)',
            f'{sum("phenotypicFeatures" not in x for x in files)} people have no signs here', f'so {sum("phenotypicFeatures" in x and x["id"] in placed for x in files)} people remain.',
            f'the {sum("ageRange" in d.get("onset", {}) for x in files for d in x.get("diseases", []))} ages at which the disease began that are ranges, such as 10 to 19.',
            f'In {len(another) - len(undatable)} people that is spastic paraplegia, and the paper does not say when a nerve disease began. In {word(len(undatable))} more, what began was a suspected mitochondrial disease', f'The `summary` says so in all {len(another)}.'],
        'accuracy/README.md': [
            by_people()['says'], f'on the {reports} reports of people with this change, in {len(checked)} lines', f'has on the other {len(rows) - reports} records, as it had done before for the {reports} with N98S', f'That makes {len(every):,} lines.',
            f'**{quoting:,} lines** quote the paper', f'**{len(every) - quoting} lines** have no words', f'{twice} of them are about people who stand in the dataset twice, or may do so, {word(child)} give the sex of a child, which only a later paper prints, and {word(len(every) - quoting - twice - child)} is about a relative', f'**{weighed} lines** needed a judgment', f'compared the gaps of the other {len(rows) - reports} records', f"| a person | {person_says['facts']} facts about people and patient groups, and {person_says['whole'] or 'no'} whole record{'s' * (person_says['whole'] != 1)}{' yet' * (not person_says['whole'])} |", f'the first {len(by_hand)} questions of the quick check', f'from {len({about.rsplit("-", 1)[0] for about, _ in by_hand})} papers', f"All {len(quick_check()['questions'])} questions are in", f'with {word(round(off * sure)) if off else "none"} wrong among {sure}, up to {most:.0f}% of facts like these',
            f'lists the {len(doubted)} with what was decided. {unseen} of them stand in a family tree, in a supplement or in a second paper', f'The other {word(len(doubted) - unseen)} hang on what a column means', f'So all but {word(len(only_drawn))} of the {P} people have had one more check', f'**{third} people** were read a third time', f'**{by_reference} people, from {len(sum(REFERENCE.values(), ()))} papers**', f'**{len(only_drawn)} people** are only in family trees.',
            f'| Family trees | {one_tree} trees,', f'| Charts | {from_charts} results for groups', f'their scans or their tissue | {still} figures and {word(films)} video |',
            f'| {f[0]} | {f[3]} of {f[2]} |', f'| {c[0]} | {c[2]} of {c[1]} |', f'so the script reports {r[2]} of {r[0]}.', f'| {t[0]} | {t[2]} of {t[1]} |', f'**family, {f[2] - f[3]}:**',
            f'one of the {len({d["record_id"] for d in log})} rows from the first search.', f'| age when it began, as a number | {differed("age_at_onset_years")} |', f'| one or two copies changed | {differed("zygosity")} |', f'| age when examined | {differed("age_at_exam_years")} |',
            f'| severity scores | {differed("scale_value")} |', f'| the NEFL change | {differed("variant_id")} | the same change written in another way, except in 3 that', f'| inheritance | {differed("inheritance_reported")} | one reading had left it blank in {blank}, and the wording differed in {differed("inheritance_reported") - blank} |',
            f'| the paper\'s name for the disease | {differed("phenotype_reported")} |', f'| signs and symptoms | {differed("features")} |',
            f'It called {asked["wrong"]} wrong. None of those gave a person a wrong gene change, sex, age, sign or test result, but {silent} said that a paper does not give', f'compared {SENTENCES[0]:,} of them with the papers', f'{SENTENCES[1]} had been hidden in the list. It caught {SENTENCES[2]}.', f'{FURTHER} values said more than their paper, and they were taken back. Of the last {VALUES[0]:,} values none was wrong, and the readers caught {VALUES[2]} of {VALUES[1]} mistakes', f'more than the {len(sources)} used here', f'| **All** | **4,110** | **{asked["wrong"]}** | **{asked["not exact"]}** | **53** |', f'**Wrong or not exact, {sum(asked.values())}:**',
            f'({sum(counted(r) for r in late_rows)} people and {sum(not counted(r) for r in late_rows)} confirmed repeats)', f'| script | {now_in["PMC8830812"] - sum(i.startswith("PMC8830812") for i in only_drawn)}, including those {c[0]} | {k[0]:,} of {k[1]:,} |'],
        'CITATION.cff': [
            f'{P} published people with a change in the gene NEFL (Charcot-Marie-Tooth disease type 2E, also reported as 1F and as dominant intermediate G), from {papers} papers',
            f'Also {one_tree} family trees, {len(variants)} NEFL changes, {len(cohorts)} groups of patients who were tested, and {len(studies)} laboratory entries from {lab} papers.', by_people()['short'], 'cff-version: 1.2.0'],
        'CHANGELOG.md': ['Safari allows only 100 changes of the address in ten seconds', '(axe-core, for WCAG 2.2 level AA) went over 37 views at two widths', '“Mouse” leads to 15 papers, where it had led to 8.', 'in a paper of 2022 is the same one as in a paper of 2025', 'why “over 30” is the age'],   # the newest entry only
    }


# What the data cannot give: the searches, the readings, and what earlier versions said. These come from the records kept while the work was done.
TOLD = {
    'README.md': ['A 2026 paper with recommendations for trials in CMT', 'That filled 232 ', f'but {AGAIN[0]} other things did not match, such as', 'You need Python 3.12 or newer', 'It compared 15 people with their papers', 'Together they describe more than 80 people.', '© 2026 Joshua Beron'],
    'LIMITATIONS.md': ['Another one, of 1,575 values in the main table,', f'and {AGAIN[0]} things came to light that did not match, {AGAIN[1]} of them larger:', 'Of about 4,700 gaps, 232 are filled', '21 of people with N98S, and 211 of everyone else', 'The first found 8 of those 21, and 82 of the 186 that', 'The last is FC930-1, aged 63,', 'while FC930-3, aged 37,', 'a wrong detail in 20 of 64 patient groups', 'A later check, of 4,110 sentences,', 'Together they describe more than 80 people', '(see 13)', '(see 14)'],
    'METHODS.md': ['For version 0.36.0 the same pages were opened', '(axe-core, for WCAG 2.2 level AA) went over 37 views at two widths', 'Three AI readers who had not written the lines compared them with the papers, for all 183 records.', 'In version 0.35.0 all 1,881 lines agreed. To see what it would miss, 2,983 mistakes were put into the lines, one at a time.', 'What it did not notice were 80 whole lines', 'both said the same for all 3,000 studies that were drawn at random', 'For the baseline it got the same number of people for 12 of 13 measures, and for the other page the same answer for 14 of 18 studies.', 'gave the same numbers for all 3,000 views that were drawn at random, and for 96 comparisons of a group with the others.',
        'a script wrote 1,620 values of `analysis.csv` as short claims, made 45 of them wrong and added 40 on', 'They caught 84 of the 85, and none of the other 1,575 turned out',
        'It covered 37 columns of', 'were looked at again on 26 December.', 'The four papers added on 26 December and the two added on 1 January were read once', 'It gave 259, and 98 of them were on no list here. By their titles and abstracts, none of the 98 studies', 'for the gene together with each of the 122 changes', 'The last two came from ClinVar on', 'So on 26 December the full texts in Europe PMC were searched', 'It returned 754 records, and 658 of them were on no list here', 'A script could read 522 of those.', '(section 10)', 'Corrections followed on 25 and 26 December', '([section 10](#10-an-audit-from-outside))', 'the audit in section 10.', '26 mistakes were made on purpose in a copy', 'Each of the 26 was caught.', 'what a review of 2017 says of papers',
        'The audit compared 15 people with the 11 papers', '| "178 people" and "78 laboratory studies" can be taken', 'The 78 were entries, from 47 papers |', '(5) and the web page', '| Yes, and it was 15 |', '| "Children under 5 are left out"', 'A Chinese paper of 2019', 'whether FC930-1 and FC930-3 in',
        'Europe PMC had added 7 papers since 22 December that could be about NEFL.', 'and more groups of patients on 29 December ([section 2](#2-the-second-and-the-third-search))', 'A third search, on 29 December, was for groups', 'the full text of 286 of the excluded papers', 'the abstracts of 778 papers about groups of patients', 'has a table of 23 earlier studies', 'Ten of the 23 have been read', 'has one letter more there', 'compared all 183 records of version', f'But it listed {AGAIN[0]} other mismatches, {AGAIN[1]} of them larger, and {AGAIN[2]} points that it could not settle.', f'The {AGAIN[0]} held. Of the {AGAIN[2]}, three led to a change and thirteen', '([section 8](#8-people-reported-twice))', 'there are 18 people with N98S instead of 19,', '37 people have more exact signs now', 'They are in, for 12 people', 'It makes a stop at codon 424', '**Codon 472.**', 'The review of 2017 names three changes', 'Here they had 0 people,', 'and on 29 December for the five newest', 'so since 29 December it is on the list too.', 'The 21 groups added on 29 December were read once', '17 questions to Europe PMC turned up 977 papers',
        'looked at all 247 figures of the papers and at the 112 supplementary files of the open copies', 'Claude Sonnet 5.6 made', 'Claude Opus, mostly version 5.6,', 'Claude Fable 5.2 made', 'A second, blind screen of 62 records chosen at random made the same decision on all 62.', 'So on 23 December, scripts looked', '2,270 full texts from a wider search of Europe PMC, with 3,480 records', 'the supplementary files of 502 papers that name NEFL',
        '7,787 open papers about inherited nerve', '4,251 of them had supplementary files. 267 named NEFL in a file, and 21 had an NEFL change beside it', 'are cited by, 114 of the papers already found', 'the 114 papers that ClinVar and UniProt cite',
        'looked inside everything of 2026. By 23 December, Europe PMC had added 1,522 papers in that year', 'Only 46 were on a list here. The script went through the other 1,476, of which 1,412 could', 'Of the 39 papers with patients in a 2021 review (PMC10174713), 36 had been seen already. Of 28 papers in a 2026 gene list (PMC13856313), 27 had been seen.', '169 supplementary files of more than 25 MB, and 157 PDF files that are only pictures. A character reader took the words out of 139 of those. Of the other 18, one is a chart and 17 are', 'Tried on the 50 papers here that describe people one by one, it finds a change in 49.',
        "PubMed Central's own records on 23 December", 'Tables 2 and 3 and supplementary Tables S2 to S4 of PMC8830812, and Table 1 of 32979786', 'a table of the 2017 review', 'the 829 NEFL records in ClinVar', 'The 89 single-letter changes for which ClinVar gives a position', 'from about position 268 on', 'the limits in Table 1 of PMC12208618', 'read the same 49 papers again, blind', '621 of the links were opened in Chromium', '132 of 132 links to two papers', 'a hash (SHA-256) of their IDs',
        'written out as 4,285 short sentences. A script made 175 of them wrong on purpose', 'It caught 167 of the 175, and'],
    'data/README.md': ['[Step 3 of the first scripts', 'and type 2B5 are four names', 'Of the 13 families with `shared_ancestor` `likely`, 10 are related', 'A score of 0 is a result', 'the grade from 0 to 5', 'prints 0 for it, and `value` keeps that 0', 'a 2017 review counted', '"second decade" becomes 10 and 19, and never 15', 'Position 54 is a C', 'Mersiyanova 2000'],
    'phenopackets/README.md': ['Phenopacket format (version 2.0)', 'chromosome 8 of GRCh38', '(GRCh38)', 'type 2E, type 1F and'],
    'accuracy/README.md': ['**The first took 30 people.** It found one sentence that belongs to another patient of the same paper, and about 20 places', '**The other two then took everybody else:** 93 people line by line, and the tables of the two papers with the most people, [Kim 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC8830812/) and [Mul 2020](https://pubmed.ncbi.nlm.nih.gov/32979786/), cell by cell.', 'But they named 28 places', f'But {AGAIN[0]} other things did not match, {AGAIN[1]} of them larger,',
        'which filled 232 of them, and so were its values.', 'says on 98 people as 1,620 short claims', 'They come from 38 papers.', 'The script then made 45 of the claims wrong and added 40 on',
        '**They caught 84 of the 85 planted mistakes**, which is 99% (likely range 94% to nearly 100%).', 'said of the other 1,575:', '| 508 | 6 | 0 |', '| 470 | 23 | 0 |', '| 169 | 2 | 0 |', '| 142 | 0 | 0 |', '| 90 | 1 | 0 |', '| 196 | 2 | 0 |', '| **1,575** | **34** | **0** |',
        'compared these 20 records with their 17 papers once more', '**Values, 283:** two went further', '**Gaps, 597:** the papers do give 18 of them', 'and so are 25 gaps of people with other changes', 'The first look found 8 of the 18 gaps. The other 10 came from two more looks', ' with their 40 papers, in the 37 columns on the person', 'The 163 records had 4,070 gaps in these columns, and 186 of them are filled now. The first look found 82 of these.', 'which makes 189:',
        '| Ataxia and cerebellar signs | 52 | for 29 people,', '14 of the gaps follow from', '| Late motor milestones | 32 |', '| New or inherited | 27 | for 25,', '| Other signs | 30 | 18 people:', '| Thinking and learning | 27 |', '| Type of nerve disease | 10 |', '| Nerve tests | 6 |', '| Other | 5 |', '22 values said more than their paper', 'For 15 people, “dominant” was only', '16 more people were recorded as dominant because of such a word too. For 15 of them',
        'A CMTNS score of 12 was first marked', 'for this person, 6, which looks like',   # a question of the quick check, see second_look in human-check.csv
        'CMT1F block of Table 2', 'all of Tables 2 and 3', 'Table 1 |', '| 5 | 15 of 17 |', '**prose, 2:**', '| 1 | 33 people in eight of the hardest papers', '**44 nerve results were missing**, 40 of them', '| 2 | 51 people in 28 more papers',
        '| 3 | 13 rows in the nine papers of the second search', '| 3 | 225 strength grades, 48 group results and 27 blood tests |', '| 3 | Nerve and muscle biopsies |', '| 3 | 64 groups of patients who were tested | **A wrong detail in 20 of them**', 'for 14 nerve results', '| 4 | How people walk, in the 49 papers with people other than PMC8830812 | All 80 facts were found again with the same value.',
        '"The disease began at age 12"', 'That made 4,285 sentences about 118 papers. That is', 'A script first made 175 of them wrong',
        '**It caught 167 of the 175 planted mistakes**, which is 95% (likely range 91% to 98%).', 'said of the other 4,110:', '| 2,995 | 0 | 3 | 22 |', '| 110 | 7 | 3 | 1 |', '| 427 | 7 | 6 | 1 |', '| 289 | 0 | 1 | 13 |', '| 45 | 2 | 1 | 3 |', '| 244 | 6 | 2 | 13 |',
        '**Could not tell, 53:**', '**Not in the sentences, 206:**', 'looked at all 247 figures of the papers and at the 112 supplementary files of the open copies.', '1,631 facts: the shape of each symbol', 'the 40 others that were added at the same time',
        '16 strength grades, for eight movements on both sides', 'It opened 11 of the papers and compared 15 people with them', 'The 15 were chosen because', '(10) has what it found', '4,110 sentences, the values and the gaps of the main table, and 15 people by another', 'it covered only 15 people'],
}
# Digits that are not counts: code, links, IDs, versions, dates, names of changes and diseases, and the numbers of headings and lists.
NAMES = (r'10\.5281/zenodo\.\d+', r'```.*?```', r'`[^`]*`', r'\]\([^)]*\)', r'PMC\d+(-\d+)?', r'N[CMP]_\d+\.\d+', r'\b\d{8}(-\d+)?\b', r'\b\d+\.\d+\.\d+\b', r'\b\d{4}-\d\d-\d\d\b', r'\b(\d{1,2}( and \d{1,2})? )?(December|July|January) \d{4}\b', r'\b[cp]\.\S+',
         r'\b[A-Za-z]+\d+[A-Za-z*]*', r'\btype \d[A-Z]\b', r'(CC[ -]BY[ -]|Python )\d(\.\d)?')
ORDER = r'(?m)^#* ?\d+\. '


def so_far():
    """Sentences on who has checked something, and whether they are still true. Once anyone but the maker has, or somebody who knows the field, or anyone has gone through a list, called a fact wrong or checked a whole record,
    the guides have to say so in other words."""
    answers, by = read('accuracy', 'human-check.csv'), by_people(); alone, lay = all(r['checked_by'] == MAKER for r in answers), all(r['checked_by'].endswith('not a clinician') and 'geneticist' not in r['checked_by'].lower() for r in answers)
    whole, listed, first = by['whole'], any(r['kind'].startswith('line ') for r in answers), alone and len(answers) == 60 and {r['date'] for r in answers} == {'2026-12-23'}   # the first 60 questions of the quick check
    return {'README.md': [('no clinician or geneticist has reviewed the data', lay), ('No whole row has been checked, and no clinician or geneticist has reviewed any of it', lay and not whole), ('| Has anyone else looked at it? | An AI of another company, ChatGPT,', alone)],
            '.zenodo.json': [('a person has checked single facts and no whole record yet, and no clinician or geneticist has reviewed it', lay and not whole)], 'data/README.md': [('It is `no` everywhere so far.', not whole)],
            'LIMITATIONS.md': [(by['unread'], True), ('the checks that followed were made by AI or by script', alone), ('Those were plain facts, such as an age or a number.', not listed)],
            'accuracy/README.md': [('No person has done that yet.', not listed), ('no printed number had been copied wrongly for any person', not by['wrong']), ('that these facts are what the paper says', by['right'] == by['facts'])] + [(words, first) for words in (
                'That was on 23 December 2026.', 'For the two answers that were not a match at first, `second_look` says what was found.', '**What was compared:** the first 60 questions of the quick check',
                '**What it does not show:** whether signs and symptoms were understood correctly', 'with the key word highlighted. A script had already found those words in the paper.')]}


def problems():
    """What is wrong in each guide: a piece that does not stand in it, a sentence on who checked that is out of date, or a number that nothing accounts for."""
    out, now = [], so_far()
    late = lambda guide, text: [(guide, ('not found: ' if true else 'no longer true: ') + sentence) for sentence, true in now.get(guide, []) if (sentence in text) != true]
    out += late('.zenodo.json', open(os.path.join(ROOT, '.zenodo.json'), encoding='utf-8').read())   # no numbers to compare there
    for guide, expected in pieces().items():
        text = open(os.path.join(ROOT, guide), encoding='utf-8').read()
        if guide == 'CHANGELOG.md': text = text.split('\n## ')[1]   # older entries are history
        text = re.sub(r'\s+', ' ', re.sub(ORDER, '', re.sub(r'(?m)^\s*> ?', '', text))); rest = text
        for piece in expected + TOLD.get(guide, []):
            if piece not in text: out.append((guide, 'not found: ' + piece))
            rest = rest.replace(piece, ' … ')
        out += late(guide, text)
        for pattern in NAMES: rest = re.sub(pattern, ' ', rest)
        out += [(guide, 'nothing accounts for: ' + rest[max(0, m.start() - 50):m.end() + 30].strip()) for m in re.finditer(r'\d[\d,.]*', rest)]
    return out


if __name__ == '__main__':
    for guide, what in problems(): print(guide, '|', what)
