# Ask a question, get a chart

Type a question about the people in these papers, or build a chart step by step. You also see how sure the answer is. The pictures, the numbers and the links are free to use, with credit.

AI read the papers, and the maker of this dataset has checked 60 facts so far. Open the paper before you rely on a value.

**[Open it on the web page](https://jberon.github.io/cmt2e-evidence/#/chart)** <!-- not on the web page -->

![Short answers to common questions, each with its 95% range](figures/chart.svg)

## Short answers

Each of these comes from one chart. Open it to see the people behind the answer, or to change the question. For an age or a test result, the number says in how many of 100 pairs of people, from different families, the answer is yes. At 50 there is no difference. “Yes” means that the 95% range leaves out “no difference”, and that none of the checks below takes the difference away.

| Question | Answer | Everyone in the chart (95% range) | Only inside single papers | People |
|---|---|---|---|---|
| [Does it begin earlier with N98S?](https://jberon.github.io/cmt2e-evidence/#/chart?show=onset&by=protein_change&pick=N98S) | Yes | 95 (79 to 99) | 92 (58 to 99) | 112 |
| [Does it begin earlier with a nonsense change?](https://jberon.github.io/cmt2e-evidence/#/chart?show=onset&by=consequence&pick=nonsense) | Yes, but it is not confirmed inside single papers or among people described mainly with a nerve disease | 83 (59 to 94) | too few to compare | 112 |
| [Does it begin earlier when both copies are changed?](https://jberon.github.io/cmt2e-evidence/#/chart?show=onset&by=zygosity&pick=homozygous) | Not sure | 75 (49 to 90) | too few to compare | 70 |
| [Does it begin earlier in women than in men?](https://jberon.github.io/cmt2e-evidence/#/chart?show=onset&by=sex&pick=female) | No sign of it | 50 (37 to 63) | 39 (24 to 58) | 111 |
| [Does the demyelinating type begin earlier?](https://jberon.github.io/cmt2e-evidence/#/chart?show=onset&by=neuropathy_group&pick=demyelinating) | Not sure: it is not seen among people with the same gene change | 79 (65 to 88) | 63 (38 to 82) | 89 |
| [Is the response of the ulnar nerve smaller with a change in the head of the protein?](https://jberon.github.io/cmt2e-evidence/#/chart?show=ulnar_cmap_mv&by=protein_region&pick=head) | Yes | 82 (60 to 93) | 82 (51 to 95) | 60 |
| [Does a smaller response of the ulnar nerve come with more disability?](https://jberon.github.io/cmt2e-evidence/#/chart?show=fds&by=ulnar_cmap_mv) | Not sure | 66 (48 to 79) | 66 (48 to 80) | 28 |
| [Is hearing loss more common with N98S?](https://jberon.github.io/cmt2e-evidence/#/chart?show=hearing_loss&by=protein_change&pick=N98S) | Not sure | 11 of 13, and 23 of 30 others: 8 more in 100 people (24 fewer to 36 more) | 0 more in 100 people (65 fewer to 65 more) | 43 |

- **Nonsense changes: one family decides.** Four relatives with R421\* were weak from birth and first taken to have a muscle disease, though [Agrawal 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC4227917/) concludes that the weakness comes from the nerves. So they are not among the people described mainly with a nerve disease, and there it is 74 (47 to 89). With them it would be 78 (54 to 91), which leaves out “no difference”.
- **Hearing loss: silence decides.** If the papers that say nothing about hearing meant “no”, it would be 44 more in 100 people (18 more to 65 more), which is clear. But they may say nothing because nobody tested it.
- **All of them** describe the people in the papers. Papers often tell of the more severe or unusual cases, and what goes together need not be cause and effect.

## How a question is read

- **By fixed rules.** The page looks for what is to be shown, who is compared with whom, and who is left out. There is no AI in it, and every number comes from the chart. Your words are read in your browser. They are not sent, kept or counted.
- **The answer is a sentence,** and not “yes” or “no”. It says what these papers show, such as who was younger when it began, so it stays true however the question was meant. The questions in the table above are fixed, so there the answer can be “Yes”. When the 95% range includes “no difference”, the page says “Not sure”. It says “No clear difference” when the number is close to no difference and no check shows one either. A clear result that a check takes away is “Not sure” too.
- **It says how it read you.** Under each answer stand the chart that was chosen and any words that the page does not know. Rules can misread a sentence, so look there before you use an answer. “Worse” can mean several things. Then the page takes the first result that enough families have on both sides, names it, and offers the others.
- **When the data cannot answer,** because too few papers tell of it or because the page does not know the words, there is no chart, and the page says why.
- **What nobody asked.** The same comparison is made for every other result, and the page names those that are clearly different too. With so many comparisons about 3 in 100 look clear by chance, so take them as questions to test.

## How it is worked out

- **Who is in it.** Everyone with signs of the disease whose papers give what is shown and, for a comparison, also what people are compared by. Each person counts once, with one examination. Someone whose two results are known to be from days more than five years apart is left out.
- **What the values are.** Where a paper gives only a range for the age when it began, the middle is used, and the dot is a ring. A nerve that does not respond has a response of 0 and no speed. Speeds of children known to be under 5 are left out, because nerves are still speeding up at that age. In charts of how people walk, “in infancy” counts as age 1.
- **Two people from different families.** Relatives are alike, and some families are large. So people are only compared with people from other families, and every two families weigh the same, however many people they have. The number says in how many of 100 such pairs the one from the group, or the one with more of what is compared by, has more of what is shown. When both have the same result, the pair counts as half. This is the concordance index, or (Somers’ D + 1) / 2. Two people who are alike in what is compared by are no pair. So two families weigh less when only some of their people differ in it, and the number can change a little when “Show” and “Compare by” trade places.
- **The 95% range** of that number is worked out with a formula that suits small groups, method 5 of [Newcombe 2006](https://pubmed.ncbi.nlm.nih.gov/16217835/), with families in the place of people. So a family counts as one, however many people it has. Where the families differ from each other more than the formula expects, the range is widened to what they show.
- **A sign or a kind**, such as hearing loss, is compared by how many have it, with the range of [Newcombe 1998](https://pubmed.ncbi.nlm.nih.gov/9595617/) for the difference between two shares. Here every person counts. The range is as wide as with one person from each family, and wider when one family is much larger than the others. Three of the checks compare people two by two here as well: inside single papers, with as many years, and with the same gene change. They take the pairs in which only the one from the group has it, less the pairs in which only the other one has it.
- **Clear** means that the 95% range, as it is printed, leaves out “no difference”. Where nothing is going on, about 3 comparisons in 100 still look clear, by chance. A chart of kinds, such as the type of nerve disease, makes one comparison for each kind. So when you try many charts, take a clear result as a question to test, not yet as a finding. A comparison needs at least eight families, with four or more on each side.

## How a result is checked

- **Inside single papers.** Only people from the same paper are compared. They were chosen and tested more alike than people of different papers. Some papers looked for people with one sign, such as hearing loss or spastic paraplegia, so that sign is bound to be common there. A clear result is confirmed when it is clear there too.
- **As many years with the disease.** Only people who have had it about as long are compared, five years apart at most.
- **Mainly a nerve disease.** In 27 of the 167 people the change shows itself mainly in another way, such as spastic paraplegia, and their age when it began is when that began. So a result is worked out once more with only the people described mainly with a nerve disease. Here too, a clear result is confirmed when it is clear there.
- **The same gene change.** Only people with the same gene change are compared. When two results are set against each other, their relatives are in this check too.
- **Silence taken as “no”.** Papers mostly name a sign when it is there. So a comparison by a sign is made once more as if silence meant that the sign was not there. People who are only drawn in a family tree are left out of this check, because the papers say nothing else of them.
- **Related families.** In [Mul 2020](https://pubmed.ncbi.nlm.nih.gov/32979786/), ten of the 13 families with T88P are related, and its authors suggest that the change goes back to one founder. It does not say which ten. In the main result the 13 count as separate families, and in this check as one.
- **Without one paper.** A clear result is worked out again without each paper in turn. The page names the paper on which most of the result hangs, and says when too few people are left without it to tell. For the parts of the protein, the kinds of gene change and the classes in ClinVar, it does the same with each gene change.
- **When a difference is not seen.** The page says so when the number of a check comes within 5 of 50, or falls on the other side, and the range of the check rules out the first number. For signs it is within 10 of 0. When the check has too few people to tell, the page says that instead.

## How the numbers were tested

- **On made-up results.** For 300 of these comparisons, drawn at random in version 0.31.0, the results were dealt out again among the families, once so that nothing is going on and once so that a difference stays. On average the 95% range held the right answer in 97 of 100 tries, and in the worst of them in 81.
- **With a second program.** [`examples/any-chart.py`](../examples/any-chart.py) takes the link of a chart and works out its numbers from the public file, with other tools than the page. In version 0.31.0 both gave the same numbers for all 6,212 charts that can be made with everyone in them, and for 45,862 with only some people or without one paper ([`tools/compare_charts.py`](../tools/compare_charts.py)).
- **What stays open.** A range can be too narrow when there are only four or five families on one side and they are very unlike each other. Up to seven people may be in the data twice, because two papers may describe the same person. The page says so where it matters.

The code is in [`tools/page/chart.js`](../tools/page/chart.js), [`tools/answer_chart.py`](../tools/answer_chart.py) and [`tools/answering.py`](../tools/answering.py).

Written by `tools/answer_chart.py` from the files in `data/`. Do not edit by hand. <!-- not on the web page -->
