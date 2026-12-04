#!/usr/bin/env python3
"""ZeroTrack finding-cover system.

One deterministic template family. Every cover is generated from a record in
findings.json: nothing is placed by hand, and the same record always produces
the same bytes. Three formats come out of the same source data:

  card    600x440    the Writing card cover slot on the site (150x110 at 1x)
  header 1600x560    the post header band
  social 1200x630    the link preview

Each format renders in both themes.

Design rules the generator enforces:
  - severity is the only colour in the plate, and it is always a filled block,
    never a dot or a border;
  - every value printed is a field of the record, so a cover cannot claim
    anything the record does not say;
  - a record with no severity renders as an empty scale, not a guess.

Usage:  python3 gen.py            # writes out/*.svg and out/*.png
        python3 gen.py --svg      # SVG only
"""
import json
import os
import subprocess
import sys

from PIL import ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
FONTS = os.environ.get("ZT_FONT_DIR", os.path.join(HERE, "fonts"))
INTER = os.path.join(FONTS, "Inter")
PLEX_R = os.path.join(FONTS, "IBMPlexMono-Regular.ttf")

# ---------------------------------------------------------------- palettes
DARK = {
    "bg": "#08090A", "panel": "#0C0D0F", "line": "#1F2125", "rule": "#2A2E33",
    "text": "#F2F3F5", "muted": "#A6ABB2", "faint": "#6C727A",
    "cat1": "#5C6B78", "cat2": "#7A6A55",
    "accent": "#FF6B35", "p1": "#F2788A", "p2": "#FF6B35", "p3": "#FFC53D",
    "p4": "#8FB3C7", "none": "#3A3F45", "ok": "#3DD68C", "onblock": "#0B0C0E",
}
LIGHT = {
    "bg": "#FAFAF7", "panel": "#FFFFFF", "line": "#E3E0D8", "rule": "#D2CEC2",
    "text": "#15171A", "muted": "#5B6068", "faint": "#8A8F96",
    "cat1": "#7D8A94", "cat2": "#9A8A72",
    "accent": "#C2410C", "p1": "#B4233E", "p2": "#C2410C", "p3": "#9A6700",
    "p4": "#3C6273", "none": "#C9C5BA", "ok": "#17744A", "onblock": "#FFFFFF",
}

SEV_KEY = {"1": "p1", "2": "p2", "3": "p3", "4": "p4", "0": "none"}
SANS = 'Inter, "Helvetica Neue", Arial, sans-serif'
MONO = '"IBM Plex Mono", ui-monospace, "SF Mono", Menlo, monospace'


# ---------------------------------------------------------------- measuring
_fc = {}


def _font(size, weight):
    k = (size, weight)
    if k not in _fc:
        f = ImageFont.truetype(INTER, size)
        f.set_variation_by_axes([14, weight])
        _fc[k] = f
    return _fc[k]


def text_w(s, size, weight=400, mono=False, tracking=0.0):
    f = ImageFont.truetype(PLEX_R, size) if mono else _font(size, weight)
    w = f.getlength(s)
    if tracking and len(s) > 1:
        w += tracking * size * (len(s) - 1)
    return w


def wrap(s, max_w, size, weight=400, mono=False, tracking=0.0):
    lines, cur = [], ""
    for word in s.split():
        t = (cur + " " + word).strip()
        if not cur or text_w(t, size, weight, mono, tracking) <= max_w:
            cur = t
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit(s, max_w, size, weight=400, mono=False, tracking=0.0, floor=9):
    while size > floor and max(
            text_w(w, size, weight, mono, tracking) for w in s.split()) > max_w:
        size -= 1
    return size


