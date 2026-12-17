# Before you believe a refusal, prove the credential still works

*Published December 17, 2026 · Labels: Method, Authentication*

A route answered `401` to five different credential shapes. Five arms, five refusals, and it is very easy to write that up as a hardened endpoint. It is also very easy to be wrong, because `401` is what a stale token, an expired session, a stripped header and a proxy in front of the service all return as well.

The rule that turns five refusals into evidence costs one extra request: in the same session and the same minute, the same credential must succeed somewhere it should.

## The rule

A refusal is evidence about the route only if the credential that was refused is proven good in the same breath. Not proven good an hour ago, not proven good in another tab, not proven good by the fact that you signed in this morning. Same session, same minute, a route you expect to pass.

That request is the positive control, and without it you have measured your own session, not the target.

## The procedure

**1. Choose the positive control before the arms.** A route that the credential is definitely entitled to, ideally on the same host and behind the same gateway. Pick it while you are calm, because afterwards you will want to pick the one that agrees with you.

**2. Send the positive control first.** If it fails, stop. The session is broken and nothing you send next means anything. Fix the session, then start again from step one.

**3. Send the arms, one at a time, with the same client and the same headers.** Record status, body and the headers that identify caching.

**4. Re-send the positive control.** This is the part people drop. It catches the session that died mid-run, and it catches a gateway that started refusing everything after the third arm.

**5. Write down what the negative does not prove.** Every negative has a limit, and naming it is part of the artifact, not a disclaimer at the end.

## What it looks like applied

The route was a pharmacist-facing one. Five credential shapes went at it, all answering `401 Authentication required`. On its own that table reads as a wall.

The positive control was the same JWT against `/api/v3/users/me`, in the same session, in the same minute. It answered `200`.

That one `200` changes what the five `401`s mean. They are no longer "the service refuses everything", they are "the service refuses this credential on this route while accepting it on another", which is a statement about authorization rather than about a broken session.

## The limit you have to write down

The negative proves refusal, not separation. We hold no pharmacist credential, so we know a patient token is refused; we do not know that a pharmacist token is accepted, because we never had one. Those are different claims and only the first one is supported.

Writing that limit into the record is what keeps the row honest. It also tells the next person exactly what fixture would upgrade the row: one pharmacist credential, and the same five arms again.

## The tell that you are about to get it wrong

A table of failures with no success anywhere in it.

If every request in your evidence failed, you have measured one thing: that requests fail. That is compatible with a hardened route, a wrong header, a dead token, a gateway policy, or a typo in the host. The positive control is what narrows it to one.

## The edge cases that actually come up

**The positive control is cached.** Then it is not a positive control, it is a memory of a success. Repeat it and compare the bytes; check `Age`, `X-Cache` and `cache-control`. A cached `200` and a live `200` are different instruments.

**The positive control is answered by a gateway rather than the app.** A `200` from an edge page tells you the credential reached the edge. Pick a control that must come from the application, ideally one whose body you can recognise.

**The positive control passes but a different host refuses everything.** Then the arms on that host are inconclusive, not negative. Record which host the control was on, because a negative that silently changes host is a negative about the wrong thing.

**An arm changes the session.** If one of your shapes kills the token, every arm after it is measuring the dead token. Order the arms so the destructive one is last, or re-run the positive control between arms.

## Why one extra request is the whole difference

The five-arm table without the positive control is a table of failures that any reader can dismiss, and they will be right to. With it, the same table says something specific about what the service does with a credential it accepts elsewhere, and that statement survives the next person checking it.

One request, sent in the same minute, is the difference between a measurement and a mood.

The round this shape comes from is recorded in the estate's 2026-12-08 system map pass, chain row "pharmacist route from a patient token", in [zero-track-harness-public](https://github.com/Tawffik/zero-track-harness-public/blob/main/_shared/patches/2026-12-08-system-map-pass.md).
