# What each variant looks like in published patients

One line per variant with at least three people here. Use it to see which variants have enough published detail to
compare, and where the detail runs out. Generated from `data/` by `make_summaries_md.py`; do not edit by hand.

**These are not rates.** Papers pick unusual patients, relatives share a line, and a dash means no paper here says.
Middle values are medians, with the lowest and highest in brackets, and `n` is the number of people behind them.
No person has checked these values yet.

| Variant | People | Papers | Age at onset, years | Type the papers give | Median motor velocity, m/s | Sural sensory response absent | Peroneal motor response absent | Hearing loss | CMTNS or CMTNSv2 |
|---|---:|---:|---|---|---|---|---|---|---|
| p.T88P (c.262A>C) | 23 † | 2 | 50 (20–70, n=21) | axonal 1 | — | — | — | — | — |
| p.E396K (c.1186G>A) | 17 | 5 | 9.5 (2–40, n=14) | intermediate 8, axonal 4, demyelinating 3 | 39.5 (19.2–49, n=14) | 12 of 14 | 6 of 14 | 7 yes, 0 no | 20 (7–29, n=12) |
| p.N98S (c.293A>G) | 16 † | 13 | 2 (1–2, n=5) | demyelinating 7, axonal 1 | 29 (25–34, n=7) | 3 of 3 | 1 of 2 | 11 yes, 1 no | 19 (7–31, n=2) |
| p.I384F (c.1150A>T) | 12 | 1 | 13.5 (8–35, n=12) | intermediate 12 | 37.6 (34.1–45.7, n=10) | 2 of 10 | 3 of 10 | 2 yes, 0 no | 19 (7–34, n=11) |
| p.P440L (c.1319C>T) | 8 | 6 | 47.5 (35–60, n=2) | axonal 4, demyelinating 1 | 39.8 (38.7–40.9, n=2) | 0 of 2 | 0 of 2 | 1 yes, 0 no | 3 (n=1) |
| p.P8R (c.23C>G) | 7 | 4 | 10 (10–10, n=2) | axonal 2, mixed 1 | 39.5 (38.2–40.8, n=2) | 2 of 2 | 2 of 2 | 1 yes, 0 no | 14.5 (13–16, n=2) |
| p.E210\* (c.628G>T) | 6 | 1 | 1.5 (1.5–1.5, n=4) | axonal 4 | 21 (12–25, n=4) | 4 of 4 | 1 of 4 | 0 yes, 4 no | 22.5 (16–27, n=4) |
| p.L94F (c.280C>T) | 5 † | 3 | 2 (2–12, n=4) | demyelinating 5 | 31.5 (30–33, n=2) | 2 of 2 | — | 4 yes, 0 no | — |
| p.L312P (c.935T>C) | 5 † | 2 | 12.5 (5–22, n=4) | intermediate 4 | 41.8 (36.5–46.4, n=4) | 0 of 4 | 1 of 4 | — | 10.5 (5–15, n=4) |
| p.R367\* (c.1099C>T) | 4 | 1 | — | demyelinating 2 | 21 (n=1) | — | — | — | — |
| p.R421\* (c.1261C>T) | 4 | 1 | — | — | — | — | — | — | — |
| p.Tyr18\* (c.54G>C) | 4 | 1 | 7.5 (2–8, n=4) | demyelinating 4 | — | — | — | — | 22.5 (21–25, n=4) |
| p.P22R (c.65C>G) | 4 | 1 | 10.5 (3–15, n=4) | demyelinating 4 | 18.2 (15.9–20.5, n=2) | 4 of 4 | 4 of 4 | 3 yes, 0 no | 27.5 (24–32, n=4) |
| p.L97I (c.289C>A) | 3 | 1 | 32 (n=1) | mixed 2, demyelinating 1 | 27.4 (n=1) | 2 of 3 | 1 of 3 | 1 yes, 0 no | 14 (0–22, n=3) |
| p.D99A (c.296A>C) | 3 | 1 | 46 (35–49, n=3) | — | — | — | — | — | — |
| p.Y265C (c.794A>G) | 3 | 2 | 37.5 (33–42, n=2) | axonal 3 | 53 (50–56, n=2) | — | 1 of 1 | — | — |
| p.L268R (c.803T>G) | 3 | 3 | — | axonal 2 | 48 (n=1) | — | — | — | — |

17 variants are shown, carried by 127 people. The other 22 have one or two people each and are in [VARIANTS.md](VARIANTS.md).

† At least one of these people may be the same person reported in another paper here.

p.T88P stands apart: 22 of its 23 people come from one paper that describes mainly hereditary spastic paraplegia.

## How the columns are worked out

- **Age at onset** uses numbers only. Onset given in words, such as "infancy", is left out, so early onset is under-counted.
- **Nerve results** use each person's first study. Where a paper gives several velocities for the nerve, they are averaged. A response counts as absent when every
  recorded side is absent or printed as 0.
- **CMTNS and CMTNSv2** are two versions of one severity score, and higher is worse. They are shown together here but are not
  identical; `data/scores.csv` keeps them apart.
- **Hearing loss** counts what a paper says about that person. Silence is not counted as normal hearing.
- Someone reported in two papers is counted once where that is confirmed. See [`data/duplicates.csv`](data/duplicates.csv).
