# Two two-hundreds and one wrong body

*Published December 17, 2026 · Labels: Method, Web*

A cache is a copy that answers on someone else's behalf, and the only way to know what it does with your pages is to put one in the way. The failure I measured is quiet: two requests, two 200 responses, no error in any log, and the second user holding the first user's page.

## The artifact

`labs/shared-cache/cache_probe.py` runs a loopback origin that serves a per-user document at `/me`, chosen by a request header, and a small shared cache in front of it keyed by path only. Two users, three header configurations, one line different between runs.

    python3 cache_probe.py

The cache honours `no-store` and `private` and ignores `Vary`. That is a simplification and it is stated in the file, because a real cache is careful about exactly that field.

## The measurement

| origin header | leak | second user got |
|---|---|---|
| `Cache-Control: public, max-age=60` | YES | `profile of alice: alice-note-canary` |
| `Cache-Control: private, max-age=60` | no | `profile of bob: bob-note-canary` |
| `Cache-Control: no-store` | no | `profile of bob: bob-note-canary` |

The first row is the whole piece. Both requests return 200, both bodies are well-formed, the second user's browser has no error, and the body belongs to someone else. Nothing in a status code, a content length or a log line distinguishes that from a correct response; the only observable that differs is whose canary came back.

The second and third rows are the control. Same cache, same path, same users: the leak disappears when the header changes, which means the probe is measuring the header's effect and not a defect in the harness.

## The rule

Test the cache, not the intention:

1. **Put a cache you control in front of your own origin.** Not a vendor, not a shared instance, not a production URL. A hundred lines of Python on loopback is enough to answer the question.
2. **Use a canary per user.** The response body must contain a string that identifies whose data it is. "Status 200 and non-empty" cannot distinguish a correct response from a leak, and that is precisely the failure mode.
3. **Change one header at a time and re-run.** `public`, then `private`, then `no-store`. If the leak follows the header, you have the mechanism; if it does not, your cache is doing something else and you have not found it yet.
4. **Read `Vary` before you believe the second row.** This probe ignores it, which is why it can be small. A cache that honours `Vary` on the header that selects the user will not leak on the first row, and a cache that honours it on nothing else will. The field is the difference between a cache that is safe by configuration and one that is safe by luck.

The decision point is step 4. `private` and `no-store` are not synonyms: `private` says a browser may keep a copy, `no-store` says nobody may, and which one you need depends on whether the response is per-user or merely uncacheable.

## What this does not prove

It does not say any real cache behaves this way. It says a cache that keys by path and ignores `Vary` will serve the first user's body to the second when the origin marks a per-user page `public`, and that the failure is invisible in every response code. It also does not test the harder half, where the origin marks the page correctly and a proxy or a rewrite changes the key; that needs a real path through a real component, and it is a different experiment.
