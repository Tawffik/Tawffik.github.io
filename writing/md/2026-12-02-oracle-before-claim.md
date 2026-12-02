# Oracle before claim: how we stopped our research agent from fooling itself

*Published December 2, 2026 · Labels: Security research, Personal project*

We run an agent that reviews open-source security-relevant code and keeps a
ledger of leads. In two consecutive review passes, the ledger carried the same
lead as "high confidence" and the second pass "re-verified" it. The lead was
dead. It had never been viable. The "re-verification" was re-reading the same
code and re-deriving the same wrong conclusion. A later pass ran the real code
and killed it.

This post is about the rule and the machinery we built so that cannot happen
again: no claim without an oracle, and no oracle without a sealed capsule.

## The failure mode

Static reading produces narratives, not facts. Our agent read an authorization
path, followed the branch it cared about, and concluded a control could be
skipped. What it had not done: read the function to its last return. The
fallback at the end made the unexpected case stricter, not looser. The
"bypass" ran straight into a wall. (The companion post tells that story.)

The expensive part was not being wrong once. It was that later passes treated
the earlier conclusion as ground truth and spent their effort re-confirming
it. Confidence compounded; evidence did not.

## The rule

A lead may carry one of two labels in the ledger:

- **static candidate** - we read code and have a hypothesis. This is the
  ceiling for reading. It is not a finding.
- a claim (**confirmed**, **killed**, **high confidence**) - only ever
  attached with a reference to a proof capsule produced by running the
  target's real code.

"Killed" is a claim too. A lead killed by an oracle is a result. A lead killed
by a hunch is a rumor going the other direction.

## The oracle

Two forms, both executed, never reasoned:

1. **Dual-run.** The proof runs against a vulnerable and a fixed checkout.
   The command must fail on one and pass on the other. If it behaves the same
   on both, the test proves nothing and the lead stays a candidate.
2. **Decision oracle.** When there is no patch pair, run the target's own
   current code on the claim's exact inputs and capture what it decides. For
   library code this means installing the published package, verifying the
   lead-relevant functions are byte-identical to the reviewed commit, and
   calling them with the request shapes the claim depends on.

Two details made this practical. First, run the installed package, not the
source tree: importing from the checkout can shadow the installed package and
silently execute different code than users run. Second, verify fidelity
explicitly: diff the functions your claim touches between the package and the
commit under review, and record that diff as evidence.

## The capsule, and why it is sealed

An oracle run the agent can describe is an oracle run the agent can
embellish. So the capture tool, not the model, records the evidence: raw
inputs and observed outputs go through a small harness that hashes them and
stamps each item with an HMAC. A proof capsule bundles the finding, the sealed
evidence, and the oracle verdict. The seal does not make a true statement
true. It makes it much harder to upgrade "I think" into "observed" after the
fact, and it leaves an audit trail.

Be clear about its limit: this is a guard against drift and wishful wording,
not a security boundary. The key lives outside the repository and outside the
model's prompts, but an agent with filesystem access on the same machine could
in principle read it. Treat the seal as a speed bump plus a record, and keep a
human in the loop for anything that leaves the building.

The capsule never contains the key. Anyone can check the capsule's content
hash; re-verifying seals needs the key.

## The gate

Rules an agent is asked to follow are suggestions by pass three. So the rule
is a tool: a linter scans every ledger section, finds confidence and verdict
claims, and requires each to reference a capsule that exists, parses, and
carries valid seals. No capsule, no push.

Its first run failed on sixteen sections - including the exact passes that
had "re-verified" the dead lead. The retrofit was honest bookkeeping: real
capsules for what we had actually executed, and rewording everything else to
what it always was: "closed (static)".

## What changed

- Kills got faster. The leads we have since run through the oracle were killed
  by it, instead of living on for passes as ledger entries. (Small sample, a
  handful of leads, so read this as direction, not a rate.)
- The ledger shrank and means more. "Static candidate" is a to-do list, not a
  trophy case.
- Zero is now reportable. A class closed by oracle kills is a finished piece
  of work with artifacts, not an absence of news.

The method costs some drama. It buys the ability to believe your own ledger.

