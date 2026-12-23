"""Write cmt2e-evidence.xlsx: every table in one Excel file, with a guide to the columns.

Run from the dataset root, after refresh_datapackage.py: python3 -I make_workbook.py
Needs openpyxl. The CSV files in data/ are the dataset; this file is a copy of them for people who work in Excel.
"""
import csv, json, os, re
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
ROOT = os.path.dirname(os.path.abspath(__file__))
package = json.load(open(os.path.join(ROOT, 'data', 'datapackage.json')))
HEAD, WRAP = PatternFill('solid', fgColor='1F4E5F'), Alignment(wrap_text=True, vertical='top')
WIDE = {'quote', 'notes', 'features', 'adjudication', 'evidence', 'normalisation_note', 'description', 'title', 'cohort_only_data',
        'what_would_settle_it', 'cns_involvement', 'gnomad_af', 'clinvar_ids', 'haplotype_coverage_note', 'targeted_by'}

def sheet(book, name, header, rows, numbers=False, widths=None):
    ws = book.create_sheet(name); ws.append(header)
    for c in ws[1]: c.font, c.fill, c.alignment = Font(bold=True, color='FFFFFF'), HEAD, WRAP
    for i, row in enumerate(rows, 2):
        for j, value in enumerate(row, 1):
            cell = ws.cell(i, j)
            if numbers and re.fullmatch(r'-?\d+(\.\d+)?', value): cell.value = float(value) if '.' in value else int(value)
            else: cell.value, cell.data_type = value, 's'  # text stays text, so Excel never reads a value as a formula or date
    for j, h in enumerate(header, 1):
        ws.column_dimensions[get_column_letter(j)].width = widths[j - 1] if widths else 45 if h in WIDE else max(14, min(26, len(h) + 3))
    ws.freeze_panes = 'B2'; ws.auto_filter.ref = ws.dimensions
    return ws

book = Workbook(); start = book.active; start.title = 'Read me'
lines = [
    (package['title'], True), (f"Version {package['version']}. https://github.com/jberon/cmt2e-evidence", False), ('', False),
    ('An AI read the papers. No person has checked any row against its paper yet. Before you use a value, open the paper and check it.', True),
    ('This is not a patient registry and not medical advice.', False), ('', False),
    ('NR means the paper does not say. It never means normal, absent or zero.', False),
    ('To count each person once, keep only the rows of the analysis sheet where count_this_person is yes.', False),
    ('Do not work out how common a symptom is from these sheets. Papers mostly report what they found, not what they looked for and did not find.', False), ('', False),
    ('Sheets', True)] + [(f"{r['name']}: {r['description']}.", False) for r in package['resources']] + [
    ('column guide: what every column means.', False), ('', False),
    ('Licence: CC BY 4.0. Please cite this dataset and the original papers. Quotes stay under the terms of each paper.', False)]
for i, (text, bold) in enumerate(lines, 1):
    c = start.cell(i, 1, text); c.alignment = WRAP; c.font = Font(bold=bold, size=14 if i == 1 else 11)
start.column_dimensions['A'].width = 110
guide = [(r['name'], f['name'], f['description']) for r in package['resources'] for f in r['schema']['fields']]
sheet(book, 'column guide', ['sheet', 'column', 'meaning'], guide, widths=[24, 34, 100])
for r in package['resources']:
    with open(os.path.join(ROOT, r['path']), newline='') as f: header, *rows = csv.reader(f)
    sheet(book, r['name'], header, rows, numbers=r['name'] == 'analysis')
book.save(os.path.join(ROOT, 'cmt2e-evidence.xlsx'))
print('cmt2e-evidence.xlsx:', len(book.sheetnames), 'sheets')
