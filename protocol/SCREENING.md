# Screening criteria (stage 1: title and abstract)

Search: Europe PMC, 22 December 2026.
Query: `(NEFL) AND ("Charcot-Marie-Tooth" OR CMT1F OR CMT2E OR CMTDIG) AND (mutation OR variant OR patients OR family)`
Records retrieved: 621.

Decide from the title and abstract alone. The question is only whether the full text is
worth reading, so when it is genuinely unclear, the answer is `maybe`, not `exclude`.

## Include

A paper that appears to report **one or more individuals carrying a variant in the NEFL
gene, first-hand, with any clinical or electrophysiological detail**. That covers:

- case reports and family studies of NEFL-related neuropathy
- cohort or population genetic studies in which some patients carry NEFL variants
- diagnostic-yield and panel-sequencing studies that name NEFL patients and give any
  clinical detail

## Exclude, with the reason recorded

- `review` — a review, editorial, chapter or guideline that reports no new individuals.
- `nfl_protein` — **the most common trap.** The paper is about neurofilament light as a
  *protein biomarker* measured in blood or spinal fluid (serum NfL, plasma NfL), not
  about variants in the *NEFL gene*. These papers use the same words and are not about
  NEFL carriers at all.
- `not_nefl` — about other genes or diseases; NEFL appears only in a gene list, a panel
  description or the references.
- `basic_science` — cell, mouse, zebrafish, protein-structure or expression work with no
  human patients.
- `no_clinical_detail` — NEFL carriers mentioned but no clinical or electrophysiological
  information about any individual, for example a variant-frequency table only.
- `not_research` — conference abstract with no data, correction, retraction, comment.
- `language` — full text not in English and no English version available.

## Output

One row per record, in a CSV with exactly these columns:

`id,decision,reason,confidence,note`

- `id` — the ID line of the record, copied exactly.
- `decision` — `include`, `exclude` or `maybe`.
- `reason` — for an exclusion, one of the reason codes above. For `include` or `maybe`,
  the phrase in the abstract that decided it, quoted, up to 12 words.
- `confidence` — `high`, `medium` or `low`.
- `note` — how many individuals the abstract suggests, if it says, and anything the
  next reader needs. Empty is fine.

Do not invent an ID. Do not skip a record. The row count must equal the record count.
