"""Work out where in its paper each quote stands: the table, the section or the supplementary file, and a link that opens the paper there
with the quoted words highlighted. Writes data/quote_places.csv.

It needs the papers, so it is not part of build.sh. Run fetch_papers.py first, and this again after a quote was added or changed. The links
use text fragments, which current versions of Chrome, Edge, Safari and Firefox understand. An older browser opens the same table or section
without the highlight.
"""
import glob, os, re, urllib.parse
import xml.etree.ElementTree as ET
from itertools import islice
from common import ROOT, quoted, read, url, write

PAPERS = os.path.join(ROOT, 'papers')
DASH = str.maketrans({c: '-' for c in '\u2010\u2011\u2012\u2013\u2014\u2212'})
bare = lambda s: re.sub(r'[;|\s]', '', s.translate(DASH))
INSIDE = {'italic', 'bold', 'sup', 'sub', 'xref', 'ext-link', 'underline', 'sc', 'styled-content', 'named-content', 'uri', 'email', 'monospace', 'roman',
          'sans-serif', 'overline', 'strike', 'abbrev', 'inline-supplementary-material', 'institution', 'city', 'country', 'inline-formula'}
LEFT_OUT = {'ref-list', 'journal-meta', 'tex-math', 'processing-meta', 'article-id', 'contrib-group', 'pub-date', 'history', 'permissions', 'object-id', 'graphic', 'alt-text'}


class Block:
    """A piece of a page that is set apart from the next one: a paragraph, a heading or a cell of a table. `added` are the letters that only the
    page has and not the paper, and next to a block that is `apart` no words can be used to tell two places from each other."""
    def __init__(self, text, place, anchor, added=(), apart=False): self.text, self.place, self.anchor, self.added, self.apart = text, place, anchor, set(added), apart


def blocks_of(root):
    """The paper as a list of blocks, in the order of its page in PubMed Central. The page puts a table or figure that is stored at the end
    of the paper behind the first paragraph that names it. It gives the number and title of each a line with full stops, and a button."""
    out, now = [], []
    loose = {e.get('id'): e for group in root.iter('floats-group') for e in group if e.get('id')}
    spoken = lambda e: ' '.join(''.join(e.itertext()).split())

    def heading(e, place, anchor):
        text, added = '', []
        for part in (e.find('label'), e.find('caption/title')):
            if part is None or not spoken(part): continue
            text += (' ' if text else '') + spoken(part)
            if text[-1] not in '.:;?!': added.append(len(text)); text += '.'
        if text: out.append(Block(text, place, anchor, added, True))

    button = lambda place, anchor: out.append(Block('Open in a new tab', place, anchor, range(17), True))

    def flush(place, anchor):
        words = ' '.join(''.join(now).split())
        now.clear()
        if words: out.append(Block(words, place, anchor))

    def walk(e, place, anchor):
        if e.tag in LEFT_OUT or not isinstance(e.tag, str): return
        label = lambda: re.sub(r'[\s.:|]+$', '', ' '.join(''.join((e.find('label') if e.find('label') is not None else ET.Element('x')).itertext()).split()))
        name = ' '.join(''.join(e.find('title').itertext()).split()).rstrip('.:') if e.tag == 'sec' and e.find('title') is not None else ''
        inside = e.tag in INSIDE
        if not inside: flush(place, anchor)
        floating = e.tag in ('table-wrap', 'fig')
        if e.tag == 'sec': place, anchor = ('text', name) if name else place, e.get('id') or anchor
        elif e.tag == 'abstract': place, anchor = ('abstract', ''), e.get('id') or anchor
        elif e.tag == 'article-title': place = ('title', '')
        elif e.tag == 'table-wrap': place, anchor = ('table', label()), e.get('id') or anchor
        elif e.tag == 'fig': place, anchor = ('figure', label()), e.get('id') or anchor
        if e.tag == 'break': flush(place, anchor)
        if floating: heading(e, place, anchor)
        if e.tag == 'fig': button(place, anchor)
        now.append(e.text or '')
        for c in e:
            if not (floating and c.tag == 'label' or e.tag == 'caption' and c.tag == 'title' and place[0] in ('table', 'figure')): walk(c, place, anchor)
            now.append(c.tail or '')
            if e.tag == 'table-wrap' and c.tag in ('table', 'alternatives'): button(place, anchor)
        if not inside: flush(place, anchor)
        if e.tag == 'p' and place[0] == 'text':
            for x in e.iter('xref'):
                for name in (x.get('rid') or '').split():
                    if name in loose: walk(loose.pop(name), place, anchor)

    for part in root:
        if part.tag in ('front', 'body', 'back'): walk(part, ('text', ''), '')
        if part.tag == 'body':
            for name in list(loose): walk(loose.pop(name), ('text', ''), '')
    return out


