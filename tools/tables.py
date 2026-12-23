"""What one row and every column means, in every table. make_datapackage.py turns this into datapackage.json and SCHEMA.md, and
make_workbook.py into the guide in the Excel file. A column with no meaning here stops the build."""

READ, LOOKED_UP, WORKED_OUT, LOG = 'Read from the papers', 'Looked up', 'Worked out by script', 'A record of the work'

# Columns that mean the same wherever they appear. A table can say something more exact below.
COMMON = {
    'record_id': "The person: the paper's ID plus a number. Links to individuals.csv",
    'source_id': 'The paper: its PubMed Central ID, or its PubMed ID where it has none. Links to sources.csv',
    'family_key': 'The family: the paper\'s ID plus F and a number. Links to families.csv',
    'variant_id': 'The NEFL change. Links to variants.csv',
    'quote': 'Words copied from the paper, so that the passage can be found. Cells of a table in the paper are joined with semicolons',
    'notes': 'Doubts, contradictions in the paper, and anything else needed to read the row',
    'pmid': 'PubMed ID', 'pmcid': 'PubMed Central ID', 'doi': 'DOI', 'year': 'Year of publication', 'first_author': 'First author',
    'journal': 'Journal', 'title': 'Title of the paper',
    'sex': 'male, female or NR', 'zygosity': 'heterozygous, homozygous or NR. Filled only where the paper says so',
    'second_variant_id': 'A second NEFL change in the same person',
    'other_genetic_findings': 'Reported changes in other genes that the paper treats as relevant for this person',
    'age_at_exam_years': 'Age when examined',
    'clinvar_class': "ClinVar's class for the change, read on 2026-12-23. NR for one change that could not be looked up, because the paper prints a DNA change that is not possible",
    'clinvar_review_status': 'How well supported that class is, in ClinVar\'s words. "Criteria provided, multiple submitters, no conflicts" is two stars',
    'codon': 'Position in the protein, 1 to 543',
    'consequence': 'missense, nonsense (a stop), frameshift, in-frame deletion or splice site',
    'protein_region': 'head (1 to 92), rod (93 to 396) or tail (397 to 543)',
}

STUDY = 'at the nerve study used. The mean where the paper prints several numbers, for example left and right. absent means that no response could be recorded, also where the paper says so only of all nerves, all sensory nerves or the legs'
SIGN = 'yes, no, conflicting, or NR where the paper does not say'

