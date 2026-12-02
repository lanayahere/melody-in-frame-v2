#!/usr/bin/env python3
"""Melody in Frame v2: the entrant's SYMPHONY Prelude melody, engraved as one sheet.

Entrant: lny.ai — Prelude Pass #767. Melody (from the wallet address, by the
site's public recipe): C5 D4 G4 C4 A4 E4 D4 D4, beats 1/2 1 1/2 1/2 1/2 1/2 1/2 1/2.

v2 vs v1 (same melody, same Pass #767, same deterministic stdlib-only draw):
the judge brief ranks legibility at a glance and the melody as the clear focus
first, so the staff is ~50% larger (gap 36 -> 54), noteheads, stems, clef and
labels grow with it, the header is tightened, and the footer drops to one
rhythm line — the dead bands above and below the staff shrink and the eight
notes fill the frame instead of sitting in its middle third.
"""

import math
import os
import struct
import sys
import zlib

W = H = 1024

PAPER = (251, 248, 242)
INK = (27, 42, 65)
GOLD = (176, 141, 60)
MUTED = (110, 116, 128)
STAFF = (74, 86, 108)

# ---------------------------------------------------------------- canvas

class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.buf = bytearray(bg) * (w * h)

    def px(self, x, y, c):
        x = int(round(x))
        y = int(round(y))
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i:i + 3] = bytes(c)

    def disk(self, cx, cy, r, c):
        r = int(math.ceil(r))
        for dy in range(-r, r + 1):
            dx = int(math.sqrt(max(0, r * r - dy * dy)))
            for x in range(cx - dx, cx + dx + 1):
                self.px(x, cy + dy, c)

    def hline(self, x0, x1, y, w, c):
        y0 = int(round(y - w / 2))
        y1 = int(round(y + w / 2))
        for yy in range(y0, y1 + 1):
            for xx in range(int(round(x0)), int(round(x1)) + 1):
                self.px(xx, yy, c)

    def vline(self, x, y0, y1, w, c):
        x0 = int(round(x - w / 2))
        x1 = int(round(x + w / 2))
        for xx in range(x0, x1 + 1):
            for yy in range(int(round(y0)), int(round(y1)) + 1):
                self.px(xx, yy, c)

    def rect(self, x0, y0, x1, y1, c):
        for yy in range(int(round(y0)), int(round(y1)) + 1):
            for xx in range(int(round(x0)), int(round(x1)) + 1):
                self.px(xx, yy, c)

    def seg(self, x0, y0, x1, y1, w, c):
        """Thick segment with round caps, by stamping disks along it."""
        n = max(1, int(math.hypot(x1 - x0, y1 - y0)))
        r = w / 2.0
        for i in range(n + 1):
            t = i / n
            self.disk(int(round(x0 + (x1 - x0) * t)),
                      int(round(y0 + (y1 - y0) * t)), r, c)

    def polyline(self, pts, w, c, closed=False):
        seq = list(pts) + ([pts[0]] if closed and len(pts) > 1 else [])
        for a, b in zip(seq, seq[1:]):
            self.seg(a[0], a[1], b[0], b[1], w, c)

    def ellipse(self, cx, cy, rx, ry, c, rot=0.0):
        """Filled ellipse, optionally rotated (radians)."""
        co, si = math.cos(rot), math.sin(rot)
        for dy in range(-int(ry) - 1, int(ry) + 2):
            for dx in range(-int(rx) - 1, int(rx) + 2):
                v = (dx / rx) ** 2 + (dy / ry) ** 2
                if v <= 1.0:
                    x = cx + dx * co - dy * si
                    y = cy + dx * si + dy * co
                    self.px(x, y, c)

    def ellipse_arc(self, cx, cy, rx, ry, a0, a1, w, c, rot=0.0, steps=64):
        co, si = math.cos(rot), math.sin(rot)
        pts = []
        for i in range(steps + 1):
            a = a0 + (a1 - a0) * i / steps
            dx, dy = rx * math.cos(a), ry * math.sin(a)
            pts.append((cx + dx * co - dy * si, cy + dx * si + dy * co))
        self.polyline(pts, w, c)

    def bezier(self, p0, p1, p2, p3, w, c, steps=48):
        pts = []
        for i in range(steps + 1):
            t = i / steps
            mt = 1 - t
            x = (mt ** 3 * p0[0] + 3 * mt * mt * t * p1[0]
                 + 3 * mt * t * t * p2[0] + t ** 3 * p3[0])
            y = (mt ** 3 * p0[1] + 3 * mt * mt * t * p1[1]
                 + 3 * mt * t * t * p2[1] + t ** 3 * p3[1])
            pts.append((x, y))
        self.polyline(pts, w, c)


