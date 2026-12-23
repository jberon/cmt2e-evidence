"""Find the papers about NEFL disease that appeared after the last search:

    python3 tools/new_papers.py               # since the last search
    python3 tools/new_papers.py 2026-06-01    # since another day

It puts the questions in protocol/SCREENING.md to Europe PMC again and leaves out the papers that are on a list here already. In the others it looks
for NEFL changes in everything that is open: the title and abstract, the full text and the supplementary files. It prints the papers that name one, and
the papers about NEFL and Charcot-Marie-Tooth disease that do not. They still have to be read, and only then go into the tables. After a search, set
SEARCHED below to the day of it.
Needs openpyxl, and pdftotext (part of Poppler) for supplements that are PDF files.
"""
import bisect, json, os, re, sys, urllib.parse
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from common import CODE, ROOT, coding, data, many, read, url
from fetch_papers import PMC, READ, files_of, from_xml, get

SEARCHED = '2026-12-22'
EUROPE_PMC, LARGEST = 'https://www.ebi.ac.uk/europepmc/webservices/rest/search?', 25_000_000
LETTER = dict(zip('Ala Arg Asn Asp Cys Gln Glu Gly His Ile Leu Lys Met Phe Pro Ser Thr Trp Tyr Val'.split(), 'ARNDCQEGHILKMFPSTWYV'))
PROTEIN = ''.join(CODE[coding()[i:i + 3]] for i in range(0, len(coding()), 3))
GENE = re.compile(r'\bNEFL\b|\bNF-?L\b|neurofilament,?[- ]light|light neurofilament|\bCMT ?-?(?:2E|1F|DIG)\b', re.I)
CHANGE = re.compile(r'\b([A-Z][a-z]{2})\s?(\d{1,3})\s?(?:[A-Z][a-z]{2}|[*X=]|fs|del|dup|_)|\b([A-Y])(\d{1,3})(?:[A-Y*]|fs|del|dup)(?![A-Za-z0-9])|c\.\s?(\d{1,4})\s?([ACGT])\s?(?:>|→)\s?[ACGT]')
FIGURE = re.compile(r'(?:fig|figure|table|data|file|movie|video|note)s?\.?[^.;]{0,20}$', re.I)   # Figure S3A is not a change
TEXT = READ | dict.fromkeys(('csv', 'tsv', 'txt'), lambda body: body.decode('utf-8', 'replace'))


def questions():
    """The question of the first search, and those of the second, as the protocol gives them."""
    with open(os.path.join(ROOT, 'protocol', 'SCREENING.md'), encoding='utf-8') as f: text = f.read()
    return re.findall(r'^Query: `(.+)`', text, re.M) + [q for block in re.findall(r'^```\n(.+?)^```', text, re.M | re.S) for q in block.splitlines()]


def ask(question):
    """All records that Europe PMC finds."""
    found, mark = [], '*'
    while True:
        page = json.loads(get(EUROPE_PMC + urllib.parse.urlencode({'query': question, 'resultType': 'core', 'format': 'json', 'pageSize': 1000, 'cursorMark': mark})))
        found += page['resultList']['result']
        if len(found) >= page['hitCount'] or not page['resultList']['result']: return found
        mark = page['nextCursorMark']


def ids(row): return {row[k].lower() for k in ('pmid', 'pmcid', 'doi') if row.get(k, 'NR') not in ('', 'NR')}


def changes(text):
    """The changes that stand close to a name of the gene and start from the letter that NEFL has there. Some papers count one place higher."""
    genes, found = [m.start() for m in GENE.finditer(text)], {}
    for m in CHANGE.finditer(text) if genes else ():
        i = bisect.bisect(genes, m.start())
        if min(abs(m.start() - g) for g in genes[max(i - 1, 0):i + 1]) > (150 if m[3] else 250): continue
        if m[3] and FIGURE.search(text[max(m.start() - 30, 0):m.start()]): continue
        if m[5]: right = m[6] == coding()[int(m[5]) - 1:int(m[5])]
        else:
            place, letter = int(m[2] or m[4]), LETTER.get(m[1]) or m[3]
            right = place and letter and letter in PROTEIN[max(place - 2, 0) if m[1] else place - 1:place]
        if right: found.setdefault(' '.join(m[0].split()), ' '.join(text[max(m.start() - 80, 0):m.end() + 80].split()))
    return found


def look(paper):
    """Where a paper names NEFL changes: {place: changes}, and what could not be read."""
    parts, failed = {'title and abstract': f"{paper.get('title', '')} {re.sub('<[^>]+>', ' ', paper.get('abstractText', ''))}"}, []
    try: keys = files_of(paper['pmcid']) if 'pmcid' in paper else []
    except OSError as problem: keys, failed = [], [str(problem)]
    for key in keys:
        name = key.split('/', 1)[1]; kind = name.rsplit('.', 1)[-1].lower()
        if kind not in ('xml', *TEXT) or name.startswith(paper['pmcid']) and kind != 'xml': continue   # the paper itself, once more as a PDF and as plain text
        try:
            body = get(PMC + urllib.parse.quote(key), LARGEST)
            if len(body) == LARGEST: failed.append(f'{name} is larger than {LARGEST // 10 ** 6} MB')
            else: parts['full text' if kind == 'xml' else name] = from_xml(ET.fromstring(body)) if kind == 'xml' else TEXT[kind](body)
        except Exception as problem: failed.append(f'{name}: {problem}')   # a broken file must not stop the search
    return paper, {place: c for place, text in parts.items() if (c := changes(text))}, failed, 'full text' in parts


def name(paper):
    where = url(paper.get('pmcid') or paper.get('pmid', '')) or 'https://doi.org/' + paper.get('doi', '')
    return f"\n{paper.get('authorString', '').split(',')[0]}, {paper.get('pubYear', '')}. {paper['title']}\n  {where}  licence: {paper.get('license', 'none given')}"


if __name__ == '__main__':
    since = sys.argv[1] if len(sys.argv) > 1 else SEARCHED
    listed = {i for r in read('screening', 'screened.csv') + read('screening', 'second-search.csv') + read('screening', 'not-included.csv') + data('sources') + data('models_and_therapies') for i in ids(r)}
    answers = [{r['id']: r for r in ask(f'({q}) AND FIRST_IDATE:[{since} TO 3000-12-31]')} for q in questions()]
    records = {i: r for a in answers for i, r in a.items()}; new = [r for r in records.values() if not ids(r) & listed]
    print(f'Europe PMC has added {many(len(records), "paper")} since {since} that could be about NEFL. On a list here already: {len(records) - len(new)}. Looking inside the other {len(new)} ...')
    with ThreadPoolExecutor(8) as pool: seen = sorted(pool.map(look, new), key=lambda x: x[0].get('firstPublicationDate', ''))
    named, about = [x for x in seen if x[1]], [x for x in seen if not x[1] and x[0]['id'] in answers[0]]
    print(f'\n{many(len(named), "paper names", "papers name")} what looks like an NEFL change')
    for paper, found, *_ in named:
        print(name(paper))
        for place, some in found.items(): print(f"  {place}: {', '.join(list(some)[:12])}{' and more' if len(some) > 12 else ''}\n      \"{next(iter(some.values()))}\"")
    print(f'\n{many(len(about), "other paper is", "other papers are")} about NEFL and Charcot-Marie-Tooth disease')
    for paper, *_ in about: print(name(paper))
    print(f'\n{sum(x[3] for x in seen)} of the {len(seen)} could be read in full, and of the others only the title and abstract.')
    for paper, _, failed, _ in seen:
        for f in failed: print(f"Not read, {paper.get('pmcid', '')}: {f}")
