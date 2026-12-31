"""A first look at the CMT2E evidence dataset, in Python. It needs pandas, and matplotlib for the chart: pip install pandas matplotlib

    python3 first-look.py            reads the newest tables from the web
    python3 first-look.py ../data    reads them from a folder, without the internet

first-look.R does the same in R and gives the same numbers.
"""
import sys
import pandas as pd

folder = sys.argv[1] if len(sys.argv) > 1 else 'https://raw.githubusercontent.com/jberon/cmt2e-evidence/main/data'


def table(name):
    return pd.read_csv(f'{folder}/{name}.csv', na_values='NR')   # NR: the paper does not say


# 1. One row for each person. A few people are in two papers, and are counted once.
rows = table('analysis')
people = rows[rows.count_this_person == 'yes']
print('1.', len(people), 'people from', rows.source_id.nunique(), 'papers and', people.family_key.nunique(), 'families\n')

# 2. The age when the neuropathy began, for each change with five people or more. Only ages that the paper gives as one number. In some people
#    it was not a neuropathy alone that began then, but for example spastic paraplegia. The column onset_is_of says what it was. Their ages are left out here.
dated = people[people.onset_min_years == people.onset_max_years]
exact = dated[dated.onset_is_of == 'a neuropathy']
other = dated[dated.onset_is_of != 'a neuropathy']


def by_change(rows):
    ages = rows.groupby('protein_change').onset_min_years.agg(n='count', median='median', lowest='min', highest='max')
    return ages[ages.n >= 5]


print('2. Age when the neuropathy began, by change: people')
print(by_change(exact))
print('Left out, because it was not a neuropathy alone that began then:', ', '.join(f'{change} ({n})' for change, n in other.protein_change.value_counts().sort_index().items()))

# 3. The same with one value for each family, because relatives are not separate evidence. Families can have an ancestor in common too: see
#    the column shared_ancestor of families.csv.
families = exact.groupby(['family_key', 'protein_change'], as_index=False).onset_min_years.median()
print('\n3. Age when the neuropathy began, by change: families')
print(by_change(families))

# 4. A sign by its standard name. "absent" means that the paper says it is not there. Most papers say nothing. A sign can also stand under a
#    narrower name, such as "Sensorineural hearing impairment", so look for all of them. The column hearing_loss of analysis.csv has done that already.
signs = table('phenotypes')
signs = signs[signs.record_id.isin(people.record_id)]
hearing = signs[signs.hpo_label.str.contains('hearing impairment', case=False)]
have, lack = (hearing[hearing.status == status].record_id.nunique() for status in ('present', 'absent'))
print('\n4. Hearing loss:', have, 'have it,', lack, 'do not, and for', len(people) - have - lack, 'the paper does not say.', 'By the main name alone it would be only',
      hearing[(hearing.hpo_label == 'Hearing impairment') & (hearing.status == 'present')].record_id.nunique())

# 5. Two tables put together by record_id: the age at the first steps, with the words of the paper beside it.
steps = table('walking')
steps = steps[(steps.fact == 'first steps') & steps.age_years.notna()][['record_id', 'age_years', 'quote']]
steps = people[['record_id', 'protein_change', 'paper']].merge(steps).sort_values('age_years')
print('\n5. First steps, for the', len(steps), 'people whose paper gives the age')
print(steps.to_string(index=False))

# 6. A chart: one dot for each person, saved in this folder.
try:
    import matplotlib
except ImportError:
    sys.exit('\n6. The chart needs matplotlib: pip install matplotlib')
matplotlib.use('Agg')   # draw into a file, without a window
import matplotlib.pyplot as plt
often = by_change(exact).sort_values('median').index
figure, axes = plt.subplots(figsize=(7, 4), layout='constrained')
for row, change in enumerate(often):
    ages = exact[exact.protein_change == change].onset_min_years.sort_values()
    axes.scatter(ages, row + ages.groupby(ages).cumcount() * 0.13, color='#1d5fb4', s=22)
axes.set_yticks(range(len(often)), often)
axes.set_xlabel('Age when the neuropathy began, in years')
figure.savefig('age-when-it-began.pdf')
print('\n6. The chart is in age-when-it-began.pdf')