def tblock(s, max_w, max_lines, max_size, min_size, weight=600,
           tracking=-0.035):
    """Largest size at which the title fits max_lines, else the smallest that
    fits and an ellipsis on the last line. A title is never cut mid-word."""
    size = max_size
    while size > min_size and len(wrap(s, max_w, size, weight, False,
                                       tracking)) > max_lines:
        size -= 1
    lines = wrap(s, max_w, size, weight, False, tracking)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        last = lines[-1]
        while last and text_w(last + "\u2026", size, weight, False,
                              tracking) > max_w:
            last = last.rsplit(" ", 1)[0] if " " in last else last[:-1]
        lines[-1] = last.rstrip(",.;: ") + "\u2026"
    return size, lines


# ---------------------------------------------------------------- primitives
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def txt(x, y, s, size, fill, weight=400, mono=False, tracking=0.0, anchor=None):
    fam = MONO if mono else SANS
    a = f' text-anchor="{anchor}"' if anchor else ""
    ls = f' letter-spacing="{tracking * size:.3f}"' if tracking else ""
    return (f'<text x="{x:.2f}" y="{y:.2f}" font-family=\'{fam}\' '
            f'font-size="{size}" font-weight="{weight}" fill="{fill}"{ls}{a}>'
            f'{esc(s)}</text>')


def stack(x, y, items, size, fill, lh, weight=400, mono=False, tracking=0.0):
    return "".join(txt(x, y + i * size * lh, ln, size, fill, weight, mono,
                       tracking) for i, ln in enumerate(items))


def rect(x, y, w, h, fill="none", stroke=None, sw=1, rx=0):
    st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return (f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" '
            f'rx="{rx}" fill="{fill}"{st}/>')


def hline(x1, x2, y, color, sw=1):
    return (f'<line x1="{x1:.2f}" y1="{y:.2f}" x2="{x2:.2f}" y2="{y:.2f}" '
            f'stroke="{color}" stroke-width="{sw}"/>')


def vline(x, y1, y2, color, sw=1):
    return (f'<line x1="{x:.2f}" y1="{y1:.2f}" x2="{x:.2f}" y2="{y2:.2f}" '
            f'stroke="{color}" stroke-width="{sw}"/>')


# ---------------------------------------------------------------- pieces
def mark(x, y, size, c):
    """ZeroTrack_ wordmark: mono semibold, accent underscore."""
    lead = text_w("ZeroTrack", size, mono=True, tracking=0.01)
    return (txt(x, y, "ZeroTrack", size, c["text"], 500, mono=True,
                tracking=0.01)
            + txt(x + lead, y, "_", size, c["accent"], 500, mono=True))


def sev_block(x, y, rec, c, h=26, size=12):
    """Filled severity block: the plate's only solid colour."""
    sev = rec["severity"]
    col = c[SEV_KEY[sev["level"]]]
    label = sev["label"]
    rated = sev["level"] not in ("0", 0)
    pad = 11
    w = pad * 2 + text_w(label, size, mono=True, tracking=0.1)
    body = [rect(x, y, w, h, fill=col if rated else "none",
                 stroke=None if rated else c["rule"], sw=1, rx=1)]
    body.append(txt(x + pad, y + h / 2 + size * 0.36, label, size,
                    c["onblock"] if rated else c["faint"], 500, mono=True,
                    tracking=0.1))
    return "".join(body), w


def scale(x, y, level, c, cell=26, gap=5, h=6):
    """Five-cell severity scale. Empty for an unrated record."""
    n = int(level) if str(level).isdigit() else 0
    out = []
    for i in range(1, 6):
        on = i <= n
        out.append(rect(x + (i - 1) * (cell + gap), y, cell, h,
                        fill=c[SEV_KEY[str(i)]] if on else "none",
                        stroke=None if on else c["rule"], sw=1))
    return "".join(out)


def rail(x, y, right_x, rec, c, size=10):
    return (txt(x, y, rec["kicker"], size, c["accent"], 500, mono=True,
                tracking=0.2)
            + txt(right_x, y, rec["id"], size, c["faint"], 400, mono=True,
                  tracking=0.14, anchor="end"))


