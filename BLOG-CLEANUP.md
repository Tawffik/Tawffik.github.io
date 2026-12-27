# Blog cleanup 2026-12-27

Owner go-ahead 2026-12-27 to process/edit/test this repo. No files deleted;
private/internal/draft/template/receipts pages replaced with noindex archived
stubs (paths kept, content removed from public tree; git history retains it).

## Counters before -> after (same definitions)
- Sitemap URLs: 126 loc -> 129 loc, /about/ missing -> present, brand present -> absent, lastmod absent -> 2026-12-27
- Writing posts: 61 -> 61 (manifest check OK: 61 entries/sources/rendered)
- Home stat: 5 research posts -> 61 writing pieces (7 flagship + 54 notes)
- Skill count: 333 claimed vs 549 category sum -> 549 everywhere checked
- RSS: /writing/feed.xml only, undiscoverable -> /feed.xml copy (61 items) + autodiscovery/footer on main pages
- Private brand page: live+in sitemap -> noindex stub, out of sitemap
- Internal link check (href=/..., query stripped): 57 broken all in knowledge/404.html -> 0 after stub fix
- Writing search/series filter: absent -> client-side search + 5 series
- CyberOS bridge: absent -> home timeline + Work selected-work card (v1.2.0, 297 tests)
- Identity: unexplained -> About footer explains Tawfik Soliman / ZeroTrack_ / Tawffik / @Nx01_Eg

## Tests
- python3 writing/check_manifest.py -> OK 61/61/61
- feed.xml + writing/feed.xml parse, 61 items each
- internal href existence check -> 0 broken

## Not done / owner decisions
- Deletion of archived stubs, old web-api-pentest-portfolio redirect (separate repo)
- LinkedIn URL unknown, not invented
- Mobile 360px visual check not done in this lane
