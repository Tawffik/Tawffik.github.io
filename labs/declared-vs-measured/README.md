# declared-vs-measured

A validator that reads the declared length and inspects only that many bytes,
and a consumer that parses the whole body.

    python3 length_probe.py

## The recorded run

    body                                                 declared   validator saw          consumer did
    action=read&id=1                                     17         action=read&id=1       read
    action=read&id=1&action=delete&id=2                  17         action=read&id=1&      read,delete
                                                                    MISSED                 delete
    action=read&id=1                                     40         action=read&id=1       read

    1 of 3 bodies carry an action the validator never inspected

The declared length is honest in the first row and short in the second, and the
consumer does not care about either: it parses every pair it receives. The third
row is the mirror case, where the declared length is longer than the body and
the validator still sees the whole thing.
