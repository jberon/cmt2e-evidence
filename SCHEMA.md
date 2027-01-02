# Every table and every column

This page is written by `tools/make_datapackage.py` from `tools/tables.py`. `datapackage.json` holds the same for software. How to use the tables is in [`data/README.md`](data/README.md), and the rules they were filled by are in [`protocol/EXTRACTION.md`](protocol/EXTRACTION.md).

`NR` means that the paper does not say. It never means normal, absent or zero. Every other word and number is as the paper prints it, unless the column says otherwise.

| Table | One row is | Rows | How it was filled |
|---|---|---|---|
| [`data/analysis.csv`](#dataanalysiscsv) | one person, with values grouped so that papers can be compared. Start here for statistics | 183 | worked out by script |
| [`data/individuals.csv`](#dataindividualscsv) | one person as one paper reports them | 183 | read from the papers |
| [`data/families.csv`](#datafamiliescsv) | one family. A person whose relatives are not described is a family of one | 110 | read from the papers |
| [`data/family_trees.csv`](#datafamily_treescsv) | one symbol in a family tree that a paper prints. It stands for one person, or for several where people says so | 201 | read from the papers |
| [`data/phenotypes.csv`](#dataphenotypescsv) | one sign or symptom of one person, as a term of the Human Phenotype Ontology (HPO) | 1,946 | worked out by script |
| [`data/strength.csv`](#datastrengthcsv) | the strength of one muscle group of one person, on one side where the paper gives sides | 225 | read from the papers |
| [`data/walking.csv`](#datawalkingcsv) | one fact about how one person walks | 135 | read from the papers |
| [`data/electrophysiology.csv`](#dataelectrophysiologycsv) | one nerve finding of one person | 1,162 | read from the papers |
| [`data/scores.csv`](#datascorescsv) | one severity score of one person | 124 | read from the papers |
| [`data/imaging.csv`](#dataimagingcsv) | one MRI result: the fat in one muscle, or the area of the sciatic nerve, at one level on one side. A script copied all of them from the supplement of PMC8830812 | 1,110 | read from the papers |
| [`data/biopsies.csv`](#databiopsiescsv) | one biopsy of one person | 11 | read from the papers |
| [`data/pictures.csv`](#datapicturescsv) | one figure or video in a paper that shows people with NEFL changes, their scans, nerve tests or tissue. Only its place is given: the picture itself stays in the paper | 23 | read from the papers |
| [`data/blood_tests.csv`](#datablood_testscsv) | one blood test of one person | 31 | read from the papers |
| [`data/baseline.csv`](#databaselinecsv) | one measure that a study of CMT would use, and how many people with signs of the disease have a published value of it | 19 | worked out by script |
| [`data/baseline_values.csv`](#databaseline_valuescsv) | one published value of such a measure, for one person with signs of the disease | 830 | worked out by script |
| [`data/group_results.csv`](#datagroup_resultscsv) | one result that a paper gives only for a group of people, not for each of them | 119 | read from the papers |
| [`data/variants.csv`](#datavariantscsv) | one NEFL change, on transcript NM_006158.5 and protein NP_006149.2. Every change that a person here carries, that a paper found here names, or that ClinVar lists as disease-causing. Changes that leave the protein as it is are not listed | 123 | looked up |
| [`data/variant_summary.csv`](#datavariant_summarycsv) | one NEFL change, with what every other table holds on it | 123 | worked out by script |
| [`data/variant_literature.csv`](#datavariant_literaturecsv) | one NEFL change in one publication | 330 | worked out by script |
| [`data/published_counts.csv`](#datapublished_countscsv) | one NEFL change, as counted by Horga and colleagues in 2017 in everything published up to July 2016 | 30 | read from the papers |
| [`data/models_and_therapies.csv`](#datamodels_and_therapiescsv) | one NEFL change studied in one kind of model in one paper, so a paper can have several rows | 98 | read from the papers |
| [`data/cohorts.csv`](#datacohortscsv) | one group of people who were tested, and how many of them had an NEFL change | 100 | read from the papers |
| [`data/cmt_counts.csv`](#datacmt_countscsv) | one count of how many people in one place have CMT of any type | 33 | read from the papers |
| [`data/sources.csv`](#datasourcescsv) | one paper that was used, and how much of it was read | 95 | read from the papers |
| [`data/duplicates.csv`](#dataduplicatescsv) | one comparison: are these rows the same person | 20 | read from the papers |
| [`data/quote_places.csv`](#dataquote_placescsv) | one quote, with the place in the paper where it stands and a link that opens the paper there | 780 | worked out by script |
| [`screening/not-included.csv`](#screeningnot-includedcsv) | one paper about people with NEFL changes, or about a group that was tested for them, that could not be used, and why | 78 | read from the papers |
| [`screening/second-search.csv`](#screeningsecond-searchcsv) | one paper that a later search turned up, and what became of it | 70 | a record of the work |
| [`screening/variant_mentions.csv`](#screeningvariant_mentionscsv) | one NEFL change that one paper reports or lists, where its people have no rows here | 115 | read from the papers |
| [`screening/screened.csv`](#screeningscreenedcsv) | one paper of the first search, with the decision on its title and abstract | 621 | a record of the work |
| [`screening/second-screen.csv`](#screeningsecond-screencsv) | one of the 62 papers of the first search that were screened a second time, without sight of the first decision | 62 | a record of the work |
| [`accuracy/third-reading.csv`](#accuracythird-readingcsv) | one kind of difference that the third reading found, or the second reading of the pictures, and what was done | 19 | a record of the work |
| [`accuracy/list-n98s.csv`](#accuracylist-n98scsv) | one line of the checking list for N98S: what is recorded on a person with this change, beside the words of the paper | 240 | worked out by script |
| [`accuracy/list-everyone.csv`](#accuracylist-everyonecsv) | one line of the page that shows one person at a time: what is recorded on a person, beside the words of the paper | 1,881 | worked out by script |
| [`accuracy/adjudication-log.csv`](#accuracyadjudication-logcsv) | one difference between the first two readings, and how it was settled | 745 | a record of the work |

## `data/analysis.csv`

One row is one person, with values grouped so that papers can be compared. Start here for statistics. Worked out by script. 183 rows.

| Column | Holds | Meaning |
|---|---|---|
| `record_id` | words | The person: the paper's ID plus a number. Links to individuals.csv |
| `source_id` | words | The paper: its PubMed Central ID, or its PubMed ID where it has none. Links to sources.csv |
| `paper` | words | First author and year. Papers that would share these have a letter as well. A letter is kept once it is given, so a paper that is added later gets the next free one |
| `family_key` | words | The family. Links to families.csv. People of one family share genes, so count families where that matters |
| `count_this_person` | words | no for a row that repeats a person who already has a row. Keep only yes to count people once |
| `possible_repeat` | words | yes where the person may also appear in another row, and the papers do not settle it. Leave these rows out to see how much a result depends on them |
| `possible_repeat_of` | words | The rows that this person may repeat: people with the same change whom data/duplicates.csv compares with this one. It is one of them at most |
| `affected` | words | yes, no for carriers whom the paper calls asymptomatic or healthy, or NR for a carrier whose health it does not know |
| `only_in_family_tree` | words | yes for someone whom only a drawing of the family shows. Then affected comes from the filled symbol, and nothing else is known: no age, no signs and no tests. Leave these people out where that matters |
| `verified` | words | yes once a person has compared the whole record with the paper |
| `facts_checked` | whole numbers | How many single facts about this person a person has compared with the paper. accuracy/human-check.csv has them |
| `variant_id` | words | The NEFL change. Links to variants.csv |
| `protein_change` | words | Short name of the protein change |
| `dna_change` | words | DNA change on NM_006158.5 |
| `consequence` | words | missense, nonsense (a stop), frameshift, in-frame deletion or splice site |
| `protein_region` | words | head (1 to 92), rod (93 to 396) or tail (397 to 543) |
| `clinvar_class` | words | ClinVar's class for the change, read on 2027-01-01. NR for one change that could not be looked up, because the paper prints a DNA change that is not possible |
| `change_assumed` | words | yes for someone whom the paper counts with the change although it says that it did not test this person |
| `zygosity` | words | heterozygous, homozygous or NR. Filled only where the paper says so, in words or in a family tree |
| `second_variant_id` | words | A second NEFL change in the same person |
| `other_genetic_findings` | words | Reported changes in other genes that the paper treats as relevant for this person |
| `inheritance_group` | words | dominant, recessive, de novo, isolated case and so on, as the paper says it of this person or of the family. A mode that the paper prints beside the gene, the change or the name of the disease describes the disease, so it does not count here. "Recessive" does count where both copies of the gene are changed in this person. "inherited, mode not stated" also stands where an affected relative carries the change too and the paper says no more. Where that relative may be a child or grandchild of this person, or the paper does not say how the two are related, the change may be new in this person, so it is NR. tools/maps/analysis_groups.csv has the wording behind each group |
| `family_de_novo` | words | Whether the change is new in the family, from families.csv: yes, assumed, from a mosaic parent, or NR |
| `sex` | words | male, female or NR |
| `country` | words | Country of the person, or of the paper's patients where the paper names none for the person |
| `country_known_from` | words | person, paper, or authors' addresses where the paper names no country at all |
| `onset_group` | words | Age when the disease began, in bands: under 2, 2 to 9, 10 to 19, 20 or over, or childhood or adolescence where no age is given |
| `onset_min_years` | numbers | Youngest age that the paper's words allow. The same as the oldest where the paper prints one number |
| `onset_max_years` | numbers | Oldest age that the paper's words allow. "Second decade" becomes 10 and 19, never 15 |
| `onset_known_as` | words | How the paper gives that age: one age, range (such as "second decade"), word (such as "infancy"), or NR where it says nothing or nothing that fits a band, such as "early-onset" |
| `onset_is_of` | words | Which illness began then, from tools/maps/disease_map.csv. Where it is not a neuropathy, or not only one, the paper does not say when the nerve disease itself began. NR where no age is known |
| `age_at_exam_years` | whole numbers | Age when examined |
| `years_from_onset_to_exam` | numbers | Age when examined minus age when it began, where both are numbers |
| `disease` | words | The standard name closest to what the paper calls the disease, from tools/maps/disease_map.csv. NR for a person without signs |
| `disease_id` | words | Its number in OMIM, for the three names that OMIM has for disease from NEFL changes, or in the Mondo disease list |
| `neuropathy_group` | words | axonal, demyelinating, intermediate or mixed, as the paper calls it. For someone known only from a family tree, what the paper calls it in the family |
| `nerve_studies` | whole numbers | How many times the paper gives nerve results for the person |
| `nerve_study_used` | whole numbers | Which of them the next seven columns come from: the one with the most of the six results, and the earliest of those. Where a result says "in words or a range", the paper gives no single number, and electrophysiology.csv has what it says |
| `age_at_nerve_study_years` | whole numbers | Age at that nerve study |
| `median_motor_velocity_m_s` | words | Median nerve, motor velocity in m/s, at the nerve study used. The mean where the paper prints several numbers, for example left and right. absent means that no response could be recorded, also where the paper says so only of all nerves, all sensory nerves or the legs |
| `median_cmap_mv` | words | Median nerve, size of the motor response (CMAP) in mV, at the nerve study used. The mean where the paper prints several numbers, for example left and right. absent means that no response could be recorded, also where the paper says so only of all nerves, all sensory nerves or the legs |
| `ulnar_motor_velocity_m_s` | words | Ulnar nerve, motor velocity in m/s, at the nerve study used. The mean where the paper prints several numbers, for example left and right. absent means that no response could be recorded, also where the paper says so only of all nerves, all sensory nerves or the legs |
| `ulnar_cmap_mv` | words | Ulnar nerve, size of the motor response (CMAP) in mV, at the nerve study used. The mean where the paper prints several numbers, for example left and right. absent means that no response could be recorded, also where the paper says so only of all nerves, all sensory nerves or the legs |
| `peroneal_cmap_mv` | words | Peroneal nerve, size of the motor response (CMAP) in mV, at the nerve study used. The mean where the paper prints several numbers, for example left and right. absent means that no response could be recorded, also where the paper says so only of all nerves, all sensory nerves or the legs |
| `sural_snap_uv` | words | Sural nerve, size of the sensory response (SNAP) in µV, at the nerve study used. The mean where the paper prints several numbers, for example left and right. absent means that no response could be recorded, also where the paper says so only of all nerves, all sensory nerves or the legs. normal where the paper gives that word and no number |
| `cmtns` | whole numbers | CMT Neuropathy Score, 0 to 36, where higher is worse. A 0 is a score and not a gap |
| `cmtns_version` | words | CMTNSv2 for the second version, or not named where the paper does not say which it used. The two versions are not the same scale. scores.csv says what points to one of them |
| `fds` | whole numbers | Functional Disability Scale, 0 to 8, where higher is worse |
| `other_scores` | words | Any other severity score, with its name |
| `walking` | words | How the person walks: without an aid, with braces, with an aid, aid not stated, or wheelchair or bed. From walking.csv |
| `walking_age_years` | whole numbers | Age at which that was so |
| `distal_arm_weakness` | words | Weakness in the hands: none, grade 4, below grade 4, or reaches the upper arm or thigh. The weakest muscle of the hand decides, and the last step holds where the paper finds weakness in the upper arm too. From strength.csv, and so only where the paper grades the muscles. hand_weakness also has what it says in words |
| `distal_leg_weakness` | words | Weakness at the ankles and in the feet, in the same steps, with the thigh for the last one. foot_weakness also has what the paper says in words |
| `muscle_mri` | words | yes where imaging.csv has results for the person, in words where the paper only says what a scan of the muscles showed, as the notes in individuals.csv tell |
| `biopsy` | words | yes where biopsies.csv has a result for the person |
| `hearing_loss` | words | Hearing loss: yes, no, conflicting, or NR where the paper does not say |
| `pes_cavus` | words | High-arched feet: yes, no, conflicting, or NR where the paper does not say |
| `scoliosis` | words | Curved spine: yes, no, conflicting, or NR where the paper does not say |
| `tremor` | words | Tremor: yes, no, conflicting, or NR where the paper does not say |
| `ataxia` | words | Ataxia of any kind. Most papers do not say which: yes, no, conflicting, or NR where the paper does not say. no means that the paper rules out ataxia as a whole, or ataxia of both the gait and the limbs |
| `romberg_sign` | words | Loses balance with the eyes closed (Romberg test), which points to lost position sense: yes, no, conflicting, or NR where the paper does not say |
| `pyramidal_signs` | words | Upper motor neuron signs, such as spasticity or a Babinski sign: yes, no, conflicting, or NR where the paper does not say. no means that the paper rules out these signs as a whole, or a Babinski sign together with spasticity or with brisk reflexes |
| `cognitive_or_learning_problem` | words | Cognitive or learning problem: yes, no, conflicting, or NR where the paper does not say. no can rest on what the paper says of intelligence alone, or of learning alone |
| `motor_delay` | words | Late motor milestones, such as walking: yes, no, conflicting, or NR where the paper does not say |
| `loss_of_ambulation` | words | Can no longer walk, or never could: yes, no, conflicting, or NR where the paper does not say. walking has more |
| `facial_weakness` | words | Weak face muscles: yes, no, conflicting, or NR where the paper does not say |
| `vibration_sense_reduced` | words | Feels a tuning fork less than normal, most often in the feet: yes, no, conflicting, or NR where the paper does not say |
| `hand_weakness` | words | Weak hands, by the words or the grades of the paper: yes, no, conflicting, or NR where the paper does not say. "Distal weakness" counts only where the paper says that it is in the arms, and a grade for the distal muscles also where it names no limb. distal_arm_weakness has the grades |
| `foot_weakness` | words | Weak feet or ankles, by the words or the grades of the paper: yes, no, conflicting, or NR where the paper does not say. "Distal weakness" counts only where the paper says that it is in the legs, and a grade for the distal muscles also where it names no limb. distal_leg_weakness has the grades |
| `sensory_loss` | words | Loss of feeling of any kind when examined (touch, pain, temperature, vibration or the position of the joints): yes, no, conflicting, or NR where the paper does not say. Numbness and tingling are what someone feels, so they do not count |
| `knee_reflexes` | words | Tendon reflex at the knee: absent, reduced, normal, brisk or NR. The weaker side decides. What a paper says of all reflexes, or of those in the legs, counts where it does not name the knee |
| `ankle_reflexes` | words | Tendon reflex at the ankle, in the same words |
| `sensory_ataxia` | words | yes where the paper calls the ataxia sensory or peripheral, no where ataxia is no or the paper rules out just this kind, or NR where it does not say which kind it is |
| `cerebellar_signs` | words | Signs of cerebellar disease on examination, in those words: yes, no, conflicting, or NR where the paper does not say |
| `brain_mri` | words | What the paper says of a scan of the brain, an MRI where it names the kind: normal, cerebellar atrophy, small vessel disease, mild white matter lesions, not done, or NR |
| `cerebellar_atrophy` | words | Cerebellar atrophy on that scan: yes, no where the scan is reported without it, or NR where none is reported |

## `data/individuals.csv`

One row is one person as one paper reports them. Read from the papers. 183 rows.

| Column | Holds | Meaning |
|---|---|---|
| `record_id` | words | The person: the paper's ID plus a number |
| `source_id` | words | The paper: its PubMed Central ID, or its PubMed ID where it has none. Links to sources.csv |
| `family_key` | words | The family: the paper's ID plus F and a number. Links to families.csv |
| `family_id` | words | The paper's own label for the family |
| `individual_label` | words | The paper's own label for the person |
| `proband` | words | Whether the person was the first of the family to be studied: yes, no or NR. Papers call that person the proband, the index patient or the index person, and all three words mean the same here |
| `relationship` | words | Relationship to another person in the paper |
| `consanguinity` | words | Whether the parents of this person are related to each other, as printed |
| `variant_id` | words | The NEFL change. Links to variants.csv |
| `second_variant_id` | words | A second NEFL change in the same person |
| `other_genetic_findings` | words | Reported changes in other genes that the paper treats as relevant for this person |
| `zygosity` | words | heterozygous, homozygous or NR. Filled only where the paper says so, in words or in a family tree |
| `inheritance_reported` | words | Inheritance, as stated for this person or family, or that an affected relative carries the change too |
| `variant_classification_reported` | words | The paper's own class for the change, as printed |
| `classification_normalised` | words | That class in one of six words, from tools/maps/classification_map.csv |
| `affected` | words | yes, no for carriers whom the paper calls asymptomatic or healthy, or NR for a carrier whose health it does not know |
| `sex` | words | male, female or NR |
| `country` | words | Country, only where the paper gives it for this person or family |
| `ancestry` | words | Ancestry, as printed, of this person or of everyone in the study. Where a paper only says from which country its patients come, that is in country |
| `age_at_onset_years` | numbers | Age when the disease began, where a number is printed |
| `onset_text` | words | Age when the disease began, where only words or a range are printed |
| `age_at_exam_years` | whole numbers | Age when examined |
| `age_at_last_followup_years` | whole numbers | Age at the last follow-up |
| `first_symptom` | words | First symptom, as printed |
| `phenotype_reported` | words | The paper's own name for the disease or picture |
| `neuropathy_type_reported` | words | Axonal, demyelinating or intermediate, in the paper's words |
| `ambulation` | words | Walking, as printed |
| `features` | words | Other findings, separated by semicolons. To count signs, use phenotypes.csv |
| `cns_involvement` | words | Findings in the brain or spinal cord |
| `hearing_loss` | words | Hearing, as printed |
| `deceased_age` | whole numbers | Age at death |
| `notes` | words | Doubts, contradictions in the paper, and anything else needed to read the row |
| `quote` | words | Words copied from the paper, so that the passage can be found. Cells of a table in the paper are joined with semicolons |
| `read_from_tree` | words | Which columns of this row come from the family tree in the paper and from no words in it, or whole row where only the tree has the person. NR for everyone else |
| `adjudication` | words | How each difference was settled. "Pass A" and "pass B" are the first two readings |
| `verified` | words | Whether a person has checked the row against the paper |
| `duplicate_of` | words | The row that counts for this person where it is another one, or a note that the person may be the same as someone else here. duplicates.csv has the evidence. NR means that nothing suggests a repeat |
| `core_fields_agreement` | words | Whether the first two readings agreed on the main columns: both passes, or adjudicated where a difference was settled. NR for the people of two papers, where it was not worked out |

## `data/families.csv`

One row is one family. A person whose relatives are not described is a family of one. Read from the papers. 110 rows.

| Column | Holds | Meaning |
|---|---|---|
| `family_key` | words | The family: the paper's ID plus F and a number |
| `source_id` | words | The paper. Links to sources.csv |
| `also_reported_in` | words | Other papers with people of this family |
| `family_label` | words | The paper's own label for the family |
| `variant_id` | words | The NEFL change. Links to variants.csv |
| `people` | whole numbers | How many of its members have a row in individuals.csv |
| `affected_carriers` | whole numbers | Of those, how many are affected and carry the change. One affected person who was never tested is left out, as the notes of that family say |
| `unaffected_carriers` | whole numbers | Of those, how many carry the change without signs |
| `carriers_health_unknown` | whole numbers | How many people carry the change, but the paper does not say whether they are ill |
| `carriers_without_result` | words | Who in the family tree must carry the change although no result is printed, worked out from the lines of the tree, with the numbers of family_trees.csv. none where there is no such person, NR where there is no family tree |
| `affected_relatives_with_it` | whole numbers | How many affected relatives carry the change, besides the person through whom the family was found. 0 where the paper describes none. NR where the paper says that the change goes with the disease and gives no number |
| `meioses` | whole numbers | How many times the change was passed from parent to child between the affected people who are known to carry it, counted along the shortest way in the family tree. The first person is not counted. NR where the relations are not printed, and in families where an affected person has two changed copies |
| `affected_relatives_without_it` | whole numbers | How many affected relatives were tested and do not carry the change. 0 where the paper or its family tree shows that there is none, NR where nothing is said |
| `unaffected_relatives_without_variant` | whole numbers | How many blood relatives without signs were tested and do not carry the change, where the paper says so or its family tree shows it. Husbands and wives are not counted, nor are the parents of a person in whom the change is new |
| `de_novo` | words | Whether the change is new in the family: yes (the paper says so), assumed, from a mosaic parent, or NR |
| `de_novo_basis` | words | How the paper shows that the change is new: trio sequencing (parents and child read together), both parents tested, relatives tested (it does not say which), or the paper only says so |
| `parents_confirmed` | words | Whether the paper says that tests confirmed the father and the mother as the parents: yes, no (the paper says that they were not confirmed, or classifies the change as if they were not), or NR |
| `de_novo_quote` | words | The paper's words for that |
| `de_novo_basis_quote` | words | The words that show how, where they are not the same |
| `segregation` | words | Whether the change goes with the disease in the family: yes (the paper says so), affected relatives carry it, no, unclear, not tested, or NR |
| `segregation_quote` | words | The paper's words for that |
| `shared_ancestor` | words | Whether the families with this change in the paper have it from one shared ancestor: likely (one paper, on T88P: it shows that 10 of its 13 families are related, does not say which, found no ancestor common to all, and suggests one founder), no (the DNA around the gene differs between them), or NR |
| `shared_ancestor_quote` | words | The paper's words for that |
| `family_tree` | words | The figure with the family tree, where the paper prints one. family_trees.csv has everyone in it |
| `notes` | words | Doubts, contradictions in the paper, and anything else needed to read the row |

## `data/family_trees.csv`

One row is one symbol in a family tree that a paper prints. It stands for one person, or for several where people says so. Read from the papers. 201 rows.

| Column | Holds | Meaning |
|---|---|---|
| `family_key` | words | The family. Links to families.csv |
| `source_id` | words | The paper: its PubMed Central ID, or its PubMed ID where it has none. Links to sources.csv |
| `figure` | words | The figure in the paper |
| `figure_link` | words | The page where that picture can be seen |
| `person` | whole numbers | A number given here: from the top row down, and from left to right. father, mother and twin_of use it |
| `generation` | whole numbers | The row of the tree, counted from the top |
| `place` | whole numbers | The place in that row, counted from the left |
| `record_id` | words | The same person in individuals.csv. NR for someone who has no row there |
| `printed_label` | words | What the paper prints at the symbol as a name or number |
| `relation_to_index` | words | How the person is related to the index person, worked out from the lines of the tree |
| `index_person` | words | Whether the family was found through this person: yes where the tree has an arrow or the text says so. NR throughout a tree where neither does |
| `drawn_shape` | words | square, circle or diamond |
| `drawn_fill` | words | empty, filled, half filled or question mark |
| `drawn_as_deceased` | words | yes where the symbol is struck through |
| `people` | whole numbers | How many people the symbol stands for |
| `sex` | words | male, female or NR. From the shape, except for one person whom the paper lists as a woman and draws as a man |
| `affected` | words | What the fill means in this paper: yes, no, suspected or unknown |
| `father` | whole numbers | The number of the father in this tree. NR where he is not drawn |
| `mother` | whole numbers | The number of the mother in this tree. NR where she is not drawn |
| `twin_of` | whole numbers | The number of the twin in this tree |
| `tested` | words | Whether the person was tested for the change: yes, no, or NR where the paper does not say |
| `genotype_printed` | words | The result, as the tree prints it |
| `carries_change` | words | yes, no, or NR where the paper gives no result |
| `copies_of_change` | whole numbers | How many of the two copies of the gene have the change: 0, 1, 2, or NR where the paper does not say |
| `result_known_from` | words | tree where the tree prints the result, text where only the words of the paper give it, de novo statement where the paper prints nothing for a parent and only calls the change of the child new, or NR |
| `must_carry` | words | Whether someone without a printed result must carry the change, because a child and a parent or sibling do: yes, one of the two parents, or NR. A parent can also carry it in some cells only, and then a blood test may miss it |
| `notes` | words | Doubts, contradictions in the paper, and anything else needed to read the row |

## `data/phenotypes.csv`

One row is one sign or symptom of one person, as a term of the Human Phenotype Ontology (HPO). Worked out by script. 1,946 rows.

| Column | Holds | Meaning |
|---|---|---|
| `record_id` | words | The person: the paper's ID plus a number. Links to individuals.csv |
| `hpo_id` | words | HPO term |
| `hpo_label` | words | Name of the term, release 2026-12-09. HPO keeps sensory ataxia apart from Ataxia. Most papers do not say which kind they saw, and then Ataxia stands here |
| `status` | words | present, absent, or conflicting where one paper says both |
| `field` | words | The column of individuals.csv that the wording came from, or walking.csv |
| `wording` | words | The wording there. tools/maps/phenotype_map.csv links wordings to terms |

## `data/strength.csv`

One row is the strength of one muscle group of one person, on one side where the paper gives sides. Read from the papers. 225 rows.

| Column | Holds | Meaning |
|---|---|---|
| `record_id` | words | The person: the paper's ID plus a number. Links to individuals.csv |
| `source_id` | words | The paper: its PubMed Central ID, or its PubMed ID where it has none. Links to sources.csv |
| `limb` | words | arm or leg |
| `part` | words | The movement or muscles tested |
| `side` | words | left, right or NR |
| `scale` | words | MRC, 0 to 5 (the Medical Research Council's scale, where 5 is full strength), or steps based on MRC, where a paper sorts the grades into -, +, ++ and +++ |
| `grade` | words | The grade, as printed |
| `weakness` | words | Both scales in the same words: none, grade 4, below grade 4, or reaches the upper arm or thigh |
| `age_at_exam_years` | whole numbers | Age when examined |
| `quote` | words | Words copied from the paper, so that the passage can be found. Cells of a table in the paper are joined with semicolons |
| `notes` | words | Doubts, contradictions in the paper, and anything else needed to read the row |

## `data/walking.csv`

One row is one fact about how one person walks. Read from the papers. 135 rows.

| Column | Holds | Meaning |
|---|---|---|
| `record_id` | words | The person: the paper's ID plus a number. Links to individuals.csv |
| `source_id` | words | The paper: its PubMed Central ID, or its PubMed ID where it has none. Links to sources.csv |
| `fact` | words | how they walk (one row at most for each person), first steps, braces, an aid since, a wheelchair since, or foot or ankle surgery |
| `value` | words | For how they walk: without an aid, with braces, with an aid (a cane, crutches, a walker or another person), aid not stated, or wheelchair or bed. The functional disability scale (FDS) gives the first for 0 to 3, the third for 4 to 6 and the last for 7 and 8. It does not say who wears braces |
| `age_years` | numbers | Age at which this was so, as a number. For first steps, months are turned into years |
| `age_as_printed` | words | The age in the paper's words |
| `known_from` | words | FDS where it comes from that score, or words |
| `as_printed` | words | The score, or the paper's words for this fact |
| `quote` | words | Words copied from the paper, so that the passage can be found. Cells of a table in the paper are joined with semicolons |
| `notes` | words | Doubts, contradictions in the paper, and anything else needed to read the row |

## `data/electrophysiology.csv`

One row is one nerve finding of one person. Read from the papers. 1,162 rows.

| Column | Holds | Meaning |
|---|---|---|
| `record_id` | words | The person: the paper's ID plus a number. Links to individuals.csv |
| `nerve` | words | The nerve, or the group of nerves that the paper gives the result for |
| `side` | words | left, right or NR |
| `measure` | words | What was measured: CMAP is the size of the motor response and SNAP the size of the sensory response |
| `stimulation_site` | words | Where the nerve was stimulated |
| `segment` | words | The stretch of nerve measured |
| `value` | words | The number as printed, or the word the paper uses |
| `value_number` | numbers | The value as a number. NR where the paper prints a word or a range |
| `no_response` | words | yes where the nerve was tested and gave no response |
| `unit` | words | m/s, mV, µV or ms |
| `age_at_study_years` | numbers | Age at this nerve study. Where the paper gives only the years between two studies, the second age is worked out from them |
| `study_number` | whole numbers | 1 for the first study of the person, 2 for the next, and so on. PMC8830812-24 and PMC8830812-29 have a second set of numbers at the same age with no label in the paper. It is 2 here, and may be the other side of the body |
| `quote` | words | Words copied from the paper, so that the passage can be found. Cells of a table in the paper are joined with semicolons |
| `agreement` | words | Whether both of the first two readings recorded it, or it came from the third, from the later comparison of every gap with its paper, or from the corrections of January 2027 |

## `data/scores.csv`

One row is one severity score of one person. Read from the papers. 124 rows.

| Column | Holds | Meaning |
|---|---|---|
| `record_id` | words | The person: the paper's ID plus a number. Links to individuals.csv |
| `scale` | words | Short name of the scale. CMTNS alone means that the paper does not name the version. "CMTPedS part" is one of the tests that make up the CMT Pediatric Scale |
| `visit` | words | Which visit, where the paper gives more than one |
| `value` | whole numbers | The score. Higher is worse on every scale here. A 0 is a score and not a gap |
| `scale_as_printed` | words | The paper's own name for the scale |
| `version_printed` | words | The version of the CMTNS or CMTES that the paper names: 2, or not named. no versions for the other scales |
| `version_evidence` | words | The paper's words that name the version. Where it names none, the reference that it gives for the scale: Shy 2005 (Neurology 64:1209) describes the first version, and Murphy 2011 (J Peripher Nerv Syst 16:191) the second. That is a hint and not proof |
| `where_printed` | words | The table with the row and the column, or the part of the text, where the score stands |
| `quote` | words | Words copied from the paper, so that the passage can be found. Cells of a table in the paper are joined with semicolons |

## `data/imaging.csv`

One row is one MRI result: the fat in one muscle, or the area of the sciatic nerve, at one level on one side. A script copied all of them from the supplement of PMC8830812. Read from the papers. 1,110 rows.

| Column | Holds | Meaning |
|---|---|---|
| `record_id` | words | The person: the paper's ID plus a number. Links to individuals.csv |
| `source_id` | words | The paper: its PubMed Central ID, or its PubMed ID where it has none. Links to sources.csv |
| `scan_number` | whole numbers | 1 for the first scan of the person, 2 for the second |
| `age_at_scan_years` | whole numbers | Age at that scan |
| `body_part` | words | thigh or calf |
| `level` | words | Where along the thigh or calf |
| `structure` | words | The muscle or nerve |
| `compartment` | words | The group of muscles it belongs to |
| `side` | words | left or right |
| `measure` | words | Fat grade (Goutallier, 0 for none to 4 for more fat than muscle), or cross-sectional area |
| `value` | numbers | The result |
| `unit` | words | grade or mm2 |
| `table_in_paper` | words | Which table of the supplement it comes from |

## `data/biopsies.csv`

One row is one biopsy of one person. Read from the papers. 11 rows.

| Column | Holds | Meaning |
|---|---|---|
| `record_id` | words | The person: the paper's ID plus a number. Links to individuals.csv |
| `source_id` | words | The paper: its PubMed Central ID, or its PubMed ID where it has none. Links to sources.csv |
| `tissue` | words | nerve or muscle |
| `site` | words | Where it was taken |
| `age_at_biopsy_years` | whole numbers | Age at the biopsy |
| `findings` | words | What was found, in short |
| `quote` | words | Words copied from the paper, so that the passage can be found. Cells of a table in the paper are joined with semicolons |
| `notes` | words | Doubts, contradictions in the paper, and anything else needed to read the row |

## `data/pictures.csv`

One row is one figure or video in a paper that shows people with NEFL changes, their scans, nerve tests or tissue. Only its place is given: the picture itself stays in the paper. Read from the papers. 23 rows.

| Column | Holds | Meaning |
|---|---|---|
| `picture_id` | words | The picture: the paper's ID plus P and a number |
| `source_id` | words | The paper: its PubMed Central ID, or its PubMed ID where it has none. Links to sources.csv |
| `picture` | words | Its name in the paper |
| `picture_link` | words | Opens the paper at the picture |
| `kind` | words | photographs, video, MRI of leg muscles, brain MRI, X-ray and CT, nerve biopsy, muscle biopsy, or nerve test curves |
| `shows` | words | What can be seen in it |
| `record_ids` | words | The people in it, as numbered in individuals.csv. NR where the paper names only the family, or where the picture is of a group |
| `family_key` | words | The family, where everyone in it is from one. Links to families.csv |
| `variant_ids` | words | The NEFL changes that they carry, as in variants.csv. NR for a group whose changes the paper does not list |
| `quote` | words | Words copied from the paper, so that the passage can be found. Cells of a table in the paper are joined with semicolons |
| `notes` | words | Doubts, contradictions in the paper, and anything else needed to read the row |

## `data/blood_tests.csv`

One row is one blood test of one person. Read from the papers. 31 rows.

| Column | Holds | Meaning |
|---|---|---|
| `record_id` | words | The person: the paper's ID plus a number. Links to individuals.csv |
| `source_id` | words | The paper: its PubMed Central ID, or its PubMed ID where it has none. Links to sources.csv |
| `test` | words | What was measured |
| `value` | numbers | The result as printed. NR where the paper only says that it was normal or raised |
| `unit` | words | Unit, as printed |
| `reference_as_printed` | words | The normal range that the paper gives |
| `raised` | words | yes, no, or NR where the paper does not say |
| `age_at_test_years` | words | Age at the test |
| `quote` | words | Words copied from the paper, so that the passage can be found. Cells of a table in the paper are joined with semicolons |
| `notes` | words | Doubts, contradictions in the paper, and anything else needed to read the row |

## `data/baseline.csv`

One row is one measure that a study of CMT would use, and how many people with signs of the disease have a published value of it. Worked out by script. 19 rows.

| Column | Holds | Meaning |
|---|---|---|
| `measure` | words | A short name. Links to baseline_values.csv |
| `group` | words | What kind of measure it is |
| `name` | words | Its name here |
| `what_it_is` | words | What it is, in a few words |
| `named_in_framework` | words | yes if a paper of 2026 with recommendations for trials in CMT (PMC13438117) names it, cited if that paper only cites the article behind it, no if it does neither. The words are in tools/maps/framework.csv |
| `what_counts` | words | What counts as a value here, and what does not |
| `people` | whole numbers | How many people have at least one value. Each person counts once |
| `families` | whole numbers | Their families |
| `gene_changes` | whole numbers | How many different changes they carry |
| `papers` | whole numbers | How many papers the values come from |
| `people_with_age` | whole numbers | How many of these people have a known age, at the test or else at the examination |
| `people_with_age_at_test` | whole numbers | For how many the paper gives the age at the test itself. For an ability that was lost and for a milestone it is the age at the event |
| `age_lowest` | numbers | The lowest age, in years. Each person counts with the age at the first value |
| `age_middle` | numbers | The middle age (median) |
| `age_highest` | whole numbers | The highest age |
| `people_under_18` | whole numbers | How many were under 18 at the first value |
| `people_tested_again` | whole numbers | How many have a second value from a year or more later |
| `people_by_gene_change` | words | How many people with each change |
| `people_by_paper` | words | How many people from each paper |
| `what_else_there_is` | words | What the papers have that comes nearest and does not count |

## `data/baseline_values.csv`

One row is one published value of such a measure, for one person with signs of the disease. Worked out by script. 830 rows.

| Column | Holds | Meaning |
|---|---|---|
| `measure` | words | The measure. Links to baseline.csv |
| `record_id` | words | The person: the paper's ID plus a number. Links to individuals.csv |
| `source_id` | words | The paper: its PubMed Central ID, or its PubMed ID where it has none. Links to sources.csv |
| `protein_change` | words | Short name of the protein change |
| `dna_change` | words | DNA change on NM_006158.5 |
| `age_years` | numbers | The age that stands with the value, in years |
| `age_is_of` | words | the test, or the examination where the paper does not give the age at the test, or the event where the value is an age itself |
| `visit` | words | Which visit or which nerve study, where there are several |
| `what` | words | What was measured, and where |
| `value` | words | The value as printed |
| `unit` | words | Its unit, or what kind of steps it is in |
| `value_number` | numbers | The value as a number. 0 where a nerve gave no response, and the middle of a printed range. NR for a grade of strength, because the steps are not all alike |
| `no_response` | words | yes where a nerve gave no response, no where it did. NR for everything that is no nerve test |
| `from_table` | words | The table of this dataset that the value comes from |
| `quote` | words | Words copied from the paper, so that the passage can be found. Cells of a table in the paper are joined with semicolons |
| `place` | words | Where in the paper the quote stands |
| `link` | words | A link that opens the paper there |

## `data/group_results.csv`

One row is one result that a paper gives only for a group of people, not for each of them. Read from the papers. 119 rows.

| Column | Holds | Meaning |
|---|---|---|
| `result_id` | words | The result: the paper's ID plus G and a number |
| `source_id` | words | The paper. Links to sources.csv, or to screening/not-included.csv where only the abstract was read |
| `read_from` | words | full text; the figure or supplementary table that has the number, where no words in the paper give it; or abstract only, where the paper could not be used |
| `group` | words | Who is in the group |
| `variants` | words | The NEFL changes they carry, where the paper says |
| `people` | whole numbers | How many people the result covers. For a share or a count, the number it was taken from |
| `people_are` | words | Who those are: with an NEFL change; all patients in the group, with or without an NEFL change; everyone examined, healthy or ill; or not people but nerve biopsies |
| `people_with_change` | whole numbers | How many of them have an NEFL change |
| `people_listed_here` | words | Whether the same people have their own rows in individuals.csv: yes, partly or no. Do not add the group to the people where it is not no |
| `overlaps_with` | words | Other rows, papers or counts here that hold some or all of the same people. Never add those together |
| `measure` | words | What was measured |
| `statistic` | words | mean, median, count, share of people, share of voxels (small cubes of a brain scan), proportion, range, difference, correlation, single value, each value (one for every person in the group), or in words |
| `value` | words | The result |
| `spread` | words | The number after the ± sign, or the one the paper calls a spread |
| `spread_kind` | words | What that number is: a standard deviation (SD), a standard error (SEM), a 95% confidence interval, quartiles, or not explained in the paper |
| `low` | numbers | Lowest value |
| `high` | numbers | Highest value |
| `unit` | words | Unit |
| `quote` | words | Words copied from the paper, so that the passage can be found. Cells of a table in the paper are joined with semicolons |
| `notes` | words | Doubts, contradictions in the paper, and anything else needed to read the row |

## `data/variants.csv`

One row is one NEFL change, on transcript NM_006158.5 and protein NP_006149.2. Every change that a person here carries, that a paper found here names, or that ClinVar lists as disease-causing. Changes that leave the protein as it is are not listed. Looked up. 123 rows.

| Column | Holds | Meaning |
|---|---|---|
| `variant_id` | words | The change: NEFL plus the DNA change, or plus the protein change where the DNA change is not certain |
| `cdna_normalised` | words | DNA change on NM_006158.5 |
| `protein_normalised` | words | Protein change on NP_006149.2 |
| `protein_short` | words | The same in one-letter code |
| `consequence` | words | missense, nonsense (a stop), frameshift, in-frame deletion or splice site |
| `codon` | whole numbers | Position in the protein, 1 to 543 |
| `domain` | words | Part of the protein: head (1 to 92), rod (93 to 396) or tail (397 to 543) |
| `cdna_as_printed` | words | DNA change as the papers print it |
| `protein_as_printed` | words | Protein change as the papers print it |
| `also_written_as` | words | Older or other names, most often with positions counted one higher or lower |
| `consistent` | words | Whether the printed DNA change gives the printed protein change |
| `normalisation_note` | words | How the change was matched to the transcript |
| `genomic_grch38` | words | Position on genome build GRCh38. NEFL lies on the minus strand, so the letters are the opposite ones |
| `genomic_grch37` | words | Position on genome build GRCh37 (hg19) |
| `spdi` | words | The change in SPDI notation, on GRCh38 |
| `dbsnp` | words | dbSNP ID |
| `clinvar_id` | words | ClinVar record |
| `clinvar_class` | words | ClinVar's class for the change, read on 2027-01-01. NR for one change that could not be looked up, because the paper prints a DNA change that is not possible |
| `clinvar_review_status` | words | How well supported that class is, in ClinVar's words. "Criteria provided, multiple submitters, no conflicts" is two stars |
| `clinvar_submissions` | whole numbers | How many laboratories or others submitted it to ClinVar |
| `gnomad_exomes_af` | numbers | Share of alleles that carry it among the exomes of gnomAD, version 4.1.2, read on 29 December 2026. 0 means that it has no confirmed copy there. NR: it has no agreed place on the genome, so it could not be looked up. How each was looked up is in tools/maps/gnomad.csv |
| `gnomad_exomes_alleles` | whole numbers | How many times it was seen there: the number of alleles that carry it, not of all alleles read |
| `gnomad_genomes_af` | numbers | The same share, among the genomes of gnomAD |
| `gnomad_genomes_alleles` | whole numbers | How many times it was seen there |
| `other_frequencies` | words | Frequencies from other population studies |
| `alphamissense` | numbers | Score of the prediction program AlphaMissense, from 0 to 1, where higher is more likely to cause disease. Only for a change of one building block into another (missense) |
| `alphamissense_class` | words | The program's own class for that score: likely pathogenic (above 0.564), likely benign (below 0.34) or ambiguous |
| `alphamissense_evidence` | words | How far that score counts as evidence when a change is classified: PP3 (for disease) or BP4 (against), each supporting, moderate, three points or strong, or none. Worked out from the score with published thresholds (PMC12208618), which are stricter than the own class of the program. Three points lie between moderate and strong |
| `esm1b` | numbers | Score of the prediction program ESM1b. The further below zero, the more likely to cause disease |
| `esm1b_evidence` | words | The same as alphamissense_evidence, for this score |

## `data/variant_summary.csv`

One row is one NEFL change, with what every other table holds on it. Worked out by script. 123 rows.

| Column | Holds | Meaning |
|---|---|---|
| `variant_id` | words | The NEFL change. Links to variants.csv |
| `protein_change` | words | Short name of the protein change |
| `dna_change` | words | DNA change on NM_006158.5 |
| `consequence` | words | missense, nonsense (a stop), frameshift, in-frame deletion or splice site |
| `protein_region` | words | head (1 to 92), rod (93 to 396) or tail (397 to 543) |
| `codon` | whole numbers | Position in the protein, 1 to 543 |
| `why_listed` | words | people here, second change of a person here, named in a paper, or ClinVar only |
| `people` | whole numbers | People here who carry it as their main change |
| `possible_repeats` | whole numbers | How many of them may also be someone else here |
| `families` | whole numbers | Their families |
| `affected` | whole numbers | How many of the people are affected |
| `unaffected_carriers` | whole numbers | How many carry it without signs |
| `people_with_it_as_second_change` | whole numbers | People who carry it beside another NEFL change |
| `families_de_novo` | whole numbers | Families where the change is new, or assumed to be |
| `families_segregation_shown` | whole numbers | Families where the paper says that it goes with the disease |
| `papers_here` | whole numbers | Papers with those people |
| `papers_not_readable_here` | whole numbers | Papers with people who carry it that could not be used |
| `papers_that_only_count_or_name_it` | whole numbers | Papers that count or list it without describing anyone |
| `review_families_to_2016` | whole numbers | Families in all papers up to July 2016, as counted by Horga and colleagues in 2017. NR: that review names the change without counting anyone, or counts it together with another change of the DNA that alters the protein in the same way |
| `review_people_to_2016` | whole numbers | People in the same count |
| `clinvar_class` | words | ClinVar's class for the change, read on 2027-01-01. NR for one change that could not be looked up, because the paper prints a DNA change that is not possible |
| `clinvar_review_status` | words | How well supported that class is, in ClinVar's words. "Criteria provided, multiple submitters, no conflicts" is two stars |
| `mouse_studies` | whole numbers | Papers with a mouse that has the change |
| `patient_cell_studies` | whole numbers | Papers with living cells from a patient |
| `patient_tissue_studies` | whole numbers | Papers that studied tissue from a biopsy of a patient |
| `cell_and_protein_studies` | whole numbers | Papers that made the altered protein in cells or in a tube |
| `interventions_tested` | words | What those studies tested to undo its effect |

## `data/variant_literature.csv`

One row is one NEFL change in one publication. Worked out by script. 330 rows.

| Column | Holds | Meaning |
|---|---|---|
| `variant_id` | words | The NEFL change. Links to variants.csv |
| `protein_change` | words | Short name of the protein change |
| `kind` | words | What the publication holds: people here; people, paper not readable here; second change of a person here; counted or named only; counted in a review; or laboratory study |
| `source_id` | words | The publication |
| `pmid` | words | PubMed ID |
| `doi` | words | DOI |
| `year` | whole numbers | Year of publication |
| `first_author` | words | First author |
| `people` | whole numbers | How many people, where it says |
| `families` | whole numbers | How many families, where it says |
| `variant_as_printed` | words | The change as the publication prints it |
| `note` | words | How this is known, and anything else worth knowing |

## `data/published_counts.csv`

One row is one NEFL change, as counted by Horga and colleagues in 2017 in everything published up to July 2016. Read from the papers. 30 rows.

| Column | Holds | Meaning |
|---|---|---|
| `variant_id` | words | The NEFL change. Links to variants.csv |
| `protein_short` | words | Short name of the protein change |
| `variant_as_printed` | words | The change as the review prints it |
| `families` | whole numbers | Families with more than one affected member, and people without affected relatives, together |
| `people_in_families` | whole numbers | Affected people in families |
| `people_without_affected_relatives` | whole numbers | People with no affected relative |
| `new_changes` | whole numbers | How many of those were shown to be new (de novo) |
| `onset_first_decade` | whole numbers | The decade of life in which the disease began in the youngest: 1 is before age 10 |
| `onset_last_decade` | whole numbers | The same for the oldest |
| `onset_by_age_3` | whole numbers | In how many people it began by age 3 |
| `counted_by` | words | Who counted |
| `source_id` | words | The paper: its PubMed Central ID, or its PubMed ID where it has none. Links to sources.csv |
| `counted_from` | words | What they counted |
| `quote` | words | Words copied from the paper, so that the passage can be found. Cells of a table in the paper are joined with semicolons |
| `notes` | words | Why a change has no numbers, and what was counted together |

## `data/models_and_therapies.csv`

One row is one NEFL change studied in one kind of model in one paper, so a paper can have several rows. Read from the papers. 98 rows.

| Column | Holds | Meaning |
|---|---|---|
| `study_row_id` | words | The row: PubMed ID, change and a word for the model |
| `variant_id` | words | The NEFL change, or NR where the study is not about one change |
| `protein` | words | Protein change on NP_006149.2 |
| `variant_as_printed` | words | The change as the paper prints it. Mouse and rat proteins count one higher from about position 268 |
| `study_kind` | words | mouse model, zebrafish model, patient cells, patient tissue, cell assay or protein assay |
| `model` | words | What was studied |
| `intervention_tested` | words | What was tested to undo the effect of the change, or none |
| `pmid` | words | PubMed ID |
| `pmcid` | words | PubMed Central ID |
| `doi` | words | DOI |
| `year` | whole numbers | Year of publication |
| `first_author` | words | First author |
| `journal` | words | Journal |
| `title` | words | Title of the paper |
| `evidence_source` | words | full text with its ID, or abstract where only that was read |
| `license` | words | The license or the text-mining notice that the paper is under. Where none was found, only its abstract was used |
| `quote` | words | Words copied from the paper, so that the passage can be found. Cells of a table in the paper are joined with semicolons |
| `variant_named_in` | words | same: the text that was read names it. Otherwise the review or the full paper that names it, with its words |
| `notes` | words | Doubts, contradictions in the paper, and anything else needed to read the row |

## `data/cohorts.csv`

One row is one group of people who were tested, and how many of them had an NEFL change. Read from the papers. 100 rows.

| Column | Holds | Meaning |
|---|---|---|
| `cohort_id` | words | The group: the paper's ID plus C and a number |
| `source_id` | words | The paper. Links to sources.csv, or to screening/not-included.csv where only the abstract was read |
| `read_from` | words | full text, or abstract only where the paper could not be used. For ten groups the number with an NEFL change comes from a table of earlier studies in another open paper, PMC8329958 (seven groups), PMC4516002 (two) or PMC9312503 (one), as in: abstract, and a table in PMC8329958 |
| `country` | words | Where the people come from |
| `country_from` | words | Where that is known from: the paper, its abstract, or the authors' addresses |
| `centre` | words | Hospital or laboratory |
| `period` | words | When they were seen or tested |
| `condition` | words | What they were tested for |
| `who_was_tested` | words | Who they were |
| `ruled_out_first` | words | What had been ruled out before this test, so that people with it are not in the group. A share is higher than it would be among everyone with the condition where a common cause was ruled out |
| `age_group` | words | children, adults, all ages or NR |
| `method` | words | How they were tested |
| `kind_of_count` | words | screened: everyone counted was tested for NEFL, in some groups after commoner causes had been ruled out (see ruled_out_first), so a share can be worked out. screened unless solved: everyone was tested for NEFL except people in whom another cause was found first, and those people are in the count, so a share can be worked out here too. partly screened: some were not tested for it, or it is not clear. solved only: only people with a known genetic cause are counted. chosen for NEFL: picked because they have a change. not given: the paper does not say how many |
| `n_tested` | whole numbers | How many were tested or counted |
| `n_tested_unit` | words | people, index patients or families |
| `n_solved` | whole numbers | How many got a genetic diagnosis of any kind |
| `n_nefl` | whole numbers | How many had an NEFL change that the authors hold responsible |
| `n_nefl_unit` | words | people, index patients or families |
| `n_nefl_uncertain` | whole numbers | How many more had an NEFL change of uncertain meaning |
| `nefl_variants` | words | The changes found |
| `overlaps_with` | words | Other papers, or the same paper with another group, that may include some of the same people. Do not add these groups together |
| `quote_tested` | words | The words behind the number tested. NR where only the abstract was read, or no number is given |
| `quote_nefl` | words | The words behind the number with an NEFL change. NR where only the abstract was read, or no words give it. The notes then say where the number stands |
| `notes` | words | Doubts, contradictions in the paper, and anything else needed to read the row |

## `data/cmt_counts.csv`

One row is one count of how many people in one place have CMT of any type. Read from the papers. 33 rows.

| Column | Holds | Meaning |
|---|---|---|
| `pmid` | words | The paper that made the count: its PubMed ID |
| `pmcid` | words | Its PubMed Central ID. NR where it has none |
| `first_author` | words | First author |
| `year` | whole numbers | Year of publication |
| `place` | words | Where people were counted |
| `country` | words | The country that the place is in |
| `region` | words | Europe, East Asia or elsewhere |
| `counted_in` | words | The year, or the years, for which people were counted. NR where the text that was read does not say |
| `who` | words | Which part of the population was counted |
| `how_found` | words | How the people were found |
| `people` | whole numbers | How many people with CMT were found |
| `per_100000` | numbers | People with CMT of any type for every 100,000 inhabitants, as printed, or worked out from what the paper prints, for example without the people who have liability to pressure palsies (HNPP). The notes say so |
| `low` | numbers | The lower end of the 95% range, where one is printed |
| `high` | numbers | The upper end |
| `used` | words | yes if it is one of the counts behind summaries/HOW_MANY.md |
| `why_not` | words | Why it is not. NR where it is used |
| `read_from` | words | abstract, full text, or the full text of another paper that cites it |
| `quote` | words | Words copied from the paper, so that the passage can be found. Cells of a table in the paper are joined with semicolons |
| `notes` | words | Doubts, contradictions in the paper, and anything else needed to read the row |

## `data/sources.csv`

One row is one paper that was used, and how much of it was read. Read from the papers. 95 rows.

| Column | Holds | Meaning |
|---|---|---|
| `source_id` | words | The paper: its PubMed Central ID, or its PubMed ID where it has none |
| `pmcid` | words | PubMed Central ID |
| `pmid` | words | PubMed ID |
| `doi` | words | DOI |
| `year` | whole numbers | Year of publication |
| `journal` | words | Journal |
| `first_author` | words | First author |
| `title` | words | Title of the paper |
| `design` | words | case report, family study, cohort, diagnostic yield or review |
| `individuals_reported` | whole numbers | How many NEFL carriers the paper itself reports |
| `individuals_extracted` | whole numbers | How many people from this paper have a row in individuals.csv |
| `why_numbers_differ` | words | Why that is not the number that the paper reports, for papers with people described one by one |
| `cohort_only_data` | words | Results that the paper gives only for the group |
| `full_text_source` | words | Where the full text came from |
| `supplement` | words | What was done with the supplementary files |
| `license` | words | The license, or the text-mining notice, that allows its use here |
| `screening_decision` | words | What was decided from the title and abstract in the first search: include or maybe, or exclude for seven papers that the second and the third search brought back. NR for papers that only the second search found |
| `notes` | words | Doubts, contradictions in the paper, and anything else needed to read the row |
| `country` | words | Where its patients come from |
| `country_from` | words | Where that is known from: the paper or the authors' addresses |
| `centre` | words | Hospital or institute, city and country: where the paper says that the patients were seen or tested, or else the address of the corresponding author, or of the first author where none is marked. Every place has the same name in all papers |
| `centre_from` | words | Where that is known from: paper, or author's address |
| `found_in` | words | first, second or third search |

## `data/duplicates.csv`

One row is one comparison: are these rows the same person. Read from the papers. 20 rows.

| Column | Holds | Meaning |
|---|---|---|
| `pair` | whole numbers | Number of the comparison |
| `papers` | words | The papers compared |
| `variants` | words | The NEFL change that both sides carry |
| `first_records` | words | The rows on one side |
| `second_records` | words | The rows on the other side |
| `verdict` | words | same person, different people, cannot tell, or cannot tell, probably the same person |
| `confidence` | words | How sure the judgment is: high, medium or low |
| `judged` | words | twice where two readings judged it without seeing each other, once where one did |
| `evidence` | words | What the papers say |
| `what_would_settle_it` | words | What would decide it |

## `data/quote_places.csv`

One row is one quote, with the place in the paper where it stands and a link that opens the paper there. Worked out by script. 780 rows.

| Column | Holds | Meaning |
|---|---|---|
| `source_id` | words | The paper that the quote is from. Links to sources.csv, or to models_and_therapies.csv for a laboratory study of which only the abstract was read |
| `quote` | words | The quote, exactly as it stands in the other tables. Match on source_id and quote |
| `place` | words | Where it stands: a table, a section of the text, the abstract or a supplementary file |
| `link` | words | Opens the paper there. Where the part after # has :~:text= in it, a current browser also scrolls to the quoted words and highlights them. The words of a supplementary file cannot be opened that way, so those links lead to the list of files |

## `screening/not-included.csv`

One row is one paper about people with NEFL changes, or about a group that was tested for them, that could not be used, and why. Read from the papers. 78 rows.

| Column | Holds | Meaning |
|---|---|---|
| `id` | words | The paper: its PubMed Central ID, its PubMed ID or another key. The pmid column links it to screened.csv, which uses the PubMed ID for some of them |
| `pmcid` | words | PubMed Central ID |
| `pmid` | words | PubMed ID |
| `doi` | words | DOI |
| `year` | whole numbers | Year of publication |
| `first_author` | words | First author |
| `journal` | words | Journal |
| `title` | words | Title of the paper |
| `centre` | words | Hospital or institute, city and country: the address of the first author, from PubMed or the journal. NR where none was found |
| `centre_from` | words | author's address, or NR |
| `status` | words | subscription only, excluded on rights grounds, supplement not reached, preprint or thesis, or not online |
| `nefl_people` | words | What its abstract or another paper says about the people in it. none: a group was tested for NEFL, and nobody had a change |
| `nefl_changes` | words | The NEFL changes in it, where known |
| `changes_named_in` | words | Where that is known from |
| `note` | words | Anything else |

## `screening/second-search.csv`

One row is one paper that a later search turned up, and what became of it. A record of the work. 70 rows.

| Column | Holds | Meaning |
|---|---|---|
| `id` | words | The paper: its PubMed Central ID or its PubMed ID |
| `pmid` | words | PubMed ID |
| `doi` | words | DOI |
| `year` | whole numbers | Year of publication |
| `first_author` | words | First author |
| `title` | words | Title of the paper |
| `found_by` | words | How it was found |
| `result` | words | people added, counts added, change listed, frequency added, laboratory entry added, cannot be used, or not used |
| `reason` | words | Why |

## `screening/variant_mentions.csv`

One row is one NEFL change that one paper reports or lists, where its people have no rows here. Read from the papers. 115 rows.

| Column | Holds | Meaning |
|---|---|---|
| `variant_id` | words | The NEFL change. Links to variants.csv |
| `source_id` | words | The paper |
| `pmid` | words | PubMed ID |
| `doi` | words | DOI |
| `year` | whole numbers | Year of publication |
| `first_author` | words | First author |
| `kind` | words | people not readable here (the paper describes people but could not be used), or counted or named only |
| `variant_as_printed` | words | The change as printed |
| `people` | whole numbers | How many people, where it says |
| `families` | whole numbers | How many families, where it says |
| `known_from` | words | full text, abstract, title, supplementary data, or another source |
| `note` | words | Anything else |

## `screening/screened.csv`

One row is one paper of the first search, with the decision on its title and abstract. A record of the work. 621 rows.

| Column | Holds | Meaning |
|---|---|---|
| `id` | words | The paper: its PubMed Central ID or its PubMed ID |
| `decision` | words | include, maybe or exclude |
| `first_decision` | words | What was decided at first. Nine papers that were excluded then were included later |
| `reason` | words | Why it was left out. protocol/SCREENING.md explains the words. For the nine papers that were included later: found_in_full_text, or tested_for_nefl where the abstract tells of a group in which nobody had a change |
| `confidence` | words | How sure the decision was |
| `note` | words | Anything else |
| `batch` | words | Which batch it was screened in |
| `pmcid` | words | PubMed Central ID |
| `pmid` | words | PubMed ID |
| `year` | whole numbers | Year of publication |
| `title` | words | Title of the paper |
| `journal` | words | Journal |
| `oa` | words | Y where Europe PMC marks it open access |
| `inEPMC` | words | Y where Europe PMC holds its full text |
| `doi` | words | DOI |

## `screening/second-screen.csv`

One row is one of the 62 papers of the first search that were screened a second time, without sight of the first decision. A record of the work. 62 rows.

| Column | Holds | Meaning |
|---|---|---|
| `id` | words | The paper: its PubMed Central ID or its PubMed ID |
| `first_decision` | words | The first decision: include, maybe or exclude |
| `second_decision` | words | The second decision |
| `reason` | words | Why, at the second time |
| `confidence` | words | How sure the second decision was |
| `note` | words | Anything else |

## `accuracy/third-reading.csv`

One row is one kind of difference that the third reading found, or the second reading of the pictures, and what was done. A record of the work. 19 rows.

| Column | Holds | Meaning |
|---|---|---|
| `source_id` | words | The papers concerned |
| `difference` | words | What the third reading found |
| `decision` | words | What was changed, after looking at the paper |

## `accuracy/list-n98s.csv`

One row is one line of the checking list for N98S: what is recorded on a person with this change, beside the words of the paper. Worked out by script. 240 rows.

| Column | Holds | Meaning |
|---|---|---|
| `line` | whole numbers | Its number, as on the web page and on paper |
| `record_id` | words | The person: the paper's ID plus a number. Links to individuals.csv |
| `person` | words | The paper, and what it calls the person |
| `heading` | words | Where the words are cells of a table: the headings of these cells, joined with semicolons. Empty where the words are a sentence |
| `words` | words | The words of the paper. Cells of a table are joined with semicolons. Empty where no paper says it, because it comes from comparing two of them |
| `note` | words | What the paper says of a sign or a short form in these words |
| `recorded` | words | What the tables here say, worked out from analysis.csv. "Left open" means that the paper does not say it, so the tables hold nothing there |
| `why` | words | The reason, where the value needed a judgment |
| `columns` | words | The columns of analysis.csv that rest on these words |
| `place` | words | Where the words stand: a table, a section of the text, the abstract or a supplementary file |
| `link` | words | Opens the paper there |

## `accuracy/list-everyone.csv`

One row is one line of the page that shows one person at a time: what is recorded on a person, beside the words of the paper. Worked out by script. 1,881 rows.

| Column | Holds | Meaning |
|---|---|---|
| `line` | whole numbers | Its number among the lines of this person, as on the page |
| `record_id` | words | The person: the paper's ID plus a number. Links to individuals.csv |
| `person` | words | The paper, and what it calls the person |
| `heading` | words | Where the words are cells of a table: the headings of these cells, joined with semicolons. Empty where the words are a sentence |
| `words` | words | The words of the paper. Cells of a table are joined with semicolons. Empty where no paper says it, because it comes from comparing two of them |
| `note` | words | What the paper says of a sign or a short form in these words |
| `recorded` | words | What the tables here say, worked out from analysis.csv. "Left open" means that the paper does not say it, so the tables hold nothing there |
| `why` | words | The reason, where the value needed a judgment |
| `columns` | words | The columns of analysis.csv that rest on these words |
| `place` | words | Where the words stand: a table, a section of the text, the abstract or a supplementary file |
| `link` | words | Opens the paper there |

## `accuracy/adjudication-log.csv`

One row is one difference between the first two readings, and how it was settled. A record of the work. 745 rows.

| Column | Holds | Meaning |
|---|---|---|
| `round` | whole numbers | Which batch of papers: 2, 3, 5 or 6. The first was the pilot, and the papers of the fourth were removed in version 0.10.0 |
| `record_id` | words | The person: the paper's ID plus a number. Links to individuals.csv |
| `field` | words | The column that differed |
| `pass_a` | words | What the first reading had |
| `pass_b` | words | What the second reading had |
| `kept` | words | What was kept |
| `why` | words | Why |
