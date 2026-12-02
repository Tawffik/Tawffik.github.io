#!/bin/sh
# Live check for /about/ and /cv/. Exit 1 on any failure. Run after every push (wait ~90s for Pages).
B=${1:-https://tawffik.github.io}; F=0
bad(){ echo "FAIL: $1"; F=1; }
for p in /about/ /cv/; do
  c=$(curl -s -o /tmp/chk.html -w '%{http_code}' "$B$p"); [ "$c" = 200 ] || bad "$p http $c"
  for t in 'og:title' 'og:description' 'og:image' 'rel="canonical"' 'name="description"'; do grep -q "$t" /tmp/chk.html || bad "$p missing $t"; done
  grep -o 'href="[^"#]*"' /tmp/chk.html | sed 's/href="//;s/"$//' | grep -v '^mailto:' | while read -r h; do
    case "$h" in http*) u=$h;; /*) u=$B$h;; *) u=$B$p$h;; esac
    s=$(curl -s -o /dev/null -w '%{http_code}' -L "$u"); [ "$s" = 200 ] || echo "FAIL: $p link $h -> $s"
  done | grep FAIL && F=1
done
grep -q 'tawfik-soliman-cv.pdf' /tmp/chk.html || bad "/cv/ has no PDF link"
curl -s -o /tmp/chk.pdf "$B/cv/tawfik-soliman-cv.pdf"
pdfinfo /tmp/chk.pdf | grep -q 'Pages: *1$' || bad "PDF not 1 page"
pdfinfo /tmp/chk.pdf | grep -qi 'HeadlessChrome' && bad "PDF metadata leaks HeadlessChrome"
pdftotext /tmp/chk.pdf - | grep -Eqi '\+20|[0-9]{10,}|2003' && bad "PDF may contain phone/birthday"
[ $F = 0 ] && echo "ALL OK"; exit $F
