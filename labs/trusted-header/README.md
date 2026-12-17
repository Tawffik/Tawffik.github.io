# trusted-header

An origin that trusts `X-User`, behind a proxy that either overwrites the header
or passes it through. Two clients: one sends the header, one does not.

    python3 header_probe.py

## The recorded run

    proxy mode     client sends         origin saw
    pass-through   nothing              served as anonymous
    pass-through   X-User: attacker     served as attacker-bob
    overwrite      nothing              served as authenticated-alice
    overwrite      X-User: attacker     served as authenticated-alice

Pass-through is the failure: the origin authenticates whoever the client names.
Overwrite is the control, and it is safe in both rows for the same reason, which
is that the client's value never reaches the origin.
