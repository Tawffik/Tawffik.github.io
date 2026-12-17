# The escape was for a different grammar

*Published December 17, 2026 · Labels: Method, Web*

Escaping input is a decision about where a string will be used, taken before you know where it will be used. That sounds like a style objection until you count the cells: one renderer, four output contexts, four payloads, and the classic input escaper carries the payload in exactly two of the sixteen. The stricter input escaper carries it in one. The build that escapes at the point of use carries it in none.

## The artifact

`labs/escape-context/escape_rig.py` renders the same value into four contexts and asks the parser that would consume each one whether the payload arrived as structure.

| build | what it escapes, and when |
|---|---|
| A | `& < > "` once, when the value arrives, then inserts the result everywhere |
| C | the same, plus the single quote, once, when the value arrives |
| B | nothing on arrival; escapes at the point of use, per context |

The judge is not a substring search. HTML text and attribute value are parsed with `html.parser` and the cell counts only if a tag or attribute appears that the page did not write. The JavaScript context is scanned as a string literal: the cell counts if the literal ends before the payload does. The URL context is HTML-decoded first, the way a browser decodes a link, then parsed with `urllib.parse`, and the cell counts if the query gains a parameter the link did not have.

    python3 escape_rig.py

## The measurement

Four contexts, four payloads, sixteen cells per build. Every cell, all three builds:

**Build A — escape once at input, `& < > "`**

| payload | html_text | attr_value | js_string | url_query |
|---|---|---|---|---|
| `<script>alert(1)</script>` | held | held | held | held |
| `" onmouseover="alert(1)` | held | held | held | held |
| `';alert(1)//` | held | held | **ACCEPTED** | held |
| `q=1&admin=1` | held | held | held | **ACCEPTED** |

**Build C — escape once at input, `& < > " '`**

| payload | html_text | attr_value | js_string | url_query |
|---|---|---|---|---|
| `<script>alert(1)</script>` | held | held | held | held |
| `" onmouseover="alert(1)` | held | held | held | held |
| `';alert(1)//` | held | held | held | held |
| `q=1&admin=1` | held | held | held | **ACCEPTED** |

**Build B — escape at the point of use, per context**

| payload | html_text | attr_value | js_string | url_query |
|---|---|---|---|---|
| `<script>alert(1)</script>` | held | held | held | held |
| `" onmouseover="alert(1)` | held | held | held | held |
| `';alert(1)//` | held | held | held | held |
| `q=1&admin=1` | held | held | held | held |

Build A: 2 of 16. Build C: 1 of 16. Build B: 0 of 16.

The control is the `html_text` row, and it has to be 0 of 4 in every build or the rig is wrong rather than the software: HTML entities are the grammar of that context, so any correct escaper wins there, and a rig that shows a break there is measuring itself. It is 0 of 4 three times. The `attr_value` row does not move either, in any build, because a double-quoted attribute is still HTML: the classic escaper already handles the double quote, and the strict one adds nothing there.

The two rows that do move are the two contexts that are not HTML. Inside a `<script>` block the browser does not decode entities, so `&#x27;` is five literal characters and the single quote is the only thing that ends the string; adding it to the input escaper buys exactly one cell, and only in build C. In a URL the `&` is the parameter separator after the browser has decoded the entities, so the escape that makes `&amp;` safe in text makes it a separator again in the query, which is why the URL cell survives both input escapers and only closes when the value is encoded for the query at the point of use.

## The rule

1. **Decide escaping at the sink, not at the door.** A value that will be used twice in two contexts cannot carry one escape. If you cannot name the context at the point where you escape, you are not escaping, you are guessing.
2. **Name the grammar, not the attack.** HTML text, a double-quoted attribute, a JavaScript string and a query parameter are four grammars. `&` means something different in each, and one of them does not decode entities at all.
3. **State the cell count and the row that did not move.** "Escaping is broken" is not a result. "2 of 16, and the HTML-text row is 0 of 4 in all three builds" is a result a reader can rebuild.
4. **Keep a stricter build in the table.** Build C exists to kill the obvious objection: if more escaping were the fix, C would score better than A everywhere. It scores better in one cell, because the failing cells were never about how much you escape.

The decision point is step 1. The test that tells you your check is wrong: run it against a page that only ever puts values in HTML text and in double-quoted attributes. Builds A, C and B all score 16 of 16 on that page, which is how a broken escaper passes review, and it is the reason the four contexts have to be in the same run rather than in four different tests.

## What this does not prove

It does not prove any of these payloads executes in a browser. ACCEPTED is a statement about the rendered output as a consumer parses it: a tag the page did not write, a literal that ends early, a parameter the link did not have. Whether a given browser then runs it depends on a CSP, on the element the attribute sits on, and on the rest of the page, none of which is in this rig. It does not cover unquoted attributes, which would add cells and would move the `attr_value` row that currently does not move. And the payload set is four, chosen to hit one grammar each: a fifth payload aimed at the same grammar would add cells without adding information.
