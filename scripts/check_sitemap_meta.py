#!/usr/bin/env python3
"""Every sitemap URL must carry description, canonical, OG and Twitter meta.

Run from repo root: python3 scripts/check_sitemap_meta.py
Exit 1 and list each indexed page missing a field. Known remainder
2026-12-29: 17 knowledge pages (fix after PR #10 merges, to avoid
colliding with its nav edits in the same files).
"""
import pathlib, re, sys
root = pathlib.Path(__file__).resolve().parent.parent
urls = re.findall(r"<loc>https://tawffik\.github\.io([^<]*)</loc>",
                  (root / "sitemap.xml").read_text())
need = [("desc", 'name="description"'), ("canonical", 'rel="canonical"'),
        ("og:title", "og:title"), ("og:image", "og:image"),
        ("twitter:card", "twitter:card")]
bad = []
for u in urls:
    p = root / ("index.html" if u == "/" else u.strip("/") + "/index.html")
    if not p.exists():
        bad.append((u, "missing file")); continue
    t = p.read_text(errors="ignore")
    miss = [k for k, pat in need if pat not in t]
    if miss: bad.append((u, ",".join(miss)))
for u, m in bad: print(u, m)
print(f"sitemap meta complete {len(urls)-len(bad)}/{len(urls)}")
sys.exit(1 if bad else 0)
