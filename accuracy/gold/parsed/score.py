"""Score the dataset's 25 rows from PMID 32979786 against a deterministic parse of its Table 1.

The reference is built by splitting each printed table row on
whitespace and aligning it to the 25 patient columns, which only works where a row has exactly 25
values — 21 of the 22 data rows do. It therefore tests the one thing the extraction passes flagged
as a risk on this paper: whether values converted out of a PDF were assigned to the right patient.
"""
import csv, os, re, sys
H=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.abspath(os.path.join(H,'..','..','..'))
gold=list(csv.DictReader(open(os.path.join(H,'32979786-table1.csv'))))
ind={r['record_id']: r for r in csv.DictReader(open(os.path.join(ROOT,'data','individuals.csv')))
     if r['source_id']=='32979786'}
SEX={'F':'female','M':'male'}
DASH=str.maketrans({'\u2010':'-','\u2011':'-','\u2012':'-','\u2013':'-','\u2014':'-','\u2212':'-',
    '\u00fe':'+'})   # the PDF holds two of its plus signs as þ
def norm(s): return re.sub(r'\s+',' ',(s or '').strip().translate(DASH).lower())
rows=[]; ok=wrong=miss=0
def cmp(pid, field, want, got, note=''):
    global ok,wrong,miss
    w,g=norm(want),norm(got)
    if w in ('n/a','?','') and g in ('nr',''): state='correct (not stated in the table)'; ok+=1
    elif w==g: state='correct'; ok+=1
    elif g=='nr': state='MISSING'; miss+=1
    else: state='WRONG'; wrong+=1
    rows.append((pid,field,want,got,state,note))
# the printed marks, and what a row holding them should look like in `features`
MARKS={}   # the printed mark is compared as printed, with only dashes and case normalised
FEATURE_FIELDS=['HSP','LL spasticity','Proximal LL weakness','Balance difficulties','PTR',
 'Extensor plantar response','Urinary sphincter problems','Gait ataxia','Limb ataxia','MRI brain',
 'MRI spine','Polyneuropathy','Distal vibration sensation','Distal touch sensation',
 'Distal LL weakness','Pes cavus, claw toes','ATR','EMG abnormalities']
for g in gold:
    pid=g['patient'].rstrip('‡#*')
    rid=f'32979786-{pid}'
    d=ind.get(rid)
    if not d:
        rows.append((pid,'(row)','present','absent','WRONG','')); wrong+=1; continue
    cmp(pid,'sex',SEX.get(g['Sex'],g['Sex']),d['sex'])
    cmp(pid,'age_at_study',g['Age at study (y)'],d['age_at_exam_years'])
    cmp(pid,'age_at_onset',g['Age at onset (y)'],d['age_at_onset_years'])
    blob=norm(' | '.join(d[c] for c in ('features','notes','cns_involvement','phenotype_reported',
                                        'neuropathy_type_reported','first_symptom','ambulation')))
    for f in FEATURE_FIELDS:
        want=g.get(f,'')
        if norm(want) in ('n/a','?',''):           # nothing to find
            rows.append((pid,f,want,'(not stated)','correct (not stated in the table)','')); ok+=1
            continue
        lab=norm(f).rstrip('s') if False else norm(f)
        mark=want.strip()
        present = f'{lab} {norm(mark)}' in blob or f'{lab}: {norm(mark)}' in blob
        if present: rows.append((pid,f,want,'found with the same mark','correct','')); ok+=1
        else:
            labonly = lab in blob
            rows.append((pid,f,want,'label present, mark differs' if labonly else 'not recorded',
                         'WRONG' if labonly else 'MISSING','')); 
            if labonly: wrong+=1
            else: miss+=1
csv.writer(open(os.path.join(H,'score.csv'),'w',newline='')).writerows(
    [['patient','field','table','dataset','state','note']]+[list(r) for r in rows])
tot=ok+wrong+miss
print(f'{len(gold)} patients, {tot} comparisons against the parsed table')
print(f'  correct  {ok:4d}  ({ok/tot:.1%})')
print(f'  MISSING  {miss:4d}  (the table prints it, the dataset does not carry it)')
print(f'  WRONG    {wrong:4d}  (the dataset carries a different value)')
by={}
for r in rows:
    if r[4].startswith(('WRONG','MISSING')): by.setdefault((r[1],r[4]),[]).append(r[0])
for (f,st),ps in sorted(by.items()): print(f'    {st:8s} {f:28s} patients {",".join(ps)}')
