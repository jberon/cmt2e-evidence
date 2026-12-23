# What the checks found

Two readings that agree are not proof that they are right. So all 168 people have had one more check, by AI or by script:

- **93 people** were read a third time by a stronger model that was not shown the dataset.
- **75 people, from 5 papers**, were compared with a separate reference made from the paper.

**No person has made or checked any of this.** A person checking a sample is still to come.

In short: no printed number had been copied wrongly for any person, but three scores that a paper marks as not done had been stored as if they
were scores. Apart from that, the checks found missing results, wrong labels, and mistakes in the table of tested groups, which was the weakest part.

## How the first two readings compared

The first two readings found the same people. This is how often they differed over one of the 160 rows from the first search. No two readings gave
different numbers for the same thing.

| Column | Rows that differed | How |
|---|---:|---|
| sex | 1 | one reading had left it blank |
| age when it began, as a number | 2 | the same |
| one or two copies changed | 4 | the same |
| age when examined | 6 | the same |
| severity scores | 37 | the same scores in another order |
| the NEFL change | 79 | the same change written in another way, except in 3 that only a supplement names |
| inheritance | 55 | one reading had left it blank in 34, and the wording differed in 21 |
| the paper's name for the disease | 78 | other words, or one reading had more of them |
| signs and symptoms | 126 | the same |

Every difference is in [`adjudication-log.csv`](adjudication-log.csv), with what was kept and why. For the nerve results, the `agreement` column of
`electrophysiology.csv` says which reading recorded each one.

## Compared with a separate reference

| Reference set | How it was made | People | Matched |
|---|---|---:|---:|
| `family`: PMC6859411, PMC13033916 | separate AI reading | 7 | 102 of 113 |
| `cohort`: PMC8830812, CMT1F block of Table 2 | separate AI reading | 9 | 128 of 128 |
| `kim`: PMC8830812, all of Tables 2 and 3 | script | 38, including those 9 | 1,777 of 1,777 |
| `prose`: PMC5580821, facts found only in running text | separate AI reading | 5 | 15 of 17 |
| `parsed`: PMID 32979786, Table 1 | script | 25 | 525 of 525 |

The ones that did not match:

- **family, 11:** all wording. Examples are "dominant" against "autosomal dominant", "Portugal" against "Portuguese", and a missing "proband" in
  the relationship column. Every age, change, nerve value and score matched.
- **prose, 2:** one fact about two people, that a DNA test confirmed who the father was. The data had no place for it. It is now in the notes of
  `families.csv`, so the script reports 17 of 17. The result as first measured is in `gold/prose/score-as-measured.csv`.

`prose` also tests the opposite mistake: giving one patient's finding to another. None was found.

The paper behind `kim` marks a score that was not done as "ND". The scripts count that as no score. Two more reference sets, covering four papers, were removed with those papers
in version 0.10.0.

## Read a third time

Two readings by one model can miss the same thing. So the papers without a reference set were read again by a stronger model, Claude Fable, that was not shown the dataset.
Every difference was then checked against the paper by Claude Opus. [`third-reading.csv`](third-reading.csv) lists what was found and what was done.

| Round | What was read | What it found |
|---|---|---|
| 1 | 33 people in eight of the hardest papers | The same people, changes and scores, and no difference in a number that both had. **44 nerve results were missing**, 40 of them in one supplementary table that lists patients by number and never prints the gene name. Some results had the wrong label |
| 2 | 51 people in 28 more papers | The same people and changes, and no difference in a number. Four nerve results were missing. Some meanings were wrong, such as an age at diagnosis stored as the age when examined |
| 3 | 13 rows in the nine papers of the second search (9 people and 4 confirmed repeats) | The same people and changes, and no wrong value |
| 3 | 225 strength grades, 48 group results and 27 blood tests | No difference |
| 3 | Nerve and muscle biopsies | **Three biopsies had been missed** |
| 3 | 64 groups of patients who were tested | **A wrong detail in 20 of them**, such as how many were tested, or whether everyone counted had been tested for NEFL |
| 4 | How people walk, in the 49 papers with people other than PMC8830812 | All 80 facts were found again with the same value. **Eight had been left out**, and one age was wrong |

Everything it found is fixed. The groups in `cohorts.csv` had already been read twice, so expect more mistakes there than elsewhere.

The papers of the first round are PMC10789325, PMC11091643, PMC13100818, PMC3242783, PMC4439312, PMC5991776, PMC6224714 and PMC8926773. Papers
with people were then searched again for tables that never print the gene name. One more value turned up: the age at onset of the patient in PMC4782242.

## What this does not show

- Most of these people come from tables. Facts in running text are harder, and only a few were tested against a separate reference.
- A comparison with a table does not test what the paper says about the same people in its text.
- The third reading came from the same company's models. It is a stronger check than a repeat, not an independent one.
- Mistakes were also found outside these checks. PMC3242783 and PMC8340036 print "NR" and define it as "no response". Both first readings copied "NR", which in this dataset
  means "not reported", for 14 nerve results. That was fixed in version 0.8.0, and a release check now catches it.
- A script reading a table cannot notice a mistake in the table itself.
- The laboratory studies, the families and the changes named in papers have not had a third reading.

Two smaller models that run on a laptop were tried as extra readers. They copied simple table values correctly but made up DNA changes, so nothing from them is
used.

## Run them

```
python3 accuracy/gold/family/score.py
```

and the same for the other four folders. None of them needs the papers' texts.
