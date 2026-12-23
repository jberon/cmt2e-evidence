# Data model

The core tables, and the rules for filling them. One row per thing, nothing repeated between them.
Several rules exist because an earlier round of extraction (called a "run" below) went wrong
without them. Clinical scores have their own table, `scores.csv`: `record_id`, `scale`,
`scale_as_printed`, `value`, `quote`.

Reference transcript for every variant: **NM_006158.5** (MANE Select for NEFL),
protein **NP_006149.2**. Any variant given against another transcript is recorded as
printed and, separately, as its NM_006158.5 equivalent, with the conversion marked.

## 1. `sources.csv` — one row per paper

| Field | Notes |
| --- | --- |
| `source_id` | PMCID where there is one, else the PubMed ID |
| `pmcid`, `pmid`, `doi` | identifiers |
| `year`, `journal`, `first_author` | |
| `title` | |
| `design` | case report / family study / cohort / diagnostic yield |
| `individuals_reported` | how many NEFL carriers this paper reports first-hand |
| `individuals_extracted` | how many are in `individuals.csv` |
| `cohort_only_data` | means, medians and ranges that belong to the group, not a person |
| `full_text_source` | PMC XML / publisher page / not available |
| `supplement` | read twice / searched for NEFL; nothing to add / none in the open-access copy / not checked … |
| `license` | the paper's licence, where stated |
| `screening_decision` | include / maybe, carried from the screen |
| `notes` | anything a later reader needs, including suspected overlap with another paper |

## 2. `individuals.csv` — one row per reported person

Identity and family: `record_id` (`<source_id>-<n>`), `source_id`, `family_id`,
`individual_label`, `proband`, `relationship`, `consanguinity`.

Genetics: `variant_id` (foreign key to `variants.csv`), `second_variant_id` for a
compound heterozygote, `other_genetic_findings` for reported variants in other genes that the paper treats as
relevant for this person, `zygosity`, `inheritance_reported`, `segregation_confirmed`,
`variant_classification_reported` (the paper's own ACMG class, if given, verbatim).
`classification_normalised` (derived, added 2026-12-22): that verbatim value mapped to one of
pathogenic / likely pathogenic / pathogenic or likely pathogenic / uncertain significance /
other scale / NR, through `classification_map.csv` at the dataset root, which lists every verbatim
spelling found and why it maps where it does. Never edit this column by hand: add the spelling to
the map and re-derive. A paper's own non-ACMG scale (`PP` for "probably pathogenic",
`Likely to cause disease: +`) maps to `other scale`, not to an ACMG class. Three release checks
enforce this: every spelling is in the map, every row matches the map, and no value falls outside
the six.

Person: `sex`, `country`, `ancestry`, `age_at_onset_years`, `onset_text`,
`age_at_exam_years`, `age_at_last_followup_years`, `first_symptom`.

