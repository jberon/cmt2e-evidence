# Searches and screening criteria

The first part is what the AI screeners were given for the first search. The second part lists the queries of the second search, and the third part those of the third.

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

## The queries of the third search

This search, on 29 December 2026, was for groups of patients in which NEFL was tested, also where nobody had a change.

A script went through the 286 papers of the first search that had been excluded and have an open full text. It kept the sentences that count people beside the name of the gene, or that say
that nothing was found in it. AI then read each paper that was left. The abstracts of 778 papers came from this query:

```
(TITLE:"charcot-marie-tooth" OR TITLE:"charcot marie tooth" OR TITLE:"inherited peripheral neuropath*" OR TITLE:"hereditary neuropath*" OR TITLE:"inherited neuropath*" OR TITLE:"hereditary motor and sensory neuropath*" OR TITLE:"hereditary peripheral neuropath*") AND (TITLE_ABS:cohort OR TITLE_ABS:frequency OR TITLE_ABS:"diagnostic yield" OR TITLE_ABS:spectrum OR TITLE_ABS:epidemiolog* OR TITLE_ABS:prevalence OR TITLE_ABS:register OR TITLE_ABS:registry OR TITLE_ABS:subtypes OR TITLE_ABS:distribution OR TITLE_ABS:"genetic diagnosis" OR TITLE_ABS:"genetic testing") AND (FIRST_PDATE:[2002-01-01 TO 2026-12-31]) AND SRC:MED
```

Three of the papers read, PMC8329958, PMC9312503 and PMC4516002, have a table of earlier studies with the number of people with an NEFL change in each. `read_from` in [`data/cohorts.csv`](../data/cohorts.csv) says
which groups have their number from there. The tables, and the search for counts of CMT below, also led to groups that had been missed. [`screening/second-search.csv`](../screening/second-search.csv)
says where each one came from.

