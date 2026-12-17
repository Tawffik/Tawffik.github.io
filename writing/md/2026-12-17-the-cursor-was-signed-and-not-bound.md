# The cursor was signed and not bound

*Published December 17, 2026 · Labels: Method, Web*

A signed pagination cursor is usually introduced to stop clients from editing the offset, and it does that job. It does not stop them from taking a cursor issued for one query and presenting it to another, and that is a different question with the same answer in every row of the verifier's log.

## The artifact

`labs/cursor-binding/cursor_probe.py` issues a cursor that carries the query it was issued for, the offset and an expiry, signed with an HMAC over all three. The check verifies the signature and the expiry; a second mode also compares the carried query with the query being requested.

    python3 cursor_probe.py

## The measurement

With the cursor unbound, five requests:

| request | code | cursor check | rows |
|---|---|---|---|
| public page 3 with its own cursor | 200 | accepted (issued for public) | `pub-3,pub-4` |
| private page 3 reusing the public cursor | **200** | accepted (issued for public) | **`PRIVATE-3,PRIVATE-4`** |
| private page 3, no cursor | 200 | no cursor | `PRIVATE-1,PRIVATE-2` |
| tampered cursor | 400 | bad signature | - |
| expired cursor | 400 | expired | - |

With the cursor bound to its query, one row changes: the reused cursor becomes `400 cursor was issued for public`, and every other row is identical.

The signature is real in every row. A tampered cursor and an expired cursor are refused in both modes, so the check is doing the two things it was built for. The gap is a comparison it never makes: the cursor knows which query it came from, says so in its own payload, and nothing compares that value to the request in front of it.

The third row is the control for the leak: asking for the private query without any cursor returns private rows too, because in this harness the authorization for that query happens elsewhere. That is deliberate, and it is the reason the piece is about the cursor rather than about the query: a signed cursor is not an access control, it is a statement about a previous request.

## The rule

Bind the cursor to the request that will use it:

1. **Put the request parameters in the cursor's payload and sign over them.** The cursor already carries them in most implementations; the defect is not the payload, it is the missing comparison.
2. **Compare the carried parameters to the incoming request on every use.** Not only the offset. A cursor is a continuation of one specific query.
3. **Treat a mismatch as a client error, not as a fresh page.** A 400 with the reason is the cheapest outcome; silently clamping the offset hides the same defect until someone finds a parameter that matters more.
4. **Keep the tampered and expired rows.** They are what proves the signature is doing something, and without them the reused-cursor row looks like a signature failure rather than a binding failure.

The decision point is step 2, and it costs one line: the payload is already signed, so the comparison is between two values that are both in hand.

## What this does not prove

It does not say signed cursors are the wrong design, and it does not say this harness models your authorization layer: in this table the private query is readable with no cursor at all, so the cursor is not what protects it. It says a cursor that is signed and unbound is a statement about a past request being treated as permission for a present one, and that the fix is a comparison rather than a signature.
