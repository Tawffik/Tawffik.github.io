# records-unit

Count name collisions in a public registry twice: once per row, once per
entity. The difference between the two numbers is your unit of analysis.

    python3 records_unit.py

Source: the SEC's `company_tickers.json`, one row per ticker with its CIK.
No key, no account. SEC asks for a descriptive User-Agent; the script sends one.

## The recorded run

    rows (tickers)             10344
    entities (distinct CIK)     7941
    CIKs holding >1 ticker      1425
    most tickers on one CIK       45

    shared normalised names, counted per row:     3850 rows    (37.2% of rows)
    shared normalised names, counted per entity:    26 entities (0.3% of entities)

    CIK 927971   BANK OF MONTREAL /CAN/                   45 tickers
    CIK 1026214  FEDERAL HOME LOAN MORTGAGE CORP          25 tickers
    CIK 70858    BANK OF AMERICA CORP /DE/                17 tickers

The same registry, the same normalisation, the same script: 37.2% or 0.3%,
depending on whether a ticker is counted as a company. It is not.

## What the two numbers mean

Counted per row, 3,850 of 10,344 ticker rows share a normalised name with at
least one other row, across 1,434 names. Counted per entity, 26 of 7,941
registrants share a normalised name with another registrant, across 13 names.
The gap is 1,425 CIKs that hold more than one ticker, one of which holds 45.

## freshness.py: is the row current?

`freshness.py` samples registrants, fetches each one's submissions index from
data.sec.gov, and measures the age of the most recent filing. No key; SEC asks
for a descriptive User-Agent and about ten requests a second, and the script
sleeps between calls.

    python3 freshness.py --sample 120 --seed 7

Recorded run, as of 2026-12-17:

    sample           120
    fetched          120
    errors           0
    median_age_days  9
    over_365_days    7
    over_730_days    0
    under_30_days    91
    oldest           1730869 Everything Blockchain, Inc. last filed 2025-05-05 (591 days)

Median nine days, and 7 of 120 rows (5.8%) with no filing in over a year. The
sample is registrants that carry a ticker, which is a bias: unlisted
registrants are not in this file and may be staler.
