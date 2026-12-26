"""Draw the pictures in assets/. Each one runs a real bug to scale: ink is what the old code
handled, orange is what it lost.

Run: python scripts/draw.py [name ...]   (needs fonttools and brotli)
Type is Monaspace Xenon as outlines (OFL, see fonts/OFL.txt).
"""

from __future__ import annotations

import datetime as dt
import sys
from pathlib import Path
from xml.sax.saxutils import escape

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

HERE = Path(__file__).resolve().parent
ASSETS = HERE.parent / "assets"

THEMES = {
    "light": dict(page="#ffffff", ink="#1f2328", soft="#59636e", faint="#dde1e6", vein="#626b75", hot="#d9400a"),
    "dark": dict(page="#0d1117", ink="#e6edf3", soft="#9198a1", faint="#2a3038", vein="#a3adb8", hot="#ff7a3d"),
}

# Phone images carry both themes. GitHub rewrites the media query of every <source> that names a
# colour scheme when a visitor forces a theme, so a <source> can test the width or the theme, not
# both. The background matches the page; if the two themes disagree, the text stays readable.
PHONE = {k: f"var(--{k})" for k in THEMES["light"]}


def variables(mode):
    return "svg{" + "".join(f"--{k}:{v};" for k, v in THEMES[mode].items()) + "}"


PHONE_STYLE = variables("light") + "@media(prefers-color-scheme:dark){" + variables("dark") + "}"

# One cycle: the old behaviour plays, then the fixed one, then it rests. Without motion, both
# results are shown and the drawing stays on the old behaviour.
CYCLE = 11
STYLE = (
    f".was,.now,.go,.off,.on{{animation:{CYCLE}s infinite both}}"
    ".was{animation-name:was}.now{animation-name:now}.off{animation-name:off}.on{opacity:0;animation-name:on}"
    "@keyframes was{0%,44%{opacity:1}48%,97%{opacity:.38}100%{opacity:1}}"
    "@keyframes now{0%,44%{opacity:.38}48%,97%{opacity:1}100%{opacity:.38}}"
    "@keyframes off{0%,46%{opacity:1}46.1%,98%{opacity:0}98.1%{opacity:1}}"
    "@keyframes on{0%,46%{opacity:0}46.1%,98%{opacity:1}98.1%{opacity:0}}"
)
CALM = "@media(prefers-reduced-motion:reduce){*{animation:none!important}}"


def num(v: float) -> str:
    s = f"{v:.1f}"
    s = s[:-2] if s.endswith(".0") else s
    return "0" if s == "-0" else s


class Face:
    def __init__(self, weight: int):
        font = TTFont(HERE / "fonts" / f"monaspace-xenon-latin-{weight}-normal.woff2")
        self.glyphs, self.cmap, self.em = font.getGlyphSet(), font.getBestCmap(), font["head"].unitsPerEm
        self.advance = self.glyphs[self.cmap[ord("n")]].width / self.em

    def width(self, text, size):
        return len(text) * self.advance * size

    def path(self, text, x, y, size):
        s, out = size / self.em, []
        for i, ch in enumerate(text):
            if ch != " ":
                pen = SVGPathPen(self.glyphs, ntos=num)
                self.glyphs[self.cmap[ord(ch)]].draw(TransformPen(pen, (s, 0, 0, -s, x + i * self.advance * size, y)))
                out.append(pen.getCommands())
        return "".join(out)


BOOK, BOLD = Face(400), Face(600)


def text(s, x, y, size, color, face=BOOK, anchor="start", extra=""):
    x -= {"start": 0, "middle": 0.5, "end": 1}[anchor] * face.width(s, size)
    return f'<path fill="{color}" d="{face.path(s, x, y, size)}"{extra}/>'


def box(x, y, w, h):
    return f"M{num(x)} {num(y)}h{num(w)}v{num(h)}h{num(-w)}z"


def fill(d, color, extra=""):
    return f'<path fill="{color}" d="{d}"{extra}/>'


def save(name, mode, w, h, body, label, style=STYLE):
    if mode == "small":
        style += PHONE_STYLE
        body = f'<rect width="{w}" height="{h}" fill="var(--page)"/>{body}'
    path = ASSETS / f"{name}-{mode}.svg"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">'
        f"<title>{escape(label)}</title><style>{style}{CALM}</style>{body}</svg>\n", encoding="utf-8", newline="\n")


