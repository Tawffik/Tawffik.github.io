# The safe CORS config broke its own site, and the loose one looked fine

*Published December 17, 2026 · Labels: Method, Web*

CORS is a browser rule, not a server rule, so the only meaningful question about a configuration is what a browser will do with the headers it produces. Ask it per cell, configuration by origin, and the answer is not the one the configuration names suggest: the restrictive one refused its own site, and the reflective one handed a foreign origin a credentialed response with no error anywhere.

## The artifact

`labs/cors-probe/cors_probe.py` runs one loopback server in three configurations and asks it for a credentialed response from two origins, its own site and a foreign one. The verdict is computed from the Fetch rules: a browser exposes a credentialed response only when `Access-Control-Allow-Origin` is the exact request origin, never `*`, and `Access-Control-Allow-Credentials` is true.

    python3 cors_probe.py

## The measurement

| config | origin | browser | why |
|---|---|---|---|
| reflect-credentials | same-site | EXPOSES | exact origin, credentials allowed |
| reflect-credentials | foreign | **EXPOSES** | exact origin, credentials allowed |
| allowlist | same-site | blocks | credentials not allowed |
| allowlist | foreign | blocks | no allow-origin |
| wildcard-credentials | same-site | blocks | wildcard with credentials is rejected |
| wildcard-credentials | foreign | blocks | wildcard with credentials is rejected |

Six cells, one of them a real exposure: the reflective configuration echoes whatever origin asked, so a foreign site gets its own origin back in `Access-Control-Allow-Origin` and, with credentials allowed, the browser lets its script read the response.

The cell that matters as much and gets less attention is row three. The allowlist is the configuration a reviewer would call safe, and it refuses the site's own origin, because it never sends `Access-Control-Allow-Credentials`. Every legitimate cross-origin call from the app is blocked. A test that only checks the foreign origin passes it, and the feature is broken in production.

Row five and six are the third failure mode: the browser rejects `*` combined with credentials, so this configuration produces neither a leak nor a working feature. It fails in the browser console, which is the one place nobody looks until a user reports something.

## The rule

Report CORS per cell, never per configuration:

1. **Two origins minimum: the one you intend to serve, and one you do not.** A configuration that only blocks the foreign origin may be blocking everything.
2. **Send a credentialed request in the test.** The whole difference between an exposure and a broken feature is `Access-Control-Allow-Credentials`, and a test without credentials cannot see it.
3. **Compute the verdict from the browser's rules, not the server's headers.** Echoing an origin looks correct in the response; the browser's rule is that the echoed value must equal the requesting origin, and the credential rule adds a second condition.
4. **Report the four outcomes separately.** Exposes to a foreign origin, exposes to the intended origin only, blocks everything, and rejected by the browser as invalid. A configuration that blocks everything is not safe, it is broken, and lumping it with the safe case hides a production failure behind a security pass.

The decision point is step 4. Three of these four outcomes are failures of different kinds, and a single "CORS check passed" collapses them into one.

## What this does not prove

It does not test a real browser: the verdict is computed from the documented rules, which is what a test harness can do and what a reviewer needs, but a browser with an extension, a proxy or a cached preflight may behave differently. It also says nothing about the same-origin policy's other edges, such as cookies without `SameSite`, which is a separate measurement.