Phenotype: `phenotype_reported` (the authors' own label), `neuropathy_type_reported`
(axonal / demyelinating / intermediate, as the authors call it), `ambulation`, `features` (semicolon list), `cns_involvement`,
`hearing_loss`, `deceased_age`.

Provenance: `quote` (an exact substring of the source text), `agreement`
(`both passes` / `one pass only` / `third reading only, checked against the paper` / `adjudicated`), `adjudication`, `verified`, `duplicate_of`.

Rules that cost us in run 1, now explicit:

- An identifier is transcribed or `NR`. A label the paper does not print is never minted.
- `inheritance_reported` comes only from a statement about this individual or this family.
  A sentence about the gene, the disease or a cohort never reaches a row.
- A cohort mean, median or range is not an individual value. It goes in `sources.csv`.
- "Childhood", "since birth", "first decade" stay verbatim in `onset_text`;
  `age_at_onset_years` stays `NR`. No decade midpoints, ever.

## 3. `electrophysiology.csv` — one row per nerve per measure per person

| Field | Notes |
| --- | --- |
| `record_id` | the individual |
| `nerve` | median, ulnar, peroneal, tibial, sural, radial … as named |
| `side` | left / right / `NR` |
| `measure` | motor NCV / CMAP / sensory NCV / SNAP / F-wave latency / distal latency |
| `value` | number as printed, or the paper's own word (`absent`, `not evoked`). Never a bare `NR`: if a paper prints NR for "no response", write `NR (no response)` |
| `unit` | m/s, mV, µV, ms |
| `age_at_study_years` | where the paper gives a separate age for the study |
| `quote` | exact substring |

This exists because papers report several nerves per person and the flat table forced a
choice between them. Two correct readings disagreed in run 1 for no better reason than
that.

## 4. `variants.csv` — one row per distinct variant

| Field | Notes |
| --- | --- |
| `variant_id` | stable key, from the normalised cDNA change |
| `cdna_as_printed`, `protein_as_printed` | verbatim, with the transcript the paper used |
| `cdna_normalised`, `protein_normalised` | against NM_006158.5 / NP_006149.2 |
| `normalisation_note` | how it was converted, or why it could not be |
| `consistent` | whether the printed cDNA and protein changes agree with each other |
| `domain` | head / rod / tail, by codon position |
| `clinvar_ids`, `lovd`, `gnomad_af`, `dbsnp` | links out, with the date read |
| `individuals_count` | how many people in this dataset carry it |
| `has_mouse_model` | with the citation |
| `targeted_by` | published antisense, gene therapy or editing work naming this variant |
| `haplotype_coverage_note` | whether a published haplotype-editing strategy would cover it |

`consistent` is there because PMC13033916 prints `c.54G>C; p.Tyr18*`, which cannot both be
true. A dataset that silently carries that forward is worse than no dataset.

## Checks that must pass before any release

1. Every `quote` is an exact substring of its source text.
2. Every `variant_id` in `individuals.csv` exists in `variants.csv`, and every variant has
   at least one carrier.
3. Every `record_id` in `electrophysiology.csv` exists in `individuals.csv`.
4. No numeric field contains a word, and no text field silently contains a number that
   belongs in a numeric field.
5. `age_at_onset_years` is absent wherever `onset_text` holds a non-numeric onset.
6. Counts in `sources.csv` match the rows actually present.
7. Suspected duplicates are resolved or flagged, never silently merged.

---

## Electrophysiology, revised after run 2

Run 2 showed that `record_id` + `nerve` + `measure` does not identify a measurement. Papers
print one value per cell of a table whose columns are side, stimulation site and segment,
and two correct readings of the same table could not be aligned without those. The table
now carries them, and a row is identified by all of them together:

| Field | Notes |
| --- | --- |
| `record_id` | the individual |
| `nerve` | median, ulnar, peroneal, tibial, sural, radial, facial … as the paper names it. `upper limb (unspecified)`, `lower limb (unspecified)` or `unspecified` where it names none, `all nerves` or `all sensory nerves` where it says that |
| `side` | left \| right \| NR. Required wherever the paper prints both sides, even if the row for one side is the only one with a value |
| `measure` | motor nerve conduction velocity \| sensory nerve conduction velocity \| CMAP \| SNAP \| distal latency \| F-wave latency \| nerve conduction velocity (motor or sensory not stated) \| response (type not stated) \| other, written out |
| `stimulation_site` | wrist, elbow, knee, fibular head, ankle … where the paper gives one; else NR. Never inside `measure` |
| `segment` | wrist–elbow, elbow–axilla, knee–ankle … where the paper reports a segment; else NR |
| `value` | the number as printed, or the paper's own word (`absent`, `not evoked`, `no response`, `not reproducible`) — never translated into another word |
| `unit` | m/s, mV, µV, ms |
| `age_at_study_years` | where the paper gives a separate age for the study |
| `study_number` | 1 for the first study, 2 for a later one, where a person was studied more than once |
| `quote` | exact substring |

One printed cell is one row. A cell the paper leaves blank or marks `-` produces no row.

## phenotypes.csv and analysis.csv (added in version 0.12.0)

Both are worked out from the other files by script and are never edited by hand.

- `phenotypes.csv`: one row per person per HPO term, with `status` (`present`, `absent` or `conflicting`) and the wording it
  came from. To change a term, edit `phenotype_map.csv`.
- `analysis.csv`: one row per person. To change a group, edit `analysis_groups.csv`. A range or a phrase becomes the youngest
  and oldest age it allows, never a midpoint.
- Every column is explained in `data/datapackage.json` and in the column guide of the Excel file.

## models_and_therapies.csv (added 2026-12-23)

One row per published paper per variant it works on. Columns:
`therapy_id, variant_id, variant_as_printed, approach, model_system, status, pmid, pmcid,
year, journal, title, evidence_source, quote, quote_verified`.

Rules:
- `variant_id` uses the same key as `variants.csv`, or `NR` for work that is not
  variant-specific (a pathway approach such as SARM1 inhibition).
- `variant_as_printed` keeps the paper's own label, including mouse numbering
  (E397K in mouse is E396K in human) so the offset is visible rather than silently corrected.
- `evidence_source` is `full text (PMC)` or `abstract only`. Three of these papers are not
  in the PMC open-access subset, so only their abstracts could be read; the field says so.
- `quote_verified` must be `yes`: the release check re-tests every quote against its source.
- Only published work is recorded. A funded but unpublished programme is not a row.

## Variant-layer columns (added 2026-12-23)

`genomic_grch38`, `spdi`, `clinvar_submissions`, and populated `dbsnp` / `gnomad_af`,
all from the ClinVar record for that variant via eutils. Where ClinVar holds no frequency,
`gnomad_af` says "not reported in ClinVar; gnomAD not queried directly" rather than `NR`,
because a blank there would read as "not present in the population".

## Adjudication rule added 2026-12-23: never merge a quote

When the two passes give different `quote` values for the same row, the adjudicator must pick one
pass's quote **whole**. It must not take the union, the longer one, or any blend: a merged quote is
not a substring of the paper, so it fails the release check and, worse, it misrepresents the source.
The rule is: keep the first pass's quote that is an exact substring of the paper; if neither is, the
row's quote is `NR` and the reason goes in `adjudication`.

This was found when 23 rows from the second retrieval round failed the quote check. All 23 were
repaired from a single pass's verbatim text. No other field is affected, because only `quote` carries
the promise of being the paper's own words.

## Source texts

The papers' texts are not redistributed. `check.py` looks for `papers/<source_id>.txt`; where no
text is present it reports the quote as skipped, not passed.
