# Files for genome browsers and pedigree programs

122 NEFL changes: every one in [`variants.csv`](../../data/variants.csv) that has a place on the genome. The one without a place is c.54G>C, which a paper prints but which is not possible.

| | GRCh38 (hg38) | GRCh37 (hg19) |
|---|---|---|
| Look at them in the UCSC Genome Browser | [open](https://genome.ucsc.edu/cgi-bin/hgTracks?db=hg38&position=chr8%3A24950900-24956800&hgct_customText=https%3A%2F%2Fjberon.github.io%2Fcmt2e-evidence%2Fgenome%2Fnefl-changes.hg38.bed) | [open](https://genome.ucsc.edu/cgi-bin/hgTracks?db=hg19&position=chr8%3A24808413-24814314&hgct_customText=https%3A%2F%2Fjberon.github.io%2Fcmt2e-evidence%2Fgenome%2Fnefl-changes.hg19.bed) |
| Look at them in IGV, in the browser | [open](https://igv.org/app/?genome=hg38&locus=chr8%3A24950900-24956800&file=https%3A%2F%2Fjberon.github.io%2Fcmt2e-evidence%2Fgenome%2Fnefl-changes.hg38.bed) | [open](https://igv.org/app/?genome=hg19&locus=chr8%3A24808413-24814314&file=https%3A%2F%2Fjberon.github.io%2Fcmt2e-evidence%2Fgenome%2Fnefl-changes.hg19.bed) |
| VCF, for programs that work with variants | [`nefl-changes.GRCh38.vcf`](nefl-changes.GRCh38.vcf) | [`nefl-changes.GRCh37.vcf`](nefl-changes.GRCh37.vcf) |
| BED, for genome browsers | [`nefl-changes.hg38.bed`](nefl-changes.hg38.bed) | [`nefl-changes.hg19.bed`](nefl-changes.hg19.bed) |

A blue mark is a change that people here carry (42 changes). A grey one is only named in a paper or in ClinVar. In the UCSC Genome Browser, click on a mark and then on the name after "Outside Link" for the page of that change.

- NEFL runs backwards on chromosome 8. So the letters in the files are the paired ones, and c.293A>G stands there as T>C.
- `PEOPLE` in the VCF files is the number of published people here. It does not show how common a change is.
- Chromosome 8 is `chr8` in the VCF for GRCh38 and `8` in the one for GRCh37, as in the files of gnomAD.
- Where some letters are lost or added, the VCF puts the change as far to the left as it can stand, which is the rule for such files.

## Family trees

[`nefl-family-trees.ped`](nefl-family-trees.ped) has the 24 [family trees](../../summaries/TREES.md) that the papers print, for programs that read pedigrees. They are the same people as in [`family_trees.csv`](../../data/family_trees.csv).

- The columns are family, person, father, mother, sex (1 man, 2 woman, 0 not shown), illness (1 not affected, 2 affected, 0 not known or only suspected) and the two copies of the gene (1 normal, 2 changed, 0 not known). This is the usual form of such files. It has one marker, so a program that asks for a map file needs this one line: `8 NEFL 0 24950955`.
- For 6 people the paper only says that they carry the change. They stand as `1 2`, one changed copy, which is a guess here: in their families the change is new or passes from parent to child (`PMC9480926-F1-3`, `PMC4877039-F1-2`, `PMC4877039-F1-3`, `PMC3242783-F5-3`, `PMC3242783-F4-5`, `PMC3242783-F6-4`).

**Before you calculate with it:**

- **People without signs may still fall ill.** 129 people are marked as not affected, and 105 of them have no result. The pictures give no age for any of them, and the disease can begin at 70. For most purposes, set the illness of everyone who is marked 1 to 0, and count affected people only.
- **7 families will fail a check of inheritance**, because the change is new in the child: `PMC9480926-F1`, `PMC5580821-F1`, `PMC5580821-F2`, `PMC5580821-F3`, `PMC8830812-F11`, `PMC8830812-F15`, `PMC8830812-F16`. The 14 parents stand as `1 1` because the papers call the change new.
- The one marker stands for 16 different changes, one in each family. Do not read it as one variant that all families share.
- In 1 family (`PMC4439312-F1`) it takes two changed copies to fall ill, and in the others one.
- Of the 13 families with T88P in the paper of `32979786-F1`, 10 are related, and the paper does not say which. So do not count them as separate ones.

**How the drawings became lines:**

- A symbol that stands for several people has a line for each of them, with a, b and c after its number (`PMC4367087-F1-5`, `PMC4367087-F1-8`, `PMC4367087-F1-9`, `PMC4367087-F3-3`).
- Such files need both parents or none. Where the picture has only one, the other is added with nothing known (`PMC4439312-F1-5`, `PMC4439312-F1-6`).
- They also need a man as father and a woman as mother. The picture does not show who is which of `32979786-F1-7` and `32979786-F1-8`, so that is a guess here.
- They have no place for twins. `PMC5580821-F2-4` and `PMC5580821-F2-5` are twins.

Written by `tools/make_genome_files.py` from the files in `data/`. Do not edit by hand.
