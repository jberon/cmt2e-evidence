# How to read the data

Every table is a plain CSV file. It opens in Excel, and in any statistics program. The same tables are in one Excel file,
[`cmt2e-evidence.xlsx`](../cmt2e-evidence.xlsx). [SCHEMA.md](../SCHEMA.md) explains every column.

## Which table to open

| To find | Open | Linked by |
|---|---|---|
| **one row per person, ready for statistics** | `analysis.csv` | `record_id` |
| what a paper says about a person, with its own words | `individuals.csv` | `record_id` |
| families, new (de novo) changes, and whether affected relatives carry the change | `families.csv` | `family_key` |
| the family trees: who is drawn as affected, who was tested, and who carries the change | `family_trees.csv` | `family_key`, `record_id` |
| signs and symptoms under standard names | `phenotypes.csv` | `record_id` |
| nerve tests | `electrophysiology.csv` | `record_id` |
| severity scores | `scores.csv` | `record_id` |
| how people walk, and at what age | `walking.csv` | `record_id` |
| muscle strength | `strength.csv` | `record_id` |
| MRI of muscles and nerves | `imaging.csv` | `record_id` |
| biopsies, and blood tests | `biopsies.csv`, `blood_tests.csv` | `record_id` |
| which figures and videos show people with NEFL changes, their scans or their tissue | `pictures.csv` | `record_ids`, `family_key` |
| results given only for a group of people | `group_results.csv` | `source_id` |
| what a trial would measure, who has a published value of it, and each of these values | `baseline.csv`, `baseline_values.csv` | `measure`, `record_id` |
| the NEFL changes | `variants.csv`, and counts of everything in `variant_summary.csv` | `variant_id` |
| which papers report which change, used here or not | `variant_literature.csv` | `variant_id` |
| how many people a 2017 review counted for each change | `published_counts.csv` | `variant_id` |
| laboratory work and tested treatments, one row for each change and kind of model in a paper | `models_and_therapies.csv` | `variant_id` |
| who was tested, where, and how many had an NEFL change | `cohorts.csv` | `source_id` |
| how many people in one place have CMT of any type, where someone counted | `cmt_counts.csv` | `pmid` |
| the papers, and the terms for reusing each | `sources.csv` | `source_id` |
| whether two papers describe the same person | `duplicates.csv` | in the text |
| where in its paper each quote stands, with a link that opens it there | `quote_places.csv` | `source_id` and the quote |

A `record_id` is the paper's ID plus a number: `PMC6859411-1` is the first person in PMC6859411. An ID that starts with `PMC` is
a PubMed Central ID. One with only digits is a PubMed ID.

The same people are also in [`phenopackets/`](../phenopackets/README.md), one file for each, for software that reads that format.

## Seven things to know first

1. **`NR` means that the paper does not say.** It never means normal, absent or zero. Hearing is `NR` for most people, so the
   share of people with hearing loss cannot be worked out from this dataset, and neither can most other rates.
2. **Count people, not rows.** The 183 rows are 175 people. Keep the rows of `analysis.csv` where `count_this_person` is `yes`, or
   leave out the 8 rows of `individuals.csv` whose `duplicate_of` starts with `PMC`. Nine of the 175 may be repeats too, and the
   papers do not settle it: `possible_repeat` marks them, and `possible_repeat_of` says of whom. To see how much a result depends on them, count without them as well.
   Each row has only what its own paper says. So the high arches that only 32657593-1 mentions are not in the row that counts for this person.
3. **Relatives are not separate evidence.** They share genes, and often one paper. The 175 people belong to 110 families. Use
   `family_key` to count each family once, for example with the middle value of its members. [Step 3 of the first scripts](../examples/README.md)
   does that. Which member stands for a family can change a result, so say how you chose.
