# What the checks found

Two readings that agree are not proof that they are right. So all but ten of the 175 people have had one more check, by AI or by script:

- **90 people** were read a third time by a stronger model that was not shown the dataset.
- **75 people, from 5 papers**, were compared with a separate reference made from the paper.
- **10 people** are only in family trees. Two different models read those trees separately, and nothing differed.

**Those checks were not made by people.** The maker of this dataset, who is not a clinician, has compared 60 facts with the words of the papers so far, and all of them matched.
[What that shows, and what it does not](#checked-by-a-person).

In short: no printed number had been copied wrongly for any person, but three scores that a paper marks as not done had been stored as if they
were scores. Apart from that, the checks found missing results, wrong labels, and mistakes in the table of tested groups, which was the weakest part.

**After that, the whole dataset was taken apart into sentences**, and the stronger model compared 4,110 of them with the papers. It called 22 wrong. None of
those gave a person a wrong gene change, sex, age, sign or test result, but seven said that a paper does not give something about a person although it does. To measure how many mistakes this check finds, 175 had been hidden in the list. It caught 167.

**The pictures came next.** All figures of the papers were looked at, and what they show about people with NEFL changes was read twice, by two different models.
[What this found](#the-pictures) is below.

**Then came the main table.** For versions 0.27.0 and 0.28.0, its gaps were compared with the papers, which filled 232 of them, and so were its values. 24 values said more than their paper, and they were taken back. Of the last 1,575 values none was wrong, and the readers
caught 84 of 85 mistakes that had been hidden among them. [How that was done](#everyone-else-value-by-value)

**In January 2027, every record was compared with its paper once more**, by Claude in a separate chat. Again no gene change, sex, age, score or nerve result had been copied wrongly. But 74 other things did not match, 27 of them
larger, such as three patients who were counted twice and two people who were counted as ill although their paper does not say how they are. Each was looked up in the papers and corrected. [What they were](../METHODS.md#11-a-re-reading-of-every-record).

**Since then, what the main table holds on each person stands beside the words of the paper**, one person per screen, for someone who knows CMT to go through. No person has done that yet.
[How it was made](#every-line-beside-its-words)

## How the first two readings compared

The first two readings found the same people. This is how often they differed over one of the 160 rows from the first search. No two readings gave
different numbers for the same thing.

| Column | Rows that differed | How |
|---|---:|---|
| one or two copies changed | 1 | one reading had left it blank |
| age when it began, as a number | 2 | the same |
| age when examined | 6 | the same |
| severity scores | 37 | the same scores in another order |
| the NEFL change | 79 | the same change written in another way, except in 3 that only a supplement names |
| inheritance | 51 | one reading had left it blank in 30, and the wording differed in 21 |
| the paper's name for the disease | 78 | other words, or one reading had more of them |
| signs and symptoms | 126 | the same |

Every difference is in [`adjudication-log.csv`](adjudication-log.csv), with what was kept and why. For the nerve results, the `agreement` column of
`electrophysiology.csv` says which reading recorded each one.

## Compared with a separate reference

| Reference set | How it was made | People | Matched |
|---|---|---:|---:|
| `family`: PMC6859411, PMC13033916 | separate AI reading | 7 | 102 of 113 |
| `cohort`: PMC8830812, CMT1F block of Table 2 | separate AI reading | 9 | 128 of 128 |
| `kim`: PMC8830812, all of Tables 2 and 3 | script | 38, including those 9 | 1,777 of 1,777 |
| `prose`: PMC5580821, facts found only in running text | separate AI reading | 5 | 15 of 17 |
| `parsed`: PMID 32979786, Table 1 | script | 25 | 525 of 525 |

The ones that did not match:

- **family, 11:** all wording. Examples are "dominant" against "autosomal dominant", "Portugal" against "Portuguese", and a missing "proband" in
  the relationship column. Every age, change, nerve value and score matched.
- **prose, 2:** one fact about two people, that a DNA test confirmed who the father was. The data had no place for it. It is now in the notes of
  `families.csv`, so the script reports 17 of 17. The result as first measured is in `gold/prose/score-as-measured.csv`.

`prose` also tests the opposite mistake: giving one patient's finding to another. None was found.

The paper behind `kim` marks a score that was not done as "ND". The scripts count that as no score. Two more reference sets, covering four papers, were removed with those papers
in version 0.10.0.

## Read a third time

Two readings by one model can miss the same thing. So the papers without a reference set were read again by a stronger model, Claude Fable, that was not shown the dataset.
Every difference was then checked against the paper by Claude Opus. [`third-reading.csv`](third-reading.csv) lists what was found and what was done.

| Round | What was read | What it found |
|---|---|---|
| 1 | 33 people in eight of the hardest papers | The same people, changes and scores, and no difference in a number that both had. **44 nerve results were missing**, 40 of them in one supplementary table that lists patients by number and never prints the gene name. Some results had the wrong label |
| 2 | 51 people in 28 more papers | The same people and changes, and no difference in a number. Four nerve results were missing. Some meanings were wrong, such as an age at diagnosis stored as the age when examined |
| 3 | 13 rows in the nine papers of the second search (9 people and 4 confirmed repeats) | The same people and changes, and no wrong value |
| 3 | 225 strength grades, 48 group results and 27 blood tests | No difference |
| 3 | Nerve and muscle biopsies | **Three biopsies had been missed** |
| 3 | 64 groups of patients who were tested | **A wrong detail in 20 of them**, such as how many were tested, or whether everyone counted had been tested for NEFL |
| 4 | How people walk, in the 49 papers with people other than PMC8830812 | All 80 facts were found again with the same value. **Eight had been left out**, and one age was wrong |

Everything it found is fixed.

The papers of the first round are PMC10789325, PMC11091643, PMC13100818, PMC3242783, PMC4439312, PMC5991776, PMC6224714 and PMC8926773. Papers
with people were then searched again for tables that never print the gene name. One more value turned up: the age at onset of the patient in PMC4782242.

## Every sentence compared with its paper

Almost everything in the dataset can be written as short sentences, such as "The disease began at age 12". [The checking page](https://jberon.github.io/cmt2e-evidence/#/check)
shows them. For this check, notes and results of groups were added, and the MRI measurements, which a script had copied, were left out. That made 4,285 sentences about 118 papers. That is more than the 95 used here, because laboratory studies were checked too.
A script first made 175 of them wrong: it changed a number, a nerve or a side, or put in a sentence from another paper. Then Claude Fable compared every sentence with the paper. It did
not know which ones had been changed.

**It caught 167 of the 175 planted mistakes**, which is 95% (likely range 91% to 98%). The eight that it missed are five signs, one nerve, one kind of laboratory study and one cause that had been
ruled out. No mistake was planted in the gene changes themselves, so it is not known how many it would find there.

This is what it said of the other 4,110:

| Sentences about | Checked | Wrong | Not exact | Could not tell |
|---|---:|---:|---:|---:|
| a person: gene change, sex, age, family, signs, walking, scores, nerve tests, strength, biopsies and blood tests | 2,995 | 0 | 3 | 22 |
| what a paper does not say about a person, which only the checking page has | 110 | 7 | 3 | 1 |
| groups that were tested, and results for groups | 427 | 7 | 6 | 1 |
| laboratory studies | 289 | 0 | 1 | 13 |
| gene changes that a paper only names | 45 | 2 | 1 | 3 |
| notes | 244 | 6 | 2 | 13 |
| **All** | **4,110** | **22** | **16** | **53** |

- **Wrong or not exact, 38:** [`statement-check.csv`](statement-check.csv) lists each one with what was decided. Two stay as they were, and the others were corrected in version 0.16.0. Six of them
  come from one mistake about a single paper, PMC6562034.
- **Could not tell, 53:** the fact stands in a supplement or in another paper that it had not been given. Each was looked up there. The country of one group turned out to be only the address of the authors,
  and one note was shortened. The others were right.
- **Not in the sentences, 206:** it also listed what the papers say and the sentences do not. Most of that stands in columns that the sentences had left out, or is left out of this dataset on purpose, such as what the
  laboratory studies found. What was worth having was added, for example nerve results that a paper gives only in words.

## The pictures

The text of a paper does not hold everything that its pictures show. For version 0.21.0, Claude Opus looked at all 247 figures of the papers and at the 112
supplementary files of the open copies. Claude Fable then read the same things again and was not shown the first reading.

| What was read twice | How much | What the second reading found |
|---|---|---|
| Family trees | 24 trees, 1,631 facts: the shape of each symbol, whether it is filled, struck through or marked with an arrow, whose child it is, and what is printed beside it | No difference |
| Charts | 20 results for groups that stand only in a chart | No difference, with values that had to be measured rounded to what the chart allows |
| Results for groups, from text and tables | the 40 others that were added at the same time | No difference |
| A video | 16 strength grades, for eight movements on both sides | No difference |
| Which figures and videos show people with NEFL changes, their scans or their tissue | 22 figures and one video | **One brain scan had been missed.** It stands beside a family tree in the same figure (PMC4877039) |

A script then compared the trees with what the papers say in words, and Claude Opus compared each drawing made from the table with the picture in its paper. They agree, except where a
paper contradicts itself. In PMC3242783 the legend swaps two patients, 32979786 draws as a man someone whom its table lists as a woman, and PMC4877039 draws a husband as affected and calls him unaffected.
The notes in `family_trees.csv` say what was kept.

The measured values were also held against what the papers print. The eight ataxia scores above zero in PMC8584387 have the average and the spread that its text gives, and the nine blood values in
34851050 have its median, its lowest and its highest value.

## An audit by another company's AI

On 25 December 2026, ChatGPT, which is made by OpenAI, audited version 0.21.0. It opened 11 of the papers and compared 15 people with them: the gene change, the ages, signs, scores and nerve tests.
They agreed, and where a paper contradicts itself, the notes here had said so already. The 15 were chosen because they are complicated, so they cannot show how often facts like these are wrong. The audit
also found numbers that are right but easy to misread. [METHODS](../METHODS.md) (10) has what it found and what was done.

It is the only check here by an AI that is not one of the same company's models. It is still not a check by a person. So three kinds of checks are kept apart, here and on every page:

| Checked by | What | What that shows |
|---|---|---|
| a person | 60 facts about people and patient groups, and no whole records yet | that these facts are what the paper says |
| AI | nearly everyone once more after the first two readings, 4,110 sentences, the values and the gaps of the main table, and 15 people by another company's AI | where readings differ, and how many planted mistakes are found |
| scripts | every quote, the place of every score, and every count | that the words and numbers stand in the papers, and that the pages follow from the tables. Not that the words were understood |

## Every case with N98S, value by value and gap by gap

[The list of every case with N98S](https://jberon.github.io/cmt2e-evidence/#/check?list=N98S) has what `analysis.csv` holds on the 20 reports of people with this change, in 240 lines, beside
the words of the papers. The few columns that it leaves out are named at its end. It is there for someone who knows CMT to go through in one sitting, in one piece or [one person at a time](https://jberon.github.io/cmt2e-evidence/review.html#N98S). No person has done that yet. [`list-n98s.csv`](list-n98s.csv) is the same list as a table.

To write it, Claude Opus compared these 20 records with their 17 papers once more, for version 0.27.0. It looked at every gap as well as at every value:

- **Values, 283:** two went further than their papers. One person was recorded with absent reflexes at the knees and the ankles, and the paper speaks only of the biceps and the knees. The record of another had a second
  finding in the genes that most likely belongs to somebody else: the paper gives two people the same label, and draws a family tree for each.
- **Gaps, 597:** the papers do give 18 of them. Six are on how two people walk. The others are the type of nerve disease of three, the family history of two, the sense of vibration of two, the feet of two, the age of
  one, and a brain scan of one more (two columns).

They are all put right, and so are 25 gaps of people with other changes that the same rules fill. So the values here hold up better than the gaps do: where the tables have nothing, the
paper mostly has nothing either, but not always. The first look found 8 of the 18 gaps. The other 10 came from two more looks by other runs of the same model, which were told to find
mistakes. One of them was in a figure. Version 0.28.0 found three more, in the records of two people.

## Everyone else, gap by gap

For version 0.28.0, Claude Opus compared the gaps of the other 163 records with their 40 papers, in the 37 columns on the person, the disease and the tests. Then other runs of the same model read the
same papers again, twice. They were told to find what was missed, and what goes further than the paper.

The 163 records had 4,070 gaps in these columns, and 186 of them are filled now. The first look found 82 of these. Three more turned up for two people with N98S, which makes 189:

| What | Filled | What the papers say |
|---|---:|---|
| Ataxia and cerebellar signs | 52 | for 29 people, in all but one of these gaps that the sign is not there. 14 of the gaps follow from ataxia that was “no” before, which now counts for sensory ataxia too |
| Late motor milestones | 32 | the paper that they come from names late walking for five other people, and says that there were five |
| New or inherited | 27 | for 25, that at least one affected relative carries the change too; for two, how the disease runs in the family |
| Other signs | 30 | 18 people: the face, the feet, tremor, upper motor neuron signs, reflexes, the sense of vibration, the spine and hearing |
| Thinking and learning | 27 | no trouble with it |
| Type of nerve disease | 10 | the type of the whole family, for relatives who are known only from its tree |
| Nerve tests | 6 | results in words or as a range, for two people |
| Other | 5 | the sex of one person, the age of two, one changed copy, and that no brain scan was made |

**What went too far.** 22 values said more than their paper, and they are open again. For 15 people, “dominant” was only said of the gene, its change or the disease, and the paper does not say whether
the change is new in them. The other seven:

- Three people were recorded as having no ataxia. The paper rules out only one part of it, or did not test the other.
- The reflexes of two people and how one of them walks came from words on several relatives together, or from a word that can mean two things.

16 more people were recorded as dominant because of such a word too. For 15 of them the paper shows or says that it is inherited, and one has no affected relative, so that is what stands there now. Two
children whose mother was the first in the family with the change are recorded as inherited as well, and not as dominant any more.

These rules decided what fills a gap:

- A sentence that says that nobody in the paper has a sign holds for everyone in it. A sentence that says what a group has does not, because it need not hold for each of them. The ten people who are known only
  from a family tree are the exception. They have what the paper says of the whole family, because there is nothing else on them.
- Numbers can settle it. Where the text says how many people have a sign, and the table names it for exactly as many, the others do not have it.
- Where a table names a sign in the rows of some people, “no” or “none” in the row of another counts for that sign.
- Where the row of a person and a sentence on the whole group do not agree, the row counts, and a note has the sentence.
- “Dominant” and “recessive” count only where the paper says it of this person or this family, or of all its families. Beside the name of a gene, of its change or of the disease they are a label. “Recessive”
  counts there as well if both copies of the gene are changed in this person.
- “Inherited” is often worked out: an affected relative carries the change too. That does not show it for a parent whose child is the only other person known to have it, because the change may have begun with
  the parent. So where the others may all be children or grandchildren, or the paper does not say how they are related, it stays open. That is so for nine people.
- What a paper does not mention stays open, and so does a word that can mean two things.

## Everyone else, value by value

After the gaps came the values. A script wrote what `analysis.csv` says on 98 people as 1,620 short claims, such as “Ankle reflexes: absent”. They come from 38 papers. The two papers whose tables a script had
compared in full are not among them, and neither are the people with N98S, whose values were compared for version 0.27.0. The script then made 45 of the claims wrong and added 40 on things that the paper does not
say. Two fresh runs of Claude Opus compared every claim with the paper. They were told that some claims are wrong, but not how many, and they did not see the dataset.

**They caught 84 of the 85 planted mistakes**, which is 99% (likely range 94% to nearly 100%). The one that they missed says of one person what the paper says only of the ill members of a family together.

This is what they said of the other 1,575:

| Values about | Checked | Questioned | Wrong |
|---|---:|---:|---:|
| signs, reflexes and brain scans | 508 | 6 | 0 |
| sex, country, copies changed, inheritance, and the type and name of the disease | 470 | 23 | 0 |
| ages, and what began at that age | 169 | 2 | 0 |
| nerve tests | 142 | 0 | 0 |
| walking, strength and scores | 90 | 1 | 0 |
| whether there is a biopsy or a scan of the muscles | 196 | 2 | 0 |
| **All** | **1,575** | **34** | **0** |

[`value-check.csv`](value-check.csv) lists the 34 with what was decided. 24 of them stand in a family tree, in a supplement or in a second paper on the same person, which the readers did not have. The other ten
hang on what a column means, or the paper can be read both ways. All of them stay as they were, and two people have a new note.

So the values in the main table hold up. This does not rule out a mistake that all models of this company would make in the same way, because the readings and this check come from the same family of models.

## Every line beside its words

For version 0.35.0, Claude Opus copied the words of the papers behind what `analysis.csv` has on the other 163 records, as it had done before for the 20 with N98S. Only the few columns that the page names are left out. That makes 1,881 lines. [One page](https://jberon.github.io/cmt2e-evidence/review.html) shows them,
one person at a time, and [`list-everyone.csv`](list-everyone.csv) is the same as a table.

- **1,860 lines** quote the paper: a sentence, or the cells of a table with their headings. A script stops when these words do not stand in the paper.
- **21 lines** have no words, because this paper does not say it. 17 of them are about people who stand in the dataset twice, or may do so, three give the sex of a child, which only a later paper prints, and one is about a relative, whom only a later paper names.
- **727 lines** needed a judgment, and say which. For example, a paper marks high arches and clawed toes together, and the line says that we took the mark for the arches.

A script can find these words in the paper. It cannot tell whose sentence it is, where a paper describes several people, or whether a reason is true. So three readers, all of them AI, compared the lines with the papers:

- **The first took 30 people.** It found one sentence that belongs to another patient of the same paper, and about 20 places where a line said too much or too little, or did not give its reason. All were corrected.
- **The other two then took everybody else:** 93 people line by line, and the tables of the two papers with the most people, [Kim 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC8830812/) and [Mul 2020](https://pubmed.ncbi.nlm.nih.gov/32979786/), cell by cell. They found
  no sentence about the wrong person and no wrong number. But they named 28 places where a reason was not quite true, where a word was too strong, or where no line told something that the paper says. Each was looked up in the paper, and where they were right the lines
  now say so.

One value in the data changed. The paper on one person with N98S tells of a scan of the lower leg, in two words, and `muscle_mri` said no. It now says `in words`.

All these readers are models of the same company as the one that had read the papers before. Whether they understood them is for a person to say. No person has done that yet.

## Checked by a person

The maker of this dataset, who is not a clinician, has compared 60 facts with the words of the papers so far, and all of them matched. That was
on 23 December 2026. [`human-check.csv`](human-check.csv) has every answer, as
[`tools/add_answers.py`](../tools/add_answers.py) took it from the file that the page saves. For the two answers that were not a match at first, `second_look` says what was found.

- **What was compared:** the first 60 questions of the quick check on [the checking page](https://jberon.github.io/cmt2e-evidence/#/check), from 29 papers. They are ages, sex, walking, results of nerve
  tests and sizes of patient groups. A rule chose them and chance put them in order, as [METHODS](../METHODS.md) says. All 200 questions are in [`quick-check.json`](quick-check.json).
- **How:** the person saw the fact beside the words of the paper, with the key word highlighted. A script had already found those words in the paper.
- **What it shows:** with none wrong among 60, up to 6% of facts like these could still be wrong. More answers will make that range narrower.
- **What it does not show:** whether signs and symptoms were understood correctly, or whether something was left out. That needs someone who knows the field and opens the papers.
- **Two answers were changed by the same person**, and the file says so.
  - A CMTNS score of 12 was first marked as not matching, with the note that the score itself is correct. What did not seem to fit was the paper's number for this person, 6, which looks
    like an age. The question now says that it is not one.
  - Whether an Achilles tendon release is surgery on the feet or ankles was first answered with "I can't tell". That tendon is at the back of the ankle, and the question now says so.

## What this does not show

- Most of these people come from tables. Facts in running text are harder, and only a few were tested against a separate reference.
- A comparison with a table does not test what the paper says about the same people in its text.
- The third reading and the check of sentences were made by the same company's models. They are stronger than a repeat, but not independent. The audit was independent, but it covered only 15 people.
- Mistakes were also found outside these checks. PMC3242783 and PMC8340036 print "NR" and define it as "no response". Both first readings copied "NR", which in this dataset
  means "not reported", for 14 nerve results. That was fixed in version 0.8.0, and a release check now catches it.
- A script reading a table cannot notice a mistake in the table itself.
- The laboratory studies, the families and the changes named in papers have not had a third reading. Their sentences were compared with the papers in the check of every sentence.
- Comparing sentences with a paper finds what is wrong. It is less good at finding what is missing.

Two smaller models that run on a laptop were tried as extra readers. They copied simple table values correctly but made up DNA changes, so nothing from them is
used.

## Run them

```
python3 accuracy/gold/family/score.py
```

and the same for the other four folders. None of them needs the papers' texts.
