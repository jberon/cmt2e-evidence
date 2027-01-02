# For classifying variants: the published evidence

24 of the 43 changes carried by people here are uncertain, disputed or missing in ClinVar (read 1 January 2027). Together 80 people here carry them. This page gathers what is published on each. The parts on families and on prediction programs also cover the changes that ClinVar has settled.

**This page does not classify anything.** It gathers what papers report. It does not say that any of these changes causes disease.

AI read the papers, and the maker of this dataset has checked 60 facts so far. Open the paper before you rely on a value.

## What stands out

- **For 9 of the 17 that laboratories have rated, no entry in ClinVar cites a paper that describes the people here.** For four of them, T88P, L94F, L312P and D343del, such a paper was already out when an entry was last looked at. ClinVar may know some of the cases all the same: for L97I, L336P and S438C an entry comes from the laboratory of the paper's own authors, and for L94F and A102S an entry cites a paper on other people with the change. [All 17](#what-clinvars-entries-cite).
- **Two entries say that nobody had been reported, when papers had described people.** They say that the change “has not been reported in the literature in individuals affected with NEFL-related conditions”. One is on [T88P](https://jberon.github.io/cmt2e-evidence/#/change/T88P), from August 2021, when one paper had described 22 people with it ([Mul 2020](https://pubmed.ncbi.nlm.nih.gov/32979786/)). The other is on [L312P](https://jberon.github.io/cmt2e-evidence/#/change/L312P), from October 2022, when two papers had described six or seven people with it ([Hwang 2021](https://pmc.ncbi.nlm.nih.gov/articles/PMC8584387/), [Kim 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC8830812/)).
- **L312P, L94F and L333P may be worth a look first.** Each was new in at least one family where both parents were tested, is carried in more than one family, has no confirmed copy in gnomAD, and has at least one prediction program on its side. No laboratory study of any of them was found. [L312P](https://jberon.github.io/cmt2e-evidence/#/change/L312P) is carried by six or seven people in two or three families: it was new in one of them, and in two it goes with the disease. [L94F](https://jberon.github.io/cmt2e-evidence/#/change/L94F) is carried by two or three people in two or three families: it was new in two of them. [L333P](https://jberon.github.io/cmt2e-evidence/#/change/L333P) is carried by two people in two families: it was new in one of them. “Or” stands where one person may be in two papers. This says what to read first, and is not a class.
- **T88P has fewer separate families than it seems.** 23 people in 14 families carry it. But in [Mul 2020](https://pubmed.ncbi.nlm.nih.gov/32979786/) 10 of the 13 families are related to each other, and it does not say which. Its authors suggest that the change goes back to one founder.
- **M193I, Y443N, R23G, A102S and P440L are seen in the general population more often than a cause of CMT2E should be, if at least half of its carriers become ill.** This is evidence and not a verdict. Only M193I and Y443N stay above the limit if ten people in a million have CMT2E, so the point is weakest for R23G, A102S and P440L. [By how much](HOW_MANY.md#how-common-a-single-gene-change-can-be). In one family an ill parent does not carry M193I, and in another a mother without signs carries R23G.
- **A change that cuts the protein short is a case of its own.** What counts there is whether one copy of the gene was changed or both, and ClinVar seldom says it. [Does one cut-short copy cause the disease?](ONE_COPY.md)
- **A frameshift at codon 472 may be no change at all.** The older reference genome, GRCh37, has one letter too many there. Three entries in ClinVar probably show that and no frameshift in a patient. [Codon 472](#codon-472-in-the-older-reference-genome).

## Uncertain significance

| Change | People | Families | Carriers without signs | New in the family (de novo) | Goes with the disease (segregation) | In gnomAD | Laboratory studies | AlphaMissense | ESM1b | The papers' own class, by person | Papers |
|---|---:|---:|---:|---|---|---|---:|---|---|---|---|
| [L312P](https://jberon.github.io/cmt2e-evidence/#/change/L312P) c.935T>C | 7 † | 3 | 0 | 1 | 2 | not seen | 0 | 0.999 (PP3 strong) | −17.3 (PP3 three points) | likely pathogenic 6 | [Hwang 2021](https://pmc.ncbi.nlm.nih.gov/articles/PMC8584387/), [Kim 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC8830812/) |
| [L94F](https://jberon.github.io/cmt2e-evidence/#/change/L94F) c.280C>T | 3 † | 3 | 0 | 2 | — | not seen | 0 | 0.993 (PP3 strong) | −10.2 (counts neither way) | likely pathogenic 2 | [Inmongkol 2026](https://pmc.ncbi.nlm.nih.gov/articles/PMC13227709/), [Kulsirichawaroj 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC10789325/) |
| [L97I](https://jberon.github.io/cmt2e-evidence/#/change/L97I) c.289C>A | 3 | 2 | 0 | — | 1 | not seen | 1 | 0.983 (PP3 three points) | −10.2 (counts neither way) | uncertain significance 3 | [Oeztuerk 2026](https://pmc.ncbi.nlm.nih.gov/articles/PMC13100818/) |
| [P8S](https://jberon.github.io/cmt2e-evidence/#/change/P8S) c.22C>T | 2 | 1 | 0 | 1 from a parent with it in some cells only | — | not seen | 0 | 0.198 (counts neither way) | −4.0 (BP4 supporting) | likely pathogenic 2 | [Della Marina 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC11091643/) |
| [R23G](https://jberon.github.io/cmt2e-evidence/#/change/R23G) c.67C>G | 2 | 1 | 1 | — | 1 against | about 1 in 180,000 (seen 9 times) | 0 | 0.491 (counts neither way) | −2.7 (BP4 moderate) | uncertain significance 2 | [Bacquet 2018](https://pmc.ncbi.nlm.nih.gov/articles/PMC6224714/) |
| [E90G](https://jberon.github.io/cmt2e-evidence/#/change/E90G) c.269A>G | 2 | 1 | 0 | — | 1 | not seen | 0 | 0.989 (PP3 three points) | −10.3 (counts neither way) | pathogenic 2 | [Lerat 2019b](https://pmc.ncbi.nlm.nih.gov/articles/PMC6732311/) |
| [L333P](https://jberon.github.io/cmt2e-evidence/#/change/L333P) c.998T>C | 2 | 2 | 0 | 1 | — | not seen | 0 | 0.999 (PP3 strong) | −18.8 (PP3 three points) | likely pathogenic 1 | [Bacquet 2018](https://pmc.ncbi.nlm.nih.gov/articles/PMC6224714/), [Kim 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC8830812/) |
| [D343del](https://jberon.github.io/cmt2e-evidence/#/change/D343del) c.1027_1029del | 2 | 1 | 0 | — | 1 | not seen | 0 | — | — | uncertain significance 2 | [Østern 2013](https://pmc.ncbi.nlm.nih.gov/articles/PMC3849068/), [Østern 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC3900263/) |
| [R100P](https://jberon.github.io/cmt2e-evidence/#/change/R100P) c.299G>C | 1 | 1 | 0 | — | — | not seen | 0 | 1.000 (PP3 strong) | −14.7 (PP3 three points) | likely pathogenic 1 | [Antoniadi 2015](https://pmc.ncbi.nlm.nih.gov/articles/PMC4578331/) |
| [A102S](https://jberon.github.io/cmt2e-evidence/#/change/A102S) c.304G>T | 1 | 1 | 0 | — | — | about 1 in 180,000 (seen 9 times) | 1 | 0.616 (counts neither way) | −8.3 (counts neither way) | — | [Cheng 2026](https://pmc.ncbi.nlm.nih.gov/articles/PMC13580031/) |
| [M193I](https://jberon.github.io/cmt2e-evidence/#/change/M193I) c.579G>A | 1 | 1 | 0 | — | 1 against | about 1 in 6,900 (seen 231 times) | 0 | 0.564 (counts neither way) | −4.2 (BP4 supporting) | uncertain significance 1 | [Antoniadi 2015](https://pmc.ncbi.nlm.nih.gov/articles/PMC4578331/) |
| [L311P](https://jberon.github.io/cmt2e-evidence/#/change/L311P) c.932T>C | 1 | 1 | 0 | — | — | not seen | 0 | 0.998 (PP3 strong) | −12.4 (PP3 moderate) | — | [Horga 2017](https://pmc.ncbi.nlm.nih.gov/articles/PMC5580821/) |
| [L336P](https://jberon.github.io/cmt2e-evidence/#/change/L336P) c.1007T>C | 1 | 1 | 0 | — | — | not seen | 0 | 0.996 (PP3 strong) | −14.9 (PP3 three points) | in other words 1 | [Drew 2015](https://pmc.ncbi.nlm.nih.gov/articles/PMC4367087/) |
| [S438C](https://jberon.github.io/cmt2e-evidence/#/change/S438C) c.1313C>G | 1 | 1 | 0 | — | — | not seen | 0 | 0.179 (counts neither way) | −8.9 (counts neither way) | uncertain significance 1 | [Molaei 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12663307/) |
| [Y443N](https://jberon.github.io/cmt2e-evidence/#/change/Y443N) c.1327T>A | 1 | 1 | 0 | 1 | — | about 1 in 47,000 (seen 34 times) | 1 | 0.357 (counts neither way) | −4.1 (BP4 supporting) | likely pathogenic 1 | [Kim 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC8830812/) |

## Records in ClinVar disagree

| Change | People | Families | Carriers without signs | New in the family (de novo) | Goes with the disease (segregation) | In gnomAD | Laboratory studies | AlphaMissense | ESM1b | The papers' own class, by person | Papers |
|---|---:|---:|---:|---|---|---|---:|---|---|---|---|
| [T88P](https://jberon.github.io/cmt2e-evidence/#/change/T88P) c.262A>C | 23 † | 14 | 0 | — | 3 | not seen | 0 | 0.834 (PP3 supporting) | −14.1 (PP3 three points) | likely pathogenic 23 | [Mul 2020](https://pubmed.ncbi.nlm.nih.gov/32979786/), [de Boer 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC10345048/) |
| [P440L](https://jberon.github.io/cmt2e-evidence/#/change/P440L) c.1319C>T | 10 † | 6 | 0 | 1 | — | about 1 in 200,000 (seen 8 times) | 3 | 0.510 (counts neither way) | −8.0 (counts neither way) | in other words 4, likely pathogenic 3, uncertain significance 1 | [Antoniadi 2015](https://pmc.ncbi.nlm.nih.gov/articles/PMC4578331/), [Bacquet 2018](https://pmc.ncbi.nlm.nih.gov/articles/PMC6224714/), [Choi 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC8926773/), [Drew 2015](https://pmc.ncbi.nlm.nih.gov/articles/PMC4367087/), [Kim 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC8830812/), [Wang 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC11043192/) |

## Not in ClinVar, or listed without a class

| Change | People | Families | Carriers without signs | New in the family (de novo) | Goes with the disease (segregation) | In gnomAD | Laboratory studies | AlphaMissense | ESM1b | The papers' own class, by person | Papers |
|---|---:|---:|---:|---|---|---|---:|---|---|---|---|
| [P22R](https://jberon.github.io/cmt2e-evidence/#/change/P22R) c.65C>G | 4 | 1 | 0 | — | 1 | not seen | 3 | 0.681 (counts neither way) | −10.0 (counts neither way) | — | [Kim 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC8830812/) |
| [D99A](https://jberon.github.io/cmt2e-evidence/#/change/D99A) c.296A>C | 3 | 1 | 0 | — | 1 | not seen | 0 | 0.993 (PP3 strong) | −10.6 (counts neither way) | uncertain significance 3 | [Mul 2020](https://pubmed.ncbi.nlm.nih.gov/32979786/) |
| [P22T](https://jberon.github.io/cmt2e-evidence/#/change/P22T) c.64C>A | 2 | 2 | 0 | 1 | — | not seen | 4 | 0.245 (counts neither way) | −9.9 (counts neither way) | pathogenic 1 | [Kim 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC8830812/), [Nguyen-Le 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC9480926/) |
| [F104V](https://jberon.github.io/cmt2e-evidence/#/change/F104V) c.310T>G | 2 | 2 | 0 | 1 | — | not seen | 1 | 0.995 (PP3 strong) | −13.0 (PP3 moderate) | likely pathogenic 1, pathogenic 1 | [Della Marina 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC11091643/), [Laššuthová 2016](https://pmc.ncbi.nlm.nih.gov/articles/PMC4994270/) |
| [Q332del](https://jberon.github.io/cmt2e-evidence/#/change/Q332del) c.995_997del | 1 | 1 | 0 | — | — | not seen | 0 | — | — | pathogenic 1 | [Bacquet 2018](https://pmc.ncbi.nlm.nih.gov/articles/PMC6224714/) |
| [K467N](https://jberon.github.io/cmt2e-evidence/#/change/K467N) c.1401G>C | 1 | 1 | 0 | 1 | — | about 1 in 1,600,000 (seen 1 time) | 1 | 0.315 (counts neither way) | −7.4 (counts neither way) | likely pathogenic 1 | [Kim 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC8830812/) |

## NEFL change cannot be looked up

| Change | People | Families | Carriers without signs | New in the family (de novo) | Goes with the disease (segregation) | In gnomAD | Laboratory studies | AlphaMissense | ESM1b | The papers' own class, by person | Papers |
|---|---:|---:|---:|---|---|---|---:|---|---|---|---|
| [Y18\*](https://jberon.github.io/cmt2e-evidence/#/change/Y18%2A) (DNA change not certain) | 4 | 1 | 0 | — | 1 | — | 0 | — | — | pathogenic 4 | [da Silva Gomes 2026](https://pmc.ncbi.nlm.nih.gov/articles/PMC13033916/) |

## What ClinVar's entries cite

Laboratories have rated 17 of the 24 open changes in ClinVar. Two more, P22R and P22T, are listed there without a class, four are not in ClinVar, and one cannot be looked up. This table has the 17, with the papers that describe the people here. The years are those in which a laboratory last looked at its entry.

The last column counts these papers. An earlier report of the same people counts too: an entry on L333P cites [Choi 2004](https://pubmed.ncbi.nlm.nih.gov/15241803/), most likely the first report of a family in [Kim 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC8830812/). A laboratory may know a paper that it does not name. One entry on T88P counts affected relatives as strong evidence (code PP1) and names no paper. All entries, with the papers that they cite, are in [`tools/maps/clinvar_open.csv`](../tools/maps/clinvar_open.csv).

| Change | What the entries say, and when | People here | Papers that describe them | Cited in ClinVar |
|---|---|---:|---|---|
| [T88P](https://jberon.github.io/cmt2e-evidence/#/change/T88P) c.262A>C | pathogenic: 2021; uncertain significance: 2021 | 23 | [Mul 2020](https://pubmed.ncbi.nlm.nih.gov/32979786/), [de Boer 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC10345048/) | none |
| [L312P](https://jberon.github.io/cmt2e-evidence/#/change/L312P) c.935T>C | uncertain significance: 2018, 2022 | 7 | [Hwang 2021](https://pmc.ncbi.nlm.nih.gov/articles/PMC8584387/), [Kim 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC8830812/) | none |
| [L94F](https://jberon.github.io/cmt2e-evidence/#/change/L94F) c.280C>T | uncertain significance: 2019, 2024 | 3 | [Inmongkol 2026](https://pmc.ncbi.nlm.nih.gov/articles/PMC13227709/), [Kulsirichawaroj 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC10789325/) | none; one entry cites [Sun 2017](https://pubmed.ncbi.nlm.nih.gov/27862672/), on other people |
| [L97I](https://jberon.github.io/cmt2e-evidence/#/change/L97I) c.289C>A | uncertain significance: 2018, no date | 3 | [Oeztuerk 2026](https://pmc.ncbi.nlm.nih.gov/articles/PMC13100818/) | none; one entry is from the laboratory of the authors of [Oeztuerk 2026](https://pmc.ncbi.nlm.nih.gov/articles/PMC13100818/) |
| [P8S](https://jberon.github.io/cmt2e-evidence/#/change/P8S) c.22C>T | uncertain significance: 2020, 2020, 2022 | 2 | [Della Marina 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC11091643/) | none |
| [D343del](https://jberon.github.io/cmt2e-evidence/#/change/D343del) c.1027_1029del | uncertain significance: 2019 | 2 | [Østern 2013](https://pmc.ncbi.nlm.nih.gov/articles/PMC3849068/), [Østern 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC3900263/) | none |
| [A102S](https://jberon.github.io/cmt2e-evidence/#/change/A102S) c.304G>T | uncertain significance: 2023, no date | 1 | [Cheng 2026](https://pmc.ncbi.nlm.nih.gov/articles/PMC13580031/) | none; one entry cites [Volodarsky 2021](https://pubmed.ncbi.nlm.nih.gov/32376792/), on other people |
| [L336P](https://jberon.github.io/cmt2e-evidence/#/change/L336P) c.1007T>C | likely pathogenic: no date; uncertain significance: no date | 1 | [Drew 2015](https://pmc.ncbi.nlm.nih.gov/articles/PMC4367087/) | none; one entry is from the laboratory of the authors of [Drew 2015](https://pmc.ncbi.nlm.nih.gov/articles/PMC4367087/) |
| [S438C](https://jberon.github.io/cmt2e-evidence/#/change/S438C) c.1313C>G | uncertain significance: 2024 | 1 | [Molaei 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12663307/) | none; one entry is from the laboratory of the authors of [Molaei 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12663307/) |
| [P440L](https://jberon.github.io/cmt2e-evidence/#/change/P440L) c.1319C>T | likely pathogenic: 2026, no date; pathogenic: 2024, 2024; uncertain significance: 2020, no date | 10 | [Antoniadi 2015](https://pmc.ncbi.nlm.nih.gov/articles/PMC4578331/), [Bacquet 2018](https://pmc.ncbi.nlm.nih.gov/articles/PMC6224714/), [Choi 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC8926773/), [Drew 2015](https://pmc.ncbi.nlm.nih.gov/articles/PMC4367087/), [Kim 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC8830812/), [Wang 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC11043192/) | 5 of 6 |
| [R23G](https://jberon.github.io/cmt2e-evidence/#/change/R23G) c.67C>G | uncertain significance: 2020, 2025 | 2 | [Bacquet 2018](https://pmc.ncbi.nlm.nih.gov/articles/PMC6224714/) | 1 of 1 |
| [E90G](https://jberon.github.io/cmt2e-evidence/#/change/E90G) c.269A>G | uncertain significance: 2025 | 2 | [Lerat 2019b](https://pmc.ncbi.nlm.nih.gov/articles/PMC6732311/) | 1 of 1 |
| [L333P](https://jberon.github.io/cmt2e-evidence/#/change/L333P) c.998T>C | uncertain significance: 2022 | 2 | [Bacquet 2018](https://pmc.ncbi.nlm.nih.gov/articles/PMC6224714/), [Kim 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC8830812/) | 1 of 2 |
| [R100P](https://jberon.github.io/cmt2e-evidence/#/change/R100P) c.299G>C | uncertain significance: 2021, 2023 | 1 | [Antoniadi 2015](https://pmc.ncbi.nlm.nih.gov/articles/PMC4578331/) | 1 of 1 |
| [M193I](https://jberon.github.io/cmt2e-evidence/#/change/M193I) c.579G>A | uncertain significance: 2021, 2022, 2022, 2025, 2025 | 1 | [Antoniadi 2015](https://pmc.ncbi.nlm.nih.gov/articles/PMC4578331/) | 1 of 1 |
| [L311P](https://jberon.github.io/cmt2e-evidence/#/change/L311P) c.932T>C | uncertain significance: 2023 | 1 | [Horga 2017](https://pmc.ncbi.nlm.nih.gov/articles/PMC5580821/) | 1 of 1 |
| [Y443N](https://jberon.github.io/cmt2e-evidence/#/change/Y443N) c.1327T>A | uncertain significance: 2024, 2024 | 1 | [Kim 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC8830812/) | 1 of 1 |

## Codon 472 in the older reference genome

The older human reference genome, GRCh37 (also called hg19), has one letter too many in NEFL, just before codon 472. It has seven equal letters in a row where the newer genome, GRCh38, and the transcript have six (c.1408 to c.1413). Read against GRCh37, almost everyone seems to lack one letter: 279,884 of 279,886 copies of the gene in gnomAD 2.1.1, which was read that way. So a test that is read against GRCh37 can report a frameshift in someone who has none.

Three entries in ClinVar probably show that difference, and no frameshift in a patient. All three came from the Genesis Genome Database, each from someone who was ill.

| In ClinVar | Its class there | What it probably is |
|---|---|---|
| [c.1413del](https://www.ncbi.nlm.nih.gov/clinvar/variation/694999/) (one entry) | Uncertain significance | No change at all. Three laboratories list the same deletion as benign or likely benign ([VCV001284880](https://www.ncbi.nlm.nih.gov/clinvar/variation/1284880/)). |
| [c.1414del](https://www.ncbi.nlm.nih.gov/clinvar/variation/694998/) (two entries) | Uncertain significance | p.Ser472Pro, one building block of the protein for another. The rest of the protein stays as it is. |

A real extra letter at this place is another matter. Labcorp Genetics lists one as pathogenic (c.1413dup, p.Ser472Leufs\*2). ClinVar files that entry under [c.1414=](https://www.ncbi.nlm.nih.gov/clinvar/variation/1984363/), which looks like no change.

So if a report names a frameshift at codon 472, ask against which reference genome it was read. What this rests on is in [`tools/maps/codon_472.csv`](../tools/maps/codon_472.csv), and the entries are in [`tools/maps/clinvar_cut_short.csv`](../tools/maps/clinvar_cut_short.csv).

## How each change runs in families

30 of the 110 families tell something about whether the change goes with the disease. They are of all changes, not only of those that ClinVar leaves open. This page gives the numbers and no points, because the weight depends on how the disease behaves and on the rest of the evidence.

- [The guidance that ClinGen published in 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC10806742/) counts affected relatives who carry the change (code PP1), and not the first person of the family. Where some carriers stay well, it counts affected people only. Families in which two changed copies are needed are counted in another way.
- [An older method, from 2016](https://pmc.ncbi.nlm.nih.gov/articles/PMC4908147/), counts how often the change was passed on from parent to child between affected people (meioses).
- **Families that share ancestors do not count as separate families.** In [Mul 2020](https://pubmed.ncbi.nlm.nih.gov/32979786/), 10 of the 13 families with T88P are related, with shared ancestors three to six generations back, and the paper does not say which. 12 of the 13 come from one region, and its authors suggest one founder, although they found no ancestor common to all. So they cannot be counted as 13 separate families. The three families with E396K in [Lin 2011](https://pmc.ncbi.nlm.nih.gov/articles/PMC3242783/) are not related, because the DNA around the gene differs.
- No paper here gives the age of a carrier without signs. The disease can begin late in life, so nobody can tell whether these people would have fallen ill later.
- Papers mostly describe families in which the change goes with the disease. Evidence against a change is printed less often.

| Change | Family | Affected relatives who carry it | Times passed on (meioses) | Affected relatives without it | Well relatives tested, without it | Carriers without signs | What to know |
|---|---|---:|---:|---:|---:|---:|---|
| P8S | [Della Marina 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC11091643/) | 1 | 1 | — | — | 0 | the father has it in some of his cells only, and is mildly affected |
| P8Q | [Nghia 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC11949311/) | 1 | 1 | 0 | — | 0 | — |
| Y18\* | [Candayan 2021](https://pmc.ncbi.nlm.nih.gov/articles/PMC8409130/) | — | — | 0 | — | 0 | recessive: affected people have two changed copies; the paper says that it goes with the disease, and gives no number |
| Y18\* | [da Silva Gomes 2026](https://pmc.ncbi.nlm.nih.gov/articles/PMC13033916/), family I | 3 | — | 0 | — | 0 | recessive: affected people have two changed copies |
| P22R | [Kim 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC8830812/), FC99 | 3 | — | — | — | 0 | — |
| R23G | [Bacquet 2018](https://pmc.ncbi.nlm.nih.gov/articles/PMC6224714/) | 0 | 0 | — | — | 1 | the change does not go with the disease here, and the authors say that some carriers may stay well or that another gene may be the cause |
| T88P | [Mul 2020](https://pubmed.ncbi.nlm.nih.gov/32979786/), 1 | 5 | 8 | 0 | — | 0 | may be one of the 10 related families; at least one more person must carry it, see [the tree](TREES.md) |
| T88P | [Mul 2020](https://pubmed.ncbi.nlm.nih.gov/32979786/), 2 | 2 | — | 0 | 1 | 0 | may be one of the 10 related families |
| T88P | [Mul 2020](https://pubmed.ncbi.nlm.nih.gov/32979786/), 4 | 1 | — | 0 | — | 0 | may be one of the 10 related families |
| E90G | [Lerat 2019b](https://pmc.ncbi.nlm.nih.gov/articles/PMC6732311/), XIX | 1 | 1 | 0 | — | 0 | — |
| L97I | [Oeztuerk 2026](https://pmc.ncbi.nlm.nih.gov/articles/PMC13100818/) | 1 | 1 | — | — | 0 | — |
| N98S | [Antoniadi 2015](https://pmc.ncbi.nlm.nih.gov/articles/PMC4578331/) | — | — | 0 | — | 0 | the paper says that it goes with the disease, and gives no number |
| N98S | [Yang 2016](https://pmc.ncbi.nlm.nih.gov/articles/PMC4877039/) | 1 | 1 | 0 | — | 0 | — |
| D99A | [Mul 2020](https://pubmed.ncbi.nlm.nih.gov/32979786/), 3 | 2 | — | 0 | — | 0 | — |
| M193I | [Antoniadi 2015](https://pmc.ncbi.nlm.nih.gov/articles/PMC4578331/) | 0 | 0 | 1 | — | 0 | the change does not go with the disease here |
| E210\* | [Yum 2009](https://pmc.ncbi.nlm.nih.gov/articles/PMC4439312/) | 3 | — | 0 | 1 | 2 | recessive: affected people have two changed copies |
| Y265C | [Drew 2015](https://pmc.ncbi.nlm.nih.gov/articles/PMC4367087/), N | 3 | 3 | 0 | 1 | 0 | — |
| Y265C | [Machado 2019](https://pmc.ncbi.nlm.nih.gov/articles/PMC6859411/), family 1 | 1 | 1 | 0 | — | 0 | — |
| L268R | [Drew 2015](https://pmc.ncbi.nlm.nih.gov/articles/PMC4367087/), M | 3 | 3 | 0 | 1 | 0 | — |
| L312P | [Kim 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC8830812/), FC804 | 2 | 3 | 0 | — | 0 | at least one more person must carry it, see [the tree](TREES.md) |
| L312P | [Kim 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC8830812/), FC838 | 2 | 2 | 0 | — | 0 | new in the first person, and then passed on |
| D343del | [Østern 2013](https://pmc.ncbi.nlm.nih.gov/articles/PMC3849068/) | 1 | — | 0 | — | 0 | — |
| R367\* | [Sainio 2018](https://pmc.ncbi.nlm.nih.gov/articles/PMC5991776/) | 1 | — | 0 | — | 2 | recessive: affected people have two changed copies |
| I384F | [Kim 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC8830812/), FC1037 | 3 | — | — | — | 0 | — |
| I384F | [Kim 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC8830812/), FC221 | 7 | — | — | — | 0 | — |
| E396K | [Kim 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC8830812/), FC7 | 1 | — | — | — | 0 | — |
| E396K | [Kim 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC8830812/), FC154 | 2 | — | — | — | 0 | — |
| E396K | [Kim 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC8830812/), FC330 | 2 | — | — | — | 0 | — |
| R421\* | [Agrawal 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC4227917/), 20 | 3 | 3 | 0 | — | 0 | — |
| P440L | [Drew 2015](https://pmc.ncbi.nlm.nih.gov/articles/PMC4367087/), P | 2 | 2 | 0 | 1 | 0 | the paper calls it unclear whether the change goes with the disease; 1 carrier whose health is not known; at least one more person must carry it, see [the tree](TREES.md) |

The first person of each family is not counted. A dash means that the paper does not say. Quotes are in [`data/families.csv`](../data/families.csv).

Papers also say of changes that nobody here is listed with that they did **not** go with the disease in a family: L97F ([Drew 2015](https://pmc.ncbi.nlm.nih.gov/articles/PMC4367087/)), I213M ([Yum 2009](https://pmc.ncbi.nlm.nih.gov/articles/PMC4439312/)), K529E ([Laššuthová 2016](https://pmc.ncbi.nlm.nih.gov/articles/PMC4994270/)).

### New in the child (de novo)

The rules give more weight to a new change when tests confirm that the father and the mother are the parents (code PS2) than when they do not (code PM6). Only 3 of these 20 families have a paper that says so. Reading the genes of parents and child together (trio sequencing) usually shows it as well.

| Change | Families | How it was shown | Parents confirmed by tests | Papers |
|---|---:|---|---|---|
| P8L | 1 | both parents tested | not said | [Kim 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC8830812/) |
| P22T | 1 | relatives tested | not said | [Nguyen-Le 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC9480926/) |
| L94F | 2 | both parents tested (2) | not said (2) | [Kulsirichawaroj 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC10789325/) |
| N98S | 7 | both parents tested (2), trio sequencing (2), relatives tested (3) | yes (2), no (2), not said (3) | [Kim 2023a](https://pmc.ncbi.nlm.nih.gov/articles/PMC10174204/), [Kulsirichawaroj 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC10789325/), [Zech 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12316014/), [Horga 2017](https://pmc.ncbi.nlm.nih.gov/articles/PMC5580821/), [Seo 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC8962085/) |
| F104V | 1 | relatives tested | no | [Della Marina 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC11091643/) |
| L268P | 1 | both parents tested | yes | [Molaei 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12663307/) |
| L312P | 1 | both parents tested | not said | [Kim 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC8830812/) |
| L333P | 1 | both parents tested | not said | [Kim 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC8830812/) |
| E396K | 2 | both parents tested (2) | not said (2) | [Kim 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC8830812/) |
| P440L | 1 | both parents tested | not said | [Kim 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC8830812/) |
| Y443N | 1 | both parents tested | not said | [Kim 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC8830812/) |
| K467N | 1 | both parents tested | not said | [Kim 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC8830812/) |

"Relatives tested" means that the paper does not say which relatives.

In all, both parents were tested in 13 of the 20 families, and in 2 more the genes of parents and child were read together. In these families the change was new in 21 people: in [20](https://jberon.github.io/cmt2e-evidence/#/people?denovo=yes) as the paper says it, and in one whose authors only assume it. Two of the 21 are in one family and probably one person. One more family is not in the table, because the change there, P8S, came from a parent who has it in only part of the cells.

## What prediction programs say

AlphaMissense and ESM1b give a score to every possible change of one building block of a protein. [A study](https://pmc.ncbi.nlm.nih.gov/articles/PMC12208618/) worked out how far each score may count when a change is classified. The levels here follow it, and use the codes of the ACMG rules: PP3 speaks for disease, and BP4 against it. Three points lie between moderate and strong.

**Near the start of the protein, the programs give no evidence even for changes that are known to cause disease.** ClinVar lists 16 changes of one building block as disease-causing or likely so. For the 12 from position 90 on, both scores count as evidence for disease. For the other four, P8R, P8Q, P8L and P22S, neither does. So a score that does not speak for disease says little about a change near the start.

The study sets stricter limits than AlphaMissense itself does. The program's own class for P8R and P8L is likely pathogenic, for P8Q ambiguous, and for P22S likely benign.

Neither score speaks for disease in the four changes that ClinVar lists as benign or likely benign, E194D, A195V, L336V and D468N. ClinVar's own classes may rest in part on programs like these, so this is not an independent test.

| Change | Position | Part of the protein | ClinVar | AlphaMissense | ESM1b |
|---|---:|---|---|---|---|
| [P8R](https://jberon.github.io/cmt2e-evidence/#/change/P8R) c.23C>G | 8 | head | [Pathogenic or likely pathogenic, 2 stars](https://www.ncbi.nlm.nih.gov/clinvar/variation/66688/) | 0.635 (counts neither way) | −3.6 (BP4 supporting) |
| [P8Q](https://jberon.github.io/cmt2e-evidence/#/change/P8Q) c.23C>A | 8 | head | [Pathogenic, 1 star](https://www.ncbi.nlm.nih.gov/clinvar/variation/66687/) | 0.373 (counts neither way) | −5.0 (BP4 supporting) |
| [P8L](https://jberon.github.io/cmt2e-evidence/#/change/P8L) c.23C>T | 8 | head | [Pathogenic or likely pathogenic, 2 stars](https://www.ncbi.nlm.nih.gov/clinvar/variation/66689/) | 0.623 (counts neither way) | −9.8 (counts neither way) |
| [P22S](https://jberon.github.io/cmt2e-evidence/#/change/P22S) c.64C>T | 22 | head | [Pathogenic or likely pathogenic, 2 stars](https://www.ncbi.nlm.nih.gov/clinvar/variation/14029/) | 0.149 (BP4 supporting) | −7.8 (counts neither way) |
| [E90K](https://jberon.github.io/cmt2e-evidence/#/change/E90K) c.268G>A | 90 | head | [Pathogenic, 2 stars](https://www.ncbi.nlm.nih.gov/clinvar/variation/66690/) | 0.998 (PP3 strong) | −11.2 (PP3 supporting) |
| [E90A](https://jberon.github.io/cmt2e-evidence/#/change/E90A) c.269A>C | 90 | head | [Likely pathogenic, 1 star](https://www.ncbi.nlm.nih.gov/clinvar/variation/4899768/) | 0.997 (PP3 strong) | −10.9 (PP3 supporting) |
| [L94P](https://jberon.github.io/cmt2e-evidence/#/change/L94P) c.281T>C | 94 | rod | [Likely pathogenic, 1 star](https://www.ncbi.nlm.nih.gov/clinvar/variation/14033/) | 1.000 (PP3 strong) | −14.7 (PP3 three points) |
| [N98H](https://jberon.github.io/cmt2e-evidence/#/change/N98H) c.292A>C | 98 | rod | [Likely pathogenic, 2 stars](https://www.ncbi.nlm.nih.gov/clinvar/variation/2579045/) | 0.999 (PP3 strong) | −14.3 (PP3 three points) |
| [N98S](https://jberon.github.io/cmt2e-evidence/#/change/N98S) c.293A>G | 98 | rod | [Pathogenic or likely pathogenic, 2 stars](https://www.ncbi.nlm.nih.gov/clinvar/variation/41236/) | 0.996 (PP3 strong) | −11.4 (PP3 supporting) |
| [Y265N](https://jberon.github.io/cmt2e-evidence/#/change/Y265N) c.793T>A | 265 | rod | [Likely pathogenic, 1 star](https://www.ncbi.nlm.nih.gov/clinvar/variation/2067835/) | 0.983 (PP3 three points) | −13.9 (PP3 moderate) |
| [Y265C](https://jberon.github.io/cmt2e-evidence/#/change/Y265C) c.794A>G | 265 | rod | [Likely pathogenic, 2 stars](https://www.ncbi.nlm.nih.gov/clinvar/variation/155740/) | 0.989 (PP3 three points) | −11.9 (PP3 supporting) |
| [L268P](https://jberon.github.io/cmt2e-evidence/#/change/L268P) c.803T>C | 268 | rod | [Pathogenic, 1 star](https://www.ncbi.nlm.nih.gov/clinvar/variation/66698/) | 0.998 (PP3 strong) | −14.4 (PP3 three points) |
| [L268R](https://jberon.github.io/cmt2e-evidence/#/change/L268R) c.803T>G | 268 | rod | [Likely pathogenic, 1 star](https://www.ncbi.nlm.nih.gov/clinvar/variation/155741/) | 0.953 (PP3 moderate) | −13.5 (PP3 moderate) |
| [Q332P](https://jberon.github.io/cmt2e-evidence/#/change/Q332P) c.995A>C | 332 | rod | [Pathogenic, 1 star](https://www.ncbi.nlm.nih.gov/clinvar/variation/14028/) | 0.998 (PP3 strong) | −16.2 (PP3 three points) |
| [I384F](https://jberon.github.io/cmt2e-evidence/#/change/I384F) c.1150A>T | 384 | rod | [Pathogenic or likely pathogenic, 2 stars](https://www.ncbi.nlm.nih.gov/clinvar/variation/2735143/) | 0.996 (PP3 strong) | −13.7 (PP3 moderate) |
| [E396K](https://jberon.github.io/cmt2e-evidence/#/change/E396K) c.1186G>A | 396 | rod | [Pathogenic, 2 stars](https://www.ncbi.nlm.nih.gov/clinvar/variation/66671/) | 0.997 (PP3 strong) | −14.4 (PP3 three points) |
| [E194D](https://jberon.github.io/cmt2e-evidence/#/change/E194D) c.582A>C | 194 | rod | [Benign or likely benign, 2 stars](https://www.ncbi.nlm.nih.gov/clinvar/variation/464927/) | 0.142 (BP4 supporting) | −4.2 (BP4 supporting) |
| [A195V](https://jberon.github.io/cmt2e-evidence/#/change/A195V) c.584C>T | 195 | rod | [Benign or likely benign, 2 stars](https://www.ncbi.nlm.nih.gov/clinvar/variation/386660/) | 0.113 (BP4 supporting) | −6.5 (counts neither way) |
| [L336V](https://jberon.github.io/cmt2e-evidence/#/change/L336V) c.1006C>G | 336 | rod | [Likely benign, 2 stars](https://www.ncbi.nlm.nih.gov/clinvar/variation/417206/) | 0.142 (BP4 supporting) | −6.5 (counts neither way) |
| [D468N](https://jberon.github.io/cmt2e-evidence/#/change/D468N) c.1402G>A | 468 | tail | [Benign or likely benign, 2 stars](https://www.ncbi.nlm.nih.gov/clinvar/variation/66676/) | 0.084 (BP4 moderate) | −7.1 (counts neither way) |

If you use a program for this, choose it before you look, and use the same one for every change. Taking whichever score suits better counts chance as evidence. The scores of all changes are in [`data/variants.csv`](../data/variants.csv).

## How to read the columns

- **New in the family (de novo)** counts families in which the paper says that the change arose for the first time in the patient. The quote is in [`data/families.csv`](../data/families.csv).
- **Goes with the disease (segregation)** counts families in which the paper says that affected relatives carry the change, or that it follows the disease in the family. "Against" means that it did not.
- A dash means that no paper here reports it, not that it was looked for and ruled out.
- **In gnomAD** is the share of chromosomes among its 807,162 people, read on 29 December 2026. "Not seen" means that gnomAD has no confirmed copy of the change. A change can also be [seen too often](HOW_MANY.md#how-common-a-single-gene-change-can-be) to be a likely cause.
- **AlphaMissense and ESM1b** are [prediction programs](CURATION.md#what-prediction-programs-say). A dash stands where the change is not one building block for another.
- **The papers' own class** is what each paper calls the change. "In other words" means that it uses a scale of its own, or says only that the change causes the disease.
- † One or more may be the same person as someone in another paper here. Do not count them as independent before reading [`data/duplicates.csv`](../data/duplicates.csv).
- Papers that could not be used may hold more: see the column "In papers not used" in [VARIANTS.md](VARIANTS.md).

Sending evidence to ClinVar is a matter for the laboratories and expert panels that classify variants, working from the papers themselves.

Written by `tools/make_summaries.py` from the files in `data/`. Do not edit by hand. <!-- not on the web page -->
