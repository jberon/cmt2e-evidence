# Reading the data

To run an analysis, start with `analysis.csv`. To see what a paper says about a person, start with `individuals.csv`: every
other table links to it or from it.

| To find | Look in | Linked by |
|---|---|---|
| a person's nerve findings | `electrophysiology.csv` | `record_id` |
| a person's signs and symptoms, as HPO terms | `phenotypes.csv` | `record_id` |
| a person's severity scores | `scores.csv` | `record_id` |
| the variant they carry | `variants.csv` | `variant_id` |
| the paper they come from | `sources.csv` | `source_id` |
| whether they appear in another paper | `duplicates.csv` | `record_id`, inside the text |
| published models and treatments | `models_and_therapies.csv` | `variant_id` |

A `record_id` is the paper's ID plus a number: `PMC6859411-1` is the first person in PMC6859411. An
ID that starts with `PMC` is a PubMed Central ID. One that is only digits is a PubMed ID.

## Counting people correctly

`individuals.csv` has 160 rows for 159 people. To count each person once, leave out the 1 row whose
`duplicate_of` starts with `PMC`, or keep the rows of `analysis.csv` where `count_this_person` is `yes`. Rows marked `possible, unresolved` may or may not be repeats.

## Columns that need explaining

| Column | What it means |
|---|---|
| any column showing `NR` | the paper does not say. Never "normal", "absent" or zero |
| `age_at_onset_years`, `onset_text` | the number goes in the first; words such as "childhood" go in the second. 122 of the 159 people have one or the other |
| `variant_classification_reported` | the paper's own wording |
| `classification_normalised` | that wording grouped into six values, for filtering |
| `quote` | words copied from the paper, so you can find the passage |
| `agreement` | whether both readings recorded it the same way, or a difference was settled |
| `adjudication` | how each difference was settled. "Pass A" and "pass B" are the two readings |
| `verified` | whether a person has checked the row against the paper. Currently `no` everywhere |

In `electrophysiology.csv`, `value` can be a number or the paper's own word, such as `absent`. A
missing response is never written as 0. Some papers print "NR" for it; that is stored as `NR (no response)` or
`NR (non-reactive)`, so it cannot be mistaken for "the paper does not say".

In `variants.csv`, `cdna_normalised` is the change on NM_006158.5, and `normalisation_note` says how
it was reached. `gnomad_af` holds only frequencies that ClinVar shows, for 7 of the 40 variants;
gnomAD itself was not searched.

In `models_and_therapies.csv`, `evidence_source` says whether the full paper or only its abstract
was read. Mouse numbering can be one higher than human: E397K in the mouse is E396K here.

## Using `analysis.csv`

- It has no new facts. Each value is grouped or picked from the other tables, so go back to them for the exact wording and the quote.
- `onset_min_years` and `onset_max_years` give the range the paper's words allow. They are equal where the paper prints one
  number. "Second decade" becomes 10 and 19, never 15.
- `affected` is `no` for 5 carriers the papers call asymptomatic or healthy. Decide whether to keep them.
- Nerve columns use the first study only. Where several numbers are printed, for example left and right, they hold the mean.
  `absent` means no response could be recorded, and is not the same as zero or `NR`.
- `cmtns` mixes two versions of the score. `cmtns_version` says which.
- Relatives share genes and often a paper. Use `family` and `source_id` so that one family or one paper does not count as many
  separate findings.

## Mistakes and numbering differences in the papers

These are recorded as printed and explained in the notes:

- PMC13033916 prints c.54G>C for p.Tyr18\*. Position 54 is a C, so that change is not possible.
- PMC6732311 prints c.293A>C in its text and c.293A>G in its table. Only the second gives
  p.Asn98Ser.
- Some older papers count one codon higher than the current reference. The first family report
  (Mersiyanova 2000, cited in PMC4782242) gives A998C, Gln333Pro for what is now c.995A>C, p.Gln332Pro.

Every column of every table is explained in `datapackage.json`, and the rules behind them are in
[`../SCHEMA.md`](../SCHEMA.md).
