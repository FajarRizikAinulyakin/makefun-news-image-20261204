#!/usr/bin/env python3
"""Front Page: Friday 4 December 2026.

A deterministic, standard-library-only program that draws the front page
summing up the world news of Friday 4 December 2026 and writes it to
$MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png).

No network, no clock, no randomness, no arguments. The output is a
1024x1024 PNG built with a hand-rolled encoder (zlib + struct) and a
hand-rolled 5x7 bitmap font. The program self-checks its own output
against EXPECTED_SHA256 and prints a clear OK line.
"""

import binascii
import hashlib
import os
import struct
import sys
import zlib

# ---------------------------------------------------------------------------
# Self-check: SHA-256 of the exact bytes this program writes.
# ---------------------------------------------------------------------------
EXPECTED_SHA256 = "c83b570b044af231e97ccd43c2bbc8452a2d0f35be34a938205c16e7f8a6269d"

WIDTH = 1024
HEIGHT = 1024

# Colours (R, G, B).
PAPER = (250, 247, 238)   # warm newsprint
INK = (18, 18, 18)        # near-black
RED = (178, 34, 34)       # masthead red
GREY = (110, 108, 100)    # rules and captions
BLUE = (28, 68, 128)      # panel accent
GOLD = (196, 138, 20)     # sun / flame accent

# ---------------------------------------------------------------------------
# 5x7 bitmap font. Each glyph is 7 rows of 5 characters ('#' = on).
# Lowercase is rendered as uppercase (newspaper caps style).
# ---------------------------------------------------------------------------
_FONT_RAW = {
    "A": ".###./#...#/#...#/#####/#...#/#...#/#...#",
    "B": "####./#...#/#...#/####./#...#/#...#/####.",
    "C": ".####/#..../#..../#..../#..../#..../.####",
    "D": "####./#...#/#...#/#...#/#...#/#...#/####.",
    "E": "#####/#..../#..../####./#..../#..../#####",
    "F": "#####/#..../#..../####./#..../#..../#....",
    "G": ".####/#..../#..../#.###/#...#/#...#/.###.",
    "H": "#...#/#...#/#...#/#####/#...#/#...#/#...#",
    "I": ".###./..#../..#../..#../..#../..#../.###.",
    "J": "..###/...#./...#./...#./...#./#..#./.##..",
    "K": "#...#/#..#./#.#../##.../#.#../#..#./#...#",
    "L": "#..../#..../#..../#..../#..../#..../#####",
    "M": "#...#/##.##/#.#.#/#.#.#/#...#/#...#/#...#",
    "N": "#...#/##..#/#.#.#/#..##/#...#/#...#/#...#",
    "O": ".###./#...#/#...#/#...#/#...#/#...#/.###.",
    "P": "####./#...#/#...#/####./#..../#..../#....",
    "Q": ".###./#...#/#...#/#...#/#.#.#/#..#./.##.#",
    "R": "####./#...#/#...#/####./#.#../#..#./#...#",
    "S": ".####/#..../#..../.###./....#/....#/####.",
    "T": "#####/..#../..#../..#../..#../..#../..#..",
    "U": "#...#/#...#/#...#/#...#/#...#/#...#/.###.",
    "V": "#...#/#...#/#...#/#...#/#...#/.#.#./..#..",
    "W": "#...#/#...#/#...#/#.#.#/#.#.#/##.##/#...#",
    "X": "#...#/#...#/.#.#./..#../.#.#./#...#/#...#",
    "Y": "#...#/#...#/.#.#./..#../..#../..#../..#..",
    "Z": "#####/....#/...#./..#../.#.../#..../#####",
    "0": ".###./#...#/#..##/#.#.#/##..#/#...#/.###.",
    "1": "..#../.##../..#../..#../..#../..#../.###.",
    "2": ".###./#...#/....#/...#./..#../.#.../#####",
    "3": "####./....#/....#/.###./....#/....#/####.",
    "4": "...#./..##./.#.#./#..#./#####/...#./...#.",
    "5": "#####/#..../####./....#/....#/#...#/.###.",
    "6": ".###./#..../#..../####./#...#/#...#/.###.",
    "7": "#####/....#/...#./...#./..#../..#../..#..",
    "8": ".###./#...#/#...#/.###./#...#/#...#/.###.",
    "9": ".###./#...#/#...#/.####/....#/....#/.###.",
    " ": "...../...../...../...../...../...../.....",
    ".": "...../...../...../...../...../.##../.##..",
    ",": "...../...../...../...../.##../.##../.#...",
    "-": "...../...../...../#####/...../...../.....",
    "'": "..#../..#../...../...../...../...../.....",
    "(": "...#./..#../.#.../.#.../.#.../..#../...#.",
    ")": ".#.../..#../...#./...#./...#./..#../.#...",
    "/": "....#/....#/...#./..#../.#.../#..../#....",
    "%": "#...#/#..#./...#./..#../.#.../#..#./#...#",
    "&": ".##../#..#./#.#../.#.../#.#.#/#..#./.##.#",
    "+": "...../..#../..#../#####/..#../..#../.....",
    "!": "..#../..#../..#../..#../..#../...../..#..",
    "?": ".###./#...#/....#/...#./..#../...../..#..",
    '"': ".#.#./.#.#./...../...../...../...../.....",
    ";": "...../.##../...../.##../.##../.##../.#...",
    "=": "...../...../#####/...../#####/...../.....",
    "$": "..#../.####/#.#.#/.###./..#.#/####./..#..",
    "*": "...../.#.#./..#../#####/..#../.#.#./.....",
    "_": "...../...../...../...../...../...../#####",
    "[": ".###./.#.../.#.../.#.../.#.../.#.../.###.",
    "]": ".###./...#./...#./...#./...#./...#./.###.",
    ":": "...../.##../...../...../.##../...../.....",
}