class Page:
    """A paper, and what a browser finds when it looks for words in it."""
    def __init__(self, blocks):
        self.blocks, self.low = blocks, [b.text.casefold() for b in blocks]
        self.joined, self.where = '', []
        parts = []
        for i, b in enumerate(blocks):
            for k, c in enumerate(b.text.translate(DASH)):
                if c not in ';|' and not c.isspace() and k not in b.added: parts.append(c); self.where.append((i, k))
        self.joined = ''.join(parts)

    def spots(self, quote):
        """Where the quote stands: first block and letter, last block and letter."""
        q, at, out = bare(quote), -1, []
        while q and (at := self.joined.find(q, at + 1)) >= 0: out.append((*self.where[at], self.where[at + len(q) - 1][0], self.where[at + len(q) - 1][1] + 1))
        return out

    def find(self, words, after=(0, 0)):
        """Every place of these words from a point on, inside one block and not inside a word."""
        w = words.casefold()
        for i in range(after[0], len(self.blocks)):
            t, k = self.low[i], (after[1] if i == after[0] else 0) - 1
            while (k := t.find(w, k + 1)) >= 0:
                e = k + len(w)
                if (k == 0 or not (t[k - 1].isalnum() and t[k].isalnum())) and (e == len(t) or not (t[e - 1].isalnum() and t[e].isalnum())): yield i, k, e

    def before(self, i, k, words):
        t = self.low[i][:k].rstrip()
        if not t and i and not self.blocks[i - 1].apart: t = self.low[i - 1]
        return t.endswith(words.casefold())

    def behind(self, i, e, words):
        t = self.low[i][e:].lstrip()
        if not t and i + 1 < len(self.low) and not self.blocks[i + 1].apart: t = self.low[i + 1]
        return t.startswith(words.casefold())

    def fits(self, words, prefix='', suffix='', after=(0, 0)):
        """The first two places that fit. A browser takes the first one."""
        return list(islice(((i, k, e) for i, k, e in self.find(words, after) if (not prefix or self.before(i, k, prefix)) and (not suffix or self.behind(i, e, suffix))), 2))


code = lambda s: urllib.parse.quote(s, safe='').replace('-', '%2D')
letters = lambda s: sum(c.isalnum() for c in s)


