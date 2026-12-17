# The signature was correct and the wrong file was served

*Published December 17, 2026 · Labels: Method, Web*

A signed URL is a promise about a resource, and the promise is only as narrow as the fields the signature covers. Sign the path and check the path, then serve whatever the request names: every row in the verifier's log is correct and one of them hands out a file the signature never mentioned.

## The artifact

`labs/signed-url/sign_probe.py` signs `path|expiry` with an HMAC, verifies the signature against the requested path and the current time, and then serves the object named by a `file` parameter.

    python3 sign_probe.py

## The measurement

| request | code | verifier said | body served |
|---|---|---|---|
| honest request | 200 | signature valid for `/download/report.pdf` | `public report` |
| same signature, `file` parameter | 200 | signature valid for `/download/report.pdf` | **`confidential canary`** |
| tampered path | 403 | bad signature | - |
| expired | 403 | expired | - |

One of four requests served the confidential object, and the verifier was right about it. The signature was issued for `/download/report.pdf`, the check confirmed exactly that, and the handler then resolved the name from a query parameter the signature never covered.

Rows three and four are the control: the verifier does reject a tampered path and an expired signature, so the check works on the two properties it was built for. That is the shape of this whole family of defects: a check that is correct about its own fields, wired to a handler that reads a different one.

## The rule

Sign what the handler reads:

1. **List the inputs the handler uses to choose the object.** Path, query parameters, headers, cookies, body fields. Then list what the signature covers. The difference is the attack surface, and it is usually one parameter.
2. **Sign the tuple, not the string.** `(resource, caller, expiry, method)` rather than the path alone. A signature over a tuple cannot be replayed against a different member of it.
3. **Bind the check to the resolution, not to the request.** The verifier should return the resource identifier it validated, and the handler should use that identifier rather than re-deriving one from the request.
4. **Keep a tampered and an expired row.** They are the control that the verifier can fail, and without them an accepted leak is indistinguishable from a working test.

The decision point is step 3, and it is the cheapest of the four: a verifier that returns the thing it verified makes the second lookup impossible, and every other step is defence around that one change.

## What this does not prove

It does not say signed URLs are unsafe; they are how most object storage hands out temporary access, and the mechanism works when the signature covers the resource the handler serves. It does not test replay against a different method, a different caller, or a second hostname that shares the key. And it says nothing about what the object itself contains, which is the part that decides how much row two cost.
