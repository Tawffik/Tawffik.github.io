# validated-not-applied

A handler that validates one parameter and applies another. `limit` is capped at
100 and rejected above it; `per_page` is applied and never validated.

    python3 limit_probe.py

## The recorded run

    parameters                         validation                     rows returned
    {"limit": "10"}                    accepted                       10
    {"limit": "10", "per_page": "1000"} accepted                       1000
    {"per_page": "1000"}               accepted                       1000
    {"limit": "5000"}                  rejected: limit over cap       0
    {"limit": "5000", "per_page": "1000"} rejected: limit over cap       0

The cap is enforced on the parameter the reviewer reads and bypassed by the
parameter the code reads. Sending both is the interesting row: the request is
accepted because `limit` is 10, and it returns a thousand rows because
`per_page` is a thousand.

The last two rows are the control: the validation does fire when `limit` is
over the cap, so the check exists and works on the field it knows about.
