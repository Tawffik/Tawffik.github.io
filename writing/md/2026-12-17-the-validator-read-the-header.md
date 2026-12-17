# The validator read the header and the consumer read the body

*Published December 17, 2026 · Labels: Method, Web*

Two components, one request. The validator decides whether a body is worth inspecting by looking at its `Content-Type`. The consumer decides what to do by parsing the body. When the two disagree about which requests carry a body, the consumer wins, because it is the one that acts.

## The artifact

`labs/ctype-mismatch/ctype_probe.py` holds a validator that only parses bodies declared as JSON and a consumer that parses JSON whatever the header says. Two bodies, four content types, eight cells.

    python3 ctype_probe.py

## The measurement

| content-type | validated | executed | verdict |
|---|---|---|---|
| `application/json` | yes | read | checked and allowed |
| `application/json` | yes | delete | checked and blocked |
| `text/plain` | no | read | not checked, executed read |
| `text/plain` | no | delete | **not checked, executed delete** |
| `application/x-www-form-urlencoded` | no | read | not checked, executed read |
| `application/x-www-form-urlencoded` | no | delete | **not checked, executed delete** |
| `application/json; charset=utf-7` | yes | read | checked and allowed |
| `application/json; charset=utf-7` | yes | delete | checked and blocked |

Four of eight cells reach the consumer without the validator looking, and the two that matter are the `delete` rows: blocked when the body is declared JSON, executed when the same bytes arrive as `text/plain`.

The first two rows are the control. The validator works on the shape it was written for, so a test that posts JSON passes and tells you nothing about the rest of the table.

## The rule

Validate the parse the consumer will perform:

1. **Same bytes, same parser, same media type handling.** If the consumer will parse a body regardless of `Content-Type`, the validator has to as well. Any difference in what counts as "a body worth reading" is a gap, and the consumer decides which side of it a request lands on.
2. **Send every media type the server accepts.** Four here, and half the cells were unchecked. A test with only `application/json` reports 100% coverage of a table it never saw.
3. **Read the executed column, not the verdict.** "Checked and blocked" and "not checked, executed delete" are different rows with different consequences; a pass/fail column collapses them.
4. **Record the parameter disagreements separately.** The last two rows are validated because the validator strips `; charset=utf-7` and looks only at the media type, while the consumer ignores the charset entirely. That is a second disagreement, shallower than the first, and it belongs in the table rather than in a footnote.

The decision point is step 1, and it is a design decision: either the consumer refuses bodies whose media type it does not accept, or the validator parses everything the consumer parses. A validator that trusts a header the consumer ignores is not validating the request the server handles.

## What this does not prove

It does not say any real framework behaves this way; several reject a non-JSON body outright, which removes the gap rather than closing it. It does not model charset handling, content sniffing by an intermediary, or the case where the validator and the consumer are different processes reading the same bytes twice. And it says nothing about whether the `delete` action should be authorised at all, which is a question for the layer above both of them.
