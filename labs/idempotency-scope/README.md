# idempotency-scope

An idempotency store keyed on the header alone, not on (key, caller).

    python3 idem_probe.py

## The recorded run

    caller     key        amount     response                           note
    alice      k-1        100        transfer 100 for alice             stored
    alice      k-1        100        transfer 100 for alice             replayed stored response
    bob        k-1        900        transfer 100 for alice             replayed stored response
    bob        k-2        900        transfer 900 for bob               stored

Row three is the failure and it is quiet in both directions: bob receives alice's
response body, and bob's own transfer of 900 never happens while the API answers
200. Row four is the control, where a fresh key produces the caller's own
response.
