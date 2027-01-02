"""Add the answers of someone who compared facts with the papers on the checking page to accuracy/human-check.csv:

    python3 tools/add_answers.py cmt2e-my-answers.csv 2026-12-23 maker
    python3 tools/add_answers.py cmt2e-my-answers.csv 2027-01-20 "a neurologist who sees people with CMT"

First the file that the page saves, or the text that it copies, saved as a file. Then the day of the check. Then who checked: maker for the maker of
this dataset, or a description, in the words that the table should have. These words tell the people apart. So the same words a second time are refused,
unless the word same comes after them and says that it is the same person. End the description of someone who is neither a clinician nor a geneticist with
"not a clinician", because the guides say that nobody who knows the field has looked, as long as that is so.

The answers can be from the quick check, from a checking list, from the page that shows one person at a time, or from whole cards. A later answer of the same person to the same question takes the
place of the first, except where second_look already says what was found. An answer to a question or a line that has changed since is only printed here,
and so is what a checker of a list found left out. The sentences of a card are not in a file, so there the version says which data they were about, and this prints them: read whether they are ours.
The kind of an answer on a list names its line, and ", with the rest" after it means that the line was called right with the button for all that was still open on a person.
An email can be saved as it came (.eml or text), with the table in it or attached. When a part of the table is missing, nothing is added. What else stands below or beside
the table, and a note that a spreadsheet may have changed (4/5 becomes a date), is printed. So read what this prints.
Run build.sh after it: that names the sentences in the guides that have to change with the new answers.
"""
import collections, csv, datetime, email, email.policy, glob, html, io, json, os, re, sys
from common import MAKER, ROOT, data, read, write

COLUMNS = ['card', 'order', 'kind', 'fact', 'answer', 'note']   # and version, since 0.27.0
ORDERS = [['quick'], ['list'], ['random'], ['picked']]   # how a card came
REST = ', with the rest'   # as in tools/page/marks.js
TYPED = {'checked by': 'The person who checked is described there as:', 'left out': 'Left out of {card}, in the words of the person who checked:'}
csv.field_size_limit(10 ** 9)   # a quote that is never closed swallows the rest of the file, and that is said below
GAP = r'[^\w\n]'; HEAD = re.compile(rf'(?mi)^{GAP}*{(GAP + "+").join(COLUMNS)}\b.*$')
CHANGED = r'(?i)#(name|ref|value|num|null|div|n/a)|^\d{1,4}[-./]\d{1,2}[-./]\d{2,4}\b|^\d{1,2}[-.] ?[^\W\d]{3,9}\.?([-./ ]{1,2}\d{2,4})?$'   # what a spreadsheet makes of 4/5 or = both
plain = lambda words: ' '.join((words or '').split())   # an email or a spreadsheet may have broken a line
typed_in = lambda words: re.sub(r'^(?=[=+@-])', "'", words)   # so that no spreadsheet takes a note such as =4 or -2 for a formula. The pages do it too, since 0.35.0
bare = lambda words: ''.join(c for c in words if c.isascii() and c not in ' ?"\'')   # or changed the signs that are not on every keyboard, such as ’ and −


def words_of(raw, letters='cp1252'):
    """The words in these bytes, whichever program wrote them."""
    if raw[:2] in (b'\xff\xfe', b'\xfe\xff'): return raw.decode('utf-16')
    try: return raw.decode('utf-8-sig')
    except UnicodeDecodeError: return raw.decode(letters, 'replace')


def opened(path):
    """The words of a table, a text or a whole email, in which the table may be attached."""
    with open(path, 'rb') as f: raw = f.read()
    if not re.match(rb'[\w-]+:', raw) or not re.search(rb'(?mi)^(mime-version|message-id|content-type):', raw): return words_of(raw)
    parts = sorted((p for p in email.message_from_bytes(raw, policy=email.policy.default).walk() if not p.is_multipart()), key=lambda p: (p.get_content_type() == 'text/html', not p.is_attachment()))
    texts = [words_of(p.get_payload(decode=True) or b'', p.get_content_charset('cp1252')) if p.get_content_type() != 'text/html' else html.unescape(re.sub(r'<[^>]*>', '', re.sub(r'(?i)<br[^>]*>|</(p|div|tr|li|pre)>', '\n', re.sub(r'(?is)<(style|script).*?</\1>|\s+', ' ', words_of(p.get_payload(decode=True) or b'', p.get_content_charset('cp1252')))))) for p in parts]
    return next((t for t in texts if HEAD.search(t)), '')


