"""How many people on record would fit a study? Works out again, from the public files and with other tools than the page itself used, what the page says:
https://jberon.github.io/cmt2e-evidence/#/fit

Needs Python 3 with pandas. Run it with the link of a view, from the button "Copy a link to this view":
    python3 who-would-fit.py "https://jberon.github.io/cmt2e-evidence/#/fit?change=N98S&measure=feet&from=5&to=17" [folder that holds the whole dataset]
Without a folder it reads the newest files from the web. It prints who fits, who may fit, who of them has a value, and how far the number of families carries.
"""
import math
import sys
import urllib.parse
import pandas as pd

WEB = 'https://raw.githubusercontent.com/jberon/cmt2e-evidence/main'
ARM, LEG = ['ulnar', 'median'], ['tibial', 'peroneal', 'sural']
WEAK = {'none': 0, 'grade 4': 1, 'below grade 4': 2, 'reaches the upper arm or thigh': 3}
SEVERAL = ['arms', 'legs', 'balance', 'mobility']   # parts of a score, several tests together, so there is no single number
EVENTS = ['loss', 'milestones']   # the age of an event, such as the first steps, is not an age at which someone was tested


class Record:
    """Everyone with signs of the disease, each once, and every published value of what a study would measure."""

    def __init__(self, folder=WEB):
        table = lambda name: pd.read_csv(f'{folder}/data/{name}.csv', dtype=str, na_values='NR', keep_default_na=False)
        people = table('analysis'); self.people = people[people.count_this_person.eq('yes') & people.affected.eq('yes')].set_index('record_id')
        values = table('baseline_values').assign(order=lambda t: range(len(t))); values['age'] = pd.to_numeric(values.age_years); values['number'] = pd.to_numeric(values.value_number); self.values = values
        tested = values[~values.measure.isin(EVENTS)].dropna(subset=['age']).groupby('record_id').age.agg(list)
        self.ages = {i: ([float(seen)] if isinstance(seen, str) else []) + tested.get(i, []) for i, seen in self.people.age_at_exam_years.items()}

    def visits(self, measure):
        """One row for each visit of each person, the earliest first: the age, and the number that counts. Of two sides the mean counts, and where a nerve was tested in two places, the one at the wrist or the ankle."""
        v = self.values
        if measure in ('hands', 'feet'):   # the weakest muscle decides, as SCHEMA.md says for these two columns
            weak = self.people[{'hands': 'distal_arm_weakness', 'feet': 'distal_leg_weakness'}[measure]].map(WEAK).dropna(); first = v[v.measure.eq('strength')].groupby('record_id').age.min()
            return pd.DataFrame({'person': weak.index, 'age': first.reindex(weak.index).values, 'number': weak.values}).sort_values('age', kind='stable')
        if '-' in measure:
            nerve, kind = measure.split('-'); kind = kind.upper(); head = v.what.str.split(', ').str[0]; silent = v.no_response.eq('yes'); limb = 'upper limb' if nerve in ARM else 'lower limb'
            named = head.str.split(' and ').map(lambda names: f'{nerve} {kind}' in names); all_of_them = silent & (head.eq('all nerves') | head.eq('all sensory nerves SNAP') & (kind == 'SNAP') | head.str.startswith(limb) & head.str.endswith(kind))
            v = v[v.measure.eq('nerves') & (named | all_of_them)]; near = v.what.str.contains('wrist|ankle'); v = v[near | ~near.groupby([v.record_id, v.age.fillna(-1), v.visit.fillna('')]).transform('any')]
        else: v = v[v.what.eq('CMTNSv2')] if measure == 'cmtns2' else v[v.measure.eq(measure)]
        one = v.assign(visit=v.visit.fillna(''), when=v.age.fillna(-1)).groupby(['record_id', 'when', 'visit'], sort=False).agg(person=('record_id', 'first'), age=('age', 'first'), number=('number', 'mean'), order=('order', 'min'))
        if measure in SEVERAL: one['number'] = float('nan')
        return one.sort_values(['age', 'order']).reset_index(drop=True)[['person', 'age', 'number']]

    def asked(self, change='', clinvar=False, first=None, last=None, walks=''):
        """For each condition of a study: does each person fit? Yes, no, or missing where the papers do not say."""
        p, out = self.people, {}; known = lambda column, test: column.map(lambda x: pd.NA if pd.isna(x) else test(x)).astype('boolean')
        if change in ('one-copy', 'both-copies'): out['change'] = known(p.zygosity, lambda z: z == {'one-copy': 'heterozygous', 'both-copies': 'homozygous'}[change])
        elif change: out['change'] = p.protein_change.eq(change).astype('boolean')
        if clinvar: out['clinvar'] = known(p.clinvar_class, lambda c: c.lower() in ('pathogenic', 'likely pathogenic', 'pathogenic/likely pathogenic'))
        if first is not None or last is not None: out['age'] = pd.Series({i: any(self.inside(a, first, last) for a in ages) if ages else pd.NA for i, ages in self.ages.items()}, dtype='boolean')
        if walks: out['walks'] = known(p.walking, lambda w: pd.NA if walks == 'alone' and w == 'aid not stated' else w in ('without an aid', 'with braces') if walks == 'alone' else w != 'wheelchair or bed')
        return out

    @staticmethod
    def inside(age, first, last): return (first is None or age >= first) and (last is None or age < last + 1)

    def fit(self, measure='feet', **study):
        """Who fits, who may fit, and what is known of them with this measure."""
        asked, p = self.asked(**study), self.people; fits, steps = pd.Series(True, index=p.index, dtype='boolean'), []
        for name, says in asked.items():
            left = says[fits.fillna(False)]; steps.append([name, int((left == True).sum()), int((left == False).sum()), int(left.isna().sum())]); fits = fits & says   # no and missing is no, yes and missing is missing
        yes, maybe = set(p.index[fits.fillna(False)]), set(p.index[fits.isna()]); first, last = study.get('first'), study.get('last'); visits = self.visits(measure); visits = visits[visits.person.isin(p.index)]
        free = measure in EVENTS or first is None and last is None; good = visits.age.map(lambda a: free or not pd.isna(a) and self.inside(a, first, last)).astype(bool)
        one = visits[good & visits.person.isin(yes)].drop_duplicates('person'); may = visits[(good | visits.age.isna()) & visits.person.isin(maybe)].drop_duplicates('person'); one = one.assign(family=one.person.map(p.family_key), paper=one.person.map(p.source_id))
        by_family = sorted(one.dropna(subset=['number']).groupby('family').number.median()); papers = sorted(one.paper.value_counts().items(), key=lambda x: (-x[1], x[0])); rest = one[one.paper != papers[0][0]] if papers else one
        span = visits[visits.person.isin(one.person)].groupby('person').age.agg(lambda a: a.max() - a.min())
        return {'steps': steps, 'fitting': sorted(yes), 'maybe': sorted(maybe), 'values': one, 'perhaps': sorted(may.person), 'families': one.family.nunique(), 'papers': papers, 'middle': pd.Series(by_family, dtype=float).median() if by_family else None, 'range': holds_the_middle(by_family),
                'again': sorted(span[span >= 1].index), 'without_most': [len(rest), rest.family.nunique()], 'published': visits.person.nunique()}


