# How this was made

## 1. Search and screening

Europe PMC was searched on 22 December 2026:

```
(NEFL) AND ("Charcot-Marie-Tooth" OR CMT1F OR CMT2E OR CMTDIG) AND (mutation OR variant OR patients OR family)
```

It returned 621 records. AI screened titles and abstracts against the written criteria in
[`protocol/SCREENING.md`](protocol/SCREENING.md): 113 went forward and 508 were excluded. A second,
blind screen of 62 randomly chosen records made the same decision on all 62. Every decision and
reason is in [`screening/screened.csv`](screening/screened.csv). Three non-English papers were
excluded, and conference abstract books were not searched.

## 2. What happened to the 113 papers

| | Papers |
|---|---:|
| Read in full twice and in the dataset (39 report at least one individual, 6 give only group data or none) | 45 |
| Read in full once and in the dataset; none reports an individual counted as an NEFL case | 19 |
| In the dataset from their supplementary tables; main text searched for NEFL but not read in full | 2 |
| Subscription only | 28 |
| Left out for rights reasons | 15 |
| Preprint of a paper already included (2), or a thesis not obtained (1) | 3 |
| Not online | 1 |

The 47 that are not in the dataset are listed one by one in
[`screening/not-included.csv`](screening/not-included.csv).

**The rights rule.** A paper is used only if it carries an open licence, or a notice in its PubMed Central
copy that it is available for text mining. Being free to read is not enough. A paper with neither is
left out, and so is one that itself reserves text-and-data-mining or AI rights. The rule was tightened in
version 0.10.0. Before that, only a clause in the paper itself was looked for, not the publisher's website terms.

## 3. Reading

Each paper that reports individual people was read twice by an AI model (Anthropic's Claude Sonnet), in separate readings that
could not see each other, from the same instructions
([`protocol/EXTRACTION.md`](protocol/EXTRACTION.md)). In the first five papers, a pilot, one
clause differed between the two sets of instructions; they were identical after that.

The main rules: copy what the paper prints, never infer or convert, never give a group's average
to a person, and attach an exact quote. Quotes are kept to the sentence or table cells needed to find the fact.

Supplementary files came from the open-access copies that the US National Library of Medicine
publishes. Nine papers had supplementary tables that describe NEFL carriers; those were read twice in
the same way. The `supplement` column in `data/sources.csv` records what was done for each paper.

Nineteen papers were first searched for every mention of NEFL and then read in full once. None adds a
person. One, PMC4545408, describes two people who carry a rare NEFL variant (p.Ala195Val, p.Gln537Arg)
but whose disease the authors attribute to another gene. They are named in `data/sources.csv` and are
not counted as NEFL cases.

35 papers (84 people) were then read a third time by a stronger model (Claude Fable), which saw the instructions and the papers but not the dataset. What it found is in
[accuracy/README.md](accuracy/README.md).

## 4. Settling differences

A script compared the two readings and applied fixed rules. Where they worded something
differently, it kept the wording that appears in the paper. Every settled difference after the
pilot is in [`accuracy/adjudication-log.csv`](accuracy/adjudication-log.csv), except choices of
quote. Harder cases were judged by a stronger model (Claude Opus).

Of 1,133 nerve findings, 1,078 were recorded by both of the first two readings and 7 by one of them.
The other 48 come from the third reading and were each checked against the paper by Claude Opus. The
`agreement` column says which is which.

## 5. Variants

Each printed change was checked base by base against NM_006158.5, then matched to the 829 NEFL
records in ClinVar on 23 December 2026 (UTC). Where a paper prints only the protein change, the
DNA change was filled in only if a single one-base change could produce it. Each step is in
`normalisation_note`.

## 6. People reported twice

Papers with the same variant and an overlapping group or country were compared. One row is a
confirmed repeat of a person in another paper, so 160 rows are 159 people. Seven more rows are
marked as possible repeats that cannot be settled from what is printed, so the true number is between
152 and 159. The first seven of the twelve judgements were made twice, separately, with the same
result; number 6 was then settled by a supplementary table. The other five were made once.

## 7. Files worked out from the others

`data/phenotypes.csv` applies `phenotype_map.csv`, which lists every wording of a sign or symptom and the Human Phenotype
Ontology term it was given (release 2026-12-09). `data/analysis.csv` groups wording with `analysis_groups.csv`. Claude
Opus made both lists. Neither file adds a reading of a paper. The Excel file, the web page and the summary pages are made
from the same data by script.

## 8. Checks

`check.py` runs the release checks: links between tables, allowed values, numbers, counts, unique
keys, repeated findings, results stored as a bare `NR`, and every quote against its paper's text. All passed for this version,
including the quote check, which was run on the source texts before release.