# name: (what one row is, how it was filled, {column: meaning})
TABLES = {
'data/analysis.csv': ('one person, with values grouped so that papers can be compared. Start here for statistics', WORKED_OUT, {
    'paper': 'First author and year',
    'family_key': 'The family. Links to families.csv. People of one family share genes, so count families where that matters',
    'count_this_person': 'no for a row that repeats a person who already has a row. Keep only yes to count people once',
    'possible_repeat': 'yes where the person may also appear in another row, and the papers do not settle it',
    'affected': 'no for carriers whom the paper calls asymptomatic or healthy',
    'protein_change': 'Short name of the protein change', 'dna_change': 'DNA change on NM_006158.5',
    'inheritance_group': 'dominant, recessive, de novo, isolated case and so on, as the paper says it of this person. tools/maps/analysis_groups.csv has the wording behind each group',
    'family_de_novo': 'Whether the change is new in the family, from families.csv: yes, assumed, from a mosaic parent, or NR',
    'country': 'Country of the person, or of the paper\'s patients where the paper names none for the person',
    'country_known_from': "person, paper, or authors' addresses where the paper names no country at all",
    'onset_group': 'Age when the disease began, in bands: under 2, 2 to 9, 10 to 19, 20 or over, or childhood or adolescence where no age is given',
    'onset_min_years': 'Youngest age that the paper\'s words allow. The same as the oldest where the paper prints one number',
    'onset_max_years': 'Oldest age that the paper\'s words allow. "Second decade" becomes 10 and 19, never 15',
    'years_from_onset_to_exam': 'Age when examined minus age when it began, where both are numbers',
    'disease': 'The standard name closest to what the paper calls the disease, from tools/maps/disease_map.csv. NR for a person without signs', 'disease_id': 'Its number in OMIM, for the three names that OMIM has for disease from NEFL changes, or in the Mondo disease list',
    'neuropathy_group': 'axonal, demyelinating, intermediate or mixed, as the paper calls it',
    'nerve_studies': 'How many times the paper gives nerve results for the person',
    'nerve_study_used': 'Which of them the next seven columns come from: the one with the most of the six results, and the earliest of those',
    'age_at_nerve_study_years': 'Age at that nerve study',
    'median_motor_velocity_m_s': f'Median nerve, motor velocity in m/s, {STUDY}',
    'median_cmap_mv': f'Median nerve, size of the motor response (CMAP) in mV, {STUDY}',
    'ulnar_motor_velocity_m_s': f'Ulnar nerve, motor velocity in m/s, {STUDY}',
    'ulnar_cmap_mv': f'Ulnar nerve, size of the motor response (CMAP) in mV, {STUDY}',
    'peroneal_cmap_mv': f'Peroneal nerve, size of the motor response (CMAP) in mV, {STUDY}',
    'sural_snap_uv': f'Sural nerve, size of the sensory response (SNAP) in µV, {STUDY}. normal where the paper gives that word and no number',
    'cmtns': 'CMT Neuropathy Score, 0 to 36, where higher is worse. Version 2 where the paper gives both',
    'cmtns_version': 'Which version the score is: CMTNS (the first) or CMTNSv2. They are not the same scale',
    'fds': 'Functional Disability Scale, 0 to 8, where higher is worse',
    'other_scores': 'Any other severity score, with its name',
    'walking': 'How the person walks: without an aid, with braces, with an aid, aid not stated, or wheelchair or bed. From walking.csv', 'walking_age_years': 'Age at which that was so',
    'distal_arm_weakness': 'Weakness in the hands: none, grade 4, below grade 4, or reaches the upper arm or thigh. The weakest muscle decides. From strength.csv',
    'distal_leg_weakness': 'Weakness at the ankles and in the feet, in the same steps. From strength.csv',
    'muscle_mri': 'yes where imaging.csv has results for the person', 'biopsy': 'yes where biopsies.csv has a result for the person',
    'hearing_loss': f'Hearing loss: {SIGN}', 'pes_cavus': f'High-arched feet: {SIGN}', 'scoliosis': f'Curved spine: {SIGN}', 'tremor': f'Tremor: {SIGN}',
    'ataxia': f'Ataxia of any kind. Most papers do not say which: {SIGN}', 'romberg_sign': f'Loses balance with the eyes closed (Romberg test), which points to lost position sense: {SIGN}', 'pyramidal_signs': f'Upper motor neuron signs, such as spasticity or a Babinski sign: {SIGN}',
    'sensory_ataxia': 'yes where the paper calls the ataxia sensory or peripheral. NR where it does not say', 'cerebellar_signs': f'Signs of cerebellar disease on examination, in those words: {SIGN}',
    'brain_mri': 'What the paper says of a brain MRI: normal, cerebellar atrophy, small vessel disease, mild white matter lesions, not done, or NR',
    'cerebellar_atrophy': 'Cerebellar atrophy on that MRI: yes, no where the MRI is reported without it, or NR where none is reported', 'cognitive_or_learning_problem': f'Cognitive or learning problem: {SIGN}',
    'motor_delay': f'Late motor milestones, such as walking: {SIGN}', 'loss_of_ambulation': f'Can no longer walk, or never could: {SIGN}. walking has more',
    'facial_weakness': f'Weak face muscles: {SIGN}', 'vibration_sense_reduced': f'Feels a tuning fork less than normal, most often in the feet: {SIGN}',
    'knee_reflexes': 'Tendon reflex at the knee: absent, reduced, normal, brisk or NR. The weaker side decides. What a paper says of all reflexes, or of those in the legs, counts where it does not name the knee', 'ankle_reflexes': 'Tendon reflex at the ankle, in the same words'}),
'data/individuals.csv': ('one person as one paper reports them', READ, {
    'record_id': "The person: the paper's ID plus a number", 'family_id': "The paper's own label for the family", 'individual_label': "The paper's own label for the person",
    'proband': 'Whether the person was the first of the family to be studied: yes, no or NR', 'relationship': 'Relationship to another person in the paper',
    'consanguinity': 'Whether the parents are related, as printed', 'inheritance_reported': 'Inheritance, as stated for this person or family',
    'variant_classification_reported': "The paper's own class for the change, as printed",
    'classification_normalised': 'That class in one of six words, from tools/maps/classification_map.csv',
    'affected': 'no for carriers whom the paper calls asymptomatic or healthy', 'country': 'Country, only where the paper gives it for this person or family',
    'ancestry': 'Ancestry, as printed', 'age_at_onset_years': 'Age when the disease began, where a number is printed',
    'onset_text': 'Age when the disease began, where only words or a range are printed', 'age_at_last_followup_years': 'Age at the last follow-up',
    'first_symptom': 'First symptom, as printed', 'phenotype_reported': "The paper's own name for the disease or picture",
    'neuropathy_type_reported': 'Axonal, demyelinating or intermediate, in the paper\'s words', 'ambulation': 'Walking, as printed',
    'features': 'Other findings, separated by semicolons. To count signs, use phenotypes.csv', 'cns_involvement': 'Findings in the brain or spinal cord',
    'hearing_loss': 'Hearing, as printed', 'deceased_age': 'Age at death',
    'adjudication': 'How each difference was settled. "Pass A" and "pass B" are the first two readings',
    'verified': 'Whether a person has checked the row against the paper',
    'duplicate_of': 'The row that counts for this person where it is another one, or a note that the person may be the same as someone else here. duplicates.csv has the evidence. NR means that nothing suggests a repeat',
    'core_fields_agreement': 'Whether the first two readings agreed on the main columns: both passes, or adjudicated where a difference was settled. NR for the people of two papers, where it was not worked out'}),
'data/families.csv': ('one family. A person whose relatives are not described is a family of one', READ, {
    'family_key': "The family: the paper's ID plus F and a number", 'source_id': 'The paper. Links to sources.csv', 'also_reported_in': 'Other papers with people of this family',
    'family_label': "The paper's own label for the family", 'people': 'How many of its members have a row in individuals.csv',
    'affected_carriers': 'Of those, how many are affected', 'unaffected_carriers': 'Of those, how many carry the change without signs',
    'affected_carriers_in_paper': 'How many affected carriers the paper counts, where it counts more than it describes',
    'unaffected_relatives_without_variant': 'How many healthy relatives were tested and do not carry the change, where the paper says so',
    'de_novo': 'Whether the change is new in the family: yes (the paper says so), assumed, from a mosaic parent, or NR',
    'de_novo_quote': "The paper's words for that",
    'segregation': 'Whether the change goes with the disease in the family: yes (the paper says so), affected relatives carry it, no, unclear, not tested, or NR',
    'segregation_quote': "The paper's words for that",
    'shared_ancestor': 'Whether the families with this change in the paper have it from one shared ancestor: likely (the authors think so for most of these families), no (the DNA around the gene differs between them), or NR',
    'shared_ancestor_quote': "The paper's words for that"}),
'data/phenotypes.csv': ('one sign or symptom of one person, as a term of the Human Phenotype Ontology (HPO)', WORKED_OUT, {
    'hpo_id': 'HPO term', 'hpo_label': 'Name of the term, release 2026-12-09. HPO keeps sensory ataxia apart from Ataxia. Most papers do not say which kind they saw, and then Ataxia stands here', 'status': 'present, absent, or conflicting where one paper says both',
    'field': 'The column of individuals.csv that the wording came from, or walking.csv', 'wording': 'The wording there. tools/maps/phenotype_map.csv links wordings to terms'}),
'data/strength.csv': ('the strength of one muscle group of one person, on one side where the paper gives sides', READ, {
    'limb': 'arm or leg', 'part': 'The movement or muscles tested', 'side': 'left, right or NR',
    'scale': "MRC, 0 to 5 (the Medical Research Council's scale, where 5 is full strength), or steps based on MRC, where a paper sorts the grades into -, +, ++ and +++",
    'grade': 'The grade, as printed', 'weakness': 'Both scales in the same words: none, grade 4, below grade 4, or reaches the upper arm or thigh'}),
'data/walking.csv': ('one fact about how one person walks', READ, {
    'fact': 'how they walk (one row at most for each person), first steps, braces, an aid since, a wheelchair since, or foot or ankle surgery',
    'value': 'For how they walk: without an aid, with braces, with an aid (a cane, crutches, a walker or another person), aid not stated, or wheelchair or bed. The functional disability scale (FDS) gives the first for 0 to 3, the third for 4 to 6 and the last for 7 and 8. It does not say who wears braces',
    'age_years': 'Age at which this was so, as a number. For first steps, months are turned into years', 'age_as_printed': "The age in the paper's words",
    'known_from': 'FDS where it comes from that score, or words', 'as_printed': "The score, or the paper's words for this fact"}),
'data/electrophysiology.csv': ('one nerve finding of one person', READ, {
    'nerve': 'The nerve, or the group of nerves that the paper gives the result for', 'side': 'left, right or NR',
    'measure': 'What was measured: CMAP is the size of the motor response and SNAP the size of the sensory response', 'stimulation_site': 'Where the nerve was stimulated',
    'segment': 'The stretch of nerve measured', 'value': 'The number as printed, or the word the paper uses',
    'value_number': 'The value as a number. NR where the paper prints a word or a range', 'no_response': 'yes where the nerve was tested and gave no response',
    'unit': 'm/s, mV, µV or ms', 'age_at_study_years': 'Age at this nerve study. Where the paper gives only the years between two studies, the second age is worked out from them',
    'study_number': '1 for the first study of the person, 2 for the next, and so on. PMC8830812-24 and PMC8830812-29 have a second set of numbers at the same age with no label in the paper. It is 2 here, and may be the other side of the body',
    'agreement': 'Whether both of the first two readings recorded it, or it came from the third'}),
'data/scores.csv': ('one severity score of one person', READ, {
    'scale': 'Short name of the scale. "CMTPedS part" is one of the tests that make up the CMT Pediatric Scale', 'visit': 'Which visit, where the paper gives more than one',
    'value': 'The score. Higher is worse on every scale here', 'scale_as_printed': "The paper's own name for the scale"}),
'data/imaging.csv': ('one MRI result: the fat in one muscle, or the area of the sciatic nerve, at one level on one side. A script copied all of them from the supplement of PMC8830812', READ, {
    'scan_number': '1 for the first scan of the person, 2 for the second', 'age_at_scan_years': 'Age at that scan', 'body_part': 'thigh or calf',
    'level': 'Where along the thigh or calf', 'structure': 'The muscle or nerve', 'compartment': 'The group of muscles it belongs to', 'side': 'left or right',
    'measure': 'Fat grade (Goutallier, 0 for none to 4 for more fat than muscle), or cross-sectional area', 'value': 'The result', 'unit': 'grade or mm2',
    'table_in_paper': 'Which table of the supplement it comes from'}),
'data/biopsies.csv': ('one biopsy of one person', READ, {
    'tissue': 'nerve or muscle', 'site': 'Where it was taken', 'age_at_biopsy_years': 'Age at the biopsy', 'findings': 'What was found, in short'}),
'data/blood_tests.csv': ('one blood test of one person', READ, {
    'test': 'What was measured', 'value': 'The result as printed. NR where the paper only says that it was normal or raised', 'unit': 'Unit, as printed',
    'reference_as_printed': 'The normal range that the paper gives', 'raised': 'yes, no, or NR where the paper does not say', 'age_at_test_years': 'Age at the test'}),
'data/group_results.csv': ('one result that a paper gives only for a group of people, not for each of them', READ, {
    'source_id': 'The paper. Links to sources.csv, or to screening/not-included.csv where only the abstract was read', 'result_id': "The result: the paper's ID plus G and a number", 'read_from': 'full text, or abstract only where the paper could not be used',
    'group': 'Who is in the group', 'variants': 'The NEFL changes they carry, where the paper says', 'people': 'How many people the result covers',
    'people_listed_here': 'Whether the same people have their own rows in individuals.csv: yes, partly or no. Do not add the group to the people where it is not no',
    'measure': 'What was measured', 'statistic': 'mean, median, count, range, difference, correlation, or in words', 'value': 'The result', 'spread': 'The number after the ± sign, or the one the paper calls a spread',
    'spread_kind': 'What that number is: a standard deviation (SD), a standard error (SEM), or not explained in the paper', 'low': 'Lowest value', 'high': 'Highest value', 'unit': 'Unit'}),
'data/variants.csv': ('one NEFL change, on transcript NM_006158.5 and protein NP_006149.2. Every change that a person here carries, that a paper found here names, or that ClinVar lists as disease-causing', LOOKED_UP, {
    'variant_id': 'The change: NEFL plus the DNA change, or plus the protein change where the DNA change is not certain',
    'cdna_normalised': 'DNA change on NM_006158.5', 'protein_normalised': 'Protein change on NP_006149.2', 'protein_short': 'The same in one-letter code',
    'domain': 'Part of the protein: head (1 to 92), rod (93 to 396) or tail (397 to 543)', 'cdna_as_printed': 'DNA change as the papers print it',
    'protein_as_printed': 'Protein change as the papers print it', 'also_written_as': 'Older or other names, most often with positions counted one higher or lower',
    'consistent': 'Whether the printed DNA change gives the printed protein change', 'normalisation_note': 'How the change was matched to the transcript',
    'genomic_grch38': 'Position on genome build GRCh38. NEFL lies on the minus strand, so the letters are the opposite ones',
    'genomic_grch37': 'Position on genome build GRCh37 (hg19)', 'spdi': 'The change in SPDI notation, on GRCh38', 'dbsnp': 'dbSNP ID',
    'clinvar_id': 'ClinVar record', 'clinvar_submissions': 'How many laboratories or others submitted it to ClinVar',
    'gnomad_exomes_af': "Share of alleles that carry it among gnomAD's exomes (version 4), as dbSNP or EBI shows it. NR means that no figure was found, which does not prove that nobody carries it",
    'gnomad_exomes_alleles': 'How many times it was seen there: the number of alleles that carry it, not of all alleles read', 'gnomad_genomes_af': "The same share, among gnomAD's genomes", 'gnomad_genomes_alleles': 'How many times it was seen there',
    'other_frequencies': 'Frequencies from other population studies'}),
'data/variant_summary.csv': ('one NEFL change, with what every other table holds on it', WORKED_OUT, {
    'protein_change': 'Short name of the protein change', 'dna_change': 'DNA change on NM_006158.5',
    'why_listed': 'people here, second change of a person here, named in a paper, or ClinVar only', 'people': 'People here who carry it as their main change',
    'possible_repeats': 'How many of them may also be someone else here', 'families': 'Their families', 'affected': 'How many of the people are affected',
    'unaffected_carriers': 'How many carry it without signs', 'people_with_it_as_second_change': 'People who carry it beside another NEFL change',
    'families_de_novo': 'Families where the change is new, or assumed to be', 'families_segregation_shown': 'Families where the paper says that it goes with the disease',
    'papers_here': 'Papers with those people', 'papers_not_readable_here': 'Papers with people who carry it that could not be used',
    'papers_that_only_count_or_name_it': 'Papers that count or list it without describing anyone',
    'review_families_to_2016': 'Families in all papers up to July 2016, as counted by Horga and colleagues in 2017', 'review_people_to_2016': 'People in the same count',
    'mouse_studies': 'Papers with a mouse that has the change', 'patient_cell_studies': 'Papers with living cells from a patient', 'patient_tissue_studies': 'Papers that studied tissue from a biopsy of a patient',
    'cell_and_protein_studies': 'Papers that made the altered protein in cells or in a tube', 'interventions_tested': 'What those studies tested to undo its effect'}),
'data/variant_literature.csv': ('one NEFL change in one publication', WORKED_OUT, {
    'protein_change': 'Short name of the protein change',
    'kind': 'What the publication holds: people here; people, paper not readable here; second change of a person here; counted or named only; counted in a review; or laboratory study',
    'source_id': 'The publication', 'people': 'How many people, where it says', 'families': 'How many families, where it says',
    'variant_as_printed': 'The change as the publication prints it', 'note': 'How this is known, and anything else worth knowing'}),
'data/published_counts.csv': ('one NEFL change, as counted by Horga and colleagues in 2017 in everything published up to July 2016', READ, {
    'protein_short': 'Short name of the protein change', 'variant_as_printed': 'The change as the review prints it', 'families': 'Families with more than one affected member, and people without affected relatives, together',
    'people_in_families': 'Affected people in families', 'people_without_affected_relatives': 'People with no affected relative', 'new_changes': 'How many of those were shown to be new (de novo)',
    'counted_by': 'Who counted', 'counted_from': 'What they counted'}),
'data/models_and_therapies.csv': ('one laboratory study of one NEFL change', READ, {
    'study_row_id': 'The row: PubMed ID, change and a word for the model', 'variant_id': 'The NEFL change, or NR where the study is not about one change', 'protein': 'Protein change on NP_006149.2',
    'variant_as_printed': 'The change as the paper prints it. Mouse and rat proteins count one higher from about position 268', 'study_kind': 'mouse model, zebrafish model, patient cells, patient tissue, cell assay or protein assay',
    'model': 'What was studied', 'intervention_tested': 'What was tested to undo the effect of the change, or none', 'evidence_source': 'full text with its ID, or abstract where only that was read', 'license': 'The licence or the text-mining notice that the paper is under. Where none was found, only its abstract was used',
    'variant_named_in': 'same: the text that was read names it. Otherwise the review or the full paper that names it, with its words'}),
'data/cohorts.csv': ('one group of people who were tested, and how many of them had an NEFL change', READ, {
    'source_id': 'The paper. Links to sources.csv, or to screening/not-included.csv where only the abstract was read', 'cohort_id': "The group: the paper's ID plus C and a number", 'read_from': 'full text, or abstract only where the paper could not be used', 'country': 'Where the people come from',
    'country_from': "Where that is known from: the paper, its abstract, or the authors' addresses", 'centre': 'Hospital or laboratory', 'period': 'When they were seen or tested',
    'condition': 'What they were tested for', 'who_was_tested': 'Who they were', 'ruled_out_first': 'What had been ruled out before this test, so that people with it are not in the group. A share is higher than it would be among everyone with the condition where a common cause was ruled out', 'age_group': 'children, adults, all ages or NR', 'method': 'How they were tested',
    'kind_of_count': 'screened: everyone counted was tested for NEFL, in some groups after commoner causes had been ruled out (see ruled_out_first), so a share can be worked out. screened unless solved: everyone was tested for NEFL except people in whom another cause was found first, and those people are in the count, so a share can be worked out here too. partly screened: some were not tested for it, or it is not clear. solved only: only people with a known genetic cause are counted. chosen for NEFL: picked because they have a change. not given: the paper does not say how many',
    'n_tested': 'How many were tested or counted', 'n_tested_unit': 'people, index patients or families', 'n_solved': 'How many got a genetic diagnosis of any kind',
    'n_nefl': 'How many had an NEFL change that the authors hold responsible', 'n_nefl_unit': 'people, index patients or families', 'n_nefl_uncertain': 'How many more had an NEFL change of uncertain meaning',
    'nefl_variants': 'The changes found', 'overlaps_with': 'Other papers that may include some of the same people. Do not add these groups together',
    'quote_tested': 'The words behind the number tested. NR where only the abstract was read, or no number is given', 'quote_nefl': 'The words behind the number with an NEFL change. NR where only the abstract was read'}),
'data/sources.csv': ('one paper that was used, and how much of it was read', READ, {
    'source_id': 'The paper: its PubMed Central ID, or its PubMed ID where it has none', 'design': 'case report, family study, cohort, diagnostic yield or review',
    'country': 'Where its patients come from', 'country_from': "Where that is known from: the paper or the authors' addresses", 'individuals_reported': 'How many NEFL carriers the paper itself reports',
    'individuals_extracted': 'How many of them have a row in individuals.csv', 'cohort_only_data': 'Results that the paper gives only for the group',
    'full_text_source': 'Where the full text came from', 'supplement': 'What was done with the supplementary files', 'license': 'The licence, or the text-mining notice, that allows its use here',
    'found_in': 'first search or second search', 'screening_decision': 'What was decided from the title and abstract in the first search: include or maybe, or exclude for three papers that the second search brought back. NR for papers that only the second search found'}),
'data/duplicates.csv': ('one comparison: are these rows the same person', READ, {
    'pair': 'Number of the comparison', 'papers': 'The papers compared', 'variants': 'The NEFL change that both sides carry', 'first_records': 'The rows on one side', 'second_records': 'The rows on the other side',
    'verdict': 'same person, different people, cannot tell, or cannot tell, probably the same person', 'confidence': 'How sure the judgement is: high, medium or low',
    'judged': 'twice where two readings judged it without seeing each other, once where one did', 'evidence': 'What the papers say', 'what_would_settle_it': 'What would decide it'}),
'data/quote_places.csv': ('one quote, with the place in the paper where it stands and a link that opens the paper there', WORKED_OUT, {
    'source_id': 'The paper that the quote is from. Links to sources.csv, or to models_and_therapies.csv for a laboratory study of which only the abstract was read', 'quote': 'The quote, exactly as it stands in the other tables. Match on source_id and quote',
    'place': 'Where it stands: a table, a section of the text, the abstract or a supplementary file',
    'link': 'Opens the paper there. Where the part after # has :~:text= in it, a current browser also scrolls to the quoted words and highlights them. The words of a supplementary file cannot be opened that way, so those links lead to the list of files'}),
'screening/not-included.csv': ('one paper about people with NEFL changes that could not be used, and why', READ, {
    'id': 'The paper: its PubMed Central ID, its PubMed ID or another key. The pmid column links it to screened.csv, which uses the PubMed ID for some of them', 'status': 'subscription only, excluded on rights grounds, supplement not reached, preprint or thesis, or not online',
    'nefl_people': 'What its abstract or another paper says about the people in it', 'nefl_changes': 'The NEFL changes in it, where known', 'changes_named_in': 'Where that is known from', 'note': 'Anything else'}),
'screening/second-search.csv': ('one paper that the second search turned up, and what became of it', LOG, {
    'id': 'The paper: its PubMed Central ID or its PubMed ID', 'found_by': 'How it was found', 'result': 'people added, counts added, change listed, frequency added, cannot be used, or not used', 'reason': 'Why'}),
'screening/variant_mentions.csv': ('one NEFL change that one paper reports or lists, where its people have no rows here', READ, {
    'source_id': 'The paper', 'kind': 'people not readable here (the paper describes people but could not be used), or counted or named only', 'variant_as_printed': 'The change as printed',
    'people': 'How many people, where it says', 'families': 'How many families, where it says', 'known_from': 'full text, abstract, title, supplementary data, or another source', 'note': 'Anything else'}),
'screening/screened.csv': ('one paper of the first search, with the decision on its title and abstract', LOG, {
    'id': 'The paper: its PubMed Central ID or its PubMed ID', 'decision': 'include, maybe or exclude', 'first_decision': 'What was decided at first. Three papers that were excluded then were included after their full text or supplement had been read', 'reason': 'Why it was left out. protocol/SCREENING.md explains the words',
    'confidence': 'How sure the decision was', 'note': 'Anything else', 'batch': 'Which batch it was screened in', 'oa': 'Y where Europe PMC marks it open access', 'inEPMC': 'Y where Europe PMC holds its full text'}),
'screening/second-screen.csv': ('one of the 62 papers of the first search that were screened a second time, without sight of the first decision', LOG, {
    'id': 'The paper: its PubMed Central ID or its PubMed ID', 'first_decision': 'The first decision: include, maybe or exclude', 'second_decision': 'The second decision', 'reason': 'Why, at the second time', 'confidence': 'How sure the second decision was', 'note': 'Anything else'}),
'accuracy/third-reading.csv': ('one kind of difference that the third reading found, and what was done', LOG, {
    'source_id': 'The papers concerned', 'difference': 'What the third reading found', 'decision': 'What was changed, after looking at the paper'}),
'accuracy/adjudication-log.csv': ('one difference between the first two readings, and how it was settled', LOG, {
    'round': 'Which batch of papers: 2, 3, 5 or 6. The first was the pilot, and the papers of the fourth were removed in version 0.10.0', 'field': 'The column that differed', 'pass_a': 'What the first reading had', 'pass_b': 'What the second reading had', 'kept': 'What was kept', 'why': 'Why'}),
}
