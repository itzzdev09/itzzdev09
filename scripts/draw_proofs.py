"""Draw the corrected proofs in assets/: printed code with the fix written over it in pen.

Run: python scripts/draw_proofs.py   (needs fonttools and brotli)

Type is Monaspace Xenon (OFL, see fonts/OFL.txt), converted to outlines so it looks the same
everywhere. The handwriting is defined below, stroke by stroke.
"""

from __future__ import annotations

import math
import random
from pathlib import Path
from xml.sax.saxutils import escape

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

HERE = Path(__file__).resolve().parent
ASSETS = HERE.parent / "assets"

THEMES = {
    "light": dict(ink="#1f2328", soft="#59636e", pen="#d3321d"),
    "dark": dict(ink="#e6edf3", soft="#9198a1", pen="#ff6f59"),
}

# ---------------------------------------------------------------- print


class Face:
    def __init__(self, weight: int):
        font = TTFont(HERE / "fonts" / f"monaspace-xenon-latin-{weight}-normal.woff2")
        self.glyphs, self.cmap = font.getGlyphSet(), font.getBestCmap()
        self.em = font["head"].unitsPerEm
        self.advance = self.glyphs[self.cmap[ord("n")]].width / self.em

    def width(self, text: str, size: float) -> float:
        return len(text) * self.advance * size

    def path(self, text: str, x: float, y: float, size: float) -> str:
        s, out = size / self.em, []
        for i, ch in enumerate(text):
            pen = SVGPathPen(self.glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
            self.glyphs[self.cmap[ord(ch)]].draw(
                TransformPen(pen, (s, 0, 0, -s, x + i * self.advance * size, y)))
            out.append(pen.getCommands())
        return "".join(out)


BOOK, BOLD = Face(400), Face(600)


def printed(text, x, y, size, color, face=BOOK) -> str:
    return f'<path fill="{color}" d="{face.path(text, x, y, size)}"/>'


# ---------------------------------------------------------------- pen

# Letters as pen strokes: baseline 0, x-height 50, ascenders near 95, descenders near -42.
# A point given twice is a corner. The number is how far the pen moves on for the next letter.
HAND = {
    "p": ([[(7, 52), (5, 12), (1, -44)], [(5, 30), (15, 48), (30, 49), (38, 30), (30, 7), (15, 1), (4, 10)]], 47),
    "a": ([[(35, 43), (24, 52), (9, 44), (2, 22), (8, 4), (20, 5), (31, 22), (36, 48), (36, 48), (34, 18), (38, 4), (47, 6)]], 49),
    "t": ([[(17, 86), (13, 42), (14, 12), (22, 1), (34, 7)], [(-3, 55), (14, 57), (35, 62)]], 38),
    "h": ([[(10, 97), (5, 50), (2, 0), (2, 0), (5, 24), (16, 46), (28, 47), (32, 30), (32, 9), (41, 2)]], 45),
    "T": ([[(0, 86), (26, 88), (60, 93)], [(31, 90), (27, 45), (25, -1)]], 50),
    "r": ([[(5, 49), (4, 25), (2, 0), (2, 0), (5, 26), (14, 44), (28, 47)]], 32),
    "u": ([[(4, 49), (2, 20), (9, 2), (21, 5), (31, 22), (36, 50), (36, 50), (34, 16), (42, 2)]], 47),
    "e": ([[(4, 24), (20, 27), (33, 36), (28, 49), (15, 50), (4, 36), (3, 16), (13, 2), (27, 3), (39, 14)]], 42),
    "i": ([[(6, 47), (3, 18), (8, 2), (16, 5)], [(8, 67), (10, 71)]], 21),
    "s": ([[(30, 43), (18, 52), (5, 43), (10, 30), (25, 21), (26, 6), (12, -1), (-2, 6)]], 37),
    "d": ([[(35, 40), (21, 50), (6, 40), (2, 16), (13, 2), (27, 12), (36, 42), (43, 96), (43, 96), (37, 42), (35, 10), (44, 3)]], 50),
    "m": ([[(4, 48), (4, 22), (1, 0), (1, 0), (7, 32), (17, 47), (25, 38), (23, 1), (23, 1), (29, 32), (39, 47), (48, 36), (46, 10), (53, 2)]], 59),
    "0": ([[(29, 82), (11, 73), (3, 40), (10, 8), (26, 0), (41, 16), (45, 50), (37, 77), (22, 84)]], 53),
    "1": ([[(5, 62), (21, 84), (21, 84), (18, 42), (16, -1)]], 32),
    "2": ([[(4, 63), (14, 82), (32, 80), (36, 60), (21, 31), (0, 3), (0, 3), (20, 6), (44, 3)]], 50),
    "4": ([[(25, 86), (14, 56), (1, 29), (1, 29), (22, 31), (48, 36)], [(37, 62), (33, 25), (31, -6)]], 53),
    "6": ([[(34, 87), (15, 62), (4, 30), (10, 5), (26, 0), (38, 15), (31, 34), (17, 35), (5, 20)]], 47),
    "7": ([[(2, 78), (20, 80), (44, 85), (44, 85), (28, 46), (17, -2)]], 47),
    "9": ([[(36, 68), (24, 83), (8, 75), (5, 55), (17, 45), (31, 56), (38, 76), (38, 76), (34, 38), (25, -2)]], 47),
    ".": ([[(2, 2), (6, 4), (6, 0)]], 18),
}


def curve(points, step=0.125):
    """Catmull-Rom through the points, broken at corners."""
    runs, run = [], [points[0]]
    for p in points[1:]:
        if p == run[-1]:
            runs.append(run)
            run = [p]
        else:
            run.append(p)
    runs.append(run)
    out = []
    for run in runs:
        if len(run) < 2:
            continue
        ctrl = [run[0], *run, run[-1]]
        for a, b, c, d in zip(ctrl, ctrl[1:], ctrl[2:], ctrl[3:]):
            t = 0.0
            while t < 1:
                out.append(tuple(
                    0.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t
                           + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t ** 3) for k in (0, 1)))
                t += step
        out.append(run[-1])
    return out