def verdict(t, x, y, cls, when, what, value, size=50, note=24):
    """`Before` or `Now`, what happened, and the result in large type."""
    return (f'<g class="{cls}">' + text(when, x, y, note, t["ink"], BOLD)
            + text(what, x + BOLD.width(when + " ", note), y, note, t["soft"])
            + text(value, x - size * 0.04, y + size * 1.02, size, t["ink"], BOLD) + "</g>")


# -------------------------------------------------------------------------------------- hero


def hero(mode, t):
    """The name, cut out of code from the merged fixes. One word in it is wrong, and gets fixed."""
    small = mode == "small"
    w, h = (480, 462) if small else (1200, 640)
    size, base, lead = (128.5, 104, 124) if small else (321, 252, 300)
    fs, row = (14, 21) if small else (21, 30.5)
    adv, big = BOLD.advance * fs, (47 if small else 63)
    bx, by = (0, 372) if small else (660, 480)
    unit, bh, pad = BOLD.advance * big, big * 1.36, big * 0.2
    style = (
        ".l{animation:tick 150s steps(150) infinite}.r{animation:tick 150s steps(150) infinite reverse}"
        f"@keyframes tick{{to{{transform:translateX({num(-150 * adv)}px)}}}}"
        ".cut{animation:cut 1.5s .3s steps(46) both}@keyframes cut{from{transform:scaleX(0)}}"
        ".f{opacity:0;animation:12s infinite step-end both}.f0{opacity:1}")
    lines = (HERE / "field.txt").read_text().splitlines()
    used, rows = set(), []
    count = int(h / row) + 1
    for r in range(count):
        skip = r // len(lines) * 53  # a line that comes round again starts further in
        s = "   ".join(lines[(r * 5 + k) % len(lines)] for k in range(4))[skip: skip + 147] + "   "
        used |= set(s)
        rows.append(f'<g id="r{r}">' + "".join(
            f'<use href="#c{ord(c)}" x="{num(i * adv)}"/>' for i, c in enumerate(s) if c != " ") + "</g>")
    used.discard(" ")
    defs = "".join(f'<path id="c{ord(c)}" d="{BOLD.path(c, 0, 0, fs)}"/>' for c in sorted(used)) + "".join(rows)
    field = "".join(
        f'<g transform="translate(0 {num((r + 0.72) * row)})"><g class="{"lr"[r % 2]}">'
        f'<use href="#r{r}"/><use href="#r{r}" x="{num(150 * adv)}"/></g></g>' for r in range(count))
    name = BOLD.path("Devraj", -size * 0.035, base, size) + BOLD.path("Pal", -size * 0.035, base + lead, size)
    # the field keeps clear of the words that are meant to be read
    hx = 0 if small else (int((bx - 14) / adv) + 0.5) * adv
    hy, hw, hh = (int((by - 50) / row) if small else int((by - 78) / row)) * row, w + 9, h
    clear = f"M-9 -9H{w + 9}V{h + 9}H-9z" + box(hx, hy, hw, hh)
    defs += (f'<clipPath id="n"><path d="{name}"/></clipPath><clipPath id="k"><path clip-rule="evenodd" d="{clear}"/></clipPath>'
             f'<clipPath id="s"><rect class="cut" y="-9" width="{w + 9}" height="{h + 18}"/></clipPath>')
    body = (f'<defs>{defs}</defs><g clip-path="url(#k)" fill="{t["faint"]}">{field}</g>'
            f'<g clip-path="url(#s)">{fill(name, t["ink"])}<g clip-path="url(#n)" fill="{t["vein"]}">{field}</g></g>')
    # the wrong word: deleted and retyped, letter by letter
    frames = ['"' + "wrong"[: 5 - i] + '"' for i in range(6)] + ['"' + "right"[: i + 1] + '"' for i in range(5)]
    start, each = 26, 1.5
    keys = ""
    word = ""
    for i, f in enumerate(frames):
        a, b = start + i * each, start + (i + 1) * each
        if i == 0:
            keys += f"@keyframes f0{{0%{{opacity:1}}{a + each}%{{opacity:0}}97%{{opacity:1}}}}"
        elif i == len(frames) - 1:
            keys += f"@keyframes f{i}{{0%{{opacity:0}}{a}%{{opacity:1}}97%{{opacity:0}}}}"
        else:
            keys += f"@keyframes f{i}{{0%{{opacity:0}}{a}%{{opacity:1}}{b}%{{opacity:0}}}}"
        word += (f'<g class="f f{i}" style="animation-name:f{i}">'
                 + fill(box(bx, by, unit * len(f) + pad * 2, bh), t["ink" if f == '"right"' else "hot"])
                 + text(f, bx + pad, by + big * 0.95, big, t["page"], BOLD) + "</g>")
    body += text("answer =", bx - big * 0.04, by - big * 0.34, big, t["ink"], BOLD) + word
    body += text("Python engineer, Hyderabad", bx, h - 4 if small else by + bh + 46, 20 if small else 27, t["soft"])
    save("hero", mode, w, h, body, "Devraj Pal, Python engineer, Hyderabad. The name is cut out of code from merged fixes. "
         "Beside it, answer = wrong is corrected to answer = right.", style + keys)