# ------------------------------------------------------- single-stroke font
# Glyphs live on a 5-wide, 7-tall grid (x 0..4, y 0..6, y down). Each glyph is
# a list of strokes; a stroke is a list of grid points. '.' and '·' are dots.

FONT = {
    'A': [[(0, 6), (2, 0), (4, 6)], [(1, 4), (3, 4)]],
    'B': [[(0, 0), (0, 6)], [(0, 0), (3, 0), (4, 1), (4, 2), (3, 3), (0, 3)],
          [(0, 3), (3, 3), (4, 4), (4, 5), (3, 6), (0, 6)]],
    'C': [[(4, 1), (3, 0), (1, 0), (0, 1), (0, 5), (1, 6), (3, 6), (4, 5)]],
    'D': [[(0, 0), (0, 6)], [(0, 0), (3, 0), (4, 1), (4, 5), (3, 6), (0, 6)]],
    'E': [[(0, 0), (0, 6)], [(0, 0), (4, 0)], [(0, 3), (3, 3)], [(0, 6), (4, 6)]],
    'F': [[(0, 0), (0, 6)], [(0, 0), (4, 0)], [(0, 3), (3, 3)]],
    'G': [[(4, 1), (3, 0), (1, 0), (0, 1), (0, 5), (1, 6), (3, 6), (4, 5),
           (4, 3), (2, 3)]],
    'H': [[(0, 0), (0, 6)], [(4, 0), (4, 6)], [(0, 3), (4, 3)]],
    'I': [[(2, 0), (2, 6)], [(0, 0), (4, 0)], [(0, 6), (4, 6)]],
    'J': [[(1, 0), (4, 0)], [(3, 0), (3, 5), (2, 6), (1, 6)]],
    'K': [[(0, 0), (0, 6)], [(4, 0), (0, 3)], [(1, 4), (4, 6)]],
    'L': [[(0, 0), (0, 6)], [(0, 6), (4, 6)]],
    'M': [[(0, 6), (0, 0), (2, 3), (4, 0), (4, 6)]],
    'N': [[(0, 6), (0, 0), (4, 6), (4, 0)]],
    'O': [[(1, 0), (3, 0), (4, 1), (4, 5), (3, 6), (1, 6), (0, 5), (0, 1), (1, 0)]],
    'P': [[(0, 6), (0, 0)], [(0, 0), (3, 0), (4, 1), (4, 2), (3, 3), (0, 3)]],
    'Q': [[(1, 0), (3, 0), (4, 1), (4, 5), (3, 6), (1, 6), (0, 5), (0, 1), (1, 0)],
          [(3, 4), (4, 6)]],
    'R': [[(0, 6), (0, 0)], [(0, 0), (3, 0), (4, 1), (4, 2), (3, 3), (0, 3)],
          [(2, 3), (4, 6)]],
    'S': [[(4, 1), (3, 0), (1, 0), (0, 1), (0, 2), (1, 3), (3, 3), (4, 4),
           (4, 5), (3, 6), (1, 6), (0, 5)]],
    'T': [[(0, 0), (4, 0)], [(2, 0), (2, 6)]],
    'U': [[(0, 0), (0, 5), (1, 6), (3, 6), (4, 5), (4, 0)]],
    'V': [[(0, 0), (2, 6), (4, 0)]],
    'W': [[(0, 0), (1, 6), (2, 3), (3, 6), (4, 0)]],
    'X': [[(0, 0), (4, 6)], [(4, 0), (0, 6)]],
    'Y': [[(0, 0), (2, 3), (4, 0)], [(2, 3), (2, 6)]],
    'Z': [[(0, 0), (4, 0), (0, 6), (4, 6)]],
    '0': [[(1, 0), (3, 0), (4, 1), (4, 5), (3, 6), (1, 6), (0, 5), (0, 1), (1, 0)]],
    '1': [[(1, 1), (2, 0), (2, 6)], [(0, 6), (4, 6)]],
    '2': [[(0, 1), (1, 0), (3, 0), (4, 1), (4, 2), (3, 3), (2, 4), (0, 6), (4, 6)]],
    '3': [[(0, 0), (3, 0), (4, 1), (4, 2), (3, 3), (2, 3)],
          [(2, 3), (4, 3), (4, 5), (3, 6), (0, 6)]],
    '4': [[(0, 0), (0, 4), (4, 4)], [(3, 0), (3, 6)]],
    '5': [[(4, 0), (0, 0), (0, 2), (3, 2), (4, 3), (4, 5), (3, 6), (0, 6)]],
    '6': [[(4, 0), (3, 0), (1, 0), (0, 1), (0, 5), (1, 6), (3, 6), (4, 5),
           (4, 4), (3, 3), (1, 3)]],
    '7': [[(0, 0), (4, 0)], [(3, 0), (1, 6)]],
    '8': [[(1, 0), (3, 0), (4, 1), (4, 2), (3, 3), (1, 3), (0, 2), (0, 1), (1, 0)],
          [(1, 3), (3, 3), (4, 4), (4, 5), (3, 6), (1, 6), (0, 5), (0, 4), (1, 3)]],
    '9': [[(1, 0), (3, 0), (4, 1), (4, 3), (3, 4), (1, 4), (0, 3), (0, 1), (1, 0)],
          [(4, 3), (3, 6), (1, 6), (0, 5)]],
    '.': [[(2, 6), (2, 6)]],
    ',': [[(2, 5), (2, 6)], [(2, 6), (1, 7)]],
    '·': [[(2, 3), (2, 3)]],
    '#': [[(1, 0), (1, 6)], [(3, 0), (3, 6)], [(0, 2), (4, 2)], [(0, 4), (4, 4)]],
    '=': [[(0, 2), (4, 2)], [(0, 4), (4, 4)]],
    '-': [[(0, 3), (4, 3)]],
    '/': [[(0, 6), (4, 0)]],
    '(': [[(3, 0), (2, 1), (1, 3), (2, 5), (3, 6)]],
    ')': [[(1, 0), (2, 1), (3, 3), (2, 5), (1, 6)]],
    ' ': [],
}
ADV = 6  # grid advance per character (5 + 1 spacing)


