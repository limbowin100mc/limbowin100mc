"""Draw the profile's animated SVGs in dark and light: boot-up hero, About Me card with a spinning
3D "sx", headings with a passing shine. Also writes the font subsets the status Action embeds.

Usage (from the repo root): python .github/scripts/draw.py .github/fonts .
Needs numpy, pillow and fonttools. Fonts: JetBrains Mono and Unbounded (SIL Open Font License).
"""
import base64
import io
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from fontTools import subset
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

FONTS, REPO = Path(sys.argv[1]), Path(sys.argv[2])
ASSETS = REPO / "assets"
MONO = FONTS / "JetBrainsMono.ttf"
UNB = FONTS / "Unbounded[wght].ttf"
CHARS = "".join(chr(c) for c in range(32, 127)) + "\u00b7"

THEMES = {
    "dark": dict(
        bg="#0d1117", bar="#161b22", border="#30363d", text="#e6edf3", dim="#7d8590",
        faint="#3b4048", shadow="#4b525c", hi="#ffffff", top="#e9ecef", bottom="#7d848d",
        kw="#7d8590", prop="#c9d1d9", str="#aab0b8", punct="#6e747d", track="#21262d",
        scan="#ffffff", scan_op="0.025", shine="#ffffff",
    ),
    "light": dict(
        bg="#ffffff", bar="#f6f8fa", border="#d0d7de", text="#1f2328", dim="#656d76",
        faint="#d0d7de", shadow="#b6bec8", hi="#000000", top="#1f2328", bottom="#8c959f",
        kw="#8c959f", prop="#424a53", str="#6e7781", punct="#8c959f", track="#eaeef2",
        scan="#000000", scan_op="0.018", shine="#ffffff",
    ),
}


# ---------- fonts ----------

def font_bytes(path, axes, chars=CHARS):
    f = TTFont(path)
    if axes:
        f = instancer.instantiateVariableFont(f, axes)
    opts = subset.Options()
    opts.layout_features = ["kern"]  # no code ligatures
    opts.flavor = "woff"
    sub = subset.Subsetter(opts)
    sub.populate(text=chars)
    sub.subset(f)
    buf = io.BytesIO()
    f.flavor = "woff"
    f.save(buf)
    return buf.getvalue()


def face(family, data, weight):
    b = base64.b64encode(data).decode()
    return (f"@font-face{{font-family:{family};font-weight:{weight};"
            f"src:url(data:font/woff;base64,{b}) format('woff')}}")


(ASSETS / "fonts").mkdir(parents=True, exist_ok=True)
MONO400 = font_bytes(MONO, {"wght": 400})
MONO700 = font_bytes(MONO, {"wght": 700})
UNB700 = font_bytes(UNB, {"wght": 700})
(ASSETS / "fonts" / "mono-400.woff").write_bytes(MONO400)
(ASSETS / "fonts" / "mono-700.woff").write_bytes(MONO700)
(ASSETS / "fonts" / "unbounded-700.woff").write_bytes(UNB700)
FACES = face("M", MONO400, 400) + face("M", MONO700, 700)


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


# ---------- boot-up hero ----------

ART = {
    "S": ["███████╗", "██╔════╝", "███████╗", "╚════██║", "███████║", "╚══════╝"],
    "X": ["██╗  ██╗", "╚██╗██╔╝", " ╚███╔╝ ", " ██╔██╗ ", "██╔╝ ██╗", "╚═╝  ╚═╝"],
    "E": ["███████╗", "██╔════╝", "█████╗  ", "██╔══╝  ", "███████╗", "╚══════╝"],
    "T": ["████████╗", "╚══██╔══╝", "   ██║   ", "   ██║   ", "   ██║   ", "   ╚═╝   "],
    "H": ["██╗  ██╗", "██║  ██║", "███████║", "██╔══██║", "██║  ██║", "╚═╝  ╚═╝"],
}


def art_rows(word):
    rows = [""] * 6
    for i, ch in enumerate(word):
        for r in range(6):
            rows[r] += ART[ch][r] + (" " if i < len(word) - 1 else "")
    return rows


