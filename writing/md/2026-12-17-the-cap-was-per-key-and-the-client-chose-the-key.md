# The cap was per key, and the client chose the key

*Published December 17, 2026 · Labels: Method, Web*

A rate limit is arithmetic on a key. The cap is the part people discuss and the key is the part that decides whether the cap exists at all: if the key comes from something the client writes, then the client is choosing how many buckets to open, and the limiter is counting correctly the whole time.

## The artifact

`labs/ratelimit-key/rl_probe.py` runs one limiter twice, cap 20 per key per window, 200 requests. In the first run the key is a request header the client sets; in the second it is the socket address. Each run is done without rotation and with the client changing its identity every ten requests.

    python3 rl_probe.py

## The measurement

| limiter key | rotation | allowed | distinct keys |
|---|---|---|---|
| header | none | 20 | 1 |
| header | every 10 | **200** | 20 |
| socket address | none | 20 | 1 |
| socket address | every 10 | 20 | 1 |

Two hundred of two hundred requests allowed against an intended cap of twenty, with no error, no alert and a limiter that is working exactly as written. Every counter it keeps is correct; there are simply twenty of them, because the client presented twenty identities.

The socket rows are the control. The limiter arithmetic is identical in all four rows and only the key changes, so the ten-fold overshoot is produced by the choice of key rather than by the counting.

## The rule

Decide the key by asking who can write it:

1. **Write down the key, not just the cap.** "20 per minute" is half a rule. The other half is the field it is counted against, and that field is the whole security property.
2. **Mark the key as client-writable or not.** A socket address, a TLS session, an authenticated account id: not writable by the client. A header, a cookie value, a query parameter, a body field: writable, unless something at the edge rewrites it.
3. **Test with rotation.** One client, one key, 200 requests tells you the cap works. The same client rotating the key tells you whether it is enforced. The second test is the one that produces the number.
4. **If you must trust a forwarding header, make the edge strip and set it.** Then the key is client-writable in principle and not writable in practice, and the test is to send the header yourself and confirm the edge overwrote it.

The decision point is step 2, and it is usually settled by an architecture diagram rather than by the limiter's code, which is why it gets skipped: the limiter looks correct in isolation, and the header looks trustworthy in the configuration file.

## What this does not prove

It does not say a limiter should key on the socket address; behind a proxy that address is the proxy's, and every client would share one bucket. It says the key must be chosen deliberately and tested under rotation, and that a header is only a good key if something you control sets it. It also models a fixed window, so it says nothing about the burst behaviour of a sliding window or a token bucket under the same rotation.
