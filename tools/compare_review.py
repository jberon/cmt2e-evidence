"""Read what the page that shows one person at a time (docs/review.html) says, turn each sentence back into values, and compare them with data/analysis.csv. make_list.py writes these sentences from the table, and this
program reads them without any of its code, so a sentence that says something else than the table is found, and so is a value that no sentence says. Not part of the build: it needs Node with Playwright. Run it when
make_list.py, list_words.csv, review.js or marks.js have changed, after make_page.py:

    node tools/page/open_review.js folder && python3 tools/compare_review.py folder

Compared for each person: every value of the main table with what the lines say, in both directions, except the columns under NOT_ASKED; the words, the reason and the place of each line with accuracy/list-everyone.csv; and
that each link leads to the paper of that person. Then the lists: who is in them, how many lines and how many minutes the buttons promise. Then the visit: the saved file and the copied text with what was clicked.
"""
import collections, csv, io, json, os, re, sys
from common import data, read

AGE, CHANGE = r'(?:age \d+|(?:\d+ years?)?(?: ?\d+ months?)?)', r'[A-Z]\d+(?:[A-Z]|\*|_?[A-Z]?\d*(?:fs|del|dup|ins)[\w*]*)'
LEFT = {'the age when examined': ['age_at_exam_years'], 'whether one or both copies are changed': ['zygosity'], 'whether others in the family have it': ['inheritance_group'], 'the age when the disease began': ['onset_known_as'],
        'the age when the nerve disease began': [], 'whether with an aid': [], 'vibration sense': ['vibration_sense_reduced'], 'whether feeling is lost': ['sensory_loss'], 'the ankles': ['ankle_reflexes'], 'the reflexes': ['knee_reflexes', 'ankle_reflexes'], 'whether this person inherited it': ['inheritance_group', 'family_de_novo'], 'the type of nerve disease': ['neuropathy_group'],
        'whether this person is ill': ['affected'], 'the numbers of the nerve tests': ['median_motor_velocity_m_s', 'median_cmap_mv', 'ulnar_motor_velocity_m_s', 'ulnar_cmap_mv'], 'the ulnar nerve, motor': ['ulnar_motor_velocity_m_s', 'ulnar_cmap_mv'],
        'the median nerve, motor': ['median_motor_velocity_m_s', 'median_cmap_mv'], 'the peroneal nerve, motor': ['peroneal_cmap_mv'], 'the sural nerve': ['sural_snap_uv'], 'the strength of the hands': ['hand_weakness', 'distal_arm_weakness'],
        'the strength of the feet': ['foot_weakness', 'distal_leg_weakness'], 'the strength of the hands and feet': ['hand_weakness', 'distal_arm_weakness', 'foot_weakness', 'distal_leg_weakness'],
        'hearing': ['hearing_loss'], 'whether the arches are high': ['pes_cavus'], 'whether the spine is curved': ['scoliosis'], 'whether the ataxia comes from lost feeling': ['sensory_ataxia'], 'the strength of the face': ['facial_weakness'],
        'thinking, memory and learning': ['cognitive_or_learning_problem'], 'tremor': ['tremor'], 'ataxia': ['ataxia'], 'Romberg’s test': ['romberg_sign'], 'pyramidal signs': ['pyramidal_signs'], 'cerebellar signs': ['cerebellar_signs'],
        'when the motor milestones came': ['motor_delay']}   # what "Left open" is about, and the columns that then hold nothing
SIGNS = {'hearing loss': 'hearing_loss', 'high arches (pes cavus)': 'pes_cavus', 'scoliosis': 'scoliosis', 'tremor': 'tremor', 'ataxia': 'ataxia', 'sensory ataxia': 'sensory_ataxia', 'pyramidal signs': 'pyramidal_signs', 'cerebellar signs': 'cerebellar_signs',
         'weakness of the face': 'facial_weakness', 'problem with thinking, memory or learning': 'cognitive_or_learning_problem'}