def answers_in(text, cards):
    """The rows of the table in this text, and the words below and beside it. Other words may stand before the table, as they do in what the page copies."""
    missing = lambda what: sys.exit(f'{what} A part of it is missing, so nothing was added.')
    quoted = re.search(r'(?mi)^[ \t]*((?:>[ \t]?)+)\W*card\W+order\W+kind', text)   # an email that was answered or passed on
    if quoted: text = re.sub(rf'(?m)^[ \t]*(?:>[ \t]?){{1,{quoted[1].count(">")}}}', '', text)
    head = HEAD.search(text) or sys.exit(f"This is not a file of answers: it has no line with {', '.join(COLUMNS)}.")
    if head[0][0] in ' \t': text = re.sub(r'(?m)^[ \t]+', '', text); head = HEAD.search(text)
    between = max(',;\t', key=head[0].count); rows = [list(map(plain, r)) for r in csv.reader(io.StringIO(text[head.start():], newline=''), delimiter=between)]
    names = [re.sub(r'\W+', ' ', c).strip().lower() for c in rows[0]]; ours = [names.index(c) for c in COLUMNS + ['version'] if c in names]; out, below, beside = [], [], []
    for n, cells in enumerate(rows[1:], 1):
        r = {names[k]: cells[k] for k in ours if k < len(cells)}; r['answer'] = r.get('answer', '').lower(); r.update({c: typed_in(r.get(c, '')) for c in ('kind', 'fact', 'note')})
        whole = len(cells) > max(ours) and [r['order']] in ORDERS and (r['answer'] in ('right', 'wrong', 'unsure') or not r['answer'] and r['kind'] in TYPED) and re.fullmatch(r'\d+\.\d+\.\d+|before 0\.27\.0|', r.get('version', ''))
        if whole and not below: out.append(r); beside += [f"{r['card']}, {r['kind']}: {c}" for k, c in enumerate(cells) if c and k not in ours]
        elif whole or any(cells) and (cells[0] in cards or cells[1:2] in ORDERS or len(cells) >= len(names)): sys.exit(f'Row {n} of the answers cannot be read: {" | ".join(below[-1:] or cells)[:300]}')
        elif any(cells): below.append(' '.join(filter(None, cells)))
    above = text[:head.start()]; told, there = re.search(r'(\d+)\s+right,\s+(\d+)\s+wrong,\s+(\d+)\s+can.{1,4}t\s+tell', above), sum(bool(r['answer']) for r in out)
    if told and there < sum(map(int, told.groups())): missing(f'The text before the table speaks of {sum(map(int, told.groups()))} answers, and the table has {there}.')
    for kind in TYPED:
        if re.search(rf'(?m)^{kind.capitalize()}:', above) and not any(r['kind'] == kind and not r['answer'] for r in out): missing(f'The text before the table has a line “{kind.capitalize()}:”, and the table has none.')
    return out, below, beside


def on_record():
    """Every card that there is, the sentences of the checks whose sentences are kept in a file, and what the kind of an answer to each of them can be."""
    cards = {r[c] for name, c in (('individuals', 'record_id'), ('cohorts', 'cohort_id'), ('models_and_therapies', 'study_row_id'), ('family_trees', 'family_key')) for r in data(name)}
    with open(os.path.join(ROOT, 'accuracy', 'quick-check.json'), encoding='utf-8') as f: kinds = {('quick', q['about'], q['says']): [q['kind']] for q in json.load(f)['questions']}
    for path in glob.glob(os.path.join(ROOT, 'accuracy', 'list-*.csv')):
        name, nth = path[:-4].rsplit('list-', 1)[1].upper(), collections.Counter()
        for l in read(path):
            nth[l['record_id']] += 1; kinds.setdefault(('list', l['record_id'], l['recorded']), []).append(f"line {nth[l['record_id']]} of {l['record_id']}" if name == 'EVERYONE' else f"line {l['line']} of the {name} list")
    return cards, {order: {(card, bare(fact)): fact for which, card, fact in kinds if which == order} for order in ('quick', 'list')}, kinds


def misplaced(r, fact, kinds, same):
    """Whether the kind of this answer belongs to another one, as it does when only one column of the file was sorted. In another version a line can have had another number."""
    kind, rest = r['kind'].removesuffix(REST), r['kind'].endswith(REST)
    if r['order'] == 'list' and not (same and fact): return not re.fullmatch(rf"line \d+ of (the \S+ list|{re.escape(r['card'])})", kind) or rest and r['answer'] != 'right'
    return bool(fact) and kind not in kinds[r['order'], r['card'], fact] or rest and (r['order'], r['answer']) != ('list', 'right')


def belonging(saved):
    """Which answers on record should be in this file too, as a function of the row. The page with one person at a time ("line 3 of PMC5580821-1") saves what was answered on
    any list. The page with one list ("line 3 of the N98S list") saves that list. A file without lines of a list is from the quick check or the cards."""
    kinds = {r['kind'] for r in saved if r['answer']}; lines = {k for k in kinds if k.startswith('line ')}; lists = {k.split(' of the ')[1].split()[0].lower() for k in lines if ' of the ' in k}
    people = {l['record_id'] for path in glob.glob(os.path.join(ROOT, 'accuracy', 'list-*.csv')) if path[:-4].rsplit('list-', 1)[1] in lists for l in read(path)}
    return lambda row: any(' of the ' not in k for k in lines) or row['about'] in people if row['kind'].startswith('line ') else kinds != lines


