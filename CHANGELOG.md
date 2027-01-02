# Changes

## 0.36.0 (2027-01-02)

**Charts that work without a mouse, and the page tried in the engines of Safari and Firefox**

- The charts now work from the keyboard. Press Tab to come to a chart. The arrow keys then go from one dot or bar to the next and say what it is, also to a screen reader, and Enter opens what has a page of its own.
  Whoever goes there by key finds the same dot or link again on the way back.
- The web page and [the page for people who know CMT](https://jberon.github.io/cmt2e-evidence/review.html) had been tested in Chrome's engine only. Every kind of page was now opened in the engines of Safari and Firefox as well, at the widths of a
  phone, a tablet and a laptop. The pictures to save, the Back button and the answers that the browser keeps work there too. One weak spot came to light: Safari allows only 100 changes of the address in ten seconds, so a page could stop
  following somebody who chooses very fast. That is put right.
- An automatic check for screen readers and low vision (axe-core, for WCAG 2.2 level AA) went over 37 views at two widths. It found two small things, which are put right. Nobody who uses a screen reader has tried the page yet.
- [How many people on record would fit a study?](https://jberon.github.io/cmt2e-evidence/#/fit) has a picture to save for slides or a paper. It says who was counted, how many of them have a value, which papers the values rest on, and what the number cannot tell.
- On the chart page, the Back button brings back the last question with its answer.
- The search finds laboratory papers by what was used in them. “Mouse” leads to 15 papers, where it had led to 8.
- On a phone, small buttons and links have more room for a finger. On a small laptop, the menu stays in one row.
- Two notes in the data say more. A person with N98S in a paper of 2022 is the same one as in a paper of 2025, and the note now says so. Another note says why “over 30” is the age when one person was tested. No value changed.

## 0.35.0 (2027-01-02)

**A check for people who know CMT: one person per screen, every line beside the words of its paper**

- [Is this what the papers say?](https://jberon.github.io/cmt2e-evidence/review.html) is a new page for someone who knows CMT. Each screen has one person: what our main table holds on them, line by line, beside the sentence or the cells of a table that it
  comes from. You say right, wrong or can’t tell, and what it should say instead. At the end, your answers are a file that you can hand back.
- It starts with the 20 reports of people with N98S, 240 lines for one sitting. You can choose any other gene change, one paper, one person, or everyone. Each choice has a link of its own, to hand it to somebody else.
  It can also show only the lines where we had to judge.
- It is one file of its own, works without a connection, and sends and counts nothing.
- The words behind the lines were copied from the papers for all 183 records. That makes 1,881 lines, and 727 of them say what we had to judge. [`accuracy/list-everyone.csv`](accuracy/list-everyone.csv) has them as a table, and
  [this is how they were made](accuracy/README.md#every-line-beside-its-words).
- `tools/compare_review.py` reads the page as it stands, turns every line back into values, and compares them with the main table in both directions. They agree for all 1,881 lines.
- Three AI readers who had not written the lines compared them with the papers, for everybody in the dataset. [What they found](accuracy/README.md#every-line-beside-its-words) is corrected. No person has done that yet.
- The checking page is shorter, and every gene change and every person has a button that opens the new page at the right place.
- One value in the data changed. A paper tells of a scan of the lower leg of one person with N98S, in two words. `muscle_mri` said no for this person and now says `in words`, and [the page on a baseline for a trial](summaries/BASELINE.md) tells
  of this scan too.

## 0.34.0 (2027-01-02)

**What a trial could be compared with, and how many people on record would fit one**

- [Is there a baseline for a trial?](summaries/BASELINE.md) is a new page, with a table to cite. A 2026 paper with recommendations for trials in CMT names the measures that a trial may use. The page says for each of
  them how many people with an NEFL change have a published value, at what age, and in which papers. For six of the 16 measures, the 50 papers read here have none.
- [How many people on record would fit a study?](https://jberon.github.io/cmt2e-evidence/#/fit) is a new page too. Choose a gene change, a measure, an age and how people walk. It says how many people in published papers would
  fit, how many of them have a value, and from how many families these come. It says so plainly when they are too few to learn from. Every value leads to its words in the paper, and each view has a link of its own.
- Two new tables carry this: [`data/baseline.csv`](data/baseline.csv) with a row for each measure, and [`data/baseline_values.csv`](data/baseline_values.csv) with every single value and the words of its paper.
- [`examples/baseline.py`](examples/baseline.py) and [`examples/who-would-fit.py`](examples/who-would-fit.py) count both pages a second time, with code of their own. They follow the same rules, so they check the counting and
  not the rules. The second one agreed with the page on all 3,000 studies that were drawn at random.
- Claude Fable, which had not built these pages, then counted both again from their words alone, before it read any code. It found no wrong number. Where its own count differed, a rule was missing on the page. Those rules
  stand there now.
- The form for a new patient now asks for the measures that no paper gives yet.
- The menu has a new part, Plan a study.
- No data changed.

## 0.33.0 (2027-01-01)

**Explore the people step by step, and see what has been tried as a treatment**

- [Explore the people](https://jberon.github.io/cmt2e-evidence/#/explore) is a new page. Sort everyone by a sign, a gene change, an age, a country or how they walk. Keep one group, sort it again by something else, and go on.
  Each step says how many people are left, and of how many the papers say nothing. Every dot is one person and opens with a click.
- The same people can be shown as dots, as shares or as a table, in the colors of another result, and two gene changes can stand side by side. The page also says what sets a group apart from the people who are said
  not to belong to it, and how sure that is. Each view has a link of its own, and can be saved as a picture or as numbers.
- [What has been tried as a treatment, and did it help?](summaries/TRIED.md) is a new page too. 13 papers tried something in mice or in cells, and none in people. It sorts them by idea, says what came of each in the
  words of the paper, and which changes nothing was tried for.
- The page of a gene change and the list of the people now lead to the same people on the new page.
- `tools/compare_explorer.py` counts what the new page shows once more, with code of its own. It gave the same numbers for all 3,000 views that were drawn at random.
- The citation on the page now gives the year in which the version came out.
- No data changed.

## 0.32.0 (2027-01-01)

**175 people instead of 178, and three new pages**

Corrected:

- Every record was compared with its paper once more. No gene change, sex, age, score or nerve result had been copied wrongly, but 74 other things did not match. Each was looked up in the papers and corrected.
  [What they were](METHODS.md#11-a-re-reading-of-every-record).
- **There are 175 people now, and 167 of them have signs.** Three patients of one hospital in Bangkok were counted twice, because two papers have them. Two people with P8R were counted as ill, although their paper does
  not say how they are.
- So there are 18 people with N98S instead of 19, and three with L94F instead of five. L94F was new in two families, and not in four.
- 37 people of the largest study have more exact signs, such as a weak hand, a foot that is hard to lift, or weakness of the thigh. The notes under its table say which muscles each step means.
- The change c.1272del makes a stop at codon 424. It is called Y424\* now, and the old name still finds it.

New:

- [Does one cut-short copy of NEFL cause CMT2E?](summaries/ONE_COPY.md) Mostly not, as far as can be told. All 20 people on record with both copies cut short are ill. With only one there are ten parents who
  are well, six people who are ill, 121 people in gnomAD, about 60 of them volunteers of UK Biobank. The page gives both sides, what a study can take from it, and 15 entries in ClinVar that could settle what is open.
  The page of each change that cuts the protein short says who else is known with it.
- [Does a search for CMT2E find the people who have it?](summaries/NAMES.md) It misses most of them. The papers describe these people under 17 names, and the page shows what each of ten searches finds.
  `python3 tools/try_searches.py` runs them again.
- [The page for classifying variants](summaries/CURATION.md) now begins with what stands out. For 9 of the 17 open changes that laboratories have rated, no entry in ClinVar cites a paper that describes the people
  here. A new table shows what the entries say, when they were last looked at, and which papers they cite.
- It also warns of codon 472, where the older reference genome, GRCh37, has one letter too many. Three entries in ClinVar probably show that, and no change in a patient.
- ClinVar was read again on 1 January 2027. No change here has another class than before. One that it lists as disease-causing had been missed, Q373\*, so there are now 123 changes.
- In ClinVar, laboratories name seven papers that were on no list here. Two are laboratory studies, and they were added. Five tested patients but are behind a subscription, so they are now on the list of papers that
  could not be used. For papers that nobody here can read, the entries also say which changes they saw in people, and that is noted for 13 more.
- The one-minute video has the numbers of this version. It counts 175 people.
- `node tools/page/open_pages.js` now follows every mark of a chart that leads somewhere.

## 0.31.0 (2027-01-01)

**Ask a question in plain English, and get a chart**

- The chart page has a box for a question of your own, such as “Is hearing loss more common with N98S?”. You get a chart, an answer in a full sentence, how sure it is, and the papers behind it. The page shows
  how it read the question and names the words it does not know. When the data cannot answer, it says why.
- The box works by fixed rules, without AI. What you type stays in your browser.
- Any two groups can be set against each other, such as N98S against E396K. Before, a group could only be compared with everyone else.
- Several filters can be used at once, and a group can be left out. New to choose from are the country, the paper, the class in ClinVar, single signs, and whether a change is new in the family or inherited. New to
  show are the age and the years with the disease at the examination.
- Under the answer to a question, the page also names other results that clearly differ between the same people, though nobody asked for them.
- Every result is worked out once more with only the people described mainly with a nerve disease. The short answers now include everyone, and say whether they hold among these people too. Before, some of them
  were about these people alone.
- The search, and the page that sets gene changes side by side, now lead to a chart of the same question.
- The file with the numbers of a chart now holds the version of the data and the link of the chart, so it shows who was chosen and what was left out.
- In the sentence on 100 pairs of people, the three numbers now always add up to 100. Before, the last one could be off by one.
- Turning a phone keeps your place on the page, the words you typed and the lists you opened. Before, the page jumped to its top.
- [`examples/any-chart.py`](examples/any-chart.py) takes the link of any of these charts and works out its numbers once more. It gave the same numbers as the page for all 52,074 charts that were compared.
- `node tools/page/questions.js` asks the page 2,278 questions, and fails when one is read in another way than before.
- Links to charts that were made before still work. No data changed.

## 0.30.0 (2026-12-31)

**A menu with five sections, and a start page with less on it**

- The menu had 14 entries in a row and under “More”. It now has five sections, each with its pages and a line on what is there: Answers, Gene changes, People, Papers and About. A section opens with a click, a tap or
  the keyboard. On a narrow screen the sections stand under a button.
- “Make a chart” is now a button at the top, on a phone too. Before, it was not in the menu.
- The start page has a place for making charts, with questions to start from and a small chart of one of them: whether the disease begins earlier with N98S.
- The start page has less on it. How people are counted, and all files to download, are on the page [About](https://jberon.github.io/cmt2e-evidence/#/about).
- A link to a part of a page, such as the downloads on the page About, now takes the keyboard there too, and going back leads to the same place more exactly.
- Printed from a phone, the list of gene changes keeps its dots. Before, those of people with a known age were missing on paper.
- No data changed.

## 0.29.1 (2026-12-31)

**The start page and the list of gene changes open on phones again**

- In version 0.29.0 these two pages stayed empty on a narrow screen, such as a phone. The data, the files and all other pages were as they should be.
- `node tools/page/open_pages.js` now opens every kind of page at the width of a phone, a tablet and a laptop before a version goes out. It fails when a page is empty, has an error or is wider than the screen.
- The quick check keeps its order when a paper is added, so whoever has answered 60 questions finds the others where they were. In 10 questions the place of the words is now given as the abstract, where
  they stand.

## 0.29.0 (2026-12-31)

**What got in the way of someone new to this page**

An AI that had never seen this page got real tasks, such as a question about one child with N98S, or a mistake in what is said here about a paper of its own. It wrote down what misled it, stopped it or was
missing. When that was repaired, others got other tasks, and tested each sentence of this list. What they found is repaired here too. A few wishes are left for later, such as setting two gene
changes against each other in a chart of your own.

**A mistake can be reported without an account**

- “Report a mistake” now offers an email that is begun already, with the person or the gene change named in it, and GitHub as the other way. Before, it led only to GitHub, where one has to sign in. The plain
  pages of the gene changes have it too.
- When you answer on a check card, the page says that your answers are in your browser only until you send them, and shows how to send them. Before, a card ended with “This card is done”, and a correction could
  stay in the browser.
- Where only the authors of a paper can settle something, the page now asks them not to send details of a patient that are not in print.

**“No” is as clear as “yes”**

- People who hear normally now have “no hearing loss” on their page. Some had only “no” there, and others nothing.
- On the page [People](https://jberon.github.io/cmt2e-evidence/#/people) you can pick those who are said not to have a sign. Words such as “normal hearing” or “no tremor” lead there too. Before, the
  search found nothing for them. The box for words on that page finds words anywhere in a record and cannot tell yes from no. It says so now, and leads to the people who have the sign and to those who are
  said not to.
- The knee and ankle reflexes have filters of their own: absent, reduced, normal or brisk.
- A sign in standard terms now takes in the narrower terms below it, as in the Human Phenotype Ontology. The guides to the files say that this matters: “Hearing impairment” alone finds 26 of the 37 people with
  hearing loss.
- Where a paper puts a sign down to another gene, the counts, the comparison and the charts say so. This is so for the hearing loss of one person with F104V.

**The search understands everyday words**

- “Wasting”, “hard of hearing” and “floppy” now find the sign that a paper calls atrophy, hearing loss or hypotonia. “Foot drop”, “late walking” and “breathing difficulty” find the standard term for just that.
- It tells “has it” from “does not have it”. “No reflexes” finds those whose reflexes are absent, “no hearing problems” those who hear normally, and “can walk” those who walk, with or without help. A word that
  only brings a sign to mind, such as “heart” or “headache”, shows what belongs to it and leaves the choice to you.
- A sign beside a gene change, as in “N98S hearing loss”, leads to the people with that change who have it. The same goes for anything else that people can be filtered by, as in “N98S demyelinating” or
  “N98S Korea”. Two things at once, as in “women with hearing loss” or “N98S with hearing loss and tremor”, open one list of the people who have both, and each by itself. Where nobody has it, the page says so.
- It reads a question word by word and says which words it could not use, as with “late onset” in “N98S late onset hearing loss”. Two gene changes with a sign, as in “N98S or P8R with hearing loss”, are
  answered each by itself. “Hearing in women with N98S” shows both sides, those with a hearing loss and those said not to have one, and “women without N98S” says how many of the women have N98S.
- Short names of diseases, such as CMT1F or HSP, lead to people too, and so do ages, as in “began at age 5”, “onset < 10” or “after the second decade”.
- It takes whole questions, such as “is it inherited”, “what are the symptoms” or “does N98S cause hearing loss”. “Tremor or not” shows both sides, and for “hearing loss without N98S” it says how many
  of those people have N98S. Where a “not” leaves open what is meant, as in “tremor not severe”, it shows those who have the sign and those said not to, and leaves the choice to you. Where it finds nothing for
  a text as a whole, it says which part of it is here.
- A place in the protein or the DNA is enough, as in “codon 98”, “Asn98” or “c.293”. “L254fs” finds the frameshift there.
- Yes and no can stand behind a sign, as in “tremor: no, scoliosis: yes”, “tremor absent, scoliosis present” or “tremor-, scoliosis+”. “No hearing, balance or speech problems” is none of the three, and “weak hands and feet” finds the
  people who have both.
- It knows more topics, such as carrier and prognosis. On life expectancy it says that no paper used here has studied it.

**More on the page of each gene change**

- **People whom a paper reports only as a group** now stand there with what was found. For P22H the page said only that nobody was described. A paper has a family of 13.
- **Relatives of one family** stand beside each other, one line for each: when it began, how they walk, how fast the nerves are, and who has no signs.
- **Changes that cause the disease when both copies of the gene have them**, such as E210*, say so at the top. Where a paper tells of relatives with one changed copy, that stands there too. On the page People you
  can pick these people, and also those who carry a change without signs.
- **New cases that may be the same person are marked**, also in [the table for classifying](summaries/CURATION.md#new-in-the-child-de-novo). For L94F the page counts four new cases, and there may be only two.
  The filter for new changes no longer has two children in it who have the change from their mother.
- How people walk, with their age where the paper gives it. Severity scores that were missing, such as the CMT examination score. How many of the nerve tests come with numbers. For changes in many papers, which
  of them tell the most.
- For T88P it says that 10 of the 13 families of one paper are related, and gives the sentence that says so.
- The table of signs says how many people have a sign by that very name, and how many are said not to. Each number leads to the people.
- Eighteen entries on laboratory work had a sentence that did not say what came out. Now they do. Where nothing was tested to change the course of the disease, the table says “nothing”, not a dash.

**New**

- [Up to four gene changes side by side](https://jberon.github.io/cmt2e-evidence/#/compare?a=P8R&b=P8Q&c=P8L&d=P8S). The page of a change leads to a comparison with others at the same place in the protein, where
  people with them are described. The comparison now counts everyone who walks, also where a paper does not say whether with help, and it says what began: a neuropathy or something else.
- **What a person has checked** now stands beside the record, with the day and who it was: 48 facts on the pages of 34 people, and 12 on the check cards of patient groups.
  [About](https://jberon.github.io/cmt2e-evidence/#/about?at=how-well) says how often the reading was wrong, as far as the checks could find out, and that no clinician or geneticist has reviewed the data yet.
- **Pages that print well.** Tables fit the paper. On paper a page ends with the papers that it names and their numbers in PubMed, and the plain page of a change with a full reference for each. The list for checking N98S has the address of
  the paper beside each person instead. A list that you filtered says by what.
- **Tables that a phone can show.** Those with sentences in them are lists there now. Tables of numbers can still be wider than the screen, and say so. No word in a table is cut in two.
- **Bigger letters.** Whoever has set a bigger size of letters in the browser now gets it here too.
- A filter for a second sign on the page People, such as [hearing loss and tremor](https://jberon.github.io/cmt2e-evidence/#/people?sign=hearing_loss&also=tremor).
- The page People can be filtered by the kind of gene change, such as [nonsense](https://jberon.github.io/cmt2e-evidence/#/people?kind=nonsense), and by the part of the protein, such as
  [the rod](https://jberon.github.io/cmt2e-evidence/#/people?region=rod). The search knows both.
- What each column of the download means, beside the button on the page People.
- “Uncertain in ClinVar” is now “For classifying variants”, because half of that page is about every change.

**Put right**

- **A search for a gene change that is not here no longer opens the page of another one.** Up to 0.28.0 this could happen without a word: c.261C>T led to R421*, which is c.1261C>T. Of the 4,896 possible
  changes of one DNA letter, 112 did this. The search now says that nobody with the change is described here, and names the nearest changes with people. All 4,896 were tried again, and every possible change of
  one amino acid. The same could happen with a place alone, such as c.61, and with a number without a word. Now every place finds the changes that lie there, or says that there are none.
- Papers with the same first author and year now have a letter, as in Lerat 2019b, also in the column `paper` of `analysis.csv`. A preprint says that it is one.
- That the muscles of one person have a normal tone was missing among the standard terms. It is there now.
- The number of papers that could not be used, and of people whose hearing is known, is the same on every page now.
- Where a nerve of the arm gave no response, the lists say so. Before, they had a dash there, as if nothing was known. The same goes for a speed that a paper gives without naming the nerve.
- “Balance difficulties”, which Mul 2020 gives for 23 of its 25 people, has its exact standard term now, postural instability. It was under unsteady gait, which 30 people seemed to have. Papers say that of 7.
- Where it was not a neuropathy alone that began, the age has the illness beside it, as in most people with T88P.
- Six results of the 2017 review were given for “everyone published”. Three are about the 173 people who had been examined, and three about the 115 whose arm nerves had been tested. The review counts 320 people.
- The text on citing says that the DOI leads to the newest release, and where to find that of an older one.
- [The form for a new patient](https://jberon.github.io/cmt2e-evidence/new-patient.xlsx) asks whether tests confirmed the parents, and at what age the signs were looked for. It has words for a family in which only one parent was tested and for a
  mixed type of nerve disease, room for relatives who were not tested, and advice for a second visit. It says whom to count among the relatives.
- [The scripts to start from](examples/README.md) say how to run them on a copy that you downloaded. That needs no internet, and the numbers stay the same when the dataset grows. The first one compares only ages at which a neuropathy
  began, and says whose ages it leaves out.
- Building the dataset needs Python 3.12 or newer, and the guide says so now.

## 0.28.0 (2026-12-30)

**The gaps in the main table have now been compared with the papers**

For version 0.27.0 this was done for the 20 reports of people with N98S, and now it is done for the other 163. They had 4,070 gaps in the 37 columns on the person, the disease and the tests, and 186
of them are filled now. So where the main table has nothing, the paper mostly has nothing either. One look does not find every gap: the first found 82 of the 186, and two more, by other runs of the same
AI model, led to the rest. Three more turned up for two people with N98S. [How it was done, and by which rules](accuracy/README.md#everyone-else-gap-by-gap)

- **Ataxia and cerebellar signs:** 52 gaps of 29 people. All but one of these say that it is not there. Where a paper rules out ataxia as a whole, that now counts for sensory ataxia too, which fills 14 of
  them.
- **Late motor milestones:** 32 people did not walk late. Their paper names late walking for five others, and says that there were five.
- **New or inherited:** 27 people. For 25 of them, at least one affected relative carries the change too, so they are recorded as inherited, and how stays open. Where that relative may be this person's own
  child or grandchild, the change may be new in this person, and then it stays open whether it was inherited.
- **Thinking and learning:** 27 people. Their papers say that they have no trouble with it.
- **The type of nerve disease:** ten people who are known only from a family tree. It is the type that the paper names for the family.
- **Other signs:** 30 gaps of 18 people, among them the strength of the face in ten.
- **Nerve tests:** 25 more results of eleven people, nearly all in words, such as “reduced” or “normal”. 83 older results of three people now have the age at the test.
- **Other:** the age of two people when examined, the sex of one, one changed copy of another, and that one had no brain scan. With one of the ages, the answer on
  [results over time](https://jberon.github.io/cmt2e-evidence/#/over-time) has one more person. The disability score is now worse in the one who has had it longer in 77 of 100 pairs, and not in 76.
- `individuals.csv` also says of 15 more people whether they were the first of their family to be found, of five whether their parents are related, of three where their family is from, and of two what was
  noticed first. `group_results.csv` has three more results.

**The values that were there already have been compared once more, too**

Two readers, again AI, went through 1,575 values of 98 people and found none that was wrong. To see how well such a reader finds mistakes, 85 had been hidden among them, and they caught 84. For the people with
N98S this was done for version 0.27.0, and two large tables had been compared by a script. [What they questioned](accuracy/README.md#everyone-else-value-by-value)

**Put right**

- **“Dominant” was sometimes only a label.** Papers also say it of a gene, a change or the disease, for example with “AD” beside the name of the gene in a table. That tells how the disease runs in
  general, and not how it runs in this family. 31 people were recorded as dominant for no other reason. For 15 of them the paper shows or says that it is inherited, and one has no affected relative, so
  that is what stands there now. For the other 15 it is open again. `inheritance_reported` says what the word was said of, or what the paper shows.
- Two children whose mother was the first in the family with the change are now recorded as inherited, and not as dominant.
- Seven more values went further than their papers and are open again: that three people have no ataxia, the reflexes of two, and how one of these two walks. The paper on this last person (PMC4367087-4)
  describes the ill members of the family together, so none of the nine signs that stood here for this person can be tied to them, and all are taken out.
- Whether the parents are related is open again for four people. Their papers do not say it.
- The ten people who are known only from a family tree now have the name of the disease that goes with its type, such as CMT type 2.
- **The box for a word on the page People also searched the names of our columns.** So it found people for “hearing loss” who are recorded as having none. Now it searches what stands in the record, and
  for the name of a sign it leads to the people who have it.
- In the search, “numbness” led to loss of feeling and “unsteady gait” to ataxia, which are not the same. Each now leads to its own standard term.
- On a phone, the pages of six gene changes were wider than the screen.

**New: weak feet, weak hands and loss of feeling**

These are the core of the disease, but papers word them in many ways, and some give only a grade. `analysis.csv` now says yes or no to each of them: `foot_weakness` for 110 people, `hand_weakness` for 81
and `sensory_loss` for 105. [What counts as what](data/README.md#columns-that-need-care). The three stand between older columns, so read columns by name.

- The box “In short” on the page of a gene change names them, with how many people have each, how many do not, and of how many the papers do not say. [T88P](https://jberon.github.io/cmt2e-evidence/#/change/T88P)
  is an example.
- They can be picked for [your own chart](https://jberon.github.io/cmt2e-evidence/#/chart?show=walking&by=hand_weakness), and to find people.
- In [the list of every case with N98S](https://jberon.github.io/cmt2e-evidence/#/check?list=N98S), 24 of the 240 lines have changed. The numbers of the lines are the same.

## 0.27.0 (2026-12-30)

**New: [every case with N98S, line by line](https://jberon.github.io/cmt2e-evidence/#/check?list=N98S)**

A checking list for someone who knows CMT and has one sitting to spare. It has what our main table holds on the 20 published reports of people with this change: 240 lines, with the words of the papers
beside what we made of them. AI read these papers, and whether it understood them is for a person to say.

- One button marks everything on a person as right, so the time goes to the lines that need it. A shorter list has only the 111 lines where we had to judge, each with the reason.
- At the end the page counts the main signs again without the lines that were called wrong. So you see what a mistake would change.
- It works on a phone and on paper. The answers stay in the browser until you copy or download them, and a second person at the same computer can start with an empty list.
- Two scripts tie each line to its paper and to the tables. [How that works](METHODS.md#9-checks), and [the list as a table](accuracy/list-n98s.csv).

**New in the tables**

Writing the list meant comparing these records with their papers once more, value by value and gap by gap. [What that found](accuracy/README.md#every-case-with-n98s-value-by-value-and-gap-by-gap) also filled
gaps of people with other changes:

- The type of nerve disease of 17 people. The papers of seven sort them into CMT1 and CMT2, which stand for demyelinating and axonal. For nine in a paper on spastic paraplegia, its text and its table say it
  together, and for one a figure does.
- The family history of four people. Nobody else in their families is known to have the disease.
- A reduced sense of vibration in four people, whose papers say that feeling is reduced or lost in general, without naming vibration.
- How five people walk. Their papers say that they fall, run badly, walk on their heels or began to walk at 25 months. So they do walk, but whether they use an aid is not said.
- That two people do not have high arches, the age of one person when examined, and a normal brain scan of another.

**Put right**

- One person was recorded with absent reflexes at the knees and the ankles. The paper gives only the biceps and the knees, so the ankles are open again.
- One record held a second finding that most likely belongs to somebody else. The paper gives two people the same label, and draws a family tree for each.
- On the page of a change, the box on changes that are new in the family now also says what the papers show of the other families. For P8S it said that neither parent has the change. It arose in a parent, who
  has it in only part of the cells.
- On the checking page, an answer that is chosen again is taken back, and what you type beside an answer is kept when you go on. Two open tabs no longer overwrite each other, and the page says so when a browser
  does not keep the answers.

## 0.26.0 (2026-12-30)

**New: [make your own chart](https://jberon.github.io/cmt2e-evidence/#/chart)**

Pick what to show and what to compare it by: the gene change, sex, the years someone has had the disease, a test result or a sign. Everyone whose papers say both is a dot on the chart, and each dot opens
the record. Beside the chart stands what a careful reader would ask.

- **How sure is it?** Each comparison has a 95% range that suits small groups. Test results and ages are only compared between people of different families, and a large family counts no more than a small one.
- **Does it hold up?** The page makes the same comparison again inside single papers, among people who have had the disease about as long, among people with the same gene change, as if silence about a sign
  meant “no”, with families that probably have one ancestor counted as one, and without the one paper that matters most. It says when the difference is not seen there, when it cannot be confirmed, and
  when it may rest on one paper.
- **What else could be behind it?** The page says so when half of a group comes from one paper, when a group has had the disease for longer, or when two results go together because of the way they are made.
- The picture, the numbers, the sources and a link to the chart are there to take along, free to use with credit.
- [Eight common questions have a short answer](summaries/OWN_CHART.md). Two of them are a clear yes, and one more a yes that is not confirmed inside single papers.
- [A second program](examples/any-chart.py) works out the numbers of any chart from its link. Both gave the same numbers for 17,164 charts. [More about how they were compared](METHODS.md#9-checks).

**Changed**

- The 95% ranges of [which test results are worse in people who have had it longer](https://jberon.github.io/cmt2e-evidence/#/over-time) now come from the same method as those of the charts. Some of them moved
  by a few points. No answer on that page changes.

## 0.25.1 (2026-12-29)

**Put right**

- The visit counter kept the name of a file that was downloaded, and the files with the people of one gene change have that change in their name. The page says that a gene change is never kept beside a visit,
  so the counter now leaves it out. No download had been counted until then.
- Visits to the new pages with answers were counted as visits to a missing page.

## 0.25.0 (2026-12-29)

**A third answer: [how many people may have CMT2E?](https://jberon.github.io/cmt2e-evidence/#/how-many)**

By this estimate about one person in a million, which would be roughly 390 people in the United States. No count of them was found for any country, and less than half as many, or nearly three times as
many, would fit these counts too. The page works it out for 66 countries, with your own numbers if you have better ones. It says what the size of the group means for a study, and lists every count behind it.

- It also says how often a single gene change can be seen in the general population and still be what causes CMT2E. Five of the changes that people here carry are seen more often than that.
- As with the other answers, [a second script](examples/how-many.py) works out the same numbers with other tools. It also tries the ranges on made-up data. Four separate AI reviewers were asked to find
  what was wrong with earlier versions, and what they found is corrected.

**New in the tables**

- **21 more groups of patients who were tested**, ten of them without anyone who has an NEFL change. The earlier searches were for people with a change, so such groups were easily missed, and
  that made NEFL changes look more common than they are. [How they were found](METHODS.md#2-the-second-and-the-third-search). Five more papers are used for this, and twelve more are listed as papers that belong here but could not be used.
- **`cmt_counts`**: 33 published counts of how many people in one place have CMT of any type.
- **How often each change is seen in the general population** now comes from gnomAD itself, for all 121 changes that have a place on the genome. Until now only 16 had a number. 74 of the 121 have no
  confirmed copy among its 807,162 people. The pages now count both parts of gnomAD, the exomes and the genomes, and not only the first.

**Put right**

- The clinic from the United States in [Saporta 2011](https://pmc.ncbi.nlm.nih.gov/articles/PMC3058597/) now counts with its 787 people who had CMT, and not with all 1,024 who were seen there. Four of them have an NEFL
  change, as before.
- The list of papers that report ten people or more had one with 251 people. Those were all the people tested, and its abstract only says that NEFL changes are rare among them. It is no longer in the list.
- On a wide screen the pages with all changes, all papers and all tested groups ran off the side. They fit again.

## 0.24.0 (2026-12-29)

**A second answer: [when do people start to need help walking?](https://jberon.github.io/cmt2e-evidence/#/help-walking)**

It differs a lot between people. In the largest study, most people walked for decades before they depended on a wheelchair, but a cane, crutches or a walker can come much sooner. Nobody in that study
has N98S. The page draws each person behind the numbers, says how many people a trial would need to show a difference, and gives the numbers as a file.

- Most papers say how a person walked on one day, and not since when they used an aid. The page explains how a curve is worked out from that, and where the numbers are loose.
- As with the first answer, [a second script](examples/help-walking.py) works out the same numbers with other tools. Two separate AI reviewers were asked to find what was wrong with earlier versions, and
  what they found is corrected.

**[The first answer](https://jberon.github.io/cmt2e-evidence/#/over-time)**

- It now names a scan of the leg muscles as a measure that may move sooner, after a study of three other types of CMT.
- It no longer says that each person was seen once. Each person counts once, but some were examined at more than one age.

## 0.23.0 (2026-12-29)

**New: [answers from the data](https://jberon.github.io/cmt2e-evidence/#/answers)**

The tables say what each paper found. This new part of the web page takes a question that matters for a study and answers it from all of these people together. Each answer
says how sure it is, what could be done with it, and how it was worked out.

- **[Which test results are worse in people who have had it longer?](https://jberon.github.io/cmt2e-evidence/#/over-time)** The disability score, and the strength of hands and feet. The speed of the nerves
  shows no clear link with the years. The page draws the people behind each test, picks out those with one gene change, and gives the numbers as a file.
- The numbers were worked out twice, with different tools. [The second script](examples/over-time.py) runs on the public file, so anyone can repeat it. Before it was published, a separate AI reviewer
  was asked to find what was wrong with the first version, and what it found is corrected.

**Columns**

- `distal_arm_weakness` and `distal_leg_weakness` in `analysis` now reach their last step, weakness that reaches the upper arm or thigh, also where a paper grades those muscles one by one. Before, only papers that print
  steps such as +++ could reach it. That changes 15 people.

## 0.22.0 (2026-12-26)

An AI of another company, ChatGPT, audited version 0.21.0. Each point was tested against the data and the papers before anything was changed. [What it found, and what was done](METHODS.md#10-an-audit-from-outside).

**Numbers that were right, but easy to misread**

- **When the disease began.** Beside each median now stands how many people have only a range, only a word, or no age. The page of a change also says which illness began, where that was not simply a neuropathy, and when most of its
  people come from one paper. For T88P, 22 of the 23 people come from one paper on spastic paraplegia. Where a review of 2017 knew earlier or later beginnings than the papers here, the page says that too: it counted 12 people with N98S,
  and the disease began by age 3 in 11 of them.
- **How people are counted.** [LIMITATIONS.md](LIMITATIONS.md) and [the web page](https://jberon.github.io/cmt2e-evidence/#/about?at=counting) have the count by each rule. In every list of people, a remark now names who else someone may be, for example
  FC930-1 and FC930-3 in PMC8830812. It also marks the one person whom a paper counts but did not test.
- **Signs.** The page of a change now says how many people have a sign, how many do not, and for how many the paper is silent.
- **Nerve speeds.** The papers do not give the age at the test for 17 of the 62 people with a speed for the median nerve. That number now stands beside each speed, and so does the median of the tests that have an age.
- **Severity scores.** For 15 scores the paper does not name the version of the CMT neuropathy score. They had been put with the first version, and now they stand apart.
- **Two values are no longer shown as a median.** They stand as they are, because nothing lies between them.
- **Laboratory entries are not studies.** One paper can have several, one for each change and kind of model. Both numbers are given now: 94 entries from 51 papers.

**Put right**

- The words quoted for 15 severity scores did not show the score. Now they do, and every score says in which table, row and column it stands.
- The entries for 39008620 and 41267399 now say more exactly whose cells were used. The notes also say where several papers used cells from the same person.
- Two papers were missing from the list of those that belong here but could not be used: PMC7389102, in Chinese, with a child who has N98S, and 19942244, in French.
- In the phenopacket of PMC7488033-1, who has N98S, the time when a suspected mitochondrial disease began stood as the beginning of Charcot-Marie-Tooth disease. It is no longer there. In 23 phenopackets, the summary now says which
  illness the age is of.

**New**

- **Sixteen laboratory entries from four papers**: 32913194, 33593918, 35771920 and 42479886. They had been missed because their abstracts do not name an NEFL change. [How more were looked for](METHODS.md#6-the-other-tables).
- **On the page of a change, each paper that could not be used now has the reason.**
- **[Checks by script of what the numbers mean](tools/check_meaning.py)**, so that none of this comes back.
- **[The one-minute video](https://jberon.github.io/cmt2e-evidence/video/cmt2e-evidence.mp4) is a new cut**, with the numbers of this version. It now says that T88P, in the same gene, often looks different: most of these people had spastic paraplegia.

**Columns**

- `scores` has three new columns. `version_printed` and `version_evidence` say what the paper tells about the version of the scale, and `where_printed` where the score stands.
- `analysis` has six new columns. `onset_known_as` says whether the paper gives one age, a range or only a word, and `onset_is_of` which illness began then. `possible_repeat_of` and `change_assumed` mark the people whose count depends on
  the rule. `verified` and `facts_checked` say what a person has checked. In `cmtns_version`, `CMTNS` is now `not named`.
- `published_counts` has three new columns on when the disease began, from the same table of the 2017 review: `onset_first_decade`, `onset_last_decade` and `onset_by_age_3`.
- `sources` has a new column, `why_numbers_differ`, for papers that count more or fewer people than are here.

## 0.21.0 (2026-12-23)

The text of a paper does not hold everything that its pictures show. For this version, all figures of the papers and the supplementary files of the open copies were looked at.

**New**

- **[The family trees](summaries/TREES.md).** 24 trees from 12 papers, with 206 people in them: who is affected, who was tested, and who carries the change. All are drawn again in one style, from the new table
  `family_trees`. They are also on [a page of their own](https://jberon.github.io/cmt2e-evidence/#/trees), on the pages of the changes and the people, and in [a file for genetics software](docs/genome/README.md).
- **[How each change runs in families](summaries/CURATION.md#how-each-change-runs-in-families)**, for people who classify variants. For each family: the affected relatives who carry the change, how often
  it was passed on, who does not fit, which families are related to each other, and how a new change was shown to be new.
- **Ten more people**, so there are now 178. They are relatives who are drawn with the result of their test, and whom the text does not mention. They carry L312P, P440L, L268R or Y265C.
- **60 more results for groups of people with NEFL changes**, 20 of them from charts. For Taiwan they show
  [how often NEFL changes were found by age and by nerve speed](summaries/COHORTS.md#by-the-age-when-the-disease-began-and-by-nerve-speed).
- **[Where to see people, scans and tissue](summaries/OUTCOMES.md#pictures-and-videos).** The new table `pictures` leads to 22 figures and one video in the papers. None is copied.
- **Five changes that papers name as harmless or doubtful**: V76A, L97F, D468N, A498T and K529E. There are now 122 changes in `variants`.
- **More about people who were already here**, from their family trees: the sex of 8, whether one or both copies are changed for 12, and the place in the family for 13.
- **[A one-minute video](https://jberon.github.io/cmt2e-evidence/video/cmt2e-evidence.mp4)** that says in plain words what this is. It is at the top of the web page too, where “Why I built this” was. That is now under “About”.
- **[Only what we are allowed to use](https://jberon.github.io/cmt2e-evidence/#/about?at=permission)**: where the papers came from and on what terms, on the web page and near the top of the README.
- **[Two gene changes side by side](https://jberon.github.io/cmt2e-evidence/#/compare)**: the people who carry them, when it began, how they walk, their signs, nerve tests and laboratory studies.
- **A DOI for citing the dataset**: [10.5281/zenodo.25584001](https://doi.org/10.5281/zenodo.25584001). Zenodo keeps a copy of each release.
- **Each change in short.** The page of a change with three people or more now begins with a few sentences: when it began, the signs reported most often, and the type of nerve disease. Long pages list their parts at the top.
- **A plainer start.** The start page now says first what the disease is and who the page is for, and gives its medical names below that.
- **The first check by a person**, of a small sample of plain facts. [What it shows, and what it does not](accuracy/README.md#checked-by-a-person).
- **[A quick check](https://jberon.github.io/cmt2e-evidence/#/check) that needs no medical knowledge.** It shows one fact at a time beside the words of the paper, and you say whether the two match. The cards are now for people who know the field.
- **Family trees [to check](https://jberon.github.io/cmt2e-evidence/#/check).** A card shows a tree as it was drawn here, and a link opens the one in the paper.
- **[One page for everyone who wants to help](https://jberon.github.io/cmt2e-evidence/#/contribute)**: report a mistake, suggest a paper, ask for a feature, get the form for a new patient, check some of it, or send an email.
- **New papers are looked for about once a month** from now on. The first search, on 23 December 2026, found none to add.
- **[Why this was built](https://jberon.github.io/cmt2e-evidence/#/about?at=why)**, on the page “About” and in the README, with an address for questions and corrections.
- **Visits are counted**, without cookies, names or internet addresses. [What is kept, and how to leave your browser out](https://jberon.github.io/cmt2e-evidence/#/about?at=visits).
- **Easier on a phone.** People are shown as short blocks and not as a wide table. Buttons and links are larger, and the answers of the quick check stay within reach of the thumb.

**Put right**

- The average ataxia score in PMC8584387 is that of the 8 people with ataxia, and not of all 11 with an NEFL change.
- `supplement` in `sources` now tells papers without a supplement from papers whose open copy lacks it. There are 13 of those.

**Columns**

- `individuals` has a new column, `read_from_tree`. It says which facts come only from a family tree.
- `analysis` has a new column, `only_in_family_tree`, which marks the ten people whom only a drawing shows.
- `families` has nine new columns. `affected_relatives_with_it`, `affected_relatives_without_it`, `meioses`, `carriers_health_unknown` and `carriers_without_result` say how the change runs in the family.
  `de_novo_basis`, `de_novo_basis_quote` and `parents_confirmed` say how it was shown to be new. `family_tree` names the picture.
- `group_results` has three new columns, `people_are`, `people_with_change` and `overlaps_with`. They say whom `people` counts, and which other rows hold the same people. In `statistic`, `share` is now
  `share of people` or `share of voxels`.
- `families` has lost a column, `affected_carriers_in_paper`. It was filled for two families, and everyone it counted is now here.

## 0.20.0 (2026-12-23)

**New**

- **[A form for anyone who writes up a new patient](https://jberon.github.io/cmt2e-evidence/new-patient.xlsx)**, in Excel. It asks for the same facts as this dataset, in the same words, with the signs and the nerve tests that papers
  report most. It stays on your computer. Put it into the supplement of your paper, and others can set your patient beside the people here.
- **A way to add a paper that could not be used**, for the people who wrote it: they can [give its facts themselves](CONTRIBUTING.md), with the same form.

**Checked**

- **The last known gaps in the search.** A script looked inside 1,476 more papers of 2026, 169 very large supplementary files and 157 PDF files that are only pictures. Nobody
  had been missed. [METHODS.md](METHODS.md) has the details.

The tables are the same as in version 0.19.0.

## 0.19.0 (2026-12-23)

**New**

- **What two prediction programs say about each change.** For every change that swaps one building block of the protein for another, `variants` has five new columns, with the scores of AlphaMissense and
  ESM1b and how far each may count as evidence. The page of each change shows them.
- **A test of the two programs** on the changes that ClinVar has settled, in [the page for people who classify changes](summaries/CURATION.md#what-prediction-programs-say). Near the start of the protein,
  neither gives evidence even for changes that are known to cause disease, such as P8R and P22S.

**Corrected**

- On the web page, a link to a part of a page now opens at that part. It used to open at the top.

Everything else in the tables is the same as in version 0.18.0.

## 0.18.0 (2026-12-23)

**New**

- **The hospitals and institutes that have published people with NEFL changes.** [95 places in 32 countries or regions](summaries/COHORTS.md), each with its papers and how many people
  they report. Papers that could not be used are in it too. `sources` and `screening/not-included` have two new columns for it, `centre` and `centre_from`.
- **A script that finds new papers.** [`tools/new_papers.py`](tools/new_papers.py) asks Europe PMC the same questions as the searches here did, and looks for NEFL changes inside the papers that were
  added since. So the dataset can be kept up to date, by anyone.
- **For anyone who writes up a new patient**, [what papers leave out about a person](summaries/GAPS.md) now also says what makes each fact useful to others.

Everything else in the tables is the same as in version 0.17.0.

## 0.17.0 (2026-12-23)

**New**

- **Files for genome browsers.** [All 116 NEFL changes that have a place on the genome](docs/genome/README.md) are now in a VCF file and a BED file, for GRCh38 and for GRCh37. Links open them
  in the UCSC Genome Browser and in IGV. The page of each change has a link that opens the browser right there.
- **Two short scripts to start from**, [one in R and one in Python](examples/README.md). They read the tables from the web, and show how to count people and families, find everyone with a sign, and put a result
  beside the words of the paper.
- **Forms** to [report a mistake](https://github.com/jberon/cmt2e-evidence/issues/new?template=mistake.yml) and to [suggest a paper](https://github.com/jberon/cmt2e-evidence/issues/new?template=missing-paper.yml).

The tables are the same as in version 0.16.0.

## 0.16.0 (2026-12-23)

**New**

- **The dataset was compared with the papers, sentence by sentence.** A stronger AI model checked 4,110 sentences made from it. It called 22 wrong, and none of those is about a
  person's gene change, age, signs or test results. To see how well it looks, 175 mistakes had been hidden in the list. It caught 167. [The details](accuracy/README.md) and
  [every sentence that it questioned](accuracy/statement-check.csv) are here. This is one more check by AI, so still no person has checked a row.
- **Many more signs have a standard name.** `phenotypes` now holds 1,721 rows with 195 different signs. It had 1,429 rows with 127. So software can compare people on far more of them.
- **Knee reflexes, ankle reflexes and the sense of vibration** each have a column in `analysis`. [What each change looks like](summaries/PHENOTYPES.md) and the page of each change count them. With T88P the
  knee reflexes are brisk in 16 of 22 people, while the ankle reflexes are absent in 15 of the 22. With most other changes both are absent or reduced.
- **How common the disease is in a whole population.** One study says so. It examined 410,367 people in a republic in the south of Russia. [The figure](summaries/COHORTS.md) comes from one family.
- [SCHEMA.md](SCHEMA.md) explains all 432 columns of the 28 tables.

**Mistakes in version 0.15.0, now put right**

- Details of 21 of the 79 tested groups were wrong, missing or not exact. Eight groups were said to have been tested for NEFL one and all, although some of the people already had
  another cause and were not. For PMC6562034, the paper does say how many people had each change: two P8R, one P22S and three E396K.
- Two signs had the wrong standard name. Mild claw toes were stored as hammertoes. Someone whose knee and ankle reflexes are gone was stored as having no reflexes at all, although those in the arms are there
  (PMC13100818-1).
- One person was said to walk with an aid. The paper says only that she needs support when she turns (PMC6859411-1).
- What two papers say about nerve tests only in words was missing for seven people (PMC5580821 and PMC11091643).
- For some people, the checking page said that a paper does not give their age or any nerve test result, although it does.
- The notes of six laboratory studies named two human changes, E396K and Q332P, as the one that was studied. Each now names only the right one.

**If a script of yours reads these files**

- `analysis` has three new columns: `knee_reflexes`, `ankle_reflexes` and `vibration_sense_reduced`. They stand between the older ones, so read columns by name.
- `kind_of_count` in `cohorts` has a new value, `screened unless solved`: people whose cause was found first are in the count, but were not tested for NEFL.
- `features` and `cns_involvement` are shorter for 85 people, because 435 wordings that said the same thing twice were taken out. Every person keeps the same signs in `phenotypes`.
- [`phenotype_map.csv`](tools/maps/phenotype_map.csv) now holds only wordings that are in use.

## 0.15.0 (2026-12-23)

**New**

- **Quotes open the paper at the right spot.** 591 of the 689 different quotes open their paper at those exact words, and current browsers highlight them. The others lead to the
  supplementary file that holds them or to the publisher's page. On the web page the links stand beside the values. In the Excel file the quotes themselves are links. The new
  table [`quote_places`](data/quote_places.csv) lists them all.
- **Anyone can check the dataset, without medical knowledge.** [The checking page](https://jberon.github.io/cmt2e-evidence/#/check) shows one card at a time, such as a person,
  with short sentences that are right or wrong. The 310 cards come in a random order, so the answers show how often the dataset is wrong. Someone who wrote one of the papers can check
  just that one.
- [`tools/fetch_papers.py`](tools/fetch_papers.py) also keeps each paper as PubMed Central has it, which [`tools/make_places.py`](tools/make_places.py) needs to make the links.
- [SCHEMA.md](SCHEMA.md) explains all 429 columns of the 28 tables.

**Mistakes in version 0.14.0, now put right**

- Two plus signs of one person (32979786-6) were stored as "þ", which is how the PDF holds them.
- One quote ran on into the notes under a table (PMC9480926), and one was cut in the middle of a word (37170966).

## 0.14.0 (2026-12-23)

**New**

- **How people walk.** The table `walking` holds 131 facts: who walks without an aid, with braces, with an aid or in a wheelchair, at what age, and when that changed, each with
  the paper's words. How they walk is known for 83 of the 168 people. [What has been measured](summaries/OUTCOMES.md) has a chart of it by age.
- **What the papers call the disease.** `disease` and `disease_id` in `analysis` give the closest standard name. [What each change looks like](summaries/PHENOTYPES.md) counts them,
  and says how few of these papers a search for "CMT2E" finds.
- **A plain page for each gene change**, [to print or send](https://jberon.github.io/cmt2e-evidence/change/). Web searches can find these too.
- **A file for each person that genetics software can read**, in [`phenopackets/`](phenopackets/README.md).
- **A reading list** of all 183 papers for Zotero or EndNote: [`docs/reading-list.ris`](docs/reading-list.ris).
- **Anyone can now check the quotes.** [`tools/fetch_papers.py`](tools/fetch_papers.py) downloads the open papers, and [`tools/check.py`](tools/check.py) compares every quote with them.
- [The web page](https://jberon.github.io/cmt2e-evidence/) shows how each person walks, has filters for that and for the name of the disease, and describes itself in the form that Google
  Dataset Search reads.
- The web page works better with a keyboard, with a screen reader and for people with low vision. Outlines and pale dots are darker, every table row has a name that is read out, and
  the charts with links can be used without a mouse. An automatic check of 23 views at three widths (axe-core, for WCAG 2.2 level AA) finds no problem. Nobody who uses a screen reader
  has tried it yet.
- [SCHEMA.md](SCHEMA.md) explains all 425 columns of the 27 tables.

**Mistakes in version 0.13.0, now put right**

- Nine wordings had been given a sign that was too broad or not quite the right one, which made 11 rows of `phenotypes` wrong. Normal mental development, for example, was stored as "no
  delay", and pain in the feet as nerve pain in no particular place. Four people had a sign marked as absent while a more exact form of it was marked as present. A check now looks for that.
- The first author of PMC11949311 was given as Trong. It is Nghia.
- [What is still missing](summaries/GAPS.md) said that no walking distance was found. For three people the paper says roughly how far they can walk.

**If a script of yours reads these files**

- `analysis` has four new columns: `disease`, `disease_id`, `walking` and `walking_age_years`. They stand between the older ones, so read columns by name.
- `loss_of_ambulation` in `analysis` now also uses the walking table, and 70 rows that had `NR` have an answer.
- The `note` in `variant_literature` is now in whole sentences.

## 0.13.0 (2026-12-23)

**Mistakes in version 0.12.0, now put right.** No number copied from a paper for a person was wrong, but these were:

- It said that only 2 of the 40 changes had published treatment work, and that the other 38 had none. That was wrong, because the list of
  laboratory studies had 9 entries and had missed most of them, mice with P8R and P22S among them. The list now has 78 entries from 47 papers. At least one laboratory
  study was found for 22 of the 43 changes that people here carry. A review that is not a study (PMID 31689415) was taken out.
- In `analysis.csv`, the nerve results of five people were mixed from more than one visit, and those of a sixth were averaged over two points of the same nerve. Each
  person's nerve results now come from one visit, with the age at it.
- CURATION.md counted new changes and affected relatives once for each person. It now counts them once for each family.
- `gnomad_af` held some frequencies from other studies than gnomAD. They are now apart, and each has its source.
- Three severity scores that the paper marks "ND", which means not done, were listed as scores. They are removed.
- The hearing loss of one person (PMC4262589-1) was missing, and the class of a change that a paper calls "probably pathogenic" was filed under another scale.
- Some people who may be the same as someone else here were not marked. 12 are now, where 7 were before.
- The places of two deletions on the genome were one letter too low.
- "E397K is mouse numbering" was only half true: some older human papers count one position higher as well.
- Some totals did not agree from one page to another. A script now compares the numbers in the guides with the data.

**New people and papers**

- A second search looked inside full papers and their supplementary files. It added 24 papers and 9 people, and showed that the first screen had left out three papers that belong
  here. [METHODS.md](METHODS.md) has the details, and [`screening/second-search.csv`](screening/second-search.csv) has every paper.
- 90 papers, 168 people (between 156 and 168 different ones) from 113 families, 117 NEFL changes of which 43 are carried by people here, 1,133 nerve results and 124 severity scores.

**New tables**

- `families`: de novo changes, whether affected relatives carry the change, and whether families have it from one shared ancestor, with the paper's words
- `strength`, `imaging`, `biopsies` and `blood_tests`: muscle strength, MRI of muscles and nerves, biopsies, blood tests
- `group_results`: results that a paper gives only for a group
- `cohorts`: 79 groups of people who were tested, and how many had an NEFL change
- `published_counts`: how many people a 2017 review counted for each change
- `variant_summary` and `variant_literature`: everything here on each change, and every paper that reports it, used here or not
- `variants` now lists every change that a person here carries, that a paper found here names, or that ClinVar lists as disease-causing, with ClinVar's class, places on both
  builds of the genome, and older names

**New columns**

- `analysis`: `sensory_ataxia` and `cerebellar_signs` stand apart from `ataxia`, because most papers do not say which kind of ataxia they saw. `brain_mri`, `romberg_sign`,
  weakness in arms and legs, the age at the nerve study, the country, and whether the change is new in the family are there too.
- `models_and_therapies`: `license` gives the reuse terms of each laboratory paper.
- `duplicates`: 18 comparisons, each with the reasons in plain words and what would settle it. There were 12.

**New ways to read it**

- [The web page](https://jberon.github.io/cmt2e-evidence/) is rebuilt: a page for every change, person and paper, search by change, older name, sign, country or author, a table
  of the nerve tests and severity for each change, charts, and drawings that fit a phone.
- [`summaries/`](summaries/) has five new pages: [what has been measured](summaries/OUTCOMES.md), [where people were found](summaries/COHORTS.md),
  [models and laboratory studies](summaries/MODELS.md), [the papers](summaries/LITERATURE.md) and [what is still missing](summaries/GAPS.md).
- [SCHEMA.md](SCHEMA.md) explains all 411 columns of the 26 tables, and `datapackage.json` describes them for software.
- The Excel file stores numbers as numbers, and links to every paper.

**Checked**

- Claude Fable read the new material without seeing the dataset: 13 rows about people, 225 strength grades, 48 group results, 27 blood tests and 64 groups of patients. No value for a
  person was wrong. It found three biopsies that had been missed and a wrong detail in 20 of the 64 groups, all put right.
- The signs that Claude Fable had recorded for 86 people were compared with those here, one by one. The signs that PMC4782242-1 does not have, and a normal EEG of PMC11091643-2, were
  missing and are added.
- The terms of the 86 papers from PubMed Central were compared with its own records. All were as recorded. PubMed marks none of the 90 papers as retracted.
- The six people with axonal CMT in PMC6562034 turned out to be the six of PMC3242783. Their group results are marked as people who are listed here.

**If a script of yours reads these files**

- The pages moved to `summaries/`, the scripts to `tools/`, the lists of wordings to `tools/maps/`, and `datapackage.json` to the top folder.
- `individuals`: `segregation_confirmed` and `segregation_method` moved to `families`. `affected` and `family_key` are new.
- `analysis`: `family` is now `family_key`.
- `sources`: `cohort_country` is now `country`.
- `variants`: `clinvar_ids` is now `clinvar_id`, and `gnomad_af` is now four columns. `individuals_count` and `has_mouse_model` are now in `variant_summary`. `lovd`,
  `targeted_by` and `haplotype_coverage_note` are gone.
- `models_and_therapies`: `therapy_id` is now `study_row_id`, `model_system` is `model`, `approach` is split into `study_kind` and `intervention_tested`, and `status` and `quote_verified` are gone.

## 0.12.0 (2026-12-22)

**New**

- [A web page](https://jberon.github.io/cmt2e-evidence/) for browsing the people reported with each gene change.
- `cmt2e-evidence.xlsx`: every table in one Excel file, with a guide to all the columns.
- `data/analysis.csv`: one row per person, with grouped values ready for analysis.
- `data/phenotypes.csv`: signs and symptoms as Human Phenotype Ontology terms, with the full map in `phenotype_map.csv`.
- `other_genetic_findings` in `individuals.csv`, and an explanation of every column in `datapackage.json`.

**Checked**

- The other 27 papers with patients were read a third time by a stronger model that was not shown the dataset, and every cell of
  the largest patient table (PMC8830812, 38 people) was compared by script. With that, all 159 people have a check beyond the
  first two readings. No printed number had been copied wrongly.

**Fixed**

- Four nerve results in PMC4227917 were missing and are added.
- Five results that papers give for all nerves, all sensory nerves or distal muscles were stored as results for the legs.
- Three values meant something else in the paper: an age at diagnosis stored as age at examination (PMC10345048), the start of one
  episode stored as the onset of the disease (PMC8926773), and a hearing loss described in mice (PMC4262589).
- Smaller changes and new notes are listed in `accuracy/third-reading.csv`.
- 66 papers, 159 people, 40 variants, 1,133 nerve findings, 104 severity scores.

## 0.11.0 (2026-12-22)

- **Two new pages for readers, made from the same data.** [PHENOTYPES.md](summaries/PHENOTYPES.md) shows what each variant
  looks like in published patients. [CURATION.md](summaries/CURATION.md) gathers the evidence for variants that ClinVar calls
  uncertain or does not list. `make_summaries_md.py` writes both. No data changed.

## 0.10.0 (2026-12-22): first public version

- **Stricter rights rule.** Only papers with an open licence or a text-mining notice are used now. Twelve
  papers without one, most of them free to read, were taken out with everything drawn from them: 50 people, 4 variants, 129 nerve
  findings and 10 scores. They are listed in `screening/not-included.csv`.
- Long prose quotes were cut to the sentence that supports the row.
- 66 papers, 159 people, 40 variants, 1,129 nerve findings, 104 severity scores.

## 0.9.0 (2026-12-22)

- **Ten of the hardest papers (50 people) were read a third time by a stronger model that was not shown
  the dataset.** No recorded number was wrong. It found 44 missing nerve results, 40 of them in one
  supplementary table (PMC3242783), and the inheritance of six people. All are added. A second look at
  the other supplements gave one more value, the onset age in PMC4782242.
- **Fixed:** eight visual evoked potential times were stored as lower-limb nerve results and are now
  only in `cns_involvement`; three people were marked heterozygous where the paper does not say so;
  onset printed as "∼1.5" is now 1.5 for four children; `CMAP` and `SNAP` are spelled one way.
- 19 papers that had only been searched for NEFL were read in full and are now in `sources.csv`. None
  adds an NEFL case. An earlier note that no carrier is described in them was wrong for PMC4545408: two
  people there carry an NEFL variant beside a different genetic cause.
- 78 papers, 209 people, 44 variants, 1,258 nerve findings, 114 severity scores.

## 0.8.0 (2026-12-22)

- **Supplementary files were read for the first time.** Nine papers had tables describing NEFL
  carriers. They name the two variants PMC11707620 left unnamed, give nerve values for the three
  patients in PMC10789325, describe the PMC8418338 donor, and add 14 people from four papers.
- Three more papers were read in full: PMC10174204, PMC8409130 and PMC4994270 (4 people).
- 59 papers, 209 people (between 202 and 209 distinct), 44 variants, 1,222 nerve findings, 114 severity
  scores.
- **Fixed: 14 nerve results were stored as "not reported" when the paper says "no response"**
  (PMC3242783 and PMC8340036 print "NR" and define it that way). Added a release check for it.
- The p.Pro8Arg donor in PMC8418338 carries c.22_23delinsAG, not c.23C>G. It is now a separate variant,
  and the donor is no longer a possible repeat of the Taiwanese patients.
- `sources.csv` has a new column, `supplement`.

## 0.7.0 (2026-12-22)

- 54 papers, 191 distinct people, 41 variants, 1,178 nerve findings, 111 severity scores.
- Removed 14 nerve rows that recorded one finding twice because the two readings had worded it
  differently, and added a release check so it cannot recur.
- c.296A>C and c.2T>G were looked up in ClinVar and are not there.
- Two variants whose paper prints no notation are now marked "cannot be looked up" instead of
  "not in ClinVar".

Versions before 0.10.0 were working drafts and were not published. Numbers in their notes include papers that have
since been taken out.

## Planned

- A person checks a sample of rows against the papers. This is needed before version 1.0.