def holds_the_middle(values):
    """The two values between which the middle of all such families lies in at least 95 of 100 samples, or None where not even the lowest and the highest hold it. Counted from both ends, as for a coin that is thrown once for each family."""
    n = len(values); ends = [k for k in range(1, n // 2 + 1) if 2 * sum(math.comb(n, j) for j in range(k)) <= .05 * 2 ** n]
    return [values[ends[-1] - 1], values[n - ends[-1]]] if ends else None


def verdict(r):
    """How far this many families carry: none, few (five or less), rough (up to eight, or fewer than six without the paper that has the most people) or placed."""
    n = r['families']; return 'none' if not n else 'few' if n < 6 or r['range'] is None else 'rough' if n < 9 or r['without_most'][1] < 6 else 'placed'


def study(link):
    """The choices that a link keeps."""
    asked = dict(urllib.parse.parse_qsl(link.partition('?')[2])); number = lambda key: int(asked[key]) if key in asked else None
    return dict(measure=asked.get('measure', 'feet'), change=asked.get('change', ''), first=number('from'), last=number('to'), walks=asked.get('walks', ''), clinvar=asked.get('clinvar') == 'yes')


if __name__ == '__main__':
    if len(sys.argv) < 2: sys.exit(__doc__)
    wanted = study(sys.argv[1]); r = Record(sys.argv[2] if len(sys.argv) > 2 else WEB).fit(**wanted); print(', '.join(f'{k}: {v}' for k, v in wanted.items() if v not in ('', None, False)), '\n')
    for name, yes, no, silent in r['steps']: print(f'{name:8} {yes:4} fit, {no} do not, of {silent} the papers do not say')
    print(f"\n{len(r['values'])} of the {len(r['fitting'])} people who fit have a published value, from {r['families']} families and {len(r['papers'])} papers. {len(r['maybe'])} more may fit, and {len(r['perhaps'])} of them have a value.")
    if r['papers']: print(f"Most are from {r['papers'][0][0]} ({r['papers'][0][1]}). Without it: {r['without_most'][0]} people from {r['without_most'][1]} families. Tested again a year or more later: {len(r['again'])}.")
    if r['middle'] is not None: print(f"Middle of the families: {r['middle']:.4g}." + (f" 95% range {r['range'][0]:.4g} to {r['range'][1]:.4g}." if r['range'] else ''))
    print({'none': 'Nobody who fits has a value.', 'few': 'Too few to mean anything.', 'rough': 'A rough picture, no more.' if r['families'] < 9 else 'This depends on one paper.', 'placed': 'Enough for a first estimate. Not enough to plan a trial.'}[verdict(r)], '\n'); print(r['values'].drop(columns='family').to_string(index=False))