def ink(line, width, rng):
    """Outline of a pen line: it lands, presses down and lifts off again."""
    n = len(line)
    wobble, target = 0.0, 0.0
    left, right = [], []
    for i, (x, y) in enumerate(line):
        ax, ay = line[max(i - 1, 0)]
        bx, by = line[min(i + 1, n - 1)]
        dx, dy = bx - ax, by - ay
        d = math.hypot(dx, dy) or 1
        dx, dy = dx / d, dy / d
        if i % 6 == 0:
            target = rng.uniform(-0.1, 0.1)
        wobble += (target - wobble) * 0.3
        u = i / max(n - 1, 1)
        press = 0.62 + 0.38 * min(1, u / 0.12) if u < 0.12 else 1 - 0.5 * max(0, (u - 0.72) / 0.28) ** 1.5
        w = width / 2 * press * (1 + wobble) * (1 + 0.14 * dy)  # down strokes are a little heavier
        left.append((x - dy * w, y + dx * w))
        right.append((x + dy * w, y - dx * w))
    a, b = width / 2 * 0.6, width / 2 * 0.45
    pts = lambda seq: "".join(f"L{x:.1f} {y:.1f}" for x, y in seq)
    return (f"M{left[0][0]:.1f} {left[0][1]:.1f}{pts(left[1:])}"
            f"A{b:.1f} {b:.1f} 0 0 0 {right[-1][0]:.1f} {right[-1][1]:.1f}{pts(right[-2::-1])}"
            f"A{a:.1f} {a:.1f} 0 0 0 {left[0][0]:.1f} {left[0][1]:.1f}Z")


