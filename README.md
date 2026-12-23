# CMT2E evidence: published people with NEFL changes

## What this is, in plain words

Charcot-Marie-Tooth disease type 2E (CMT2E) is a rare inherited nerve disease. It weakens the feet, legs and hands,
and there is no cure yet. It is caused by changes in one gene, called **NEFL**.

What doctors have learned about people with it is scattered across more than a hundred research papers. To answer a simple question,
such as "who else has this gene change, and how did it affect them?", someone has to find and read those papers one by one.

**This project gathers those published cases in one free place that anyone can search, download and check.** Beside each
person, and nearly every result, are the words in the paper that it came from, and most of them open the paper at that spot.

**[Open the web page](https://jberon.github.io/cmt2e-evidence/)** to look up a gene change, a symptom, a country or a paper.
Or **[download everything as one Excel file](cmt2e-evidence.xlsx)**.

![Every published person here, by gene change and the age when it began](summaries/figures/people-by-change.svg)

> **Status: version 0.20.0, a pre-release.** AI read the papers. **No person has checked any row against its paper yet**, and
> no clinician or geneticist has reviewed the whole. Open the paper before you rely on a value. Corrections are very
> welcome: [how to report one](CONTRIBUTING.md).
>
> **This is not a patient registry and not medical advice.** Do not use it to diagnose anyone, to classify a change for a
> patient, or to guide treatment.

## What is in it

168 people from 50 papers, carrying 43 different NEFL changes. Twelve of them may be repeats of someone else here, so the
number of different people is between 156 and 168. Where the papers say so, you will find:

- the age when it began, the family, and whether the change was new (de novo) or inherited
- how 83 of them walk, and at what age: without an aid, with braces, with an aid, or in a wheelchair
- 1,133 nerve test results, 124 severity scores, 225 muscle strength grades and 1,110 MRI measurements of muscles and nerves
- signs and symptoms, biopsies and blood tests

Around those people:

- 117 NEFL changes: 93 that papers name, and 24 that only ClinVar lists as disease-causing. Each has ClinVar's class, how
  rare it is, its place on both versions of the human genome map, and its older names. The 75 that swap one building block of
  the protein for another also have the scores of two prediction programs
- 79 groups of patients who were tested, and how many of them had an NEFL change
- 78 laboratory studies from 47 papers: mice, patient cells, and tests of the altered protein

## What it shows so far

- **One gene, very different diseases.** With the change N98S, the disease began at about age 1 or 2. With T88P, the largest
  group here, it began at about 50, and the paper behind 22 of those 23 people describes mainly hereditary spastic
  paraplegia, a stiffness of the legs, and not typical CMT.
- **A search for "CMT2E" finds hardly any of these papers.** The 162 people with signs of the disease come from 47 papers. A search of
  PubMed for "CMT2E" finds 3 of the 47, and one for "NEFL" finds 28. The disease also goes by many names. The standard name closest to
  the paper's words is type 2E for 16 people, type 1F for 18, dominant intermediate G for 25 and hereditary spastic paraplegia for 22.
- **For half of the changes, no laboratory study was found.** That is 21 of the 43, carried by 64 people. Of the 47
  laboratory papers, 21 are about just two changes, N98S and E396K.
- **More than half are uncertain, disputed or missing in ClinVar**, the public record of what gene changes do. That is 24 of
  the 43, carried by 78 people.
- **Near the start of the protein, prediction programs give no evidence even for changes that are known to cause disease.** ClinVar
  lists 16 changes of one building block as disease-causing or likely so. For the 12 from position 90 on, the scores of AlphaMissense
  and ESM1b both count as evidence for disease. For P8R, P8Q, P8L and P22S, [neither does](summaries/CURATION.md#what-prediction-programs-say).
- **Much of what a trial would need has hardly been published.** Eight people were examined more than once with results, nine
  had a measured MRI, and three have a printed blood neurofilament value. No study was found that follows a group over time.
- **NEFL changes are rare among people tested for CMT.** Six countries have a tested group of 150 people or more. In the
  largest group from each, 1.0% to 2.8% had an NEFL change. Five of those six had left out people with a
  commoner cause, which makes the share look higher. The largest group that still counts them, in Taiwan, had 8 of 427 (1.9%).

## Where to start

| If you | Open |
|---|---|
| have one gene change in mind | [the web page](https://jberon.github.io/cmt2e-evidence/): everyone reported with it, and the words behind each result. There is also [a plain page for each change](https://jberon.github.io/cmt2e-evidence/change/), to print or send |
| plan a study or a trial | [what has been measured](summaries/OUTCOMES.md), [what each change looks like](summaries/PHENOTYPES.md), and [where people were found and which hospitals have published them](summaries/COHORTS.md) |
| develop or test a treatment | [models and laboratory studies](summaries/MODELS.md) |
| are choosing what to study next | [what is still missing](summaries/GAPS.md) |
| are writing up a new patient | [a form in Excel](https://jberon.github.io/cmt2e-evidence/new-patient.xlsx) that asks for the same facts as this dataset, and [what papers leave out about a person](summaries/GAPS.md#what-papers-leave-out-about-a-person) |
| classify gene changes | [the evidence for every change that ClinVar leaves open](summaries/CURATION.md) |
| look for a change under an old name | [every change on record](summaries/VARIANTS.md) |
| want a reading list | [the papers](summaries/LITERATURE.md), used and not used, or [all 183 as one file](docs/reading-list.ris) for Zotero or EndNote |
| want to run your own analysis | [`data/analysis.csv`](data/analysis.csv), one row per person, after [how to read the data](data/README.md). There are [short scripts in R and Python](examples/README.md) to start from |
| use a genome browser, or work with VCF files | [every change on both versions of the genome map](docs/genome/README.md), with links that open them |
| use genetics software | [a Phenopacket file for each person](phenopackets/README.md), the format that programs for rare diseases read |
| wrote one of these papers, or know one well | [check what is said about it here](https://jberon.github.io/cmt2e-evidence/#/check). Your corrections are worth the most |
| write software | [`datapackage.json`](datapackage.json), which describes every table and column in the Frictionless Data format |

## How far to trust it

| Question | Answer |
|---|---|
| Who read the papers? | AI models. Every paper with people in it was read twice, separately. Then 93 of the 168 people were read a third time by a stronger model that was not shown the results, and the other 75 were compared with a separate reading or with a copy of the printed tables made by script |
| Did the readings agree? | They found the same people and the same changes, and no number differed where both had one. They missed some results and gave some the wrong label. Those that were found are fixed, and [listed](accuracy/README.md) |
| Was the dataset then compared with the papers? | Yes, by AI. A stronger model compared 4,110 sentences made from it with the papers. It called 22 wrong, none of them about a person's gene change, age, signs or test results, and they are corrected. To test it, 175 mistakes had been hidden in the list. It caught 167. [The details](accuracy/README.md) |
| Is that the same as being right? | No. All the readers are models from one company, so they can share a mistake |
| Has a person checked it? | Not yet |
| Can I check it myself? | Yes, and you need no medical knowledge for it. [The checking page](https://jberon.github.io/cmt2e-evidence/#/check) shows one card at a time, opens the paper at the right words, and asks whether the two say the same. There is also [a check by script](#check-it-yourself) |
| Is it complete? | No. A 2017 review counted 320 people published up to July 2016. This dataset has only 43 of those years, from the review itself or from papers that may be reused, and 125 from later papers. [The 59 papers that belong here but could not be used](screening/not-included.csv) are listed with the reason |
| How current is it? | The searches were run on 22 and 23 December 2026. [A script](tools/new_papers.py) finds the papers that came after them. [CHANGELOG.md](CHANGELOG.md) says what each version added |
| How long did it take? | Two days, 22 and 23 December 2026. That is fast for so many papers, and one more reason to check a value before you use it |

Read [LIMITATIONS.md](LIMITATIONS.md) before you rely on any number, and [METHODS.md](METHODS.md) for how it was made.

## Where the papers came from

- **Every paper used allows it.** 76 have a Creative Commons licence, of which 29 forbid commercial use and 11 of those also
  forbid changed versions. The other 14 have a notice in PubMed Central that allows text mining. The terms of each one are in
  [`data/sources.csv`](data/sources.csv).
- **No paper behind a subscription was read.** For those, only what the free abstract says is used, and it is marked.
- **16 papers were left out for rights reasons, although most are free to read.** Together they describe more than 80 people.
- **The papers' texts and figures are not here.** What is here is facts, and short quotes that let you find the passage.

If you hold the rights to a paper and see a problem, please open an issue and it will be dealt with.

## If you or someone close to you has CMT2E

The people here are the ones whom doctors chose to write about, and those are often the unusual or the more severe ones. They
do not show how the disease will go for you or your family. Questions about your own results belong with your doctor or a
genetic counsellor. Please do not post anything about your own health here: everything on this site is public.

## What is where

| Folder | Holds |
|---|---|
| [`data/`](data/) | the tables, as plain CSV files. [SCHEMA.md](SCHEMA.md) explains every column |
| [`summaries/`](summaries/) | the pages listed above, and the charts. All are made from the tables |
| [`phenopackets/`](phenopackets/) | one file per person, for genetics software |
| [`docs/`](docs/) | the web page, the plain page for each change, the reading list, the files for genome browsers, and the form for a new patient |
| [`examples/`](examples/) | two short scripts to start from, in R and in Python |
| [`screening/`](screening/) | every paper that was looked at, and what was decided |
| [`accuracy/`](accuracy/) | the checks, and what they found |
| [`protocol/`](protocol/) | the instructions that the AI readers were given |
| [`tools/`](tools/) | the scripts that build and check everything |

## Check it yourself

**In your browser.** [The checking page](https://jberon.github.io/cmt2e-evidence/#/check) shows one person, patient group or laboratory study at a time, with short sentences
that are right or wrong. A button opens the paper, in most cases at the exact words. The 310 cards come in a random order that nobody chose, so
the answers show how often the dataset is wrong. They stay in your browser until you copy or send them. If you wrote one of the papers, you can
check just that one.

**By script.**

```
python3 tools/fetch_papers.py
python3 tools/check.py
```

The first command downloads the papers from the open data of PubMed Central into a folder called `papers/`. It takes a few minutes. The
second compares 2,114 of the 2,177 quotes with them, letter by letter, and runs every other check. The other 63 quotes come from four papers that
are not in PubMed Central. They are skipped, and the script says where to find those papers.

`sh tools/build.sh` rebuilds every file that is worked out from the others and then runs the same checks. You need Python 3, the package
`openpyxl` for Excel files, and `pdftotext` for four supplements that are PDF files.

The papers' texts are not shared here, because each has its own licence.

## Licence and citation

[CC BY 4.0](LICENSE): use it for anything, and say where it came from. Please cite it with [CITATION.cff](CITATION.cff), and
cite the original papers too, because they are the evidence.

The licence covers this dataset, its guides and its scripts, © 2026 Joshua Beron. It does not cover:

- the short quotes from papers. They stay under the terms of each paper, which are in [`data/sources.csv`](data/sources.csv)
- the titles of papers, and what comes from ClinVar, dbSNP, gnomAD, UniProt, AlphaMissense, ESM1b and the Human Phenotype Ontology.
  Each has its own terms
- the typeface of the web page, which is under the [SIL Open Font License](tools/page/fonts/OFL.txt)

Made by [Joshua Beron](https://github.com/jberon) with Claude, an AI model from Anthropic. Signs and symptoms use the
[Human Phenotype Ontology](https://hpo.jax.org), release 2026-12-09. Classes come from
[ClinVar](https://www.ncbi.nlm.nih.gov/clinvar/), and frequencies from [gnomAD](https://gnomad.broadinstitute.org) by way of
[dbSNP](https://www.ncbi.nlm.nih.gov/snp/) and the [European Bioinformatics Institute](https://www.ebi.ac.uk/proteins/api/). The scores are
those of [AlphaMissense](https://doi.org/10.1126/science.adg7492) and [ESM1b](https://doi.org/10.1038/s41588-023-01465-0), by way of
[ProtVar](https://www.ebi.ac.uk/ProtVar/). All were read on 23 December 2026.
