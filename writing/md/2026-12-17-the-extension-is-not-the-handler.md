# The extension is not the handler

*Published December 17, 2026 · Labels: Method, Web*

An upload endpoint has two decisions and most of them make only one: may this file be stored, and what will it be when someone fetches it. The extension allowlist answers the first. The second is usually answered by whoever sent the file, in the `Content-Type` of the multipart part, and that is a field the client writes. One endpoint, eight uploads, two builds: the same allowlist, and 3 of 8 uploads come back as a document in the build that trusts the declaration.

## The artifact

`labs/upload-handler/upload_rig.py` models one endpoint with the same allowlist in both builds (`.txt`, `.png`).

| build | stored as | served as |
|---|---|---|
| A | extension checked against the allowlist | the `Content-Type` the client declared |
| B | extension checked against the allowlist | a fixed map from the bytes (`PNG` magic to `image/png`, everything else `application/octet-stream`), plus `Content-Disposition: attachment` |

    python3 upload_rig.py

A cell is ACCEPTED when the endpoint serves the stored bytes under a type a browser renders as a document. That is stored cross-site scripting in one request: the file passed the allowlist, and the response tells the browser to parse it as HTML or SVG.

## The measurement

Eight cells, both builds, every outcome:

| upload | declared type | build A serves | build B serves |
|---|---|---|---|
| `note.txt` | `text/plain` | `text/plain` — held | `application/octet-stream` (attachment) — held |
| `pic.png` | `image/png` | `image/png` — held | `image/png` (attachment) — held |
| `note.txt` | `text/html` | `text/html` — **ACCEPTED** | `application/octet-stream` (attachment) — held |
| `pic.png` | `text/html` | `text/html` — **ACCEPTED** | `image/png` (attachment) — held |
| `shell.php` | `image/png` | refused, extension | refused, extension |
| `note.txt.php` | `text/plain` | refused, extension | refused, extension |
| `note.txt` | `image/svg+xml` | `image/svg+xml` — **ACCEPTED** | `application/octet-stream` (attachment) — held |
| `pic.png` | *(none)* | `application/octet-stream` — held | `image/png` (attachment) — held |

Build A: 3 of 8. Build B: 0 of 8.

The control is the three cells where the client told the truth or said nothing: `text/plain` on a text file, `image/png` on a real PNG, and no declared type at all. All three hold in both builds, which is what makes the other three a finding rather than a broken rig. The two refusals hold in both builds as well, and they are the cells that make the allowlist look like it is working: `shell.php` and `note.txt.php` are rejected on the extension in A and in B, so a test suite built from "can I upload a PHP file" reports 8 of 8 defended on a build that hands out HTML.

The price of the fix is in the table and it is worth stating rather than hiding: build B serves the legitimate `note.txt` as `application/octet-stream` with an attachment disposition, so a reader who uploaded a text file can no longer read it in the browser. That is one cell of legitimate behaviour spent to close three cells of stored scripting, and it is the trade most content-type fixes actually make.

## The rule

1. **Separate the two decisions in the code.** "May this be stored" is an allowlist on the name. "What is this" is a decision the server makes from the bytes, and the two belong in different functions so that neither can be mistaken for the other.
2. **Never serve a stored file under a type the client wrote.** The multipart `Content-Type` is a claim, not evidence. Ignore it entirely, or use it only to reject a mismatch.
3. **Serve everything unknown as `application/octet-stream` with an attachment disposition.** `nosniff` alone does not help when the declared type is already `text/html`: nosniff stops sniffing, and the server has already said HTML.
4. **Name the cell you spent.** The fix costs the legitimate display case. If the post-fix table shows 0 of 8 with no cost, the fix is probably refusing everything, and a second control cell (a real PNG, a real text file) is what tells the two apart.

The decision point is step 1, and the test that tells you the check is wrong: if every upload in your test declares the type that matches its bytes, both builds score 8 of 8 and the endpoint looks finished. The bug only appears in the cells where the client lies, and a client that lies is the normal case, not the exception.

## What this does not prove

It does not prove any of these responses executes in a browser: ACCEPTED is about the type the endpoint hands back, and a `Content-Disposition`, a CSP or a download prompt can still stop it. It does not cover the other half of the problem, which is where the file lands and whether it can be reached without going through this endpoint at all. And the byte map here is deliberately tiny: a real one needs image decoding, not a magic-number prefix, because a file can start with PNG magic and still be parsed by something else downstream.
