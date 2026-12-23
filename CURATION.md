# Variants that may be worth another look in ClinVar

These variants have published patients here, but on 23 December 2026 (UTC) ClinVar listed them as of uncertain significance or
did not list them. This page gathers the published evidence for people who classify variants.

**It is not a classification.** It does not say that any of these variants causes disease. Generated from `data/` by
`make_summaries_md.py`; do not edit by hand.

| Variant | ClinVar | People | Papers | Recorded as de novo | Segregation reported | With nerve data |
|---|---|---:|---|---:|---:|---:|
| p.L94F (c.280C>T) | Uncertain significance | 5 † | [PMC10789325](https://pmc.ncbi.nlm.nih.gov/articles/PMC10789325/), [PMC12811135](https://pmc.ncbi.nlm.nih.gov/articles/PMC12811135/), [PMC13227709](https://pmc.ncbi.nlm.nih.gov/articles/PMC13227709/) | 4 | 4 | 2 |
| p.L312P (c.935T>C) | Uncertain significance | 5 † | [PMC8584387](https://pmc.ncbi.nlm.nih.gov/articles/PMC8584387/), [PMC8830812](https://pmc.ncbi.nlm.nih.gov/articles/PMC8830812/) | 2 | 0 | 4 |
| p.L97I (c.289C>A) | Uncertain significance | 3 | [PMC13100818](https://pmc.ncbi.nlm.nih.gov/articles/PMC13100818/) | 0 | 2 | 3 |
| p.D99A (c.296A>C) | Not in ClinVar | 3 | [32979786](https://pubmed.ncbi.nlm.nih.gov/32979786/) | 0 | 0 | 0 |
| p.Asp343del (c.1027_1029del) | Uncertain significance | 2 | [PMC3849068](https://pmc.ncbi.nlm.nih.gov/articles/PMC3849068/), [PMC3900263](https://pmc.ncbi.nlm.nih.gov/articles/PMC3900263/) | 0 | 0 | 0 |
| p.P8S (c.22C>T) | Uncertain significance | 2 | [PMC11091643](https://pmc.ncbi.nlm.nih.gov/articles/PMC11091643/) | 0 | 2 | 2 |
| p.E90G (c.269A>G) | Uncertain significance | 2 | [PMC6732311](https://pmc.ncbi.nlm.nih.gov/articles/PMC6732311/) | 0 | 2 | 0 |
| p.F104V (c.310T>G) | Not in ClinVar | 2 | [PMC11091643](https://pmc.ncbi.nlm.nih.gov/articles/PMC11091643/), [PMC4994270](https://pmc.ncbi.nlm.nih.gov/articles/PMC4994270/) | 1 | 1 | 0 |
| p.R23G (c.67C>G) | Uncertain significance | 2 | [PMC6224714](https://pmc.ncbi.nlm.nih.gov/articles/PMC6224714/) | 0 | 0 | 0 |
| p.L333P (c.998T>C) | Uncertain significance | 2 | [PMC6224714](https://pmc.ncbi.nlm.nih.gov/articles/PMC6224714/), [PMC8830812](https://pmc.ncbi.nlm.nih.gov/articles/PMC8830812/) | 1 | 0 | 2 |
| p.L336P (c.1007T>C) | Uncertain significance | 1 | [PMC4367087](https://pmc.ncbi.nlm.nih.gov/articles/PMC4367087/) | 0 | 0 | 0 |
| p.Y443N (c.1327T>A) | Uncertain significance | 1 | [PMC8830812](https://pmc.ncbi.nlm.nih.gov/articles/PMC8830812/) | 1 | 0 | 1 |
| p.K467N (c.1401G>C) | Not in ClinVar | 1 | [PMC8830812](https://pmc.ncbi.nlm.nih.gov/articles/PMC8830812/) | 1 | 0 | 1 |
| p.R100P (c.299G>C) | Uncertain significance | 1 | [PMC4578331](https://pmc.ncbi.nlm.nih.gov/articles/PMC4578331/) | 0 | 0 | 0 |
| p.M193I (c.579G>A) | Uncertain significance | 1 | [PMC4578331](https://pmc.ncbi.nlm.nih.gov/articles/PMC4578331/) | 0 | 0 | 0 |
| p.L311P (c.932T>C) | Uncertain significance | 1 | [PMC5580821](https://pmc.ncbi.nlm.nih.gov/articles/PMC5580821/) | 0 | 0 | 1 |
| p.Gln332del (c.995_997delAGC) | Not in ClinVar | 1 | [PMC6224714](https://pmc.ncbi.nlm.nih.gov/articles/PMC6224714/) | 0 | 0 | 1 |

17 variants, 35 people. The last three columns count people. Zero means that no
paper here reports it, not that it was tested and ruled out. "De novo" is the paper's word; `segregation_method` in
`data/individuals.csv` says how it was confirmed, where the paper does.

† At least one of these people may be the same person reported in another paper here, so do not count them as
independent without checking [`data/duplicates.csv`](data/duplicates.csv).

Carried here only as a second variant, beside another NEFL variant: p.R206S (c.616C>A), uncertain significance.

The rows behind each line are in `data/individuals.csv`: filter `variant_id`. Submitting to ClinVar is a decision for the
laboratories and expert panels that classify variants, working from the original papers.