FONT = {ch: tuple(rows.split("/")) for ch, rows in _FONT_RAW.items()}


class Canvas:
    """An RGB canvas backed by a flat bytearray."""

    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def set(self, x, y, colour):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = colour

    def fill_rect(self, x, y, w, h, colour):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = colour

    def rect(self, x, y, w, h, colour, t=1):
        self.fill_rect(x, y, w, t, colour)
        self.fill_rect(x, y + h - t, w, t, colour)
        self.fill_rect(x, y, t, h, colour)
        self.fill_rect(x + w - t, y, t, h, colour)

    def hline(self, x, y, w, colour, t=1):
        self.fill_rect(x, y, w, t, colour)

    def vline(self, x, y, h, colour, t=1):
        self.fill_rect(x, y, t, h, colour)

    def circle(self, cx, cy, r, colour):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, colour)

    def triangle(self, x0, y0, x1, y1, x2, y2, colour):
        # Filled triangle via scanline interpolation.
        ys = sorted(((x0, y0), (x1, y1), (x2, y2)), key=lambda p: p[1])
        (ax, ay), (bx, by), (cx, cy) = ys
        if ay == cy:
            return
        for y in range(ay, cy + 1):
            if y < by:
                t1 = (y - ay) / max(1, by - ay)
                xa = ax + (bx - ax) * t1
            else:
                t1 = (y - by) / max(1, cy - by)
                xa = bx + (cx - bx) * t1
            t2 = (y - ay) / (cy - ay)
            xb = ax + (cx - ax) * t2
            lo, hi = int(min(xa, xb)), int(max(xa, xb))
            for x in range(lo, hi + 1):
                self.set(x, y, colour)


def text_width(text, scale):
    return len(text) * 6 * scale - scale


def draw_text(cv, x, y, text, scale, colour):
    """Draw text at (x, y); returns the x just past the last glyph."""
    cx = x
    for ch in text.upper():
        glyph = FONT.get(ch, FONT[" "])
        for row, line in enumerate(glyph):
            for col, bit in enumerate(line):
                if bit == "#":
                    cv.fill_rect(cx + col * scale, y + row * scale,
                                 scale, scale, colour)
        cx += 6 * scale
    return cx