Not every group says how common an NEFL change is among people with CMT. [`tools/maps/nefl_share.csv`](../tools/maps/nefl_share.csv) lists the groups of people with CMT from Europe and East Asia, says
which ones count for [the answer on how many people may have CMT2E](../summaries/HOW_MANY.md#how-it-was-worked-out), and gives the reason for every one that does not. The rule was made after the groups had
been read.

## The search of 1 January 2027

Every entry on NEFL in ClinVar was read once more. Together they cite 172 papers, in their lists or in the remarks of the laboratories. 99 of these were on a list here. Of the others, seven belong here
([`screening/second-search.csv`](../screening/second-search.csv) has them). The rest are reviews, rules for classifying, papers on other genes, earlier versions of papers that are on a list here, and the
like.

Two of the seven are laboratory studies, and one of them writes NF-L, not NEFL. So Europe PMC was asked for more papers of that kind. AI read the titles and abstracts of the 98 that were on no list here.
None of them studies a change in NEFL.

```
(TITLE_ABS:"NF-L" OR TITLE_ABS:"NFL" OR TITLE_ABS:"NEFL" OR TITLE_ABS:"neurofilament" OR TITLE_ABS:"neurofilaments" OR TITLE_ABS:"intermediate filament") AND (TITLE_ABS:"Charcot-Marie-Tooth" OR TITLE_ABS:"CMT" OR TITLE_ABS:"CMT2" OR TITLE_ABS:"CMT2E" OR TITLE_ABS:"hereditary motor and sensory neuropathy" OR TITLE_ABS:"inherited neuropathy" OR TITLE_ABS:"inherited peripheral neuropathy") AND SRC:MED
```

## The search for counts of CMT

This search, also on 29 December 2026, was for the other half of [the answer on how many people may have CMT2E](../summaries/HOW_MANY.md): papers that count how many people in a
place have CMT of any type. These 17 questions were put to Europe PMC, and turned up 977 papers:

```
(TITLE:"Charcot-Marie-Tooth" OR TITLE:"hereditary motor and sensory neuropathy" OR TITLE:"hereditary motor-sensory neuropathy" OR TITLE:"hereditary neuropathy" OR TITLE:"inherited neuropathy" OR TITLE:"inherited neuropathies" OR TITLE:"hereditary neuropathies") AND (TITLE:prevalence OR TITLE:epidemiology OR TITLE:epidemiological OR TITLE:epidemiologic OR TITLE:"population-based" OR TITLE:incidence OR TITLE:"frequency")
(ABSTRACT:"Charcot-Marie-Tooth" OR ABSTRACT:"CMT") AND (TITLE:prevalence OR TITLE:epidemiology OR TITLE:epidemiological) AND (TITLE:neuromuscular OR TITLE:"nerve and muscle" OR TITLE:neurological OR TITLE:neuropathy OR TITLE:neuropathies OR TITLE:"rare diseases")
ABSTRACT:("Charcot-Marie-Tooth" OR "hereditary motor and sensory neuropathy" OR "hereditary motor-sensory neuropathy" OR "peroneal muscular atrophy" OR "hereditary neuropathy" OR "hereditary neuropathies" OR "inherited neuropathies" OR "HMSN") AND (ABSTRACT:"per 100,000" OR ABSTRACT:"per 100 000" OR ABSTRACT:"per 100000" OR ABSTRACT:"/100,000" OR ABSTRACT:"/100000" OR ABSTRACT:"x 10(-5)" OR ABSTRACT:"per million" OR ABSTRACT:"/10(5)") AND (ABSTRACT:prevalence OR ABSTRACT:epidemiolog* OR ABSTRACT:frequency)
TITLE:(prevalence OR epidemiology OR epidemiological OR survey) AND ABSTRACT:("Charcot-Marie-Tooth" OR "hereditary motor and sensory neuropathy" OR "hereditary motor-sensory neuropathy" OR "peroneal muscular atrophy" OR "hereditary neuropathy" OR "hereditary neuropathies" OR "inherited neuropathies" OR "HMSN") AND ABSTRACT:(neuromuscular OR neurogenetic OR neurological OR "hereditary diseases" OR "genetic diseases")
TITLE:("rare neurological" OR "rare diseases" OR "neuromuscular") AND TITLE:(prevalence OR epidemiology) AND ("Hong Kong" OR Taiwan OR Japan OR China OR Korea) AND "Charcot-Marie-Tooth"
"Charcot-Marie-Tooth" AND ABSTRACT:prevalence AND (TITLE:Japan OR TITLE:Japanese OR TITLE:Taiwan OR TITLE:"Hong Kong" OR TITLE:China) AND (ABSTRACT:"nationwide" OR ABSTRACT:"population-based" OR ABSTRACT:survey)
TITLE:("Charcot-Marie-Tooth") AND ("claims" OR "insurance") AND ABSTRACT:prevalence
"Charcot-Marie-Tooth" AND ABSTRACT:(prevalence) AND ABSTRACT:("United States" OR "Olmsted" OR "Minnesota" OR "MD STARnet" OR Brazil OR Canada OR Australia) AND TITLE:(prevalence OR epidemiology)
TITLE:(neuromuscular OR neurogenetic OR heredoneurologic* OR "heredo-ataxias" OR "neuromuscular diseases" OR "neuromuscular disorders" OR "inherited neurological" OR "hereditary neurological") AND TITLE:(epidemiolog* OR prevalence OR survey OR frequency) AND ABSTRACT:(neuropath* OR HMSN OR "Charcot-Marie-Tooth" OR "peroneal")
TITLE:("hereditary motor" OR "motor and sensory neuropathy" OR "peroneal muscular atrophy" OR "Charcot-Marie-Tooth") AND TITLE:(population OR region OR county OR province OR island OR epidemiolog* OR prevalence OR "genetic epidemiology")
ABSTRACT:("Charcot-Marie-Tooth" OR HMSN) AND ABSTRACT:(prevalence) AND ABSTRACT:("inhabitants" OR "population of" OR "point prevalence" OR "minimum prevalence")
(HMSN OR "hereditary motor and sensory" OR "hereditary motor-sensory" OR "Charcot-Marie-Tooth" OR "Charcot-Marie") AND ABSTRACT:(prevalence OR "per 100,000" OR "per 100 000" OR "10(-5)" OR frequency) AND (Bashkortostan OR Udmurt* OR Tatarstan OR Chuvash* OR Yakut* OR Karachay* OR Rostov OR Kirov OR Kostroma OR Tver OR Adygea OR Krasnodar OR Saratov OR Volgograd OR Russia* OR Mari OR Dagestan OR Ossetia)
(HMSN OR "hereditary motor and sensory" OR "Charcot-Marie-Tooth") AND ABSTRACT:("per 100,000" OR "per 100 000" OR "/100,000" OR "/100 000" OR "per million" OR "x 10(-5)" OR "10(5)" OR "in 2500" OR "1/2500") AND TITLE:(prevalence OR epidemiolog* OR frequency OR population OR genetic OR province OR county OR survey)
TITLE:(epidemiolog* OR prevalence) AND TITLE:(hereditary OR inherited OR genetic OR neurogenetic OR neuromuscular OR neuropath* OR polyneuropath*) AND ABSTRACT:(Charcot OR HMSN OR "motor and sensory neuropath*")
(ABSTRACT:"Charcot-Marie-Tooth" OR TITLE:"Charcot-Marie-Tooth") AND ABSTRACT:(registry OR register OR "claims data" OR "health insurance" OR "administrative data" OR "electronic health records") AND ABSTRACT:(prevalence)
(HMSN OR "hereditary motor and sensory" OR "Charcot-Marie-Tooth" OR "peroneal muscular atrophy" OR "hereditary neuropathies" OR "hereditary neuropathy") AND (prevalence OR epidemiolog*) AND PUB_YEAR:[1960 TO 2005] AND SRC:MED
TITLE:(prevalence OR epidemiolog* OR burden) AND TITLE:("Charcot-Marie-Tooth" OR neuropathy OR neuropathies OR polyneuropathy) AND (ABSTRACT:"Charcot-Marie-Tooth" OR ABSTRACT:"hereditary neuropath*" OR ABSTRACT:"inherited neuropath*") AND PUB_YEAR:[2006 TO 2026]
```

A script kept the sentences that give a number of people for so many inhabitants, and AI read them, with the abstract, and the full text where it is open and more was needed. Thirty-one of the 33 counts in
[`data/cmt_counts.csv`](../data/cmt_counts.csv) come from there. The other two, Skre 1974 and Foley 2012, have no abstract, and their numbers were taken from open papers that cite them.

A count was put in the table if it covers the whole population of a place. `used` says whether the estimate counts it, and `why_not` gives the reason if not: only children or only young men were counted, only CMT type 1 was
counted, fewer than ten people were found, or it is an earlier part of a survey that counts already.
