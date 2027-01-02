"""Write docs/new-patient.xlsx: a form for anyone who writes up a person with an NEFL change.

Run after make_analysis.py. Needs openpyxl. It asks for what the tables here hold, in the same words, so that a new person can be set beside the
people here. The last columns of the form say where each fact would go, and for how many of the people here it is known.
"""
import collections, os
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.worksheet.properties import PageSetupProperties
from common import ROOT, counted, data
from make_summaries import people_here

FILE, PEOPLE = 'docs/new-patient.xlsx', [f'Person {i}' for i in range(1, 7)]
HEAD, PART, WRAP = PatternFill('solid', fgColor='1D5FB4'), PatternFill('solid', fgColor='E3EAF1'), Alignment(wrap_text=True, vertical='top')
LINE = Border(**{side: Side(style='thin', color='C5D0DB') for side in ('left', 'right', 'top', 'bottom')})
PLAIN, BOLD, GREY, WHITE, TITLE = (Font(name='Calibri', **how) for how in ({'size': 11}, {'size': 11, 'bold': True}, {'size': 11, 'color': '56636F'}, {'size': 11, 'bold': True, 'color': 'FFFFFF'}, {'size': 14, 'bold': True}))
REFLEX = 'absent, reduced, normal, brisk, not examined'
# What to write, how to write it, the words to choose from, and the table and column that hold it here. A row with one item is a heading.
QUESTIONS = [
    ('Who',),
    ('Label', 'P1 or II-3, for example. Never a name', '', 'individuals.individual_label'),
    ('Related to the first person how?', 'Such as: father’s sister of P1. For the first person: first', '', 'individuals.relationship'),
    ('Are the parents of this person related to each other?', 'Also when they are not', 'yes, no, not known', 'individuals.consanguinity'),
    ('Sex', '', 'female, male', 'individuals.sex'),
    ('Ancestry', 'As the person describes it', '', 'individuals.ancestry'),
    ('Country', 'Where the person was seen', '', 'individuals.country'),
    ('In an earlier paper?', 'The PubMed number of each earlier paper about this person or family, or: no', '', 'individuals.duplicate_of'),
    ('The gene change',),
    ('NEFL change in the DNA', 'On NM_006158.5, such as c.293A>G', '', 'individuals.variant_id'),
    ('NEFL change in the protein', 'On NP_006149.2, such as p.Asn98Ser', '', 'variants.protein_normalised'),
    ('One or two copies changed', 'Also when it is one', 'one copy (heterozygous), both copies with the same change (homozygous), both copies with different changes, one copy in some cells only (mosaic)', 'individuals.zygosity'),
    ('Other changes that may matter', 'Gene and change, also a second one in NEFL, or: none found', '', 'individuals.other_genetic_findings'),
    ('How it was found', 'Which other genes were read tells others what was ruled out', 'one gene, gene panel, exome, genome', ''),
    ('The family',),
    ('New in this person (de novo)?', 'How sure this is depends on which parents were tested', 'yes: both parents were tested, perhaps: only one parent was tested, assumed: no parent was tested, no: the mother carries it, no: the father carries it, no: another relative carries it, a parent carries it in some cells only (mosaic), not known', 'families.de_novo'),
    ('If it is new: did tests confirm the parents?', 'Whether tests show that they are the father and the mother. The rules for classifying a change ask for this, and few papers say it', 'yes, no, not known', 'families.parents_confirmed'),
    ('Relatives, once for each family, in the column of the first person',),
    ('Relatives with the disease who carry it', 'How many were tested and carry it. Do not count the first person', '', 'families.affected_relatives_with_it'),
    ('Relatives with the disease who do not carry it', 'How many were tested. One is enough to cast doubt on a change', '', 'families.affected_relatives_without_it'),
    ('Relatives with the disease who were not tested', 'How many', '', 'family_trees.tested'),
    ('Relatives without the disease who carry it', 'How many, and the age of each', '', 'families.unaffected_carriers'),
    ('Relatives without the disease who do not carry it', 'How many', '', 'families.unaffected_relatives_without_variant'),
    ('How it went',),
    ('Does the person have the disease?', 'A carrier without signs is worth describing too', 'yes, no', 'individuals.affected'),
    ('Age when it began', 'In years, as a number. Six months is 0.5', '', 'individuals.age_at_onset_years'),
    ('What came first', 'In the words of the person or the family', '', 'individuals.first_symptom'),
    ('Age at the first steps', 'In years. 14 months is 1.2', '', 'walking.fact'),
    ('Age when braces were first needed', 'In years, or: never', '', 'walking.fact'),
    ('Age when a cane, crutches or a walker was first needed', 'In years, or: never', '', 'walking.fact'),
    ('Age when a wheelchair was first needed', 'In years, or: never. Say whether all the time or only outdoors', '', 'walking.fact'),
    ('Surgery on the feet or ankles', 'What, and at what age, or: none', '', 'walking.fact'),
    ('What was found',),
    ('Age when examined', 'In years. If there were several visits, add the age to each result in the other sheets', '', 'individuals.age_at_exam_years'),
    ('How the person walks', 'At that age', 'without an aid, with braces, with an aid, wheelchair or bed', 'analysis.walking'),
    ('Knee reflexes', '', REFLEX, 'analysis.knee_reflexes'),
    ('Ankle reflexes', '', REFLEX, 'analysis.ankle_reflexes'),
    ('Type of nerve disease', 'The speed that it rests on goes in the sheet Nerve tests', 'demyelinating, intermediate, axonal, mixed, not known', 'individuals.neuropathy_type_reported'),
    ('Hearing', 'Also when it is normal. Say how it was tested', '', 'analysis.hearing_loss'),
    ('Brain and spinal cord', 'Muscle tone, coordination, learning and brain MRI. Also when all is normal, or: not examined', '', 'individuals.cns_involvement'),
    ('Name of the disease', 'What you call it, such as CMT2E or dominant intermediate CMT', '', 'individuals.phenotype_reported'),
]
COUNTED = {'variants.protein_normalised': 'individuals.variant_id'}   # known whenever the change in the DNA is
AGE = 'Age when these signs were looked for'
UNCOUNTED = 'individuals.individual_label', 'individuals.duplicate_of', 'individuals.relationship', 'walking.fact'   # a share of the people says nothing here
# Signs that papers speak of for at least five people here. Left out: the ones that the first sheet asks for in another way (reflexes, walking,
# hearing), and the ones that only say less than another sign on the list, such as muscle weakness.
SIGNS = {
    'Weakness': '0009027 0009053 0008994 0030237 0008959 0008997 0003547 0030319',
    'Wasting': '0008944 0009130 0007149',
    'Feeling': '0002495 0010831 0007328 0006937 0003401 0200042',
    'Walking and balance': '0003376 0002515 0002317 0002066 0002403 0002359 0009046',
    'Feet and spine': '0001761 0001765 0034397 0002650',
    'Brain and spinal cord': '0002070 0001337 0001260 0002061 0003487 0001252 0001270 0001249 0100543 0001328 0001272 0031910 0000009',
    'Nerves': '0012645'}
