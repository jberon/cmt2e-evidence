"""Add the answers of a quick check to accuracy/human-check.csv:

    python3 tools/add_answers.py cmt2e-my-answers.csv 2026-12-23

The first is the file that the checking page saves, and the second is the day of the check. The answers go in as those of the maker of this dataset.
A later answer to the same question takes the place of the first, except where second_look already says what was found. Run build.sh after it: that
names the sentences in the guides that have to change with the number of answers.
"""
import csv, json, os, sys
from common import ROOT, read, write

PERSON = 'the maker of this dataset, who is not a clinician'

if __name__ == '__main__':
    path, day = sys.argv[1:]
    with open(path, encoding='utf-8-sig', newline='') as f: given = [r for r in csv.DictReader(f) if r['order'] == 'quick']
    with open(os.path.join(ROOT, 'datapackage.json'), encoding='utf-8') as f: version = json.load(f)['version']
    before = read('accuracy', 'human-check.csv'); rows, new = {(r['about'], r['fact']): r for r in before}, 0
    for r in given:
        old = rows.get((r['card'], r['fact']))
        if old and (old['second_look'] or (old['answer'], old['note']) == (r['answer'], r['note'])): continue
        rows[r['card'], r['fact']] = dict(date=day, version=version, checked_by=PERSON, about=r['card'], kind=r['kind'], fact=r['fact'], answer=r['answer'], note=r['note'], second_look='')
        new += 1
    write('accuracy/human-check.csv', list(rows.values()))
    print(f'accuracy/human-check.csv: {len(rows)} answers, {new} of them new or changed')
