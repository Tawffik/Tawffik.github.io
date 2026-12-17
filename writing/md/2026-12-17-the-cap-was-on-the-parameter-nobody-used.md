# The cap was on the parameter nobody used

*Published December 17, 2026 · Labels: Method, Web*

Input validation is usually written against the field the reviewer can see in the documentation. The handler then reads a different field. Between the two there is a request that passes validation and returns a thousand rows, and both components are behaving exactly as written.

## The artifact

`labs/validated-not-applied/limit_probe.py` holds a handler with a `limit` parameter capped at 100 and rejected above it, and a `per_page` parameter that is applied and never validated. Five requests, one row each.

    python3 limit_probe.py

## The measurement

| parameters | validation | rows returned |
|---|---|---|
| `{"limit": "10"}` | accepted | 10 |
| `{"limit": "10", "per_page": "1000"}` | **accepted** | **1000** |
| `{"per_page": "1000"}` | accepted | 1000 |
| `{"limit": "5000"}` | rejected: limit over cap | 0 |
| `{"limit": "5000", "per_page": "1000"}` | rejected: limit over cap | 0 |

Row two is the piece. The request is accepted because `limit` is ten, and it returns a thousand rows because `per_page` is a thousand. The cap is enforced on the parameter a reviewer reads and bypassed by the parameter the code reads.

Rows four and five are the control: the validation does fire when `limit` is over the cap, so the check exists and works on the field it knows about. Nothing in this harness is broken; the two components simply disagree about which name the page size has.

## The rule

Validate the name the code uses, and prove it by reading the output:

1. **Trace the parameter from the request to the query.** Not "the handler validates `limit`" but "the handler validates `limit` and passes `per_page`". The name in the validation line and the name in the query are the two facts to compare.
2. **Send both names at once.** A request with the validated name small and the applied name large is the only input that separates a check from a decoration, and it is one line of JSON.
3. **Read the row count, not the status.** Both rows return 200; the difference is a thousand rows against ten.
4. **Fail closed on unknown parameters.** A handler that rejects names it does not recognise turns this class of bug into a 400 instead of a slow data leak, and it costs one allowlist.

The decision point is step 1, and it is a reading exercise rather than a testing one: the two names are usually within twenty lines of each other in the same file.

## What this does not prove

It does not say the framework lets you do this; many bind only declared parameters, which removes the gap by construction. It does not measure the cost of the thousand rows, the database time behind it or the cache effects, which are the reasons the cap existed. And it says nothing about the same defect one layer up, where a gateway enforces a cap on a path the service no longer serves.
