# What this dataset does not establish

Read this before using any number in it.

1. **No person has checked any row.** AI read the papers, AI settled the differences, and the
   checks that followed used AI readings or scripts. `verified` is `no` on all 160 rows.

2. **Readings that agree can still be wrong.** All of them used the same family of models, so a mistake
   one tends to make, another may make too. Every person has now had one more check: 84 were read a
   third time by a stronger model, and 75 were compared with a separate AI reading or a scripted copy of
   the printed tables. See [accuracy/README.md](accuracy/README.md). These checks found mistakes that two
   readings shared: "no response" results stored as if nothing was reported, nerve results left out, and
   results for all nerves stored as results for the legs. A person would probably find more.

3. **It is not every published case.** 47 of the 113 papers that passed screening are not in it.
   28 are behind a subscription and 15 were left out for rights reasons (see 12). The missing papers
   include several of the early family reports. Nineteen papers with
   no countable case were read once, not twice, and two were read only in their supplementary tables.
   See [`screening/not-included.csv`](screening/not-included.csv).

4. **It is not a count of how many people have CMT2E.** People reported in papers that are missing
   here, and people never published, are not counted. Some are probably counted twice: 7
   rows are marked as possible repeats, so the number of distinct people is between 152 and 159, and
   repeats that the papers give no sign of would not have been caught.

5. **`NR` means the paper does not say.** An empty hearing field does not mean normal hearing. How
   often each field is filled, over the 160 rows:

   | Field | Filled |
   |---|---:|
   | sex | 78% |
   | age at examination | 67% |
   | neuropathy type | 59% |
   | inheritance | 64% |
   | age at onset, as a number | 62% |
   | zygosity | 49% |
   | central nervous system involvement | 39% |
   | hearing loss | 27% |
   | walking ability | 19% |
   | ancestry | 16% |

   So do not read a rate off these columns. "Hearing loss in x% of carriers" cannot be worked out
   from this dataset.

6. **Published cases are not typical cases.** Unusual and severe patients are more likely to be
   written up, and a few large families and cohorts supply many of the rows.

7. **Some detail in the papers is missing here.** Figures and pedigrees were not read.
   Supplementary files were read or searched where the open-access copy has them; the `supplement`
   column in `data/sources.csv` says which. The muscle MRI grades and sciatic nerve sizes in the
   supplement of PMC8830812 are not here. In PMC5580821 some "greater than" and "less than" signs may have been
   lost from the CMAP values. Check those against the paper.

8. **Values are as printed**, except in `analysis.csv` and `phenotypes.csv` (see 13). In the other files nothing is converted. "Childhood" stays a word, and units stay as the
   paper gives them. `features` is free text built from two readings, so it can say the same thing
   twice; do not count words in it.

9. **A few assignments rest on judgement.** Each is explained in `notes` or `normalisation_note`.
   - PMC13033916 prints c.54G>C with p.Tyr18\*. That DNA change is not possible on NM_006158.5. It is
     recorded as printed and flagged.
   - One person in 32979786 is counted by the paper as a carrier but was not tested.
   - The variants of the two people in PMC11707620 come from its supplementary table, matched to them by
     zygosity and variant type.
   - 5 rows are known only by variant, in some cases with a phenotype label (PMC4994270, PMC8409130,
     PMC11043192), and 8 more only by variant and phenotype label (PMC4578331).
   - The father in PMC11949311 is included although the paper never says outright that he carries the
     variant.

10. **The classification columns are not this dataset's opinion.** ClinVar's class was copied on 23
    December 2026 (UTC) and can change. `classification_normalised` groups the papers' own wording
    into six values using `classification_map.csv`.

11. **The treatment table lists published work only.** A programme that is funded but unpublished is
    not in it. Its absence says nothing about whether it is moving forward.

12. **Papers were left out for rights reasons.** A paper is used only if it has an open licence or a notice
    allowing text mining. 15 papers that passed screening do not, although most are free to read. Between
    them they report at least 56 people who are not here, including the first family described with this disease and
    several of the largest families. Each is listed with the reason in
    [`screening/not-included.csv`](screening/not-included.csv). Their absence says nothing about their
    quality: read them too.

13. **`analysis.csv` and `phenotypes.csv` involve choices.** They group wording and give symptoms standard names, so some
    detail is lost. An AI made the choices, and they are open to correction in `analysis_groups.csv` and
    `phenotype_map.csv`. 332 of the 948 wordings have no HPO term, because they are normal results, test details or too vague to
    code. A sign with no row was not reported, which is not the same as absent.