USUAL = [('median', 'motor nerve conduction velocity', 'm/s'), ('median', 'CMAP', 'mV'), ('ulnar', 'motor nerve conduction velocity', 'm/s'), ('ulnar', 'CMAP', 'mV'), ('peroneal', 'motor nerve conduction velocity', 'm/s'), ('peroneal', 'CMAP', 'mV'),
         ('tibial', 'motor nerve conduction velocity', 'm/s'), ('tibial', 'CMAP', 'mV'), ('median', 'sensory nerve conduction velocity', 'm/s'), ('median', 'SNAP', 'µV'), ('ulnar', 'SNAP', 'µV'), ('sural', 'SNAP', 'µV')]   # the tests that papers print most often
OTHER = [('CMT neuropathy score, second version (CMTNSv2)', 'the parts too, if you can', '0 to 36'), ('CMT examination score, second version (CMTESv2)', 'for when there are no nerve tests', '0 to 28'), ('CMT score for children (CMTPedS)', 'the parts too, if you can', '0 to 44'), ('CMT score for infants (CMTInfS)', 'for children up to age 4, the parts too if you can', ''), ('CMT functional outcome measure for adults (CMT-FOM)', 'the parts too, if you can', '0 to 100'), ('CMT Health Index (CMT-HI)', 'what the person reports', ''), ('Functional disability scale (FDS)', '', '0 to 8'),
         ('Walking test', 'which one, such as 6 minutes or 10 meters, and with or without an aid', 'meters or seconds'), ('Strength measured with a device', 'which movement, which side and which device', ''),
         ('Muscle strength', 'which movement, and which side', '0 to 5'), ('Neurofilament light in the blood', 'which test, and what is normal for that age', 'pg/mL'),
         ('Creatine kinase in the blood', 'what is normal there', 'U/L'), ('MRI of the leg muscles', 'which muscle, and how it was graded', ''), ('Fat in a leg muscle on MRI, measured', 'which muscle, and how it was measured', '%'), ('Biopsy of a nerve or a muscle', 'which one, and what was seen', '')]


