# Published NEFL (CMT2E) case evidence

## What this is, in plain words

Charcot-Marie-Tooth disease type 2E (CMT2E) is a rare inherited nerve disease. It weakens the feet, legs
and hands, and there is no cure yet. It is caused by changes in one gene, called **NEFL**.

What doctors have learned about people with it is scattered across dozens of research papers. To answer
a simple question, such as "who else has this gene change, and how did it affect them?", someone has to
find and read those papers one by one.

**This project puts those published cases in one free table that anyone can download and check.** It shows:

- the published people with each gene change, and what the papers say about their symptoms, age at onset
  and nerve tests
- the short sentence or table row in the paper behind each person and each nerve result, so anyone can check it
- which gene changes have published treatment research aimed at them, and which have none

**The easiest way in: [download everything as one Excel file](cmt2e-evidence.xlsx).** Or save
[this page](docs/index.html) and open it in a browser to look people up by gene change.

The aim is to save CMT2E researchers time and to show where the gaps are. It is not complete yet, and it
contains only what is already published: no names and no private medical records. It uses only papers that are
openly licensed or that may be read by software, and it never includes the papers themselves.

## In technical terms

An open, checkable record of published people with a variant in NEFL (CMT2E, also reported as CMT1F
and CMTDIG). One row per person, one row per nerve finding, one row per variant, with a short quote from
the paper behind every person and every nerve finding.

> **Status: v0.12.0, a pre-release.** The papers were read by AI. **No person has
> checked any row against its paper yet** (`verified` is `no` on every row). If you use a value,
> open the paper and check it. Corrections are very welcome: see [CONTRIBUTING.md](CONTRIBUTING.md).

**This is not a patient registry and not medical advice.** Do not use it to diagnose anyone, to
classify a variant for a patient, or to guide treatment.

## What it shows so far

159 people from 41 papers, carrying 40 variants. Seven of the 159 may be repeats of someone else
here, so the number of distinct people is between 152 and 159.

- **Many published variants are unresolved in ClinVar.** 14 of the 40 are of uncertain
  significance there (28 people here). Another 4, carried by 7 people, were searched for and are
  not in ClinVar at all.
- **Almost all variants have no published treatment work aimed at them.** 2 of the 40 do:
  p.Glu396Lys and p.Asn98Ser. The other 38 are carried by 125 of the 159 people.
- **One of the largest groups does not look like classic CMT.** p.Thr88Pro has 23 published
  carriers here. 22 come from one 2020 paper describing a mainly hereditary spastic paraplegia
  picture.

## Where to start

| If you | Open |
|---|---|
| have one gene change in mind | [`docs/index.html`](docs/index.html), a page to save and open in a browser: everyone reported with it, and the words in the paper behind each person |
| develop or test a treatment, or plan a study | [PHENOTYPES.md](PHENOTYPES.md): age at onset, nerve results, hearing and severity for each of the 17 variants with three or more people |
| classify variants | [CURATION.md](CURATION.md): the variants with published patients that ClinVar calls uncertain or does not list, with links to the papers |
| want to know what has been published on one variant | [VARIANTS.md](VARIANTS.md): all 40 on one page |
| work in Excel | [cmt2e-evidence.xlsx](cmt2e-evidence.xlsx): every table in one file, with a guide to the columns |
| want to run your own analysis | [`data/analysis.csv`](data/analysis.csv): one row per person, with the wording of different papers grouped so it can be compared |
| want to combine this with other data | [`data/phenotypes.csv`](data/phenotypes.csv): signs and symptoms as standard Human Phenotype Ontology (HPO) terms |

## The files

| File | Rows | One row is |
|---|---:|---|
| [`data/analysis.csv`](data/analysis.csv) | 160 | one person, with grouped values. Worked out from the other files |
| [`data/phenotypes.csv`](data/phenotypes.csv) | 1,286 | one sign or symptom for one person, as an HPO term: 109 terms, 126 people |
| [`data/individuals.csv`](data/individuals.csv) | 160 | one person as one paper reports them (159 people after one confirmed repeat) |
| [`data/electrophysiology.csv`](data/electrophysiology.csv) | 1,133 | one nerve finding for one person |
| [`data/scores.csv`](data/scores.csv) | 104 | one severity score for one person |
| [`data/variants.csv`](data/variants.csv) | 40 | one variant, on NM_006158.5, linked to ClinVar and dbSNP |
| [`data/sources.csv`](data/sources.csv) | 66 | one paper, and how much of it was read |
| [`data/models_and_therapies.csv`](data/models_and_therapies.csv) | 9 | one published model or treatment approach |
| [`data/duplicates.csv`](data/duplicates.csv) | 12 | one judgement on whether two papers describe the same person |

They are plain CSV files that open in Excel. `NR` always means "the paper does not say", never
"normal" or "absent". [`data/README.md`](data/README.md) explains how to read them.

## How far to trust it

| Question | Answer |
|---|---|
| Who read the papers? | An AI model. The 41 papers that report individual people were read twice, in separate readings with the same instructions. 35 of them were then read a third time by a stronger model that was not shown the results |
| Did the two readings agree? | They found the same people and variants, and no number differed where both recorded one. Differences in wording were settled by written rules |
| Is that the same as being right? | No. All readings used the same family of models, so they can share a mistake |
| Was it checked again? | Yes, by AI or script, for all 159 people. 84 had the third reading. The other 75 were compared with a separate AI reading or with a scripted copy of the printed tables. No printed number was found to have been copied wrongly. The checks did find 48 missing nerve results and some values given the wrong meaning or label, now fixed. See [accuracy/README.md](accuracy/README.md) |
| Has a person checked it? | Not yet |
| Does it cover every published case? | No. 47 of the 113 papers that passed screening are not in it. [Each is listed with the reason](screening/not-included.csv) |

Read [LIMITATIONS.md](LIMITATIONS.md) before relying on any number, and
[METHODS.md](METHODS.md) for how it was made.

## Where the papers came from

- **No paper behind a subscription was used.** 28 papers are missing for that reason.
- **Every paper used has an open licence or, in 12 cases, a notice allowing text mining.** The terms are listed for each one in
  `data/sources.csv`.
- **Papers without that permission were left out**, even when free to read. There are 15. Between them they
  report at least 56 people who are not in this dataset.
- **The papers' texts and figures are not here.** What is here is facts, and short quotes that let you find
  the passage.

If you hold the rights to a paper and see a problem, please open an issue and it will be dealt with.

## Check it yourself

```
python3 check.py
```

`build.sh` rebuilds every file that is worked out from the others and then runs the same checks. The Excel file needs
`openpyxl`; nothing else needs more than Python 3.

The papers' texts are not redistributed here, so the check that compares
each quote with its paper is skipped unless you add your own copies to a `papers/` folder.

## Licence and citation

[CC BY 4.0](LICENSE). Please cite it using [CITATION.cff](CITATION.cff), and cite the original
papers too: they are the evidence. Signs and symptoms use the
[Human Phenotype Ontology](https://hpo.jax.org), release 2026-12-09. Quotes remain under each paper's own terms, listed in
`data/sources.csv`.
