# Data and measurement notes

I-Cheng Yeh, [Default of Credit Card Clients](https://doi.org/10.24432/C55S3H), UCI Machine Learning Repository. Source and derived data are available under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The extract retains 30,000 rows, reorders monthly statuses chronologically and omits demographic fields. One row represents one client.

| UCI CSV | Extract | Meaning |
|---|---|---|
| ID | client_id | Source key for joining the six months |
| X1 | credit_limit | Credit limit in New Taiwan dollars |
| X12 | sep_bill | September statement amount in New Taiwan dollars |
| X11, X10, X9, X8, X7, X6 | apr, may, jun, jul, aug, sep | Repayment status from April through September 2005 |
| Y | default_next | UCI binary label for default payment the following month |

## Mapping and caveats

* In report columns ending in `_group`, 0 combines −2, −1 and 0. UCI describes −1 as paid duly but leaves −2 and 0 unclear. Keep the original values in the input. Group 1 is a one-month delay and group 2 covers delays of two months or more. A transition below 2 does not establish full repayment.
* `band` uses September statement amount divided by credit limit. 0 = non-positive, 1 = above 0 and below 50%, 2 = 50% to below 90%, 3 = 90% and above. These descriptive cutoffs do not define credit policy. There are 590 negative bills, 2,008 zeros and 2,115 bills above the limit. No rows were discarded or capped.
* Positive bills sum max(statement, 0) per client. The result measures statement balances, not loss or exposure at default.
* Missing combinations have zero clients. A default rate with no clients is undefined. April entries and exits are blank because March is unavailable. CSV rates are proportions between 0 and 1.
* Viewing earlier months through a September filter is retrospective. Avoid using it as a forecast. The outcome is never used to construct status groups.

## Optional source refresh

From the repository root run `python prepare.py` to retrieve the [UCI CSV](https://archive.ics.uci.edu/static/public/350/data.csv), or `python prepare.py path/to/data.csv` to use a local copy. SHA-256 provides a fingerprint of the downloaded file. The script compares it with the stored value before overwriting the extract. Even a change in line endings can give a different fingerprint. If the check fails, review the source version and compare fields and totals before accepting a replacement. Run `python build.py` afterward.

```text
45bcf4df62ff2e237a74eb155cabfb4bbbc171219a0637daef44fdad07503dd0
```
