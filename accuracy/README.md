# What the checks found

Two readings that agree are not proof that they are right. So all 168 people have had one more check, by AI or by script:

- **93 people** were read a third time by a stronger model that was not shown the dataset.
- **75 people, from 5 papers**, were compared with a separate reference made from the paper.

**No person has made or checked any of this.** A person checking a sample is still to come.

In short: no printed number had been copied wrongly for any person, but three scores that a paper marks as not done had been stored as if they
were scores. Apart from that, the checks found missing results, wrong labels, and mistakes in the table of tested groups, which was the weakest part.

**After that, the whole dataset was taken apart into sentences**, and the stronger model compared 4,110 of them with the papers. It called 22 wrong, and none of
those is about a person's gene change, sex, age, signs or test results. To see how well it looks, 175 mistakes had been hidden in the list. It caught 167.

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

Everything it found is fixed.

The papers of the first round are PMC10789325, PMC11091643, PMC13100818, PMC3242783, PMC4439312, PMC5991776, PMC6224714 and PMC8926773. Papers
with people were then searched again for tables that never print the gene name. One more value turned up: the age at onset of the patient in PMC4782242.

## Every sentence compared with its paper

Almost everything in the dataset can be written as short sentences, such as "The disease began at age 12". [The checking page](https://jberon.github.io/cmt2e-evidence/#/check)
shows them. For this check, notes and results of groups were added, and the MRI measurements, which a script had copied, were left out. That made 4,285 sentences about 118 papers.
A script first made 175 of them wrong: it changed a number, a nerve or a side, or put in a sentence from another paper. Then Claude Fable compared every sentence with the paper. It did
not know which ones had been changed.

**It caught 167 of the 175 planted mistakes**, which is 95% (likely range 91% to 98%). The eight that it missed are five signs, one nerve, one kind of laboratory study and one cause that had been
ruled out. No mistake was planted in the gene changes themselves, so how well it looks there is not known.

This is what it said of the other 4,110:

| Sentences about | Checked | Wrong | Not exact | Could not tell |
|---|---:|---:|---:|---:|
| a person: gene change, sex, age, family, signs, walking, scores, nerve tests, strength, biopsies and blood tests | 2,995 | 0 | 3 | 22 |
| what a paper does not say about a person, which only the checking page has | 110 | 7 | 3 | 1 |
| groups that were tested, and results for groups | 427 | 7 | 6 | 1 |
| laboratory studies | 289 | 0 | 1 | 13 |
| gene changes that a paper only names | 45 | 2 | 1 | 3 |
| notes | 244 | 6 | 2 | 13 |
| **All** | **4,110** | **22** | **16** | **53** |

- **Wrong or not exact, 38:** [`statement-check.csv`](statement-check.csv) lists each one with what was decided. Two stay as they were, and the others were corrected in version 0.16.0. Six of them
  come from one mistake about a single paper, PMC6562034.
- **Could not tell, 53:** the fact stands in a supplement or in another paper that it had not been given. Each was looked up there. The country of one group turned out to be only the address of the authors,
  and one note was shortened. The others were right.
- **Not in the sentences, 206:** it also listed what the papers say and the sentences do not. Most of that stands in columns that the sentences had left out, or is left out of this dataset on purpose, such as what the
  laboratory studies found. What was worth having was added, for example nerve results that a paper gives only in words.

## What this does not show

- Most of these people come from tables. Facts in running text are harder, and only a few were tested against a separate reference.
- A comparison with a table does not test what the paper says about the same people in its text.
- The third reading and the check of sentences were made by the same company's models. They are stronger than a repeat, but not independent.
- Mistakes were also found outside these checks. PMC3242783 and PMC8340036 print "NR" and define it as "no response". Both first readings copied "NR", which in this dataset
  means "not reported", for 14 nerve results. That was fixed in version 0.8.0, and a release check now catches it.
- A script reading a table cannot notice a mistake in the table itself.
- The laboratory studies, the families and the changes named in papers have not had a third reading. Their sentences were compared with the papers in the last check.
- Comparing sentences with a paper finds what is wrong. It is less good at finding what is missing.

Two smaller models that run on a laptop were tried as extra readers. They copied simple table values correctly but made up DNA changes, so nothing from them is
used.

## Run them

```
python3 accuracy/gold/family/score.py
```

and the same for the other four folders. None of them needs the papers' texts.