class Pen:
    """Collects pen lines. With `write`, each line is drawn in turn when the image loads."""

    def __init__(self, color, seed, write=False):
        self.color, self.rng, self.write = color, random.Random(seed), write
        self.parts, self.clock = [], 0.7

    def line(self, line, width, speed=1500, pause=0.05):
        d = ink(line, width, self.rng)
        if not self.write:
            self.parts.append(d)
            return
        length = sum(math.dist(p, q) for p, q in zip(line, line[1:]))
        seconds, i = max(length / speed, 0.09), len(self.parts)
        guide = "M" + "L".join(f"{x:.0f} {y:.0f}" for x, y in line)
        self.parts.append(
            f'<mask id="m{i}" maskUnits="userSpaceOnUse" x="-50" y="-50" width="1400" height="900">'
            f'<path class="w" d="{guide}" pathLength="1" stroke-width="{width * 2.4:.0f}" '
            f'style="animation-duration:{seconds:.2f}s;animation-delay:{self.clock:.2f}s"/></mask>'
            f'<path mask="url(#m{i})" d="{d}"/>')
        self.clock += seconds + pause

    def text(self, text, x, y, size, width, slant=0.1, climb=-0.035):
        """Write text with an x-height of size/2; returns the x where it ends."""
        s, start = size / 100, x
        for ch in text:
            strokes, advance = HAND[ch]
            sx, sy = self.rng.uniform(0.95, 1.05), self.rng.uniform(0.95, 1.05)
            lift = self.rng.uniform(-2, 2)
            for stroke in strokes:
                shaped = [((px * sx + py * slant), py * sy + lift) for px, py in stroke]
                pts = [(x + px * s, y - py * s + (x - start) * climb) for px, py in curve(shaped)]
                self.line(pts, width)
            x += advance * sx * s
        return x

    def strike(self, x1, x2, y, width, tilt=-0.03, passes=1):
        """Cross something out, by hand."""
        for k in range(passes):
            span = x2 - x1
            y0 = y + (k - (passes - 1) / 2) * width * 2.4
            pts = [(x1 + span * u, y0 + tilt * span * (u - 0.5) + self.rng.uniform(-1, 1) * min(width * 0.45, 4))
                   for u in (0, 0.2, 0.45, 0.7, 1)]
            self.line(curve(pts[::-1] if k % 2 else pts), width, speed=1900, pause=0.12)

    def caret(self, x, y, size, width):
        """The insertion mark."""
        self.line(curve([(x - size * 0.42, y + size), (x, y), (x, y), (x + size * 0.5, y + size * 0.93)]), width)

    def ring(self, cx, cy, rx, ry, width):
        """Circle something, overshooting the start the way a hand does."""
        pts = []
        for k in range(15):
            a = math.radians(-118 + k * 27.5)
            grow = 1 + 0.012 * k
            pts.append((cx + rx * grow * math.cos(a) + self.rng.uniform(-1, 1) * 2,
                        cy + ry * grow * math.sin(a) + self.rng.uniform(-1, 1) * 1.2))
        self.line(curve(pts), width)

    def svg(self) -> str:
        if self.write:
            return f'<g fill="{self.color}">{"".join(self.parts)}</g>'
        return f'<path fill="{self.color}" d="{"".join(self.parts)}"/>'


STYLE = ("<style>.w{fill:none;stroke:#fff;stroke-dasharray:1 1;animation:w both cubic-bezier(.3,.1,.3,1)}"
         "@keyframes w{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}"
         "@media(prefers-reduced-motion:reduce){.w{animation:none}}</style>")


def save(name, w, h, body, label, style=""):
    (ASSETS / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">'
        f"<title>{escape(label)}</title>{style}{body}</svg>\n", encoding="utf-8", newline="\n")


# ---------------------------------------------------------------- the proofs

HERO = "os.path.commonprefix, with prefix struck out and path written in"


def hero(mode, t):
    # wide
    size, y = 96, 330
    adv = BOLD.advance * size
    pen = Pen(t["pen"], 7, write=True)
    x = adv * 14
    pen.strike(x - 6, x + adv * 6 + 4, y - size * 0.27, 11, tilt=-0.035)
    pen.text("path", x + 26, y - 118, 168, 12)
    body = (printed("Devraj Pal", 0, 62, 54, t["ink"], BOLD)
            + printed("Python engineer, Hyderabad", 1, 106, 25, t["soft"])
            + printed("os.path.commonprefix", -3, y, size, t["ink"], BOLD)
            + printed("In Spotify's Luigi, this let an archive write outside its own folder.", 1, y + 78, 24, t["soft"])
            + pen.svg())
    save(f"hero-{mode}", 1200, 424, body, HERO, STYLE)
    # phone
    size, y = 64, 210
    adv = BOLD.advance * size
    pen = Pen(t["pen"], 7, write=True)
    x = adv * 6
    pen.strike(x - 4, x + adv * 6 + 2, y + 72 - size * 0.27, 8, tilt=-0.035)
    pen.text("path", x + 26, y + 206, 122, 9)
    body = (printed("Devraj Pal", 0, 40, 42, t["ink"], BOLD)
            + printed("Python engineer, Hyderabad", 1, 76, 20, t["soft"])
            + printed("os.path.", -2, y, size, t["ink"], BOLD)
            + printed("commonprefix", -2, y + 72, size, t["ink"], BOLD)
            + printed("In Spotify's", 1, y + 138, 18, t["soft"])
            + printed("Luigi, this let", 1, y + 163, 18, t["soft"])
            + printed("an archive write", 1, y + 188, 18, t["soft"])
            + printed("outside its folder.", 1, y + 213, 18, t["soft"])
            + pen.svg())
    save(f"hero-small-{mode}", 480, 480, body, HERO, STYLE)


