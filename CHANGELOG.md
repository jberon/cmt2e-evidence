# Changes

## 0.13.0 (2026-12-23)

**Mistakes in version 0.12.0, now put right.** No number copied from a paper for a person was wrong, but these were:

- It said that only 2 of the 40 changes had published treatment work, and that the other 38 had none. That was wrong, because the list of
  laboratory studies had 9 entries and had missed most of them, mice with P8R and P22S among them. The list now has 78 entries from 47 papers. At least one laboratory
  study was found for 22 of the 43 changes that people here carry. A review that is not a study (PMID 31689415) was taken out.
- In `analysis.csv`, the nerve results of five people were mixed from more than one visit, and those of a sixth were averaged over two points of the same nerve. Each
  person's nerve results now come from one visit, with the age at it.
- CURATION.md counted new changes and affected relatives once for each person. It now counts them once for each family.
- `gnomad_af` held some frequencies from other studies than gnomAD. They are now apart, and each has its source.
- Three severity scores that the paper marks "ND", which means not done, were listed as scores. They are removed.
- The hearing loss of one person (PMC4262589-1) was missing, and the class of a change that a paper calls "probably pathogenic" was filed under another scale.
- Some people who may be the same as someone else here were not marked. 12 are now, where 7 were before.
- The places of two deletions on the genome were one letter too low.
- "E397K is mouse numbering" was only half true: some older human papers count one position higher as well.
- Some totals did not agree from one page to another. A script now compares the numbers in the guides with the data.

**New people and papers**

- A second search looked inside full papers and their supplementary files. It added 24 papers and 9 people, and showed that the first screen had left out three papers that belong
  here. [METHODS.md](METHODS.md) has the details, and [`screening/second-search.csv`](screening/second-search.csv) has every paper.
- 90 papers, 168 people (between 156 and 168 different ones) from 113 families, 117 NEFL changes of which 43 are carried by people here, 1,133 nerve results and 124 severity scores.

**New tables**

- `families`: de novo changes, whether affected relatives carry the change, and whether families have it from one shared ancestor, with the paper's words
- `strength`, `imaging`, `biopsies` and `blood_tests`: muscle strength, MRI of muscles and nerves, biopsies, blood tests
- `group_results`: results that a paper gives only for a group
- `cohorts`: 79 groups of people who were tested, and how many had an NEFL change
- `published_counts`: how many people a 2017 review counted for each change
- `variant_summary` and `variant_literature`: everything here on each change, and every paper that reports it, used here or not
- `variants` now lists every change that a person here carries, that a paper found here names, or that ClinVar lists as disease-causing, with ClinVar's class, places on both
  builds of the genome, and older names

**New columns**

- `analysis`: `sensory_ataxia` and `cerebellar_signs` stand apart from `ataxia`, because most papers do not say which kind of ataxia they saw. `brain_mri`, `romberg_sign`,
  weakness in arms and legs, the age at the nerve study, the country, and whether the change is new in the family are there too.
- `models_and_therapies`: `license` gives the reuse terms of each laboratory paper.
- `duplicates`: 18 comparisons, each with the reasons in plain words and what would settle it. There were 12.

**New ways to read it**

