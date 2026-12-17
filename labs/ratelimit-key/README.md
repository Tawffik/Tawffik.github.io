# ratelimit-key

A limiter with a cap of 20 per key per window, run twice: once keyed on a header
the client chooses, once keyed on the socket address. 200 requests, with and
without rotation.

    python3 rl_probe.py

## The recorded run

    cap 20 per key per fixed test window, 200 requests sent
    limiter key                  rotation   allowed      distinct keys
    header                       none       20           1
    header                       every 10   200          20
    socket                       none       20           1
    socket                       every 10   20           1

The cap holds for one key and disappears under rotation when the key comes from
a header: 200 of 200 requests allowed against an intended 20. Keyed on the
socket address the same rotation changes nothing, which is the control: the
limiter arithmetic is identical in both rows, and only the key differs.

This is a model of the decision, not of a deployment: a real limiter behind a
proxy may legitimately need to trust a forwarding header, and the question the
table asks is whether that header is stripped and re-set at the edge or passed
through as the client sent it.
