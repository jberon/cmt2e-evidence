"""Write phenopackets/ and docs/phenopackets.zip: one file per person in the GA4GH Phenopacket format (version 2.0), which programs for
genetics read.

A file holds what the format has a place for: sex, age, the disease and when it began, the signs that the paper reports or rules
out, and the NEFL change. A person who is in two papers has one file. phenopackets/README.md says what each part means.
Run after make_datapackage.py. The names of the diseases are in maps/disease_map.csv, and maps/hpo_broader.csv says which sign
is a broader form of which.
"""
import glob, io, json, os, re, zipfile
from common import EXONS, PAIR, ROOT, coding, counted, data, diseases, number, read
from make_datapackage import PAGE, cited

FOLDER = 'phenopackets'
GENE = {'valueId': 'HGNC:7739', 'symbol': 'NEFL'}
ECO = {'id': 'ECO:0007539', 'label': 'author statement supported from referenced clinical study used in automatic assertion'}
ZYGOSITY = {'heterozygous': {'id': 'GENO:0000135', 'label': 'heterozygous'}, 'homozygous': {'id': 'GENO:0000136', 'label': 'homozygous'}}
CLASSES = {'pathogenic': 'PATHOGENIC', 'likely pathogenic': 'LIKELY_PATHOGENIC', 'uncertain significance': 'UNCERTAIN_SIGNIFICANCE'}
CONGENITAL, INFANTILE, PEDIATRIC = ({'id': i, 'label': l} for i, l in (('HP:0003577', 'Congenital onset'), ('HP:0003593', 'Infantile onset'), ('HP:0410280', 'Pediatric onset')))
# When a paper gives no age for the beginning, only a word. "Early-onset" and "adolescence" have no term that fits.
WORDS = {'infancy': INFANTILE, 'childhood': PEDIATRIC, 'pediatric-onset': PEDIATRIC, 'lifelong history; gait instability had been present since childhood': PEDIATRIC,
         'since early infancy/childhood (exact age of onset not known); early childhood (exact age not determined)': PEDIATRIC, 'early-onset': None, 'adolescence': None}
# The authors leave it open whether NEFL is the cause: the first in words ("Further clinical evaluation is underway"), the second because the predictions disagree.
OPEN = {'PMC13580031-1': 'IN_PROGRESS', 'PMC4367087-2': 'COMPLETED'}
SOURCES = {  # what the prefixes stand for
    'HP': ('hp', 'Human Phenotype Ontology', 'http://purl.obolibrary.org/obo/hp.owl', '2026-12-09', 'http://purl.obolibrary.org/obo/HP_'),
    'MONDO': ('mondo', 'Mondo Disease Ontology', 'http://purl.obolibrary.org/obo/mondo.owl', '2026-12-01', 'http://purl.obolibrary.org/obo/MONDO_'),
    'OMIM': ('omim', 'Online Mendelian Inheritance in Man', 'https://www.omim.org', 'read 2026-12-23', 'https://www.omim.org/entry/'),
    'GENO': ('geno', 'Genotype Ontology', 'http://purl.obolibrary.org/obo/geno.owl', '2026-02-02', 'http://purl.obolibrary.org/obo/GENO_'),
    'HGNC': ('hgnc', 'HUGO Gene Nomenclature Committee', 'https://www.genenames.org', 'read 2026-12-23', 'https://www.genenames.org/data/gene-symbol-report/#!/hgnc_id/HGNC:'),
    'ECO': ('eco', 'Evidence and Conclusion Ontology', 'http://purl.obolibrary.org/obo/eco.owl', '2026-12-15', 'http://purl.obolibrary.org/obo/ECO_')}


def age(years):
    """1.5 as P1Y6M, and 0 as P0D."""
    whole, months = int(float(years)), round((float(years) % 1) * 12, 1)
    if abs(months - round(months)) > 0.1: raise SystemExit(f'{years} years is not a number of months')
    return {'iso8601duration': 'P' + (f'{whole}Y' if whole else '') + (f'{round(months)}M' if months else '') if whole or months else 'P0D'}


def onset(a, words):
    """When the disease began: an age, a range, or the nearest standard word. None if the paper does not say."""
    first, last = a['onset_min_years'], a['onset_max_years']
    if first == 'NR': return {'ontologyClass': WORDS[words.lower()]} if words != 'NR' and WORDS[words.lower()] else None
    if first != last: return {'ageRange': {'start': age(first), 'end': age(last)}}
    return {'ontologyClass': CONGENITAL} if number(first) == 0 else {'age': age(first)}


