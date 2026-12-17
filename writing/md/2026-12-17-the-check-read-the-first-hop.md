# The check read the first hop and the client read the rest

*Published December 17, 2026 · Labels: Method, Web*

An allowlist on a redirect is a check on a string in one response. A client does something else: it follows. When the check validates the first hop and the client follows three, the check is answering a question about a request that nobody will make, and the answer is a pass.

## The artifact

`labs/redirect-chain/chain_probe.py` runs two loopback origins on different ports. Origin A is the allowed one, origin B is not. The check looks at the `Location` header of the first response and allows it if it points at A. The client is `urllib` with redirects enabled, which follows the chain.

    python3 chain_probe.py

## The measurement

| chain | check | first hop | client landed |
|---|---|---|---|
| `/one-allowed` | PASS | `http://127.0.0.1:8794/hop` | allowed origin |
| `/one-denied` | FAIL | `http://127.0.0.1:8795/hop-b` | disallowed origin |
| `/three-tail-denied` | **PASS** | `http://127.0.0.1:8794/mid` | **disallowed origin** |

Three chains, one gap. Row two is the control: on a single hop the check sees the disallowed target and fails, so the check is doing its job on the shape it was written for. Row three is the same check on a two-hop chain: the first hop points at the allowed origin, the check passes, the client follows the second hop to the disallowed origin and comes back with the protected canary in the body.

The check and the client disagree about how many requests exist. The check sees one; the client makes three.

## The rule

Validate what the client will do, not what the first response says:

1. **Follow the chain in the check, with the same client the application uses.** Same redirect limit, same cookie handling, same method rewriting. A check that stops at the first hop is testing a request the client never sends.
2. **Report where the client landed, not where the first hop pointed.** The landing origin is the fact that matters; the first hop is an intermediate.
3. **Keep a single-hop control.** It proves the check can fail, and it is the row that turns "the check passed" into a statement with a meaning.
4. **Bound the chain the way the client bounds it.** If the client follows five hops, a check that follows two has three unexamined hops; if the client refuses to follow any, the check should refuse too, and a chain that reaches the limit is itself a result worth recording.

The decision point is step 1. It is not a matter of writing a stricter rule, it is a matter of running the same traversal the client runs and judging the destination.

## What this does not prove

It does not say a chain of redirects is dangerous by itself; a chain that stays inside the allowed origin is fine, and one of the three rows shows exactly that. It does not model the browser's handling of cross-origin redirects, credential stripping or referrer policy, which differ from a script client's. And it does not test the case where the check and the client disagree about which method to use on a 303, which is a different mismatch with the same shape.