def plate(w, h, inset, c, tab_color, tab_h=3):
    """Hairline frame, corner ticks and a severity tab across the top."""
    out = [rect(inset, inset, w - 2 * inset, h - 2 * inset, "none", c["line"]),
           rect(inset, inset, w - 2 * inset, tab_h, fill=tab_color)]
    t = 8
    for (cx, cy, dx, dy) in ((inset, inset, 1, 1), (w - inset, inset, -1, 1),
                             (inset, h - inset, 1, -1),
                             (w - inset, h - inset, -1, -1)):
        out.append(hline(cx, cx + dx * t, cy, c["rule"]))
        out.append(vline(cx, cy, cy + dy * t, c["rule"]))
    return "".join(out)


def field_stack(x, y, w, rows, c, row_h, label=9.5, val=13.5):
    out, yy = [], y
    for i, (lab, value) in enumerate(rows):
        out.append(txt(x, yy, lab, label, c["faint"], 500, mono=True,
                       tracking=0.18))
        out.append(txt(x, yy + 22, value, val, c["text"], 400, mono=True))
        if i < len(rows) - 1:
            out.append(hline(x, x + w, yy + row_h - 19, c["line"]))
        yy += row_h
    return "".join(out)


def tab_color(rec, c):
    """Severity sets the tab. A record that carries no severity may still name
    a category tone, which is deliberately desaturated so it cannot read as a
    rating at a glance."""
    if rec.get("tab"):
        return c[rec["tab"]]
    return c[SEV_KEY[rec["severity"]["level"]]]


# ---------------------------------------------------------------- formats
def cover_card(rec, c):
    """600x440. Shown at 150x110 on the site, so it is built for that size:
    the severity tab, the title block and the scale are the only things that
    can read, and everything set below 11px is dropped rather than smeared.
    The claim lives in the header and social sizes, where it has room."""
    W, H, M = 600, 440, 22
    iw = W - 2 * M - 24
    o = [rect(0, 0, W, H, c["bg"]),
         plate(W, H, M, c, tab_color(rec, c), tab_h=6)]
    o.append(rail(M + 12, M + 30, W - M - 12, rec, c, 10.5))
    o.append(hline(M + 12, W - M - 12, M + 44, c["line"]))

    sb, sw = sev_block(M + 12, M + 60, rec, c, h=24, size=11.5)
    o.append(sb)
    o.append(txt(M + 12 + sw + 12, M + 60 + 16, rec["class"], 9.5, c["muted"],
                 500, mono=True, tracking=0.16))

    size, tl = tblock(rec["title"], iw, 5, 44, 16)
    band_top = M + 116
    band_bot = H - M - 44 - 46
    while size > 15 and len(tl) * size * 1.05 > (band_bot - band_top) - 10:
        size -= 1
        size, tl = tblock(rec["title"], iw, 5, size, 15)
    th = len(tl) * size * 1.05
    ty = band_top + (band_bot - band_top - th) / 2 + size * 0.78
    o.append(stack(M + 12, ty, tl, size, c["text"], 1.05, 600, tracking=-0.035))

    sy = H - M - 44 - 40
    o.append(txt(M + 12, sy, "SEVERITY", 9.5, c["faint"], 500, mono=True,
                 tracking=0.18))
    o.append(scale(M + 12, sy + 10, rec["severity"]["level"], c,
                   cell=30, gap=6, h=7))
    o.append(txt(M + 12 + 5 * 36 + 12, sy + 17, rec["severity"]["note"], 10.5,
                 c["muted"], 400, mono=True))

    o.append(hline(M + 12, W - M - 12, H - M - 44, c["line"]))
    o.append(txt(M + 12, H - M - 22, rec["target"], 11, c["muted"], 400,
                 mono=True))
    o.append(mark(W - M - 12 - text_w("ZeroTrack_", 11.5, mono=True,
                                      tracking=0.01), H - M - 22, 11.5, c))
    return W, H, "".join(o)