4. **Not everyone is ill.** `affected` is `no` for 5 people who carry a change without signs, and `NR` for three whose papers do not
   say. Decide whether to keep them. Ten of the people who are ill are known only from a filled symbol in a family tree, without an age, a
   sign or a test. `only_in_family_tree` in `analysis.csv` marks them.
5. **The number of people with a change does not show how common it is.** It depends on which papers may be reused.
   `published_counts.csv` shows how different the count can be: P22S has 72 people in the 2017 review and 1 here.
6. **The examination and the nerve test have their own ages.** They can be years apart. In `analysis.csv`, use
   `age_at_nerve_study_years` beside the nerve results and `age_at_exam_years` beside the rest. For each person, `analysis.csv` holds one age at examination and one age at the nerve test. The
   other visits of those who were examined more than once are in `electrophysiology.csv` and `scores.csv`.
7. **A sign can stand under a narrower name.** In `phenotypes.csv`, "Hearing impairment" alone finds 26 of the 34 people with hearing loss.
   The others have a more exact name, such as "Sensorineural hearing impairment". So look for the narrower names too. For the signs that
   papers mention most, `analysis.csv` has one column each, such as `hearing_loss`, which has done this already.

## A first look

There are longer [scripts in R and Python](../examples/README.md) to start from.

```python
import pandas as pd

people = pd.read_csv('data/analysis.csv', na_values='NR')
people = people[people.count_this_person == 'yes']

# Age when it began, for each change with five people or more
exact = people[people.onset_min_years == people.onset_max_years]
# Only the ages at which a nerve disease began: exact = exact[exact.onset_is_of == 'a neuropathy']
print(exact.groupby('protein_change').onset_min_years.describe().query('count >= 5'))
```

```r
people <- read.csv("data/analysis.csv", na.strings = "NR")
people <- subset(people, count_this_person == "yes")

# The same: age when it began, for each change with five people or more
exact <- subset(people, onset_min_years == onset_max_years)
# Only the ages at which a nerve disease began: exact <- subset(exact, onset_is_of == "a neuropathy")
by_change <- split(exact$onset_min_years, exact$protein_change)
sapply(Filter(function(x) length(x) >= 5, by_change), summary)
```

## Columns that need care

**Age when it began.** `age_at_onset_years` holds a printed number, and `onset_text` holds words. 123 of the 175 people have one or
the other. In `analysis.csv`, `onset_min_years` and `onset_max_years` give the range that the words allow: "second decade" becomes 10
and 19, and never 15. `onset_known_as` says whether the paper gives one age, a range or only a word, and `onset_is_of` which illness
began then. For most people with T88P that was spastic paraplegia, and the paper does not say when a nerve disease began.

**Nerve results.** In `electrophysiology.csv`, `value` is what the paper prints, a number or a word such as `absent`.
`value_number` has the numbers alone, and `no_response` is `yes` where a nerve gave no response. Some papers print "NR" for that. It is
stored as `NR (no response)`, so that it cannot be mistaken for "the paper does not say". One paper (PMC4439312) prints 0 for it, and
`value` keeps that 0. In `analysis.csv`, all nerve results in a row come from one visit, and `absent` means no response. `in words or a range` means that the paper gives no single number. That is so
for 12 results of 6 people, and `electrophysiology.csv` has what their papers say. Where a paper says only what the tests
mean, such as an axonal neuropathy, there is no result, and `neuropathy_type_reported` has what it says.

**Severity.** The CMT neuropathy score has two versions that are not the same scale. `cmtns_version` in `analysis.csv` is `CMTNSv2` where the paper
names the second, and `not named` where it does not say which it used, so do not average across them. In `scores.csv`, `version_evidence` says what points to one
of them, such as the article that the paper cites, and `where_printed` names the table, the row and the column, or the part of the text. A score of 0 is a
result, and `NR` a gap.

**Speeds and age.** Nerves are still speeding up in small children. `age_at_nerve_study_years` is `NR` for many people, and then nobody can tell from the
paper whether the person was a small child at the test. Say how many those are, or leave them out.

