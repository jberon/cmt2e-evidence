"""Release checks for the NEFL evidence base. Run from the dataset root.
Every check prints PASS or FAIL with the offending rows. A release requires all PASS."""
import csv, glob, re, sys, os
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'data')
P=os.path.join(os.path.dirname(os.path.abspath(__file__)),'papers')
def rd(n): return list(csv.DictReader(open(os.path.join(D,n))))
ind, ep, var, src, sco = rd('individuals.csv'), rd('electrophysiology.csv'), rd('variants.csv'), rd('sources.csv'), rd('scores.csv')
fails=[]
def check(name, bad, detail=lambda x:str(x)):
    if bad:
        fails.append(name)
        print(f'FAIL  {name}  ({len(bad)})')
        for b in bad[:12]: print('        ', detail(b))
        if len(bad)>12: print(f'         ... and {len(bad)-12} more')
    else: print(f'PASS  {name}')

texts={}
DASH=str.maketrans({'\u2010':'-','\u2011':'-','\u2012':'-','\u2013':'-','\u2014':'-','\u2212':'-'})
def ws(s):
    # whitespace and the several Unicode hyphens publishers use are normalised on both
    # sides before comparing; nothing else about the quote is touched.
    return re.sub(r'\s+',' ',s.translate(DASH))
def text(sid):
    if sid not in texts:
        for p in (f'{P}/full/{sid}.txt', f'{P}/mac/{sid}.txt', f'{P}/restricted/{sid}.txt', f'{P}/therapy/{sid}.txt', f'{P}/{sid}.txt'):
            if os.path.exists(p): texts[sid]=ws(open(p).read()); break
        else: texts[sid]=None
        # supplementary files, converted to text: papers/supplementary/<source_id>__<anything>.txt
        sup=sorted(glob.glob(f'{P}/supplementary/{sid}__*.txt'))
        if sup: texts[sid]=' '.join([texts[sid] or '']+[ws(open(p).read()) for p in sup])
    return texts[sid]
# The papers' own texts are not redistributed. Put your copies in papers/<source_id>.txt to re-run
# the quote check; without them it is reported as SKIPPED, never as a pass.

# 1 every quote is an exact substring of its source
bad=[]; compared=skipped=0
def tally(t,q):
    global compared,skipped
    if q and q.upper()!='NR':
        if t: compared+=1
        else: skipped+=1
for r in ind:
    t=text(r['source_id']); q=(r.get('quote') or '').strip(); tally(t,q)
    if q and q.upper()!='NR' and t and ws(q) not in t: bad.append((r['record_id'],q[:60]))
for r in ep:
    sid=r['record_id'].split('-')[0]; t=text(sid); q=(r.get('quote') or '').strip(); tally(t,q)
    if q and q.upper()!='NR' and t and ws(q) not in t: bad.append((r['record_id'],q[:60]))
for r in sco:
    t=text(r['record_id'].rsplit('-',1)[0]); q=(r.get('quote') or '').strip(); tally(t,q)
    if q and q.upper()!='NR' and t and ws(q) not in t: bad.append((r['record_id'],q[:60]))
if compared or bad: check(f'every quote is an exact substring of its source text ({compared} compared)', bad)
if skipped: print(f'SKIP  {skipped} quotes not compared: their source texts are not in papers/')

# 2 referential integrity
ids={r['record_id'] for r in ind}
vids={r['variant_id'] for r in var}
check('every variant_id on an individual exists in variants.csv',
      sorted({r['variant_id'] for r in ind if r['variant_id'] not in vids and r['variant_id'].upper()!='NR'}))
check('every variant in variants.csv has at least one carrier',
      sorted(vids - {r['variant_id'] for r in ind} - {r['second_variant_id'] for r in ind}))
check('every record_id in electrophysiology.csv exists in individuals.csv',
      sorted({r['record_id'] for r in ep} - ids))
check('every record_id in scores.csv exists in individuals.csv',
      sorted({r['record_id'] for r in sco} - ids))
check('every source_id on an individual exists in sources.csv',
      sorted({r['source_id'] for r in ind} - {r['source_id'] for r in src}))

# 3 numeric fields hold numbers
NUMF=['age_at_onset_years','age_at_exam_years','age_at_last_followup_years','deceased_age']
bad=[]
for r in ind:
    for f in NUMF:
        v=(r.get(f) or '').strip()
        if v and v.upper()!='NR' and not re.fullmatch(r'\d+(\.\d+)?', v): bad.append((r['record_id'],f,v))
check('numeric age fields contain only numbers or NR', bad)

# 4 a non-numeric onset is not also recorded as a number
bad=[(r['record_id'],r.get('onset_text')) for r in ind
     if (r.get('onset_text') or 'NR').upper()!='NR' and (r.get('age_at_onset_years') or 'NR').upper()!='NR'
     and not re.fullmatch(r'\d+(\.\d+)?', (r.get('onset_text') or '').strip())]
