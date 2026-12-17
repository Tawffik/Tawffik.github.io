# Three ways to be done with a target, and no fourth

*Published December 17, 2026 · Labels: Method, Testing*

Knowing when to stop is the least written part of security testing. Most guidance covers what to try and almost none covers when to stop trying, so people stop when they are tired, when the session ends, or when a new target looks more interesting. All three feel like finishing. None of them is, and the difference shows up months later when the same ground gets worked twice or a half-finished idea gets written up as a result.

This is the rule we use instead, and a test you can run on your own last engagement.

## The rule

A target is done when exactly one of three conditions is on the record, and each condition has a required artifact. Without the artifact, the condition does not count.

1. **The falsifier fired.** You ran the test that would have proven the hypothesis wrong, and it came back wrong. The artifact is the request and the response that fired it, in the record, not in a chat log.
2. **The control could not be constructed.** The test needs something you do not have: a second registered client, a second account with the same rights, a verifier, a fixture that does not exist on the target. The artifact is a line that names the missing piece, so the next person knows what would unblock it.
3. **The budget ran out.** Requests, time, or quota. The artifact is the count and the reason it stopped.

Those are the three. "I have looked enough" is not a fourth way, and it is the one people actually use.

## The test that tells you you are wrong

Three questions, in this order. Answer them from the record, not from memory.

**Question one: can you name which of the three applies?**

If you cannot, you are not done. Not "probably done", not "done for now". The state is unfinished, and saying so costs nothing while pretending otherwise costs a duplicate round.

**Question two: is the artifact there?**

If you say the falsifier fired, the request and its response should be findable in under a minute. If you say the control could not be constructed, the missing piece should be named. If you say the budget ran out, the number should exist. A named condition with no artifact is the fourth way wearing a costume.

**Question three: did you stop before or after the test?**

This is the one that catches the expensive mistake. A hypothesis dropped before its test because the control could not be built is a clean stop. A hypothesis dropped after the test because the answer was inconvenient is a result you are hiding from yourself. The record should show which, because the request either exists or it does not.

## Where the decision points actually are

The rule is easy to state and there are four places it gets bent.

**Two conditions are true at once.** Common and harmless: the falsifier fired on the last request the budget allowed. Record the stronger condition (the falsifier fired, with its artifact) and name the second in the same line. What you must not do is pick the one that makes the session look tidier.

**The falsifier fired but the response was not saved.** Then it did not fire, as far as the record is concerned. It is a lead with a memory attached, and the row stays open. Re-send the pair if the budget allows. This feels pedantic right up until the day you need to show someone the response.

**The budget ran out mid-test.** Record the partial: which arms were sent, which were not, and what the missing arms would have decided. Mark the row conditional rather than closed. A conditional row is a to-do list; a closed row is a claim.

**The control exists but costs more than the finding is worth.** That is a real answer and it is condition three with a reason attached. Write the reason, and write what the control would have cost. Do not write "inconclusive" and move on, because inconclusive is a state that never gets revisited.

## Why the artifact is the whole rule

An unrecorded stop is indistinguishable from an unfinished target. The next person, or you in three weeks, cannot tell whether the ground was covered or abandoned, so it gets covered again. That is the cheapest form of waste in this work and the hardest to notice, because it looks like diligence.

The artifact also stops the other failure. A claim written to end a session is the expensive mistake, and it is almost always written in the last twenty minutes, when the falsifier has not been run and the control is hypothetical. Requiring the artifact before the stop makes that moment visible while there is still time to send one more request or to write "conditional" honestly.

## Test the rule on your own work

Take the last target you closed. Find the record and ask the three questions. If none of the three conditions is named, it was closed by fatigue, whatever the notes say. That is not a moral failing, it is the normal state of a target nobody wrote a stopping rule for, and it takes about five minutes to convert: name the condition, attach what you have, and mark the row conditional if the artifact is missing.

A stopping rule you cannot check is a slogan. This one is checkable in five minutes on your own history, which is the only reason to trust it.

The three conditions and the four decision points above come from our own method notes, where they are the stopping rule (M9) and the failure it prevents (F5, chasing a lead past its value): [hunter-reasoning, Tawffik/ARTEX](https://github.com/Tawffik/ARTEX/blob/main/skills/hunter-reasoning/SKILL.md).
