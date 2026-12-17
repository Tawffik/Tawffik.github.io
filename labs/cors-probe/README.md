# cors-probe

Three CORS configurations, two origins, one credentialed request, on loopback.
The verdict is computed from the Fetch rules rather than guessed: a browser
exposes a credentialed response only when `Access-Control-Allow-Origin` is the
exact request origin (never `*`) and `Access-Control-Allow-Credentials` is true.

    python3 cors_probe.py

## The recorded run

    config                 origin             browser        why
    reflect-credentials    same-site          EXPOSES        exact origin, credentials allowed
    reflect-credentials    foreign            EXPOSES        exact origin, credentials allowed
    allowlist              same-site          blocks         credentials not allowed
    allowlist              foreign            blocks         no allow-origin
    wildcard-credentials   same-site          blocks         wildcard with credentials is rejected
    wildcard-credentials   foreign            blocks         wildcard with credentials is rejected

Three configurations, six cells, one that hands a foreign origin a credentialed
response. The allowlist refuses its own site as well as the foreign one,
because it never sends `Access-Control-Allow-Credentials`; the wildcard
combination is refused by the browser itself, so it fails as a broken feature
rather than a leak.
