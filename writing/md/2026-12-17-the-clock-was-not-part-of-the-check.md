# The clock was not part of the check

*Published December 17, 2026 · Labels: Method, Web*

A token verifier that rejects a tampered token looks like a working verifier, and the test that proves it is the test that hides the rest. Signature checking is the part everyone implements and tests; the clock is the part that decides whether a correctly signed token is still allowed to be used.

## The artifact

`labs/expiry-clock/expiry_probe.py` holds two verifiers over the same four tokens. The first checks the signature and the issuer. The second also compares the `exp` claim against the current time. The tokens are HMAC-signed payloads rather than JWTs, which keeps the harness dependency-free without changing the question.

    python3 expiry_probe.py

## The measurement

| token | signature only | signature and clock |
|---|---|---|
| valid, not expired | ACCEPT | ACCEPT |
| valid signature, expired an hour ago | **ACCEPT** | reject |
| valid signature, expired a year ago | **ACCEPT** | reject |
| tampered payload | reject | reject |

Two of four tokens are accepted by the verifier that does not read the clock. Both are correctly signed, which is why nothing looks wrong: the signature check is doing its job in every row, and the rows that differ are the ones where the signature was never the question.

The tampered row is the control, and it is also the reason this defect survives review. A test suite with a tampered token in it passes, and the passing test is evidence that the verifier works, for the property it was tested on.

## The rule

Test the claims, not the signature:

1. **List every claim the token carries and the check that enforces it.** `exp`, `nbf`, `iat`, `aud`, `iss`, `sub`. A claim with no check is a field the issuer wrote and nobody reads.
2. **Build one token per claim that violates it and keep the signature valid.** An expired token that is correctly signed is the only input that can separate a signature check from an authorization check, and it takes one line to mint.
3. **Keep the tampered token as the control.** It proves the harness can reject, so a row where the expired token is accepted is a finding rather than a broken test.
4. **Test the boundary, not just the past.** A token expiring in one second and a token that expired one second ago are the two rows that catch an off-by-one in the comparison, and neither is in the table above.

The decision point is step 2. Every test written from the attacker's side starts with a forged signature; every real expiry failure involves a signature that verifies perfectly.

## What this does not prove

It does not say JWT libraries get this wrong by default; most validate `exp` when asked and some require you to opt out explicitly. It says the failure is invisible to a test suite built around tampering, and that the input which exposes it is the one nobody writes: a valid token with a valid signature and a date that has passed. It also says nothing about clock skew, revocation, or a token whose issuer is right and whose subject has been deleted.