FAMILY = {'New in this person: neither parent has the change': ('de novo', 'yes'), 'Taken to be new in this person': ('de novo', 'assumed'), 'Nobody else in the family is known to have the disease': ('isolated case', None), 'Inheritance: dominant': ('dominant', None),
          'Inheritance: recessive': ('recessive', None), 'Others in the family carry the change too': ('inherited, mode not stated', None), 'From a parent who has the change in only some of the cells (mosaic)': ('from a mosaic parent', 'from a mosaic parent'),
          'The change is in only some of this person’s cells (mosaic)': ('mosaic', 'from a mosaic parent'), 'The change is new in this family': (None, 'yes')}
SCANS = {'Brain scan normal, so the cerebellum has not shrunk': ('normal', 'no'), 'The cerebellum has shrunk, on a brain scan': ('cerebellar atrophy', 'yes'), 'Brain scan: disease of the small blood vessels': ('small vessel disease', None),
         'Brain scan: mild lesions of the white matter': ('mild white matter lesions', None), 'The cerebellum has not shrunk': (None, 'no'), 'No brain scan was made': ('not done', None)}
WALKS = {'Walks without an aid': ('without an aid', 'no'), 'Can still walk': (None, 'no'), 'Walks with braces': ('with braces', 'no'), 'Walks with an aid': ('with an aid', 'no'), 'Can no longer walk': (None, 'yes'), 'cannot walk': ('wheelchair or bed', 'yes')}
LIMB = {'Hands': ('hand_weakness', 'distal_arm_weakness'), 'Feet': ('foot_weakness', 'distal_leg_weakness')}
WEAK = {'no weakness': ('no', None), 'weak, no grade given': ('yes', 'NR'), 'weak, grade 4': ('yes', 'grade 4'), 'weak, below grade 4': ('yes', 'below grade 4'), 'weak, and the weakness reaches the upper arm': ('yes', 'reaches the upper arm or thigh'),
        'weak, and the weakness reaches the thigh': ('yes', 'reaches the upper arm or thigh')}
NERVE = {'Median nerve, motor': ('median_motor_velocity_m_s', 'median_cmap_mv'), 'Ulnar nerve, motor': ('ulnar_motor_velocity_m_s', 'ulnar_cmap_mv'), 'Peroneal nerve, motor': (None, 'peroneal_cmap_mv'), 'Sural nerve': (None, 'sural_snap_uv')}
SCORE = {'CMT examination score (CMTES)': 'CMTES', 'CMT examination score, version 2 (CMTESv2)': 'CMTESv2', 'CMT Pediatric Scale (CMTPedS)': 'CMTPedS'}
NOT_ASKED = {'record_id', 'source_id', 'paper', 'family_key', 'verified', 'facts_checked', 'variant_id', 'dna_change', 'consequence', 'protein_region', 'clinvar_class',   # names, and what follows from the change
             'country', 'country_known_from', 'disease', 'disease_id', 'muscle_mri', 'biopsy',   # not among the lines, and the guides say so
             'change_assumed', 'onset_group', 'years_from_onset_to_exam', 'nerve_studies', 'nerve_study_used', 'affected', 'only_in_family_tree', 'count_this_person', 'possible_repeat'}   # said only where it matters, and compared below
decimal = lambda words: (lambda y, m: float(y[1]) + 0 if (y := re.fullmatch(r'age (\d+(?:\.\d+)?)', words)) else float((re.search(r'(\d+) years?', words) or [0, 0])[1]) + float((re.search(r'(\d+) months?', words) or [0, 0])[1]) / 12)(None, None)


