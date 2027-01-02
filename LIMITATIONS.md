# What this dataset does not establish

Read this before you use any number in it.

1. **Whole records have not been checked by a person yet.** AI read the papers, AI settled the differences, and the checks that followed were made by AI
   or by script. `verified` is `no` on all 183 rows, and `facts_checked` in `analysis.csv` counts the single facts that a person has compared. The maker of this dataset, who is not a clinician, has compared 60 facts with the words of the papers so far, and all of them matched.
   Those were plain facts, such as an age or a number.

2. **Readings that agree can still be wrong.** They all come from models of one company, so a mistake that one tends to make,
   another may make too. The later checks found mistakes that two readings had shared: nerve results left out, "no response" stored
   as if nothing was reported, results for all nerves stored as results for the legs, and a wrong detail in 20 of 64 patient
   groups. A later check, of 4,110 sentences, found 22 wrong, most of them about groups or in notes. Another one, of 1,575 values in the main
   table, found none that was wrong. Then every record was compared with its paper once more, and 74 things came to light that did not match, 27 of them larger: three patients had been counted twice, two
   people had been counted as ill although their paper does not say how they are, and signs of weakness did not follow the notes under a table ([METHODS.md](METHODS.md#11-a-re-reading-of-every-record)). A person would probably still find more.
   [accuracy/README.md](accuracy/README.md) says what was found.

3. **It is only part of what has been published, and thin on the older papers.** A 2017 review counted 320 people published up
   to July 2016, in 67 families if each person without affected relatives counts as one. This dataset has 51 people of those
   years, from the review itself or from papers that may be reused, and 124 from later papers. 78 papers that belong here could
   not be used: 49 are behind a subscription and 24 were left out for rights reasons (see 13). Seven of the 78 only tell of groups in which
   nobody had a change. [Each is listed](screening/not-included.csv). There are surely others that the searches missed.

4. **The number of people with a change does not show how common it is.** It depends on which papers may be reused. P22S has 72
   people in the 2017 review and 1 here. L268P has 17 there and 1 here.

5. **It is not a count of everyone with CMT2E.** People who were never published are not in it. Some who were may be in it twice. So the
   count depends on the rule:

   | Counted | Number |
   |---|---:|
   | records, one for each person in each paper | 183 |
   | people, without the 8 records that repeat someone from another paper | 175 |
   | of these, people with signs of the disease | 167 |
   | people, if PMC8830812-37 and PMC8830812-38 are one person | 174 |
   | people, without 32979786-3, whom the paper counts but did not test | 174 |
   | people, if all 9 possible repeats are repeats | 166 |

   166 to 175 shows what the rule does to the count. It is not a margin of error, and the true number can lie outside it: repeats that the
   papers give no sign of would not have been caught. `possible_repeat_of` in `analysis.csv` says whom someone may repeat, and
   [`data/duplicates.csv`](data/duplicates.csv) says why.

6. **`NR` means that the paper does not say.** An empty hearing field does not mean normal hearing. How often each field is filled,
   for the 175 people:

   | Field | Filled |
   |---|---:|
   | sex | 87% |
   | type of neuropathy | 69% |
   | whether the change is new, or how it is passed on | 69% |
   | age when examined | 66% |
   | one or two copies changed | 60% |
   | age when it began, as a number | 58% |
   | walking | 48% |
   | brain or spinal cord | 37% |
   | hearing | 25% |
   | ancestry | 16% |

   So do not calculate a rate from these columns. "Hearing loss in x% of carriers" cannot be worked out from this dataset. 29 people are
   known by little more than their change: no age, no nerve test and no sign. 10 of them are only in a family tree, where a filled
   symbol is all that says that they are ill. `only_in_family_tree` in `analysis.csv` marks them.

   Some gaps are not the paper's but ours. So for versions 0.27.0 and 0.28.0, the gaps on the person, the disease and the tests were compared with the papers once more. Of about 4,700 gaps, 232 are filled
   now: 21 of people with N98S, and 211 of everyone else. One look does not find them all. The first found 8 of those 21, and 82 of the 186 that version 0.28.0 filled for the others. So some of the gaps
   that are left will be ours too.

7. **Published people are not typical people.** The unusual and the severe are more likely to be written up. Two papers supply 65
   of the 175 people, and many of the others are relatives of each other.

8. **For nearly everyone there are results from one examination only.** 8 people were examined more than once with results. A
   difference between younger and older people here does not show how one person changes.

9. **Some detail in the papers is missing here.** What a scan, a piece of tissue or a nerve curve looks like is here only where the paper
   puts it into words, and [`data/pictures.csv`](data/pictures.csv) says where to see it. 13 papers have a supplement that their open copy
   lacks, so it was not read. The `supplement` column of [`data/sources.csv`](data/sources.csv) names them and says what is in it. The 24 papers of the
   second search and the five of the third were read for what they say about NEFL, and not from start to finish. In PMC5580821, some "greater than" and "less than"
   signs may have been lost from the CMAP values. Check those against the paper.

10. **Values are as printed**, except in the tables that are worked out from others (see 14). "Childhood" stays a word, and units stay
    as the paper gives them. `features` is free text from two readings and can say the same thing twice, so count signs in
    `phenotypes.csv` instead.

11. **Some entries rest on judgement.** Each is explained in its notes.
    - PMC13033916 prints c.54G>C with p.Tyr18\*. That DNA change is not possible on NM_006158.5. It is recorded as printed and marked.
    - One person in 32979786 (32979786-3) is counted by the paper as a carrier but was not tested. `change_assumed` in `analysis.csv` marks this person.
    - PMC8830812 counts 37 patients, and 40 records are from it. Its table of signs has all 37. Two more are relatives whom only its family trees show. The
      last is FC930-1, aged 63, who is only in its table of nerve results, while FC930-3, aged 37, is only in its table of signs. The paper's totals add
      up only if they are one woman, but the paper does not say so. Both are kept, and the second is marked as a possible repeat.
    - The changes of the two people in PMC11707620 come from its supplementary table, matched to them by the number of copies and the
      type of change.
    - The father in PMC11949311 is included, although the paper never says outright that he carries the change.
    - One child in PMC12735297 is included although the paper does not name the change.
    - Two people in PMC6627755, a paper on tests of embryos, are called patients, but it does not say whether they are ill, or which of the two parents carries the change. Their health is `NR`.

12. **Classes, frequencies and predictions are copies.** They were read from dbSNP and the European Bioinformatics Institute on
    23 December 2026, from gnomAD on 29 December, and from ClinVar on 1 January 2027, and they change. gnomAD left out groups of patients with a disease of childhood, so a
    change that it lists nobody with can still be carried by people with CMT2E. No class in any table is this dataset's own opinion. A score from a prediction program is a computer's estimate and not a finding in people. Near
    the start of the protein, such scores give no evidence even for changes that are known to cause disease.

13. **Papers were left out for rights reasons.** A paper is used only if it has an open licence or a notice that allows text
    mining. 24 papers were left out under this rule, although most are free to read. Together they describe more than 80 people,
    among them the first family reported with this disease and several of the largest families. Leaving them out says nothing about
    their quality. Read them too. 12 of the 24 had been read for early versions of this dataset, before the rule was set. What came
    from their full texts was then removed, except how many people each one describes.

14. **`analysis.csv` and `phenotypes.csv` involve choices.** They group the papers' wording and give signs standard names, so some
    detail is lost. An AI made the choices, and they can be corrected in [`tools/maps/`](tools/maps/). 200 of the 828 wordings have
    no standard name, because they are normal results, details of a test, or too vague. A sign with no row was not reported, which is
    not the same as absent.

15. **The groups of patients that were tested cannot simply be compared.** They differ in who was sent for testing and in which genes were
    ruled out first, and some include the same people. A share can be worked out only where `kind_of_count` starts with `screened`,
    both numbers are given, and both count the same thing, for example families. Where commoner causes were ruled out first, the share is
    higher than among everyone with CMT. A study that found nobody with an NEFL change often does not name the gene in its abstract, so such groups are
    easier to miss, and that too makes the share look higher. For ten groups the number comes from a table in another paper, and not from their own.
    The counts of how many people have CMT differ even more, because each looked for people in its own way. For most of them only the free abstract was read.

16. **The list of laboratory work is a list, not a judgement.** It has 98 entries from 53 papers, one for each change and kind of model in a paper, so
    entries are not studies. 65 of them were read from the abstract alone. Several papers can use
    cells from the same person, and the notes say where that is known. Only published work
    is there. A programme that has been announced or funded, but not published, is not in it, and that says nothing about whether
    the work continues.

17. **The family trees cannot show how often someone carries a change and stays well.** Papers print the trees in which the change goes with
    the disease. Of the 129 people drawn as well, 24 have a known result. For most of the others the paper says that they were not tested,
    or says nothing. A tree also shows only what the authors knew when they drew it.
    Some people without signs do carry the change: 5 people here do, and in the tree of the family with P440L one of two parents drawn without
    signs must. No paper gives the age of any of them, and the disease can begin at 70. [The families that do not fit](summaries/TREES.md#who-carries-the-change).
