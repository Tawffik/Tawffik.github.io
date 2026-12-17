# reset-token

A password reset flow in two builds: one where the token survives its first use,
and one where it is spent. Five scenarios, both builds.

    python3 reset_probe.py

## The recorded run

    scenario                               token survives use token is spent
    first use (control)                    ACCEPT             ACCEPT
    second use of the same token           ACCEPT             reject
    use after the password was changed     ACCEPT             reject
    expired token                          reject             reject
    another user's token                   reject             reject

    build A accepted 3 of 5 scenarios, build B accepted 1 of 5

Expiry and the user binding are enforced in both builds, which is why the last
two rows are the control: the flow is not broken, it is only missing the state
that says a token has been used. A single-use guarantee is a different check
from a validity check, and only one of them is in build A.