def understood(ours):
    """The values that the words of one line stand for, as {column: value}. None is added for a sentence that no rule reads."""
    out, unread = {}, []
    def put(column, value):
        if column and value is not None:
            if out.get(column, value) != value: unread.append(f'{column} twice: {out[column]} and {value}')
            out[column] = value
    for s in re.split(r'(?<=[^.])\. (?=[A-Z])', ours.replace('. Version ', ', version ').replace('. The version is not named', ', version not named').replace('. No age is given', ', no age')):
        at = re.search(r', at (age \d+(?:\.\d+)?)$', s)
        if m := re.fullmatch(r'Left open: (.+)', s):
            parts = re.sub(r', and | and (?!learning|feet)', ', ', m[1].replace('thinking, memory and learning', 'THINK')).replace('the numbers of the nerve tests', 'the numbers of the nerve tests').split(', ')
            whole = m[1] if m[1] in LEFT else None
            for part in [whole] if whole else [p.replace('THINK', 'thinking, memory and learning') for p in parts]:
                if part not in LEFT: unread.append(s); continue
                for c in LEFT[part]: put(c, 'NR')
        elif m := re.fullmatch(rf'({CHANGE})(?:, in (one of the two|both) copies of the gene)?', s): put('protein_change', m[1]); put('zygosity', {'one of the two': 'heterozygous', 'both': 'homozygous'}.get(m[2]))
        elif m := re.fullmatch(r'In (one of the two|both) copies of the gene', s): put('zygosity', {'one of the two': 'heterozygous', 'both': 'homozygous'}[m[1]])
        elif m := re.fullmatch(r'A second change in the same gene: (\S+)', s): put('second_variant_id', m[1])
        elif m := re.fullmatch(r'A relative who is ill (has the change too|does not have the change)', s): put('an ill relative', m[1])
        elif m := re.fullmatch(r'(Male|Female)(?:, examined at age ([\d.]+))?', s): put('sex', m[1].lower()); put('age_at_exam_years', m[2])
        elif m := re.fullmatch(r'Examined at age ([\d.]+)', s): put('age_at_exam_years', m[1])
        elif (t := s.replace('Inheritance in the family:', 'Inheritance:')) in FAMILY: put('inheritance_group', FAMILY[t][0]); put('family_de_novo', FAMILY[t][1]); put('only in the family', 'yes' if t != s else 'no' if s.startswith('Inheritance') else None)
        elif m := re.fullmatch(r'(No )?(.+)', s) if (re.sub('^(No|A) ', '', s)[:1].lower() + re.sub('^(No|A) ', '', s)[1:]) in SIGNS else None: put(SIGNS[re.sub('^(No|A) ', '', s)[:1].lower() + re.sub('^(No|A) ', '', s)[1:]], 'no' if s.startswith('No ') else 'yes')
        elif m := re.fullmatch(r'Romberg’s test (not )?positive', s): put('romberg_sign', 'no' if m[1] else 'yes')
        elif m := re.fullmatch(r'Motor milestones (came late|on time)', s): put('motor_delay', 'yes' if m[1] == 'came late' else 'no')
        elif m := re.fullmatch(r'The start, before age 2, of (a suspected mitochondrial disease)', s): put('onset_known_as', 'word'); put('onset_is_of', m[1]); put('onset_group', 'under 2')
        elif m := re.fullmatch(rf'Began (?:at ({AGE})|before age (\d+)|between age (\d+) and (\d+)|at (\d+) to (\d+) months|in (infancy, which we count as before age 2|childhood|adolescence|childhood or adolescence))(?:, as ([^,]+(?:, perhaps with a neuropathy)?))?(, no age)?', s):
            one, before, low, high, first, last, word, of, _ = m.groups(); put('onset_is_of', of or 'a neuropathy'); put('onset_known_as', 'one age' if one else 'word' if word else 'range')
            if word: put('onset_group', 'under 2' if word.startswith('infancy') else 'childhood or adolescence, age not given')
            else: lo, hi = (decimal(one),) * 2 if one else (0, float(before)) if before else (float(low), float(high)) if low else (int(first) / 12, int(last) / 12); put('onset_min_years', lo); put('onset_max_years', hi)
        elif m := re.fullmatch(r'(Walks without an aid|Can still walk|Walks with braces|Walks with an aid|Can no longer walk)(?: at age ([\d.]+))?', s):
            way, lost = WALKS[m[1]]; put('walking', 'aid not stated' if 'Left open: whether with an aid' in ours else way); put('loss_of_ambulation', lost); put('walking_age_years', m[2])
        elif m := re.fullmatch(r'(?:At age ([\d.]+), c|C)annot walk \(wheelchair or bed\)', s): way, lost = WALKS['cannot walk']; put('walking', way); put('loss_of_ambulation', lost); put('walking_age_years', m[1])
        elif m := re.fullmatch(r'(Hands|Feet|Hands and feet): (.+)', s) if s.split(': ', 1)[-1] in WEAK else None:
            for limb in m[1].replace(' and f', ' F').split():
                yes, grade = WEAK[m[2]]; put(LIMB[limb][0], yes); put(LIMB[limb][1], grade)
        elif m := re.fullmatch(r'(Loss|No loss) of feeling(?:, vibration sense (not )?reduced)?', s): put('sensory_loss', 'yes' if m[1] == 'Loss' else 'no'); put('vibration_sense_reduced', None if 'vibration' not in s else 'no' if m[2] else 'yes')
        elif s == 'Vibration sense not reduced': put('vibration_sense_reduced', 'no')
        elif m := re.fullmatch(r'Reflexes of the (?:knees and ankles (\w+)|knees (\w+)(?:, of the ankles (\w+))?|ankles (\w+))', s): put('knee_reflexes', m[1] or m[2]); put('ankle_reflexes', m[1] or m[3] or m[4])
        elif m := re.fullmatch(r'Functional disability scale \(FDS\): (\S+)', s): put('fds', m[1])
        elif m := re.fullmatch(r'CMT neuropathy score \(CMTNS\): (\S+), version (.+)', s): put('cmtns', m[1]); put('cmtns_version', m[2])
        elif m := re.fullmatch(r'(CMT [^:]+): (.+)', s) if s.split(': ')[0] in SCORE else None: put('other_scores', '; '.join(f"{SCORE[m[1]]} {x.replace(' at the first visit', ' (first visit)').replace(' one year later', ' (one year later)')}" for x in m[2].split(', ')))
        elif s in SCANS: put('brain_mri', SCANS[s][0]); put('cerebellar_atrophy', SCANS[s][1])
        elif m := re.fullmatch(r'Type of nerve disease: (\w+)(?: \(axonal and demyelinating\))?', s): put('neuropathy_group', m[1])
        elif m := re.fullmatch(r'The nerves were tested at age ([\d.]+)', s): put('age_at_nerve_study_years', m[1])
        elif (m := re.fullmatch(r'((?:Median|Ulnar|Peroneal) nerve, motor|Sural nerve): (.+)', s[:at.start()] if at else s)):
            speed, size = NERVE[m[1]]; put('age_at_nerve_study_years', at and at[1][4:])
            if m[2] == 'no response': out['no response', m[1]] = (speed, size); continue
            for x in re.split(r', (?=response)', m[2]):
                k = re.fullmatch(r'(speed|response) (.+?)(?: (?:m/s|mV|µV))?(?: \(the mean of (.+)\))?', x); column = speed if k[1] == 'speed' else size; put(column, k[2])
                if k[3]: out['mean', column] = k[3].split(' and ')
        elif s in ('This person is ill', 'Counted as a person with CMT2E', 'Carries the change and is not ill'): put('affected', 'no' if 'not ill' in s else 'yes'); put('only_in_family_tree', 'yes' if s == 'This person is ill' else None)
        elif m := re.fullmatch(r'Ill, with (?:a )?(.+)', s): put('affected', 'yes'); put('disease', m[1])
        elif m := re.fullmatch(r'Perhaps the same person as (.+)', s): put('twice', m[1])
        elif s == 'Counted as two people': pass
        elif m := re.fullmatch(r'Not counted again: this is the person of (.+)', s): put('count_this_person', 'no'); put('again', m[1])
        elif m := re.fullmatch(r'Also found, in another gene: (.+)', s): put('other_genetic_findings', m[1])
        elif s == 'Taken to be another person, so not recorded for this one': put('other_genetic_findings', 'NR')
        else: unread.append(s)
    return out, unread