def box_lines(ch, x0, y0, w, h, o=2.2):
    """Line segments for one double-line box character in a w*h cell."""
    x1, y1 = x0 + w, y0 + h
    cx, cy = x0 + w / 2, y0 + h / 2
    segs = {
        "═": [(x0, cy - o, x1, cy - o), (x0, cy + o, x1, cy + o)],
        "║": [(cx - o, y0, cx - o, y1), (cx + o, y0, cx + o, y1)],
        "╗": [(x0, cy - o, cx + o, cy - o), (cx + o, cy - o, cx + o, y1),
              (x0, cy + o, cx - o, cy + o), (cx - o, cy + o, cx - o, y1)],
        "╔": [(cx - o, cy - o, x1, cy - o), (cx - o, cy - o, cx - o, y1),
              (cx + o, cy + o, x1, cy + o), (cx + o, cy + o, cx + o, y1)],
        "╝": [(x0, cy + o, cx + o, cy + o), (cx + o, y0, cx + o, cy + o),
              (x0, cy - o, cx - o, cy - o), (cx - o, y0, cx - o, cy - o)],
        "╚": [(cx - o, cy + o, x1, cy + o), (cx - o, y0, cx - o, cy + o),
              (cx + o, cy - o, x1, cy - o), (cx + o, y0, cx + o, cy - o)],
    }
    return segs.get(ch, [])


