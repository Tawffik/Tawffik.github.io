# session-fixation

Who mints the session identifier, and does it change at login? Two axes, four
configurations, one scenario each: an attacker plants an identifier, the victim
logs in, then the attacker presents the planted identifier.

    python3 fixation_probe.py

## The recorded run

    mints    rotates   planted   attacker    victim      hijacked
    server   yes       ignored   anonymous   victim      no
    server   no        ignored   anonymous   victim      no
    client   yes       ignored   anonymous   victim      no
    client   no        accepted  victim      victim      YES

    1 of 4 configurations let a planted identifier end up authenticated as the victim

Three of the four cells are the control. Server-minted identifiers make planting
impossible regardless of rotation; rotation makes planting useless even when the
client chooses the value. Only client-chosen plus no-rotation is exploitable,
and it is the one that looks harmless in a code review because the login works.