**Walking.** `walking.csv` has one row for each fact: how the person walks, or the age at the first steps, at the first use of braces, an aid or a
wheelchair, or at surgery of the foot. In `analysis.csv`, `walking` puts how the person walks into five groups, and `walking_age_years` is the age at which that was so. `aid not stated` means that the paper
says the person walks, or walks badly, but not whether they use an aid. For 38 people it comes from the functional disability scale, and `known_from` says so.

**The name of the disease.** `phenotype_reported` in `individuals.csv` is what the paper says. `disease` in `analysis.csv` is the standard name closest to it, and
`disease_id` its number in OMIM or Mondo. CMT type 2E, type 1F, dominant intermediate G and type 2B5 are four names for CMT from an NEFL change, so do not take them as
four diseases.

**Strength.** Some papers print the grade from 0 to 5, and others give only categories, such as ++. `weakness` puts both into the same
four steps.

**Weak feet, weak hands and loss of feeling.** `foot_weakness`, `hand_weakness` and `sensory_loss` in `analysis.csv` put together everything that a paper says of them, as words or as a grade. "Distal weakness"
counts only where the paper says whether it is in the legs or the arms. One paper grades the distal muscles without saying which, and such a grade counts for both. Numbness and tingling do not count as loss of feeling, because they are what someone feels and not what an examination finds.
The two on weakness are `no` where the paper says that there is none, or gives full strength. `sensory_loss` is `no` where the paper says that feeling is normal, or that both the sense of vibration and
the sense of touch or pain are.

**Ataxia.** Most papers do not say which kind of ataxia they saw. `ataxia` in `analysis.csv` is `yes` for any kind, `sensory_ataxia` only
where the paper calls it sensory or peripheral, and `cerebellar_signs` only where it names a cerebellar sign. `ataxia` is `no` where the paper rules out all of it,
or both kinds that it names, gait ataxia and limb ataxia. Then `sensory_ataxia` is `no` as well. An unsteady gait has a term of its own in `phenotypes.csv` and does not count as ataxia.

**De novo or inherited.** `families.csv` counts these once for each family, with the paper's words. `inheritance_reported` in
`individuals.csv` is as printed for each person, so it can hold AD, AR or SPO, short for autosomal dominant, autosomal recessive and
sporadic. Where a paper prints no such word but shows it, the column says what it shows. `inheritance_group` in `analysis.csv` puts all wordings into the same few groups. Someone whose paper says that there is no family history is an
`isolated case` there. `inherited, mode not stated` also stands where an affected relative carries the change too and the paper says no more. Where that relative may be a child or grandchild, the change may have
begun with this person, and then it is `NR`.

Papers also say AD or “dominant” of a gene, a change or the disease, for example beside the name of the gene in a table. That says nothing of this family. `inheritance_reported` then says so, and
`inheritance_group` leaves it out. So `dominant` there means that the paper says it of this person or this family. AR beside the gene does count, as `recessive`, if both copies are changed in this person.

**The type of nerve disease.** `neuropathy_group` in `analysis.csv` is what the paper calls it, in its text, a table or a figure, and is never worked out from the speeds of the nerves. A paper that sorts its
patients into CMT1 and CMT2 means demyelinating and axonal by it, so these words count as the two types. Names that go with the gene, such as CMT1F and CMT2E, do not.

**Family trees.** One row of `family_trees.csv` is one symbol that a paper draws, and `people` says how many people it stands for. `affected` is what the symbol
shows. `carries_change` is the result of a test, and `NR` there means that the paper gives none. It never means that the person does not carry the change. The columns that
start with `drawn` keep what the picture shows, even where the words of the paper say something else, and then `notes` says so. `father` and `mother` hold the number of the parent
in the same tree, so the whole tree can be put together again. In `individuals.csv`, `read_from_tree` names what comes only from the picture. Ten people are known only from
there, and it says `whole row` for them. Their class, inheritance, country, disease and type of nerve disease are what the paper says of the whole family.