def hero(t):
    W, H = 860, 330
    fs, cw, lh = 15, 9.0, 24
    X0 = 30
    el = []

    def text(x, y, s, fill, weight=400, cls="", style=""):
        c = f' class="{cls}"' if cls else ""
        st = f' style="{style}"' if style else ""
        return (f'<text x="{x:.1f}" y="{y}" fill="{fill}" font-weight="{weight}"{c}{st} '
                f'xml:space="preserve">{esc(s)}</text>')

    # ---- phase 1: the boot log ----
    log = []
    y = 76
    prompt = "~ $ "
    cmd = "npx sxseth --init"
    log.append(text(X0, y, prompt, t["dim"]))
    cx = X0 + len(prompt) * cw
    log.append(text(cx, y, cmd, t["text"], 700))
    n = len(cmd)
    type_s, type_d = 0.35, n * 0.042
    # a background-coloured cover slides off the command one character at a time; the cursor rides it
    log.append(f'<rect x="{cx:.1f}" y="{y - 15}" width="{n * cw + 2:.1f}" height="21" fill="{t["bg"]}" '
               f'style="animation:type {type_d:.2f}s steps({n}) {type_s}s both"/>')
    log.append(f'<rect class="cur1" x="{cx:.1f}" y="{y - 14}" width="{cw:.1f}" height="18" fill="{t["hi"]}" '
               f'style="animation:type {type_d:.2f}s steps({n}) {type_s}s both, gone 0.01s {type_s + type_d + 0.25:.2f}s both"/>')
    t0 = type_s + type_d + 0.2
    y += lh
    log.append(text(X0, y, "  booting sxseth v23.0.0 ...", t["dim"], cls="in", style=f"animation-delay:{t0:.2f}s"))
    mods = ["discord bots", "kick tools", "websites", "desktop apps"]
    for i, m in enumerate(mods):
        y += lh
        d = t0 + 0.25 + i * 0.15
        log.append(f'<g class="in" style="animation-delay:{d:.2f}s">'
                   + text(X0, y, "  [ OK ] ", t["hi"], 700)
                   + text(X0 + 9 * cw, y, f"{m:<16}ready", t["dim"]) + "</g>")
    y += lh
    bar_t = t0 + 0.25 + len(mods) * 0.15 + 0.1
    cells = 28
    bx = X0 + 2 * cw
    bar = [f'<g class="in" style="animation-delay:{bar_t:.2f}s">']
    for i in range(cells):
        bar.append(f'<rect x="{bx + i * 11:.1f}" y="{y - 12}" width="8" height="14" rx="1.5" fill="{t["track"]}"/>')
    for i in range(cells):
        bar.append(f'<rect class="in" x="{bx + i * 11:.1f}" y="{y - 12}" width="8" height="14" rx="1.5" '
                   f'fill="{t["hi"]}" style="animation-delay:{bar_t + 0.08 + i * 0.022:.2f}s;animation-duration:.05s"/>')
    pct_t = bar_t + 0.08 + cells * 0.022
    bar.append("</g>")
    log += bar
    log.append(text(bx + cells * 11 + 8, y, "100%", t["hi"], 700, cls="in", style=f"animation-delay:{pct_t:.2f}s"))
    y += lh
    log.append(text(X0, y, "  > launching profile", t["dim"], cls="in", style=f"animation-delay:{pct_t + 0.2:.2f}s"))
    clear_t = pct_t + 0.55
    el.append(f'<g class="log" style="animation:out .25s {clear_t:.2f}s both">' + "".join(log) + "</g>")

    # ---- phase 2: big block letters ----
    rows = art_rows("SXSETH")
    acw, ach = 11, 19
    aw = len(rows[0]) * acw
    ax, ay = (W - aw) / 2, 82
    art_t = clear_t + 0.2
    blocks, shadows, clip = [], [], []
    for r, row in enumerate(rows):
        rb, rs = [], []
        c = 0
        while c < len(row):
            if row[c] == "█":
                s = c
                while c < len(row) and row[c] == "█":
                    c += 1
                rect = (f'x="{ax + s * acw:.1f}" y="{ay + r * ach:.1f}" width="{(c - s) * acw + 0.4:.1f}" '
                        f'height="{ach + 0.4:.1f}"')
                rb.append(f"<rect {rect}/>")
                clip.append(f"<rect {rect}/>")
                continue
            for x1, y1, x2, y2 in box_lines(row[c], ax + c * acw, ay + r * ach, acw, ach):
                rs.append(f"M{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}")
            c += 1
        d = art_t + r * 0.07
        blocks.append(f'<g class="row" style="animation-delay:{d:.2f}s">{"".join(rb)}</g>')
        if rs:
            shadows.append(f'<path class="row" style="animation-delay:{d + 0.12:.2f}s" d="{"".join(rs)}"/>')
    art_h = 6 * ach
    el.append(f'<g fill="none" stroke="{t["shadow"]}" stroke-width="1.3" stroke-linecap="square">{"".join(shadows)}</g>')
    el.append(f'<g fill="url(#artg)">{"".join(blocks)}</g>')
    shine_t = art_t + 1.2
    el.append(f'<g clip-path="url(#artclip)"><g transform="translate({ax - 60:.1f} 0) skewX(-20) translate({-(ax - 60):.1f} 0)">'
              f'<rect x="{ax - 170:.1f}" y="{ay - 10}" width="110" height="{art_h + 20}" '
              f'fill="url(#shine)" style="animation:sweep 7s ease-in-out {shine_t:.2f}s infinite both"/></g></g>')

    tag = "developer  \u00b7  23  \u00b7  discord bots, sites & tools"
    tag_t = art_t + 0.6
    el.append(f'<text class="up" style="animation-delay:{tag_t:.2f}s" x="{W / 2}" y="{ay + art_h + 46}" '
              f'text-anchor="middle" fill="{t["dim"]}" font-size="15" xml:space="preserve">{esc(tag)}</text>')
    py = H - 30
    end_t = tag_t + 0.35
    el.append(f'<g class="in" style="animation-delay:{end_t:.2f}s">'
              + text(X0, py, "~ $ ", t["dim"])
              + f'<rect class="blink" x="{X0 + 4 * cw:.1f}" y="{py - 14}" width="{cw:.1f}" height="18" fill="{t["hi"]}"/>'
              + f'<text x="{W - X0}" y="{py}" text-anchor="end" fill="{t["faint"]}" font-size="13">github.com/limbowin100mc</text>'
              + "</g>")

    style = f"""{FACES}
text{{font-family:M,ui-monospace,Consolas,monospace;font-size:{fs}px;font-variant-ligatures:none}}
.in{{opacity:0;animation:in .18s ease both}}
.row{{opacity:0;animation:row .45s cubic-bezier(.2,.8,.2,1) both}}
.up{{opacity:0;animation:up .5s ease both}}
.blink{{animation:blink 1.05s steps(1) infinite}}
@keyframes in{{from{{opacity:0}}to{{opacity:1}}}}
@keyframes out{{from{{opacity:1}}to{{opacity:0}}}}
@keyframes gone{{to{{opacity:0}}}}
@keyframes type{{from{{transform:translateX(0)}}to{{transform:translateX({n * cw:.1f}px)}}}}
@keyframes row{{0%{{opacity:0;transform:translateX(-16px)}}55%{{opacity:1;transform:translateX(3px)}}100%{{opacity:1;transform:none}}}}
@keyframes up{{from{{opacity:0;transform:translateY(6px)}}to{{opacity:1;transform:none}}}}
@keyframes blink{{0%{{opacity:1}}50%{{opacity:0}}}}
@keyframes sweep{{0%{{transform:translateX(0)}}22%,100%{{transform:translateX({aw + 340:.0f}px)}}}}
@media (prefers-reduced-motion:reduce){{.log{{display:none}}.row,.up,.in{{animation:none;opacity:1}}}}"""
    scan = (f'<pattern id="scan" width="4" height="3" patternUnits="userSpaceOnUse">'
            f'<rect width="4" height="1" fill="{t["scan"]}" opacity="{t["scan_op"]}"/></pattern>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="sxseth: developer, 23, builds Discord bots, sites and tools">
<style>{style}</style>
<defs>
<linearGradient id="artg" gradientUnits="userSpaceOnUse" x1="0" y1="{ay}" x2="0" y2="{ay + art_h}"><stop offset="0" stop-color="{t["top"]}"/><stop offset="1" stop-color="{t["bottom"]}"/></linearGradient>
<linearGradient id="shine" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{t["shine"]}" stop-opacity="0"/><stop offset=".5" stop-color="{t["shine"]}" stop-opacity=".95"/><stop offset="1" stop-color="{t["shine"]}" stop-opacity="0"/></linearGradient>
<clipPath id="artclip">{"".join(clip)}</clipPath>
<clipPath id="win"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="14"/></clipPath>
{scan}
</defs>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="14" fill="{t["bg"]}" stroke="{t["border"]}"/>
<g clip-path="url(#win)">
<rect width="{W}" height="38" fill="{t["bar"]}"/><rect y="38" width="{W}" height="1" fill="{t["border"]}"/>
<circle cx="24" cy="19" r="6" fill="{t["faint"]}"/><circle cx="44" cy="19" r="6" fill="{t["faint"]}"/><circle cx="64" cy="19" r="6" fill="{t["faint"]}"/>
<text x="{W / 2}" y="24" text-anchor="middle" fill="{t["dim"]}" font-size="13">sxseth@github: ~</text>
{"".join(el)}
<rect y="39" width="{W}" height="{H - 39}" fill="url(#scan)"/>
</g>
</svg>
'''


# ---------- spinning 3D "sx" ----------

RAMP = ".,-~:;=!*#$@"


def sx_frames(cols, rows, n_frames):
    font = ImageFont.truetype(str(UNB), 260)
    font.set_variation_by_axes([800])
    img = Image.new("L", (900, 360), 0)
    ImageDraw.Draw(img).text((20, 0), "SX", font=font, fill=255)
    img = img.crop(img.getbbox())
    unit = 0.24  # sample spacing in column units
    width_units = 52.0
    mw = int(width_units / unit)
    mh = max(1, round(img.height * mw / img.width / 2.0 * 2.0))
    m = np.array(img.resize((mw, mh), Image.LANCZOS)) > 110
    # distance to the edge, in samples (capped), for a bevel around every letter
    B = 5
    dist = np.zeros(m.shape)
    cur = m.copy()
    for k in range(1, B + 1):
        dist[cur] = k
        nxt = cur.copy()
        nxt[1:, :] &= cur[:-1, :]; nxt[:-1, :] &= cur[1:, :]
        nxt[:, 1:] &= cur[:, :-1]; nxt[:, :-1] &= cur[:, 1:]
        cur = nxt
    gy, gx = np.gradient(dist)
    ys, xs = np.nonzero(m)
    u = (xs - mw / 2) * unit
    v = -(ys - mh / 2) * unit
    d = 4.6  # half thickness
    bev = dist[ys, xs] < B
    ox, oy = -gx[ys, xs], gy[ys, xs]  # outward, y up
    ol = np.hypot(ox, oy) + 1e-9
    ox, oy = ox / ol, oy / ol
    pts, nrm = [], []
    for z, nz in ((d, 1.0), (-d, -1.0)):
        pts.append(np.stack([u, v, np.full_like(u, z)], 1))
        n = np.stack([np.where(bev, ox * 0.9, 0), np.where(bev, oy * 0.9, 0), np.full_like(u, nz)], 1)
        nrm.append(n / np.linalg.norm(n, axis=1, keepdims=True))
    pad = np.pad(m, 1)
    for (yy, xx) in zip(ys, xs):
        nx = ny = 0.0
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if not pad[yy + 1 + dy, xx + 1 + dx]:
                nx += dx
                ny -= dy
        if nx == 0 and ny == 0:
            continue
        ln = math.hypot(nx, ny)
        for z in np.arange(-d, d + 1e-6, unit):
            pts.append(np.array([[(xx - mw / 2) * unit, -(yy - mh / 2) * unit, z]]))
            nrm.append(np.array([[nx / ln, ny / ln, 0.0]]))
    P = np.concatenate(pts)
    N = np.concatenate(nrm)
    light = np.array([-0.5, 0.6, 0.75])
    light /= np.linalg.norm(light)
    tilt = 0.28
    cx_, sx_ = math.cos(tilt), math.sin(tilt)
    Rx = np.array([[1, 0, 0], [0, cx_, -sx_], [0, sx_, cx_]])
    frames = []
    for f in range(n_frames):
        a = 2 * math.pi * f / n_frames
        Ry = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])
        R = Rx @ Ry
        p = P @ R.T
        nn = N @ R.T
        k = 70.0 / (70.0 - p[:, 2])
        col = np.round(cols / 2 + p[:, 0] * k).astype(int)
        row = np.round(rows / 2 - p[:, 1] * k / 2.0).astype(int)
        lum = nn @ light
        grid = [[" "] * cols for _ in range(rows)]
        zb = np.full((rows, cols), -1e9)
        ok = (col >= 0) & (col < cols) & (row >= 0) & (row < rows)
        for c, r, z, l in zip(col[ok], row[ok], p[ok, 2], lum[ok]):
            if z > zb[r, c]:
                zb[r, c] = z
                grid[r][c] = RAMP[0] if l <= 0 else RAMP[min(len(RAMP) - 1, 1 + int(l * (len(RAMP) - 1)))]
        frames.append(["".join(g).rstrip() for g in grid])
    return frames


def about(t, frames):
    W, H = 860, 356
    fs, cw, lh = 13, 7.8, 20
    gx, x0, y0 = 26, 62, 76
    K, P, S, PR, NUM, ID = t["kw"], t["punct"], t["str"], t["prop"], t["hi"], t["hi"]
    code = [
        [("const ", K), ("sxseth", ID), (" = {", P)],
        [("  role", PR), (": ", P), ('"Developer"', S), (",", P)],
        [("  age", PR), (": ", P), ("23", NUM), (",", P)],
        [("  building", PR), (": [", P)],
        [("    ", P), ('"Discord bots"', S), (", ", P), ('"Kick tools"', S), (",", P)],
        [("    ", P), ('"desktop apps"', S), (", ", P), ('"websites"', S), (",", P)],
        [("  ],", P)],
        [("  code", PR), (": [", P)],
        [("    ", P), ('"TypeScript"', S), (", ", P), ('"Python"', S), (",", P)],
        [("    ", P), ('"JavaScript"', S), (", ", P), ('"Rust"', S), (", ", P), ('"Java"', S), (",", P)],
        [("  ],", P)],
        [("  vibe", PR), (": ", P), ('"ship it, then make it pretty"', S), (",", P)],
        [("};", P)],
    ]
    lines = []
    for i, toks in enumerate(code):
        y = y0 + i * lh
        lines.append(f'<text x="{gx + 18}" y="{y}" text-anchor="end" fill="{t["faint"]}">{i + 1}</text>')
        spans = "".join(f'<tspan fill="{c}"{" font-weight=\"700\"" if c == ID and s.strip() == "sxseth" else ""}>{esc(s)}</tspan>' for s, c in toks)
        lines.append(f'<text x="{x0}" y="{y}" xml:space="preserve">{spans}</text>')
    last = y0 + (len(code) - 1) * lh
    lines.append(f'<rect class="blink" x="{x0 + 2 * cw + 3:.1f}" y="{last - 12}" width="{cw:.1f}" height="16" fill="{t["hi"]}"/>')

    cols, rows = 66, len(frames[0])
    acw, ach = 6.6, 11.6
    aw, ah = cols * acw, rows * ach
    ax = W - 20 - aw
    ay = 38 + (H - 38 - ah) / 2 + 8
    nf = len(frames)
    dur = nf * 0.1
    fr = []
    for i, f in enumerate(frames):
        rs = "".join(f'<text x="{ax:.1f}" y="{ay + (r + 1) * ach:.1f}" xml:space="preserve">{esc(s)}</text>'
                     for r, s in enumerate(f) if s.strip())
        fr.append(f'<g class="f" style="animation-delay:{-dur + i * 0.1:.2f}s">{rs}</g>')
    pct = 100 / nf
    style = f"""{FACES}
text{{font-family:M,ui-monospace,Consolas,monospace;font-size:{fs}px;font-variant-ligatures:none}}
.art text{{font-size:11px;font-weight:700}}
.f{{visibility:hidden;animation:fr {dur:.2f}s step-end infinite}}
.blink{{animation:blink 1.05s steps(1) infinite}}
@keyframes fr{{0%{{visibility:visible}}{pct:.4f}%,100%{{visibility:hidden}}}}
@keyframes blink{{0%{{opacity:1}}50%{{opacity:0}}}}
@media (prefers-reduced-motion:reduce){{.f{{animation:none}}.f:nth-of-type(7){{visibility:visible}}}}"""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="About sxseth: developer, 23, builds Discord bots, Kick tools, desktop apps and websites; codes in TypeScript, Python, JavaScript, Rust and Java">
<style>{style}</style>
<defs><linearGradient id="ag" gradientUnits="userSpaceOnUse" x1="0" y1="{ay}" x2="0" y2="{ay + ah}"><stop offset="0" stop-color="{t["top"]}"/><stop offset="1" stop-color="{t["bottom"]}"/></linearGradient>
<clipPath id="win"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="14"/></clipPath></defs>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="14" fill="{t["bg"]}" stroke="{t["border"]}"/>
<g clip-path="url(#win)">
<rect width="{W}" height="38" fill="{t["bar"]}"/><rect y="38" width="{W}" height="1" fill="{t["border"]}"/>
<rect x="18" y="8" width="112" height="31" rx="7" fill="{t["bg"]}" stroke="{t["border"]}"/><rect x="18.5" y="34" width="111" height="6" fill="{t["bg"]}"/>
<text x="38" y="28" fill="{t["text"]}" font-size="12">sxseth.ts</text><circle cx="118" cy="24" r="3" fill="{t["dim"]}"/>
<text x="{W - 24}" y="25" text-anchor="end" fill="{t["dim"]}" font-size="12">TypeScript  \u00b7  UTF-8</text>
{"".join(lines)}
<g class="art" fill="url(#ag)">{"".join(fr)}</g>
</g>
</svg>
'''


# ---------- headings with a shine ----------

HEADINGS = [("about", "ABOUT ME"), ("stack", "TECH STACK"), ("contributions", "CONTRIBUTIONS"),
            ("spotify", "RECENTLY PLAYED"), ("status", "RIGHT NOW")]


def heading(t, label, idx):
    font = instancer.instantiateVariableFont(TTFont(UNB), {"wght": 700})
    gs, cmap, upm, hmtx = font.getGlyphSet(), font.getBestCmap(), font["head"].unitsPerEm, font["hmtx"]
    size, tracking = 21, 0.08
    s = size / upm
    pad_x, pad_y = 4, 6
    x, top, paths = 0.0, 0.0, []
    glyphs = []
    for i, ch in enumerate(label):
        name = cmap.get(ord(ch))
        pen = SVGPathPen(gs)
        gs[name].draw(pen)
        bp = BoundsPen(gs)
        gs[name].draw(bp)
        if bp.bounds:
            top = max(top, bp.bounds[3])
        if pen.getCommands():
            glyphs.append((x, pen.getCommands()))
        x += hmtx[name][0] * s + (tracking * size if i < len(label) - 1 else 0)
    cap = top * s
    w, h = pad_x * 2 + x, pad_y * 2 + cap
    base = pad_y + cap
    for gx, d in glyphs:
        paths.append(f'<path transform="translate({pad_x + gx:.2f} {base:.2f}) scale({s:.5f} {-s:.5f})" d="{d}"/>')
    body = "".join(paths)
    delay = 1.5 + idx * 1.3
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w:.0f}" height="{h:.0f}" viewBox="0 0 {w:.2f} {h:.2f}">
<style>.s{{animation:s 8s ease-in-out {delay:.1f}s infinite both}}@keyframes s{{0%{{transform:translateX(0)}}18%,100%{{transform:translateX({w + 120:.0f}px)}}}}@media (prefers-reduced-motion:reduce){{.s{{animation:none}}}}</style>
<defs><linearGradient id="g" gradientUnits="userSpaceOnUse" x1="0" y1="{pad_y}" x2="0" y2="{base}"><stop offset="0" stop-color="{t["top"]}"/><stop offset="1" stop-color="{t["bottom"]}"/></linearGradient>
<linearGradient id="sh" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{t["shine"]}" stop-opacity="0"/><stop offset=".5" stop-color="{t["shine"]}" stop-opacity="1"/><stop offset="1" stop-color="{t["shine"]}" stop-opacity="0"/></linearGradient>
<clipPath id="c">{body}</clipPath></defs>
<rect width="{w:.2f}" height="{h:.2f}" fill="url(#g)" clip-path="url(#c)"/>
<g clip-path="url(#c)"><g transform="skewX(-18)"><rect class="s" x="-70" y="0" width="56" height="{h:.2f}" fill="url(#sh)"/></g></g>
</svg>
'''


frames = sx_frames(66, 24, 72)
for name, t in THEMES.items():
    suf = "" if name == "dark" else "-light"
    (ASSETS / f"hero{suf}.svg").write_text(hero(t), encoding="utf-8", newline="\n")
    (ASSETS / f"about{suf}.svg").write_text(about(t, frames), encoding="utf-8", newline="\n")
    (ASSETS / "headings").mkdir(exist_ok=True)
    for i, (slug, label) in enumerate(HEADINGS):
        (ASSETS / "headings" / f"{slug}{suf}.svg").write_text(heading(t, label, i), encoding="utf-8", newline="\n")
for p in sorted(ASSETS.rglob("*.svg")):
    print(f"{p.relative_to(REPO)}  {p.stat().st_size // 1024} KB")
print("frame 0:\n" + "\n".join(frames[0]))
print("frame 9:\n" + "\n".join(frames[9]))
