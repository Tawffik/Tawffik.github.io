#!/usr/bin/env python3
"""Guard: 8 key pages each carry exactly one valid JSON-LD block with @context/@type and canonical-matching url."""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGES = {
    "index.html": "https://tawffik.github.io/",
    "about/index.html": "https://tawffik.github.io/about/",
    "contact/index.html": "https://tawffik.github.io/contact/",
    "selected-work/index.html": "https://tawffik.github.io/selected-work/",
    "writing/index.html": "https://tawffik.github.io/writing/",
    "knowledge/index.html": "https://tawffik.github.io/knowledge/",
    "labs/index.html": "https://tawffik.github.io/labs/",
    "cv/index.html": "https://tawffik.github.io/cv/",
}

def urls(node):
    if isinstance(node, dict):
        if isinstance(node.get("url"), str):
            yield node["url"]
        for v in node.values():
            yield from urls(v)
    elif isinstance(node, list):
        for v in node:
            yield from urls(v)

failures = []
for rel, expected in PAGES.items():
    text = (ROOT / rel).read_text(encoding="utf-8")
    blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', text, re.S)
    if len(blocks) != 1:
        failures.append(f"{rel}: {len(blocks)} JSON-LD blocks, want 1")
        continue
    try:
        data = json.loads(blocks[0])
    except json.JSONDecodeError as e:
        failures.append(f"{rel}: invalid JSON: {e}")
        continue
    if data.get("@context") != "https://schema.org":
        failures.append(f"{rel}: @context != https://schema.org")
    if not (data.get("@type") or data.get("@graph")):
        failures.append(f"{rel}: missing @type/@graph")
    if expected not in set(urls(data)):
        failures.append(f"{rel}: expected url {expected} not in JSON-LD")

if failures:
    print("FAIL check_jsonld")
    for f in failures:
        print(" -", f)
    sys.exit(1)
print(f"PASS check_jsonld {len(PAGES)}/{len(PAGES)} key pages valid JSON-LD")
