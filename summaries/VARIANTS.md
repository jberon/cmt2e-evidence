# Every NEFL change on record

123 changes: 45 carried by people described one by one here, 53 more that a paper names or counts, and 25 that only ClinVar lists as disease-causing.
Each name opens the page for that change on the [web page](https://jberon.github.io/cmt2e-evidence/), with every person, paper and quote. <!-- not on the web page -->

AI read the papers, and the maker of this dataset has checked 60 facts so far. Open the paper before you rely on a value.

**On the genome:** open them all in the UCSC Genome Browser, on [GRCh38](https://genome.ucsc.edu/cgi-bin/hgTracks?db=hg38&position=chr8%3A24950900-24956800&hgct_customText=https%3A%2F%2Fjberon.github.io%2Fcmt2e-evidence%2Fgenome%2Fnefl-changes.hg38.bed) or [GRCh37](https://genome.ucsc.edu/cgi-bin/hgTracks?db=hg19&position=chr8%3A24808413-24814314&hgct_customText=https%3A%2F%2Fjberon.github.io%2Fcmt2e-evidence%2Fgenome%2Fnefl-changes.hg19.bed), or take them as [VCF and BED files](../docs/genome/README.md).

How many there are depends on what is counted. Of the 45, two are carried only beside another change. The other 43 are changes in the DNA, and they make 41 altered proteins, because P8R and Y18\* can each come from two changes in the DNA.

![Every published person here, by gene change and the age when it began](figures/people-by-change.svg)

## Changes carried by people here

**The number of people here does not show how common a change is.** Only papers that allow reuse could be read in full. The columns "In papers not used" and "In the 2017 review" show how much more there is. That review (Horga and colleagues, [PMC5580821](https://pmc.ncbi.nlm.nih.gov/articles/PMC5580821/)) counted 320 people published up to July 2016. Only 51 of the people here are among them.

| Change | Part of the protein | People here | Families | Carriers without signs | In papers not used | In the 2017 review | ClinVar | In gnomAD | Laboratory studies |
|---|---|---:|---:|---:|---:|---|---|---|---|
| [T88P](https://jberon.github.io/cmt2e-evidence/#/change/T88P) c.262A>C | head | 23 † | 14 | 0 | 0 | — | [Conflicting, 1 star](https://www.ncbi.nlm.nih.gov/clinvar/variation/1412326/) | not seen | none found |
| [E396K](https://jberon.github.io/cmt2e-evidence/#/change/E396K) c.1186G>A | rod | 19 | 14 | 0 | 9 | 66 in 13 families | [Pathogenic, 2 stars](https://www.ncbi.nlm.nih.gov/clinvar/variation/66671/) | not seen | 6 mouse studies, 2 in patient cells, 1 in patient tissue, 2 in cells or on protein |
| [N98S](https://jberon.github.io/cmt2e-evidence/#/change/N98S) c.293A>G | rod | 18 † | 17 | 0 | 9 | 12 in 10 families | [Pathogenic or likely pathogenic, 2 stars](https://www.ncbi.nlm.nih.gov/clinvar/variation/41236/) | not seen | 5 mouse studies, 5 in patient cells, 4 in cells or on protein |
| [I384F](https://jberon.github.io/cmt2e-evidence/#/change/I384F) c.1150A>T | rod | 12 | 2 | 0 | 1 | 22 in 1 family | [Pathogenic or likely pathogenic, 2 stars](https://www.ncbi.nlm.nih.gov/clinvar/variation/2735143/) | not seen | 1 in cells or on protein |
| [P440L](https://jberon.github.io/cmt2e-evidence/#/change/P440L) c.1319C>T | tail | 10 † | 6 | 0 | 3 | 4 in 2 families | [Conflicting, 1 star](https://www.ncbi.nlm.nih.gov/clinvar/variation/155738/) | about 1 in 200,000 (seen 8 times) | 3 in cells or on protein |
| [P8R](https://jberon.github.io/cmt2e-evidence/#/change/P8R) c.23C>G | head | 7 † | 7 | 0 | 3 | 30 in 7 families | [Pathogenic or likely pathogenic, 2 stars](https://www.ncbi.nlm.nih.gov/clinvar/variation/66688/) | not seen | 1 mouse study, 9 in cells or on protein |
| [L312P](https://jberon.github.io/cmt2e-evidence/#/change/L312P) c.935T>C | rod | 7 † | 3 | 0 | 0 | — | [Uncertain significance, 2 stars](https://www.ncbi.nlm.nih.gov/clinvar/variation/2119922/) | not seen | none found |
| [E210\*](https://jberon.github.io/cmt2e-evidence/#/change/E210%2A) c.628G>T | rod | 6 | 1 | 2 | 0 | 4 in 1 family | [Pathogenic, 0 stars](https://www.ncbi.nlm.nih.gov/clinvar/variation/29803/) | about 1 in 1,600,000 (seen 1 time) | 1 in cells or on protein |
| [Y265C](https://jberon.github.io/cmt2e-evidence/#/change/Y265C) c.794A>G | rod | 6 | 2 | 0 | 0 | 7 in 1 family | [Likely pathogenic, 2 stars](https://www.ncbi.nlm.nih.gov/clinvar/variation/155740/) | not seen | none found |
| [L268R](https://jberon.github.io/cmt2e-evidence/#/change/L268R) c.803T>G | rod | 6 | 3 | 0 | 0 | 8 in 1 family | [Likely pathogenic, 1 star](https://www.ncbi.nlm.nih.gov/clinvar/variation/155741/) | not seen | 1 in cells or on protein |
| [Y18\*](https://jberon.github.io/cmt2e-evidence/#/change/Y18%2A) (DNA change not certain) | head | 4 | 1 | 0 | 0 | — | cannot be looked up | — | none found |
| [P22R](https://jberon.github.io/cmt2e-evidence/#/change/P22R) c.65C>G | head | 4 | 1 | 0 | 1 | 5 in 1 family | [listed without a class, 0 stars](https://www.ncbi.nlm.nih.gov/clinvar/variation/41239/) | not seen | 3 in cells or on protein |
| [R367\*](https://jberon.github.io/cmt2e-evidence/#/change/R367%2A) c.1099C>T | rod | 4 | 1 | 2 | 0 | — | [Pathogenic or likely pathogenic, 2 stars](https://www.ncbi.nlm.nih.gov/clinvar/variation/1074146/) | about 1 in 77,000 (seen 21 times) | 2 in patient cells |
| [R421\*](https://jberon.github.io/cmt2e-evidence/#/change/R421%2A) c.1261C>T | tail | 4 | 1 | 0 | 2 | named, not counted | [Pathogenic, 2 stars](https://www.ncbi.nlm.nih.gov/clinvar/variation/192322/) | about 1 in 810,000 (seen 2 times) | 1 in patient tissue |
| [L94F](https://jberon.github.io/cmt2e-evidence/#/change/L94F) c.280C>T | rod | 3 † | 3 | 0 | 1 | — | [Uncertain significance, 1 star](https://www.ncbi.nlm.nih.gov/clinvar/variation/695005/) | not seen | none found |
| [L97I](https://jberon.github.io/cmt2e-evidence/#/change/L97I) c.289C>A | rod | 3 | 2 | 0 | 0 | — | [Uncertain significance, 2 stars](https://www.ncbi.nlm.nih.gov/clinvar/variation/575068/) | not seen | 1 in patient cells |
| [D99A](https://jberon.github.io/cmt2e-evidence/#/change/D99A) c.296A>C | rod | 3 | 1 | 0 | 0 | — | not in ClinVar | not seen | none found |
| [P8S](https://jberon.github.io/cmt2e-evidence/#/change/P8S) c.22C>T | head | 2 | 1 | 0 | 1 | — | [Uncertain significance, 2 stars](https://www.ncbi.nlm.nih.gov/clinvar/variation/576990/) | not seen | none found |
| [P8Q](https://jberon.github.io/cmt2e-evidence/#/change/P8Q) c.23C>A | head | 2 | 1 | 0 | 0 | 1 in 1 family | [Pathogenic, 1 star](https://www.ncbi.nlm.nih.gov/clinvar/variation/66687/) | not seen | 3 in cells or on protein |
| [Y18\*](https://jberon.github.io/cmt2e-evidence/#/change/Y18%2A) c.54C>A | head | 2 † | 2 | 0 | 0 | — | [Likely pathogenic, 1 star](https://www.ncbi.nlm.nih.gov/clinvar/variation/1048599/) | not seen | none found |
| [P22T](https://jberon.github.io/cmt2e-evidence/#/change/P22T) c.64C>A | head | 2 | 2 | 0 | 1 | 5 in 2 families | [listed without a class, 0 stars](https://www.ncbi.nlm.nih.gov/clinvar/variation/41238/) | not seen | 4 in cells or on protein |
| [R23G](https://jberon.github.io/cmt2e-evidence/#/change/R23G) c.67C>G | head | 2 | 1 | 1 | 0 | — | [Uncertain significance, 2 stars](https://www.ncbi.nlm.nih.gov/clinvar/variation/569562/) | about 1 in 180,000 (seen 9 times) | none found |
| [E90G](https://jberon.github.io/cmt2e-evidence/#/change/E90G) c.269A>G | head | 2 | 1 | 0 | 1 | — | [Uncertain significance, 1 star](https://www.ncbi.nlm.nih.gov/clinvar/variation/841453/) | not seen | none found |
| [F104V](https://jberon.github.io/cmt2e-evidence/#/change/F104V) c.310T>G | rod | 2 | 2 | 0 | 0 | — | not in ClinVar | not seen | 1 in patient tissue |
| [L333P](https://jberon.github.io/cmt2e-evidence/#/change/L333P) c.998T>C | rod | 2 | 2 | 0 | 1 | 1 in 1 family | [Uncertain significance, 1 star](https://www.ncbi.nlm.nih.gov/clinvar/variation/66701/) | not seen | none found |
| [D343del](https://jberon.github.io/cmt2e-evidence/#/change/D343del) c.1027_1029del | rod | 2 | 1 | 0 | 0 | — | [Uncertain significance, 1 star](https://www.ncbi.nlm.nih.gov/clinvar/variation/930434/) | not seen | none found |
| [P8R](https://jberon.github.io/cmt2e-evidence/#/change/P8R) c.22_23delinsAG | head | 1 | 1 | 0 | 0 | counted with c.23C>G | [Pathogenic, 0 stars](https://www.ncbi.nlm.nih.gov/clinvar/variation/14030/) | not seen | 1 in patient cells |
| [P8L](https://jberon.github.io/cmt2e-evidence/#/change/P8L) c.23C>T | head | 1 | 1 | 0 | 2 | 2 in 2 families | [Pathogenic or likely pathogenic, 2 stars](https://www.ncbi.nlm.nih.gov/clinvar/variation/66689/) | not seen | 4 in cells or on protein |
| [P22S](https://jberon.github.io/cmt2e-evidence/#/change/P22S) c.64C>T | head | 1 | 1 | 0 | 4 | 72 in 7 families | [Pathogenic or likely pathogenic, 2 stars](https://www.ncbi.nlm.nih.gov/clinvar/variation/14029/) | not seen | 2 mouse studies, 6 in cells or on protein |
| [R100P](https://jberon.github.io/cmt2e-evidence/#/change/R100P) c.299G>C | rod | 1 | 1 | 0 | 0 | — | [Uncertain significance, 2 stars](https://www.ncbi.nlm.nih.gov/clinvar/variation/1798618/) | not seen | none found |
| [A102S](https://jberon.github.io/cmt2e-evidence/#/change/A102S) c.304G>T | rod | 1 | 1 | 0 | 1 | — | [Uncertain significance, 2 stars](https://www.ncbi.nlm.nih.gov/clinvar/variation/916810/) | about 1 in 180,000 (seen 9 times) | 1 in patient cells |
| [M193I](https://jberon.github.io/cmt2e-evidence/#/change/M193I) c.579G>A | rod | 1 | 1 | 0 | 0 | — | [Uncertain significance, 2 stars](https://www.ncbi.nlm.nih.gov/clinvar/variation/412299/) | about 1 in 6,900 (seen 231 times) | none found |
| [L254Ffs\*34](https://jberon.github.io/cmt2e-evidence/#/change/L254Ffs%2A34) c.760del | rod | 1 | 1 | 0 | 0 | — | [Pathogenic, 1 star](https://www.ncbi.nlm.nih.gov/clinvar/variation/2683878/) | not seen | none found |
| [E266\*](https://jberon.github.io/cmt2e-evidence/#/change/E266%2A) c.796G>T | rod | 1 | 1 | 0 | 0 | — | [Likely pathogenic, 1 star](https://www.ncbi.nlm.nih.gov/clinvar/variation/4881414/) | about 1 in 1,600,000 (seen 1 time) | none found |
| [L268P](https://jberon.github.io/cmt2e-evidence/#/change/L268P) c.803T>C | rod | 1 | 1 | 0 | 1 | 17 in 2 families | [Pathogenic, 1 star](https://www.ncbi.nlm.nih.gov/clinvar/variation/66698/) | not seen | 2 in cells or on protein |
| [W279\*](https://jberon.github.io/cmt2e-evidence/#/change/W279%2A) c.837G>A | rod | 1 | 1 | 0 | 0 | — | [Likely pathogenic, 1 star](https://www.ncbi.nlm.nih.gov/clinvar/variation/689368/) | not seen | none found |
| [L311P](https://jberon.github.io/cmt2e-evidence/#/change/L311P) c.932T>C | rod | 1 | 1 | 0 | 0 | 3 in 1 family | [Uncertain significance, 1 star](https://www.ncbi.nlm.nih.gov/clinvar/variation/2735144/) | not seen | none found |
| [Q332P](https://jberon.github.io/cmt2e-evidence/#/change/Q332P) c.995A>C | rod | 1 | 1 | 0 | 1 | 22 in 3 families | [Pathogenic, 1 star](https://www.ncbi.nlm.nih.gov/clinvar/variation/14028/) | not seen | 8 in cells or on protein |
| [Q332del](https://jberon.github.io/cmt2e-evidence/#/change/Q332del) c.995_997del | rod | 1 | 1 | 0 | 0 | — | not in ClinVar | not seen | none found |
| [L336P](https://jberon.github.io/cmt2e-evidence/#/change/L336P) c.1007T>C | rod | 1 | 1 | 0 | 0 | 1 in 1 family | [Uncertain significance, 1 star](https://www.ncbi.nlm.nih.gov/clinvar/variation/155737/) | not seen | none found |
| [S438C](https://jberon.github.io/cmt2e-evidence/#/change/S438C) c.1313C>G | tail | 1 | 1 | 0 | 0 | — | [Uncertain significance, 1 star](https://www.ncbi.nlm.nih.gov/clinvar/variation/3896936/) | not seen | none found |
| [Y443N](https://jberon.github.io/cmt2e-evidence/#/change/Y443N) c.1327T>A | tail | 1 | 1 | 0 | 0 | — | [Uncertain significance, 1 star](https://www.ncbi.nlm.nih.gov/clinvar/variation/1375115/) | about 1 in 47,000 (seen 34 times) | 1 in cells or on protein |
| [K467N](https://jberon.github.io/cmt2e-evidence/#/change/K467N) c.1401G>C | tail | 1 | 1 | 0 | 0 | — | not in ClinVar | about 1 in 1,600,000 (seen 1 time) | 1 in cells or on protein |
| [R206S](https://jberon.github.io/cmt2e-evidence/#/change/R206S) c.616C>A | rod | 0 +2 beside another change | 0 | 0 | 0 | — | [Uncertain significance, 1 star](https://www.ncbi.nlm.nih.gov/clinvar/variation/3602759/) | not seen | none found |
| [G532D](https://jberon.github.io/cmt2e-evidence/#/change/G532D) c.1595G>A | tail | 0 +1 beside another change | 0 | 0 | 0 | — | [Uncertain significance, 2 stars](https://www.ncbi.nlm.nih.gov/clinvar/variation/1430698/) | about 1 in 64,000 (seen 25 times) | none found |

† One or more may be the same person as someone else here. [`data/duplicates.csv`](../data/duplicates.csv) says who and why.
Ten of the people here are known only from a drawing of their family, with nothing about how ill they are: L268R (3), Y265C (3), L312P (2), P440L (2).
1 person is not in this table, because the paper does not name the change.

## Changes that a paper names or counts, with nobody described here

| Change | Part of the protein | Papers not used that report people | Papers that only name or count it | People they count | In the 2017 review | ClinVar | In gnomAD | Laboratory studies |
|---|---|---:|---:|---|---|---|---|---|
| [Y6\*](https://jberon.github.io/cmt2e-evidence/#/change/Y6%2A) c.18C>G | head | 0 | 1 | — | — | [Pathogenic or likely pathogenic, 2 stars](https://www.ncbi.nlm.nih.gov/clinvar/variation/1333320/) | about 1 in 800,000 (seen 2 times) | none found |
| [P8T](https://jberon.github.io/cmt2e-evidence/#/change/P8T) c.22C>A | head | 0 | 1 | — | — | [Conflicting, 1 star](https://www.ncbi.nlm.nih.gov/clinvar/variation/287020/) | not seen | none found |
| [T21Afs\*83](https://jberon.github.io/cmt2e-evidence/#/change/T21Afs%2A83) c.48_60dup | head | 1 | 0 | — | 1 in 1 family | [Conflicting, 0 stars](https://www.ncbi.nlm.nih.gov/clinvar/variation/66694/) | not seen | 1 in cells or on protein |
| [P22H](https://jberon.github.io/cmt2e-evidence/#/change/P22H) c.65C>A | head | 0 | 1 | 13 ([Zinchenko 2020](https://pmc.ncbi.nlm.nih.gov/articles/PMC6981994/)) | — | [Conflicting, 1 star](https://www.ncbi.nlm.nih.gov/clinvar/variation/219429/) | not seen | none found |
| [P22L](https://jberon.github.io/cmt2e-evidence/#/change/P22L) c.65C>T | head | 1 | 1 | — | — | [Conflicting, 1 star](https://www.ncbi.nlm.nih.gov/clinvar/variation/1275783/) | not seen | none found |
| [P22_R23delinsL](https://jberon.github.io/cmt2e-evidence/#/change/P22_R23delinsL) c.65_68delinsT | head | 0 | 1 | — | — | not in ClinVar | not seen | none found |
| [L73V](https://jberon.github.io/cmt2e-evidence/#/change/L73V) c.217C>G | head | 0 | 1 | — | — | [Uncertain significance, 2 stars](https://www.ncbi.nlm.nih.gov/clinvar/variation/533515/) | about 1 in 67,000 (seen 24 times) | none found |
| [V76A](https://jberon.github.io/cmt2e-evidence/#/change/V76A) c.227T>C | head | 0 | 1 | — | — | [Conflicting, 1 star](https://www.ncbi.nlm.nih.gov/clinvar/variation/66686/) | about 1 in 3,800 (seen 420 times) | none found |
| [E90K](https://jberon.github.io/cmt2e-evidence/#/change/E90K) c.268G>A | head | 2 | 0 | — | 2 in 2 families | [Pathogenic, 2 stars](https://www.ncbi.nlm.nih.gov/clinvar/variation/66690/) | not seen | 2 in cells or on protein |
| [L94P](https://jberon.github.io/cmt2e-evidence/#/change/L94P) c.281T>C | rod | 1 | 0 | — | 10 in 1 family | [Likely pathogenic, 1 star](https://www.ncbi.nlm.nih.gov/clinvar/variation/14033/) | not seen | none found |
| [L97F](https://jberon.github.io/cmt2e-evidence/#/change/L97F) c.289C>T | rod | 0 | 1 | — | — | [Uncertain significance, 1 star](https://www.ncbi.nlm.nih.gov/clinvar/variation/155739/) | not seen | none found |
| [N98Y](https://jberon.github.io/cmt2e-evidence/#/change/N98Y) c.292A>T | rod | 1 | 1 | 1 ([Hsu 2019](https://pmc.ncbi.nlm.nih.gov/articles/PMC6562034/)) | — | not in ClinVar | not seen | none found |
| [N98T](https://jberon.github.io/cmt2e-evidence/#/change/N98T) c.293A>C | rod | 0 | 0 | — | 1 in 1 family | not in ClinVar | not seen | none found |
| [R100C](https://jberon.github.io/cmt2e-evidence/#/change/R100C) c.298C>T | rod | 0 | 1 | 1 ([Wang 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC9674258/)) | — | [Uncertain significance, 1 star](https://www.ncbi.nlm.nih.gov/clinvar/variation/975945/) | about 1 in 1,600,000 (seen 1 time) | none found |
| [Q113P](https://jberon.github.io/cmt2e-evidence/#/change/Q113P) c.338_339delinsCC | rod | 1 | 1 | — | — | [Conflicting, 1 star](https://www.ncbi.nlm.nih.gov/clinvar/variation/464926/) | about 1 in 7,000 (seen 230 times) | none found |
| [E140K](https://jberon.github.io/cmt2e-evidence/#/change/E140K) c.418G>A | rod | 0 | 1 | — | — | [Uncertain significance, 2 stars](https://www.ncbi.nlm.nih.gov/clinvar/variation/568307/) | about 1 in 110,000 (seen 15 times) | none found |
| [E140\*](https://jberon.github.io/cmt2e-evidence/#/change/E140%2A) c.418G>T | rod | 1 | 0 | — | 2 in 1 family | [Pathogenic, 0 stars](https://www.ncbi.nlm.nih.gov/clinvar/variation/14034/) | not seen | none found |
| [A149V](https://jberon.github.io/cmt2e-evidence/#/change/A149V) c.446C>T | rod | 1 | 0 | — | 1 in 1 family | [Uncertain significance, 1 star](https://www.ncbi.nlm.nih.gov/clinvar/variation/41237/) | about 1 in 800,000 (seen 2 times) | 4 in cells or on protein |
| [E163\*](https://jberon.github.io/cmt2e-evidence/#/change/E163%2A) c.487G>T | rod | 1 | 0 | — | — | [Pathogenic, 1 star](https://www.ncbi.nlm.nih.gov/clinvar/variation/369981/) | about 1 in 1,600,000 (seen 1 time) | none found |
| [T170I](https://jberon.github.io/cmt2e-evidence/#/change/T170I) c.509C>T | rod | 0 | 1 | — | — | [Uncertain significance, 2 stars](https://www.ncbi.nlm.nih.gov/clinvar/variation/843192/) | about 1 in 160,000 (seen 10 times) | none found |
| [S184R](https://jberon.github.io/cmt2e-evidence/#/change/S184R) c.552C>A | rod | 0 | 1 | — | — | not in ClinVar | not seen | none found |
| [E186\*](https://jberon.github.io/cmt2e-evidence/#/change/E186%2A) c.556G>T | rod | 0 | 2 | — | named, not counted | [Pathogenic or likely pathogenic, 2 stars](https://www.ncbi.nlm.nih.gov/clinvar/variation/3720807/) | not seen | none found |
| [E194G](https://jberon.github.io/cmt2e-evidence/#/change/E194G) c.581A>G | rod | 0 | 1 | 1 ([Pomarino 2026a](https://pmc.ncbi.nlm.nih.gov/articles/PMC13276335/)) | — | [Uncertain significance, 2 stars](https://www.ncbi.nlm.nih.gov/clinvar/variation/2229617/) | about 1 in 84,000 (seen 19 times) | none found |
| [E194D](https://jberon.github.io/cmt2e-evidence/#/change/E194D) c.582A>C | rod | 0 | 1 | — | — | [Benign or likely benign, 2 stars](https://www.ncbi.nlm.nih.gov/clinvar/variation/464927/) | about 1 in 1,900 (seen 849 times) | none found |
| [A195V](https://jberon.github.io/cmt2e-evidence/#/change/A195V) c.584C>T | rod | 0 | 1 | 1 ([Gonzaga-Jauregui 2015](https://pmc.ncbi.nlm.nih.gov/articles/PMC4545408/)) | — | [Benign or likely benign, 2 stars](https://www.ncbi.nlm.nih.gov/clinvar/variation/386660/) | about 1 in 2,100 (seen 770 times) | none found |
| [I213M](https://jberon.github.io/cmt2e-evidence/#/change/I213M) c.639C>G | rod | 1 | 1 | — | — | [Conflicting, 1 star](https://www.ncbi.nlm.nih.gov/clinvar/variation/66695/) | about 1 in 1,300 (seen 1,263 times) | 1 in cells or on protein |
| [K259Rfs\*29](https://jberon.github.io/cmt2e-evidence/#/change/K259Rfs%2A29) c.776del | rod | 0 | 1 | — | — | not in ClinVar | not seen | none found |
| [Y265D](https://jberon.github.io/cmt2e-evidence/#/change/Y265D) c.793T>G | rod | 0 | 1 | — | — | [Conflicting, 1 star](https://www.ncbi.nlm.nih.gov/clinvar/variation/447763/) | not seen | none found |
| [N272K](https://jberon.github.io/cmt2e-evidence/#/change/N272K) c.816C>G | rod | 1 | 0 | — | — | not in ClinVar | not seen | 1 in cells or on protein |
| [V286L](https://jberon.github.io/cmt2e-evidence/#/change/V286L) c.856G>T | rod | 0 | 1 | — | — | [Uncertain significance, 1 star](https://www.ncbi.nlm.nih.gov/clinvar/variation/1058500/) | about 1 in 150,000 (seen 11 times) | none found |
| [V298A](https://jberon.github.io/cmt2e-evidence/#/change/V298A) c.893T>C | rod | 0 | 1 | — | — | not in ClinVar | not seen | none found |
| [T316P](https://jberon.github.io/cmt2e-evidence/#/change/T316P) c.946A>C | rod | 0 | 1 | — | — | not in ClinVar | not seen | none found |
| [C322_N326del](https://jberon.github.io/cmt2e-evidence/#/change/C322_N326del) c.963_977del | rod | 1 | 0 | — | 11 in 1 family | [listed without a class, 0 stars](https://www.ncbi.nlm.nih.gov/clinvar/variation/66699/) | not seen | none found |
| [L329P](https://jberon.github.io/cmt2e-evidence/#/change/L329P) c.986T>C | rod | 0 | 1 | 2 ([Winter 2021](https://pmc.ncbi.nlm.nih.gov/articles/PMC8804010/)) | — | [Conflicting, 1 star](https://www.ncbi.nlm.nih.gov/clinvar/variation/234913/) | not seen | none found |
| [E330\*](https://jberon.github.io/cmt2e-evidence/#/change/E330%2A) c.988G>T | rod | 1 | 0 | — | — | not in ClinVar | not seen | none found |
| [Q334P](https://jberon.github.io/cmt2e-evidence/#/change/Q334P) c.1001A>C | rod | 0 | 1 | — | named, not counted | [listed without a class, 0 stars](https://www.ncbi.nlm.nih.gov/clinvar/variation/41235/) | not seen | none found |
| [L336V](https://jberon.github.io/cmt2e-evidence/#/change/L336V) c.1006C>G | rod | 0 | 1 | — | — | [Likely benign, 2 stars](https://www.ncbi.nlm.nih.gov/clinvar/variation/417206/) | about 1 in 15,000 (seen 106 times) | none found |
| [E385Q](https://jberon.github.io/cmt2e-evidence/#/change/E385Q) c.1153G>C | rod | 0 | 1 | — | — | [Uncertain significance, 2 stars](https://www.ncbi.nlm.nih.gov/clinvar/variation/1718346/) | not seen | none found |
| [I386S](https://jberon.github.io/cmt2e-evidence/#/change/I386S) c.1157T>G | rod | 0 | 1 | — | — | [Uncertain significance, 1 star](https://www.ncbi.nlm.nih.gov/clinvar/variation/1498735/) | not seen | none found |
| [Y389C](https://jberon.github.io/cmt2e-evidence/#/change/Y389C) c.1166A>G | rod | 1 | 0 | — | 9 in 1 family | [Conflicting, 1 star](https://www.ncbi.nlm.nih.gov/clinvar/variation/2136651/) | not seen | none found |
| [L392H](https://jberon.github.io/cmt2e-evidence/#/change/L392H) c.1175T>A | rod | 0 | 1 | — | — | [Conflicting, 1 star](https://www.ncbi.nlm.nih.gov/clinvar/variation/533509/) | about 1 in 1,600,000 (seen 1 time) | none found |
| [R399\*](https://jberon.github.io/cmt2e-evidence/#/change/R399%2A) c.1195C>T | tail | 0 | 1 | — | — | [Pathogenic or likely pathogenic, 2 stars](https://www.ncbi.nlm.nih.gov/clinvar/variation/444742/) | about 1 in 400,000 (seen 4 times) | none found |
| [G426S](https://jberon.github.io/cmt2e-evidence/#/change/G426S) c.1276G>A | tail | 1 | 1 | — | — | [Uncertain significance, 2 stars](https://www.ncbi.nlm.nih.gov/clinvar/variation/916807/) | about 1 in 39,000 (seen 41 times) | none found |
| [F439I](https://jberon.github.io/cmt2e-evidence/#/change/F439I) c.1315T>A | tail | 1 | 0 | — | 1 in 1 family | [Conflicting, 1 star](https://www.ncbi.nlm.nih.gov/clinvar/variation/908821/) | about 1 in 27,000 (seen 60 times) | 1 in cells or on protein |
| [Q448R](https://jberon.github.io/cmt2e-evidence/#/change/Q448R) c.1343A>G | tail | 0 | 1 | — | — | [Uncertain significance, 1 star](https://www.ncbi.nlm.nih.gov/clinvar/variation/1403650/) | about 1 in 1,600,000 (seen 1 time) | none found |
| [D468N](https://jberon.github.io/cmt2e-evidence/#/change/D468N) c.1402G>A | tail | 0 | 1 | — | — | [Benign or likely benign, 2 stars](https://www.ncbi.nlm.nih.gov/clinvar/variation/66676/) | about 1 in 710 (seen 2,261 times) | none found |
| [P470S](https://jberon.github.io/cmt2e-evidence/#/change/P470S) c.1408C>T | tail | 0 | 1 | — | — | [Conflicting, 1 star](https://www.ncbi.nlm.nih.gov/clinvar/variation/911788/) | about 1 in 17,000 (seen 95 times) | none found |
| [E488K](https://jberon.github.io/cmt2e-evidence/#/change/E488K) c.1462G>A | tail | 1 | 0 | — | — | [Uncertain significance, 2 stars](https://www.ncbi.nlm.nih.gov/clinvar/variation/533511/) | about 1 in 180,000 (seen 9 times) | none found |
| [A498T](https://jberon.github.io/cmt2e-evidence/#/change/A498T) c.1492G>A | tail | 1 | 1 | — | — | [Uncertain significance, 1 star](https://www.ncbi.nlm.nih.gov/clinvar/variation/66678/) | about 1 in 10,000 (seen 155 times) | none found |
| [E526K](https://jberon.github.io/cmt2e-evidence/#/change/E526K) c.1576G>A | tail | 0 | 1 | 1 ([McCreary 2019](https://pmc.ncbi.nlm.nih.gov/articles/PMC6824223/)) | — | [Uncertain significance, 2 stars](https://www.ncbi.nlm.nih.gov/clinvar/variation/2721350/) | about 1 in 230,000 (seen 7 times) | none found |
| [E527del](https://jberon.github.io/cmt2e-evidence/#/change/E527del) c.1573GAG[2] | tail | 1 | 1 | — | — | [Benign or likely benign, 2 stars](https://www.ncbi.nlm.nih.gov/clinvar/variation/66681/) | about 1 in 910 (seen 1,780 times) | none found |
| [K529E](https://jberon.github.io/cmt2e-evidence/#/change/K529E) c.1585A>G | tail | 0 | 1 | 1 ([Laššuthová 2016](https://pmc.ncbi.nlm.nih.gov/articles/PMC4994270/)) | — | [Conflicting, 1 star](https://www.ncbi.nlm.nih.gov/clinvar/variation/624316/) | about 1 in 67,000 (seen 24 times) | none found |
| [Q537R](https://jberon.github.io/cmt2e-evidence/#/change/Q537R) c.1610A>G | tail | 1 | 4 | 1 ([Gonzaga-Jauregui 2015](https://pmc.ncbi.nlm.nih.gov/articles/PMC4545408/)); 1 ([Lederbogen 2026](https://pmc.ncbi.nlm.nih.gov/articles/PMC13562348/)) | — | [Conflicting, 1 star](https://www.ncbi.nlm.nih.gov/clinvar/variation/220209/) | about 1 in 1,200 (seen 1,333 times) | none found |

## Disease-causing in ClinVar, and in no paper found

A laboratory sent each of these to ClinVar as disease-causing or likely so. No published person was found for any of them.

| Change | Part of the protein | Effect | ClinVar | In gnomAD |
|---|---|---|---|---|
| [S11\*](https://jberon.github.io/cmt2e-evidence/#/change/S11%2A) c.32C>A | head | nonsense | [Pathogenic, 1 star](https://www.ncbi.nlm.nih.gov/clinvar/variation/852797/) | not seen |
| [Y18\*](https://jberon.github.io/cmt2e-evidence/#/change/Y18%2A) c.54C>G | head | nonsense | [Pathogenic, 2 stars](https://www.ncbi.nlm.nih.gov/clinvar/variation/1685969/) | about 1 in 1,600,000 (seen 1 time) |
| [Y57\*](https://jberon.github.io/cmt2e-evidence/#/change/Y57%2A) c.171C>G | head | nonsense | [Pathogenic, 1 star](https://www.ncbi.nlm.nih.gov/clinvar/variation/3639517/) | not seen |
| [Q75\*](https://jberon.github.io/cmt2e-evidence/#/change/Q75%2A) c.223C>T | head | nonsense | [Pathogenic, 1 star](https://www.ncbi.nlm.nih.gov/clinvar/variation/3730542/) | about 1 in 1,600,000 (seen 1 time) |
| [E90A](https://jberon.github.io/cmt2e-evidence/#/change/E90A) c.269A>C | head | missense | [Likely pathogenic, 1 star](https://www.ncbi.nlm.nih.gov/clinvar/variation/4899768/) | not seen |
| [N98H](https://jberon.github.io/cmt2e-evidence/#/change/N98H) c.292A>C | rod | missense | [Likely pathogenic, 2 stars](https://www.ncbi.nlm.nih.gov/clinvar/variation/2579045/) | not seen |
| [Y139\*](https://jberon.github.io/cmt2e-evidence/#/change/Y139%2A) c.417C>A | rod | nonsense | [Pathogenic, 1 star](https://www.ncbi.nlm.nih.gov/clinvar/variation/3708693/) | about 1 in 800,000 (seen 2 times) |
| [Y139\*](https://jberon.github.io/cmt2e-evidence/#/change/Y139%2A) c.417C>G | rod | nonsense | [Pathogenic, 2 stars](https://www.ncbi.nlm.nih.gov/clinvar/variation/1215368/) | about 1 in 800,000 (seen 2 times) |
| [T170fs](https://jberon.github.io/cmt2e-evidence/#/change/T170fs) c.506dup | rod | frameshift | [Pathogenic, 2 stars](https://www.ncbi.nlm.nih.gov/clinvar/variation/1685968/) | not seen |
| [E181\*](https://jberon.github.io/cmt2e-evidence/#/change/E181%2A) c.541G>T | rod | nonsense | [Likely pathogenic, 1 star](https://www.ncbi.nlm.nih.gov/clinvar/variation/916803/) | about 1 in 1,600,000 (seen 1 time) |
| [Y240\*](https://jberon.github.io/cmt2e-evidence/#/change/Y240%2A) c.720C>G | rod | nonsense | [Pathogenic, 1 star](https://www.ncbi.nlm.nih.gov/clinvar/variation/3647897/) | not seen |
| [Y265N](https://jberon.github.io/cmt2e-evidence/#/change/Y265N) c.793T>A | rod | missense | [Likely pathogenic, 1 star](https://www.ncbi.nlm.nih.gov/clinvar/variation/2067835/) | not seen |
| [Y265\*](https://jberon.github.io/cmt2e-evidence/#/change/Y265%2A) c.795C>G | rod | nonsense | [Pathogenic, 1 star](https://www.ncbi.nlm.nih.gov/clinvar/variation/1437655/) | about 1 in 1,600,000 (seen 1 time) |
| [K267fs](https://jberon.github.io/cmt2e-evidence/#/change/K267fs) c.799_803del | rod | frameshift | [Pathogenic, 1 star](https://www.ncbi.nlm.nih.gov/clinvar/variation/1928219/) | about 1 in 1,600,000 (seen 1 time) |
| [E278fs](https://jberon.github.io/cmt2e-evidence/#/change/E278fs) c.832del | rod | frameshift | [Pathogenic, 1 star](https://www.ncbi.nlm.nih.gov/clinvar/variation/1973539/) | not seen |
| [W279\*](https://jberon.github.io/cmt2e-evidence/#/change/W279%2A) c.836G>A | rod | nonsense | [Pathogenic, 1 star](https://www.ncbi.nlm.nih.gov/clinvar/variation/3368912/) | not seen |
| [E289fs](https://jberon.github.io/cmt2e-evidence/#/change/E289fs) c.865_871del | rod | frameshift | [Pathogenic, 1 star](https://www.ncbi.nlm.nih.gov/clinvar/variation/3022773/) | not seen |
| [Q332fs](https://jberon.github.io/cmt2e-evidence/#/change/Q332fs) c.993_994insT | rod | frameshift | [Likely pathogenic, 1 star](https://www.ncbi.nlm.nih.gov/clinvar/variation/916805/) | not seen |
| [Q334fs](https://jberon.github.io/cmt2e-evidence/#/change/Q334fs) c.999_1004delinsTGTCG | rod | frameshift | [Likely pathogenic, 1 star](https://www.ncbi.nlm.nih.gov/clinvar/variation/916804/) | not seen |
| [M347fs](https://jberon.github.io/cmt2e-evidence/#/change/M347fs) c.1039_1040del | rod | frameshift | [Pathogenic, 1 star](https://www.ncbi.nlm.nih.gov/clinvar/variation/916802/) | not seen |
| [c.1044+2T>G](https://jberon.github.io/cmt2e-evidence/#/change/c.1044%2B2T%3EG) | rod | splice site | [Likely pathogenic, 1 star](https://www.ncbi.nlm.nih.gov/clinvar/variation/2188761/) | about 1 in 17,000 (seen 85 times, but gnomAD marks the place as hard to read) |
| [Q373\*](https://jberon.github.io/cmt2e-evidence/#/change/Q373%2A) c.1117C>T | rod | nonsense | [Pathogenic, 1 star](https://www.ncbi.nlm.nih.gov/clinvar/variation/533513/) | not seen |
| [Q414fs](https://jberon.github.io/cmt2e-evidence/#/change/Q414fs) c.1240dup | tail | frameshift | [Pathogenic, 1 star](https://www.ncbi.nlm.nih.gov/clinvar/variation/2838458/) | not seen |
| [Y424\*](https://jberon.github.io/cmt2e-evidence/#/change/Y424%2A) c.1272del | tail | nonsense | [Pathogenic, 1 star](https://www.ncbi.nlm.nih.gov/clinvar/variation/2090590/) | not seen |
| [E453\*](https://jberon.github.io/cmt2e-evidence/#/change/E453%2A) c.1357G>T | tail | nonsense | [Pathogenic, 1 star](https://www.ncbi.nlm.nih.gov/clinvar/variation/3376740/) | not seen |

## Other names for the same change

Older papers number NEFL differently. Mouse and rat proteins have one more amino acid from about position 268 on, so work in animals often prints a number one higher. Some papers on people do the same, and a few leave out the first amino acid and print one lower. Every name here is on NM_006158.5 and NP_006149.2.

| Change here | Also printed as | Note |
|---|---|---|
| [Y18\*](https://jberon.github.io/cmt2e-evidence/#/change/Y18%2A) (DNA change not certain) | p.Tyr18\* | The printed DNA change is not possible: base 54 of NM_006158.5 is a C, not a G. The two letters may have been swapped (c.54C>G gives p.Tyr18\*, and so does c.54C>A). Kept as printed; only the protein change can be relied on. |
| [T21Afs\*83](https://jberon.github.io/cmt2e-evidence/#/change/T21Afs%2A83) c.48_60dup | T21fsX83 |  |
| [L94P](https://jberon.github.io/cmt2e-evidence/#/change/L94P) c.281T>C | L93P; Leu93Pro |  |
| [N98S](https://jberon.github.io/cmt2e-evidence/#/change/N98S) c.293A>G | N97S; Asn97Ser |  |
| [A149V](https://jberon.github.io/cmt2e-evidence/#/change/A149V) c.446C>T | A148V; Ala148Val |  |
| [I213M](https://jberon.github.io/cmt2e-evidence/#/change/I213M) c.639C>G | I214M |  |
| [C322_N326del](https://jberon.github.io/cmt2e-evidence/#/change/C322_N326del) c.963_977del | del322Cys_326Asn |  |
| [Q332P](https://jberon.github.io/cmt2e-evidence/#/change/Q332P) c.995A>C | Q333P; Gln333Pro; c.998A>C; A998C |  |
| [L333P](https://jberon.github.io/cmt2e-evidence/#/change/L333P) c.998T>C | L334P; Leu334Pro; c.1001T>C |  |
| [E396K](https://jberon.github.io/cmt2e-evidence/#/change/E396K) c.1186G>A | E397K; Glu397Lys |  |
| [Y424\*](https://jberon.github.io/cmt2e-evidence/#/change/Y424%2A) c.1272del | p.Ala423_Tyr424ins\* |  |
| [E527del](https://jberon.github.io/cmt2e-evidence/#/change/E527del) c.1573GAG[2] | E528del; Glu528del; c.1579_1581del |  |

## How to read the columns

- **ClinVar** was read on 1 January 2027. The class is ClinVar's, not this dataset's. More stars mean more review: 1 star is one laboratory with stated criteria, 2 stars several that agree.
- **In gnomAD** is the share of chromosomes that carry it among 807,162 people who were not chosen for having this disease, and how many times it was seen. gnomAD was read on 29 December 2026 (version 4.1.2). "Not seen" means that it has no confirmed copy of the change. Figures from other collections are in [`data/variants.csv`](../data/variants.csv).
- **In the 2017 review** has a dash where that review does not list the change.
- **Laboratory studies** counts papers. [MODELS.md](MODELS.md) lists them.
- [`data/variant_summary.csv`](../data/variant_summary.csv) has this table as a file, and [`data/variant_literature.csv`](../data/variant_literature.csv) names every paper behind it.

Written by `tools/make_summaries.py` from the files in `data/`. Do not edit by hand. <!-- not on the web page -->