check('onset_text and age_at_onset_years are not both filled', bad)

# 5 controlled vocabulary
VOCAB={'sex':{'male','female','NR'},'zygosity':{'heterozygous','homozygous','compound heterozygous','hemizygous','NR'},
       'proband':{'yes','no','NR'},'segregation_confirmed':{'yes','no','NR'}}
bad=[(r['record_id'],f,r.get(f)) for r in ind for f,allowed in VOCAB.items() if (r.get(f) or 'NR').strip() not in allowed]
check('sex, zygosity, proband and segregation_confirmed use the controlled vocabulary', bad)

# 6 counts in sources match the rows
per={}
for r in ind: per[r['source_id']]=per.get(r['source_id'],0)+1
bad=[(r['source_id'],r.get('individuals_extracted'),per.get(r['source_id'],0)) for r in src
     if str(per.get(r['source_id'],0))!=(r.get('individuals_extracted') or '0').strip()]
check('individuals_extracted in sources.csv matches the rows present', bad)

# 7 every individual carries provenance
check('every individual has a quote', [r['record_id'] for r in ind if (r.get('quote') or 'NR').upper()=='NR'])
check('every individual is marked verified or not', [r['record_id'] for r in ind if (r.get('verified') or '').strip() not in ('yes','no')])

# 8 no duplicate keys
seen=set(); bad=[]
for r in ind:
    if r['record_id'] in seen: bad.append(r['record_id'])
    seen.add(r['record_id'])
check('record_id is unique', bad)

# 9 one finding is one nerve row, even if the two readings worded the measure differently
seen={}; bad=[]
for r in ep:
    k=tuple(r[c] for c in ('record_id','nerve','side','stimulation_site','segment','value','unit','age_at_study_years','study_number','quote'))
    if 'one pass only' in r['agreement'] and k in seen: bad.append((r['record_id'],r['nerve'],r['measure']))
    seen[k]=1
    if r['measure'].startswith('other, ') and any(x is not r and x['record_id']==r['record_id'] and x['nerve']==r['nerve'] and x['side']==r['side'] and x['measure']==r['measure'][7:] for x in ep): bad.append((r['record_id'],r['nerve'],r['measure']))
check('no nerve finding is recorded twice under two wordings', bad)

# 9b NR means "the paper does not say". A nerve row exists because the paper printed a result, so a
# bare NR there is a paper's own abbreviation (no response, non-reactive) that must be spelled out.
check('no nerve finding has a bare NR as its value', [(r['record_id'],r['nerve'],r['measure']) for r in ep if r['value'].strip() in ('','NR')])

# 10 models and therapies table
ther=rd('models_and_therapies.csv')
vids={v['variant_id'] for v in var}
check('every therapy row names a variant that exists, or NR',
      [(t['therapy_id'],t['variant_id']) for t in ther if t['variant_id']!='NR' and t['variant_id'] not in vids])
check('every therapy row carries a quote verified against its source',
      [t['therapy_id'] for t in ther if t.get('quote_verified')!='yes' or not (t.get('quote') or '').strip()])
check('every therapy row names a PMID and a year',
      [t['therapy_id'] for t in ther if not re.fullmatch(r'\d+', (t.get('pmid') or '').strip()) or not re.fullmatch(r'\d{4}', (t.get('year') or '').strip())])

# 11 the normalised classification column must come from the published mapping, and only from it
CMAP=os.path.join(os.path.dirname(os.path.abspath(__file__)),'classification_map.csv')
cmap={r['reported_verbatim']: r['normalised'] for r in csv.DictReader(open(CMAP))}
ALLOWED={'pathogenic','likely pathogenic','pathogenic or likely pathogenic',
         'uncertain significance','other scale','NR'}
check('every reported classification appears in classification_map.csv',
      sorted({i['variant_classification_reported'] for i in ind} - set(cmap)))
check('classification_normalised matches the mapping for every row',
      [(i['record_id'], i['variant_classification_reported'], i['classification_normalised'])
       for i in ind if cmap.get(i['variant_classification_reported'], i['classification_normalised'])
       != i['classification_normalised']])
check('classification_normalised uses only the controlled vocabulary',
      sorted({i['classification_normalised'] for i in ind} - ALLOWED))

print()
# 12 the tables worked out from the others are up to date
import importlib.util
def tool(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(os.path.dirname(D.rstrip(os.sep)), name + '.py'))
    module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module); return module
for table in ('phenotypes', 'analysis'):
    check(f'data/{table}.csv matches what make_{table}.py builds from the other files',
          [] if rd(table + '.csv') == tool('make_' + table).build() else [f'run make_{table}.py'])

print('RESULT:', ('all checks pass' + (' (quote check incomplete, see SKIP above)' if skipped else '')) if not fails else f'{len(fails)} check(s) failed')
sys.exit(1 if fails else 0)
