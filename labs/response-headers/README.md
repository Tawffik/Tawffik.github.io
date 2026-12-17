# response-headers

A proxy that strips an internal header on the way in and, depending on its mode,
does or does not strip internal headers on the way out.

    python3 header_echo.py

## The recorded run

    pass-through client sees 3 of 3 internal headers: X-Cache-Key, X-Debug-Sql, X-Internal-User
    strip        client sees 0 of 3 internal headers: -

Inbound stripping is identical in both modes: the client sends
`X-Internal-User: attacker` and the origin receives `gateway`, so the direction
that gets reviewed is reviewed. The direction that leaks is the one nobody
listed, and it carries a SQL string, an internal cache key and an internal user
identifier to the client.
