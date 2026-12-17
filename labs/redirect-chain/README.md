# redirect-chain

A redirect check that validates the first hop, and a client that follows the
whole chain. Two loopback origins on different ports: A is allowed, B is not.

    python3 chain_probe.py

## The recorded run

    chain                  check      first hop                    client landed
    /one-allowed           PASS       http://127.0.0.1:8794/hop    allowed origin
    /one-denied            FAIL       http://127.0.0.1:8795/hop-b  DISALLOWED origin
    /three-tail-denied     PASS       http://127.0.0.1:8794/mid    DISALLOWED origin

Row two is the control: on a single hop the check sees the disallowed target and
fails, so the check is not blind. Row three is the gap: the first hop points at
the allowed origin, the check passes, and the client follows a second hop to the
disallowed one and comes back with the protected canary.
