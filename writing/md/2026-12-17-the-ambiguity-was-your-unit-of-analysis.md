# The ambiguity you measured was your own unit of analysis

*Published December 17, 2026 · Labels: OSINT, Method*

Name matching across a public registry produces a number that looks like a fact about the world: this share of company names is ambiguous. It is usually a fact about the file you counted. The same registry, the same normalisation and the same script will tell you 37.2% or 0.3% depending on whether one row is one company, and one of those answers is wrong by a factor of a hundred.

## The artifact

`labs/records-unit/records_unit.py` downloads the SEC's `company_tickers.json`, normalises every company title the same way, and counts name collisions twice: once with a ticker row as the unit, once with the CIK as the unit.

    python3 records_unit.py

No key, no account, one public file. The SEC asks for a descriptive User-Agent and the script sends one.

## The measurement

    rows (tickers)             10344
    entities (distinct CIK)     7941
    CIKs holding >1 ticker      1425
    most tickers on one CIK       45

    shared normalised names, counted per row:     3850 rows    (37.2% of rows)
    shared normalised names, counted per entity:    26 entities (0.3% of entities)

    CIK 927971   BANK OF MONTREAL /CAN/                   45 tickers
    CIK 1026214  FEDERAL HOME LOAN MORTGAGE CORP          25 tickers
    CIK 70858    BANK OF AMERICA CORP /DE/                17 tickers

Read the last three lines as the explanation for the first two numbers. One registrant holds 45 tickers, so its name appears 45 times, and every one of those rows "collides" with the other 44. Count rows and you conclude that over a third of the registry is ambiguous. Count entities and you find 26 registrants out of 7,941 whose name is genuinely shared with a different registrant.

Both numbers come from the same file in the same run. The 37.2% is not a measurement of the registry. It is a measurement of a mistake.

## The rule

Before you publish a name-collision or match rate from any registry, say what one unit is and count that:

1. **Find the identifier before you count.** The registry has one: the CIK. A file that lists tickers is a view of registrants, not a list of them.
2. **Count both ways and report both.** Per row and per entity, in the same run. If the two numbers differ by more than a rounding error, the row count is a statement about the file's shape, not about the world.
3. **Explain the gap with the rows themselves.** In this case 1,425 registrants hold more than one ticker, and the largest holds 45. That one fact accounts for the entire difference, and it takes one line of code to print.
4. **Report the normalisation too.** Suffix stripping is a choice. This script drops inc, corp, ltd, holdings, group, trust, fund, partners and similar tokens. A different list gives a different collision rate, so the list belongs next to the number.

The decision point is step 2. Counting one way is fast and produces a confident percentage. Counting both ways costs one more dictionary and tells you whether the percentage means anything.

## What this does not prove

It does not say the registry is clean: 26 registrants do share a normalised name with another registrant, and a name-only lookup would have to disambiguate them. It says the ambiguity is 0.3%, not 37.2%, and that the larger number was produced by the analyst rather than found in the data. It also says nothing about whether the CIK itself is the right identifier for any particular question; it is the one this file carries.
