"""Write docs/genome/: every NEFL change that has a place on the genome, as a VCF file and as a BED file, for both builds of the genome map. And the
family trees as a PED file.

Genome browsers and other programs for genetics read these. NEFL runs backwards on chromosome 8, so the letters in them are the paired ones.
Run after make_phenopackets.py.
"""
import json, os, re
from urllib.parse import quote
from common import ROOT, data, many
from make_datapackage import PAGE, REPO
from make_phenopackets import vcf
from make_trees import parents, trees

FOLDER = 'docs/genome'
BUILDS = {'hg38': ('GRCh38', 'chr8', 145138636, 'genomic_grch38'), 'hg19': ('GRCh37', '8', 146364022, 'genomic_grch37')}   # the name of chromosome 8 in the VCF is the one that gnomAD uses
AREA = {'hg38': (24950900, 24956800), 'hg19': (24808413, 24814314)}
BLUE, GREY = '29,95,180', '107,119,133'
KNOWN = ('NR', 'not in ClinVar')
INFO = (('NAME', '1', 'String', 'Short name of the change'), ('HGVSC', '1', 'String', 'Change in the DNA, on NM_006158.5'), ('HGVSP', '1', 'String', 'Change in the protein, on NP_006149.2'),
        ('PEOPLE', '1', 'Integer', 'Published people here who carry it as their main NEFL change, each counted once. It does not show how common the change is'), ('FAMILIES', '1', 'Integer', 'Families of those people'),
        ('LABPAPERS', '1', 'Integer', 'Papers here with a laboratory study of it'), ('CLINVAR', '1', 'String', 'Class in ClinVar, read on 1 January 2027'), ('CLINVARID', '1', 'String', 'Number in ClinVar'), ('PAGE', '1', 'String', 'Its page in this dataset'))


def on_37(place):
    """The same place on GRCh37. That build is 142,486 lower here, and has one letter more in a run of C at c.1407 to c.1413."""
    return place - 142486 - (place < 24953552)


def changes():
    """Each change that has a place, from left to right: the row of variants.csv, that of variant_summary.csv, and the line of a VCF file on GRCh38."""
    counts, labs = {s['variant_id']: s for s in data('variant_summary')}, {}
    for m in data('models_and_therapies'):
        for i in m['variant_id'].split('; '): labs.setdefault(i, set()).add(m['pmid'])
    rows = [(v, counts[v['variant_id']] | {'labs': len(labs.get(v['variant_id'], ()))}, vcf(v['spdi'])) for v in data('variants') if v['spdi'] != 'NR']
    return sorted(rows, key=lambda r: (int(r[2]['pos']), r[2]['ref'], r[2]['alt']))


def name(v):
    return v['protein_short'] if v['protein_short'] != 'NR' else v['cdna_normalised']


def as_vcf(build, version):
    title, chromosome, length, _ = BUILDS[build]
    out = ['##fileformat=VCFv4.3', f'##source=CMT2E evidence {version}, {REPO}', f'##reference={title}', f'##contig=<ID={chromosome},length={length},assembly={title}>'] + [f'##INFO=<ID={i},Number={n},Type={kind},Description="{words}">' for i, n, kind, words in INFO]
    out.append('\t'.join(('#CHROM', 'POS', 'ID', 'REF', 'ALT', 'QUAL', 'FILTER', 'INFO')))
    for v, s, line in changes():
        place = int(line['pos']); known = lambda column: v[column] if v[column] not in KNOWN else None
        info = {'NAME': name(v), 'HGVSC': v['cdna_normalised'], 'HGVSP': known('protein_normalised'), 'PEOPLE': s['people'], 'FAMILIES': s['families'], 'LABPAPERS': s['labs'], 'CLINVAR': known('clinvar_class'), 'CLINVARID': known('clinvar_id'), 'PAGE': f"{PAGE}#/change/{quote(name(v), safe='*')}"}
        out.append('\t'.join((chromosome, str(place if build == 'hg38' else on_37(place)), known('dbsnp') or '.', line['ref'], line['alt'], '.', '.', ';'.join(f"{k}={re.sub(r'[ ,;]+', '_', str(x))}" for k, x in info.items() if x is not None))))
    return out


def letters(text):
    """The first and last letter that the name of a change on the genome points at. For letters put in between two others, those two."""
    first, last = re.search(r'g\.(\d+)(?:_(\d+))?', text).groups()
    return int(first), int(last or first)


def span(v, build, line):
    """The same, and for a repeat that has lost one unit, that unit."""
    text = v[BUILDS[build][3]]; first, last = letters(text)
    return first, first + len(line['ref']) - 2 if '[' in text else last


