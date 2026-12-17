# ctype-mismatch

A validator that only inspects bodies it believes are JSON, and a consumer that
parses JSON whatever the header says. Same body, four content types.

    python3 ctype_probe.py

## The recorded run

    content-type                           validated  executed   verdict
    application/json                       yes        read       checked and allowed
    application/json                       yes        delete     checked and blocked
    text/plain                             no         read       NOT CHECKED, executed read
    text/plain                             no         delete       NOT CHECKED, executed delete
    application/x-www-form-urlencoded      no         read       NOT CHECKED, executed read
    application/x-www-form-urlencoded      no         delete       NOT CHECKED, executed delete
    application/json; charset=utf-7        yes        read       checked and allowed
    application/json; charset=utf-7        yes        delete       checked and blocked

    4 of 8 cells reach the consumer without the validator looking

The `delete` action is the interesting one: it is blocked when the body is
declared JSON and executed when the same bytes arrive as `text/plain`. The
validator and the consumer disagree about which requests contain a body worth
parsing, and the consumer wins because it is the one that acts.

The charset row is a second, shallower disagreement: the validator strips the
parameter and checks the media type, and the consumer ignores the charset
entirely. That one is recorded, not measured.