def known(where):
    """For how many of the people here a column holds something, as a share."""
    where = COUNTED.get(where, where)
    if not where or where in UNCOUNTED or where.startswith(('families.', 'family_trees.')): return None
    table, column = where.split('.'); ids = {p['record_id'] for p in people_here()}
    return f"{100 * sum(r[column] != 'NR' for r in data(table) if r['record_id'] in ids) / len(ids):.0f}%"


def sheet(book, name, header, widths, rows):
    ws = book.create_sheet(name); ws.freeze_panes = 'C2'; ws.sheet_view.zoomScale = 110
    for j, (h, width) in enumerate(zip(header, widths), 1): ws.column_dimensions[get_column_letter(j)].width = width
    ws.append(header)
    for row in rows: ws.append([x or None for x in row] + [None] * (len(header) - len(row)))
    for i, cells in enumerate(ws.iter_rows(), 1):
        for c in cells: c.alignment, c.border = WRAP, LINE
        if i == 1:
            for c in cells: c.font, c.fill = WHITE, HEAD
    ws.print_title_rows, ws.page_setup.orientation = '1:1', 'landscape'; to_print(ws)
    return ws


def to_print(ws):
    """One page wide, and as many pages long as it takes."""
    ws.page_setup.fitToWidth, ws.page_setup.fitToHeight, ws.sheet_properties.pageSetUpPr = 1, 0, PageSetupProperties(fitToPage=True)


def choose(ws, words, *places):
    """A list to choose from, which still lets other words in. Excel allows 255 letters for such a list."""
    assert len(words) < 256, words
    rule = DataValidation(type='list', formula1=f'"{words.replace(", ", ",")}"', allow_blank=True, showErrorMessage=False)
    for place in places: rule.add(place)
    ws.add_data_validation(rule)


