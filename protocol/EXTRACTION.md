# Extraction instructions

These are the instructions that the AI readers were given for papers about people, word for word. Version 1.0 was used for the first papers and version 1.1 for all the
others. The `SCHEMA.md` that they mention is [the one from version 0.12.0](https://github.com/jberon/cmt2e-evidence/blob/18bca765ea4ef5c4edca1b58724a32df11ae5e52/SCHEMA.md).
Today's [SCHEMA.md](../SCHEMA.md) explains the finished tables. Versions 1.2 and 1.3, at the end, say what has changed since. The instructions for the other tables are in
[OTHER_TABLES.md](OTHER_TABLES.md).

---

## v1.0

Read `SCHEMA.md` first. It defines the four tables and the fields. This file says how to
fill them from a paper. Both extraction passes receive this file and nothing else that
differs.

## What you are doing

For each paper you are given, read it completely — including every `[TABLE]` block — and
write out every individual the paper reports **first-hand** as carrying a variant in the
NEFL gene, with whatever clinical detail the paper gives about them.

## Decide first: does this paper report people, or only cells?

Many of these papers use cells or mice derived from a patient, or measure neurofilament
light protein in blood. If the paper reports no individual person with a NEFL variant,
write a `sources.csv` row saying so and no individual rows. That is a correct and useful
result, not a failure.

## Who counts as an individual

**Include** anyone the paper reports itself as carrying a NEFL variant, with any clinical
or electrophysiological detail: patients, affected relatives, and asymptomatic carriers
(record how the paper describes them in `phenotype_reported`).

**Exclude**:

- People the paper is citing from an earlier publication. A review table of previously
  published cases is a lead for another extraction, never a row here. If you find one,
  list the cited papers in the source row's `notes`.
- People mentioned only in aggregate ("12 affected family members") with no individual
  detail. Record the number in the source row instead.
- Carriers of variants in other genes.

## The rules that matter most

These are the ones that went wrong before. Follow them exactly.

1. **Transcribe, never infer.** If the paper does not state it about that individual, the
   field is `NR`. Not what is typical of the disease, not what the abstract summarises,
   not what the cohort average implies.
2. **An identifier is transcribed or `NR`.** If the paper prints no family label, the
   family label is `NR`. Never invent `family 1`.
3. **Inheritance comes only from a statement about that individual or that family.** A
   sentence about the gene, the disease, or the cohort as a whole never becomes a row's
   value. Default `NR`.
4. **A cohort mean, median or range is not an individual's value.** It belongs in
   `sources.csv` under `cohort_only_data`.
5. **Never numericise words.** "Childhood", "since birth", "first decade" go verbatim in
   `onset_text` and `age_at_onset_years` stays `NR`. "Absent", "not evoked" and "no
   response" are recorded as those words, never as 0.
6. **Every nerve measurement gets its own row** in `electrophysiology.csv`. Do not choose
   between a patient's nerves; record all of them. Do not put nerve values in
   `individuals.csv`.
7. **`quote` must be an exact substring of the paper's text**, copied character for
   character, long enough to carry the row's key facts and no longer. It will be checked
   by script. If you cannot find a quote, the row's facts are not in the paper.
8. **Variants as printed.** Copy the cDNA and protein notation exactly, including the
   transcript if one is named. Do not correct, convert or tidy them. If a paper's cDNA and
   protein changes contradict each other, record both and say so in the variant's
   `normalisation_note`.
9. **Two ages are two fields.** Where the clinical description and the nerve study happen
   at different ages, use `age_at_exam_years` for the clinical examination and
   `age_at_study_years` on the electrophysiology rows.

## Output

Four CSVs per batch, in the directory you are told to write to, each with the exact
columns `SCHEMA.md` lists, header row first, every field quoted:

`sources.csv`, `individuals.csv`, `electrophysiology.csv`, `variants.csv`

`variants.csv` here holds only the paper-level fields: the printed notation, the
contradiction flag and the notes. Normalisation, external links and counts are added
later by script.

## Report back

For each paper: the number of individuals, and any judgement call you had to make. Then
the three calls you are least sure about across the whole batch, and anything in a paper
that is internally contradictory. Say plainly what you did not read or could not find.

---

## v1.1 — changes from run 2

Run 2 produced no factual contradictions between its two passes. Every disagreement came
from wording or scope, so these are vocabulary and scope rules, not new judgements.

1. **Controlled vocabulary.** Write these fields in exactly these words:
   - `zygosity`: heterozygous | homozygous | compound heterozygous | hemizygous | NR
   - `sex`: male | female | NR
   - `proband`: yes | no | NR
   - `segregation_confirmed`: yes | no | NR
   - `inheritance_reported`: the paper's own words, expanded where it prints an
     abbreviation it defines (AD → autosomal dominant), with its abbreviation in brackets
     if it prints one that is not standard (Fam/AD).
2. **Country.** `individuals.country` is filled only where the paper states a country for
   that person or family. A country stated for the cohort or the clinic goes in
   `sources.cohort_country`, never on a row.
3. **`onset_text`** holds only non-numeric onset wording. If the paper gives a number for
   that person, the number goes in `age_at_onset_years` and `onset_text` is NR.
4. **Unnamed nerves.** Where a measurement is reported without naming a nerve, the `nerve`
   field is `upper limb (unspecified)` or `lower limb (unspecified)`. Keep the paper's own
   grouping words (`all nerves`, `all sensory nerves`) where it uses them.
5. **`variant_classification_reported`** holds the paper's own word or class, verbatim.
   Where the paper says "pathogenic" without citing a classification system, write
   `pathogenic (no classification system cited)`.
6. **Scale names** are written as the paper prints them, with the abbreviation it uses in
   brackets: `CMT Examination Score (CMTES)`.
7. **Partial descriptions.** Transcribe the whole clinical description for a person, not
   the part that fits the field best. Where two sentences describe the same finding,
   include both, separated by a semicolon.

---

## v1.2: rules added for version 0.13.0

These were added while the readings were being settled and the new tables were being built.

1. **Some facts have moved.** Whether a change is new, and whether relatives fit, is now recorded once for each family, in `families.csv`, with the paper's words. The country
   of a group or a clinic is in the `country` column of `sources.csv`. `individuals.csv` has a new column, `affected`, which is `no` for carriers whom the paper calls healthy
   or asymptomatic.
2. **A quote is one passage.** Two passages are never joined into one quote. In a table, the cells of one row may be joined with semicolons.
3. **One printed cell is one row** of `electrophysiology.csv`. A cell that is empty or holds only a dash gives no row, unless the paper says that a dash means "absent".
4. **"NR" printed by a paper for "no response"** is stored as `NR (no response)`.
5. **No midpoints.** "Second decade" stays in words. In `analysis.csv` it becomes 10 to 19, and never 15.
6. **A second genetic cause.** Carriers whose disease the authors put down to another gene are named in the notes of `sources.csv` and are not counted as people here.
7. **The other tables.** Where a paper prints it, record:
   - `strength.csv`: one row per person, muscle group and side, with the grade as printed. A script then puts it into one of four steps: none, grade 4, below grade 4, or
     reaches the upper arm or thigh.
   - `biopsies.csv`: one row per biopsy, with the findings in the paper's own terms and nothing added.
   - `blood_tests.csv`: one row per test, with the unit and the reference range as printed. `raised` is `yes` only where the paper says so.
   - `group_results.csv`: a result that the paper gives for a group and not for each person, with the kind of average and the kind of spread.

---

## v1.3: rules added for version 0.21.0

These are about what a paper shows only in its pictures. The instructions for reading family trees and pictures are in [OTHER_TABLES.md](OTHER_TABLES.md).

1. **A family tree counts as part of the paper.** Someone who is drawn in a tree with a result that shows the change is a person here, even if no words of the paper mention them. `read_from_tree` says
   `whole row` for them. Everyone else in the tree is only in `family_trees.csv`.
2. **A tree fills gaps in the rows of people who are described in words.** It can give the sex, the relation to the index person, and whether one or both copies are changed. `read_from_tree` names the
   columns that come from it. Where the tree and the words differ, the row follows the words and the notes say so.
3. **Being drawn as well is not a result.** `carries_change` is `no` only where the paper gives a test result or says so in words. Where it calls a change
   new (de novo), both parents are taken as tested and without it, and `result_known_from` says `de novo statement`.
4. **A chart counts as part of the paper** where it shows something about people with NEFL changes that no words give. `read_from` in `group_results.csv` names the figure.
5. **Printed first, measured second.** A number that is printed in the chart is taken as printed. A number that has to be measured is given only as exactly as the chart allows, the notes say that it was
   measured, and it must fit every value that the paper prints.
6. **A picture of tissue, a scan or a person is not interpreted.** `pictures.csv` says where it is and what the paper says it shows.
