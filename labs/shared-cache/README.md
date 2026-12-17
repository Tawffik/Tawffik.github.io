# shared-cache

One loopback origin serving a per-user document at `/me`, one shared cache in
front of it, two users. The only thing that changes between runs is the origin's
`Cache-Control` header.

    python3 cache_probe.py

The cache is deliberately simple: keyed by path, honours `no-store` and
`private`, ignores `Vary`. That simplification is stated rather than hidden,
because a real cache is careful about exactly that and this probe is not.

## The recorded run

    mode     leak   bob got
    public   YES    profile of alice: alice-note-canary
    private  no     profile of bob: bob-note-canary
    nostore  no     profile of bob: bob-note-canary

Same cache, same request path, same two users. With `public`, the second user
is served the first user's body and there is no error anywhere: two 200s, both
looking correct. With `private` or `no-store` the cache stores nothing and bob
gets his own body.

The control is the middle and last rows: the leak is produced by the header and
nothing else, so the probe is measuring the header's effect rather than a bug in
the cache harness.
