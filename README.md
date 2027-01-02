# CMT2E evidence

**What papers say about people with CMT2E, in one free place**

## What this is, in plain words

Charcot-Marie-Tooth disease type 2E (CMT2E) is a rare inherited nerve disease. It weakens the feet, legs and hands,
and there is no cure yet. It is caused by changes in one gene, called **NEFL**.

What doctors have learned about people with it is scattered across more than a hundred research papers. To answer a simple question,
such as "who else has this gene change, and how did it affect them?", someone has to find and read those papers one by one.

**This project gathers those published cases in one free place that anyone can search, download and check.** Beside each
person, and nearly every result, are the words in the paper that it came from, and most of them open the paper at that spot.

**It is for researchers and doctors who study CMT2E.** If you or someone close to you has it, [read this first](#if-you-or-someone-close-to-you-has-cmt2e).

**[Open the web page](https://jberon.github.io/cmt2e-evidence/)** to look up a gene change, a symptom, a country or a paper.
Or **[download everything as one Excel file](cmt2e-evidence.xlsx)**.

**Every paper used here allows it, and none came from behind a paywall.** When the terms did not allow it, or were not clear, the paper was
left out. [Where the papers came from](#where-the-papers-came-from)

New to this? **[Watch the one-minute video](https://jberon.github.io/cmt2e-evidence/video/cmt2e-evidence.mp4)**. Its numbers are those of version 0.32.0.

> **Status: version 0.36.0, a pre-release.** AI read the papers. The maker of this dataset, who is not a clinician, has compared 60 facts with the words of the papers so far, and all of them matched.
> **Whole records have not been checked by a person yet**, and no clinician or geneticist has reviewed the data.
> Scripts check that every quote stands in its paper, which does not show that a value was read correctly. Open the paper before you rely on one. Corrections are very welcome: [how to report one](CONTRIBUTING.md).
>
> **This is not a patient registry and not medical advice.** Do not use it to diagnose anyone, to classify a change for a
> patient, or to guide treatment.

## Why I built this

I built this in honor of my younger sister, Julia. What's been published about CMT2E is scattered across dozens of papers,
often just a few patients at a time. I'm not a scientist, but I work with AI, so I used it to bring together what I could, in
one place that anyone can check. I hope it saves researchers time and helps bring a treatment or cure closer.

[Josh Beron](mailto:josh@joshuaberon.com)

[Donate to Team Julia](https://give.cmtausa.org/campaign/847294/donate)

This is an independent project. Questions or corrections? [Email me](mailto:josh@joshuaberon.com), but please don't include patient details.

## What is in it

![Every published person here, by gene change and the age when it began](summaries/figures/people-by-change.svg)

183 records from 50 papers. Eight of them repeat someone from another paper, which leaves 175 people with 43 different NEFL changes: 167 with
signs of the disease, 5 without, and three whose health the paper does not know. Nine of the 175 may be repeats too. The count is 166 if all of
them are, and [LIMITATIONS.md](LIMITATIONS.md) (5) has it by every rule. Where the papers say so, you will find:

- the age when it began, the family, and whether the change was new (de novo) or inherited
- how 84 of them walk, and at what age: without an aid, with braces, with an aid, or in a wheelchair
- 1,162 nerve test results, 124 severity scores, 225 muscle strength grades and 1,110 MRI measurements of muscles and nerves
- signs and symptoms, biopsies and blood tests

Around those people:

- 24 family trees with 206 people in them: who is affected, who was tested, and who carries the change. All are drawn again in one style
- 123 NEFL changes: 98 that papers name, and 25 that only ClinVar lists as disease-causing. Each has ClinVar's class, how
  rare it is, its place on both versions of the human genome map, and its older names. The 80 that swap one building block of
  the protein for another also have the scores of two prediction programs
- 100 groups of patients who were tested, and how many of them had an NEFL change
- 33 published counts of how many people in one place have CMT of any type
- 98 laboratory entries from 53 papers, one for each change and kind of model in a paper: mice, patient cells, and tests of the altered protein
- links to 22 figures and one video in the papers that show scans, nerve tests, tissue or photographs of people with NEFL changes

## What it shows so far

- **One gene, but it begins at very different ages.** Of the 18 people with the change N98S, 9 have an age or a range that puts the beginning by age
  two, and one more began in infancy. For the other 8 the papers do not say. A review of 2017 counted 12 people with N98S, some of them the same, and
  the disease began by age 3 in 11. With T88P, the largest group here, the first signs came at about 50, in the 21 of 23 people whose age is given. But
  22 of the 23 come from one paper on hereditary spastic paraplegia, and only 2 of the 21 ages are given for a nerve disease alone. The papers do not
  say when the nerves of the others were first affected.
- **People who have had it longer are weaker and more disabled, but the speed of their nerves shows no clear link with the years.** Take two people from different families.
  In 77 of 100 such pairs, the one who has had the disease for longer has the worse disability score, and in 49 the slower median
  nerve. So strength and disability are better leads for a study than nerve speed. Most of these numbers come from one paper.
  [How it was worked out, and how sure it is](summaries/OVER_TIME.md).
- **Most people in the largest study walked for decades before they depended on a wheelchair, but it differs a lot.** None of the 23 seen in their
  first 30 years with the disease did, and 7 of the 14 seen later did. A cane, crutches or a walker can come much sooner: 6 of those 23 already used one.
  By the numbers of that study, about 7 of 100 people who walk without an aid (95% range 2 to 14) would begin to need one within two years. Nobody in it has
  N98S, which begins in the first years of life. [How it was worked out, and how sure it is](summaries/HELP_WALKING.md).
- **About one person in a million may have CMT2E.** No count of them was found for any country. How many people have CMT, times the share of patients with a change in NEFL, gives roughly
  390 people in the United States and 510 in the European Union. Less than half as many, or nearly three times as many, would fit these counts too. In South Korea it gives 62, and 42 are already known from
  these papers, so the real number there is probably higher. [How it was worked out, how sure it is, and other places](summaries/HOW_MANY.md).
- **One cut-short copy of the gene mostly does not cause CMT2E, as far as can be told.** Everyone has two copies. All 20 people on record with both cut short are ill.
  About one person in 6,700 has only one such copy, and probably no more than about two in a hundred of them have CMT2E that doctors recognize. But six people with only one
  are ill, four of them in one family, and nobody knows yet why. [Both sides, and what would settle it](summaries/ONE_COPY.md).
- **A search for "CMT2E" finds hardly any of these papers.** 49 papers describe the 167 affected people. A search of
  PubMed for "CMT2E" finds four of them, and one for "NEFL" finds 29. In full texts "NEFL" finds 42, and six of the other seven name the gene only in an extra file. The people go by 17 names: the standard name closest to
  the paper's words is type 2E for 14 people, type 1F for 15, dominant intermediate G for 27 and hereditary spastic paraplegia for 22. [All the names, and what each search finds](summaries/NAMES.md).
- **What has been tried as a treatment was tried in mice and in cells, never in people.** Of 13 papers, 7 report that it helped, 4 that it helped in part, and 2 that it
  did not. Switching off the altered copy of the gene helped in all four papers that tried it. For T88P, the most common change here, nothing was tried.
  [What was tried, and what came of it](summaries/TRIED.md).
- **A trial would have almost nothing to compare with yet.** A 2026 paper with recommendations for trials in CMT names 16 kinds of measure. For six of them, the 50 papers read here have no
  value for anyone with an NEFL change. Strength (66 people) and nerve responses (73 people) are the only ones that were measured in more than a few, and only six people were tested again after a year or more.
  [The table to cite, measure by measure](summaries/BASELINE.md).
- **For half of the changes, no laboratory study was found.** That is 21 of the 43, carried by 67 people. Of the 53
  laboratory papers, 32 look at N98S, E396K or P8R.
- **More than half are uncertain, disputed or missing in ClinVar**, the public record of what gene changes do. That is 24 of
  the 43, carried by 80 people. For 9 of the 17 that laboratories have rated, no entry there cites a paper that describes the people here. [What stands out](summaries/CURATION.md#what-stands-out).
- **In the family trees, all 26 affected relatives with a known result carry the change.** But papers mostly print the trees of families
  in which the change and the disease go together, and of the 129 people drawn as well, only 24 have a known result. One paper calls it unclear for its family with P440L, and in two families
  without a tree the change does not go with the disease. [Every family, with the numbers that count](summaries/CURATION.md#how-each-change-runs-in-families).
- **Near the start of the protein, prediction programs give no evidence even for changes that are known to cause disease.** ClinVar
  lists 16 changes of one building block as disease-causing or likely so. For the 12 from position 90 on, the scores of AlphaMissense
  and ESM1b both count as evidence for disease. For P8R, P8Q, P8L and P22S, [neither does](summaries/CURATION.md#what-prediction-programs-say).
- **Much of what a trial would need has hardly been published.** Eight people were examined more than once with results, nine
  had a measured MRI, and three have a printed blood neurofilament value. No study was found that follows a group over time.
- **NEFL changes are rare among people with CMT.** In Europe 26 of 3,751 people and families had one (0.7%), and in East Asia 38 of 2,522 (1.5%).
  That leaves out the groups in which commoner causes had been ruled out first, because there the share looks higher. [Every group that was tested](summaries/COHORTS.md).

## Where to start

| If you | Open |
|---|---|
| have one gene change in mind | [the web page](https://jberon.github.io/cmt2e-evidence/): everyone reported with it, and the words behind each result. There is also [a plain page for each change](https://jberon.github.io/cmt2e-evidence/change/), to print or send |
| want to compare gene changes with each other | [the page that shows two to four of them side by side](https://jberon.github.io/cmt2e-evidence/#/compare) |
| want to see who these people are | [the page to explore them](https://jberon.github.io/cmt2e-evidence/#/explore): sort them by a sign, a gene change, an age or a country, keep one group, and sort that one again. Each step says how many people are left, and of how many the papers say nothing |
| plan a study or a trial | [what there is to compare with, for each measure that a trial may use](summaries/BASELINE.md), [how many people on record would fit, by gene change, measure, age and walking](https://jberon.github.io/cmt2e-evidence/#/fit), with a warning where they are too few, [which test results are worse in people who have had it longer](https://jberon.github.io/cmt2e-evidence/#/over-time), [when people start to need help walking](https://jberon.github.io/cmt2e-evidence/#/help-walking), [how many people may have CMT2E, for 66 countries](https://jberon.github.io/cmt2e-evidence/#/how-many), [what has been measured, and where to see scans and tissue](summaries/OUTCOMES.md), [what each change looks like](summaries/PHENOTYPES.md), and [where people were found and which hospitals have published them](summaries/COHORTS.md) |
| develop or test a treatment | [what has been tried so far, and whether it helped](summaries/TRIED.md), and [all models and laboratory studies](summaries/MODELS.md) |
| are choosing what to study next | [what is still missing](summaries/GAPS.md) |
| are writing up a new patient | [a form in Excel](https://jberon.github.io/cmt2e-evidence/new-patient.xlsx) that asks for the same facts as this dataset, and [what papers leave out about a person](summaries/GAPS.md#what-papers-leave-out-about-a-person) |
| classify gene changes | [the published evidence](summaries/CURATION.md): what stands out, what there is on each change that ClinVar leaves open, which papers the entries in ClinVar cite, how every change runs in families, and what prediction programs say. There is also [whether one cut-short copy is enough](summaries/ONE_COPY.md), and [how often a change can be seen in the general population and still fit](summaries/HOW_MANY.md#how-common-a-single-gene-change-can-be) |
| ask how a change runs in families | [the numbers for each family](summaries/CURATION.md#how-each-change-runs-in-families), and [the family trees](summaries/TREES.md) |
| look for a change under an old name | [every change on record](summaries/VARIANTS.md) |
| want a reading list | [the papers](summaries/LITERATURE.md), used and not used, or [all 213 as one file](docs/reading-list.ris) for Zotero or EndNote. If you search for yourself, see [what each search finds](summaries/NAMES.md) |
| have a question that needs all the people together | [answers from the data](summaries/ANSWERS.md), each with how sure it is |
| want to ask something of your own, such as “Is hearing loss more common with N98S?” | [ask it in plain English](https://jberon.github.io/cmt2e-evidence/#/chart), or build the chart step by step. The page says how it read you, how sure a difference is and what else could be behind it, and gives you the picture for your slides. There are [short answers to eight common questions](summaries/OWN_CHART.md) |
| want to run your own analysis | [`data/analysis.csv`](data/analysis.csv), one row per person, after [how to read the data](data/README.md). There are [short scripts in R and Python](examples/README.md) to start from |
| use a genome browser, or work with VCF files | [every change on both versions of the genome map](docs/genome/README.md), with links that open them |
| use genetics software | [a Phenopacket file for each person](phenopackets/README.md), the format that programs for rare diseases read, and [the family trees as a PED file](docs/genome/README.md) |
| know CMT, and would check some of it | [one person after the other](https://jberon.github.io/cmt2e-evidence/review.html): what the main table holds on them, line by line, beside the words of the paper. You say what is right and what is wrong. It starts with N98S, for one sitting, and that list can also be [printed](https://jberon.github.io/cmt2e-evidence/#/check?list=N98S) |
| wrote one of these papers, or know one well | [check what is said about it here](https://jberon.github.io/cmt2e-evidence/#/check). Your corrections are worth the most |
| write software | [`datapackage.json`](datapackage.json), which describes every table and column in the Frictionless Data format |

## How far to trust it

| Question | Answer |
|---|---|
| Who read the papers? | AI models. Every paper with people in it was read twice, separately. Then 90 of the 175 people were read a third time by a stronger model that was not shown the results, and 75 were compared with a separate reading or with a copy of the printed tables made by script. The other 10 are only in family trees, which two models read separately |
| Did the readings agree? | They found the same people and the same changes, and no number differed where both had one. They missed some results and gave some the wrong label. Those that were found are fixed, and [listed](accuracy/README.md) |
| Was the dataset then compared with the papers? | Yes, by AI. Before the family trees, charts and pictures were added, a stronger model compared 4,110 sentences made from it with the papers. It called 22 wrong, and they are corrected. None of those gave a person a wrong gene change, sex, age, sign or test result, but seven said that a paper does not give something about a person although it does. To test it, 175 mistakes had been hidden in the list. It caught 167. Later the main table was compared as well. That filled 232 gaps and took back 24 values that said more than their paper. Of the last 1,575 values none was wrong. [The details](accuracy/README.md). On 1 January 2027 every record was compared with its paper once more. Again no gene change, sex, age, score or nerve result had been copied wrongly, but 74 other things did not match, such as three patients who were counted twice. All are corrected, and [this is what they were](METHODS.md#11-a-re-reading-of-every-record) |
| Is that the same as being right? | No. All the readers are models from one company, so they can share a mistake |
| Has anyone else looked at it? | An AI of another company, ChatGPT, audited version 0.21.0 on 25 December 2026. It compared 15 people with their papers and found no wrong value, but several numbers that were easy to misread. Each point was tested against the papers, and [this is what was done](METHODS.md#10-an-audit-from-outside) |
| Has a person checked it? | A first, small part. The maker of this dataset, who is not a clinician, has compared 60 facts with the words of the papers so far, and all of them matched. No whole row has been checked, and no clinician or geneticist has reviewed any of it |
| Can I check it myself? | Yes. [The quick check](https://jberon.github.io/cmt2e-evidence/#/check) needs no medical knowledge: it shows one fact at a time beside the words of the paper, and you say whether the two match. People who know CMT can go through [one person after the other](https://jberon.github.io/cmt2e-evidence/review.html), every line of the main table beside the words of the paper. There is also [a check by script](#check-it-yourself) |
| Is it complete? | No. A 2017 review counted 320 people published up to July 2016. This dataset has only 51 of the people published in those years, from the review itself or from papers that may be reused, and 124 from later papers. [The 78 papers that belong here but could not be used](screening/not-included.csv) are listed with the reason |
| How current is it? | [A script](tools/new_papers.py) looks for new papers about once a month. The last search for new papers was on 23 December 2026. [CHANGELOG.md](CHANGELOG.md) says what each version added |
| How long did it take? | Two days for the first version, 22 and 23 December 2026, and six more since then, for corrections and for what was added. That is fast for so many papers, and one more reason to check a value before you use it |

Read [LIMITATIONS.md](LIMITATIONS.md) before you rely on any number, and [METHODS.md](METHODS.md) for how it was made.

## Where the papers came from

- **Every paper used allows it.** 81 have a Creative Commons license, of which 31 forbid commercial use and 12 of those also
  forbid changed versions. The other 14 have a notice in PubMed Central that allows text mining. It does not give leave to
  print their pictures again. The terms of each paper are in [`data/sources.csv`](data/sources.csv).
- **No paper behind a subscription was read.** For those, only what the free abstract says is used, or a table in an open paper that counts their patients, and it is marked.
- **24 papers were left out for rights reasons, although most are free to read.** Together they describe more than 80 people.
- **The papers' texts and figures are not here.** What is here is facts, and short quotes that let you find the passage. A script draws the
  family trees from the table, with the usual symbols. They are not copies of the papers' pictures.
- **Only published cases are here.** There are no private medical records, and nobody's unpublished details.

If you hold the rights to a paper and see a problem, please open an issue and it will be dealt with.

## If you or someone close to you has CMT2E

The people here are the ones whom doctors chose to write about, and those are often the unusual or the more severe ones. They
do not show how the disease will go for you or your family. Questions about your own results belong with your doctor or a
genetic counsellor. Please do not post anything about your own health here: everything on this site is public.

## What is where

| Folder | Holds |
|---|---|
| [`data/`](data/) | the tables, as plain CSV files. [SCHEMA.md](SCHEMA.md) explains every column |
| [`summaries/`](summaries/) | the pages listed above, the charts and the family trees. All are made from the tables |
| [`phenopackets/`](phenopackets/) | one file per person, for genetics software |
| [`docs/`](docs/) | the web page, the page that shows one person at a time to be checked, the plain page for each change, the reading list, the files for genome browsers and pedigree programs, and the form for a new patient |
| [`examples/`](examples/) | two short scripts to start from, in R and in Python, and six that work out an answer for a second time |
| [`screening/`](screening/) | every paper that was looked at, and what was decided |
| [`accuracy/`](accuracy/) | the checks, and what they found |
| [`protocol/`](protocol/) | the instructions that the AI readers were given |
| [`tools/`](tools/) | the scripts that build and check everything |

## Check it yourself

**In your browser, for anyone.** [The quick check](https://jberon.github.io/cmt2e-evidence/#/check) shows one fact at a time beside the words of the paper, and you say whether the two match.

**In your browser, if you know CMT.** [This page](https://jberon.github.io/cmt2e-evidence/review.html) shows one person at a time: what our main table holds on them, line by line, beside the sentence or the cells of a table that it comes from. You say right,
wrong or can’t tell, and what it should say instead. A link opens the paper, in 1,390 of the 1,881 lines at the exact words. It starts with the 20 reports of people with N98S, 240 lines for one sitting. You can also choose another gene
change, one paper, or everyone in an order that chance made. Each choice has a link of its own, so you can hand it to somebody else. Your answers stay in your browser until you save them as a file.

The same lines are here as tables, [for everyone](accuracy/list-everyone.csv) and [for N98S](accuracy/list-n98s.csv). [The list for N98S on one page](https://jberon.github.io/cmt2e-evidence/#/check?list=N98S) can be printed, and it shows at the end what a mistake would change.

There are also 369 cards on [the checking page](https://jberon.github.io/cmt2e-evidence/#/check), each on one person, patient group, laboratory study or family tree, with short sentences that are right or wrong. They come in a random order that nobody chose, so the answers
give a fair estimate of how often the dataset is wrong. If you wrote one of the papers, you can check just that one.

**By script.**

```
python3 tools/fetch_papers.py
python3 tools/check.py
```

The first command downloads the papers from the open data of PubMed Central into a folder called `papers/`. It takes a few minutes. The
second compares 2,289 of the 2,356 quotes with them, letter by letter, and runs every other check. The other 67 quotes come from four papers that
are not in PubMed Central. They are skipped, and the script says where to find those papers.

`sh tools/build.sh` rebuilds every file that is worked out from the others and then runs the same checks. You need Python 3.12 or newer, the package
`openpyxl` for Excel files, and `pdftotext` for supplements that are PDF files.

The papers' texts are not shared here, because each has its own license.

## License and citation

[CC BY 4.0](LICENSE): use it for anything, and say where it came from. Please cite it by its DOI,
[10.5281/zenodo.25584001](https://doi.org/10.5281/zenodo.25584001), which always leads to the newest version ([CITATION.cff](CITATION.cff)), and
cite the original papers too, because they are the evidence.

The license covers this dataset, its guides and its scripts, © 2026 Joshua Beron. It does not cover:

- the short quotes from papers. They stay under the terms of each paper, which are in [`data/sources.csv`](data/sources.csv)
- the titles of papers, and what comes from ClinVar, dbSNP, gnomAD, Genebass, UniProt, AlphaMissense, ESM1b and the Human Phenotype Ontology.
  Each has its own terms
- the typeface of the web page, which is under the [SIL Open Font License](tools/page/fonts/OFL.txt)

Made by [Joshua Beron](https://github.com/jberon) with Claude, an AI model from Anthropic. Signs and symptoms use the
[Human Phenotype Ontology](https://hpo.jax.org), release 2026-12-09. Classes come from
[ClinVar](https://www.ncbi.nlm.nih.gov/clinvar/), and frequencies from [gnomAD](https://gnomad.broadinstitute.org) and
[dbSNP](https://www.ncbi.nlm.nih.gov/snp/). The scores are those of [AlphaMissense](https://doi.org/10.1126/science.adg7492) and [ESM1b](https://doi.org/10.1038/s41588-023-01465-0), by way of
[ProtVar](https://www.ebi.ac.uk/ProtVar/). All were read on 23 December 2026, gnomAD on 29 December, and ClinVar again on 1 January 2027.
The results of the UK Biobank on people with one cut-short copy are those of [Genebass](https://app.genebass.org), read on 1 January 2027.
