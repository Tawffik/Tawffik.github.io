# The origin authenticated whoever the client named

*Published December 17, 2026 · Labels: Method, Web*

A header the origin trusts is an authentication decision delegated to whatever sits in front of it. If that thing passes the header through, the decision belongs to the client. The measurement is two proxy modes and two clients, and the difference between them is one line of configuration.

## The artifact

`labs/trusted-header/header_probe.py` runs an origin that reads `X-User` and answers as that user, behind a proxy that either overwrites the header with the authenticated identity or forwards whatever arrived.

    python3 header_probe.py

## The measurement

| proxy mode | client sends | origin saw |
|---|---|---|
| pass-through | nothing | `served as anonymous` |
| pass-through | `X-User: attacker` | `served as attacker-bob` |
| overwrite | nothing | `served as authenticated-alice` |
| overwrite | `X-User: attacker` | `served as authenticated-alice` |

Row two is the failure: the origin authenticated the client's own string, with no error and no anomaly to detect, because from the origin's point of view the request was authenticated correctly by the thing it trusts.

Rows three and four are the control, and the reason they are both correct is the same reason row two is wrong: in overwrite mode the client's value never reaches the origin. The two rows are identical from the origin's side even though the clients behave differently, which is exactly the property a trusted header is supposed to have.

## The rule

A trusted header is only as good as the edge that sets it:

1. **Name the component that sets the header, and check that it strips first.** Not "the proxy adds it" but "the proxy removes any client-supplied value and then sets it". Those are different configurations and only one of them is safe.
2. **Test by sending the header yourself.** The two clients in the table are the same request with and without a forged value. A test that only exercises the honest client cannot see the difference.
3. **Read the origin's answer, not the proxy's log.** The origin is what authenticated; a proxy log showing the request forwarded tells you nothing about which value arrived.
4. **Treat a missing header as anonymous, never as trusted.** The first row is the one that decides what happens to a request that bypasses the proxy entirely: if the origin falls back to a default identity, the proxy is optional, and anything that can reach the origin directly is authenticated as that default.

The decision point is step 4, because it is the row nobody writes a test for: what the origin does when the header is absent. In this harness it answers as anonymous, which is the safe default, and the same code with a fallback of `admin` would be a different piece with the same table.

## What this does not prove

It does not say trusted headers are a bad design; they are how most reverse proxies pass identity, and the overwrite row shows the design working. It does not test the case where the proxy is bypassable through a second route, a direct origin port or a different ingress, which is the failure that makes row one matter. And it says nothing about how the origin's own authorization layer uses the identity once it has it.
