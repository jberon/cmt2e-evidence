# Does a search for CMT2E find the people who have it?

It misses most of them. Papers describe people with NEFL changes under 17 names, and CMT2E is the name for only 14 of the 167 who are ill. In PubMed, “CMT2E” finds four of the 49 papers that describe them, with 44 of the people. The name of the gene, NEFL, finds 29. In Europe PMC, which also searches full texts, it finds 42.

AI read the papers, and the maker of this dataset has checked 60 facts so far. Open the paper before you rely on a value.

![Under which names are people with NEFL changes described?](figures/names.svg)

## What it means for a study

- **Search for the gene, and search full texts.** In Europe PMC, [NEFL together with Charcot-Marie-Tooth or neuropathy](https://europepmc.org/search?query=%28%22NEFL%22%20AND%20%28%22Charcot-Marie-Tooth%22%20OR%20%22neuropathy%22%20OR%20%22neuropathies%22%29%29%20AND%20%28SRC%3AMED%29) gives 1,126 papers, and 41 of the 49 are among them. In PubMed, [NEFL](https://pubmed.ncbi.nlm.nih.gov/?term=%22NEFL%22) gives 443, with 29 of the 49. Put it in quotation marks there, or PubMed adds other words of its own. Or start from [the list of papers here](LITERATURE.md), which can be opened in Zotero and EndNote.
- **Ask for the gene, not for the name.** A register or a trial that asks for people with CMT2E can miss those whose letter says CMT type 1F, dominant intermediate CMT type G, spastic paraplegia or only CMT. The 19 people with E396K go by seven names, and the 18 with N98S by six.
- **Four of the names mean disease from NEFL.** OMIM, the catalogue of inherited diseases, has [CMT type 2E](https://omim.org/entry/607684), [CMT type 1F](https://omim.org/entry/607734) and [CMT, dominant intermediate type G](https://omim.org/entry/617882), which differ in how fast the nerves carry signals. Orphanet, the list of rare diseases, has a fourth for people with two changed copies, [CMT type 2B5](https://www.orpha.net/en/disease/detail/228374). Together the four are the names for 60 of the 167 people.
- **If you write about someone with an NEFL change, name the gene in the title or the abstract.** PubMed does not find 20 of the 49 papers by the gene, and so passes over 30 people. Six papers name it only in an extra file, which neither search reads. Five people are in those alone: [Abolhassani 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC10876633/), [Beecroft 2020](https://pmc.ncbi.nlm.nih.gov/articles/PMC7086001/), [Molaei 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12663307/), [Monies 2017](https://pmc.ncbi.nlm.nih.gov/articles/PMC5502059/), [Seo 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC8962085/) and [Vill 2026](https://pmc.ncbi.nlm.nih.gov/articles/PMC13438984/).

## How sure can we be?

**It is sure for these 49 papers. Of all the papers that exist, each search finds a smaller share than it does here.** Papers that nobody has found yet are missing from the count, and they are the hardest to find.

- **Compare the names with each other, and do not read a number as the share that a search finds.** 40 of the 49 papers were first found by [searching Europe PMC for NEFL](../protocol/SCREENING.md), so it is no surprise that NEFL finds most of them there. Embase and Scopus, two databases behind a subscription, were not tried.
- **Papers that could not be used show the same.** 68 more papers on people with an NEFL change are [behind a subscription or keep their rights](LITERATURE.md). In PubMed, “CMT2E” finds 14 of them and NEFL 39. Older ones write NF-L or neurofilament light, and with [these names as well](https://pubmed.ncbi.nlm.nih.gov/?term=%22NEFL%22%20OR%20%28%28%22NF-L%22%20OR%20%22neurofilament%20light%22%29%20AND%20%28%22Charcot-Marie-Tooth%22%20OR%20%22neuropathy%22%20OR%20%22neuropathies%22%29%29) PubMed finds 46.
- **One large paper decides much.** 40 of the 44 people whom “CMT2E” finds in PubMed are in [Kim 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC8830812/). And 21 of the 22 people with hereditary spastic paraplegia are in [Mul 2020](https://pubmed.ncbi.nlm.nih.gov/32979786/).
- **The names are the closest standard ones.** Papers use words of their own. AI matched them to the names in Mondo, a list of diseases, and [`tools/maps/disease_map.csv`](../tools/maps/disease_map.csv) shows every match.
- **The searches are of 1 January 2027.** They will find more later, here and in all.

## The numbers

### The 17 names

Of the 167 people with signs. Each has one name here, the standard name closest to the paper’s words. The short forms in the chart leave out “axonal” and “demyelinating”.

| Name | People | Families | Papers | Mostly in people with |
|---|---:|---:|---:|---|
| [Charcot-Marie-Tooth disease](https://jberon.github.io/cmt2e-evidence/#/people?disease=Charcot-Marie-Tooth%20disease) | 28 | 24 | 16 | N98S 10, L97I 3, L94F 3, P8Q 2, D343del 2, P8R 1 |
| [Charcot-Marie-Tooth disease, dominant intermediate G](https://jberon.github.io/cmt2e-evidence/#/people?disease=Charcot-Marie-Tooth%20disease%2C%20dominant%20intermediate%20G) | 27 | 9 | 2 | I384F 12, E396K 8, L312P 6, N98S 1 |
| [hereditary spastic paraplegia](https://jberon.github.io/cmt2e-evidence/#/people?disease=hereditary%20spastic%20paraplegia) | 22 | 15 | 2 | T88P 19, D99A 3 |
| [Charcot-Marie-Tooth disease type 2](https://jberon.github.io/cmt2e-evidence/#/people?disease=Charcot-Marie-Tooth%20disease%20type%202) | 20 | 12 | 4 | L268R 6, Y265C 4, P440L 3, P8R 2, R23G 1, L333P 1 |
| [Charcot-Marie-Tooth disease, demyelinating, type 1F](https://jberon.github.io/cmt2e-evidence/#/people?disease=Charcot-Marie-Tooth%20disease%2C%20demyelinating%2C%20type%201F) | 15 | 10 | 6 | P22R 4, E396K 3, P22T 2, R367\* 2, P8L 1, Q332P 1 |
| [Charcot-Marie-Tooth disease, axonal, type 2E](https://jberon.github.io/cmt2e-evidence/#/people?disease=Charcot-Marie-Tooth%20disease%2C%20axonal%2C%20type%202E) | 14 | 12 | 7 | P440L 3, E396K 3, Y265C 2, N98S 2, L333P 1, Y443N 1 |
| [Charcot-Marie-Tooth disease type 1](https://jberon.github.io/cmt2e-evidence/#/people?disease=Charcot-Marie-Tooth%20disease%20type%201) | 6 | 6 | 2 | P440L 2, N98S 2, P8R 2 |
| [Charcot-Marie-Tooth disease type 4](https://jberon.github.io/cmt2e-evidence/#/people?disease=Charcot-Marie-Tooth%20disease%20type%204) | 6 | 3 | 2 | Y18\* 5, E266\* 1 |
| [hereditary peripheral neuropathy](https://jberon.github.io/cmt2e-evidence/#/people?disease=hereditary%20peripheral%20neuropathy) | 6 | 5 | 3 | N98S 2, E90G 2, F104V 1, E396K 1 |
| [peripheral neuropathy](https://jberon.github.io/cmt2e-evidence/#/people?disease=peripheral%20neuropathy) | 5 | 4 | 3 | P8S 2, E396K 2, F104V 1 |
| [Charcot-Marie-Tooth disease type 2B5](https://jberon.github.io/cmt2e-evidence/#/people?disease=Charcot-Marie-Tooth%20disease%20type%202B5) | 4 | 1 | 1 | E210\* 4 |
| [neuromuscular disease](https://jberon.github.io/cmt2e-evidence/#/people?disease=neuromuscular%20disease) | 4 | 1 | 1 | R421\* 4 |
| [polyneuropathy](https://jberon.github.io/cmt2e-evidence/#/people?disease=polyneuropathy) | 4 | 2 | 1 | T88P 4 |
| [auditory neuropathy](https://jberon.github.io/cmt2e-evidence/#/people?disease=auditory%20neuropathy) | 2 | 2 | 1 | P440L 1, L254Ffs\*34 1 |
| [distal hereditary motor neuropathy](https://jberon.github.io/cmt2e-evidence/#/people?disease=distal%20hereditary%20motor%20neuropathy) | 2 | 2 | 1 | E396K 1, M193I 1 |
| [hereditary sensory and autonomic neuropathy](https://jberon.github.io/cmt2e-evidence/#/people?disease=hereditary%20sensory%20and%20autonomic%20neuropathy) | 1 | 1 | 1 | Q332del 1 |
| [infantile spasms](https://jberon.github.io/cmt2e-evidence/#/people?disease=infantile%20spasms) | 1 | 1 | 1 | A102S 1 |

### What each search finds

49 papers describe people with signs, and 68 more on people with an NEFL change could not be used. A search that gives more papers in all leaves more to read.

| Where | Search for | Papers it gives in all | Of the 49 papers here | Of the 167 people | Of the 68 papers not used |
|---|---|---:|---:|---:|---:|
| PubMed | [CMT2E](https://pubmed.ncbi.nlm.nih.gov/?term=%22CMT2E%22) | 57 | 4 | 44 | 14 |
| PubMed | [CMT2E or one of its three other names](https://pubmed.ncbi.nlm.nih.gov/?term=%22CMT2E%22%20OR%20%22CMT%202E%22%20OR%20%22CMT%20type%202E%22%20OR%20%22Charcot-Marie-Tooth%20type%202E%22%20OR%20%22Charcot-Marie-Tooth%20disease%20type%202E%22%20OR%20%22Charcot-Marie-Tooth%20disease%20axonal%20type%202E%22%20OR%20%22CMT1F%22%20OR%20%22CMT%201F%22%20OR%20%22CMT%20type%201F%22%20OR%20%22Charcot-Marie-Tooth%20type%201F%22%20OR%20%22Charcot-Marie-Tooth%20disease%20type%201F%22%20OR%20%22Charcot-Marie-Tooth%20disease%20demyelinating%20type%201F%22%20OR%20%22CMTDIG%22%20OR%20%22CMTDI-G%22%20OR%20%22CMT%20DIG%22%20OR%20%22DI-CMTG%22%20OR%20%22Charcot-Marie-Tooth%20disease%20dominant%20intermediate%20G%22%20OR%20%22dominant%20intermediate%20Charcot-Marie-Tooth%20disease%20type%20G%22%20OR%20%22CMT2B5%22%20OR%20%22CMT%202B5%22%20OR%20%22CMT%20type%202B5%22%20OR%20%22Charcot-Marie-Tooth%20type%202B5%22%20OR%20%22Charcot-Marie-Tooth%20disease%20type%202B5%22) | 78 | 7 | 50 | 16 |
| PubMed | [NEFL](https://pubmed.ncbi.nlm.nih.gov/?term=%22NEFL%22) | 443 | 29 | 137 | 39 |
| PubMed | [NEFL or Charcot-Marie-Tooth](https://pubmed.ncbi.nlm.nih.gov/?term=%22NEFL%22%20OR%20%22Charcot-Marie-Tooth%22) | 7,357 | 40 | 152 | 63 |
| PubMed | [NEFL, or its older names with Charcot-Marie-Tooth or neuropathy](https://pubmed.ncbi.nlm.nih.gov/?term=%22NEFL%22%20OR%20%28%28%22NF-L%22%20OR%20%22neurofilament%20light%22%29%20AND%20%28%22Charcot-Marie-Tooth%22%20OR%20%22neuropathy%22%20OR%20%22neuropathies%22%29%29) | 778 | 29 | 137 | 46 |
| Europe PMC | [CMT2E](https://europepmc.org/search?query=%28%22CMT2E%22%29%20AND%20%28SRC%3AMED%29) | 201 | 16 | 82 | 17 |
| Europe PMC | [CMT2E or one of its three other names](https://europepmc.org/search?query=%28%22CMT2E%22%20OR%20%22CMT%202E%22%20OR%20%22CMT%20type%202E%22%20OR%20%22Charcot-Marie-Tooth%20type%202E%22%20OR%20%22Charcot-Marie-Tooth%20disease%20type%202E%22%20OR%20%22Charcot-Marie-Tooth%20disease%20axonal%20type%202E%22%20OR%20%22CMT1F%22%20OR%20%22CMT%201F%22%20OR%20%22CMT%20type%201F%22%20OR%20%22Charcot-Marie-Tooth%20type%201F%22%20OR%20%22Charcot-Marie-Tooth%20disease%20type%201F%22%20OR%20%22Charcot-Marie-Tooth%20disease%20demyelinating%20type%201F%22%20OR%20%22CMTDIG%22%20OR%20%22CMTDI-G%22%20OR%20%22CMT%20DIG%22%20OR%20%22DI-CMTG%22%20OR%20%22Charcot-Marie-Tooth%20disease%20dominant%20intermediate%20G%22%20OR%20%22dominant%20intermediate%20Charcot-Marie-Tooth%20disease%20type%20G%22%20OR%20%22CMT2B5%22%20OR%20%22CMT%202B5%22%20OR%20%22CMT%20type%202B5%22%20OR%20%22Charcot-Marie-Tooth%20type%202B5%22%20OR%20%22Charcot-Marie-Tooth%20disease%20type%202B5%22%29%20AND%20%28SRC%3AMED%29) | 261 | 23 | 99 | 20 |
| Europe PMC | [NEFL with Charcot-Marie-Tooth or neuropathy](https://europepmc.org/search?query=%28%22NEFL%22%20AND%20%28%22Charcot-Marie-Tooth%22%20OR%20%22neuropathy%22%20OR%20%22neuropathies%22%29%29%20AND%20%28SRC%3AMED%29) | 1,126 | 41 | 159 | 48 |
| Europe PMC | [NEFL](https://europepmc.org/search?query=%28%22NEFL%22%29%20AND%20%28SRC%3AMED%29) | 5,981 | 42 | 160 | 48 |
| Europe PMC | [NEFL or its older names, with Charcot-Marie-Tooth or neuropathy](https://europepmc.org/search?query=%28%28%22NEFL%22%20OR%20%22NF-L%22%20OR%20%22neurofilament%20light%22%29%20AND%20%28%22Charcot-Marie-Tooth%22%20OR%20%22neuropathy%22%20OR%20%22neuropathies%22%29%29%20AND%20%28SRC%3AMED%29) | 3,415 | 41 | 159 | 49 |

### One change, many names

The changes with at least five people with signs.

| Change | People with signs | Names | Which, with the number of people |
|---|---:|---:|---|
| [T88P](https://jberon.github.io/cmt2e-evidence/#/change/T88P) c.262A>C | 23 | 2 | hereditary spastic paraplegia (19), polyneuropathy (4) |
| [E396K](https://jberon.github.io/cmt2e-evidence/#/change/E396K) c.1186G>A | 19 | 7 | CMT, dominant intermediate type G (8), CMT type 1F (3), CMT type 2E (3), peripheral neuropathy (2), hereditary peripheral neuropathy (1), distal hereditary motor neuropathy (1), CMT, no type given (1) |
| [N98S](https://jberon.github.io/cmt2e-evidence/#/change/N98S) c.293A>G | 18 | 6 | CMT, no type given (10), CMT type 1 (2), hereditary peripheral neuropathy (2), CMT type 2E (2), CMT, dominant intermediate type G (1), CMT type 1F (1) |
| [I384F](https://jberon.github.io/cmt2e-evidence/#/change/I384F) c.1150A>T | 12 | 1 | CMT, dominant intermediate type G (12) |
| [P440L](https://jberon.github.io/cmt2e-evidence/#/change/P440L) c.1319C>T | 9 | 4 | CMT type 2E (3), CMT type 2 (3), CMT type 1 (2), auditory neuropathy (1) |
| [L312P](https://jberon.github.io/cmt2e-evidence/#/change/L312P) c.935T>C | 7 | 2 | CMT, dominant intermediate type G (6), CMT, no type given (1) |
| [P8R](https://jberon.github.io/cmt2e-evidence/#/change/P8R) c.23C>G | 6 | 4 | CMT type 2 (2), CMT type 1 (2), CMT, no type given (1), CMT type 2E (1) |
| [Y18\*](https://jberon.github.io/cmt2e-evidence/#/change/Y18%2A) c.54C>G | 6 | 2 | CMT type 4 (5), CMT, no type given (1) |
| [Y265C](https://jberon.github.io/cmt2e-evidence/#/change/Y265C) c.794A>G | 6 | 2 | CMT type 2 (4), CMT type 2E (2) |
| [L268R](https://jberon.github.io/cmt2e-evidence/#/change/L268R) c.803T>G | 6 | 1 | CMT type 2 (6) |

### Where the numbers come from

- **Who counts.** Everyone with signs, each person once. Someone who is in two papers is found when either of them is. People without signs have no name for their disease.
- **PubMed** searches titles, abstracts and index words. **Europe PMC** also searches the full text of the papers that it holds. Here it was asked only for papers that are in PubMed too.
- **The exact words** of each search, and the papers that it finds, are in [`tools/maps/searches.csv`](../tools/maps/searches.csv). [`tools/try_searches.py`](../tools/try_searches.py) runs them again.

Written by `tools/answer_names.py` from the files in `data/`. Do not edit by hand. <!-- not on the web page -->