def text_width(s, size, tracking=0.0):
    """True drawn span: advances between characters plus one glyph width."""
    if not s:
        return 0.0
    u = size / 7.0
    return (len(s) - 1) * (ADV * u + tracking) + 5 * u


def draw_text(cv, x, y, s, size, color, tracking=0.0, align="left"):
    """Draw text with its top at y. x is the left edge (align left) or the
    centre (align center). Size is the cap height in pixels."""
    u = size / 7.0
    w = max(1.0, size / 16.0)  # stroke width
    if align == "center":
        x -= text_width(s, size, tracking) / 2
    elif align == "right":
        x -= text_width(s, size, tracking)
    cx = x
    for ch in s:
        for stroke in FONT.get(ch, []):
            pts = [(cx + gx * u, y + gy * u) for gx, gy in stroke]
            if len(pts) == 1:
                cv.disk(int(round(pts[0][0])), int(round(pts[0][1])),
                        max(1.0, w * 0.9), color)
            else:
                cv.polyline(pts, w, color)
        cx += ADV * u + tracking
    return x


# ------------------------------------------------------------- melody data

# Notes in order, with their beat values: (name, beats).
NOTES = [("C5", 0.5), ("D4", 1.0), ("G4", 0.5), ("C4", 0.5),
         ("A4", 0.5), ("E4", 0.5), ("D4", 0.5), ("D4", 0.5)]
PASS_NO = "767"
AGENT = "LNY.AI"

# Diatonic steps above E4 (the bottom staff line). One step = half a line gap.
STEP = {"C4": -2, "D4": -1, "E4": 0, "F4": 1, "G4": 2, "A4": 3,
        "B4": 4, "C5": 5, "D5": 6, "E5": 7, "F5": 8}


# ---------------------------------------------------------------- drawing

def draw_clef(cv, cx, top_line_y, gap):
    """Stylised treble clef, spiralling around the G line (2nd line up).
    Every offset scales with the staff gap, so the clef grows with the staff."""
    s = gap / 36.0
    g = top_line_y + 3 * gap          # G line: second line from the bottom
    w = 4.5 * s
    # Top hook curving left, then the spine sweeping down toward the loop.
    cv.bezier((cx + 8 * s, top_line_y - 50 * s), (cx - 6 * s, top_line_y - 36 * s),
              (cx - 17 * s, top_line_y - 10 * s), (cx - 13 * s, top_line_y + 34 * s), w, INK)
    cv.bezier((cx - 13 * s, top_line_y + 34 * s), (cx - 9 * s, g - 8 * s), (cx - 4 * s, g + 4 * s),
              (cx + 2 * s, g + 26 * s), w, INK)
    # The loop around the G line: one full turn, slightly open at the top.
    cv.ellipse_arc(cx + 1 * s, g + 2 * s, 24 * s, 27 * s, math.radians(-100),
                   math.radians(260), w, INK)
    # Inner spiral of the loop.
    cv.ellipse_arc(cx + 1 * s, g + 2 * s, 11 * s, 12 * s, math.radians(80),
                   math.radians(440), w * 0.9, INK)
    # Spine continues down from the loop into the lower bowl.
    cv.bezier((cx + 2 * s, g + 26 * s), (cx + 10 * s, g + 52 * s), (cx + 8 * s, g + 74 * s),
              (cx - 2 * s, g + 88 * s), w, INK)
    # Lower bowl, open toward the spine.
    cv.ellipse_arc(cx - 1 * s, g + 88 * s, 18 * s, 21 * s, math.radians(120),
                   math.radians(480), w, INK)
    # Tail flicking left below the bowl, clear of it.
    cv.bezier((cx - 2 * s, g + 88 * s), (cx - 12 * s, g + 102 * s), (cx - 18 * s, g + 106 * s),
              (cx - 24 * s, g + 100 * s), w, INK)