- [The web page](https://jberon.github.io/cmt2e-evidence/) is rebuilt: a page for every change, person and paper, search by change, older name, sign, country or author, a table
  of the nerve tests and severity for each change, charts, and drawings that fit a phone.
- [`summaries/`](summaries/) has five new pages: [what has been measured](summaries/OUTCOMES.md), [where people were found](summaries/COHORTS.md),
  [models and laboratory studies](summaries/MODELS.md), [the papers](summaries/LITERATURE.md) and [what is still missing](summaries/GAPS.md).
- [SCHEMA.md](SCHEMA.md) explains all 411 columns of the 26 tables, and `datapackage.json` describes them for software.
- The Excel file stores numbers as numbers, and links to every paper.

**Checked**

- Claude Fable read the new material without seeing the dataset: 13 rows about people, 225 strength grades, 48 group results, 27 blood tests and 64 groups of patients. No value for a
  person was wrong. It found three biopsies that had been missed and a wrong detail in 20 of the 64 groups, all put right.
- The signs that Claude Fable had recorded for 86 people were compared with those here, one by one. The signs that PMC4782242-1 does not have, and a normal EEG of PMC11091643-2, were
  missing and are added.
- The terms of the 86 papers from PubMed Central were compared with its own records. All were as recorded. PubMed marks none of the 90 papers as retracted.
- The six people with axonal CMT in PMC6562034 turned out to be the six of PMC3242783. Their group results are marked as people who are listed here.

**If a script of yours reads these files**

- The pages moved to `summaries/`, the scripts to `tools/`, the lists of wordings to `tools/maps/`, and `datapackage.json` to the top folder.
- `individuals`: `segregation_confirmed` and `segregation_method` moved to `families`. `affected` and `family_key` are new.
- `analysis`: `family` is now `family_key`.
- `sources`: `cohort_country` is now `country`.
- `variants`: `clinvar_ids` is now `clinvar_id`, and `gnomad_af` is now four columns. `individuals_count` and `has_mouse_model` are now in `variant_summary`. `lovd`,
  `targeted_by` and `haplotype_coverage_note` are gone.
- `models_and_therapies`: `therapy_id` is now `study_row_id`, `model_system` is `model`, `approach` is split into `study_kind` and `intervention_tested`, and `status` and `quote_verified` are gone.

## 0.12.0 (2026-12-22)

**New**

- [A web page](https://jberon.github.io/cmt2e-evidence/) for browsing the people reported with each gene change.
- `cmt2e-evidence.xlsx`: every table in one Excel file, with a guide to all the columns.
- `data/analysis.csv`: one row per person, with grouped values ready for analysis.
- `data/phenotypes.csv`: signs and symptoms as Human Phenotype Ontology terms, with the full map in `phenotype_map.csv`.
- `other_genetic_findings` in `individuals.csv`, and an explanation of every column in `datapackage.json`.

**Checked**

- The other 27 papers with patients were read a third time by a stronger model that was not shown the dataset, and every cell of
  the largest patient table (PMC8830812, 38 people) was compared by script. With that, all 159 people have a check beyond the
  first two readings. No printed number had been copied wrongly.

**Fixed**

- Four nerve results in PMC4227917 were missing and are added.
- Five results that papers give for all nerves, all sensory nerves or distal muscles were stored as results for the legs.
- Three values meant something else in the paper: an age at diagnosis stored as age at examination (PMC10345048), the start of one
  episode stored as the onset of the disease (PMC8926773), and a hearing loss described in mice (PMC4262589).
- Smaller changes and new notes are listed in `accuracy/third-reading.csv`.
- 66 papers, 159 people, 40 variants, 1,133 nerve findings, 104 severity scores.

## 0.11.0 (2026-12-22)

- **Two new pages for readers, made from the same data.** [PHENOTYPES.md](summaries/PHENOTYPES.md) shows what each variant
  looks like in published patients. [CURATION.md](summaries/CURATION.md) gathers the evidence for variants that ClinVar calls
  uncertain or does not list. `make_summaries_md.py` writes both. No data changed.

## 0.10.0 (2026-12-22): first public version

- **Stricter rights rule.** Only papers with an open licence or a text-mining notice are used now. Twelve
  papers without one, most of them free to read, were taken out with everything drawn from them: 50 people, 4 variants, 129 nerve
  findings and 10 scores. They are listed in `screening/not-included.csv`.
- Long prose quotes were cut to the sentence that supports the row.
- 66 papers, 159 people, 40 variants, 1,129 nerve findings, 104 severity scores.

## 0.9.0 (2026-12-22)

- **Ten of the hardest papers (50 people) were read a third time by a stronger model that was not shown
  the dataset.** No recorded number was wrong. It found 44 missing nerve results, 40 of them in one
  supplementary table (PMC3242783), and the inheritance of six people. All are added. A second look at
  the other supplements gave one more value, the onset age in PMC4782242.
- **Fixed:** eight visual evoked potential times were stored as lower-limb nerve results and are now
  only in `cns_involvement`; three people were marked heterozygous where the paper does not say so;
  onset printed as "∼1.5" is now 1.5 for four children; `CMAP` and `SNAP` are spelled one way.
- 19 papers that had only been searched for NEFL were read in full and are now in `sources.csv`. None
  adds an NEFL case. An earlier note that no carrier is described in them was wrong for PMC4545408: two
  people there carry an NEFL variant beside a different genetic cause.
- 78 papers, 209 people, 44 variants, 1,258 nerve findings, 114 severity scores.

## 0.8.0 (2026-12-22)

- **Supplementary files were read for the first time.** Nine papers had tables describing NEFL
  carriers. They name the two variants PMC11707620 left unnamed, give nerve values for the three
  patients in PMC10789325, describe the PMC8418338 donor, and add 14 people from four papers.
- Three more papers were read in full: PMC10174204, PMC8409130 and PMC4994270 (4 people).
- 59 papers, 209 people (between 202 and 209 distinct), 44 variants, 1,222 nerve findings, 114 severity
  scores.
- **Fixed: 14 nerve results were stored as "not reported" when the paper says "no response"**
  (PMC3242783 and PMC8340036 print "NR" and define it that way). Added a release check for it.
- The p.Pro8Arg donor in PMC8418338 carries c.22_23delinsAG, not c.23C>G. It is now a separate variant,
  and the donor is no longer a possible repeat of the Taiwanese patients.
- `sources.csv` has a new column, `supplement`.

## 0.7.0 (2026-12-22)

- 54 papers, 191 distinct people, 41 variants, 1,178 nerve findings, 111 severity scores.
- Removed 14 nerve rows that recorded one finding twice because the two readings had worded it
  differently, and added a release check so it cannot recur.
- c.296A>C and c.2T>G were looked up in ClinVar and are not there.
- Two variants whose paper prints no notation are now marked "cannot be looked up" instead of
  "not in ClinVar".

Versions before 0.10.0 were working drafts and were not published. Numbers in their notes include papers that have
since been taken out.

## Planned

- A person checks a sample of rows against the papers. This is needed before version 1.0.
