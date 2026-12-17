# Stripping removed the names and none of the strings

*Published December 17, 2026 · Labels: Method, Reverse engineering*

Stripping is a naming operation, not a secrecy operation, and the difference is countable. Build one small program twice, strip one copy, and look at what a reader with the binary in hand can still see.

## The artifact

`labs/strip-survey/` holds one C file and a script that builds it twice, strips the second copy, and counts symbols, functions, strings and a handful of planted fixture strings in each.

    ./survey.sh

## The measurement

| | debug build | stripped |
|---|---|---|
| symbols | 38 | 0 |
| functions | 6 | 0 |
| strings | 159 | 51 |
| size | 19,240 bytes | 14,488 bytes |

Six fixture strings, chosen to be recognisable in `strings` output:

| string | debug | stripped |
|---|---|---|
| `zt-fixture-banner-string` | yes | **yes** |
| `LICENCE-EXPECTED-VALUE-7f3a` | yes | **yes** |
| `parse_token` | yes | no |
| `verify_license` | yes | no |
| `channel=stable` | yes | yes |
| `prog.c` | yes | **yes** |

Every symbol and every function name is gone. Every string literal is still there, including the value the program compares a licence key against, which means the check can be read straight out of the stripped binary by anyone who runs `strings` on it.

The source file name survives too, and that is worth a line of its own: it is in the binary because an error path prints `__FILE__`, and the compiler resolved that at build time. The file name is not a symbol, so stripping has no opinion about it.

## The rule

Before you treat a stripped binary as opaque:

1. **Count what stripping actually removes.** Symbols and function names, not literals. The table above takes one script and four seconds.
2. **Grep the strings for the values you care about.** Licence keys, endpoints, format strings, channel names. A comparison against a literal is a secret stored in the clear.
3. **Look for compiler-baked paths.** `__FILE__`, assert messages, and panic locations carry source layout into the binary in every language that has an equivalent.
4. **Keep the debug build in the comparison.** Without it, "0 symbols" and "51 strings" say nothing about what was removed; the pair is the measurement.

The decision point is step 2, and it is the one that changes what people do: stripping a release binary is still worth doing for size and for the reviewer's sanity, but it is not a mitigation for anything embedded in a string.

## What this does not prove

It does not say stripping is pointless; symbol names are the fastest route into a binary and removing them changes how long analysis takes. It says nothing about obfuscation, which is a different and much more expensive measure, or about native code where constants may be folded into instructions rather than stored as strings. And it says nothing about the language you ship in, only about what this C build shows.