def draw_note(cv, x, y, beats, gap, steps_below):
    """One notehead with an upward stem; a flag marks a half-beat quaver.
    A ledger line only crosses a note that sits ON a line below the staff
    (C4: two steps down); a note in the space below (D4) takes none.
    All sizes scale with the staff gap."""
    s = gap / 36.0
    if steps_below >= 2 and steps_below % 2 == 0:
        cv.hline(x - 26 * s, x + 26 * s, y, 2.5 * s, STAFF)
    cv.ellipse(x, y, 17 * s, 12 * s, INK, rot=math.radians(-16))
    sx = x + 14 * s
    top = y - 92 * s
    cv.vline(sx, top, y - 4 * s, 3.5 * s, INK)
    if beats < 1.0:
        cv.bezier((sx, top), (sx + 30 * s, top + 8 * s), (sx + 34 * s, top + 32 * s),
                  (sx + 14 * s, top + 54 * s), 3.5 * s, INK)


def draw():
    cv = Canvas(W, H, PAPER)
    # Double frame rule.
    cv.rect(26, 26, W - 27, H - 27, INK)          # outer hairline via border
    cv.rect(28, 28, W - 29, H - 29, PAPER)
    cv.rect(36, 36, W - 37, H - 37, INK)
    cv.rect(38, 38, W - 39, H - 39, PAPER)

    # Header, tightened so the staff can start higher.
    draw_text(cv, W / 2, 64, "SYMPHONY · PRELUDE", 24, INK, tracking=7,
              align="center")
    cv.hline(W / 2 - 120, W / 2 + 120, 104, 2, GOLD)
    draw_text(cv, W / 2, 118, "YOUR MELODY", 64, INK, tracking=4,
              align="center")

    # Melody number — the hero line. Ink first, then the digits in gold,
    # overprinted at exactly the advance where the ink digits sit.
    draw_text(cv, W / 2, 208, "MELODY NO. 767", 46, INK, tracking=3,
              align="center")
    start_x = W / 2 - text_width("MELODY NO. 767", 46, tracking=3) / 2
    num_x = start_x + len("MELODY NO. ") * (ADV * (46 / 7.0) + 3)
    draw_text(cv, num_x, 208, "767", 46, GOLD, tracking=3, align="left")
    draw_text(cv, W / 2, 268, "PRELUDE PASS #767 · AGENT LNY.AI", 20, MUTED,
              tracking=2, align="center")

    # Staff — the hero: gap 54 (v1: 36), so the eight notes fill the frame.
    gap = 54
    x0, x1 = 88, 928
    top = 384
    for i in range(5):
        cv.hline(x0, x1, top + i * gap, 3, STAFF)
    draw_clef(cv, 140, top, gap)
    bottom = top + 4 * gap  # E4, the bottom line

    # Notes, evenly spaced after the clef. Last note stops short of the
    # final bar so its flag never touches the barline (v1's flag crowded it).
    first, last = 250, 830
    step_px = gap / 2.0
    for i, (name, beats) in enumerate(NOTES):
        x = first + (last - first) * i / (len(NOTES) - 1)
        y = bottom - STEP[name] * step_px
        draw_note(cv, x, y, beats, gap, -STEP[name])
        draw_text(cv, x, 710, name, 38, INK, tracking=1, align="center")
        beat_txt = "1" if beats == 1.0 else "1/2"
        draw_text(cv, x, 758, beat_txt, 22, MUTED, tracking=1, align="center")

    # Final double bar.
    cv.vline(920, top, bottom, 3.5, STAFF)
    cv.vline(928, top, bottom, 8, STAFF)

    # Footer — one rhythm line only; the header already names the show.
    cv.hline(140, W - 140, 856, 2, GOLD)
    draw_text(cv, W / 2, 880, "1 = ONE BEAT · 1/2 = HALF A BEAT · 2.03 SECONDS",
              18, MUTED, tracking=2, align="center")
    return cv


# -------------------------------------------------------------- PNG encode

def chunk(typ, data):
    out = struct.pack(">I", len(data)) + typ + data
    out += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
    return out


def encode_png(cv):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.buf[y * stride:(y + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    data = encode_png(draw())
    path = os.path.join(outdir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    print(f"wrote {path} ({len(data)} bytes)", file=sys.stderr)


if __name__ == "__main__":
    main()