if __name__ == '__main__':
    if len(sys.argv) not in (4, 5) or sys.argv[4:] not in ([], ['same']): sys.exit(__doc__)
    path, day, who = sys.argv[1:4]; person = MAKER if who.strip().lower() == 'maker' else plain(who)
    try: on = datetime.date.fromisoformat(day)
    except ValueError: sys.exit(f'The day has to be written like 2027-01-20, not "{day}".')
    if on > datetime.date.today(): sys.exit(f'{day} has not come yet.')
    if not person: sys.exit('Say who checked: maker, or a description.')
    if '@' in person: sys.exit('Leave out the email address. Everyone can read the table.')
    cards, sentences, kinds = on_record(); saved, below, beside = answers_in(opened(path), cards); typed = [(r['kind'], r['card'], r['note']) for r in saved if not r['answer']]; before = read('accuracy', 'human-check.csv')
    for kind, _, words in typed:
        if kind == 'checked by' and person == MAKER: sys.exit(f'The file says who checked: "{words}". Give these words, or better ones, and not maker.')
    earlier = sorted({r['date'] for r in before if r['checked_by'].lower() == person.lower()})
    if earlier and person != MAKER and not sys.argv[4:]: sys.exit(f'There are answers by "{person}" already, of {", ".join(earlier)}. If this is the same person, put the word same at the end. If not, describe this one in other words.')
    person = next((r['checked_by'] for r in before if r['checked_by'].lower() == person.lower()), person)

    with open(os.path.join(ROOT, 'datapackage.json'), encoding='utf-8') as f: version = json.load(f)['version']
    rows, new, changed, held, gone = {(r['checked_by'], r['about'], r['fact']): r for r in before}, 0, 0, 0, []
    unknown = sorted({r['card'] for r in saved if r['answer']} - cards)
    if unknown: sys.exit(f'Nothing here has the name {", ".join(unknown[:5])}. Nothing was added.')
    given, loose = set(), []
    for r in saved:
        if not r['answer']: continue
        fact = sentences[r['order']].get((r['card'], bare(r['fact']))) if r['order'] in sentences else r['fact']
        if r['order'] not in sentences: loose.append(f"{r['card']}, {r['kind']}: {r['fact']}")
        elif misplaced(r, fact, kinds, r.get('version') == version): sys.exit(f'The kind "{r["kind"]}" does not belong to this answer about {r["card"]}: "{r["fact"]}" {r["answer"]}. So the file is damaged, and nothing was added.')
        if fact is None and r.get('version') == version: sys.exit(f'Version {version} does not say this of {r["card"]}: "{r["fact"]}" So the file is damaged, and nothing was added.')
        if fact is None: gone.append(r); continue
        old = rows.get((person, r['card'], fact)); given.add((r['card'], fact))
        if old and (old['second_look'] or (old['answer'], old['note'], old['kind'].endswith(REST)) == (r['answer'], r['note'], r['kind'].endswith(REST))): held += 1; continue
        rows[person, r['card'], fact] = dict(date=day, version=r.get('version') or 'before 0.27.0', checked_by=person, about=r['card'], kind=r['kind'], fact=fact, answer=r['answer'], note=r['note'], second_look='')
        new += not old; changed += bool(old)
    if new or changed: write('accuracy/human-check.csv', list(rows.values()))
    print(f'accuracy/human-check.csv: {len(rows)} answers. By {person}: {new} new, {changed} changed, {held} as before.')
    for r in gone: print(f"Not added, because the sentence has changed since{' version ' + r['version'] if r.get('version') else ''}: {r['card']}, {r['kind']}: {r['fact']} {r['answer']}. {r['note']}".rstrip())
    for kind, card, words in typed: print(TYPED[kind].format(card=card), words)
    if loose: print('Of cards, whose sentences no file keeps. Read whether they are ours:', ' / '.join(loose))
    if below: print('Not read, because it stands below the table:', ' / '.join(below)[:500])
    if beside: print('Not stored, because it stands beside the table:', ' / '.join(beside))
    odd = [f"{r['card']}, {r['kind']}: {r['note']}" for r in saved if re.search(CHANGED, r['note'])]
    if odd: print('A spreadsheet may have changed these notes, so ask what they said:', ' / '.join(odd))
    ours = belonging(saved); absent = [r for (by, about, fact), r in rows.items() if by == person and ours(r) and (about, fact) not in given]
    if absent: print(f"On record for this person, but not in this file: {len(absent)}. They stay. If one of them was taken back, delete its row: " + ' / '.join(f"{r['about']}, {r['kind']}: {r['fact']} {r['answer']}." for r in absent[:20]) + ' …' * (len(absent) > 20))
