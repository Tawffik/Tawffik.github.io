# The cache did not know about the parameter

*Published December 17, 2026 · Labels: Method, Web*

A cache key is a claim about what makes two requests the same. When the key is the path and the handler varies on a query parameter, the cache is answering a question the handler would have answered differently, and it does so with complete confidence: a hit, a 200, and a page in the wrong language.

## The artifact

`labs/cache-key-param/cachekey_probe.py` runs the same handler behind a cache keyed two ways, on the path alone and on path plus query.

    python3 cachekey_probe.py

## The measurement

| cache key | request | cache | body |
|---|---|---|---|
| path only | `lang=en` | miss | `welcome` |
| path only | `lang=fr` | **HIT** | `welcome` |
| path only | `lang=en` | HIT | `welcome` |
| path + query | `lang=en` | miss | `welcome` |
| path + query | `lang=fr` | miss | `bienvenue` |
| path + query | `lang=en` | HIT | `welcome` |

With the path as the key, the French request is served from the English response: the cache did exactly what it was built to do, the handler never ran, and the user got a page in a language they did not ask for.

The last three rows are the control. With the query in the key, the French request misses and is served correctly, and the third request is still a hit, which is what proves the cache is doing its job rather than being switched off.

## The rule

Derive the key from what the handler reads:

1. **List every input the handler uses to build the response.** Path, query parameters, headers, cookies, the authenticated user. Then look at the key. The difference is the set of requests the cache will confuse.
2. **Add the variation to the key, not to the handler's hopes.** If the response varies on `lang`, the key contains `lang`. There is no version of this where the cache infers it later.
3. **Send a second variant in the test.** One request proves the cache stores; two requests that differ only in the varying input prove the key is right. The second request is the whole test.
4. **Keep a legitimate hit.** Without it, a cache that never hits passes the same test, which is the wrong lesson and a production incident of a different kind.

The decision point is step 1. A cache key is usually written once, in a configuration file, and the handler grows parameters for years afterwards; the list on the left of that comparison is the part that changes.

## What this does not prove

It does not say path-keyed caches are wrong; for a path that genuinely serves one representation, the key is correct and the second row would not exist. It does not cover the header-based variation that `Vary` exists for, which is the same defect with a different field, and it says nothing about what happens when the response is private to a user, which is the next question and a worse answer.
