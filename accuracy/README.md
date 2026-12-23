# Accuracy, as measured

Two readings agreeing does not show that they are right. So all 159 people have had one more check, by AI or by script:

- **75 people, from 5 papers**, were compared with a separate reference made from the paper.
- **84 people, from 35 papers**, were read a third time by a stronger model that was not shown the dataset.

**No person has made or checked any of this.** A person checking a sample is still to come.

## Compared with a separate reference

| Reference set | How it was made | People | Matched |
|---|---|---:|---:|
| `family`: PMC6859411, PMC13033916 | separate AI reading | 7 | 102 of 113 |
| `cohort`: PMC8830812, CMT1F block of Table 2 | separate AI reading | 9 | 128 of 128 |
| `kim`: PMC8830812, all of Tables 2 and 3 | script | 38, including those 9 | 1,777 of 1,777 |
| `prose`: PMC5580821, facts found only in running text | separate AI reading | 5 | 15 of 17 |
| `parsed`: PMID 32979786, Table 1 | script | 25 | 525 of 525 |

## The ones that did not match

- **family, 11:** all wording. Examples are "dominant" against "autosomal dominant", "Portugal"
  against "Portuguese", and a missing "proband" in the relationship column. Every age, variant,
  nerve value and score matched.
- **prose, 2:** one fact about two people, that paternity was confirmed by a DNA test. The data had
  no column for it. `segregation_method` was then added, so the script now reports 17 of 17. The
  result as first measured is in `score-as-measured.csv`.

`prose` also tests the opposite mistake: giving one patient's finding to another. None was found.

Two more reference sets, covering four papers, were removed with those papers in version 0.10.0.

## A third reading of 84 people

### First round: 33 people, eight papers

Two readings by one model can miss the same thing. So eight of the hardest papers without a reference
set were read again by a stronger model (Claude Fable) that was not shown the dataset:
PMC10789325, PMC11091643, PMC13100818, PMC3242783, PMC4439312, PMC5991776, PMC6224714 and
PMC8926773. Every difference was then checked against the paper by Claude Opus.

- **It found the same 33 people**, with the same sex and variant for each, and the same 13 scores.
- **No number that both recorded differed**, across more than 300 nerve results.
- **It found 44 nerve results the dataset had missed.** 40 are in Table S1 of PMC3242783, which lists
  patients by number and never prints the gene name, so a search for "NEFL" had passed over it. The
  same table gave the inheritance of six people.
- **It exposed coding mistakes.** Eight visual evoked potential times were stored as lower-limb nerve
  results. Three people were marked heterozygous where the paper does not say so. Four onset ages
  printed as "∼1.5" were kept as words instead of numbers.

All are fixed. [`third-reading.csv`](third-reading.csv) lists each one. After this, the other
supplementary files of papers with patients were checked again for tables that never print the gene
name. One more value turned up: the age at onset of the
patient in PMC4782242.

### Second round: 51 people, 27 papers

The same method was then used on every remaining paper with patients.

- **It found the same people**, with the same sex and variant for each.
- **No number that both recorded differed**, across 85 nerve results and scores.
- **It found four missing nerve results**, given in words in PMC4227917.
- **It found labels and meanings that were wrong.** Five results for all nerves, all sensory nerves or distal muscles were stored as
  leg results. An age at diagnosis was stored as an age at examination. A hearing loss came from a sentence about mice.
- **It questioned one label.** PMC5749682 prints the same patient label for two different gene findings. It was most likely used
  twice, and the row says so.

## What this does not show

- Most of these people come from tables. Facts in running text are harder, and only a few were
  tested.
- A comparison with a table does not test what the paper says about the same people in its text.
- The third reading came from the same company's models. It is a stronger check than a repeat, not an
  independent one.
- A mistake was later found outside these sets. PMC3242783 and PMC8340036 print "NR" and define it as
  "no response". Both readings copied "NR", which in this dataset means "not reported", for 14 nerve
  results. It was fixed in version 0.8.0, and a release check now catches it.
- A script reading a table cannot notice a mistake in the table itself.

## Run them

```
python3 accuracy/gold/family/score.py
```

and the same for the other four folders. None of them needs the papers' texts.
