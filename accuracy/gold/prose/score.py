"""Score the dataset against the prose gold set (PMC5580821 case series).

Only facts stated in running text are scored, and each is scored in both directions: a fact the
paper gives for one patient and withholds from another must appear for the first and not the
second. That catches a pipeline that smears a paragraph across every patient in it."""
import csv, os
H=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.abspath(os.path.join(H,'..','..','..'))
gold=list(csv.DictReader(open(os.path.join(H,'PMC5580821-prose.csv'))))
ind={r['individual_label']: r for r in csv.DictReader(open(os.path.join(ROOT,'data','individuals.csv')))
     if r['source_id']=='PMC5580821'}
families={f['family_key']: f for f in csv.DictReader(open(os.path.join(ROOT,'data','families.csv')))}
biopsies=list(csv.DictReader(open(os.path.join(ROOT,'data','biopsies.csv'))))
KEY={'tongue hemiatrophy':['tongue hemiatrophy'],
     'mild cervical spinal cord volume loss':['cervical cord volume loss','cervical spinal cord volume loss'],
     'de novo':['de novo'],
     'paternity confirmed by short-tandem repeat analysis':['short-tandem','short tandem','paternity'],
     'sural nerve biopsy':['sural'],
     'thin myelin sheaths and onion bulbs':['onion'],
     'regeneration clusters':['regeneration cluster'],
     'optic nerve hypoplasia':['optic nerve hypoplasia'],
     'restless legs syndrome':['restless legs'],
     'hand tremor':['tremor in hands','hand tremor']}
rows=[]; right=0; missed=0; smeared=0
for g in gold:
    d=ind[g['individual_label']]
    blob=' | '.join(d[c] for c in ('features','notes','cns_involvement','hearing_loss','first_symptom',
                                   'inheritance_reported','variant_classification_reported','phenotype_reported'))
    blob=' | '.join([blob,families[d['family_key']]['notes']]+[b['site']+' '+b['findings'] for b in biopsies if b['record_id']==d['record_id']]).lower()
    present=any(k in blob for k in KEY[g['fact']])
    want = g['stated_in_paper']=='yes'
    if present==want: state='correct'; right+=1
    elif want: state='MISSED'; missed+=1
    else: state='SMEARED (given to a patient the paper withholds it from)'; smeared+=1
    rows.append((g['individual_label'], g['fact'], g['stated_in_paper'], 'yes' if present else 'no', state))
csv.writer(open(os.path.join(H,'score.csv'),'w',newline='')).writerows(
    [['individual','fact','paper_states_it','dataset_has_it','state']]+[list(r) for r in rows])
tot=len(rows)
print(f'{tot} prose facts scored across {len(ind)} patients')
print(f'  correct  {right:3d}  ({right/tot:.1%})')
print(f'  MISSED   {missed:3d}  (the paper states it, the dataset does not have it)')
print(f'  SMEARED  {smeared:3d}  (the dataset gives it to a patient the paper withholds it from)')
for r in rows:
    if r[4]!='correct': print('   ',r[4],'|','patient',r[0],'|',r[1])
