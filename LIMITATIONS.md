# What this dataset does not establish

Read this before you use any number in it.

1. **No person has checked any row.** AI read the papers, AI settled the differences, and the checks that followed were made by AI
   or by script. `verified` is `no` on all 173 rows.

2. **Readings that agree can still be wrong.** They all come from models of one company, so a mistake that one tends to make,
   another may make too. The later checks found mistakes that two readings had shared: nerve results left out, "no response" stored
   as if nothing was reported, results for all nerves stored as results for the legs, and a wrong detail in 20 of 64 patient
   groups. The last check, of 4,110 sentences, found 22 wrong, most of them about groups or in notes. A person would probably find more.
   [accuracy/README.md](accuracy/README.md) says what was found.

3. **It is only part of what has been published, and thin on the older papers.** A 2017 review counted 320 people published up
   to July 2016, in 67 families if each person without affected relatives counts as one. This dataset has 43 people of those
   years, from the review itself or from papers that may be reused, and 125 from later papers. 59 papers that belong here could
   not be used: 38 are behind a subscription and 16 were left out for rights reasons (see 13).
   [Each is listed](screening/not-included.csv). There are surely others that the searches missed.

4. **The number of people with a change does not show how common it is.** It depends on which papers may be reused. P22S has 72
   people in the 2017 review and 1 here. L268P has 17 there and 1 here.

5. **It is not a count of everyone with CMT2E.** People who were never published are not in it. Some who were may be in it twice:
   12 are marked as possible repeats, so the number of different people is between 156 and 168. Repeats that the papers give no
   sign of would not have been caught.

6. **`NR` means that the paper does not say.** An empty hearing field does not mean normal hearing. How often each field is filled,
   for the 168 people:

   | Field | Filled |
   |---|---:|
   | sex | 78% |
   | age when examined | 67% |
   | inheritance | 64% |
   | age when it began, as a number | 61% |
   | type of neuropathy | 57% |
   | one or two copies changed | 51% |
   | walking | 49% |
   | brain or spinal cord | 38% |
   | hearing | 26% |
   | ancestry | 15% |

   So do not calculate a rate from these columns. "Hearing loss in x% of carriers" cannot be worked out from this dataset. 21 people are
   known by little more than their change: no age, no nerve test and no sign.

7. **Published people are not typical people.** The unusual and the severe are more likely to be written up. Two papers supply 63
   of the 168 people, and many of the others are relatives of each other.

8. **For nearly everyone there are results from one examination only.** 8 people were examined more than once with results. A
   difference between younger and older people here does not show how one person changes.

9. **Some detail in the papers is missing here.** Figures and family trees were not read. Supplementary files were read or searched
   where the open copy has them, and the `supplement` column of `data/sources.csv` says which. The 24 papers of the second
   search were read for what they say about NEFL, and not from start to finish. In PMC5580821, some "greater than" and "less than"
   signs may have been lost from the CMAP values. Check those against the paper.

10. **Values are as printed**, except in the tables that are worked out from others (see 14). "Childhood" stays a word, and units stay
    as the paper gives them. `features` is free text from two readings and can say the same thing twice, so count signs in
    `phenotypes.csv` instead.

11. **Some entries rest on judgement.** Each is explained in its notes.
    - PMC13033916 prints c.54G>C with p.Tyr18\*. That DNA change is not possible on NM_006158.5. It is recorded as printed and marked.
    - One person in 32979786 is counted by the paper as a carrier but was not tested.
    - The changes of the two people in PMC11707620 come from its supplementary table, matched to them by the number of copies and the
      type of change.
    - The father in PMC11949311 is included, although the paper never says outright that he carries the change.
    - One child in PMC12735297 is included although the paper does not name the change.

12. **Classes, frequencies and predictions are copies.** They were read from ClinVar, dbSNP and the European Bioinformatics Institute on
    23 December 2026, and they change. gnomAD itself was not searched, so "no figure found" does not prove that nobody carries a change. No
    class in any table is this dataset's own opinion. A score from a prediction program is a computer's estimate and not a finding in people. Near
    the start of the protein, such scores give no evidence even for changes that are known to cause disease.

13. **Papers were left out for rights reasons.** A paper is used only if it has an open licence or a notice that allows text
    mining. 16 papers were left out under this rule, although most are free to read. Together they describe more than 80 people,
    among them the first family reported with this disease and several of the largest families. Leaving them out says nothing about
    their quality. Read them too. 12 of the 16 had been read for early versions of this dataset, before the rule was set. What came
    from their full texts was then removed, except how many people each one describes.

14. **`analysis.csv` and `phenotypes.csv` involve choices.** They group the papers' wording and give signs standard names, so some
    detail is lost. An AI made the choices, and they can be corrected in [`tools/maps/`](tools/maps/). 199 of the 804 wordings have
    no standard name, because they are normal results, details of a test, or too vague. A sign with no row was not reported, which is
    not the same as absent.

15. **The groups of patients that were tested cannot simply be compared.** They differ in who was sent for testing and in which genes were
    ruled out first, and some include the same people. A share can be worked out only where `kind_of_count` starts with `screened`,
    both numbers are given, and both count the same thing, for example families. Where commoner causes were ruled out first, the share is
    higher than among everyone with CMT.

16. **The laboratory studies are a list, not a judgement.** 55 of the 78 entries were read from the abstract alone. Only published work
    is there. A programme that has been announced or funded, but not published, is not in it, and that says nothing about whether
    the work continues.
