# The token was valid and already spent

*Published December 17, 2026 · Labels: Method, Web*

A password reset token has two properties that get confused: it is authentic, and it is still usable. A verifier that checks the first and not the second accepts a token that has already changed one password, and the flow looks correct in every test that only ever uses a token once.

## The artifact

`labs/reset-token/reset_probe.py` holds one reset flow in two builds. In the first, a token survives its first use; in the second, it is spent. Five scenarios, both builds.

    python3 reset_probe.py

## The measurement

| scenario | token survives use | token is spent |
|---|---|---|
| first use (control) | ACCEPT | ACCEPT |
| second use of the same token | **ACCEPT** | reject |
| use after the password was changed | **ACCEPT** | reject |
| expired token | reject | reject |
| another user's token | reject | reject |

Build A accepts three of five scenarios; build B accepts one. Expiry and the user binding are enforced in both, which is what the last two rows are for: the flow is not broken, it is missing one piece of state, and every check it does have passes.

The middle row is the one that matters operationally. A token that stays valid after a password change is a second way into the account for as long as the token lives, and it survives the exact action the user took to lock the account down.

## The rule

Test the token's state, not only its validity:

1. **Use the token twice in the test.** The second use is the entire measurement, and a suite that redeems each token once cannot produce it.
2. **Use it after the password changes.** That is the scenario an attacker with a stolen mailbox actually has, and it is a different code path from reuse.
3. **Keep the expiry and ownership rows.** They are the control that the flow rejects anything at all, and without them a row that says ACCEPT is indistinguishable from a harness with no checks.
4. **Report accepted scenarios per build, not pass or fail.** "Three of five" against "one of five" is a sentence someone can act on; "reset flow insecure" is not.

The decision point is step 1, and it is one extra call in a test that probably already exists.

## What this does not prove

It does not say any real implementation behaves this way; most frameworks mark a reset token consumed and invalidate siblings on password change. It models the token store, not the delivery channel, so it says nothing about a token that leaks through email, logs or a referrer header. And it says nothing about rate limiting, which decides how much a guessing attempt gets for free.
