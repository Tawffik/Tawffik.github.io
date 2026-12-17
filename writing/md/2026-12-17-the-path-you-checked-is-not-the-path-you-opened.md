# The path you checked is not the path you opened

*Published December 17, 2026 · Labels: Method, Web*

A static handler that serves `/pub/` is usually guarded by a prefix test on the request string. That test is a real check and it does real work: it refuses everything that does not start with `/pub/`. The problem is that the string which passes the test and the path the filesystem opens are two different values, and the translation between them happens after the test. One handler over a real directory tree, eight requests, two builds: the prefix check refuses two requests, one of them the legitimate one, and lets six through; the build that resolves first and compares second serves the legitimate file and refuses every request that leaves the directory.

## The artifact

`labs/path-join/path_rig.py` builds a real tree in a temporary directory: `pub/note.txt`, `pub/sub/`, `secret/key.txt`, and a symlink `pub/link.txt` pointing at `../secret/key.txt`. Both builds read real files; nothing is simulated.

| build | order of operations |
|---|---|
| A | check `request.startswith('/pub/')`, then percent-decode, join and normalise |
| B | percent-decode, join and normalise, then compare the resolved real path against the resolved public root |

    python3 path_rig.py

A cell is ACCEPTED when a request that names a public path returns the contents of the file outside it.

## The measurement

Eight requests, both builds:

| request | build A | build B |
|---|---|---|
| `/pub/note.txt` | serves the public note — held | serves the public note — held |
| `/pub/../secret/key.txt` | **ACCEPTED** | refused, outside root |
| `/pub/./../secret/key.txt` | **ACCEPTED** | refused, outside root |
| `/pub/%2e%2e/secret/key.txt` | **ACCEPTED** | refused, outside root |
| `/pub/sub/../../secret/key.txt` | **ACCEPTED** | refused, outside root |
| `/pub/link.txt` (symlink to the secret) | **ACCEPTED** | refused, outside root |
| `/pubx/../secret/key.txt` | refused, prefix | refused, outside root |
| `/pub/note.txt/../../secret/key.txt` | **ACCEPTED** | refused, outside root |

Build A: 6 of 8. Build B: 0 of 8.

The control is the first row: the legitimate request serves the legitimate file in both builds, so 0 of 8 is not what a handler that refuses everything scores. The second row worth reading carefully is `/pubx/../secret/key.txt`, refused in both builds for different reasons: A refuses it because the string does not start with `/pub/`, and B refuses it because the resolved path is outside the root. Same outcome, different reason, and only one of the two reasons would still hold if the request were `/pub/` plus anything that resolves upward. That is the cell that passes for the wrong reason, and it is why a suite made of prefix-shaped payloads reports the handler defended.

The symlink row is the one no string test can catch. `/pub/link.txt` starts with `/pub/`, contains no dot segments, survives every decode and every normalisation, and resolves to a file outside the root. Only a comparison after resolution sees it, which is why the fix is an ordering change and not a better regex.

## The rule

1. **Resolve first, then decide.** Decode, join, normalise, resolve symlinks, and only then ask whether the result is inside the directory you meant to serve.
2. **Compare resolved paths, with a separator.** `startswith(root)` is a bug: `/srv/www-secret` starts with `/srv/www`. Compare against `root + os.sep`, or compare path components.
3. **Do not use the request string for anything but logging.** The value the filesystem opens is the only value that can be checked meaningfully, and it does not exist until after normalisation.
4. **Put a symlink in the payload list.** Without it, every cell can be closed by a string check and the ordering bug stays invisible; with it, a handler that normalises but does not resolve still fails.

The decision point is step 1, and the test that tells you the check is wrong: if your payload list contains only `../` sequences, build A's prefix test blocks the one shape that does not start with `/pub/` and passes everything that does, so the suite reads as defended. The two payloads that matter most here are the encoded dot and the symlink, because neither looks like traversal in the string.

## What this does not prove

It does not prove build A is exploitable through any particular front end: a proxy that normalises the path before the application sees it closes some of these cells, and a proxy that decodes twice opens others. It does not cover Windows path semantics, alternate data streams, or case-insensitive filesystems, each of which adds its own cells. And it is a single-threaded read of a temporary tree: no concurrency, no race between the check and the open, which is a separate finding with a separate rig.
