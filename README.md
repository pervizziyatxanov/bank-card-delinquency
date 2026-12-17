# Credit card delinquency in Taiwan

https://github.com/user-attachments/assets/0ef78f11-ae64-47ac-8bba-a46194291951

[Azərbaycanca](README.az.md) · [Dashboard](dashboard.html) · [SQL reports](sql/03_analysis.sql) · [Source and definitions](data/README.md)

**Observed data** · Taiwan · April–September 2005 · [UCI dataset](https://doi.org/10.24432/C55S3H)

**What does a September statement miss?** Of 23,182 clients with a non-positive September payment code, 447 had a delay of at least two months in August. Their next-month default rate was **38.0%**, compared with **13.4%** for those with non-positive codes in both months.

[SQLite queries](sql/02_views.sql) track changes in repayment status for 30,000 cardholders. [Python](build.py) reconciles monthly totals and builds the interactive dashboard.

![Dashboard showing six monthly delinquency rates and an August to September transition matrix](docs/dashboard.png)

## Reading the portfolio

The UCI next-month default label is positive for **6,636 of 30,000 clients (22.12%)**. The table below holds the September status group fixed and looks back one month.

| August code | September code | Clients | Next-month defaults | Rate |
|---|---|---:|---:|---:|
| ≤ 0 | ≤ 0 | 22,735 | 3,037 | 13.36% |
| 2+ | ≤ 0 | 447 | 170 | 38.03% |

The gap is **24.67 percentage points**. The larger group still contributes many more defaults. Tracking rates and counts together makes that distinction visible. The [full matrix](docs/portfolio_matrix.csv) includes all observed transitions.

A [five-month lookback](docs/prior_history.csv) tells a similar story. Within that same September group, the default rate was 11.7% for clients with no 2+ month in April–August and 22.7% for those with exactly one. Only 27 clients had a 2+ code in all five earlier months, so the tail is noisy.

## Why the September decline needs a second look

August had 4,410 clients in the 2+ group. In September, 991 entered and 2,271 left, bringing the count to 3,130. Of those leaving, **1,824 moved to code 1**, while 447 moved to a non-positive code.

Across the portfolio, code 1 appears 28 times in August and 3,688 times in September. Before attributing the decline to collections, verify the reporting cutoffs and how each month was coded. A useful monthly report would keep the previous status alongside the latest status and reconcile entries and exits.

## Explore offline

1. Extract the ZIP and open **dashboard.html** in a browser. GitHub's file viewer displays source code. The dashboard includes its own aggregate data and works offline.
2. Select **Row share**. In the August 2+ row, 48.5% remained in 2+ in September. Select **Default rate**. In that same cell, 71.3% defaulted the following month. These percentages have different denominators.
3. Filter on the September statement-to-limit ratio. The chart follows the selected September clients back through April. A star marks denominators below 30. Use **AZ** for Azerbaijani.

## Reproduce

Python 3.10+ with SQLite 3.25+ is sufficient. The default workflow uses the included data, with no package installation or network access.

```sh
python build.py --db
python -m unittest discover -s tests -v
```

The build creates four CSV reports, renders the dashboard from [its template](web/template.html) and optionally writes a local database. Run [the analysis queries](sql/03_analysis.sql) in a SQLite client against `portfolio.sqlite`. The PNG above is a browser screenshot of the supplied release.

| Output | Unit |
|---|---|
| [monthly.csv](docs/monthly.csv) | September balance band × month, with flows across 2+ |
| [transitions.csv](docs/transitions.csv) | Band × August group × September group |
| [portfolio_matrix.csv](docs/portfolio_matrix.csv) | Observed August and September pairs across all bands |
| [prior_history.csv](docs/prior_history.csv) | September group × number of April–August months with a 2+ code |

The results describe a historical sample with a single outcome month. They cannot establish a causal effect, estimate current bank losses or validate individual lending decisions.

**Source** — I-Cheng Yeh, [Default of Credit Card Clients](https://doi.org/10.24432/C55S3H), UCI Machine Learning Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The included extract selects and renames fields. All cohort definitions and summaries are derived for this analysis.
