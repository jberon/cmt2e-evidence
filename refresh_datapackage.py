"""Recompute every file hash, byte size and row count in data/datapackage.json.

Run from the dataset root after any change to a CSV in data/:
    python3 -I refresh_datapackage.py
It changes only `hash`, `bytes` and `rowCount`. Everything else — the version, the field
descriptions, the licence — is edited by hand, on purpose.
"""
import csv, hashlib, json, os, sys
ROOT=os.path.dirname(os.path.abspath(__file__)); DP=os.path.join(ROOT,'data','datapackage.json')
dp=json.load(open(DP)); changed=[]
for res in dp['resources']:
    p=os.path.join(ROOT,'data',os.path.basename(res['path']))
    if not os.path.exists(p): sys.exit(f'missing: {res["path"]}')
    b=open(p,'rb').read()
    new={'hash':'sha256:'+hashlib.sha256(b).hexdigest(),'bytes':len(b),
         'rowCount':sum(1 for _ in csv.DictReader(open(p)))}
    for k,v in new.items():
        if res.get(k)!=v: changed.append(f'{res["path"]}: {k} {res.get(k)} -> {v}'); res[k]=v
json.dump(dp,open(DP,'w'),indent=1); open(DP,'a').write('\n')
print('\n'.join(changed) if changed else 'datapackage.json already current')