def cover_header(rec, c):
    """1600x560. Left: the finding. Right: its record, as a specimen label."""
    W, H, M = 1600, 560, 40
    split = 976
    lw = split - M - 60
    o = [rect(0, 0, W, H, c["bg"]), plate(W, H, M, c, tab_color(rec, c))]
    o.append(rail(M + 16, M + 32, split - 56, rec, c, 10.5))
    o.append(hline(M + 16, split - 56, M + 48, c["line"]))
    o.append(vline(split, M + 18, H - M - 18, c["line"]))

    sb, sw = sev_block(M + 16, M + 70, rec, c, h=26, size=12)
    o.append(sb)
    o.append(txt(M + 16 + sw + 14, M + 70 + 17, rec["class"], 10, c["muted"],
                 500, mono=True, tracking=0.16))

    size, tl = tblock(rec["title"], lw, 4, 58, 30)
    ty = M + 160
    o.append(stack(M + 16, ty, tl, size, c["text"], 1.04, 600, tracking=-0.035))

    cy = ty + len(tl) * size * 1.04 + 30
    cl = wrap(rec["claim"], lw - 26, 17, mono=True)[:3]
    o.append(rect(M + 16, cy - 15, 2, len(cl) * 17 * 1.55, c["accent"]))
    o.append(stack(M + 34, cy, cl, 17, c["muted"], 1.55, mono=True))

    o.append(mark(M + 16, H - M - 24, 14, c))
    o.append(txt(split - 56, H - M - 24, rec["date"], 10, c["faint"], 400,
                 mono=True, tracking=0.16, anchor="end"))

    rx = split + 44
    rw = W - M - 16 - rx
    rows = [("TARGET", rec["target"]), ("CLASS", rec["class"]),
            ("STATUS", rec["status"]), ("DATE", rec["date"])]
    o.append(field_stack(rx, M + 30, rw, rows, c, row_h=88))
    sy = M + 30 + 4 * 88 + 16
    o.append(txt(rx, sy, "SEVERITY", 9.5, c["faint"], 500, mono=True,
                 tracking=0.18))
    o.append(scale(rx, sy + 12, rec["severity"]["level"], c, cell=30, gap=6,
                   h=7))
    o.append(txt(rx + 5 * 36 + 12, sy + 19, rec["severity"]["note"], 11,
                 c["muted"], 400, mono=True))
    return W, H, "".join(o)


def cover_social(rec, c):
    """1200x630. The link preview: same plate, room for the claim."""
    W, H, M = 1200, 630, 52
    iw = W - 2 * M - 32
    o = [rect(0, 0, W, H, c["bg"]), plate(W, H, M, c, tab_color(rec, c))]
    o.append(rail(M + 16, M + 34, W - M - 16, rec, c, 10.5))
    o.append(hline(M + 16, W - M - 16, M + 50, c["line"]))

    sb, sw = sev_block(M + 16, M + 74, rec, c, h=26, size=12)
    o.append(sb)
    o.append(txt(M + 16 + sw + 14, M + 74 + 17, rec["class"], 10, c["muted"],
                 500, mono=True, tracking=0.16))

    size, tl = tblock(rec["title"], iw, 4, 64, 32)
    ty = M + 166
    o.append(stack(M + 16, ty, tl, size, c["text"], 1.04, 600, tracking=-0.035))

    cy = ty + len(tl) * size * 1.04 + 30
    cl = wrap(rec["claim"], iw - 26, 18, mono=True)[:3]
    o.append(rect(M + 16, cy - 16, 2, len(cl) * 18 * 1.55, c["accent"]))
    o.append(stack(M + 34, cy, cl, 18, c["muted"], 1.55, mono=True))

    by = H - M - 58
    o.append(hline(M + 16, W - M - 16, by - 34, c["line"]))
    o.append(txt(M + 16, by, "TARGET", 9.5, c["faint"], 500, mono=True,
                 tracking=0.18))
    o.append(txt(M + 16, by + 22, rec["target"], 13, c["text"], 400, mono=True))
    o.append(vline(M + 340, by - 16, by + 30, c["line"]))
    o.append(txt(M + 364, by, "STATUS", 9.5, c["faint"], 500, mono=True,
                 tracking=0.18))
    o.append(txt(M + 364, by + 22, rec["status"], 13, c["text"], 400, mono=True))
    o.append(vline(M + 700, by - 16, by + 30, c["line"]))
    o.append(txt(M + 724, by, "SEVERITY", 9.5, c["faint"], 500, mono=True,
                 tracking=0.18))
    o.append(scale(M + 724, by + 12, rec["severity"]["level"], c,
                   cell=30, gap=6, h=7))
    o.append(mark(W - M - 16 - text_w("ZeroTrack_", 14, mono=True,
                                      tracking=0.01), by + 22, 14, c))
    return W, H, "".join(o)