def as_bed(build):
    out = [f'track name="CMT2E evidence" description="NEFL changes: blue with people here, grey without" visibility=pack itemRgb="On" url="{PAGE}#/change/$$"']
    for v, s, line in changes():
        first, last = span(v, build, line); colour = BLUE if int(s['people']) else GREY
        out.append('\t'.join(('chr8', str(first - 1), str(last), name(v), '0', '-', str(first - 1), str(last), colour)))
    return out


def as_ped():
    """The family trees, one line for each person: family, person, father, mother, sex, illness, and the two copies of the gene, 1 for normal and 2 for changed.
    Such files want both parents or none, a man as father and a woman as mother, and one person on each line. They read 0 as not known."""
    out = [('#FID', 'IID', 'PAT', 'MAT', 'SEX', 'PHENO', 'A1', 'A2')]
    for key, people in trees().items():
        fathers, mothers = ({p[k] for p in people} for k in ('father', 'mother'))
        for p in people:
            who, two = f"{key}-{p['person']}", ['0', '0']
            for i, (k, end, sex) in enumerate((('father', 'f', '1'), ('mother', 'm', '2'))):
                if p[k] != 'NR': two[i] = f'{key}-{p[k]}'
                elif parents(p): two[i] = who + end; out.append((key, two[i], '0', '0', sex, '0', '0', '0'))   # the parent whom the picture leaves out
            sex = '1' if p['person'] in fathers else '2' if p['person'] in mothers else {'male': '1', 'female': '2', 'NR': '0'}[p['sex']]
            line = (*two, sex, {'yes': '2', 'no': '1'}.get(p['affected'], '0'), *(('0', '0') if p['carries_change'] == 'NR' else {'0': '11', '1': '12', '2': '22', 'NR': '12'}[p['copies_of_change']]))
            out += [(key, who + letter, *line) for letter in 'abcdefgh'[:int(p['people'])]] if p['people'] != '1' else [(key, who, *line)]
    return ['\t'.join(line) for line in out]


def browser(build, first=None, last=None):
    """A link that opens the UCSC Genome Browser with these changes, at one of them or at the whole gene."""
    a, b = (first - 20, last + 20) if first else AREA[build]
    mark = f"&highlight={build}.chr8%3A{first}-{last}%23ffe9a8" if first else ''
    return f"https://genome.ucsc.edu/cgi-bin/hgTracks?db={build}&position=chr8%3A{a}-{b}{mark}&hgct_customText={quote(f'{PAGE}genome/nefl-changes.{build}.bed', safe='')}"


def igv(build):
    first, last = AREA[build]
    return f"https://igv.org/app/?genome={build}&locus=chr8%3A{first}-{last}&file={quote(f'{PAGE}genome/nefl-changes.{build}.bed', safe='')}"


def guide():
    rows, all_ = changes(), data('variants'); without = [v['variant_id'].split(':')[1] for v in all_ if v['spdi'] == 'NR']
    return ['# Files for genome browsers and pedigree programs', '', f'{len(rows)} NEFL changes: every one in [`variants.csv`](../../data/variants.csv) that has a place on the genome. ' + (f"The one without a place is {', '.join(without)}, which a paper prints but which is not possible." if len(without) == 1 else ''), '',
            '| | GRCh38 (hg38) | GRCh37 (hg19) |', '|---|---|---|',
            f"| Look at them in the UCSC Genome Browser | [open]({browser('hg38')}) | [open]({browser('hg19')}) |", f"| Look at them in IGV, in the browser | [open]({igv('hg38')}) | [open]({igv('hg19')}) |",
            '| VCF, for programs that work with variants | [`nefl-changes.GRCh38.vcf`](nefl-changes.GRCh38.vcf) | [`nefl-changes.GRCh37.vcf`](nefl-changes.GRCh37.vcf) |', '| BED, for genome browsers | [`nefl-changes.hg38.bed`](nefl-changes.hg38.bed) | [`nefl-changes.hg19.bed`](nefl-changes.hg19.bed) |', '',
            f'A blue mark is a change that people here carry ({many(sum(int(s["people"]) > 0 for _, s, _ in rows), "change")}). A grey one is only named in a paper or in ClinVar. In the UCSC Genome Browser, click on a mark and then on the name after "Outside Link" for the page of that change.', '',
            '- NEFL runs backwards on chromosome 8. So the letters in the files are the paired ones, and c.293A>G stands there as T>C.', '- `PEOPLE` in the VCF files is the number of published people here. It does not show how common a change is.', '- Chromosome 8 is `chr8` in the VCF for GRCh38 and `8` in the one for GRCh37, as in the files of gnomAD.',
            '- Where some letters are lost or added, the VCF puts the change as far to the left as it can stand, which is the rule for such files.', '', *about_ped(), '', 'Written by `tools/make_genome_files.py` from the files in `data/`. Do not edit by hand.']


