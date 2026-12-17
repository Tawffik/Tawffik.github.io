#!/bin/sh
# Build the same program twice and count what survives stripping.
set -e
gcc -O0 -g -o prog-debug prog.c
cp prog-debug prog-stripped
strip prog-stripped
for f in prog-debug prog-stripped; do
    echo "== $f"
    echo "   symbols:   $(nm "$f" 2>/dev/null | wc -l)"
    echo "   functions: $(nm "$f" 2>/dev/null | grep -c ' T ' || true)"
    echo "   strings:   $(strings -a "$f" | wc -l)"
    echo "   fixture strings present:"
    for s in zt-fixture-banner-string LICENCE-EXPECTED-VALUE-7f3a parse_token verify_license channel=stable prog.c; do
        if strings -a "$f" | grep -qx "$s"; then echo "     yes  $s"; else echo "     no   $s"; fi
    done
    echo "   size:      $(stat -c%s "$f") bytes"
done
