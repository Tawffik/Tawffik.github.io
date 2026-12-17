# cache-key-param

A cache keyed on the path only, and a handler that varies its output on a query
parameter the key does not include.

    python3 cachekey_probe.py

## The recorded run

    cache key    request            cache    body
    path only    lang=en            miss     welcome
    path only    lang=fr            HIT      welcome
    path only    lang=en            HIT      welcome

    path + query lang=en            miss     welcome
    path + query lang=fr            miss     bienvenue
    path + query lang=en            HIT      welcome

With the path as the key, the French request is a hit on the English response:
the cache did its job, the handler never ran, and the second user is served a
page in a language they did not ask for. With the query in the key, every row is
correct and the third request is still a legitimate hit, which is the control
that the cache is not simply disabled.