def build():
    people = people_here(); ids = {p['record_id'] for p in people}; book = Workbook(); start = book.active; start.title = 'Read me'; start.column_dimensions['A'].width = 92; to_print(start)
    for text, bold in [
            ('A form for a new person with an NEFL change', True), ('', False),
            (f'For anyone who writes up a patient. It asks for what CMT2E evidence holds on {len(people)} published people, in the same words. Publish it with your paper, and others can set your patient beside them.', False), ('', False),
            ('It stays on your computer. Nothing is sent anywhere, and this is not a registry.', True),
            ('Leave out names, dates of birth, addresses and hospital numbers. Which of these facts may be published is for the person to decide, and for the rules where you work.', False), ('', False),
            ('How to fill it in', True), ('Fill in what you have. Every fact helps, and nobody needs all of them.', False),
            ('If you looked for something and did not find it, say so. If you did not look, write "not examined". Most papers leave this out, and it cannot be worked out later.', False),
            ('Give the age with every result. If the person was examined again, use a free column in the sheets Person and Signs for the later visit, and write over its heading, such as: Person 1 at 30. In the other sheets add new rows with the new age. Only a few people have been described more than once, and a trial has to know how the disease changes with time.', False), ('', False),
            ('The sheets', True), ('Person: the gene change, the family, how the disease went and what was found. One column for each person.', False),
            ('Signs: what papers here report most often, with the names and numbers of the Human Phenotype Ontology.', False), ('Nerve tests: one row for each result. The first rows name the tests that papers print most often.', False),
            ('Other results: scores, strength, blood tests, MRI and biopsies, one row each.', False), ('', False),
            ('How others will find it', True), ('Put this file in the supplement of your paper, and name NEFL and CMT2E in the title or the abstract. Choose an open license such as CC BY if you can.', False), ('', False),
            ('If your paper is out already', True), ('Papers that could not be used here, for example because they are behind a subscription, are listed at https://jberon.github.io/cmt2e-evidence/#/papers. If yours is one of them, you can give its facts yourself: fill in only what it has already published, and send this file by email or through GitHub. Both ways are at https://jberon.github.io/cmt2e-evidence/#/contribute', False), ('', False),
            ('This form is part of CMT2E evidence, https://jberon.github.io/cmt2e-evidence/ (CC BY 4.0). You may use and change it freely. Leaving this line in is credit enough.', False)]:
        start.append([text or None]); start.cell(start.max_row, 1).alignment, start.cell(start.max_row, 1).font = WRAP, TITLE if start.max_row == 1 else BOLD if bold else PLAIN
    how = lambda text, words: '. '.join(x for x in (text, f"One of: {words.replace(', ', '; ')}" if words else '') if x)
    rows = [q if len(q) == 1 else (q[0], how(q[1], q[2]), *[None] * len(PEOPLE), known(q[3]), q[3]) for q in QUESTIONS]
    ws = sheet(book, 'Person', ['What', 'How to write it', *PEOPLE, f'Known for, of the {len(people)} here', 'Table and column here'], [34, 52, *[17] * len(PEOPLE), 16, 34], rows)
    for i, q in enumerate(QUESTIONS, 2):
        for c in ws[i]:
            if len(q) == 1: c.fill, c.font = PART, BOLD
            elif c.column == 1: c.font = BOLD
            elif c.column == 2 or c.column > len(PEOPLE) + 2: c.font = GREY
        if len(q) > 1 and q[2]: choose(ws, q[2], f'C{i}:{get_column_letter(len(PEOPLE) + 2)}{i}')
    said, names = collections.defaultdict(set), {}
    for r in data('phenotypes'):
        if r['record_id'] in ids: said[r['hpo_id']].add(r['record_id']); names[r['hpo_id']] = r['hpo_label']
    rows = []
    for part, numbers in SIGNS.items(): rows += [(part,)] + [(names[i], i, *[None] * len(PEOPLE), len(said[i])) for i in ('HP:' + n for n in numbers.split())]
    rows.insert(0, (AGE, 'in years')); ws = sheet(book, 'Signs', ['Sign', 'HPO', *PEOPLE, f'Papers speak of it for, of the {len(people)} here'], [44, 14, *[15] * len(PEOPLE), 20], rows + [('Any other sign (its number is at hpo.jax.org)',)] + [()] * 14)
    for i, row in enumerate([*rows, ('',)], 2):
        for c in ws[i]:
            if len(row) == 1: c.fill, c.font = PART, BOLD
            elif c.column in (2, len(PEOPLE) + 3): c.font = GREY
            elif row[0] == AGE and c.column == 1: c.font = BOLD
        if len(row) > 2: choose(ws, 'present, absent, not examined', f'C{i}:{get_column_letter(len(PEOPLE) + 2)}{i}')
    choose(ws, 'present, absent, not examined', f'C{len(rows) + 3}:{get_column_letter(len(PEOPLE) + 2)}{ws.max_row}')
    ws = sheet(book, 'Nerve tests', ['Person', 'Age when tested, in years', 'Nerve', 'Side', 'What was measured', 'Value', 'Unit', 'No response at all', 'Note'], [12, 14, 14, 10, 34, 10, 9, 14, 44], [('Person 1', None, nerve, None, what, None, unit) for nerve, what, unit in USUAL] + [()] * 48)
    last = ws.max_row
    for words, column in ((', '.join(PEOPLE), 'A'), ('median, ulnar, radial, peroneal, tibial, sural, superficial peroneal', 'C'), ('right, left', 'D'), ('motor nerve conduction velocity, CMAP, distal latency, F-wave latency, sensory nerve conduction velocity, SNAP', 'E'), ('m/s, mV, µV, ms', 'G'), ('yes', 'H')): choose(ws, words, f'{column}2:{column}{last}')
    ws = sheet(book, 'Other results', ['Person', 'Age when tested, in years', 'What', 'What to say about it', 'Result', 'Unit or range', 'Note'], [12, 14, 44, 44, 16, 14, 44], [('Person 1', None, what, say, None, unit) for what, say, unit in OTHER] + [()] * 33)
    choose(ws, ', '.join(PEOPLE), f'A2:A{ws.max_row}')
    return book


def content(book):
    """What is in it, for check.py: the cells, and the lists to choose from."""
    return {ws.title: ([[c for c in row] for row in ws.iter_rows(values_only=True)], sorted((str(d.sqref), d.formula1) for d in ws.data_validations.dataValidation)) for ws in book}


if __name__ == '__main__':
    book = build(); book.save(os.path.join(ROOT, FILE)); print(f'{FILE}: {len(book.sheetnames)} sheets')
