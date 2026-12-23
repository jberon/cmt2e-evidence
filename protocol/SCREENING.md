# Searches and screening criteria

The first part is what the AI screeners were given for the first search. The second part lists the queries of the second search.

## The first search: title and abstract

Search: Europe PMC, 22 December 2026.
Query: `(NEFL) AND ("Charcot-Marie-Tooth" OR CMT1F OR CMT2E OR CMTDIG) AND (mutation OR variant OR patients OR family)`
Records retrieved: 621.

Decide from the title and abstract alone. The question is only whether the full text is
worth reading, so when it is genuinely unclear, the answer is `maybe`, not `exclude`.

### Include

A paper that appears to report **one or more individuals carrying a variant in the NEFL
gene, first-hand, with any clinical or electrophysiological detail**. That covers:

- case reports and family studies of NEFL-related neuropathy
- cohort or population genetic studies in which some patients carry NEFL variants
- diagnostic-yield and panel-sequencing studies that name NEFL patients and give any
  clinical detail

### Exclude, with the reason recorded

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

### Output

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

## The second search: inside the papers

Europe PMC, 23 December 2026. The numbers are the records found that day, and they grow with time.

**Papers that name the gene, whatever they are about.** Together these gave 3,480 records, and 2,270 of them had an open full text that a script could search for NEFL
changes.

```
NEFL AND (mutation OR mutations OR variant OR variants)
("NF-L gene" OR "NFL gene" OR "neurofilament light gene" OR "neurofilament-light gene" OR "neurofilament light chain gene" OR "neurofilament light polypeptide gene" OR "neurofilament, light polypeptide") AND (mutation OR mutations OR variant OR variants)
(TITLE:NEFL OR ABSTRACT:NEFL OR ABSTRACT:"neurofilament light") AND (ABSTRACT:mutation OR ABSTRACT:mutations OR ABSTRACT:variant OR ABSTRACT:variants) AND (ABSTRACT:neuropathy OR ABSTRACT:neuropathies OR ABSTRACT:paraplegia OR ABSTRACT:myopathy OR ABSTRACT:ataxia)
```

**Papers that use only a name of the disease** (54 records):

```
("CMT2E" OR "CMT 2E" OR "CMT1F" OR "CMT 1F" OR "CMTDIG" OR "CMT type 2E" OR "CMT type 1F" OR "CMT-2E") NOT NEFL
```

**Open papers about inherited diseases that never name the gene in their text.** Together these gave 7,787 papers. The script searched their supplementary files.

```
(TITLE_ABS:"Charcot-Marie-Tooth" OR TITLE_ABS:"hereditary neuropathy" OR TITLE_ABS:"inherited neuropathy" OR TITLE_ABS:"hereditary neuropathies" OR TITLE_ABS:"inherited neuropathies" OR TITLE_ABS:"inherited peripheral neuropathies" OR TITLE_ABS:"hereditary motor and sensory neuropathy") AND (patients OR families OR cohort) AND (mutation OR variant OR variants OR sequencing) NOT NEFL AND OPEN_ACCESS:Y
(TITLE_ABS:"hereditary spastic paraplegia" OR TITLE_ABS:"distal hereditary motor" OR TITLE_ABS:"congenital myopathy" OR TITLE_ABS:"congenital myopathies" OR TITLE_ABS:"neuromuscular disorders" OR TITLE_ABS:"neuromuscular diseases" OR TITLE_ABS:"motor neuron disease") AND (exome OR panel OR "next-generation sequencing" OR "genome sequencing") AND (patients OR families OR cohort) NOT NEFL AND OPEN_ACCESS:Y
(TITLE_ABS:exome OR TITLE_ABS:"genome sequencing" OR TITLE_ABS:"gene panel") AND (TITLE_ABS:neurological OR TITLE_ABS:neurodevelopmental OR TITLE_ABS:ataxia OR TITLE_ABS:dystonia OR TITLE_ABS:"rare disease" OR TITLE_ABS:"rare diseases" OR TITLE_ABS:"hearing loss" OR TITLE_ABS:Mendelian) AND (cohort OR patients) NOT NEFL AND OPEN_ACCESS:Y
```

The script looked for a change, written in any of the usual ways, close to a name of the gene. It kept the change only if the letter that it starts from is really at that place in the
human gene, or one place along, because some papers count one higher. AI then read every hit that was left. What became of each paper is in [`screening/second-search.csv`](../screening/second-search.csv).

Other routes were the papers that cite, or are cited by, 114 of the papers already found, and the 114 papers that ClinVar and UniProt cite for NEFL changes.