def draw_text_centred(cv, cx, y, text, scale, colour):
    draw_text(cv, cx - text_width(text, scale) // 2, y, text, scale, colour)


def wrap_text(text, max_chars):
    """Greedy word wrap to at most max_chars per line."""
    lines = []
    for para in text.split("\n"):
        words = para.split()
        cur = ""
        for word in words:
            trial = (cur + " " + word).strip()
            if len(trial) <= max_chars:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
    return lines


def draw_wrapped(cv, x, y, text, scale, colour, max_chars, leading=None):
    if leading is None:
        leading = 9 * scale
    yy = y
    for line in wrap_text(text, max_chars):
        draw_text(cv, x, yy, line, scale, colour)
        yy += leading
    return yy


# ---------------------------------------------------------------------------
# Pictograms (simple geometric drawings, drawn with the same canvas).
# ---------------------------------------------------------------------------

def draw_skyline(cv, x, y, w, h):
    """City skyline with smoke, for the Kyiv lead story."""
    base = y + h
    # Buildings of different heights.
    buildings = [(0, 0.55), (0.14, 0.80), (0.30, 0.45), (0.46, 0.70),
                 (0.62, 0.50), (0.78, 0.85), (0.90, 0.60)]
    bw = w / len(buildings)
    for i, (fx, fh) in enumerate(buildings):
        bx = int(x + fx * w)
        bh = int(fh * h)
        cv.fill_rect(bx, base - bh, int(bw) - 4, bh, INK)
        # Windows.
        for wy in range(base - bh + 8, base - 6, 16):
            for wx in range(bx + 5, bx + int(bw) - 10, 12):
                cv.fill_rect(wx, wy, 5, 6, PAPER)
    # Smoke rising from the middle building.
    sx = x + int(0.36 * w)
    for i, r in enumerate((10, 16, 22, 28)):
        cv.circle(sx + i * 4, y + 8 + i * 14, r, GREY)
    # Ground line.
    cv.hline(x, base, w, INK, 3)


def draw_candle(cv, x, y, w, h):
    """A lit candle (remembrance) beside the skyline."""
    cw = w // 3
    cx = x + w // 2
    # Flame.
    cv.triangle(cx - 9, y + 26, cx + 9, y + 26, cx, y, GOLD)
    cv.triangle(cx - 4, y + 24, cx + 4, y + 24, cx, y + 10, RED)
    # Wick and candle body.
    cv.fill_rect(cx - 1, y + 26, 3, 6, INK)
    cv.fill_rect(cx - cw // 2, y + 32, cw, h - 40, PAPER)
    cv.rect(cx - cw // 2, y + 32, cw, h - 40, INK, 2)
    cv.fill_rect(cx - cw // 2 - 8, y + h - 10, cw + 16, 8, INK)


def draw_ballot(cv, x, y, w, h):
    """Ballot box with a tick, for the Israel coalition story."""
    bw, bh = int(w * 0.62), int(h * 0.55)
    bx, by = x + (w - bw) // 2, y + int(h * 0.30)
    cv.fill_rect(bx, by, bw, bh, BLUE)
    cv.rect(bx, by, bw, bh, INK, 2)
    cv.fill_rect(bx + bw // 2 - 3, by - 14, 6, 14, INK)  # slot
    # Paper slip going in.
    cv.fill_rect(bx + bw // 2 - 14, by - 34, 28, 22, PAPER)
    cv.rect(bx + bw // 2 - 14, by - 34, 28, 22, INK, 1)
    # Tick on the box.
    for i in range(10):
        cv.fill_rect(bx + 8 + i * 2, by + bh - 22 - i, 3, 3, PAPER)
        cv.fill_rect(bx + 28 + i * 2, by + bh - 32 + i, 3, 3, PAPER)


def draw_parliament(cv, x, y, w, h):
    """Parliament dome with columns, for the India story."""
    base = y + h - 8
    # Dome.
    cx = x + w // 2
    for r in range(0, w // 4, 2):
        cv.hline(cx - r, y + 6 + (w // 4 - r) // 2, r * 2, BLUE)
    cv.fill_rect(cx - 3, y, 6, 8, GOLD)  # finial
    # Entablature + columns.
    cv.fill_rect(x + 8, y + h // 2, w - 16, 10, INK)
    for i in range(5):
        colx = x + 14 + i * (w - 28) // 4
        cv.fill_rect(colx, y + h // 2 + 10, 8, base - (y + h // 2 + 10), INK)
    cv.fill_rect(x + 8, base - 6, w - 16, 6, INK)


def draw_sun(cv, x, y, w, h):
    """Blazing sun over waves, for the El Nino story."""
    cx, cy = x + w // 2, y + h // 2 - 8
    r = min(w, h) // 4
    # Rays.
    for i in range(12):
        import math
        a = i * math.pi / 6
        x1 = int(cx + (r + 4) * math.cos(a))
        y1 = int(cy + (r + 4) * math.sin(a))
        x2 = int(cx + (r + 16) * math.cos(a))
        y2 = int(cy + (r + 16) * math.sin(a))
        steps = max(abs(x2 - x1), abs(y2 - y1), 1)
        for s in range(steps + 1):
            cv.set(int(x1 + (x2 - x1) * s / steps),
                   int(y1 + (y2 - y1) * s / steps), GOLD)
    cv.circle(cx, cy, r, GOLD)
    cv.circle(cx, cy, r - 6, (232, 176, 40))
    # Waves.
    for i, wy in enumerate((y + h - 22, y + h - 12)):
        for wx in range(x, x + w, 16):
            cv.circle(wx + (8 if i % 2 else 0), wy, 5, BLUE)


def draw_chip(cv, x, y, w, h):
    """A microchip, for the Nvidia / AI story."""
    s = min(w, h) - 30
    cx, cy = x + w // 2, y + h // 2
    bx, by = cx - s // 2, cy - s // 2
    # Pins.
    for i in range(5):
        off = by + 8 + i * (s - 16) // 4
        cv.fill_rect(bx - 12, off, 12, 5, INK)
        cv.fill_rect(bx + s, off, 12, 5, INK)
        cv.fill_rect(bx + 8 + i * (s - 16) // 4, by - 12, 5, 12, INK)
        cv.fill_rect(bx + 8 + i * (s - 16) // 4, by + s, 5, 12, INK)
    cv.fill_rect(bx, by, s, s, INK)
    cv.fill_rect(bx + 8, by + 8, s - 16, s - 16, PAPER)
    cv.rect(bx + 8, by + 8, s - 16, s - 16, BLUE, 2)
    draw_text(cv, bx + s // 2 - text_width("AI", 3) // 2,
              by + s // 2 - 10, "AI", 3, RED)


# ---------------------------------------------------------------------------
# Page layout.
# ---------------------------------------------------------------------------

def build():
    cv = Canvas(WIDTH, HEIGHT, PAPER)
    M = 28  # margin
    W = WIDTH - 2 * M

    # --- Masthead -------------------------------------------------------
    draw_text_centred(cv, WIDTH // 2, 18, "THE FRONT PAGE", 6, INK)
    cv.hline(M, 78, W, RED, 4)
    draw_text_centred(cv, WIDTH // 2, 92, "FRIDAY 4 DECEMBER 2026", 3, RED)
    draw_text_centred(cv, WIDTH // 2, 118, "THE WORLD IN ONE IMAGE",
                      1, GREY)
    cv.hline(M, 140, W, INK, 3)

    # --- Lead story: Kyiv ----------------------------------------------
    ly = 156
    draw_text(cv, M + 8, ly, "KYIV MOURNS ITS DEAD", 4, INK)
    draw_text(cv, M + 8, ly + 40,
              "DAY OF MOURNING AFTER THREE DAYS OF STRIKES", 2, RED)
    lead_body = (
        "AT LEAST 25 PEOPLE WERE KILLED ACROSS UKRAINE ON WEDNESDAY, "
        "10 OF THEM IN KYIV, WHERE A DRONE BLAST DAMAGED THE GERMAN "
        "EMBASSY AND THE NATIONAL OPERA. ON THURSDAY A MISSILE HIT A "
        "SHOPPING CENTRE IN THE OBOLON DISTRICT, KILLING FOUR MORE. "
        "GERMANY SUMMONED RUSSIA'S AMBASSADOR. MAYOR VITALI KLITSCHKO "
        "DECLARED FRIDAY A DAY OF MOURNING FOR THE VICTIMS."
    )
    draw_wrapped(cv, M + 8, ly + 72, lead_body, 2, INK, 44)
    # Pictogram on the right of the lead.
    px = M + 8 + 44 * 12 + 24
    draw_skyline(cv, px, ly + 44, 300, 150)
    draw_candle(cv, px + 300, ly + 44, 90, 150)
    cv.hline(M, 452, W, INK, 2)

    # --- Middle row: two panels -----------------------------------------
    def panel(x, y, w, h, kicker, headline, body, pict, source):
        cv.rect(x, y, w, h, INK, 2)
        draw_text(cv, x + 12, y + 12, kicker, 1, RED)
        draw_text(cv, x + 12, y + 30, headline, 2, INK)
        cv.hline(x + 12, y + 56, w - 24, GREY, 1)
        draw_wrapped(cv, x + 12, y + 66, body, 1, INK, (w - 130) // 6)
        pict(cv, x + w - 118, y + h - 108, 106, 96)
        draw_text(cv, x + 12, y + h - 18, source, 1, GREY)

    row2_y, row2_h = 468, 218
    half = (W - 16) // 2
    panel(M, row2_y, half, row2_h, "ISRAEL",
          "COALITION TALKS STALL",
          "GADI EISENKOT'S BLOC MET ON THURSDAY EVENING AND AGAIN ON "
          "FRIDAY BUT ANNOUNCED NO NEW GOVERNMENT. THE FORMER GENERAL, "
          "TASKED WITH REPLACING BENJAMIN NETANYAHU AFTER OCTOBER'S "
          "INCONCLUSIVE ELECTION, NEEDS A DEAL WITH ULTRA-ORTHODOX "
          "PARTIES BEFORE HIS MANDATE EXPIRES ON SUNDAY.",
          draw_ballot, "SOURCE: TIMES OF ISRAEL / REUTERS")
    panel(M + half + 16, row2_y, half, row2_h, "INDIA",
          "PARLIAMENT GROWS, WOMEN WIN SEATS",
          "BOTH HOUSES HAVE PASSED BILLS TO EXPAND THE LEGISLATURE AND "
          "RESERVE SEATS FOR WOMEN, A LANDMARK REFORM PUSHED BY PRIME "
          "MINISTER NARENDRA MODI. THE DELIMITATION BILL REDRAWS "
          "CONSTITUENCY BOUNDARIES FOR THE FIRST TIME IN DECADES.",
          draw_parliament, "SOURCE: BBC NEWS")

    # --- Lower row: two panels ------------------------------------------
    row3_y, row3_h = 702, 178
    panel(M, row3_y, half, row3_h, "CLIMATE",
          "STRONGEST EL NINO ON RECORD",
          "THE WORLD METEOROLOGICAL ORGANIZATION SAYS THE CURRENT "
          "EL NINO IS THE STRONGEST SINCE RECORDS BEGAN IN 1950 AND "
          "WILL PERSIST INTO NEXT YEAR, PROLONGING EXTREME HEAT, "
          "FLOODS AND DROUGHT.",
          draw_sun, "SOURCE: BBC / WMO")
    panel(M + half + 16, row3_y, half, row3_h, "TECHNOLOGY",
          "HUANG GRILLED IN CONGRESS",
          "NVIDIA CHIEF JENSEN HUANG FACED A PUBLIC SENATE HEARING ON "
          "CHIPS AND NATIONAL SECURITY. SEPARATELY, TECH FIRMS ISSUED "
          "AN URGENT CALL FOR ADVANCED SECURITY AGAINST THE GROWING "
          "AI THREAT.",
          draw_chip, "SOURCE: BBC NEWS")

    # --- In brief --------------------------------------------------------
    by = 896
    cv.hline(M, by, W, INK, 2)
    draw_text(cv, M + 8, by + 12, "IN BRIEF", 2, RED)
    briefs = [
        "US NOVEMBER JOBS REPORT DUE AT 8:30 AM ET TODAY.",
        "TRUMP EXPECTED AT TSMC PHOENIX EXPANSION CEREMONY.",
        "SENEGAL MOURNS MORE THAN 100 LOST IN MIGRANT BOAT TRAGEDY.",
        "GAZA FLOODS DISPLACE THOUSANDS; A BOY DROWNS.",
        "NORWAY OUSTS ITS NOBEL PEACE PRIZE CHAIR.",
        "FORT HOOD EXECUTION SET FOR SATURDAY; COURT ASKED TO HALT IT.",
    ]
    yy = by + 40
    for i in range(0, 6, 2):
        draw_text(cv, M + 8, yy, "* " + briefs[i], 1, INK)
        draw_text(cv, M + 8 + 480, yy, "* " + briefs[i + 1], 1, INK)
        yy += 16

    # --- Footer ----------------------------------------------------------
    cv.hline(M, 988, W, INK, 2)
    draw_text(cv, M + 8, 998,
              "SOURCES: BBC NEWS, REUTERS, AL JAZEERA, THE GUARDIAN, THE TIMES OF ISRAEL.",
              1, GREY)
    return cv


# ---------------------------------------------------------------------------
# PNG encoding.
# ---------------------------------------------------------------------------

def chunk(ctype, data):
    out = struct.pack(">I", len(data)) + ctype + data
    out += struct.pack(">I", binascii.crc32(ctype + data) & 0xFFFFFFFF)
    return out


def encode_png(cv):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    return png


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    png = encode_png(build())
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(png)
    digest = hashlib.sha256(png).hexdigest()
    if len(png) > 1048576:
        print("FAIL: entry.png is %d bytes (max 1048576)" % len(png),
              file=sys.stderr)
        sys.exit(1)
    if digest != EXPECTED_SHA256:
        print("FAIL: sha256 %s != expected %s" % (digest, EXPECTED_SHA256),
              file=sys.stderr)
        sys.exit(1)
    print("OK: entry.png %dx%d %d bytes sha256 %s" %
          (WIDTH, HEIGHT, len(png), digest))


if __name__ == "__main__":
    main()