def printed(a, column, said):
    """Whether the numbers or words in a line are what the study has for this nerve, where the table can only say that it is no single number. Both sides stand in the line."""
    nerve = column.split('_')[0]; what = {'velocity': 'motor nerve conduction velocity', 'cmap': 'CMAP', 'snap': 'SNAP'}[column.split('_')[2] if 'velocity' in column else column.split('_')[1]]
    values = {re.sub(r'\s*–\s*', ' to ', e['value']) for e in data('electrophysiology') if (e['record_id'], e['nerve'], e['measure'], e['study_number']) == (a['record_id'], nerve, what, a['nerve_study_used'])}
    return bool(values) and all(x in values for x in said.split(' and '))


def relative(person):
    """What individuals.csv and families.csv hold on a relative who is ill, where it is open whether this person inherited the change. Otherwise None."""
    p = next(p for p in data('individuals') if p['record_id'] == person); tested = next((f['affected_relatives_without_it'] for f in data('families') if f['family_key'] == p['family_key']), 'NR')
    return 'does not have the change' if tested not in ('NR', '0') else 'has the change too' if 'may be new in this person' in p['inheritance_reported'] else None


def compared(a, lines, called=lambda person: person):
    """What the lines of one person say that the table does not, and the other way round. called gives the name of a person on the page."""
    said, wrong = {}, []
    for l in lines:
        values, unread = understood(l['ours']); wrong += [f"line {l['n']}: no rule reads {s!r}" for s in unread]
        for c, v in values.items():
            if c in said and said[c] != v: wrong.append(f'{c}: two lines say {said[c]} and {v}')
            said[c] = v
    for (what, nerve), columns in [(k, v) for k, v in said.items() if isinstance(k, tuple)]:
        if what == 'no response' and any(a[c] not in ('absent', 'NR') for c in columns if c) or what == 'no response' and not any(a[c] == 'absent' for c in columns if c): wrong.append(f'{nerve}: no response, and the table has {[a[c] for c in columns if c]}')
        if what == 'no response': said.update({c: a[c] for c in columns if c})
        if what == 'mean' and abs(sum(map(float, columns)) / len(columns) - float(a[nerve])) > .0051: wrong.append(f'{nerve}: {a[nerve]} is not the mean of {columns}')
    for c, v in said.items():
        if isinstance(c, tuple) or c in ('twice', 'again', 'only in the family', 'an ill relative'): continue
        t = a[c]
        if c in ('hand_weakness', 'foot_weakness') and t == 'NR' and v != 'NR': t = {'none': 'no', 'NR': 'NR'}.get(a[LIMB['Hands' if c[0] == 'h' else 'Feet'][1]], 'yes')
        if c == 'second_variant_id': t = t.split(':')[-1]
        if c == 'other_genetic_findings' and v != 'NR': t = v if t != 'NR' and re.sub(r'\W', '', v) in re.sub(r'\W', '', t) else t
        if v in (None, 'NR') and t == 'NR' or t == v: continue
        try: same = abs(float(t) - float(v)) < .006
        except ValueError: same = t == 'in words or a range' and printed(a, c, v)
        if not same: wrong.append(f'{c}: the page says {v}, the table {t}')
    if said.get('ataxia') == 'no': said.setdefault('sensory_ataxia', 'no')   # the one rules out the other
    for weak, grade in LIMB.values():
        if said.get(weak) == 'no': said.setdefault(grade, 'none')
    for c, v in a.items():
        if v != 'NR' and c not in said and c not in NOT_ASKED and not (c == 'onset_is_of' and a['onset_known_as'] == 'NR') and c != 'possible_repeat_of': wrong.append(f'{c}: the table has {v}, and no line says it')
    if 'twice' in said and a['possible_repeat_of'] == 'NR' and not any(a['record_id'] in b['possible_repeat_of'].split('; ') for b in data('analysis')) or 'twice' not in said and a['possible_repeat_of'] != 'NR': wrong.append('the line on a person who may stand here twice')
    if 'twice' in said:
        others = a['possible_repeat_of'].split('; ') if a['possible_repeat_of'] != 'NR' else [b['record_id'] for b in data('analysis') if a['record_id'] in b['possible_repeat_of'].split('; ')]; sources = {b['paper'] for b in data('analysis') if b['record_id'] in others}
        if said['twice'] != (f'one of {len(others)} in {min(sources)}' if len(others) > 2 and len(sources) == 1 else ' or '.join(map(called, others))): wrong.append(f"the page says perhaps the same as {said['twice']}, and the table names {others}")
    if 'again' in said and said['again'] not in {b['paper'] for d in data('duplicates') if d['verdict'] == 'same person' and a['record_id'] in (same := f"{d['first_records']}; {d['second_records']}".split('; ')) for b in data('analysis') if b['record_id'] in same and b['count_this_person'] == 'yes'}:
        wrong.append(f"{said['again']} is not the paper where this person counts")
    if (a['count_this_person'] == 'no' and a['affected'] == 'yes') != ('count_this_person' in said): wrong.append('the line on a person who is not counted again')
    if (a['affected'] != 'yes' or a['only_in_family_tree'] == 'yes') and 'affected' not in said: wrong.append('no line says whether this person is ill')
    if said.get('an ill relative') != relative(a['record_id']): wrong.append(f"a relative who is ill: the page says {said.get('an ill relative')}, and the tables {relative(a['record_id'])}")
    if said.get('only in the family') == ('no' if a['affected'] == 'no' else 'yes'): wrong.append('inheritance: in the family or of this person')
    shows = [c for c, v in said.items() if not isinstance(c, tuple) and v != 'NR' and (c in ('onset_known_as', 'neuropathy_group', 'affected', 'fds', 'cmtns', 'other_scores') or v == 'yes' and c in {*SIGNS.values(), 'romberg_sign', 'motor_delay', 'sensory_loss', 'hand_weakness', 'foot_weakness', 'loss_of_ambulation'} or c == 'walking' and 'with ' in v)]
    if not shows and 'affected' not in said: wrong.append('no line tells of an illness, or that there is none')
    return wrong


