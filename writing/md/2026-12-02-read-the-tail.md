# Read the tail: route classification drift and the final else

*Published December 2, 2026 · Labels: Security research, Personal project*

Proxies and gateways decide what a request is before they decide what to do
with it. "Is this an inference request?" "Is this admin?" "Does the budget
check apply?" These classifiers are long functions grown over years: exact
matches, prefix rules, provider-specific shapes, compatibility aliases. The
interesting part is never the middle. It is the tail.

## The drift pattern

Two lists evolve at different speeds. The router learns to dispatch new path
shapes (a new provider, a new mount, a catch-all that accepts empty path
segments). The classifier learns to recognize new inference routes. When the
router accepts a shape the classifier does not recognize, you have
classification drift: the request will be served, but under which policy?

Our concrete case, generalized: a dispatch layer that accepted an unusual path
shape, and a classifier whose route list did not include that shape. A request
that skips a classification also skips the controls hung on it.

On paper that reads like a bypass of a usage control. It sat in our ledger as
a "high confidence" lead across two review passes.

## The final else

What killed it was the part of the function we had not finished reading.
Unknown routes did not sail through; they hit the authorization fallback's
final `else`, which treats anything unrecognized as admin-only. The
request, replayed against the real code, was rejected before it reached the
control we thought it skipped. The only way through was an explicit wildcard
grant, which means an administrator misconfiguring their own allowlist. Most
bounty programs treat that as out of scope.

Defense in depth had closed the door the drift opened. We found out by
running the code, not by reading harder.

## The method lessons

1. **Read functions to the last return.** Most of the security content of a
   grown classifier lives in its final fallback. Summarizing the middle of
   the function is how leads like this are born.
2. **Trace the request's fate, not the check's.** A skipped check is not a
   bypass. Ask what happens to the request next, all the way to a response
   code.
3. **Check both lists.** Dispatch and classification drift apart. Diff the
   set of paths the router will serve against the set the policy engine
   recognizes; every element of the difference is a question.
4. **Run it.** The classifier said "not inference". The fallback said
   "admin-only". Only executing the real decision path with the real request
   shapes told us which one got the last word. (The companion post describes
   the oracle-and-capsule machinery we now require before any claim.)

The uncomfortable meta-lesson: our review process itself had the same bug as
the code - a classifier (the lead's "confidence") that kept evolving without
anyone reading its tail. The fix is the same too: a strict final else. No
oracle, no claim.

