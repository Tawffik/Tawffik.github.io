# Only one cell of four hijacks, and it is the one that looks fine

*Published December 17, 2026 · Labels: Method, Web*

Session fixation is taught as a rotation problem, and rotation is only half of it. The identifier has to come from somewhere, and the two questions, who mints it and does it change at login, give four configurations of which exactly one lets an attacker end up holding a victim's session.

## The artifact

`labs/session-fixation/fixation_probe.py` models the session store and runs one scenario per configuration: an attacker plants a chosen identifier, the victim logs in, and then the attacker presents the planted identifier.

    python3 fixation_probe.py

## The measurement

| who mints | rotates at login | planted identifier | attacker sees | victim sees | hijacked |
|---|---|---|---|---|---|
| server | yes | ignored | anonymous | victim | no |
| server | no | ignored | anonymous | victim | no |
| client | yes | ignored | anonymous | victim | no |
| client | no | **accepted** | **victim** | victim | **YES** |

One of four configurations lets a planted identifier end up authenticated as the victim. Three of the four cells are the control, and each of them rules out one half of the story: server-minted identifiers make planting impossible whether or not the login rotates, and rotation makes a planted identifier useless even when the client chooses the value.

The fourth cell is the one that survives review, because everything about it works. The login succeeds, the session is valid, the victim is authenticated, and the only trace of the problem is that the identifier the attacker chose is now a live session for the victim.

## The rule

Ask both questions, and record the answer as a pair:

1. **Who mints the identifier?** If the answer is "the client, when it presents one", the app has accepted an identifier it did not create, and no amount of later rotation fixes the window before login.
2. **Does it change at login?** Rotation is the second lock. It closes the window for a planted identifier that the app minted itself, which is the case people usually mean when they say the app rotates.
3. **Test the pair, not the code path.** Four cells, one scenario each, and the test asserts on the session the attacker holds afterwards, not on the response code of the login.
4. **Keep the three safe cells in the table.** They are what proves the harness can produce a non-hijack, and without them a row that says YES is indistinguishable from a harness that always says YES.

The decision point is step 1, because it is usually answered in a framework default rather than in application code, and the default differs between "accept the session id the client sent" and "always mint".

## What this does not prove

It does not say any framework is vulnerable; most mint server-side and rotate, which puts them in the first row. It models the session store, not the cookie transport, so it says nothing about `SameSite`, `Secure` or path scoping, each of which is a separate measurement. And it says nothing about what an attacker can do with a planted identifier in an application that never authenticates anyone with it.
