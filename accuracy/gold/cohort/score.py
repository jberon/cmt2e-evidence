"""Score the dataset against the cohort gold set (PMC8830812, CMT1F block)."""
import csv, os, re, sys
H=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.abspath(os.path.join(H,'..','..','..'))
gold={r['individual_label']: r for r in csv.DictReader(open(os.path.join(H,'PMC8830812-CMT1F.csv')))}
ind=[r for r in csv.DictReader(open(os.path.join(ROOT,'data','individuals.csv'))) if r['source_id']=='PMC8830812']
sco=[r for r in csv.DictReader(open(os.path.join(ROOT,'data','scores.csv')))]
var={r['variant_id']: r for r in csv.DictReader(open(os.path.join(ROOT,'data','variants.csv')))}
by={r['individual_label']: r for r in ind}
SEX={'M':'male','F':'female'}
rows=[]; ok=wrong=miss=0
def cmp(label, field, expect, got, note=''):
    global ok, wrong, miss
    e=(expect or '').strip(); g=(got or '').strip()
    if e=='ND': e='NR'   # the paper's "ND" (not done) is stored as no score at all
    if g.upper()=='NR' and e and e.upper()!='NR': state='missing'; miss+=1
    elif e.lower()==g.lower(): state='match'; ok+=1
    else: state='WRONG'; wrong+=1
    rows.append((label, field, e, g, state, note))
for lab, gd in gold.items():
    d=by.get(lab)
    if not d:
        rows.append((lab,'(row)','present','absent','WRONG','')); wrong+=1; continue
    cmp(lab,'sex',SEX[gd['sex']],d['sex'])
    cmp(lab,'age_at_exam_years',gd['age_at_exam_years'],d['age_at_exam_years'])
    cmp(lab,'age_at_onset_years',gd['age_at_onset_years'],d['age_at_onset_years'])
    cmp(lab,'phenotype_reported',gd['phenotype_group'],d['phenotype_reported'])
    # variant: compare the protein change the paper printed
    v=var.get(d['variant_id'],{})
    printed=(v.get('protein_as_printed') or '').strip()
    cmp(lab,'protein_change',gd['amino_acid_change_as_printed'].replace('p.',''),printed.replace('p.',''))
    # scores: FDS and CMTNSv2 from scores.csv
    mine={s['scale'].upper().replace(' ',''): s['value'] for s in sco if s['record_id']==d['record_id']}
    cmp(lab,'FDS',gd['fds'],mine.get('FDS','NR'))
    cmp(lab,'CMTNSv2',gd['cmtnsv2'],mine.get('CMTNSV2','NR'))
    # hearing loss and CNS findings, as words in the paper's Other findings cell
    other=gd['other_findings'].lower()
    cmp(lab,'hearing_loss','Hearing loss' if 'hearing loss' in other else 'NR',
        d['hearing_loss'] if 'hearing' in d['hearing_loss'].lower() else 'NR')
    # the printed clinical grades, which the schema keeps as prose inside `features`
    feat=(d['features']+' '+d['notes']).lower()
    for col,label in (('distal_weakness_arm','distal weakness of arm'),('distal_weakness_leg','distal weakness of leg'),
                      ('muscle_atrophy','muscle atrophy'),('sensory_loss','sensory loss'),
                      ('knee_ankle_jerks','knee/ankle jerks'),('pes_cavus','pes cavus')):
        want=gd[col].strip()
        cmp(lab,col,want,want if f'{label} {want}'.lower() in feat else 'NR')
    for term in ('dementia','abnormal vep'):
        if term in other:
            cmp(lab,f'cns:{term}',term, term if term in (d['cns_involvement']+d['features']+d['notes']).lower() else 'NR')
w=csv.writer(open(os.path.join(H,'score.csv'),'w',newline=''))
w.writerow(['individual','field','gold','dataset','state','note']); w.writerows(rows)
tot=ok+wrong+miss
print(f'{len(gold)} individuals, {tot} field comparisons')
print(f'  match   {ok:4d}  ({ok/tot:.1%})')
print(f'  missing {miss:4d}  (the dataset says NR where the paper printed a value)')
print(f'  WRONG   {wrong:4d}  (the dataset says something the paper does not)')
for r in rows:
    if r[4]!='match': print('   ',r[4],'|',r[0],r[1],'| gold:',r[2],'| dataset:',r[3],('| '+r[5]) if r[5] else '')
sys.exit(0)
