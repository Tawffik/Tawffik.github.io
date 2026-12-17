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