def fragment(page, spot):
    """The part of the link that names the words, tried out on the page as a browser would. A browser goes to the first place that fits, so
    where the first words also stand elsewhere, the words before them are added, or the highlight starts a cell later."""
    i, a, j, b = spot
    B = page.blocks
    a += len(B[i].text[a:]) - len(B[i].text[a:].lstrip(' ;|'))
    if a and B[i].text[a - 1].isalnum() and B[i].text[a:a + 1].isalnum(): a = B[i].text.find(' ', a) + 1 or a
    if b < len(B[j].text) and B[j].text[b - 1].isalnum() and B[j].text[b].isalnum(): b = max(B[j].text.rfind(' ', 0, b), 0) or b

    def words(c): return '' if len(B[c].added) == len(B[c].text) else B[c].text[a if c == i else 0:b if c == j else None]
    def beside(c, at, side):
        """The words before or after a place: of the same block, or of the next one."""
        near = B[c].text[:at] if side < 0 else B[c].text[at:]
        if not near.strip() and 0 <= c + side < len(B) and not B[c + side].apart: near = B[c + side].text
        return near.split() if not B[c].apart else []
    def lone(fits, prefix, start):
        """How safe a start is: 0 if the words stand only there. The top of the page has numbers too, such as the year and the first page."""
        return 1.5 * (len(fits) > 1) + (0 if letters(start) > 4 or re.search('[^\\W\\d_]{2}', start) else 0.5 if prefix else 1.5)

    if i == j and len(words(i)) <= 100:   # a short passage in one piece
        tries = []
        for prefix in ('', *[' '.join(beside(i, a, -1)[-n:]) for n in (3, 8)]):
            fits = page.fits(words(i).strip(), prefix)
            if fits and fits[0][:2] == (i, a): tries.append((lone(fits, prefix, words(i)), bool(prefix), len(prefix), prefix))
        if tries: return ':~:text=' + (code(min(tries)[3]) + '-,' if min(tries)[3] else '') + code(words(i).strip()), 1
    starts = []
    for c in range(i, min(j, i + max(3, (j - i) // 2)) + 1):
        ones, at = words(c).split(), a if c == i else 0
        for n in sorted({min(n, len(ones)) for n in (4, 7, 12)}):
            for prefix in ('', *[' '.join(beside(c, at, -1)[-n:]) for n in (3, 8)]):
                start = ' '.join(ones[:n])
                if not letters(start) or i == j and n > len(ones) // 2: continue
                fits = page.fits(start, prefix)
                if fits and fits[0][:2] == (c, at): starts.append((c - i + lone(fits, prefix, start), bool(prefix), n, len(prefix), c, at, prefix, start, fits[0][2]))
    for *_, c, at, prefix, start, past in sorted(starts):
        ends = []
        for d in range(j, c - 1, -1):
            twos, stop = words(d).split(), b if d == j else len(B[d].text)
            for m in sorted({min(m, len(twos)) for m in (4, 7, 12)}):
                for suffix in ('', *[' '.join(beside(d, stop, 1)[:m]) for m in (3, 8)]):
                    if letters(' '.join(twos[-m:])): ends.append((j - d + (letters(' '.join(twos[-m:])) < 2), bool(suffix), m, d, stop, suffix, ' '.join(twos[-m:])))
        for *_, d, stop, suffix, end in sorted(ends):
            last = page.fits(end, '', suffix, (c, past))[:1]
            if last and last[0][0] == d and (last[0][2] == stop or B[d].text[last[0][2]:stop].strip(' .,;:|)') == ''):
                return ':~:text=' + (code(prefix) + '-,' if prefix else '') + code(start) + ',' + code(end) + (',-' + code(suffix) if suffix else ''), (d - c + 1) / (j - i + 1)
        return ':~:text=' + (code(prefix) + '-,' if prefix else '') + code(start), 1 / (j - i + 1)
    return None, 0


NAMES = {'abstract': 'the abstract', 'title': 'the title'}


def named(place):
    kind, name = place
    name = re.sub(r'^(TABLE|FIGURE)\b', lambda m: m[1].capitalize(), name)
    if kind == 'table': return name or 'a table'
    if kind == 'figure': return f'the words under {name or "a figure"}'
    return NAMES.get(kind) or (f'the text, under “{name}”' if name else 'the text')


def supplement(root, name):
    """The place on the page where a supplementary file is offered."""
    holder, at = {c: e for e in root.iter() for c in e}, next((e for e in root.iter() if any(k.endswith('href') and v == name for k, v in e.attrib.items())), None)
    while at is not None and not at.get('id'): at = holder.get(at)
    return '#' + at.get('id') if at is not None else ''


def opened(source_id):
    """A paper from PubMed Central as a page, or the free abstract as PubMed shows it, or nothing."""
    f, g = f'{PAPERS}/xml/{source_id}.xml', f'{PAPERS}/abstracts/{source_id}.txt'
    if os.path.exists(f):
        root = ET.parse(f).getroot()
        return root, Page(blocks_of(root))
    if os.path.exists(g): return None, Page([Block(' '.join(line.split()), ('abstract', '') if i else ('title', ''), 'abstract' if i else '') for i, line in enumerate(open(g, encoding='utf-8'))])
    return None, None


def build():
    rows, books, missed = [], {}, []
    by_hand = [r for r in read('tools', 'maps', 'places_by_hand.csv')]
    for choices, quote in quoted():
        for source_id in choices:   # what is said about a family can come from any paper that describes it
            root, page = books[source_id] if source_id in books else books.setdefault(source_id, opened(source_id))
            address = url(source_id)
            spots = page.spots(quote) if page else []
            if spots:
                spot, (part, _) = max(((s, fragment(page, s)) for s in spots), key=lambda x: x[1][1])
                block = page.blocks[spot[0]]
                rows.append({'source_id': source_id, 'quote': quote, 'place': named(block.place), 'link': address + ('#' + block.anchor if block.anchor or part else '') + (part or '')}); break
            files = [f for f in sorted(glob.glob(f'{PAPERS}/supplementary/{source_id}__*.txt')) if bare(quote) in bare(open(f, encoding='utf-8', errors='replace').read())]
            if files:
                name = os.path.basename(files[0])[:-4].split('__', 1)[1]
                rows.append({'source_id': source_id, 'quote': quote, 'place': f'the supplementary file {name}', 'link': address + supplement(root, name)}); break
            known = [r for r in by_hand if r['source_id'] == source_id and quote.startswith(r['quote_begins'])]
            if known: rows.append({'source_id': source_id, 'quote': quote, 'place': known[0]['place'], 'link': known[0]['link']}); break
        else: missed.append((choices, quote[:80]))
    return list({(r['source_id'], r['quote']): r for r in rows}.values()), missed   # the same words can stand behind a person and a family


if __name__ == '__main__':
    rows, missed = build()
    for m in missed: print('No place found:', *m)
    if missed: raise SystemExit('Nothing was written.')
    write('data/quote_places.csv', rows)
    print(f'data/quote_places.csv: {len(rows)} quotes, {sum(":~:text=" in r["link"] for r in rows)} with a link to the exact words')
