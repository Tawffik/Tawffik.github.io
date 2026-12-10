# Tawffik.github.io
Personal landing page: web &amp; API security portfolio, Zero Track blog, selected public work.

## Runbook: About and CV
After any change to /about/, /cv/ or the CV PDF, wait ~90s and run `scripts/check-about-cv.sh`. It checks status, share-preview tags, link health, the PDF link, 1-page PDF, clean metadata, no phone or birth year. Also test phone and desktop in a real browser.

## How a change gets pushed

- **The script.** This repository has none. The push route is `scripts/land.py` in `Tawffik/bounty-targets`, run by the landing lane.
- **The credential.** The landing lane's box holds the git credential helper (`GIT_ASKPASS`). A working lane here has none, so it does not push and does not go looking for a token.
- **The command.** `git format-patch <base>..HEAD --binary -o /tmp/patches`, then hand the landing lane the patches with the base sha they were cut from.
- **Reach before the first commit.** `git ls-remote https://github.com/Tawffik/Tawffik.github.io.git` answers, and the report says so. If it asks for a username, say that in the first report: on 2026-12-10 a lane produced ten commits that never left its clone and nothing failed, because nothing ever tried.