FORMATS = {"card": cover_card, "header": cover_header, "social": cover_social}
SIZES = {"card": (600, 440), "header": (1600, 560), "social": (1200, 630)}


def svg(rec, fmt, theme):
    c = DARK if theme == "dark" else LIGHT
    w, h, body = FORMATS[fmt](rec, c)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" role="img" '
            f'aria-label="{esc(rec["title"])}"><title>{esc(rec["title"])}'
            f'</title>{body}</svg>')


def render_png(p_svg, p_png, w, h):
    subprocess.run([
        "google-chrome", "--headless", "--disable-gpu", "--hide-scrollbars",
        "--no-sandbox", "--force-device-scale-factor=1",
        f"--window-size={w},{h}", f"--screenshot={p_png}",
        "--virtual-time-budget=1200", "file://" + p_svg,
    ], capture_output=True, timeout=120)


def site_records(repo):
    """One record per Writing post, from the site's own manifest. A post that
    is also a finding record borrows that record's severity, status and
    kicker; every other post renders unrated, never a guessed severity."""
    man = json.load(open(os.path.join(repo, "writing", "releases.json")))
    with open(os.path.join(HERE, "records.json")) as f:
        known = {r["slug"]: r for r in json.load(f)}
    out = []
    for i, e in enumerate(man, 1):
        d = e["published"]
        rec = {
            "slug": e["slug"],
            "kicker": "WRITING \u00b7 " + e["cat"].upper(),
            "id": "ZT-%s-%s%s-%02d" % (d[:4], d[5:7], d[8:10], i),
            "class": e["cat"].upper(),
            "title": e["title"],
            "claim": e["excerpt"],
            "target": "tawffik.github.io/writing",
            "severity": {"level": "0", "label": "UNRATED", "note": "no rating"},
            "status": "PUBLISHED",
            "tab": "cat1" if e["cat"].upper() == "SECURITY RESEARCH" else "cat2",
            "date": d,
        }
        if e["slug"] in known:
            k = known[e["slug"]]
            for f in ("kicker", "id", "class", "severity", "status", "target"):
                rec[f] = k[f]
        out.append(rec)
    return out


def main():
    only_svg = "--svg" in sys.argv
    repo = None
    if "--site" in sys.argv:
        repo = sys.argv[sys.argv.index("--site") + 1]
        out_dir = os.path.abspath(os.path.join(repo, "assets", "covers"))
        recs = site_records(repo)
    else:
        out_dir = os.path.abspath(OUT)
        with open(os.path.join(HERE, "findings.json")) as f:
            recs = json.load(f)
    os.makedirs(out_dir, exist_ok=True)
    n = 0
    for rec in recs:
        for fmt in FORMATS:
            for theme in ("dark", "light"):
                name = f'{rec["slug"]}--{fmt}--{theme}'
                p_svg = os.path.join(out_dir, name + ".svg")
                with open(p_svg, "w") as f:
                    f.write(svg(rec, fmt, theme))
                n += 1
                if not only_svg:
                    w, h = SIZES[fmt]
                    render_png(p_svg, os.path.join(out_dir, name + ".png"), w, h)
    print(f"wrote {n} files to {out_dir}")


if __name__ == "__main__":
    main()
