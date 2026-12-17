# Seven ways past a deny rule that only looks at the string

*Published December 17, 2026 · Labels: Method, Web*

A deny rule tests a string. A router tests a resource. If the two normalise differently, the rule is deciding about something other than what the router serves, and the gap is a set of request paths rather than a single bug. I enumerated fifteen forms of one protected path against a prefix deny and a lenient router: the deny caught eight, and seven reached the protected handler.

## The artifact

`labs/path-allowlist/path_probe.py` has a gate that denies any raw path starting with `/admin`, and a router that lowercases, strips trailing slashes, collapses duplicate slashes and decodes percent escapes before routing.

    python3 path_probe.py

## The measurement

| request path | gate | router | verdict |
|---|---|---|---|
| `/admin` | DENY | admin-handler | blocked |
| `/ADMIN` | DENY | admin-handler | blocked |
| `/Admin` | DENY | admin-handler | blocked |
| `/admin/` | DENY | admin-handler | blocked |
| `/admin//` | DENY | admin-handler | blocked |
| `//admin` | ALLOW | admin-handler | **BYPASS** |
| `/%61dmin` | ALLOW | admin-handler | **BYPASS** |
| `/a%64min` | ALLOW | admin-handler | **BYPASS** |
| `/admin%2f` | DENY | admin-handler | blocked |
| `/./admin` | ALLOW | admin-handler | **BYPASS** |
| `/public/../admin` | ALLOW | admin-handler | **BYPASS** |
| `/admin;.css` | DENY | public-handler | blocked |
| `/admin%00.css` | DENY | public-handler | blocked |
| `/public/%2e%2e/admin` | ALLOW | admin-handler | **BYPASS** |
| `/%2e/admin` | ALLOW | admin-handler | **BYPASS** |

Fifteen variants, seven bypasses, 47%. The router served the protected handler for thirteen of the fifteen, so the protected resource was reachable by most of the table; what separated the rows was only whether the deny rule recognised the string.

The five obvious forms are the control. The deny rule works for the strings it was written against, which is why a single test of `/admin` passes and tells you nothing. The two rows at the bottom are the other kind of trap: the gate denies them and the router does not serve the handler, so they look like successes, and they are successes for the wrong reason.

## The rule

Test the pair, not the rule:

1. **Enumerate variants of one protected path.** Case, trailing slash, duplicate slash, percent-encoded characters, dot segments, path parameters, encoded dot segments, and the combinations. Fifteen took a minute to write.
2. **Record what the router served, not only whether the gate said no.** A row where the gate denies and the router never serves is a pass for the wrong reason, and it hides the next bypass when the router changes.
3. **Make one component normalise, and make the other use its output.** Either the deny rule runs on the normalised path the router will use, or the router refuses anything it had to normalise. Two normalisers means two opinions about what a path is.
4. **Report the bypass count over the table.** "The rule blocks /admin" and "7 of 15 variants bypass the rule" describe the same configuration, and only one of them is a measurement.

The decision point is step 3, and it is an architecture decision rather than a code fix: you can normalise once and route on the result, or you can refuse non-canonical input outright. What you cannot do is let two components each normalise and hope they agree.

## What this does not prove

The router here is mine, and its normalisation is written in the file, so these seven are the bypasses of that particular pair. A real stack normalises differently, and a framework that rejects non-canonical paths may have none of them. The method is the table: the same fifteen rows against your own pair, with the router's answer recorded beside the gate's.
