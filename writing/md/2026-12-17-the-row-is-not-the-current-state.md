# The row is not the current state

*Published December 17, 2026 · Labels: OSINT, Method*

A registry match feels like a fact: the name resolved, the identifier came back, the entity exists. What the row actually says is that this entity existed and filed something at some point. The distance between those two statements is measurable from the same public source, and it has a long tail.

## The artifact

`labs/records-unit/freshness.py` samples registrants from the SEC's ticker file, fetches each one's submissions index from `data.sec.gov`, and records the age of its most recent filing. No key, no account; SEC asks for a descriptive User-Agent and about ten requests a second, and the script sleeps between calls.

    python3 freshness.py --sample 120 --seed 7

## The measurement

120 registrants, 120 fetched, 0 errors, as of 2026-12-17:

| | |
|---|---|
| median age of most recent filing | 9 days |
| filed within 30 days | 91 of 120 (75.8%) |
| no filing in over 365 days | 7 of 120 (5.8%) |
| no filing in over 730 days | 0 |
| oldest in the sample | Everything Blockchain, Inc., last filed 2025-05-05, 591 days |

Two numbers that pull in opposite directions, and both are needed. The median says the file is fresh: most rows describe an entity that filed something in the last fortnight. The tail says the file is not uniform: one row in seventeen describes an entity that has not filed in a year, and one in the sample had been silent for 591 days while still carrying a ticker.

A lookup that returns a row and stops has no way to tell you which of those two it landed on. The date on the row does.

## The rule

Before you use a registry row as the current state of anything, read the date it carries and decide what the date entitles you to say:

1. **Fetch the filing index, not just the match.** The company file gives you a name and an identifier; the submissions index gives you the dates. One request per entity.
2. **Measure the age against the claim you want to make.** If the claim is "this entity is active", a filing date is evidence. If the claim is "this entity still has this address" or "still has these officers", a filing date is not, because those fields were true when the filing was made.
3. **Report the distribution, not one row.** Median plus the tail. A single sample tells you nothing about whether the registry is fresh; a median of nine days and 5.8% older than a year tells you both what is typical and what to watch for.
4. **Name the sampling frame.** This sample is registrants that carry a ticker, because that is the file I started from. Unlisted registrants are not in it and may be staler, so the 5.8% is a floor for this frame and not a statement about the whole registry.

The decision point is step 2. The same row supports a freshness claim and not an attribute claim, and the difference between them is what the date covers.

## What this does not prove

It does not say the 5.8% are defunct, shell, or wrong: a registrant can be dormant, delisted, or simply under no obligation to file, and this measurement cannot tell those apart. It does not say the 91 rows filed within 30 days are accurate, only recent. And the sample is 120 of 7,941 registrants, so the tail is an estimate with a sampling error I have not computed here; the honest reading is "single digits percent, in this frame, on this date", not a precise rate.
