# The validator read the declared length and the consumer read the body

*Published December 17, 2026 · Labels: Method, Web*

A declared length is a claim by the client. A consumer that parses the body does not check the claim, it just parses. Put a validator between them that trusts the number, and you get a check that inspects a prefix and a component that acts on the whole thing, with neither of them wrong on its own terms.

## The artifact

`labs/declared-vs-measured/length_probe.py` has a validator that slices the body to the declared length before inspecting it, and a consumer that parses every pair in the body regardless.

    python3 length_probe.py

## The measurement

| body | declared | validator saw | consumer did |
|---|---|---|---|
| `action=read&id=1` | 17 | `action=read&id=1` | `read` |
| `action=read&id=1&action=delete&id=2` | 17 | `action=read&id=1&` | `read,delete` |
| `action=read&id=1` | 40 | `action=read&id=1` | `read` |

One of three bodies carries an action the validator never inspected. The validator saw `read` and a trailing `&`; the consumer saw a second action and performed it. The declared length was 17 in both of the first two rows, and only the client knows why.

The third row is the mirror case and it is worth keeping in the table: a declared length longer than the body does not hide anything, because slicing a short string returns the whole string. A test with only that row concludes the length handling is fine.

## The rule

Validate the bytes the consumer will parse:

1. **Measure, do not trust.** Read the actual body and use its length, and if the declared length disagrees with the measured one, that disagreement is a client error rather than a detail to accommodate.
2. **Validate the parse the consumer performs.** If the consumer splits on `&` and takes the last action, the validator has to do the same, on the same bytes, with the same duplicate handling. A validator with a different parser has a different opinion.
3. **Send a body with a repeated key.** It is the cheapest input that separates "checked the prefix" from "checked the request", and it needs no length trickery at all in the second row above.
4. **Keep a short-declared and a long-declared row.** They fail differently, and only one of them hides anything.

The decision point is step 1, and it is one line of code in most stacks: the length of the string you are about to parse, rather than the header you were handed.

## What this does not prove

It does not model request smuggling, which needs two components that disagree about where one request ends and the next begins, and a real deployment with a strict front end may refuse this body outright. It says a validator that inspects a prefix and a consumer that parses everything are two different checks, and that the client chooses which one sees what.
