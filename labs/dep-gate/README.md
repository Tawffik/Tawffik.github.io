# dep-gate

A dependency advisory check in three passes over a corpus where every class is
exact, so detection and false positives can be read separately.

    python3 dep_gate.py

Corpus: 8 advisories, 200 dependencies. 48 vulnerable versions (strictly below
the fixed version), 48 patched (at or above it, including one double-digit
patch and one minor bump), 48 lookalike package names (`alpha-cli` against an
advisory for `alpha`), 56 unrelated.

## The recorded run

    8 advisories, 200 dependencies
      v1 string compare      flagged 48 of 48 vulnerable   false positives 29 of 152   missed  0
      v2 tuple compare       flagged 48 of 48 vulnerable   false positives  0 of 152   missed  0
      v3 ecosystem + tuple   flagged 48 of 48 vulnerable   false positives  0 of 152   missed  0

v1 flags every vulnerable dependency and also 29 of the 152 that are fine
(19.1%), because `"2.9.10" < "2.9.4"` is true as a string. v2 compares version
tuples and both columns go clean.

v3 adds an ecosystem check and changes nothing on this corpus, which is worth
recording: the fix that mattered was the comparison, not the extra field. On a
corpus with the same package name in two ecosystems it would matter; here it
does not, and saying so is cheaper than implying it helped.
