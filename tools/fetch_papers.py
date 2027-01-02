"""Download the papers behind the quotes, so that check.py can compare the quotes with them on your own computer:

    python3 tools/fetch_papers.py
    python3 tools/check.py

Full texts and supplementary files come from the open data of PubMed Central, and abstracts from PubMed. Both offer them for reading by
programs. The files go to papers/, which Git leaves alone. Keep them there: each paper has its own licence, and not all of them may be passed on.
Needs openpyxl, and pdftotext (part of Poppler) for four supplements that are PDF files.
"""
import io, os, re, shutil, subprocess, tempfile, urllib.parse, urllib.request, warnings, zipfile
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from common import ROOT, data, read

PAPERS = os.path.join(ROOT, 'papers')
PMC = 'https://pmc-oa-opendata.s3.amazonaws.com/'
PUBMED = 'https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&retmode=xml&id='


def get(address, most=None):
    """What stands at an address, or only its first `most` bytes."""
    with urllib.request.urlopen(urllib.request.Request(address, headers={'User-Agent': 'cmt2e-evidence'}), timeout=120) as r: return r.read(most)


def files_of(pmcid):
    """The files that PubMed Central has for a paper, in its newest version."""
    keys = re.findall(r'<Key>([^<]+)</Key>', get(f'{PMC}?list-type=2&prefix={pmcid}.').decode())
    newest = max((int(re.match(r'PMC\d+\.(\d+)/', k)[1]) for k in keys), default=0)
    return [k for k in keys if k.startswith(f'{pmcid}.{newest}/')]


def from_xml(e):
    """The text as it was read and quoted: in a table, a cell ends with ; and a row with |. The list of references is left out."""
    if e.tag in ('ref-list', 'journal-meta', 'back'): return ''
    out = '\n' if e.tag in ('p', 'sec', 'td', 'th', 'tr', 'abstract', 'body', 'title', 'article-title', 'label', 'caption', 'table-wrap') else ''
    if e.tag in ('title', 'article-title', 'label', 'caption'): out += '## '
    if e.text: out += e.text.strip() + ' '
    for c in e: out += from_xml(c) + (c.tail.strip() + ' ' if c.tail else '')
    return out + {'tr': ' |', 'td': ' ;', 'th': ' ;'}.get(e.tag, '')


def from_word(body):
    """Paragraphs first, then the tables, row by row."""
    w = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
    text = lambda e: ''.join({w + 't': x.text or '', w + 'tab': '\t', w + 'br': '\n'}.get(x.tag, '') for x in e.iter())
    doc = ET.fromstring(zipfile.ZipFile(io.BytesIO(body)).read('word/document.xml')).find(w + 'body')
    return '\n'.join([text(p) for p in doc.iter(w + 'p')] + ['\t'.join(' '.join(map(text, cell.iter(w + 'p'))) for cell in row.iter(w + 'tc')) for row in doc.iter(w + 'tr')])


def from_excel(body):
    from openpyxl import load_workbook
    warnings.filterwarnings('ignore', module='openpyxl')   # it warns about features of Excel that it leaves out
    return '\n'.join('\t'.join('' if x is None else str(x) for x in row) for sheet in load_workbook(io.BytesIO(body), read_only=True, data_only=True) for row in sheet.iter_rows(values_only=True))


def from_pdf(body):
    if not shutil.which('pdftotext'): raise SystemError('it needs pdftotext, which is not installed')
    with tempfile.NamedTemporaryFile(suffix='.pdf') as f:
        f.write(body); f.flush()
        return subprocess.run(['pdftotext', '-layout', f.name, '-'], capture_output=True, text=True, check=True).stdout


def from_zip(body):
    z = zipfile.ZipFile(io.BytesIO(body))
    return '\n'.join(READ[kind](z.read(n)) for n in z.namelist() if (kind := n.rsplit('.', 1)[-1].lower()) in READ and '__MACOSX' not in n)


READ = {'docx': from_word, 'xlsx': from_excel, 'pdf': from_pdf, 'zip': from_zip}


def keep(folder, name, text):
    os.makedirs(os.path.join(PAPERS, folder), exist_ok=True)
    with open(os.path.join(PAPERS, folder, name), 'w', encoding='utf-8') as f: f.write(text)


def paper(pmcid, supplements):
    """Save one paper and its supplements. Returns what could not be saved."""
    failed = []
    try: keys = files_of(pmcid)
    except OSError as problem: return [f'{pmcid}: {problem}']
    for key in [k for k in keys if k.endswith('.xml')] + [k for k in keys if k.split('/', 1)[1] in supplements]:
        name = key.split('/', 1)[1]
        try:
            body = get(PMC + urllib.parse.quote(key))
            if key.endswith('.xml'):   # make_places.py needs the paper as it came, to find where on the page a quote stands
                keep('full', f'{pmcid}.txt', from_xml(ET.fromstring(body))); keep('xml', f'{pmcid}.xml', body.decode())
            else: keep('supplementary', f'{pmcid}__{name}.txt', READ[name.rsplit('.', 1)[-1].lower()](body))
        except (OSError, SystemError, ET.ParseError) as problem: failed.append(f'{name} of {pmcid}: {problem}')
    return failed + [f'{name} of {pmcid}: it is not in PubMed Central any more' for name in supplements if not any(k.endswith('/' + name) for k in keys)]


def abstracts(pmids):
    for a in ET.fromstring(get(PUBMED + ','.join(pmids))).iter('PubmedArticle'):
        keep('abstracts', a.findtext('.//PMID') + '.txt', '\n'.join(' '.join(''.join(x.itertext()).split()) for x in a.iter() if x.tag in ('ArticleTitle', 'AbstractText')))


if __name__ == '__main__':
    studies, counts = data('models_and_therapies'), data('cmt_counts')
    wanted = {s['source_id']: [] for s in data('sources')} | {i: [] for m in studies for i in re.findall(r'^PMC\d+|(?<=\()PMC\d+', m['evidence_source'] + '\n' + m['variant_named_in'], re.M)}
    wanted |= {r['source_id']: [] for r in data('cohorts') if r['read_from'] == 'full text' and r['source_id'].startswith('PMC') and r['source_id'] not in wanted}
    wanted |= {i: [] for r in counts if r['read_from'].startswith('full text') for i in re.findall(r'PMC\d+', r['read_from']) or [r['pmcid']] if i not in wanted}
    for r in read('tools', 'maps', 'supplementary_files.csv'): wanted[r['source_id']].append(r['file'])
    elsewhere = [s for s in data('sources') if not s['source_id'].startswith('PMC')]
    papers = sorted(i for i in wanted if i.startswith('PMC'))
    print(f'Downloading {len(papers)} papers to papers/ ...')
    with ThreadPoolExecutor(4) as pool: failed = [f for some in pool.map(lambda i: paper(i, wanted[i]), papers) for f in some]
    abstracts(sorted({r['pmid'] for r in studies if r['evidence_source'] == 'abstract'} | {r['pmid'] for r in counts if r['read_from'] == 'abstract'} 
              | {r['source'] for r in read('tools', 'maps', 'cut_short.csv') if r['known_from'].startswith('abstract')}))
    for f in failed: print('Not saved:', f)
    print(f'{len(elsewhere)} papers are not in PubMed Central. To check their quotes too, save the text of each as papers/<ID>.txt:')
    for s in elsewhere: print(f"  {s['source_id']}  {s['first_author']} {s['year']}  https://doi.org/{s['doi']}")
