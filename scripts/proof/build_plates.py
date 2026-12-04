#!/usr/bin/env python3
"""Render a proof plate into a report page from that page's own captured output.

The plate is a view of the capture, not a retelling of it:

  * every value it shows is extracted from a <pre> block already in the page;
  * the build fails if a value cannot be found in the capture, so the plate can
    never display evidence the page does not contain;
  * the relation between the two runs is computed by comparing the extracted
    values, not declared. If the runs do not differ where the case needs a
    difference (or do differ where it needs identity), the plate renders its
    INCONCLUSIVE state instead of a verdict.

Idempotent: the plate lives between <!-- pf:start --> and <!-- pf:end -->, and
re-running replaces that region.

  python3 scripts/proof/build_plates.py            # all reports with a proof.json
  python3 scripts/proof/build_plates.py --check    # exit 1 if any page is stale
"""
import hashlib
import html as htmllib
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
START, END = "<!-- pf:start -->", "<!-- pf:end -->"

PRE_RE = re.compile(r"<pre[^>]*>(.*?)</pre>", re.S)
SPAN_RE = re.compile(r'<span class="d[mpmc]">')
TAG_RE = re.compile(r"<[^>]+>")


def css_version():
    p = os.path.join(ROOT, "assets", "proof.css")
    with open(p, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()[:8]


def pre_blocks(page):
    """Each <pre> as cleaned lines, with diff spans separated into lines."""
    out = []
    for m in PRE_RE.finditer(page):
        inner = SPAN_RE.sub("\n", m.group(1))
        inner = TAG_RE.sub("", inner)
        text = htmllib.unescape(inner)
        lines = []
        for ln in text.split("\n"):
            ln = ln.replace("\u00a0", " ").rstrip()
            if not ln.strip():
                continue
            ln = re.sub(r"^\s*[+-]\s?", "", ln).strip()
            lines.append(ln)
        out.append(lines)
    return out


def pick(blocks, pre, line):
    try:
        return blocks[pre][line]
    except IndexError:
        raise SystemExit(f"proof: capture has no pre[{pre}] line[{line}]")


def panel_value(blocks, spec, field):
    """Return (pre_line_shown, value) for one panel, straight from the capture."""
    if "pre_text" in spec:
        raw = pick(blocks, spec["pre"], spec["line"])
        if spec["pre_text"] not in "\n".join(sum(blocks, [])):
            raise SystemExit(f"proof: pre_text {spec['pre_text']!r} not in capture")
        m = re.search(spec["value_regex"], raw)
        if not m:
            raise SystemExit(f"proof: value_regex missed in capture line {raw!r}")
        v = m.group(1)
        if "{v:,}" in spec.get("fmt", ""):
            v = int(v)
        return spec["pre_text"], spec.get("fmt", "{v}").format(v=v)
    raw = pick(blocks, spec["pre"], spec["line"])
    if "split_at" in spec:
        i = raw.find(spec["split_at"])
        if i < 0:
            raise SystemExit(f"proof: split_at {spec['split_at']!r} not in capture")
        head = raw[:i].rstrip().rstrip(",")
        if head and not head.endswith("{"):
            head += ","
        val = raw[i:].split("#")[0].rstrip()
        return head, val
    m = re.search(spec["value_regex"], raw)
    if not m:
        raise SystemExit(f"proof: value_regex missed in capture line {raw!r}")
    v = m.group(1)
    if "{v:,}" in spec.get("fmt", ""):
        v = int(v)
    return "", spec.get("fmt", "{v}").format(v=v)


def esc(s):
    return htmllib.escape(s, quote=False)


def render(page, spec, blocks):
    # request block
    req_pre = blocks[spec["request"]["pre"]]
    req_lines = []
    dim = set(spec["request"].get("dim", []))
    for n in spec["request"]["lines"]:
        ln = pick(blocks, spec["request"]["pre"], n)
        if ln not in req_pre:
            raise SystemExit("proof: request line not in capture")
        cls = ' class="dim"' if n in dim else ""
        req_lines.append(f"<span{cls}>{esc(ln)}</span>")
    st_pre = blocks[spec["request"].get("status_pre", spec["request"]["pre"])]
    m = re.search(r"HTTP/1\.\d (\d{3})", "\n".join(st_pre))
    if not m:
        raise SystemExit("proof: no status line in the request capture")
    status = m.group(1)

    # the check
    cmd = spec["check"]["line"]
    base = cmd.split("   as ")[0].strip()
    if base not in "\n".join(sum(blocks, [])):
        raise SystemExit(f"proof: check line {base!r} not in capture")
    panels, values = [], []
    for p in spec["check"]["panels"]:
        head, val = panel_value(blocks, p, spec["check"].get("field", ""))
        values.append(val)
        panels.append((p, head, val))

    rel_from = spec["check"].get("relation_from")
    cmp_line = None
    if rel_from:
        raw = pick(blocks, rel_from["pre"], rel_from["line"])
        m = re.search(rel_from["regex"], raw)
        if not m:
            raise SystemExit(f"proof: relation regex missed in {raw!r}")
        cmp_line = raw
        relation = ("identical" if rel_from["identical_if"] in m.group(1)
                    else "differs")
    else:
        relation = "differs" if values[0] != values[1] else "identical"
    expect = spec["check"]["expect"]
    state = "confirmed" if relation == expect else "none"
    field = spec["check"].get("field", "the compared value")
    verdict = spec["verdict"][state].format(
        field=field, v0=values[0], v1=values[1], rel=relation)

    out = [f'<section class="pf" data-rel="{relation}" data-state="{state}" '
           f'aria-label="Evidence plate: {esc(spec["kicker"])}">']
    out.append('<div class="pf-rail"><span class="pf-k">'
               f'{esc(spec["kicker"])}</span><span class="pf-n">'
               f'{esc(spec["note"])}</span></div>')
    out.append('<div class="pf-req"><div class="pf-lab">THE REQUEST</div>'
               f'<div class="pf-lines">{"".join(req_lines)}</div>'
               f'<div class="pf-st"><b>{status}</b>'
               f'<small>{esc(spec["request"]["status_note"])}</small></div></div>')

    out.append('<div class="pf-chk"><div class="pf-lab">'
               f'{esc(spec["check"]["title"])}</div>'
               f'<div class="pf-cmd">{esc(cmd)}</div><div class="pf-pair">')
    for p, head, val in panels:
        hit = " hit" if (p.get("hit") and state == "confirmed") else ""
        out.append(f'<div class="pf-pan{hit}"><div class="pf-ph">'
                   f'<span>{esc(p["label"])}</span>'
                   f'<span>{esc(str(p.get("status", status)))}</span></div>')
        if head:
            out.append(f'<div class="pf-pre">{esc(head)}</div>')
        out.append(f'<div class="pf-val">{esc(val)}</div>')
        note = ("same value in both runs" if state == "none"
                else p["note"].format(v=val, field=field))
        out.append(f'<div class="pf-note">{esc(note)}</div></div>')
    out.append("</div>")
    if cmp_line:
        out.append(f'<div class="pf-cmp m">{esc(cmp_line)}</div>')
    out.append("</div>")

    out.append(f'<div class="pf-vd" data-state="{state}">'
               f'<div class="pf-lab">VERDICT</div><p>{esc(verdict)}</p></div>')
    out.append(f'<p class="pf-ctl">{spec["control"]}</p>')
    out.append('<div class="pf-foot"><span class="pf-mark">ZeroTrack'
               '<i>_</i></span>'
               f'<span>{esc(spec["replay"])}</span></div></section>')
    return "".join(out)


def wire_css(page, ver):
    tag = f'<link rel="stylesheet" href="/assets/proof.css?v={ver}">'
    if "/assets/proof.css" in page:
        return re.sub(r'<link rel="stylesheet" href="/assets/proof\.css\?v=[0-9a-f]+">',
                      tag, page, count=1)
    if "</head>" in page:
        return page.replace("</head>", tag + "</head>", 1)
    return re.sub(r'(<link rel="stylesheet" href="/assets/polish\.css[^"]*">)',
                  r"\1" + tag, page, count=1)


def build_one(path, check_only=False):
    spec_path = os.path.join(os.path.dirname(path), "proof.json")
    spec = json.load(open(spec_path))
    page = open(path).read()
    orig = page
    blocks = pre_blocks(page)
    plate = render(page, spec, blocks)
    body = f"{START}\n{plate}\n{END}"
    # the anchor is authoritative: strip any previous plate, then place it there
    page = re.sub(r"\s*" + re.escape(START) + r".*?" + re.escape(END) + r"\s*",
                  "\n", page, count=1, flags=re.S)
    anchor = spec["anchor"]
    i = page.find(anchor)
    if i < 0:
        raise SystemExit(f"proof: anchor not found in {path}: {anchor[:50]!r}")
    i += len(anchor)
    new = page[:i] + "\n" + body + "\n" + page[i:]
    new = wire_css(new, css_version())
    rel = os.path.relpath(path, ROOT)
    changed = new != orig
    if check_only:
        if changed:
            print(f"stale: {rel}")
            return 1
        print(f"ok: {rel}")
        return 0
    if changed:
        open(path, "w").write(new)
    print(f"{'wrote' if changed else 'unchanged'}: {rel}")
    return 0


def main():
    check_only = "--check" in sys.argv
    paths = []
    for d in sorted(os.listdir(os.path.join(ROOT, "reports"))):
        p = os.path.join(ROOT, "reports", d, "index.html")
        if os.path.exists(os.path.join(ROOT, "reports", d, "proof.json")):
            paths.append(p)
    if not paths:
        raise SystemExit("proof: no reports with a proof.json")
    rc = 0
    for p in paths:
        rc |= build_one(p, check_only)
    sys.exit(rc)


if __name__ == "__main__":
    main()
