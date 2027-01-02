"""Ask PubMed and Europe PMC how many of the papers with affected people each of a few searches finds, and write tools/maps/searches.csv.

It looks for two sets: the papers here that describe someone with signs, and the papers on people with an NEFL change that could not be used (screening/not-included.csv).
Run it when papers are added, because answer_names.py counts on it. It needs the internet and takes about a minute.
PubMed searches titles, abstracts and index words. Europe PMC also searches the full text where it has it. Neither reads the extra files of a paper.
"""
import csv, datetime, json, os, time, urllib.parse, urllib.request
from common import ROOT, data, read

NAMES = ('CMT2E', 'CMT 2E', 'CMT type 2E', 'Charcot-Marie-Tooth type 2E', 'Charcot-Marie-Tooth disease type 2E', 'Charcot-Marie-Tooth disease axonal type 2E',
         'CMT1F', 'CMT 1F', 'CMT type 1F', 'Charcot-Marie-Tooth type 1F', 'Charcot-Marie-Tooth disease type 1F', 'Charcot-Marie-Tooth disease demyelinating type 1F',
         'CMTDIG', 'CMTDI-G', 'CMT DIG', 'DI-CMTG', 'Charcot-Marie-Tooth disease dominant intermediate G', 'dominant intermediate Charcot-Marie-Tooth disease type G',
         'CMT2B5', 'CMT 2B5', 'CMT type 2B5', 'Charcot-Marie-Tooth type 2B5', 'Charcot-Marie-Tooth disease type 2B5')
any_of = lambda words: ' OR '.join(f'"{w}"' for w in words)
NERVE, PROTEIN = ('Charcot-Marie-Tooth', 'neuropathy', 'neuropathies'), ('NF-L', 'neurofilament light')
ASKED = (('PubMed', 'CMT2E', '"CMT2E"'), ('PubMed', 'CMT2E or one of its three other names', any_of(NAMES)), ('PubMed', 'NEFL', '"NEFL"'), ('PubMed', 'NEFL or Charcot-Marie-Tooth', any_of(('NEFL', NERVE[0]))),
         ('PubMed', 'NEFL, or its older names with Charcot-Marie-Tooth or neuropathy', f'"NEFL" OR (({any_of(PROTEIN)}) AND ({any_of(NERVE)}))'),
         ('Europe PMC', 'CMT2E', '"CMT2E"'), ('Europe PMC', 'CMT2E or one of its three other names', any_of(NAMES)), ('Europe PMC', 'NEFL with Charcot-Marie-Tooth or neuropathy', f'"NEFL" AND ({any_of(NERVE)})'), ('Europe PMC', 'NEFL', '"NEFL"'),
         ('Europe PMC', 'NEFL or its older names, with Charcot-Marie-Tooth or neuropathy', f'({any_of(("NEFL", *PROTEIN))}) AND ({any_of(NERVE)})'))


def asked(url, **words):
    """An answer as JSON. PubMed refuses for a moment when it is asked too often, so ask again."""
    for _ in range(12):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, urllib.parse.urlencode(words).encode()), timeout=30) as r: return json.load(r)
        except (OSError, ValueError): time.sleep(2)
    raise SystemExit(f'try_searches.py: no answer from {url}')


def pubmed(words):
    out = asked('https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi', db='pubmed', retmode='json', retmax=500, term=words); time.sleep(.5)
    if 'esearchresult' not in out: return pubmed(words)
    return int(out['esearchresult']['count']), set(out['esearchresult']['idlist'])


def europe_pmc(words):
    out = asked('https://www.ebi.ac.uk/europepmc/webservices/rest/searchPOST', format='json', resultType='idlist', pageSize=500, query=words)
    return out['hitCount'], {x['id'] for x in out['resultList']['result']}


if __name__ == '__main__':
    pmid = {s['source_id']: s['pmid'] for s in data('sources')}; papers = {pmid[p['source_id']]: p['source_id'] for p in data('individuals') if p['affected'] == 'yes'}; rows = []
    closed = {r['pmid']: r['id'] for r in read('screening', 'not-included.csv') if r['pmid'].isdigit() and r['nefl_people'] != 'none'}   # papers on people with an NEFL change that could not be used
    for where, name, words in ASKED:
        if where == 'PubMed': full, of, ask, page = words, ' OR '.join(f'{i}[uid]' for i in {**papers, **closed}), pubmed, 'https://pubmed.ncbi.nlm.nih.gov/?term='
        else: full, of, ask, page = f'({words}) AND (SRC:MED)', ' OR '.join(f'EXT_ID:{i}' for i in {**papers, **closed}), europe_pmc, 'https://europepmc.org/search?query='
        everything, found = ask(full)[0], ask(f'({full}) AND ({of})')[1]; shut, found = found & set(closed), found & set(papers)
        rows.append({'where': where, 'search_for': name, 'exact_words': full, 'read_on': datetime.date.today().isoformat(), 'papers_in_all': everything, 'papers_looked_for': len(papers), 'papers_found': '; '.join(sorted(papers[i] for i in found)), 'unused_looked_for': len(closed), 'unused_found': '; '.join(sorted(closed[i] for i in shut)) or 'none', 'link': page + urllib.parse.quote(full)})
        print(f'{where}, {name}: {everything:,} papers in all, {len(found)} of the {len(papers)} here, and {len(shut)} of the {len(closed)} that could not be used')
    with open(os.path.join(ROOT, 'tools', 'maps', 'searches.csv'), 'w', encoding='utf-8', newline='') as f:
        out = csv.DictWriter(f, fieldnames=list(rows[0]), quoting=csv.QUOTE_ALL, lineterminator='\n'); out.writeheader(); out.writerows(rows)
