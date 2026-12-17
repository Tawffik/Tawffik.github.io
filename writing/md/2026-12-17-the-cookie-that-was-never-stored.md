# The cookie that was never stored looks exactly like the cookie that was never sent

*Published December 17, 2026 · Labels: Method, Web*

A cookie test usually asks one question: is the cookie sent where it should not be. That question has a false pass built into it, because a cookie the browser refused to store is also a cookie it never sends. The two states are indistinguishable from the request log and completely different from the login page.

## The artifact

`labs/cookie-attrs/cookie_probe.py` takes seven `Set-Cookie` variants and answers four questions for each: is it stored, is it sent on a cross-site request, is it sent to a sibling host, and is it sent on `/admin`. The verdicts are computed from the cookie rules rather than guessed.

    python3 cookie_probe.py

## The measurement

| variant | stored | cross-site | sibling host | sent to `/admin` |
|---|---|---|---|---|
| no attribute | yes | no | no | yes |
| `SameSite=None`, no `Secure` | **DROPPED** | - | - | - |
| `SameSite=None; Secure` | yes | **YES** | no | yes |
| `SameSite=Lax` | yes | no | no | yes |
| `SameSite=Strict` | yes | no | no | yes |
| `Domain=.example.test` | yes | no | **YES** | yes |
| `Path=/admin` | yes | no | no | yes |

Two cells carry the piece.

The second row is dropped at storage time. `SameSite=None` without `Secure` is refused by current browsers, so the cookie never exists. A test that asks "is the session cookie sent on a cross-site request" answers no, and the answer is true and useless: there is no cookie to send. The application is broken for every user and the security test is green.

The first row is the quieter one. No `SameSite` attribute means Lax by default in current browsers, not None. The cookie is withheld from cross-site subrequests and POSTs, which looks like a deliberate decision and is a default. When a browser changes the default, or a framework starts emitting `SameSite=None` to fix a login flow, that row moves and nothing in the test suite notices.

The rest of the table is what the attributes say: only `SameSite=None; Secure` travels cross-site, `Domain` widens the cookie to every subdomain, and `Path=/admin` scopes it without protecting it, because path scoping is not access control.

## The rule

Ask two questions, in this order:

1. **Was it stored?** Read the browser's cookie store, or the `Set-Cookie` response and the rules, before you ask where it goes. A dropped cookie passes every "is it sent" test.
2. **Then ask where it is sent.** Cross-site, sibling host, path. Record the answer per attribute, not per application.
3. **Treat a default as a default.** If the cookie is Lax because nothing said otherwise, write that down. The row that changes when a framework upgrade lands is the row nobody recorded as a decision.
4. **Check the pair for the same cookie.** A session cookie that is `None; Secure` in the browser and dropped on one route produces a table where one row looks strict and the other looks broken, and both are the same configuration applied unevenly.

The decision point is step 1. Storage and transmission are different failures with the same symptom, and only one of them is visible from a request log.

## What this does not prove

It does not run a browser: the verdicts follow the documented rules, which is what a review needs and what a harness can compute. It does not cover `__Host-` and `__Secure-` prefixes, partitioning, or the expiry and eviction behaviour that decides whether a cookie is present when the test runs. And it says nothing about what the application does with a cookie once it arrives.
