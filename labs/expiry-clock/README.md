# expiry-clock

Two token verifiers over the same four tokens. The first checks the signature
and the issuer; the second also checks the clock.

    python3 expiry_probe.py

## The recorded run

    token                                    signature-only           signature+clock
    valid, not expired                       ACCEPT                   ACCEPT
    valid signature, expired an hour ago     ACCEPT                   reject
    valid signature, expired a year ago      ACCEPT                   reject
    tampered payload                         reject                   reject

    2 of 4 tokens are accepted by the verifier that does not read the clock and refused by the one that does

The signature is doing its job in every row, which is why this failure survives
review: the verifier rejects a tampered payload, so a test with a tampered token
passes. The two rows it accepts are correctly signed and expired, one of them by
a year.
