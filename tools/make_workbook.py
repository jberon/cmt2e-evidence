"""Write cmt2e-evidence.xlsx: every table in one Excel file, with a guide to the columns.

Run after make_datapackage.py. Needs openpyxl. The CSV files are the dataset; this file is a copy of them for people who work in Excel.
Numbers are stored as numbers, everything else as text, so Excel never turns a value into a date or a formula. The IDs of papers are links,
and so is every quote.
"""
import csv, json, os, re
from openpyxl import Workbook
from openpyxl.cell.cell import WriteOnlyCell
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.hyperlink import Hyperlink
from common import QUOTES, ROOT, by_people, place, tally, url

T = tally()
package = json.load(open(os.path.join(ROOT, 'datapackage.json'), encoding='utf-8'))
HEAD, TOP, WRAP = PatternFill('solid', fgColor='1D5FB4'), Alignment(vertical='top'), Alignment(wrap_text=True, vertical='top')
BLUE, WHITE = Font(name='Calibri', size=11, color='1D5FB4', underline='single'), Font(name='Calibri', size=11, bold=True, color='FFFFFF')
# The tables a researcher works with. The rest of the screening and checking records are in the CSV files only.
SHEETS = [r for r in package['resources'] if r['path'].startswith('data/') or r['name'] == 'not-included']


def web(column, value):
    if value in ('', 'NR') or ' ' in value: return ''
    if column == 'doi': return 'https://doi.org/' + value
    return url(value) if column in ('source_id', 'pmid', 'pmcid') else ''


def words(name, row):
    """The columns of a row that hold a quote, each with the link that opens the paper there. Excel keeps the part after the # apart."""
    found = {c: place(row, c) for c in QUOTES.get(name, ())}
    return {c: Hyperlink(ref='', target=at[1].split('#')[0], location=at[1].partition('#')[2] or None, tooltip=f'Open the paper: {at[0]}') for c, at in found.items() if at}


def sheet(book, name, header, rows, numbers=(), widths=None):
    ws = book.create_sheet(name)
    ws.freeze_panes = 'B2'
    wide = {h for h, column in zip(header, zip(*rows)) if h != 'doi' and max(map(len, column)) > 45}   # these get a broad column, and their text wraps
    for j, h in enumerate(header, 1):
        ws.column_dimensions[get_column_letter(j)].width = widths[j - 1] if widths else 48 if h in wide else max(12, min(26, len(h) + 4))
    top = [WriteOnlyCell(ws, h) for h in header]
    for c in top: c.font, c.fill, c.alignment = WHITE, HEAD, WRAP
    ws.append(top)
    for row in rows:
        cells, links = [], words(name, dict(zip(header, row)))
        for h, value in zip(header, row):
            if h in numbers and re.fullmatch(r'-?\d+(\.\d+)?', value): cell = WriteOnlyCell(ws, float(value) if '.' in value else int(value))
            else:
                cell = WriteOnlyCell(ws, value); cell.data_type = 's'
                if address := links.get(h) or web(h, value): cell.hyperlink, cell.font = address, BLUE
            cell.alignment = WRAP if h in wide or widths else TOP
            cells.append(cell)
        ws.append(cells)
    ws.auto_filter.ref = f'A1:{get_column_letter(len(header))}{len(rows) + 1}'


book = Workbook(write_only=True)
start = book.create_sheet('Read me'); start.column_dimensions['A'].width = 112
for text, bold in [
        (package['title'], True), (f"Version {package['version']}, {package['created'][:10]}. {package['homepage']}", False), ('', False),
        (by_people()['warns'] + ' Before you use a value, open the paper and check it.', True),
        ('Scripts check that every quote stands in its paper word for word. That does not show that the value beside it was read correctly.', False),
        ('This is not a patient registry and not medical advice.', False), ('', False),
        ('NR means that the paper does not say. It never means normal, absent or zero.', False),
        (f"The {T['records']} rows of the analysis sheet are {T['people']} people. To count each person once, keep only the rows where count_this_person is yes. {T['with signs']} of them have signs of the disease.", False),
        (f"{T['may be repeats']} of the {T['people']} may be repeats too: possible_repeat marks them, and possible_repeat_of says of whom. Leave them out to see how much a result depends on them.", False),
        ('Blue cells are links. The number of a paper opens that paper, and a quote opens it at those words. Most browsers highlight them.', False),
        ('Do not work out how common a sign is from these sheets. Papers mostly report what they found, not what they looked for and did not find.', False),
        ('Do not work out how common a change is from the number of people here. Only papers that allow reuse could be read. The variant_summary sheet shows how many more are published.', False), ('', False),
        ('Sheets', True), *((f"{r['name']}: one row is {r['title'].removeprefix('One row is ')}.", False) for r in SHEETS), ('column guide: what every column means.', False), ('', False),
        ('Free to use under CC BY 4.0. Please cite this dataset and the original papers. Quotes stay under the terms of each paper.', False)]:
    cell = WriteOnlyCell(start, text); cell.alignment, cell.font = WRAP, Font(name='Calibri', size=11, bold=bold); start.append([cell])
sheet(book, 'column guide', ['sheet', 'column', 'meaning'], [(r['name'], f['name'], f['description']) for r in SHEETS for f in r['schema']['fields']], widths=[24, 36, 110])
for r in SHEETS:
    with open(os.path.join(ROOT, r['path']), newline='', encoding='utf-8') as f: header, *rows = csv.reader(f)
    # In analysis, the nerve columns hold numbers and the word "absent" together, so every number there is stored as one.
    numbers = set(header) - {'source_id'} if r['name'] == 'analysis' else {f['name'] for f in r['schema']['fields'] if f['type'] != 'string'}
    sheet(book, r['name'], header, rows, numbers)
book.save(os.path.join(ROOT, 'cmt2e-evidence.xlsx'))
print('cmt2e-evidence.xlsx:', len(book.sheetnames), 'sheets')
