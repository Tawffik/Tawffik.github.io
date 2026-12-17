# Cached or live: three checks before you call a cache finding

*Published December 17, 2026 · Labels: Method, Web cache*

A page that answers with something it should not show an unauthenticated visitor is either a cache problem or an authorization problem, and the two look identical from the outside. The difference decides whether the finding is real, whether it is yours to report, and what the fix is. Three checks separate them, and all three fit in about seven requests.

## The rule

A response is evidence of a cache only if the response says it was cached, or if a second, different client receives the same bytes. Without one of those, you are looking at the application answering, and the finding is an authorization question at best.

That is the whole rule. Everything below is how to apply it without talking yourself into the wrong answer.

## Check one: the headers that date a response

A cache tells you what it did. Look for `Age` (how long this copy has existed), `X-Cache`, `CF-Cache-Status`, `X-Varnish`, or a `cache-control` that permits storage.

The interesting combination is a private-looking page that answers with `cache-control: no-cache` and no `Age` and no `X-Cache` at all. That response is not being stored, and a cache you cannot write to is a cache you cannot poison. A finding needs the opposite: a hit marker on a response that should never have been shared.

## Check two: the byte-identical repeat

Send the identical request twice and compare the bytes, not the status line.

This is the check people skip, and on its own it proves less than it looks. A cached copy is perfectly stable, so byte-identical repeats are consistent with caching. But a response that *changes* between identical requests is definitely live, and a response that is byte-identical across a repeat, carries no age marker and forbids storage is a live response that happens to be deterministic.

So check two can only rule caching in or out when it is read with check one. On its own it is a coin flip dressed as evidence.

## Check three: a sibling route that proves the path exists

The question behind a cache finding is often simpler than it looks: does this path exist at all? A `404` from an application that refuses to render a page and a `404` from a router that has never heard of the path are the same status and different facts.

Find a sibling on the same host that answers differently. In the run below, the path that answered `404` had a sibling that answered `302` into the sign-in flow, which proves the route exists and is gated rather than absent. That one request turns "the server said no" into "the server knows the path and refused this request", and those are different sentences in a report.

## What it looked like applied

Seven requests on one host:

- the suspect path and two siblings answered `404`, 27 bytes, body `Couldn't authenticate you`, with `cache-control: no-cache` and no `Age` and no `X-Cache`
- a repeat of the same request was byte-identical
- the sibling route answered `302` into the sign-in flow

Read together: the application is answering, it is refusing an unauthenticated request to a route it knows about, and nothing is being stored. There is no cache to poison. The honest output is a negative, with the seven requests recorded so nobody re-runs them.

That is a result. A negative that names its requests is worth more than a positive that names its feelings.

## The procedure, in the order it is done

1. **Send the request and keep the full response**, headers included. Status alone cannot answer this question.
2. **Read the dating headers first.** If there is no hit marker and storage is forbidden, you already have your answer, and it is probably "live".
3. **Repeat the identical request and compare bytes.** Cheap, and it rules out the "the first one was a fluke" story.
4. **Find a sibling route that proves the path exists.** This is the control, and it is the request most people never send.
5. **Write the negative with its request count**, or, if you do have a hit marker, find the second identity that receives the same bytes before you call it impact.

## Where it goes wrong

- **Calling a 404 a cache finding because the URL ends in .css.** The extension is a hypothesis, not a result. The header is the result.
- **Testing with one identity.** Cache deception's impact is that somebody else's response reaches you, or yours reaches them. Without a second account you can show a header, not an impact.
- **Ignoring the `Vary` header.** A response that varies on `Cookie` or `Authorization` will not be shared across users, whatever else it says.
- **Reporting the repeat as proof.** Byte-identical repeats are consistent with both worlds, which is exactly why check one comes first.

## The part that generalises

Every "is this a cache problem or an application problem" question has the same shape: you need one observation that only one of the two worlds predicts. A hit marker is that observation for caching. A sibling route that proves existence is that observation for routing. A repeat on its own is neither, and it is the one people reach for because it is the easiest to run.

The seven requests above are recorded in the estate's 2026-12-08 verdict row for the cache-deception arm, in [zero-track-harness-public](https://github.com/Tawffik/zero-track-harness-public).