# name, code, printed result, correction, how it is corrected
PROOFS = [
    ("data-formulator", ['status[500] = "shipped"', 'refresh_parquet_from_arrow("orders", new)'], "open", "shipped", "strike"),
    ("fsspec", ['fs.mv("/a/f", "memory:///a/f")', 'fs.exists("/a/f")'], "False", "True", "strike"),
    ("fastparquet", ['datetime64("2025-01-05", "s")', "# stored in milliseconds as"], "1736035", "200000", "insert"),
    ("bacpypes3", ["n = Integer(4294967296)", "Integer.decode(n.encode())"], "0", "4294967296", "strike"),
    ("ludwig", ["RMSPEMetric().compute()", "# evaluated with batch size 1"], "0.5000", "1.0", "strike"),
]


def proof(mode, t, i, name, code, wrong, right, how):
    label = f"{' '.join(code)} gave {wrong}, corrected to {wrong + right if how == 'insert' else right}"
    for small in (False, True):
        w, h = (480, 172) if small else (1200, 136)
        cs, rs = (17.5, 42) if small else (25, 56)
        cx, cy, gap = (1, 22, 27) if small else (1, 58, 40)
        rx, ry = (0, 140) if small else (690, 98)
        pw, hs = (4.2, 66) if small else (5.6, 88)
        body = "".join(printed(s, cx, cy + k * gap, cs, t["soft"] if s.startswith("#") else t["ink"])
                       for k, s in enumerate(code))
        body += printed(wrong, rx, ry, rs, t["ink"], BOLD)
        end = rx + BOLD.width(wrong, rs)
        pen = Pen(t["pen"], 40 + i)
        if how == "insert":
            pen.caret(end + 6, ry + 6, rs * 0.42, pw)
            pen.text(right, end + 14, ry - 6, hs * 0.84, pw, climb=-0.05)
        else:
            pen.strike(rx - 5, end + 5, ry - rs * 0.29, pw * 1.1)
            pen.text(right, end + rs * 0.5, ry - 2, hs, pw, climb=-0.04)
        save(f"proofs/{name}{'-small' if small else ''}-{mode}", w, h, body + pen.svg(), label)


MISTAKES = ["rounding", "time_zone", "pagination", "swallowed_error", "mutated_input", "changed_default",
            "charged_twice", "query_per_row", "zero_is_not_missing", "float_cents", "new_key_per_attempt",
            "wrong_day", "quadratic_loop", "speculative_branch", "unseen_currency"]


def probation(mode, t):
    for small in (False, True):
        w, size, lead, top = (480, 21, 41, 26) if small else (1200, 33, 62, 42)
        pw, hs = (3.6, 50) if small else (5, 74)
        adv = BOOK.advance * size
        x, y, body, pen = 0, top, "", Pen(t["pen"], 11)
        for name in MISTAKES:
            width = adv * len(name)
            missed = name == MISTAKES[-1]
            if x + width > w or (missed and small and x):
                x, y = 0, y + lead
            if missed:
                x, y = x + size * 0.95, y + size * 0.4
            body += printed(name, x, y, size, t["ink"] if missed else t["soft"], BOLD if missed else BOOK)
            if missed:
                pen.ring(x + width / 2, y - size * 0.28, width / 2 + size * 0.6, size * 0.95, pw)
                pen.text("missed", x + width + size * 1.3, y + 2, hs, pw, climb=-0.05)
            else:
                pen.strike(x - 4, x + width + 4, y - size * 0.27, pw, tilt=pen.rng.uniform(-0.05, 0.02))
            x += width + adv * 1.8
        save(f"probation{'-small' if small else ''}-{mode}", w, round(y + size * 1.15), body + pen.svg(),
             "Fifteen planted mistakes. Fourteen are crossed out; unseen_currency is circled and marked missed.")


def main():
    (ASSETS / "proofs").mkdir(parents=True, exist_ok=True)
    for mode, t in THEMES.items():
        hero(mode, t)
        for i, p in enumerate(PROOFS):
            proof(mode, t, i, *p)
        probation(mode, t)


if __name__ == "__main__":
    main()
