# cursor-binding

A pagination cursor that carries the query it was issued for and is signed over
it, but is not required to match the query it is used with. Two modes, five
requests each.

    python3 cursor_probe.py

## The recorded run

    cursor bound to its query: no
    request                                        code cursor check                       rows
    public page 3 with its own cursor              200  accepted (issued for public)       pub-3,pub-4
    private page 3 reusing the public cursor       200  accepted (issued for public)       PRIVATE-3,PRIVATE-4
    private page 3, no cursor                      200  no cursor                          PRIVATE-1,PRIVATE-2
    tampered cursor                                400  bad signature                      -
    expired cursor                                 400  expired                            -

    cursor bound to its query: yes
    public page 3 with its own cursor              200  accepted (issued for public)       pub-3,pub-4
    private page 3 reusing the public cursor       400  cursor was issued for public       -
    private page 3, no cursor                      200  no cursor                          PRIVATE-1,PRIVATE-2
    tampered cursor                                400  bad signature                      -
    expired cursor                                 400  expired                            -

The signature is real in every row: a tampered cursor and an expired cursor are
refused in both modes. What changes between the two tables is one comparison,
between the query the cursor was issued for and the query it is being used with.
