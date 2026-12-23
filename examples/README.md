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

[How to read the data](../data/README.md) says what to watch out for, and [SCHEMA.md](../SCHEMA.md) explains every column.