To join the trees with `individuals.csv`, use `record_id` and nothing else. 147 of the 201 rows have none, because no other table has those people. To count people,
add up `people`: the 201 rows stand for 206. Someone whose health the paper does not know is `unknown` here and `NR` in `individuals.csv`. `tested` is `no` for
60 people, 41 of them in one paper (PMC4367087), whose legend says whom it tested. Other papers draw their trees the same way and do not say it, and then `tested` is `NR`. Where a paper
calls a change new (de novo) and prints no result for the parents, they are taken as tested and without it, and `result_known_from` says `de novo statement`.

**Families.** To weigh how a change runs in families, use `affected_relatives_with_it` or `meioses` in `families.csv`, not the number of people: they leave out the first person. Of the 13 families
with `shared_ancestor` `likely`, 10 are related and the paper does not say which, so they do not count as separate ones. [All of them in one table](../summaries/CURATION.md#how-each-change-runs-in-families).

**Groups.** In `group_results.csv`, `people_are` says whether `people` counts those with an NEFL change or everyone in the group. `overlaps_with` names the rows and papers that share people with it.
Do not add those together. A standard error (SEM) is much smaller than a standard deviation (SD), so look at `spread_kind` before you compare.

**Country.** In `individuals.csv` it is filled only where the paper gives it for that person or family. `analysis.csv` falls back on the paper's
country, and `country_known_from` says so.

**How rare a change is.** `gnomad_exomes_af` and `gnomad_genomes_af` are shares of alleles in gnomAD, read there on 29
December 2026. `0` means that gnomAD has no confirmed copy of the change among its 807,162 people. `NR` stands only where the change has no agreed
place on the genome. The pages add up both, the exomes and the genomes.

**Groups that were tested.** Work out a share from `cohorts.csv` only where `kind_of_count` starts with `screened`, `n_tested` and `n_nefl` are
both numbers, and `n_tested_unit` is the same as `n_nefl_unit`. For people tested because of CMT, also keep only the rows whose `condition`
starts with CMT. `ruled_out_first` says what had been ruled out before, which makes a share higher. `overlaps_with` names groups that may
include the same people, so do not add those together.

**Laboratory studies.** `evidence_source` says whether the full paper or only its abstract was read. Mouse positions can be one higher
than human ones: E397K in the mouse is E396K here.

**How sure a row is.** `agreement` and `adjudication` show how the readings compared, and `verified` whether a person has checked the whole row. It is `no`
everywhere so far. `facts_checked` in `analysis.csv` counts the single facts about someone that a person has compared with the paper.

**The words behind a value.** `quote` holds them, and `quote_places.csv` says where in the paper they stand. Its links open the paper at those words, and in the Excel
file the quotes themselves are links. MRI values have none, but `table_in_paper` names the table they were copied from. Rows
of `cohorts.csv` and `group_results.csv` that were read only from an abstract have none either.

**Where `NR` says something else.** In `duplicate_of` it means that nothing suggests a repeat, in `second_variant_id` that no second NEFL change
is reported, and in `variant_id` of `models_and_therapies.csv` that the study is not about one change.

## Mistakes and older numbering in the papers

These are recorded as printed, and explained in the notes:

- PMC13033916 prints c.54G>C for p.Tyr18\*. Position 54 is a C, so that change is not possible.
- PMC6732311 prints c.293A>C in its text and c.293A>G in a table. Only the second gives p.Asn98Ser.
- Some older papers count one position higher. The first family report (Mersiyanova 2000, cited in PMC4782242) gives A998C and Gln333Pro
  for what is now c.995A>C, p.Gln332Pro. `also_written_as` in `variants.csv` lists such names, and the search box on the
  [web page](https://jberon.github.io/cmt2e-evidence/) understands them.
