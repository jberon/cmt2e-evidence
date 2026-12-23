# Files for genome browsers

116 NEFL changes: every one in [`variants.csv`](../../data/variants.csv) that has a place on the genome. The one without a place is c.54G>C, which a paper prints but which is not possible.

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

Written by `tools/make_genome_files.py` from the files in `data/`. Do not edit by hand.