def base(place):
    """The letter at a place on chromosome 8 (GRCh38, counted from 1), if it is in the coding part of NEFL."""
    first = 1
    for last, top in EXONS:
        if first <= top - place <= last: return PAIR[coding()[top - place - 1]]
        first = last + 1
    raise SystemExit(f'{place} is not in the coding part of NEFL')


def vcf(spdi):
    """The change as a line of a VCF file. A deletion there starts with the letter before it, as far to the left as it can stand."""
    _, start, old, new = spdi.split(':')
    start = int(start) + 1
    while old and new and old[-1] == new[-1]: old, new = old[:-1], new[:-1]
    if not old or not new: start, old, new = start - 1, base(start - 1) + old, base(start - 1) + new
    return {'genomeAssembly': 'hg38', 'chrom': 'chr8', 'pos': str(start), 'ref': old, 'alt': new}


def descriptor(v, zygosity):
    known = lambda x: x not in ('NR', 'not in ClinVar')
    names = [('hgvs.c', 'NM_006158.5:' + v['cdna_normalised'], v['cdna_normalised']), ('hgvs.p', 'NP_006149.2:' + v['protein_normalised'], v['protein_normalised']), ('hgvs.g', v['genomic_grch38'], v['genomic_grch38']), ('spdi', v['spdi'], v['spdi'])]
    numbers = ['clinvar:' + v['clinvar_id'].lstrip('VC0')] * known(v['clinvar_id']) + ['dbsnp:' + v['dbsnp']] * known(v['dbsnp'])
    return {
        'id': v['variant_id'], 'label': 'NEFL ' + (v['protein_short'] if known(v['protein_short']) else v['cdna_normalised']),
        'geneContext': GENE, 'expressions': [{'syntax': kind, 'value': value} for kind, value, there in names if known(there)],
        **({'vcfRecord': vcf(v['spdi'])} if known(v['spdi']) else {}),
        **({'xrefs': numbers} if numbers else {}),
        'moleculeContext': 'genomic', **({'allelicState': ZYGOSITY[zygosity]} if zygosity in ZYGOSITY else {})}


def features(rows, broader, paper):
    """The signs. Of two present signs, a broader one says nothing more than the exact one, and the format wants only the exact one."""
    said = {status: {} for status in ('present', 'absent')}
    for r in rows:
        if r['status'] in said: said[r['status']].setdefault((r['hpo_id'], r['hpo_label']), []).append(r['wording'])
    implied = {b for i, _ in said['present'] for b in broader[i]}
    out = []
    for status, signs in said.items():
        for (i, label), words in signs.items():
            if i in implied or status == 'absent' and any(b in {x for x, _ in said['absent']} for b in broader[i]): continue
            out.append({'type': {'id': i, 'label': label}, **({'excluded': True} if status == 'absent' else {}), 'evidence': [{'evidenceCode': ECO, 'reference': {'id': paper, 'description': '; '.join(dict.fromkeys(words))}}]})
    return out


