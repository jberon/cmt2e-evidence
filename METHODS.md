# How this was made

Most of it was done on 22 and 23 December 2026 with AI models from Anthropic. Corrections followed on 25 and 26 December, after an AI of
another company had audited it ([section 10](#10-an-audit-from-outside)), and more groups of patients on 29 December ([section 2](#2-the-second-and-the-third-search)). On 1 January 2027 ClinVar was read again. Claude Sonnet 5.6 made the first two readings.
Claude Opus, mostly version 5.6, wrote the rules and the scripts and settled the differences. Claude Fable 5.2 made the third
reading, the second reading of the pictures, and the check of every sentence. The maker of this dataset, who is not a clinician, has compared 60 facts with the words of the papers so far, and all of them matched.

## 1. The first search

Europe PMC was searched on 22 December 2026:

```
(NEFL) AND ("Charcot-Marie-Tooth" OR CMT1F OR CMT2E OR CMTDIG) AND (mutation OR variant OR patients OR family)
```

It returned 621 records. AI read the titles and abstracts against written criteria ([`protocol/SCREENING.md`](protocol/SCREENING.md)):
113 went forward and 508 did not. A second, blind screen of 62 records chosen at random made the same decision on all 62. The
decision and the reason for every record are in [`screening/screened.csv`](screening/screened.csv), and the second screen is in
[`screening/second-screen.csv`](screening/second-screen.csv).

## 2. The second and the third search

A title and an abstract do not show everyone. In large studies, a person with an NEFL change is often one line in a supplementary table.
So on 23 December, scripts looked for NEFL changes inside papers, and every hit was then read:

- the full text of 371 of the 508 papers that had been excluded. **Three of them belonged after all**, which makes 116 papers that went forward
- 2,270 full texts from a wider search of Europe PMC, with 3,480 records
- the supplementary files of 502 papers that name NEFL
- 7,787 open papers about inherited nerve, muscle and brain diseases that never name NEFL in their text. 4,251 of them had
  supplementary files. 267 named NEFL in a file, and 21 had an NEFL change beside it
- papers that cite, or are cited by, 114 of the papers already found
- the 114 papers that ClinVar and UniProt cite for NEFL changes

Two lists made by others were used as a test. Of the 39 papers with patients in a 2021 review (PMC10174713), 36 had been seen already.
Of 28 papers in a 2026 gene list (PMC13856313), 27 had been seen.

As a third test, a script looked inside everything of 2026. By 23 December, Europe PMC had added 1,522 papers in that year that could be about
NEFL. Only 46 were on a list here. The script went through the other 1,476, of which 1,412 could be read in full, and found nobody who had been missed.

The largest files and the scanned ones came last: 169 supplementary files of more than 25 MB, and 157 PDF files that are only pictures. A character reader took
the words out of 139 of those. Of the other 18, one is a chart and 17 are forms of the journals, such as statements of competing interests. Nobody was
found in any of them.

The second search turned up 54 papers. [`screening/second-search.csv`](screening/second-search.csv) says how each was found and what became of
it: 24 are used, 12 belong here but could not be used, 1 gave a frequency, and 17 had nothing to add.

**A third search, on 29 December, was for groups in which nobody had a change.** The first two were for people with a change. A study that tested NEFL and found
nothing could be missed, and then the share of patients with an NEFL change looks higher than it is. So a script went through the full text of 286 of the excluded
papers for groups that were tested, and another through the abstracts of 778 papers about groups of patients with inherited neuropathies. Eight more papers belong here
after all, which makes 124 that went forward. One of the eight, PMC8329958, has a table of 23 earlier studies, nearly all from Europe, with the number of people with an NEFL change
in each. Ten of the 23 have been read for this dataset, and the table agrees with all ten. So it gave the number for seven other groups, whose own papers do not say it
where it can be read. Five papers in that table were on no list here before. Two shorter tables of the same kind gave the number for three more groups, one in PMC9312503 and two in the supplement of
PMC4516002. One of these two is a French paper that had been excluded, the last of the eight. The tables, the references and the search below led to four more papers that were on no list. One is used (PMC4870185), and three belong here but could not be used.

**On the same day, a search for another number** was for papers that count how many people in a place have CMT of any type. That is one half of
[the estimate of how many people may have CMT2E](summaries/HOW_MANY.md). 17 questions to Europe PMC turned up 977 papers, and [`data/cmt_counts.csv`](data/cmt_counts.csv) has the 33 counts that were found
([the questions](protocol/SCREENING.md#the-search-for-counts-of-cmt)).

**On 1 January 2027, every entry on NEFL in ClinVar was read again,** this time with the papers that laboratories name in their remarks. Seven of these papers belong here and were on
no list. Five tested patients, but are behind a subscription, and their abstracts do not name NEFL. Two are laboratory studies ([section 6](#6-the-other-tables)). Europe PMC was then
asked for papers with neurofilaments and CMT in the title or abstract. It gave 259, and 98 of them were on no list here. By their titles and abstracts, none of the 98 studies a change in NEFL
([the question](protocol/SCREENING.md#the-search-of-1-january-2027)).

**What may still be missing:** people who are named only in the supplement of a paper whose open copy lacks it, or only inside a figure of a paper that is not
used here; papers not in English; conference abstracts; and papers behind a subscription whose abstract does not mention NEFL.

**To bring it up to date,** [`tools/new_papers.py`](tools/new_papers.py) asks Europe PMC the same questions about the papers that were added since. It leaves out those that are
on a list here already, and looks for NEFL changes in whatever is open of the others: the title and abstract, the full text and the supplementary files. Tried on the 50 papers
here that describe people one by one, it finds a change in 49. The other one, PMC12735297, does not say which change the child has.

It is run about once a month. The last search for new papers was on 23 December 2026. Europe PMC had added 7 papers since 22 December that could be about NEFL. One is here already, and the other six, read in
full, name no NEFL change.

## 3. What happened to the papers

| | Papers |
|---|---:|
| **Used** | **95** |
| with people described one by one | 50 |
| with numbers only, or with NEFL changes only named | 45 |
| **Belong here but could not be used** | **78** |
| behind a subscription | 49 |
| left out for rights reasons | 24 |
| a preprint of a paper that is used (2), or a thesis (1) | 3 |
| the supplement that holds the person could not be reached | 1 |
| not online | 1 |

Each paper is listed in [`data/sources.csv`](data/sources.csv) or in [`screening/not-included.csv`](screening/not-included.csv). By the way
they were found:

| | Used | Belong here but could not be used |
|---|---:|---:|
| Went forward from the first search (124) | 73 | 51 |
| Found only by a later search | 22 | 25 |
| Set aside at first for their language | 0 | 2 |

Seven of the 73 had first been set aside. The second search brought back three of them, and the third search four. They were read with the papers of those
searches, so the table in section 4 has 66 papers from the first search, 24 from the second and 5 from the third.

The first search set three papers aside because they are in Chinese or French. They were looked at again on 26 December. Two describe people or patient groups with an
NEFL change and are now on the list (PMC7389102 and 19942244). The third names only a silent change (12673592). It tells of a group
in which nobody had a change that causes disease, so since 29 December it is on the list too.

**The rights rule.** A paper is used only if it has an open license, or a notice in its PubMed Central copy that it is available for text
mining. Being free to read is not enough. A paper with neither is left out, and so is one whose publisher reserves text-and-data-mining
or AI rights for it. The terms of the 91 papers taken from PubMed Central were compared with PubMed Central's own records on 23 December,
and on 29 December for the five newest. All were as recorded here. The terms of the other 4 were read on the page of the publisher or of the university library that offers them.
PubMed marks none of the 95 papers as retracted. Two have a published correction, and neither touches NEFL: PMC3242783 (the spelling of an
author's name) and PMC4082881 (another gene).

Of the 95 papers, 81 have a Creative Commons license: 50 allow any use with credit, and 31 forbid commercial use, of which 12 also forbid
changed versions. The other 14 have PubMed Central's text-mining notice. This dataset takes facts and short quotes from them, not their
tables or figures. For two papers the facts cover whole tables: Tables 2 and 3 and supplementary Tables S2 to S4 of PMC8830812, and
Table 1 of 32979786. They are arranged in this dataset's own columns.

For papers that could not be used, some facts come from the free abstract: how many people were tested, which changes were found, and what a
laboratory study did. Those rows say `abstract only`.

## 4. Reading about people

AI read the papers in separate readings that could not see each other, from the same instructions
([`protocol/EXTRACTION.md`](protocol/EXTRACTION.md)). The main rules: copy what the paper prints, never infer or convert, never give a
group's average to a person, and attach an exact quote. A quote is kept to the sentence or the table cells that are needed to find the
fact.

| Papers | | How they were read |
|---|---:|---|
| First search, with people described one by one | 41 | In full, twice, except two papers of which the first two readings covered the supplementary tables and the passages that name NEFL (PMC11043192 and PMC13227709). Then 36 were read a third time, those two among them, and 5 were compared with a separate reference |
| First search, without such people | 25 | In full, 6 of them twice. The other 19 were first searched for every mention of NEFL and then read once |
| Second search, with people described one by one | 9 | Three times: every passage and table row that names NEFL, and everything said about the person |
| Second search, without such people | 15 | Once: every passage and table row that names NEFL |
| Third search, without such people | 5 | Once: every passage and table row that names NEFL, and what is said about the group |

The papers of the third search describe nobody with an NEFL change, and the checks below were made before they were added.

Before this, five of the papers were read twice as a pilot, to test the instructions: PMC6859411, PMC8830812, PMC11707620, PMC13033916
and PMC13100818. They were then read again with the rest, and only the later readings are used.

Supplementary files came from the open copies that the US National Library of Medicine publishes. The `supplement` column in
`data/sources.csv` says what was done for each paper. For 13 papers the open copy lacks the supplement, so it was not read. At least
two of them hold more about people here: PMC4227917 has nerve results, and PMC8409130 a line for each patient.

One paper, PMC4545408, describes two people who carry a rare NEFL change but whose disease the authors put down to another gene. They
are named in `data/sources.csv` and are not counted.

**The third reading** was made by a stronger model, which saw the instructions and the papers but not the dataset. It covered 45 of the 50
papers with people. The people in the other 5 were compared with a separate reading or with a scripted copy of the printed tables. What
this found is in [accuracy/README.md](accuracy/README.md).

**The pictures.** The text of a paper does not hold everything that its pictures show. So Claude Opus looked at all 247 figures of the
papers and at the 112 supplementary files of the open copies. They have 24 family trees with an NEFL change, and charts from which
20 results for groups were read that the text does not give. The trees added ten people: relatives who are drawn with the result of
their test, and whom the text does not mention. Claude Fable read the trees, the charts and one video again without seeing the first
reading, and made its own list of the figures that show people with NEFL changes. [accuracy/README.md](accuracy/README.md) says what this found.

**The check of every sentence.** Before the pictures were read, the dataset was written out as 4,285 short sentences. A script made 175 of them wrong on
purpose, and the stronger model compared all of them with the papers, without knowing which had been changed. It caught 167 of the 175, and called
22 of the other 4,110 wrong. What it questioned was then settled by Claude Opus against the paper.

## 5. Settling differences

A script compared the first two readings and applied fixed rules. Where they worded something differently, it kept the wording that is in the
paper. Harder cases were judged by Claude Opus against the paper. The settled differences are in
[`accuracy/adjudication-log.csv`](accuracy/adjudication-log.csv), except those of the pilot and choices of quote. The nine people of the
second search were settled the same way, and the `adjudication` column of `data/individuals.csv` says how.

Of the 1,162 nerve results, 1,078 were recorded by both of the first two readings and 7 by one of them. Another 48 come from the third
reading, 25 from the comparison of the gaps for version 0.28.0, and 4 from [the re-reading for version 0.32.0](#11-a-re-reading-of-every-record). Each of these was checked against the paper. The `agreement` column says which is which.

**The gaps.** Where the readings had left something open, Claude Opus went through the papers again for versions 0.27.0 and 0.28.0, more than once, and looked for it. It covered 37 columns of `analysis.csv`.
[accuracy/README.md](accuracy/README.md#everyone-else-gap-by-gap) names what it found, what it took back, and the rules by which a gap was filled.

**The values.** For version 0.28.0, a script wrote 1,620 values of `analysis.csv` as short claims, made 45 of them wrong and added 40 on things that the paper does not say. Two fresh runs of Claude Opus compared
them with the papers. They caught 84 of the 85, and none of the other 1,575 turned out to be wrong. [`accuracy/value-check.csv`](accuracy/value-check.csv) has the 34 that they questioned, and what was decided.

## 6. The other tables

| Table | How it was filled |
|---|---|
| `cohorts` | Two separate readings, settled against the paper. Then 64 of the 100 groups were read a third time, blind. The 21 groups added on 29 December were read once, by Claude Opus |
| `cmt_counts` | Read once by Claude Opus, 24 of the 33 counts from the free abstract. A script compares every quote with the abstract or the paper |
| `version_evidence` and `where_printed` in `scores` | Read once by Claude Opus. A script then looked up every score in the table, row and column named, or in the sentence quoted |
| `models_and_therapies` | Two separate readings, settled against the abstract or the paper. The four papers added on 26 December and the two added on 1 January were read once, by Claude Opus |
| `strength`, `biopsies`, `blood_tests`, `group_results` | Read once by Claude Opus, then read again, blind, by Claude Fable. Nine group results were read only once |
| `family_trees` | Read from the pictures by Claude Opus, then read again, blind, by Claude Fable. A script compared them with what the papers say in words. The drawings are made by script from this table |
| `pictures` | Listed by Claude Opus, then listed again, blind, by Claude Fable |
| `walking` | For 38 people, worked out by script from the score that they were given (the functional disability scale). For the others, read by Claude Opus. Then Claude Fable read the same 49 papers again, blind. Five rows came later, for version 0.27.0, from words that only fit someone who walks, such as falls or trouble with running |
| `centre` in `sources` and in `screening/not-included` | Read once by Claude Opus, from the paper, its address lines, or its record in PubMed or at the journal |
| `families` | Put together by Claude Opus from the readings and the papers, with a quote for each statement |
| `imaging` | Copied by script from the supplementary tables of PMC8830812 |
| `published_counts` | Copied from a table of the 2017 review by Horga and colleagues (PMC5580821) |
| `screening/variant_mentions` | Read once, from the papers or their abstracts |
| `phenotypes`, `analysis`, `variant_summary`, `variant_literature`, `baseline`, `baseline_values` | Worked out by script from the tables above |

Which measures a trial may use is in [`tools/maps/framework.csv`](tools/maps/framework.csv), for [the page on the baseline](summaries/BASELINE.md). Claude Opus read them once, on 2 January 2027, from
[a paper with recommendations for trials in CMT](https://doi.org/10.1111/jns.70146), which names them in its text and requires none of them. `tools/check.py` looks for the names of these measures in the 50 papers with people,
and stops the release when that file says anything else.

What came of each test of a treatment is sorted in [`tools/maps/tried.csv`](tools/maps/tried.csv), for [the page on what has been tried](summaries/TRIED.md). Claude Opus did this once, on 1 January 2027,
by the words in which each paper gives its result. It also looked through the 50 papers with people for a medicine against the disease itself, and found none.

`phenotypes.csv` gives each wording of a sign or symptom its Human Phenotype Ontology term (release 2026-12-09), from
[`tools/maps/phenotype_map.csv`](tools/maps/phenotype_map.csv). A muscle grade below full strength counts as weakness of that part, and feeling that is reduced “in all modalities”, or a “loss of all sensations”, as a reduced sense of vibration, pain and touch. Weak
hands also get the term for a weak lower arm and hand, and a weak ankle the one for a weak lower leg and foot, because the ontology does
not link them. `analysis.csv` groups wording with
[`tools/maps/analysis_groups.csv`](tools/maps/analysis_groups.csv), and the `disease` column has the standard name closest to the paper's words, from
[`tools/maps/disease_map.csv`](tools/maps/disease_map.csv), which also says which illness the age at the beginning belongs to. Claude Opus made these lists.
Three columns put several terms together: `hand_weakness`, `foot_weakness` and `sensory_loss`. They are `yes` if one of the terms is there, or if a grade is below full strength. Wrist drop counts as weak hands, and one paper's grade for “distal muscles” that names no limb counts for both the hands and the feet.
They are `no` if the paper rules the weakness out or gives full strength. For feeling, that is where it says that none is lost, or that vibration and either touch or pain are normal.
Neither `phenotypes.csv` nor `analysis.csv` adds a reading of a paper. They only put into other words what the tables above have.
The files in [`phenopackets/`](phenopackets/README.md) are made from the same tables.

**How the laboratory papers were found.** 40 of the 53 came up in the first search, which had set most of them aside because they describe no patients. The others came mostly from the papers
that cite the papers here or are cited by them. A laboratory paper is easily missed if its abstract does not name the change, and four had been: 32913194 and 42479886, which the audit named
(section 10), and 33593918 and 35771920. So on 26 December the full texts in Europe PMC were searched for the gene together with each of the 122 changes, in short and long form, and also one
position up and down, because papers count differently. It returned 754 records, and 658 of them were on no list here of papers used, papers that could not be used, or reviews. A script could
read 522 of those. In eight, an NEFL change stands near the name of the gene, and only one of the eight is a laboratory study of NEFL changes: 35771920. Another, PMC12013449, uses cells with
P8R, but only to find which doses do harm, in a study of two other genes. The last two came from ClinVar on 1 January 2027. The abstract of 23230147 writes NF-L and not NEFL, and that of 30569449
does not speak of CMT, so the searches had missed them.

**How well a search finds the people.** On 1 January 2027, [`tools/try_searches.py`](tools/try_searches.py) put ten searches to PubMed and Europe PMC, and looked how many of the 49 papers with affected people
each one finds. In PubMed, "CMT2E" finds 4 of them and "NEFL" 29. It did the same for the papers that could not be used. [The page on the names of the disease](summaries/NAMES.md) has all ten.

## 7. The NEFL changes

- **Names.** Each printed change was checked letter by letter against the transcript NM_006158.5. Where a paper prints only the protein
  change, the DNA change was filled in only if exactly one single-letter change can produce it. `normalisation_note` explains each case.
- **ClinVar.** The changes were matched to the 829 NEFL records in ClinVar on 23 December 2026, and again on 1 January 2027. No change had another class the second time. Changes that ClinVar
  lists as disease-causing are in the table even where no paper here names them. One of these, Q373\*, had been missed the first time. For the 19 open changes that ClinVar has an entry on,
  [`tools/maps/clinvar_open.csv`](tools/maps/clinvar_open.csv) lists the 42 entries and the papers that each one cites. A script compared these with the papers that describe the people here. By hand, the list also marks the entries that come from the laboratory of a
  paper's own authors, and the one that cites what is most likely an earlier report of the same family. Entries whose remarks say that a change was seen in people also pointed to papers that cannot be read here. They are in
  [`screening/variant_mentions.csv`](screening/variant_mentions.csv) for that change, with "ClinVar cites it for this change".
- **Codon 472.** GRCh37 has one letter more there than GRCh38 and the transcript. The letters were read from the genome files of NCBI, and the counts from gnomAD. [`tools/maps/codon_472.csv`](tools/maps/codon_472.csv)
  says where each stands, and [this part of the page for classifying](summaries/CURATION.md#codon-472-in-the-older-reference-genome) what follows from it.
- **Changes that cut the protein short.** For [the page on one cut-short copy](summaries/ONE_COPY.md), gnomAD, ClinVar and the results of UK Biobank in Genebass were read on 1 January 2027.
  [The end of that page](summaries/ONE_COPY.md#where-the-numbers-come-from) says what was counted, and how.
- **Positions on the genome** were worked out from the exons of the transcript, for both builds. The 89 single-letter changes for which ClinVar gives a
  position all agree with it. The files in [`docs/genome/`](docs/genome/README.md) were compared with the reference sequence of both builds (NC_000008.11 and
  NC_000008.10): each of the 122 changes in them gives the same altered sequence as its name does.
- **Frequencies** were read from gnomAD itself, version 4.1.2, on 29 December 2026, and for Q373\* on 1 January 2027. It holds 807,162 people who were not chosen for having this
  disease. Of the 122 changes with a place on the genome, 75 have no confirmed copy. `tools/maps/gnomad.csv` has the counts, and says
  where a change of several letters had to be looked up in parts. The numbers under `other_frequencies` come from dbSNP.
- **Prediction programs.** The scores of AlphaMissense and ESM1b for the 80 changes of one building block into another were read from ProtVar,
  of the European Bioinformatics Institute, on 23 December 2026. ProtVar uses UniProt P07196, which is letter for letter the same as NP_006149.2.
  How far a score counts as evidence was worked out by script with the limits in Table 1 of PMC12208618. Both programs are shown for every
  change, so that no choice between them is made here.
- **Older names** come from the papers. Mouse and rat positions are one higher than human ones from about position 268 on, and some older human
  papers also count one higher or one lower.

## 8. People reported twice

Papers with the same change and an overlapping group or country were compared, and the 20 judgments are in
[`data/duplicates.csv`](data/duplicates.csv). Eight rows are confirmed repeats of a person in another paper, so 183 rows are 175 people.
Nine of the 175 may be repeats too, which cannot be settled from what is printed. [LIMITATIONS.md](LIMITATIONS.md) (5) has the count by every rule. The first seven judgments were
made twice, separately, with the same result. The rest were made once. Two people whom a printed fact tells apart at once, such as a man and a girl, have no row.

## 9. Checks

[`tools/check.py`](tools/check.py) runs the release checks. It compares every quote with its paper, letter by letter. Spaces, kinds of
hyphen and the marks between table cells are left out of the comparison, because they depend on how a file is turned into text. It checks the links between tables, the fixed words, the
numbers and the counts, the genetic code and the genome positions. It also checks that every page, chart and file made from the tables is up to date, and that the numbers
in these guides are the numbers in the data. All checks passed for this version, with the papers' texts in place. The tables were also validated against
[`datapackage.json`](datapackage.json) with the Frictionless tool, and the files in `phenopackets/` with the official checker of that format.

[`tools/check_meaning.py`](tools/check_meaning.py) holds the checks that came out of the audit in section 10. They count again, from the tables as the papers were read into them, and
compare the result with the words that the pages print. For how many people do the papers give one age, a range, only a word, or nothing? For how many is the age at a nerve test missing? Who may be in
twice? They also look up all 124 scores in the tables of the papers, and see that no median mixes two versions of a scale. To test these checks, 26 mistakes were made on purpose in a copy, one at a
time, such as a lost zero or a person who may be in twice and is no longer marked. Each of the 26 was caught.

[`tools/make_places.py`](tools/make_places.py) works out where in its paper each quote stands. It makes a link to those words, tries the link on the paper as a browser would, and
adds the words before or after them where the same words also stand elsewhere. 677 of the 780 different quotes have such a link. The others are in supplementary files or in papers
outside PubMed Central, and their links lead to the file or the publisher's page. 621 of the links were opened in Chromium, on pages rebuilt from PubMed Central's files in the way
PubMed Central lays them out, and every one led to the right words. On PubMed Central's own pages, 132 of 132 links to two papers did so too. If a browser shows no highlight, it still opens the
right table or section.

Anyone can [make a chart](https://jberon.github.io/cmt2e-evidence/#/chart) of two results on the web page, and the page works out its numbers. So nobody has looked at each of these charts, but
[`tools/compare_charts.py`](tools/compare_charts.py) has compared them: [a second program](examples/any-chart.py), written with other tools, works out the numbers of a chart from its link.
In version 0.31.0 both gave the same numbers for all 6,212 charts with everyone in them, and for 45,862 with only some people or without one paper. The 95% ranges were last tried in version 0.31.0, on 300 comparisons
drawn at random, with the results dealt out again among the families. On average they held the right answer in 97 of 100 tries, and in the worst of them in 81.

[The page to explore the people](https://jberon.github.io/cmt2e-evidence/#/explore) works out its numbers in the browser too. [`tools/compare_explorer.py`](tools/compare_explorer.py) works them out once more from the files
in `data/`, with code of its own. In version 0.33.0 both gave the same numbers for all 3,000 views that were drawn at random, and for 96 comparisons of a group with the others.
The others are only people of whom the papers say that they do not belong to the group. Where the papers are silent, nobody is counted on either side.

[The page on who would fit a study](https://jberon.github.io/cmt2e-evidence/#/fit) also counts in the browser. [`tools/compare_fit.py`](tools/compare_fit.py) sets it against [a second program](examples/who-would-fit.py), which
has code of its own. In version 0.34.0 both said the same for all 3,000 studies that were drawn at random: who fits, who may fit, who has which value, from how many families, and where the middle lies. The table on
[the baseline](summaries/BASELINE.md) was counted a second time too, by [another script](examples/baseline.py), with the same numbers. Both second programs follow the rules of the pages, so they check the counting and not the rules.
So Claude Fable, which had built neither page, counted both again from their words alone, before it read any code. For the baseline it got the same number of people for 12 of 13 measures, and for the other page the same answer for 14 of 18
studies. No number on the pages was wrong. The differences came from rules that the pages had not stated, and they state them now.

A question typed on the chart page is read by fixed rules ([`tools/page/ask.js`](tools/page/ask.js)), and no AI answers it. The rules choose the chart, and the numbers are those of the chart.
[`tools/page/questions.js`](tools/page/questions.js) asks the page 2,278 questions ([the list](tools/maps/questions.csv)) and fails when one of them is read in another way than before.

[`tools/page/open_pages.js`](tools/page/open_pages.js) opens every kind of page at the width of a phone, a tablet and a laptop, and follows every mark of a chart that leads somewhere. It fails when a page is
empty, has an error or is wider than the screen, and when the arrow keys do not reach every mark of its charts. For version 0.36.0 the same pages were opened in the engines of Safari and Firefox too, and an automatic check
for screen readers and low vision (axe-core, for WCAG 2.2 level AA) went over 37 views at two widths. What they found is put right. Nobody who uses a screen reader has tried the page yet.

The cards of [the checking page](https://jberon.github.io/cmt2e-evidence/#/check) are in the order of a hash (SHA-256) of their IDs. Of every eleven
cards, seven are people, two are patient groups, one is a laboratory study and one is a family tree. A person with
more than ten facts shows ten: the gene change, the next fact, what the paper does not say, and a choice of the rest that also comes from a hash. MRI values are not on the cards.

The quick check on the same page asks about 200 facts, one at a time. [`tools/make_questions.py`](tools/make_questions.py) takes a fact when the paper gives it in a sentence, or in a table where the row or
column of the person can be shown with its headings, and when the number or word itself stands there. 909 facts fit that rule. They are ages, sex, walking, scores, nerve tests and
the size of patient groups. The kinds take turns, every paper comes once before one comes again, and a hash decides the rest. A question keeps its place for as long as its fact is in the data, so a new paper does not move what people have answered. So the quick check shows how often plain facts
were copied wrongly. It says nothing about signs and symptoms, or about what was left out.

[The page that shows one person at a time](https://jberon.github.io/cmt2e-evidence/review.html) is for someone who knows CMT. It has what `analysis.csv` holds on all 183 records, in 1,881 lines. [The list of every case with N98S](https://jberon.github.io/cmt2e-evidence/#/check?list=N98S) has the 240 lines on the 20
reports of people with this change, in one piece and for paper. For each line, Claude Opus copied the words of the paper, and wrote down the reason where the value had needed a judgment, which is so for 727 lines, 108 of them on people with N98S. Two scripts keep the
lines honest. `make_places.py` stops when the words of a line do not stand in the paper, and says where they do. [`tools/make_list.py`](tools/make_list.py) writes what we recorded from `analysis.csv` itself, and stops when a value there has no line, when a line does
not speak of its value, or when something is left open without a reason. So the lines cannot say anything else than the tables, and they leave no value out except in the few columns that the page names.

A third script, [`tools/compare_review.py`](tools/compare_review.py), does not trust the first two. It reads the page as it stands in a browser, turns each sentence back into values with rules of its own, and compares them with `analysis.csv` in both directions.
In version 0.35.0 all 1,881 lines agreed. To see what it would miss, 2,983 mistakes were put into the lines, one at a time. It noticed every changed word and number. What it did not notice were 80 whole lines that had been taken out, and each of those said only that
something is left open, or repeated another line. This shows that the page says what the table holds. It does not show that the table is right, and that is what the page is for.

No script can tell whose sentence it is, where a paper describes several people, or whether a reason is true. Three AI readers who had not written the lines compared them with the papers, for all 183 records.
[What they found](accuracy/README.md#every-line-beside-its-words) is corrected.

[`tools/add_answers.py`](tools/add_answers.py) takes in what people answer. A fact that two people checked counts once, as wrong if one of them says so. One button calls all lines of a person right that are still open. In the saved file such an answer says `with the
rest`, so it can be told from a line that somebody judged by itself.

[`tools/fetch_papers.py`](tools/fetch_papers.py) lets anyone repeat this. With papers freshly downloaded by it, all 2,289 quotes from papers in PubMed Central or from free abstracts
matched. The other 67 come from the four papers that are not there, and matched the copies of the publisher or the university library.

## 10. An audit from outside

On 25 December 2026, ChatGPT, an AI made by another company (OpenAI), audited version 0.21.0 from its public files. The maker of this dataset had asked for it. Before anything was changed, Claude Opus
tested each point against the data and the papers. This is one more reading by AI. No record counts as checked by a person because of it.

The audit compared 15 people with the 11 papers that describe them, and the values agreed. Its main point was that numbers which are right can still be misread:

| What the audit said | What was so | What was done |
|---|---|---|
| The medians for when the disease began rest on only some of the people | Yes. For N98S, 5 of 18 people have a single age. For T88P, 19 of the 21 ages are of spastic paraplegia or primary lateral sclerosis, and the papers do not date the nerve disease | Beside each median stands how many people have only a range, only a word, or no age. The page of a change says which illness began, when most of its people come from one paper, and what a review of 2017 says of papers that could not be read here. The phenopackets say which illness too |
| "178 people" and "78 laboratory studies" can be taken for more than they are | Yes. 9 of the people may be in twice, and one was not tested for the change. The 78 were entries, from 47 papers | [LIMITATIONS.md](LIMITATIONS.md) (5) and the web page give the count by each rule. In every list of people, a remark names who else someone may be |
| Scores were put with the first version of their scale although the paper names no version | Yes, for 15 scores in five papers. For the scale, three of the papers cite its first version, one cites the second, and one cites nothing | They stand apart as "version not named", and no median mixes versions |
| The words quoted for eight scores do not show the score | Yes, and it was 15 | New quotes, and for each score the table, row and column where it stands |
| "Children under 5 are left out" of the nerve speeds hides that the age at the test is often missing | Yes, for 15 of 62 people | The number stands beside each speed, and so does the median of the tests that have an age |
| Two laboratory entries do not make clear how many people the cells came from, and two laboratory papers are missing | Yes. Several papers also used cells from the same people | The notes say so, as far as the papers do. The two papers are in, and a search of full texts found two more |
| A Chinese paper of 2019 with one N98S child is not on the list of papers about N98S that could not be used | Yes | It is on the list, and every paper on such a list now has the reason |

In one place the data say something else than the audit. It counts 38 records from PMC8830812, and there are 40, because two people are known only from its family trees.

**What stays open.** Nobody can tell from what is printed whether FC930-1 and FC930-3 in PMC8830812 are one woman, whether the one child with L94F in the newest paper from Bangkok is also in the two older ones, or which version of the
scale the 15 scores used. These stay as they are, and are marked.

## 11. A re-reading of every record

On 1 January 2027, Claude compared all 183 records of version 0.30.0, and the tables around them, with the papers once more, in a separate chat. This is one more reading by AI, with a model of the same
company, and no record counts as checked by a person because of it.

It found no gene change, sex, age, score or nerve result that had been copied wrongly. But it listed 74 other mismatches, 27 of them larger, and 23 points that it could not settle. Before anything was changed,
Claude Opus looked up all of them in the papers. The 74 held. Of the 23, three led to a change and thirteen to a note, because the paper is unclear or contradicts itself. Seven stayed as they were.
This is what changed in version 0.32.0:

| What was so | What was done |
|---|---|
| Three patients of one hospital in Bangkok were counted twice, because two papers have them | They count once ([section 8](#8-people-reported-twice)). So there are 18 people with N98S instead of 19, and three with L94F instead of five |
| Two people with P8R were counted as ill. Their paper, on tests of embryos, calls them patients but does not say how they are. One of its other patients has no symptoms | Their health counts as not known |
| PMC8830812 gives weakness in steps, and the notes under its table say which muscles each step means. The names of the signs here did not follow those notes | 37 people have more exact signs now, such as a weak hand, a foot that is hard to lift, or weakness of the thigh |
| Some signs that other papers give were missing, or had no standard name | They are in, for 12 people |
| Four nerve results, four blood tests and two results for groups were missing | They are in |
| Two papers say that both parents were tested, or point to a paper that does, and the table did not | It says so now |
| One laboratory study of P8R stood with the wrong one of the two DNA changes that lead to it | It stands with c.22_23delinsAG |
| c.1272del was named as a frameshift. It makes a stop at codon 424 | Its name is Y424\* now, and the old one still finds it |
| The review of 2017 names three changes that it does not count, and it counts the two DNA changes of P8R as one. Here they had 0 people, or all of them | The notes in `published_counts.csv` say so, and the three have `NR` |
| Notes on groups of patients, family trees and papers were incomplete or not exact | They follow the papers |
