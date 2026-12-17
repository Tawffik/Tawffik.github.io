# The idempotency key was not scoped to the caller

*Published December 17, 2026 · Labels: Method, Web*

Idempotency exists so a retried request does not charge twice. The store that makes it work is a cache, and a cache keyed on something the client chooses is a cache one client can read with another client's key. The failure is quiet in both directions: one caller receives a stranger's response, and the other caller's request silently never happens.

## The artifact

`labs/idempotency-scope/idem_probe.py` holds a store keyed on the `Idempotency-Key` header alone, and a transfer endpoint that returns the stored response when the key is present.

    python3 idem_probe.py

## The measurement

| caller | key | amount | response | note |
|---|---|---|---|---|
| alice | `k-1` | 100 | `transfer 100 for alice` | stored |
| alice | `k-1` | 100 | `transfer 100 for alice` | replayed stored response |
| bob | `k-1` | 900 | **`transfer 100 for alice`** | replayed stored response |
| bob | `k-2` | 900 | `transfer 900 for bob` | stored |

Row three is the failure, and it has two halves. Bob receives alice's response body, which is a disclosure of the amount and the account behind it. And bob's transfer of 900 never happens, while the API answers 200 with a body that looks like success, which is the half that reaches production as a support ticket rather than an incident.

Row four is the control: a fresh key produces the caller's own response, so the store works as designed for the case it was designed for.

## The rule

Scope the key to the caller and to the request:

1. **Key on `(caller, idempotency-key)`.** The header is chosen by the client, so on its own it is a name in a namespace every client shares.
2. **Store the request fingerprint with the response.** Same key and a different body is a client error, not a replay; returning the stored response to a different body is how row three passes silently.
3. **Reject a key that is already in flight rather than replaying it.** A concurrent duplicate is a different situation from a retry, and treating them the same is how one caller's success becomes another's.
4. **Read the response body in the test, not the status.** All four rows return 200. The only observable that separates them is whose name is in the body.

The decision point is step 2. Without the fingerprint, the store cannot tell a retry from a collision, and the replay path becomes the disclosure path.

## What this does not prove

It does not say every store gets this wrong; the well-known implementations scope keys per account and reject a mismatched body, which is exactly steps one and two. It does not measure retention, eviction or the window in which a key is still replayable, all of which decide how long the exposure lasts. And it says nothing about the authorization layer, which should have refused bob's request before the idempotency store was consulted at all.
