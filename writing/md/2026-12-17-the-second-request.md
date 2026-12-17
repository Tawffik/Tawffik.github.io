# The second request: when a 403 means nothing on its own

*Published December 17, 2026 · Labels: Method, Authorization*

An endpoint answers `200` for your own object and `403` for someone else's. This is the most common shape in authorization testing and it is worth almost nothing on its own, because two completely different situations produce exactly the same two responses.

One: the endpoint is broken and answers differently depending on whether the object exists. Two: the endpoint is correct and refuses anything that is not yours. Both predict a `200` for your object and a `403` for theirs. One observation, two explanations, no way to tell them apart from the first pair of requests.

The second request is the one that separates them, and the rule is to write it before you send the first one.

## The rule

An observation that two explanations both predict is not evidence about either. Before you can call it anything, you need a request whose answer differs between the two worlds, and you need to have written down what each world will answer before you send it.

That is the whole rule. Everything below is how to apply it.

## The procedure

**1. List the explanations, and include the boring one.** At least two, and one of them has to be "the system is behaving correctly". If your list has one entry, you have a belief, not a hypothesis.

**2. For each explanation, name the observation it uniquely predicts.** Broken existence check predicts that an identifier which cannot exist answers differently from one that exists but is not yours. Correct scoping predicts they answer identically, because neither is yours.

**3. Pick the cheapest request that separates them.** Usually it is the same request with one value changed. Same session, same headers, same minute, one variable.

**4. Write the expected answer for both worlds before sending.** This is the step people skip, and it is the one that makes the result usable. If you write it afterwards, you will find that whatever came back was what you expected.

**5. Send it, and record both responses in full.** Status, body, headers. Not a summary.

**6. If the separating request cannot be constructed, drop the hypothesis and record the drop.** Not "send it anyway to see what happens". A request sent without a control produces an observation you cannot use, and the temptation to use it anyway is exactly how a measurement turns into a claim.

## What it looks like applied

A profile route answered `200` for the account we were signed in as, and `403` with a stable error body for another member's identifier. The two explanations above, both live.

The separating request was the same route with an identifier that cannot exist: a value the target's own rules forbid, so no account can ever have it. Broken existence check predicts a different answer for it. Correct scoping predicts the same `403` with the same body, because the route never gets far enough to ask whether the account exists.

It answered the same `403` with the same body. The hypothesis died, and it died with a reason attached rather than by running out of ideas.

The full shape, including the three further routes that answered `404` on both hosts, is in the surface model for that host. The method that produced it is M5 in [hunter-reasoning](https://github.com/Tawffik/ARTEX/blob/main/skills/hunter-reasoning/SKILL.md), and the failure it prevents is F3, calling something proven without a control.

## The tell that you are about to get it wrong

One request where there should be two, and no control named anywhere in your notes.

That is it. If you are looking at a differential and there is exactly one request behind it, you are one sentence away from writing a report about correct behaviour, and the sentence will feel completely justified because the observation was real.

The observation usually is real. The inference is what fails. Nothing in the first request is fabricated and everything in the conclusion is.

## The edge cases that actually come up

**Both explanations predict identical answers everywhere you can reach.** Then the differential is uninformative and it is not a lead. Write it down as a negative and keep the bit: the next person does not have to send those requests again.

**The separating request changes state.** Then it is not a control. A control is read-only. If the only available separator writes something, you have a decision to make about whether the write is acceptable on that target, and that decision belongs before the request, not after.

**The value that "cannot exist" might exist.** Choose a value the target's own validation forbids: an out-of-range integer, a malformed id, a reserved word. If you cannot be sure the value is impossible, you have no control, and the honest output is a dropped hypothesis.

**The two responses differ only in a header or a length.** That is still a difference and it still needs separating, because timing, caching and load balancers produce differences that have nothing to do with authorization. Compare the full response, not the status line.

## What the second request buys you

Written as a finding, the first pair is a report that gets closed in a minute by anyone who sends the control themselves, and the closing costs you more than the finding would have paid.

Written with the control, the same two requests become a measurement: this endpoint is scoped to the account that owns the object, here is the evidence, and here is the request that would have shown otherwise. That statement is reusable. It goes in the surface model, the next person skips it, and the target gets worked one layer deeper instead of one layer sideways.
