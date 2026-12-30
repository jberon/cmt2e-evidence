# Scripts to start from

Two short scripts that do the same thing, one in R and one in Python. Each reads the tables from the web, so you can run it without downloading anything else.

| | Needs | Run it |
|---|---|---|
| [`first-look.R`](first-look.R) | R, and nothing more | `Rscript first-look.R` |
| [`first-look.py`](first-look.py) | Python 3 with pandas and matplotlib | `python3 first-look.py` |

They show how to:

1. keep one row for each person
2. compare the age when it began between gene changes
3. count each family once
4. find everyone with a sign, by its standard name
5. put a result beside the words of the paper
6. draw a chart

## A second opinion on an answer

[Answers from the data](../summaries/ANSWERS.md) takes a question that matters for a study and answers it from everyone here. These scripts work out the same numbers from the public files, with other tools than the page used, so you can check them or change them. With `--try-ranges` they also try the 95% ranges on made-up data.

| | Needs | Run it |
|---|---|---|
| [`over-time.py`](over-time.py), for [Which test results are worse in people who have had it longer?](../summaries/OVER_TIME.md) | Python 3 with pandas and numpy | `python3 over-time.py` |
| [`help-walking.py`](help-walking.py), for [When do people start to need help walking?](../summaries/HELP_WALKING.md) | Python 3 with pandas and numpy | `python3 help-walking.py` |
| [`how-many.py`](how-many.py), for [How many people may have CMT2E?](../summaries/HOW_MANY.md) | Python 3 with pandas and numpy | `python3 how-many.py` |
| [`any-chart.py`](any-chart.py), for every chart that you [make yourself](../summaries/OWN_CHART.md) | Python 3 with pandas and numpy | `python3 any-chart.py "the link of the chart"` |

[How to read the data](../data/README.md) says what to watch out for, and [SCHEMA.md](../SCHEMA.md) explains every column.
