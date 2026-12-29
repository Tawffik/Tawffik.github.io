#!/usr/bin/env python3
"""Offers-door guard: contact page carries valid Person JSON-LD and its
og/twitter descriptions match the meta description (no stale positioning)."""
import json, re, sys
t = open("contact/index.html").read()
meta = re.search(r'name="description" content="([^"]+)"', t).group(1)
for prop in ("og:description", "twitter:description"):
    got = re.search(rf'(?:property|name)="{prop}" content="([^"]+)"', t).group(1)
    assert got == meta, f"{prop} stale: {got!r} != meta {meta!r}"
d = json.loads(re.search(r'application/ld\+json">(.*?)</script>', t).group(1))
assert d["@type"] == "Person" and d["name"] == "Tawfik Soliman"
assert d["sameAs"] == ["https://github.com/Tawffik", "https://x.com/Nx01_Eg"]
assert "email" not in d, "email stays obfuscated on the page; do not expose it"
print("contact JSON-LD + descriptions OK")
