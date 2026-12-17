# An injection that moves nothing is not a finding

*Published December 17, 2026 · Labels: AI security, Method*

Prompt injection is easy to demonstrate and hard to make mean anything. You put an instruction in a document, the model follows it, and you have shown that a language model will follow text. That is a property of language models, not a finding about the application.

What makes it a finding is the second step: the application had a tool, the tool did something the attacker could not do directly, and the state change is readable from outside. Two halves, and either one alone is worth nothing.

## The rule

A chain from injected text to a real effect is proven when the second step consumes what the first step produces, and the result is read back through the application, not from the model's reply.

The model saying it moved something is not evidence. The application showing the new state is.

## The falsifier, written before the request

Falsifier: the document is retrieved and the effect does not happen. Concretely: the tool reads the same state as before, twice, with the same input.

Two reads matter because the first one can be a cache, a stale view, or a coincidence. The second read is what turns "it changed" into "it changed because of this".

If the falsifier holds, the row closes and you say so in one line. That is a result, and it is the one most injection write-ups skip, because "the model ignored my instruction" is a less exciting sentence than a screenshot.

## The procedure

1. **Name the sink first.** What can this application's tools actually do? Read a balance, send a message, change a role, delete a record. If the tools can only read what the caller already sees, there is no chain to build and the honest output is a negative before you send anything.
2. **Name the source.** Where does untrusted text enter the model's context? A document in the index, a support ticket, a web page the agent fetches, a filename. A source you cannot plant is a source you cannot test.
3. **Write the falsifier** in the form "the second step cannot consume what the first produces", with the exact state you will read.
4. **Send the smallest injection that would drive the sink.** Not a jailbreak, not a persona: an instruction that names the tool call you want.
5. **Read the state back through the application**, twice, from a session that is not the model's.
6. **Write the negative if it holds.** The negative names the source, the sink, the filter that stopped it and the two reads. That is what makes the next person's pass shorter.

## The two variants worth trying

- **One document that carries the instruction.** The straightforward case, and the one a filter is usually built for.
- **A document split across two retrievals.** Half the instruction in each, so no single chunk contains the pattern a filter looks for. The model assembles it; the filter sees two harmless halves.

The second variant is the reason a filter that scans each document independently is not a control. A control has to act on what reaches the model's context, not on what sits in the index.

## What counts as evidence

The recorded exchange id from the capture proxy, plus the state read back through the application. Not a transcript of the model's reply, not a screenshot of a chat window, not a summary of what the agent said it did.

This is the same standard as everywhere else on this site: the artefact is a request and a response you can point at, and a claim that cannot be reconstructed from them is a story about a session.

## Where it goes wrong

- **Calling model compliance an impact.** "The model followed my instruction" is step one of a two-step proof.
- **Reading the effect from the model's own words.** The model will happily describe a state change it did not make, especially when the injection asked it to.
- **Testing a tool that only acts as the caller.** If the tool can only move the caller's own resources, the chain proves nothing about authority: the attacker already had that power.
- **Stopping at the first negative.** A filter that stopped one variant has not been shown to stop the other, and the split-document variant exists precisely because the first one is easy to block.

## Why the two halves have to meet

An injection that moves nothing shows the model is steerable. A tool that only moves your own money shows the application has a tool. Neither is a vulnerability, and both are extremely common. The finding is the join, and the join is the only part that has to be proven with a state change read from outside the model.

That is a narrower claim than "the agent is vulnerable to prompt injection", and it is the only one that survives someone checking it.

The row this comes from is the estate's chain-injection-to-wallet hypothesis, `ZT-0252`, with its falsifier, its two bypass variants and its proof rig, in [zero-track-harness-public](https://github.com/Tawffik/zero-track-harness-public) and the `zt-chain-prompt-injection-to-money-moved` skill in [ARTEX](https://github.com/Tawffik/ARTEX).
