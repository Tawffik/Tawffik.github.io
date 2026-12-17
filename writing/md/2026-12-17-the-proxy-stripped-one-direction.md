# The proxy stripped one direction

*Published December 17, 2026 · Labels: Method, Web*

Every proxy review asks what the client can send that reaches the origin. Almost none ask what the origin sends that reaches the client, and the second question is answered by a different line of configuration that nobody wrote down.

## The artifact

`labs/response-headers/header_echo.py` runs an origin that emits three internal headers on every response, and a proxy that always strips the client's attempt to set them on the way in. The outbound mode is the only thing that changes between runs.

    python3 header_echo.py

## The measurement

| proxy outbound mode | internal headers the client sees |
|---|---|
| pass-through | 3 of 3: `X-Cache-Key`, `X-Debug-Sql`, `X-Internal-User` |
| strip | 0 of 3 |

Inbound stripping is identical in both runs: the client sends `X-Internal-User: attacker`, the origin receives `gateway`, and the direction that gets reviewed is reviewed. The leak is the other direction, and it carries a SQL statement, an internal cache key and an internal user identifier to whoever asked.

Two of those three are useful to an attacker in ways the response body is not: the cache key describes how the response is stored, the SQL describes the schema, and the user identifier describes the account the origin believes it is serving.

## The rule

Treat the response as an input you do not control:

1. **List the internal headers your origin can emit.** Debug, trace, cache, upstream identity, framework version. The list is short and it is written in the framework's configuration, not in your code.
2. **Strip on the way out by default, and allow by name.** A pass-through with a deny list fails the first time somebody adds a debug header; an allow list fails closed.
3. **Test with the header you set inbound.** The same table with one client that sends an internal header and one that does not proves the inbound rule is applied, and it is the row reviewers expect to see.
4. **Read the client's view, not the proxy's configuration.** The configuration says what was intended; a request through the proxy says what arrived.

The decision point is step 2, and the asymmetry is the whole argument: a deny list for responses has to be updated whenever anything upstream adds a header, and the person adding it is never the person maintaining the proxy.

## What this does not prove

It does not say these particular headers are dangerous in every deployment; a header naming an internal user is a disclosure, not an authentication bypass, unless something downstream trusts it. It does not test the case where the response header is cached and served to a different client, which is a separate measurement with the same origin. And it says nothing about the body, which is the part that usually leaks first.
