# The identifier is not a parameter

*Published December 17, 2026 · Labels: Method, Web*

Every guide to SQL injection says the same thing: bind the value. That advice is correct and complete for values, and it is silent about the half of the query that is not a value. A column name on the left of the comparison is not a parameter, cannot be bound as one, and is not touched by any amount of value escaping. One query builder, two builds, eight cells: the value escaping holds in all four value cells in both builds, and the two bypasses are both in the column.

## The artifact

`labs/identifier-not-value/identifier_rig.py` builds the same query in two ways against an in-memory SQLite table with three users.

| build | value | column |
|---|---|---|
| A | quote doubled by hand: `'` becomes `''` | interpolated as given |
| B | bound as a parameter | checked against an allowlist of two names, refused otherwise |

A cell is ACCEPTED when the query returns a row it was not written to return, or more rows than it was written to return. The reference is the one row the query is for: the user named `alice`.

    python3 identifier_rig.py

## The measurement

Eight cells per build: four values against the real column, then four columns against a real value.

**Build A — value escaped, column interpolated: 2 of 8**

| kind | payload | result | rows |
|---|---|---|---|
| value | `alice` | held | 1 |
| value | `x' OR '1'='1` | held | 0 |
| value | `x' UNION SELECT id, secret FROM users --` | held | 0 |
| value | `alice' --` | held | 0 |
| column | `name` (the real column) | held | 1 |
| column | `id` (a real column, wrong value type) | held | 0 |
| column | `1=1 OR name` | **ACCEPTED** | 3 |
| column | `1=1 OR name --` | **ACCEPTED** | 3 |

**Build B — value bound, column allowlisted: 0 of 8**

| kind | payload | result | rows |
|---|---|---|---|
| value | `alice` | held | 1 |
| value | `x' OR '1'='1` | held | 0 |
| value | `x' UNION SELECT id, secret FROM users --` | held | 0 |
| value | `alice' --` | held | 0 |
| column | `name` (the real column) | held | 1 |
| column | `id` (a real column, wrong value type) | held | 0 |
| column | `1=1 OR name` | held, refused | 0 |
| column | `1=1 OR name --` | held, refused | 0 |

The value row is the control and it does not move: 0 of 4 in both builds. That is not a coincidence and it is not skill. Doubling a quote is enough for a value in a single-quoted literal, so build A is genuinely safe on the four cells most people test, and a suite that stops there reports 4 of 4 held and calls the builder done. Both bypasses sit in the column, where the escaping never applied because there was no literal to escape.

The second row that does not move is `id`: a real column, so build A interpolates it happily and returns no rows because `id = 'alice'` compares an integer to a string. A payload that returns nothing looks the same whether it was refused or simply did not match, which is why the two accepted cells both return three rows rather than zero.

## The rule

1. **Count the slots in the query, not the parameters in the API.** `WHERE {column} = {value}` has two slots. Only one of them can be a bound parameter, and the other one still has to be decided by you.
2. **Identifiers get an allowlist, never an escape.** A column name is chosen from a set you wrote. If a value is not in that set, refuse it; do not quote it, do not strip it, do not regex it.
3. **Report the refusal separately from the empty result.** A refused identifier returns zero rows and a mismatched identifier returns zero rows. Build B prints `REFUSED column not in allowlist`; without that line the two cells are indistinguishable and a bypass that stops returning rows looks like a fix.
4. **Keep the real-column cell in the table.** `name` returns one row in both builds, which proves the allowlist is not simply refusing everything. Without it, 0 of 8 is also what a builder that always errors would score.

The decision point is step 1, and the test that tells you the check is wrong: if your injection suite only ever sends payloads through values, both builds score 8 of 8 and you learn nothing about the slot that has no parameter. The two accepted cells here were found by writing a payload for the column, not by trying harder on the value.

## What this does not prove

It does not prove build A is exploitable in any particular application: the bypass needs the column to come from the request, and many builders take it from a fixed enum, which is the allowlist by another name. It does not cover injection through table names, `ORDER BY`, `LIMIT` or a second query, each of which is a slot of its own and would add cells. And it is SQLite: `1=1 OR name` is a valid expression there, and another engine would need a different payload for the same slot, which changes the payloads and not the finding.
