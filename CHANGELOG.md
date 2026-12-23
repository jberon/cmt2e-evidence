# Changes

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

- **Two new pages for readers, made from the same data.** [PHENOTYPES.md](PHENOTYPES.md) shows what each variant
  looks like in published patients. [CURATION.md](CURATION.md) gathers the evidence for variants that ClinVar calls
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
- Ask authors and publishers of the papers left out for permission to include them.
