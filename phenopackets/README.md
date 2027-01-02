# One file per person, for genetics software

This folder has one file for each of the 175 people, in the GA4GH Phenopacket format (version 2.0). Programs that study rare
diseases read this format. One of them, [GPSEA](https://github.com/P2GX/gpsea), tests whether a gene change goes with certain signs.

**[Download all of them in one zip file](https://jberon.github.io/cmt2e-evidence/phenopackets.zip)**, or open one here. Each has the
person's `record_id` as its name.

A script makes them from the tables in [`data/`](../data/README.md). As everywhere in this dataset, an AI read the papers, and **no
person has checked a whole record yet**.

## What a file holds

| Part of the file | What is in it |
|---|---|
| `subject` | sex, age when last seen, age at death, and the paper's own label for the person |
| `phenotypicFeatures` | the signs that have a name in the Human Phenotype Ontology (HPO), with the paper's words under `evidence`. `excluded: true` means that the paper says the person does not have the sign |
| `interpretations` | the NEFL change: its names, its place on the genome (GRCh38), its numbers in ClinVar and dbSNP, and whether the paper takes it as the cause |
| `diseases` | the disease, and when it began |
| `metaData` | the paper, the versions of the vocabularies, and a link to the person's page |

## What to know before you use them

1. **Papers often do not say whether one or both copies are changed.** They say it for 106 of the 177 changes in these files. For the
   other 71, `allelicState` is left out, and GPSEA skips such a change. The code below fills it in, if you decide to assume one
   changed copy.
2. **A sign that is not in a file is a sign that the paper does not mention.** The person may still have it. Only `excluded: true`
   means that it was looked for and not found.
3. **A sign can stand under a narrower name.** "Hearing impairment" alone finds 22 of the 34 people with hearing loss. The other 12
   have "Sensorineural hearing impairment" or a name that is narrower still. Programs that know how these names are nested, such as
   GPSEA, count all of them. If you count by name yourself, look for each of them, or take `hearing_loss` in `data/analysis.csv`.
4. **Relatives are not separate evidence.** The 175 people belong to 110 families, and the files do not show who is related.
   `family_key` in `data/individuals.csv` does, and the family trees that papers print are in [a PED file](../docs/genome/README.md).
5. **Some people may be here twice.** The `summary` in the file says so for 9 of them. The 8 people who are in two papers for
   certain have one file.
6. **Not everyone is ill.** For 5 people who carry a change without signs, the disease is there with `excluded: true`. For three
   people the paper does not say, and the file has no disease.
7. **What the authors think of the change is theirs.** `CAUSATIVE` (153 people) means that the paper takes the change as the cause.
   `CANDIDATE` (14 people) means that the paper calls it uncertain or leaves the question open. It is not ClinVar's class, and not ours.
8. **One disease can have several names here.** CMT type 2E, type 1F and dominant intermediate G are all CMT from an NEFL change, and
   some papers say only "CMT". Each file has the standard name closest to the paper's words, and
   [`disease_map.csv`](../tools/maps/disease_map.csv) shows every choice.
9. **When it began is about the disease in the file.** In 22 people that is spastic paraplegia, and the paper does not say when a
   nerve disease began. In one more, what began was a suspected mitochondrial disease, so the file gives no age for the nerve disease.
   The `summary` says so in all 23.
10. **There is more about most people in `data/`.** Nerve tests, severity scores, how people walk, strength, scans, biopsies and blood
   tests are not in these files. 41 people have no signs here, because their paper gives none that has a standard name.

## Loading them in GPSEA

```python
# pip install gpsea
import glob
import hpotk
from google.protobuf.json_format import Parse
from gpsea.preprocessing import configure_caching_cohort_creator, load_phenopackets
from phenopackets.schema.v2 import Phenopacket

people = [Parse(open(path, encoding='utf-8').read(), Phenopacket()) for path in sorted(glob.glob('phenopackets/*.json'))]

# This is your decision: take a change as heterozygous where the paper does not say.
for person in people:
    for interpretation in person.interpretations:
        for found in interpretation.diagnosis.genomic_interpretations:
            change = found.variant_interpretation.variation_descriptor
            if change.expressions and not change.allelic_state.id:
                change.allelic_state.id, change.allelic_state.label = 'GENO:0000135', 'heterozygous'

hpo = hpotk.configure_ontology_store().load_minimal_hpo(release='v2026-12-09')
cohort, report = load_phenopackets(people, configure_caching_cohort_creator(hpo))
report.summarize()
```

GPSEA leaves out people without a sign or without a place on the genome for their change, so 129 people remain. It also passes over the 8
ages at which the disease began that are ranges, such as 10 to 19.

## How the files were checked

- The format's own checker (phenopacket-tools 1.0.0) finds no errors, with HPO release 2026-12-09.
- The `phenopackets` package for Python reads every file and writes it back unchanged.
- The code above runs with GPSEA 0.10.0. For this test, a stand-in took the place of the web service that GPSEA asks about each change.
- The letters at the place of each change were compared with chromosome 8 of GRCh38.