def packets():
    """Every person who is counted, by record_id."""
    V, S, A = ({r[key]: r for r in data(table)} for table, key in (('variants', 'variant_id'), ('sources', 'source_id'), ('analysis', 'record_id')))
    broader = {r['hpo_id']: r['broader'].split('; ') for r in read('tools', 'maps', 'hpo_broader.csv')}
    names = {i: {'id': m['disease_id'], 'label': m['disease_label']} for i, m in diseases().items()}
    signs, people, out = {}, data('individuals'), {}
    for r in data('phenotypes'): signs.setdefault(r['record_id'], []).append(r)
    for p in filter(counted, people):
        me, a, s = p['record_id'], A[p['record_id']], S[p['source_id']]
        paper, ill = 'PMID:' + s['pmid'], p['affected']
        disease = names[p['record_id']]
        ages = [number(p[c]) for c in ('age_at_exam_years', 'age_at_last_followup_years') if number(p[c]) is not None]
        maybe = p['classification_normalised'] == 'uncertain significance' or me in OPEN
        status, progress = ('CANDIDATE', OPEN.get(me, 'COMPLETED')) if maybe else ('CAUSATIVE', 'SOLVED')
        if ill != 'yes': status, progress = 'UNKNOWN_STATUS', 'UNKNOWN_PROGRESS'
        began, other = onset(a, p['onset_text']), a['onset_is_of'] if a['onset_is_of'] not in ('NR', 'a neuropathy') and 'nerve' not in a['onset_is_of'] else ''
        if other and re.search('neuropathy|Charcot', disease['label']): began = None  # the paper says when the other signs began, not the disease named here
        change = lambda variant, how, kind: {'subjectOrBiosampleId': me, 'interpretationStatus': how, **({'gene': GENE} if variant == 'NR' else {'variantInterpretation': {
            'acmgPathogenicityClassification': kind, 'therapeuticActionability': 'UNKNOWN_ACTIONABILITY', 'variationDescriptor': descriptor(V[variant], p['zygosity'])}})}
        found = [change(p['variant_id'], status, CLASSES.get(p['classification_normalised'], 'NOT_PROVIDED'))]
        if p['second_variant_id'] != 'NR': found.append(change(p['second_variant_id'], 'UNKNOWN_STATUS', 'NOT_PROVIDED'))
        twins = [x['record_id'] for x in people if x['duplicate_of'] == me]
        summary = [f"The paper calls the illness: {p['phenotype_reported']}." if p['phenotype_reported'] != 'NR' else '', f"It calls the change: {p['variant_classification_reported']}." if p['variant_classification_reported'] != 'NR' else '',
                   f"The paper says when {other} began ({p['onset_text'] if p['age_at_onset_years'] == 'NR' else 'age ' + p['age_at_onset_years']}), not when a nerve disease did." if other else '',
                   'This person carries the change without signs of the disease.' if ill == 'no' else 'The paper does not say whether this person is ill.' if ill == 'NR' else '',
                   f"The same person is also {' and '.join(twins)} in the dataset." if twins else '', 'This may be the same person as someone else in the dataset; see data/duplicates.csv.' if p['duplicate_of'] != 'NR' else '']
        packet = {
            'id': me,
            'subject': {'id': me, **({'alternateIds': [p['individual_label']]} if p['individual_label'] != 'NR' else {}), **({'timeAtLastEncounter': {'age': age(max(ages))}} if ages else {}),
                        **({'vitalStatus': {'status': 'DECEASED', 'timeOfDeath': {'age': age(p['deceased_age'])}}} if p['deceased_age'] != 'NR' else {}), 'sex': {'NR': 'UNKNOWN_SEX'}.get(p['sex'], p['sex'].upper())},
            'phenotypicFeatures': features(signs.get(me, []), broader, paper),
            'interpretations': [{'id': me, 'progressStatus': progress, 'diagnosis': {'disease': disease, 'genomicInterpretations': found}, 'summary': ' '.join(filter(None, summary))}],
            'diseases': [] if ill == 'NR' else [{'term': disease, **({'excluded': True} if ill == 'no' else {}), **({'onset': began} if began and ill == 'yes' else {})}]}
        used = {i.split(':')[0] for i in re.findall(r'"(?:id|valueId)": "([A-Z]+:\d+)"', json.dumps(packet))} - {'PMID'}
        packet['metaData'] = {
            'created': cited('date-released') + 'T00:00:00Z', 'createdBy': f"CMT2E evidence {cited('version')}, {PAGE}#/person/{me} (read by AI; {'a' if p['verified'] == 'yes' else 'no'} person has checked the whole record)",
            'resources': [dict(zip(('id', 'name', 'url', 'version', 'namespacePrefix', 'iriPrefix'), (*x[:4], prefix, x[4]))) for prefix, x in SOURCES.items() if prefix in used],
            'phenopacketSchemaVersion': '2.0', 'externalReferences': [{'id': paper, 'reference': f"https://pubmed.ncbi.nlm.nih.gov/{s['pmid']}/", 'description': re.sub('<[^>]+>', '', s['title'])}]}
        out[me] = {k: v for k, v in packet.items() if v != []}
    return out


def build():
    return {f'{me}.json': json.dumps(packet, indent=2, ensure_ascii=False) + '\n' for me, packet in packets().items()}


def packed(files):
    """All of them in one zip file, the same to the last byte each time."""
    out = io.BytesIO()
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
        for name, body in sorted(files.items()): z.writestr(zipfile.ZipInfo(f'cmt2e-evidence-phenopackets/{name}', (2026, 1, 1, 0, 0, 0)), body, zipfile.ZIP_DEFLATED)
    return out.getvalue()


if __name__ == '__main__':
    files, folder = build(), os.path.join(ROOT, FOLDER)
    os.makedirs(folder, exist_ok=True)
    for path in glob.glob(os.path.join(folder, '*.json')):
        if os.path.basename(path) not in files: os.remove(path)
    for name, body in files.items():
        with open(os.path.join(folder, name), 'w', encoding='utf-8') as f: f.write(body)
    with open(os.path.join(ROOT, 'docs', 'phenopackets.zip'), 'wb') as f: f.write(packed(files))
    print(f'phenopackets/: {len(files)} people')