def about_ped():
    T = trees(); everyone = [p | {'key': key} for key, people in T.items() for p in people]; name_ = lambda p: f"`{p['key']}-{p['person']}`"
    several, alone, unseen = ([p for p in everyone if keep(p)] for keep in (lambda p: p['people'] != '1', lambda p: len(parents(p)) == 1, lambda p: p['sex'] == 'NR' and any(p['person'] in parents(c) for c in T[p['key']])))
    twins = [p for p in everyone if p['twin_of'] != 'NR']; F = {f['family_key']: f for f in data('families')}; number = lambda ps: sum(int(p['people']) for p in ps)
    well = [p for p in everyone if p['affected'] == 'no']; unread = [p for p in well if p['carries_change'] == 'NR']; one = [p for p in everyone if p['carries_change'] == 'yes' and p['copies_of_change'] == 'NR']
    new = [key for key, people in T.items() if any(p['result_known_from'] == 'de novo statement' for p in people)]; two = [key for key, people in T.items() if any(p['copies_of_change'] == '2' for p in people)]
    if any(F[p['key']]['de_novo'] == 'NR' and p['key'] in two for p in one): raise SystemExit('about_ped(): someone in a recessive family has an unknown number of changed copies')
    if len(twins) != 2: raise SystemExit('about_ped(): the text speaks of one pair of twins')
    return ['## Family trees', '', f"[`nefl-family-trees.ped`](nefl-family-trees.ped) has the {len(T)} [family trees](../../summaries/TREES.md) that the papers print, for programs that read pedigrees. They are the same people as in [`family_trees.csv`](../../data/family_trees.csv).", '',
            '- The columns are family, person, father, mother, sex (1 man, 2 woman, 0 not shown), illness (1 not affected, 2 affected, 0 not known or only suspected) and the two copies of the gene (1 normal, 2 changed, 0 not known). This is the usual form of such files. It has one marker, so a program that asks for a map file needs this one line: `8 NEFL 0 24950955`.',
            f'- For {len(one)} people the paper only says that they carry the change. They stand as `1 2`, one changed copy, which is a guess here: in their families the change is new or passes from parent to child ({", ".join(map(name_, one))}).', '',
            '**Before you calculate with it:**', '',
            f'- **People without signs may still fall ill.** {number(well)} people are marked as not affected, and {number(unread)} of them have no result. The pictures give no age for any of them, and the disease can begin at 70. For most purposes, set the illness of everyone who is marked 1 to 0, and count affected people only.',
            f'- **{len(new)} families will fail a check of inheritance**, because the change is new in the child: {", ".join(f"`{key}`" for key in new)}. The {2 * len(new)} parents stand as `1 1` because the papers call the change new.',
            f'- The one marker stands for {len({F[key]["variant_id"] for key in T})} different changes, one in each family. Do not read it as one variant that all families share.',
            f'- In {len(two)} family (`{two[0]}`) it takes two changed copies to fall ill, and in the others one.',
            '- Of the 13 families with T88P in the paper of `32979786-F1`, 10 are related, and the paper does not say which. So do not count them as separate ones.', '',
            '**How the drawings became lines:**', '',
            f"- A symbol that stands for several people has a line for each of them, with a, b and c after its number ({', '.join(map(name_, several))}).",
            f"- Such files need both parents or none. Where the picture has only one, the other is added with nothing known ({', '.join(map(name_, alone))}).",
            f"- They also need a man as father and a woman as mother. The picture does not show who is which of {' and '.join(map(name_, unseen))}, so that is a guess here.",
            f"- They have no place for twins. {' and '.join(map(name_, twins))} are twins."]


def build():
    """Every file for docs/genome/, by name."""
    version = json.load(open(os.path.join(ROOT, 'datapackage.json'), encoding='utf-8'))['version']
    files = {f'nefl-changes.{BUILDS[b][0]}.vcf': as_vcf(b, version) for b in BUILDS} | {f'nefl-changes.{b}.bed': as_bed(b) for b in BUILDS} | {'nefl-family-trees.ped': as_ped(), 'README.md': guide()}
    return {n: '\n'.join(lines) + '\n' for n, lines in files.items()}


if __name__ == '__main__':
    os.makedirs(os.path.join(ROOT, FOLDER), exist_ok=True)
    for file, body in build().items():
        with open(os.path.join(ROOT, FOLDER, file), 'w', encoding='utf-8', newline='') as f: f.write(body)
    print(f'{FOLDER}/: {len(changes())} changes on both builds of the genome, and {len(as_ped()) - 1} people in {len(trees())} family trees')