# -------------------------------------------------------------------------------------- bugs


def rows(mode, t):
    """The old hash covered rows 0-32, 250-282 and 967-999 of a 1,000-row table. Row 500 changed."""
    small = mode == "small"
    cols, pitch, cell = (40, 12, 9.6) if small else (50, 14.4, 11.4)
    lines = 1000 // cols
    at = lambda i: box(i % cols * pitch, i // cols * pitch, cell, cell)
    read = [i for i in range(1000) if i < 33 or 250 <= i < 283 or i >= 967]
    h = lines * pitch
    style = STYLE + (".scan{transform:scaleY(0);animation-name:scan}"
                     f"@keyframes scan{{0%,48%{{transform:scaleY(0);animation-timing-function:steps({lines})}}62%,98%{{transform:none}}98.1%{{transform:scaleY(0)}}}}")
    body = (f'<clipPath id="s"><rect class="go scan" width="1200" height="{num(h)}"/></clipPath>'
            + fill("".join(at(i) for i in range(1000)), t["faint"]) + fill("".join(at(i) for i in read), t["ink"])
            + f'<g clip-path="url(#s)">{fill("".join(at(i) for i in range(1000)), t["ink"])}</g>' + fill(at(500), t["hot"]))
    if small:
        body += text("Someone edited row 500", 0, h + 34, 20, t["hot"], BOLD)
        body += verdict(t, 0, h + 76, "was", "Before", "checked 99 rows", "no change", 40, 20)
        body += verdict(t, 0, h + 156, "now", "Now", "checks all 1,000", "change found", 40, 20)
        return save("rows", mode, 480, round(h + 212), body, ROWS, style)
    body += text("Someone edited row 500", 790, 24, 24, t["hot"], BOLD)
    body += verdict(t, 790, 96, "was", "Before", "checked 99 rows", "no change", 54)
    body += verdict(t, 790, 218, "now", "Now", "checks all 1,000 rows", "change found", 54)
    save("rows", mode, 1200, round(h), body, ROWS, style)


ROWS = ("A table of 1,000 rows, one square each, and someone edited row 500. Before, 99 rows were checked and the answer was: "
        "no change. Now all 1,000 are checked and the change is found.")


def move(mode, t):
    """The same file under two names: copied onto itself, then deleted."""
    small = mode == "small"
    path, scheme = "photos/trip.jpg", "s3://"
    size = 36 if small else 60
    unit, pad = BOLD.advance * size, size * 0.24
    left = unit * len(scheme) + pad
    right = left + unit * len(path)
    style = STYLE + "".join(f".d{i}{{animation:drop{i} {CYCLE}s infinite both}}@keyframes drop{i}{{0%,{14 + i * 3}%{{opacity:1}}"
                            f"{15 + i * 3}%,97%{{opacity:0}}98%{{opacity:1}}}}" for i in range(4))
    note = 20 if small else 24
    top = note + 14
    y1, y2, yb = top + size * 1.02, top + size * 2.32, top + size * 2.82
    body = (fill(box(left - pad, top, right - left + pad * 2, yb - top), t["ink"])
            + text("One file, two ways to write its name", 0, note * 0.8, note, t["soft"])
            + text(path, left, y1, size, t["page"], BOLD) + text(path, left, y2, size, t["page"], BOLD)
            + text(scheme, 0, y2, size, t["soft"], BOLD))
    cx, cy, cell = (0, yb + 26, 70) if small else (872, 0, 79)
    for i, c in enumerate("file"):
        x = cx + i * (cell + 4)
        body += f'<path class="off" fill="none" stroke="{t["hot"]}" stroke-width="3" d="{box(x + 1.5, cy + 1.5, cell - 3, cell - 3)}"/>'
        body += (f'<g class="off"><g class="d{i}">' + fill(box(x, cy, cell, cell), t["hot"])
                 + text(c, x + cell / 2, cy + cell * 0.7, cell * 0.66, t["page"], BOLD, "middle") + "</g></g>")
        body += (f'<g class="on">' + fill(box(x, cy, cell, cell), t["ink"])
                 + text(c, x + cell / 2, cy + cell * 0.7, cell * 0.66, t["page"], BOLD, "middle") + "</g>")
    if small:
        body += verdict(t, 0, cy + cell + 36, "was", "Before", "", "deleted", 40, 20)
        body += verdict(t, 250, cy + cell + 36, "now", "Now", "", "safe", 40, 20)
        return save("move", mode, 480, round(cy + cell + 92), body, MOVE, style)
    body += verdict(t, 872, 142, "was", "Before", "", "deleted", 41)
    body += verdict(t, 1100, 142, "now", "Now", "", "safe", 41)
    save("move", mode, 1200, round(yb), body, MOVE, style)


MOVE = ("photos/trip.jpg and s3://photos/trip.jpg are the same file. Before, moving one to the other deleted it. Now it is safe.")


def dates(mode, t):
    """A date in seconds, divided by 1,000 instead of multiplied, on a true scale from 1970."""
    small = mode == "small"
    w = 480 if small else 1200
    first, last = 1970, 2027
    year = w / (last - first)
    end = (dt.date(2025, 1, 5) - dt.date(1970, 1, 1)).days / 365.2425 * year
    bar, bh = (92, 60) if small else (112, 84)
    style = STYLE + (".grow{transform:scaleX(0);animation-name:grow}"
                     "@keyframes grow{0%,48%{transform:scaleX(0);animation-timing-function:cubic-bezier(.5,0,.1,1)}64%,98%{transform:none}98.1%{transform:scaleX(0)}}")
    ticks = "".join(box(k * year, bar + bh + 8, 2, 16 if k % 10 == 0 else 7) for k in range(last - first))
    body = (fill(box(0, bar + 0.7, end - 0.7, bh - 1.4), t["hot"]) + f'<rect class="go grow" y="{bar}" width="{num(end)}" height="{bh}" fill="{t["ink"]}"/>'
            + fill(box(0, bar - 8, 4, bh + 16), t["ink"]) + fill(ticks, t["soft"]))
    for k in range(0, last - first, 20 if small else 10):
        body += text(str(first + k), k * year, bar + bh + (48 if small else 52), 20 if small else 24, t["soft"])
    if small:
        body += verdict(t, 0, 20, "was", "Before", "saved as", "1 Jan 1970", 36, 20)
        body += verdict(t, 252, 20, "now", "Now", "saved as", "5 Jan 2025", 36, 20)
        return save("dates", mode, 480, 206, body, DATES, style)
    body += verdict(t, 0, 24, "was", "Before", "saved as", "1 January 1970", 54)
    body += verdict(t, end - BOLD.width("5 January 2025", 54), 24, "now", "Now", "saved as", "5 January 2025", 54)
    save("dates", mode, 1200, 256, body, DATES, style)


DATES = ("A timeline from 1970 to 2026. Before, 5 January 2025 was saved as 1 January 1970, 55 years off. Now it is saved correctly.")


def bits(mode, t):
    """4294967296 needs 33 bits. The old code sent the low 32."""
    small = mode == "small"
    value = f"{2 ** 32:040b}"
    pitch, cw, ch = (60, 56, 40) if small else (28.4, 25.4, 62)
    fs = 26 if small else 30
    style = STYLE + (f".fall{{animation:fall {CYCLE}s infinite both}}@keyframes fall{{0%,12%{{transform:none;opacity:1;animation-timing-function:cubic-bezier(.6,0,1,.6)}}"
                     f"20%{{transform:translateY({0 if small else 74}px){'translateX(60px)' if small else ''};opacity:0}}97%{{transform:translateY({0 if small else 74}px);opacity:0}}98%{{transform:none;opacity:1}}}}")
    place = (lambda i: (i % 8 * pitch, i // 8 * (ch + 4))) if small else (lambda i: (i * pitch + i // 8 * 16, 40))
    digit = lambda i, c: text(value[i], place(i)[0] + cw / 2, place(i)[1] + ch / 2 + fs * 0.34, fs, c, BOLD, "middle")
    cells = lambda ids, c: fill("".join(box(*place(i), cw, ch) for i in ids), c)
    body = cells(range(8, 40), t["ink"]) + "".join(digit(i, t["page"]) for i in range(8, 40))
    body += f'<g class="off">{cells(range(8), t["faint"])}{"".join(digit(i, t["soft"]) for i in range(7))}'
    body += f'<g class="fall">{cells([7], t["hot"])}{digit(7, t["page"])}</g></g>'
    body += f'<g class="on">{cells(range(8), t["ink"])}{"".join(digit(i, t["page"]) for i in range(8))}</g>'
    if small:
        y = 5 * 44 + 32
        body += verdict(t, 0, y, "was", "Before", "sent 32 digits", "0", 40, 20)
        body += verdict(t, 0, y + 80, "now", "Now", "sends all of them", "4,294,967,296", 40, 20)
        return save("bits", mode, 480, y + 134, body, BITS, style)
    x8, x40 = place(8)[0], place(39)[0] + cw
    rule = lambda x: box(x, 22, x40 - x, 4) + box(x, 22, 4, 12) + box(x40 - 4, 22, 4, 12)
    body += f'<g class="off">{fill(rule(x8), t["ink"])}</g><g class="on">{fill(rule(0), t["ink"])}</g>'
    body += verdict(t, x8, 154, "was", "Before", "sent 32 digits", "0", 54)
    body += verdict(t, x40 - BOLD.width("4,294,967,296", 54), 154, "now", "Now", "sends all of them", "4,294,967,296", 54)
    save("bits", mode, 1200, 222, body, BITS, style)


BITS = ("4,294,967,296 as a computer writes it: a one and 32 zeros. Before, only the last 32 digits were sent, so it arrived as 0. "
        "Now all of them are sent and it arrives as 4,294,967,296.")


def batches(mode, t):
    """RMSPE of the same four predictions; one is off by 200%. The old code averaged the roots of the batches."""
    small = mode == "small"
    errors = [0.0, 0.0, 0.0, 2.0]
    style = STYLE + (".grow{transform:scaleX(0);animation-name:grow}"
                     "@keyframes grow{0%,48%{transform:scaleX(0);animation-timing-function:cubic-bezier(.5,0,.1,1)}62%,98%{transform:none}98.1%{transform:scaleX(0)}}")
    gap, bx, bw, bh = (98, 0, 392, 40) if small else (76, 490, 590, 52)
    top = 40 if small else 44
    body = text("Error score", bx, 20 if small else 24, 20 if small else 24, t["soft"])
    body += text("The same four answers, marked" if not small else "", 0, 24, 24, t["soft"])
    for k, n in enumerate((1, 2, 4)):
        groups = [errors[i: i + n] for i in range(0, 4, n)]
        before = sum((sum(e * e for e in g) / n) ** 0.5 for g in groups) / len(groups)
        y = top + k * gap + (28 if small else 0)
        label = {1: "one by one", 2: "in pairs", 4: "all at once"}[n]
        fs = 20 if small else 24
        body += text(label, 0, y - 10 if small else y + bh / 2 + 8, fs, t["ink"], BOLD)
        x, side = (BOLD.width(label, fs) + 24, 17) if small else (190, 34)
        sy = y - 25 if small else y + (bh - side) / 2 - 4
        for g in groups:
            body += f'<path fill="none" stroke="{t["soft"]}" stroke-width="2" d="{box(x, sy, len(g) * (side + 4) + 4, side + 8) if not small else box(x, sy, len(g) * (side + 3) + 3, side + 6)}"/>'
            inset, step = (3, side + 3) if small else (4, side + 4)
            for j, e in enumerate(g):
                body += fill(box(x + inset + j * step, sy + inset, side - (0 if small else 0), side), t["hot"] if e else t["faint"])
            x += len(g) * step + inset + (6 if small else 10)
        body += fill(box(bx + bw * before - 1, y + 0.7, bw * (1 - before), bh - 1.4), t["hot"]) if before < 1 else ""
        body += fill(box(bx, y, bw * before, bh), t["ink"])
        body += (f'<g transform="translate({bx} 0)"><rect class="go grow" y="{y}" width="{bw}" height="{bh}" fill="{t["ink"]}"/></g>')
        vx, vs = (bx + bw + 14, 27) if small else (bx + bw + 24, 40)
        vy = y + bh / 2 + vs * 0.35
        body += f'<g class="off">{text(f"{before:.2f}", vx, vy, vs, t["ink"], BOLD)}</g><g class="on">{text("1.00", vx, vy, vs, t["ink"], BOLD)}</g>'
    save("batches", mode, *((480, top + 2 * gap + 28 + bh + 2) if small else (1200, top + 2 * gap + bh + 2)), body, BATCHES, style)


BATCHES = ("The error score of the same four answers. Before, it was 0.50 when they were marked one by one, 0.71 in pairs and 1.00 all at once. Now it is 1.00 each time.")

# From docs/EVALUATION.md in itzzdev09/probation, in the order of its names: charged_twice, query_per_row,
# new_key_per_attempt, wrong_day, mutated_input, float_cents, zero_is_not_missing, swallowed_error, time_zone,
# changed_default, rounding, pagination. The number is the slowest of three runs to show a difference.
TRIALS = [("charged a customer twice", 1), ("asked the database too often", 1), ("made a retry unsafe", 1),
          ("used the wrong day's rate", 1), ("reordered someone's list", 2), ("lost a cent", 44),
          ("ignored a 0% discount", 44), ("marked a declined card paid", 128), ("used the wrong time zone", 188),
          ("gave an extra day to pay", 191), ("rounded the wrong way", 375), ("offered an empty page", 1009)]


def probation(mode, t):
    """How far each planted mistake got, in compared calls, before it was stopped."""
    small = mode == "small"
    w, x0, lead, bh, fs, top = (480, 0, 45, 13, 18, 64) if small else (1200, 400, 34, 22, 22, 52)
    scale = (w - x0) / 3700
    edge = x0 + 3073 * scale
    total = top + 15 * lead
    cap = 17 if small else 20
    body = fill(box(edge, top - 12, 2, total - top + 6), t["soft"])
    head = "The new code goes live" if small else "The new code goes live after 3,073 matching results"
    body += text(head, min(edge + 2, w), 18 if small else 22, cap if small else 22, t["soft"], BOOK, "end")
    if small:
        body += text("after 3,073 matching results", edge + 2, 40, cap, t["soft"], BOOK, "end")
    names, bars, notes = "", "", ""
    extra = [("guessed high taxes wrong", 3073, "held back: that part never ran", "ink"),  # speculative_branch
             ("ran far too slowly", 3125, "switched back: too slow", "ink"),  # quadratic_loop
             ("charged yen 100 times over", 3700, "missed: nobody paid in yen", "hot")]  # unseen_currency
    for i, (name, calls, note, color) in enumerate([(n, c, "", "ink") for n, c in TRIALS] + extra):
        y = top + i * lead
        by = y + 22 if small else y
        names += text(name, 0, y + 15 if small else y + bh * 0.76, fs, t[color] if color == "hot" else t["ink"], BOLD if color == "hot" else BOOK)
        length = max(calls * scale, 4)
        bars += fill(box(x0, by, length, bh), t[color])
        if note and small:
            names += text(note.split(":")[0], edge - 8, y + 15, 17, t[color] if color == "hot" else t["soft"], BOOK, "end")
        elif note:
            notes += text(note, x0 + 12, by + bh * 0.76, 18, t["page"], BOLD)
        else:
            names += text(f"{calls:,}", x0 + length + 8, by + (12 if small else bh * 0.76), 16 if small else 20, t["soft"])
    style = f".race{{animation:race {CYCLE}s infinite both linear}}@keyframes race{{0%{{transform:scaleX(0)}}45%,100%{{transform:none}}}}"
    body += (f'<clipPath id="s"><rect class="race" width="{w - x0}" height="{total}"/></clipPath>{names}'
             f'<g transform="translate({x0} 0)"><g clip-path="url(#s)"><g transform="translate({-x0} 0)">{bars}{notes}</g></g></g>')
    save("probation", mode, w, total, body, PROBATION, style)


PROBATION = ("How many live requests each of 15 planted mistakes went through before it was caught. Twelve were caught within 1,009. "
             "One was held back, one was switched back for being too slow, and one, charging yen 100 times over, was missed.")

DRAW = dict(hero=hero, rows=rows, move=move, dates=dates, bits=bits, batches=batches, probation=probation)


def main():
    for name in sys.argv[1:] or DRAW:
        for mode, t in {**THEMES, "small": PHONE}.items():
            DRAW[name](mode, t)


if __name__ == "__main__":
    main()
