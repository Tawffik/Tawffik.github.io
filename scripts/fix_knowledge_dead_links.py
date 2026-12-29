#!/usr/bin/env python3
"""Fix knowledge dead links left by PR #6 delete-candidates removal.

The 7 deleted pages were still linked from the MkDocs nav of all 47
knowledge pages (350 broken internal links, 186 on indexable pages).
Writeup duplicates now point at their flagship Writing versions (the
redirect targets content_quality.py intended); the other four deleted
pages are removed from nav, unwrapped in content, and dropped from
prev/next link tags. Idempotent: a second run changes nothing.
"""
import glob
import re
import sys

REWRITE = {
    "report-integrity-gate/": "/writing/gating-ai-security-agents-report-integrity/",
    "contract-ci-negative-tests/": "/writing/zero-budget-contract-ci-negative-tests/",
    "aixcc-postmortem/": "/writing/aixcc-143-hours-autonomous-hacking-report-integrity/",
}
REMOVE = ("brand/", "design-standard/", "external-library/", "knowledge-notes/")


def fix(html):
    stats = {"rewritten": 0, "nav_removed": 0, "unwrapped": 0, "link_removed": 0}
    for dead, target in REWRITE.items():
        html, n = re.subn(r'href="[^"]*' + re.escape(dead) + r'"',
                          f'href="{target}"', html)
        stats["rewritten"] += n
    for dead in REMOVE:
        # nav item: <li class="md-nav__item"> ... <a href="...dead/"> ... </li>
        html, n = re.subn(
            r'<li class="md-nav__item">\s*<a href="[^"]*' + re.escape(dead)
            + r'" class="md-nav__link">.*?</a>\s*</li>',
            "", html, flags=re.S)
        stats["nav_removed"] += n
        # prev/next <link> tags
        html, n = re.subn(r'<link rel="(?:prev|next)" href="[^"]*'
                          + re.escape(dead) + r'">\s*', "", html)
        stats["link_removed"] += n
        # remaining content anchors: unwrap, keep text
        html, n = re.subn(r'<a [^>]*href="[^"]*' + re.escape(dead)
                          + r'"[^>]*>(.*?)</a>', r"\1", html, flags=re.S)
        stats["unwrapped"] += n
    return html, stats


def main():
    total = {"rewritten": 0, "nav_removed": 0, "unwrapped": 0, "link_removed": 0}
    changed = 0
    for path in sorted(glob.glob("knowledge/**/*.html", recursive=True)):
        html = open(path).read()
        new, stats = fix(html)
        if new != html:
            open(path, "w").write(new)
            changed += 1
            for k in total:
                total[k] += stats[k]
    print(f"files changed: {changed}, {total}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