if __name__ == '__main__':
    folder = sys.argv[1]; load = lambda name: json.load(open(os.path.join(folder, name), encoding='utf-8'))
    screens, table, papers = {s['address']: s for s in load('seen.json')}, {a['record_id']: a for a in data('analysis')}, {p['source_id']: p for p in data('sources')}; wrong, count = [], 0
    called = lambda person: screens[f'#everyone/{person}']['title'].removesuffix(' ' + table[person]['protein_change']); squeezed = lambda words: re.sub(r'\s+', '', words); listed = collections.defaultdict(list)
    for l in read('accuracy', 'list-everyone.csv'): listed[l['record_id']].append(l)
    for person, a in table.items():
        s = screens[f'#everyone/{person}']; count += len(s['lines']); wrong += [f'{person}: {x}' for x in compared(a, s['lines'], called)]; mine = listed[person]
        if len(mine) != len(s['lines']): wrong.append(f'{person}: {len(s["lines"])} lines on the screen, {len(mine)} in the list'); continue
        for l, m in zip(s['lines'], mine):
            heads, cells = [h for h in m['heading'].split(' ; ') if h], m['words'].split(' ; ') if m['heading'].count(' ; ') else [m['words']]; over = heads[:len(heads) - len(cells)]
            want = '“' + m['words'] + '”' if m['words'] and not m['heading'] else ''.join([', '.join(over)] + [f'{h}:{c}' for h, c in zip(heads[len(over):], cells)]) if m['words'] else 'This paper does not say so. We worked it out, and the reason is given.'
            if squeezed(l['says']) != squeezed(want + (f"The paper explains: {m['note'].replace(' ; ', '; ')}" if m['note'] else '')): wrong.append(f"{person}, line {l['n']}: the words are {l['says'][:90]!r}, not {want[:90]!r}")
            if (l['ours'], l['why']) != (m['recorded'], m['why']) or m['words'] and (l['place'].lower(), l['link'].split('#')[0]) != (m['place'].lower(), m['link'].split('#')[0]): wrong.append(f"{person}, line {l['n']}: {l['ours']!r}, {l['place']!r} or {l['link'][:60]!r} is not as in the list")
            if m['words'] and not (ids := {a['source_id'], papers[a['source_id']]['pmcid'], papers[a['source_id']]['pmid'], papers[a['source_id']]['doi']} - {'NR', ''}) & {x for x in ids if x in l['link']} and not re.search(r'same person|Not counted again', l['ours']): wrong.append(f"{person}, line {l['n']}: the link leads to another paper, {l['link'][:80]}")
            if any(squeezed(w) not in squeezed(m['words']) for w in l['marked']): wrong.append(f"{person}, line {l['n']}: the marked words are not in the sentence")
    groups = collections.defaultdict(list)
    for a in table.values():
        groups['everyone'].append(a); groups[a['source_id']].append(a)
        if a['protein_change'] != 'NR' or a['dna_change'] != 'NR': groups[a['protein_change'] if a['protein_change'] != 'NR' else a['dna_change']].append(a)
    for name, people in groups.items():
        s = next((x for at, x in screens.items() if at.replace('%2A', '*').replace('%3E', '>') == '#' + name), None)
        if not s: wrong.append(f'no first screen for {name}'); continue
        every = [l for a in people for l in screens[f"#everyone/{a['record_id']}"]['lines']]
        for (words, to), lines in zip(s['buttons'], [every, [l for l in every if l['why']]]):
            n = re.search(r'([\d,]+)', words)
            if lines and (not n or int(n[1].replace(',', '')) != len(lines)) and len(lines) > 1: wrong.append(f'{name}: the button says {words!r}, and there are {len(lines)} lines')
            t = re.search(r'About (a minute|(\d+(?:\.5)?) (minutes?|hours?))$', words); need = sum(20 if l['why'] else 10 for l in lines) / 60
            if lines and (not t or not t[2] and need >= 1.5 or t[2] and abs(float(t[2]) * (60 if t[3][0] == 'h' else 1) - need) > (.51 if need < 12 else 2.6 if need < 55 else 15.1)): wrong.append(f'{name}: {words!r}, and {len(lines)} lines need {need:.1f} minutes at ten seconds for a plain one and twenty for one with a reason')
        if len(people) > 1 and sorted(p.split('/')[1].split('?')[0] for p in screens[f"{s['address']}/people"]['people']) != sorted(a['record_id'] for a in people): wrong.append(f'{name}: the list of people is not that of the table')
    clicked, saved, copied = load('clicked.json'), list(csv.DictReader(open(os.path.join(folder, 'cmt2e-my-answers.csv'), encoding='utf-8-sig', newline=''))), open(os.path.join(folder, 'copied.txt'), encoding='utf-8').read()
    for name, rows in (('file', saved), ('text', list(csv.DictReader(io.StringIO(copied[copied.index('"card"'):]))))):
        given = [[r['card'], int(r['kind'].split()[1]), r['answer'], r['note'], r['kind'] == f"line {r['kind'].split()[1]} of {r['card']}, with the rest"] for r in rows if r['answer']]; facts = all(r['fact'] == listed[r['card']][int(r['kind'].split()[1]) - 1]['recorded'] for r in rows if r['answer'])
        if given != clicked['answers'] or not facts or [[r['card'], r['note']] for r in rows if r['kind'] == 'left out'] != clicked['missing'] or [r['note'] for r in rows if r['kind'] == 'checked by'] != [clicked['who']]: wrong.append(f'the saved {name} is not what was clicked')
    print(f'{count} lines on {len(table)} people, {len(groups)} lists and {len(saved)} rows of a saved file: ' + (f'{len(wrong)} WRONG' if wrong else 'the page says what the table holds')); print('\n'.join(wrong[:60])); sys.exit(bool(wrong))
