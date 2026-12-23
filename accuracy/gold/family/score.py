"""Score the dataset against the family-study gold set (PMC6859411, PMC13033916; 7 people)."""
import csv, os, re
H=os.path.dirname(os.path.abspath(__file__)); D=os.path.abspath(os.path.join(H,'..','..','..','data'))
rd=lambda n: list(csv.DictReader(open(os.path.join(D,n))))
ind={r['record_id']:r for r in rd('individuals.csv')}; var={r['variant_id']:r for r in rd('variants.csv')}
ep, sco = rd('electrophysiology.csv'), rd('scores.csv')
norm=lambda s: re.sub(r'[\s,;]+',' ',(s or '').strip().lower())
SEX={'F':'female','M':'male'}; rows=[]
def cmp(rid,field,want,got):
    if norm(want) in ('nr',''): return            # the gold set makes no claim here
    w,g=norm(want),norm(got)
    state='correct' if (w==g or w in g) else 'MISSING' if g in ('nr','') else 'DIFFERS'
    rows.append((rid,field,want,got,state))
def nerve(rid,name,measure,want):
    vals=[f"{e['value']} {e['unit']}" for e in ep if e['record_id']==rid and e['nerve']==name and e['measure']==measure]
    if norm(want) not in ('nr',''): rows.append((rid,measure,f'{name} {want}','; '.join(vals),'correct' if want in vals else 'DIFFERS' if vals else 'MISSING'))
for g in csv.DictReader(open(os.path.join(H,'gold.csv'))):
    rid=g['record_id']; d=ind[rid]; v=var[d['variant_id']]
    for f in ('family_id','individual_label','proband','relationship','zygosity','inheritance_reported',
              'age_at_onset_years','age_at_exam_years','first_symptom','ambulation','phenotype_reported'): cmp(rid,f,g[f],d[f])
    cmp(rid,'sex',SEX[g['sex']],d['sex'])
    cmp(rid,'variant_cdna',g['variant_cdna'].replace(' ',''),v['cdna_as_printed'].replace(' ',''))
    cmp(rid,'variant_protein',g['variant_protein'],v['protein_as_printed'])
    cmp(rid,'country_or_ancestry',g['country_or_ancestry'],d['ancestry'] if d['ancestry']!='NR' else d['country'])
    nerve(rid,g['motor_ncv_nerve'],'motor nerve conduction velocity',g['motor_ncv_value'])
    nerve(rid,g['cmap_nerve'],'CMAP',g['cmap_value'])
    if g['cmtns']!='NR': cmp(rid,'CMTNSv2',g['cmtns'].split()[0],next((s['value'] for s in sco if s['record_id']==rid and s['scale']=='CMTNSv2'),'NR'))
ok=sum(r[4]=='correct' for r in rows); print(f'7 people from 2 papers, {len(rows)} comparisons\n  correct  {ok:4d}  ({ok/len(rows):.1%})')
for r in rows:
    if r[4]!='correct': print('   ',r[4],'|',r[0],r[1],'| gold:',r[2],'| dataset:',r[3])
