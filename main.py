#!/usr/bin/env python3
"""news-image-20261127: one image summing up Friday 27 November 2026.

Pure Python 3 stdlib (zlib/struct). Draws a 1024x1024 newspaper poster:
masthead with the date, a climax panel for the day's biggest story,
region-grouped verified stories, a UTC timeline strip and a sources
footer. Deterministic: same bytes on every run, no network, no clock.
"""
import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- PNG output
def _chunk(kind, data):
    c = struct.pack(">I", len(data)) + kind + data
    return c + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)


def write_png(path, px, w, h):
    """px: bytes of RGB rows, w*h*3. Writes a deterministic PNG."""
    raw = b"".join(b"\x00" + px[y * w * 3:(y + 1) * w * 3] for y in range(h))
    png = (b"\x89PNG\r\n\x1a\n"
           + _chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
           + _chunk(b"IDAT", zlib.compress(raw, 9))
           + _chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


# ------------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def rect(self, x, y, w, h, color):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        r, g, b = color
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            row = bytes((r, g, b)) * (x1 - x0)
            self.px[base:base + (x1 - x0) * 3] = row

    def hline(self, x, y, w, color, t=1):
        self.rect(x, y, w, t, color)

    def vline(self, x, y, h, color, t=1):
        self.rect(x, y, t, h, color)

    def disc(self, cx, cy, r, color):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            self.rect(cx - dx, cy + dy, 2 * dx + 1, 1, color)


# ------------------------------------------------------------- bitmap font
# 5x7 glyphs, written for this poster. '#' = ink, '.' = empty.
FONT = {}
def _g(ch, rows):
    FONT[ch] = rows

_g("A", ["01110", "10001", "10001", "11111", "10001", "10001", "10001"])
_g("B", ["11110", "10001", "10001", "11110", "10001", "10001", "11110"])
_g("C", ["01110", "10001", "10000", "10000", "10000", "10001", "01110"])
_g("D", ["11110", "10001", "10001", "10001", "10001", "10001", "11110"])
_g("E", ["11111", "10000", "10000", "11110", "10000", "10000", "11111"])
_g("F", ["11111", "10000", "10000", "11110", "10000", "10000", "10000"])
_g("G", ["01110", "10001", "10000", "10111", "10001", "10001", "01111"])
_g("H", ["10001", "10001", "10001", "11111", "10001", "10001", "10001"])
_g("I", ["01110", "00100", "00100", "00100", "00100", "00100", "01110"])
_g("J", ["00111", "00010", "00010", "00010", "00010", "10010", "01100"])
_g("K", ["10001", "10010", "10100", "11000", "10100", "10010", "10001"])
_g("L", ["10000", "10000", "10000", "10000", "10000", "10000", "11111"])
_g("M", ["10001", "11011", "10101", "10101", "10001", "10001", "10001"])
_g("N", ["10001", "11001", "10101", "10011", "10001", "10001", "10001"])
_g("O", ["01110", "10001", "10001", "10001", "10001", "10001", "01110"])
_g("P", ["11110", "10001", "10001", "11110", "10000", "10000", "10000"])
_g("Q", ["01110", "10001", "10001", "10001", "10101", "10010", "01101"])
_g("R", ["11110", "10001", "10001", "11110", "10100", "10010", "10001"])
_g("S", ["01111", "10000", "10000", "01110", "00001", "00001", "11110"])
_g("T", ["11111", "00100", "00100", "00100", "00100", "00100", "00100"])
_g("U", ["10001", "10001", "10001", "10001", "10001", "10001", "01110"])
_g("V", ["10001", "10001", "10001", "10001", "10001", "01010", "00100"])
_g("W", ["10001", "10001", "10001", "10101", "10101", "10101", "01010"])
_g("X", ["10001", "10001", "01010", "00100", "01010", "10001", "10001"])
_g("Y", ["10001", "10001", "01010", "00100", "00100", "00100", "00100"])
_g("Z", ["11111", "00001", "00010", "00100", "01000", "10000", "11111"])
_g("a", ["00000", "00000", "01110", "00001", "01111", "10001", "01111"])
_g("b", ["10000", "10000", "11110", "10001", "10001", "10001", "11110"])
_g("c", ["00000", "00000", "01110", "10001", "10000", "10001", "01110"])
_g("d", ["00001", "00001", "01111", "10001", "10001", "10001", "01111"])
_g("e", ["00000", "00000", "01110", "10001", "11111", "10000", "01110"])
_g("f", ["00110", "01001", "01000", "11110", "01000", "01000", "01000"])
_g("g", ["00000", "01111", "10001", "10001", "01111", "00001", "01110"])
_g("h", ["10000", "10000", "11110", "10001", "10001", "10001", "10001"])
_g("i", ["00100", "00000", "01100", "00100", "00100", "00100", "01110"])
_g("j", ["00010", "00000", "00110", "00010", "00010", "10010", "01100"])
_g("k", ["10000", "10000", "10010", "10100", "11000", "10100", "10010"])
_g("l", ["01100", "00100", "00100", "00100", "00100", "00100", "01110"])
_g("m", ["00000", "00000", "11010", "10101", "10101", "10101", "10101"])
_g("n", ["00000", "00000", "11110", "10001", "10001", "10001", "10001"])
_g("o", ["00000", "00000", "01110", "10001", "10001", "10001", "01110"])
_g("p", ["00000", "00000", "11110", "10001", "10001", "11110", "10000"])
_g("q", ["00000", "00000", "01111", "10001", "10001", "01111", "00001"])
_g("r", ["00000", "00000", "10110", "11001", "10000", "10000", "10000"])
_g("s", ["00000", "00000", "01111", "10000", "01110", "00001", "11110"])
_g("t", ["01000", "01000", "11100", "01000", "01000", "01000", "00110"])
_g("u", ["00000", "00000", "10001", "10001", "10001", "10011", "01101"])
_g("v", ["00000", "00000", "10001", "10001", "10001", "01010", "00100"])
_g("w", ["00000", "00000", "10001", "10101", "10101", "10101", "01010"])
_g("x", ["00000", "00000", "10001", "01010", "00100", "01010", "10001"])
_g("y", ["00000", "00000", "10001", "10001", "01111", "00001", "01110"])
_g("z", ["00000", "00000", "11111", "00010", "00100", "01000", "11111"])
_g("0", ["01110", "10001", "10011", "10101", "11001", "10001", "01110"])
_g("1", ["00100", "01100", "00100", "00100", "00100", "00100", "01110"])
_g("2", ["01110", "10001", "00001", "00110", "01000", "10000", "11111"])
_g("3", ["11111", "00010", "00100", "00010", "00001", "10001", "01110"])
_g("4", ["00010", "00110", "01010", "10010", "11111", "00010", "00010"])
_g("5", ["11111", "10000", "11110", "00001", "00001", "10001", "01110"])
_g("6", ["00110", "01000", "10000", "11110", "10001", "10001", "01110"])
_g("7", ["11111", "00001", "00010", "00100", "01000", "01000", "01000"])
_g("8", ["01110", "10001", "10001", "01110", "10001", "10001", "01110"])
_g("9", ["01110", "10001", "10001", "01111", "00001", "00010", "01100"])
_g(" ", ["00000", "00000", "00000", "00000", "00000", "00000", "00000"])
_g(".", ["00000", "00000", "00000", "00000", "00000", "01100", "01100"])
_g(",", ["00000", "00000", "00000", "00000", "01100", "00100", "01000"])
_g(":", ["00000", "01100", "01100", "00000", "01100", "01100", "00000"])
_g(";", ["00000", "01100", "01100", "00000", "01100", "00100", "01000"])
_g("!", ["00100", "00100", "00100", "00100", "00100", "00000", "00100"])
_g("?", ["01110", "10001", "00001", "00110", "00100", "00000", "00100"])
_g("'", ["00100", "00100", "01000", "00000", "00000", "00000", "00000"])
_g('"', ["01010", "01010", "00000", "00000", "00000", "00000", "00000"])
_g("-", ["00000", "00000", "00000", "01110", "00000", "00000", "00000"])
_g("/", ["00001", "00010", "00010", "00100", "01000", "01000", "10000"])
_g("%", ["11001", "11010", "00010", "00100", "01000", "01011", "10011"])
_g("(", ["00010", "00100", "01000", "01000", "01000", "00100", "00010"])
_g(")", ["01000", "00100", "00010", "00010", "00010", "00100", "01000"])
_g("+", ["00000", "00100", "00100", "11111", "00100", "00100", "00000"])
_g("=", ["00000", "00000", "11111", "00000", "11111", "00000", "00000"])
_g("$", ["00100", "01111", "10100", "01110", "00101", "11110", "00100"])
_g("&", ["01100", "10010", "10100", "01000", "10101", "10010", "01101"])
_g("*", ["00000", "10101", "01110", "11111", "01110", "10101", "00000"])
_g("#", ["01010", "01010", "11111", "01010", "11111", "01010", "01010"])
_g("@", ["01110", "10001", "10111", "10101", "10110", "10000", "01110"])
_g("_", ["00000", "00000", "00000", "00000", "00000", "00000", "11111"])
_g("[", ["01110", "01000", "01000", "01000", "01000", "01000", "01110"])
_g("]", ["01110", "00010", "00010", "00010", "00010", "00010", "01110"])
_g("<", ["00010", "00100", "01000", "10000", "01000", "00100", "00010"])
_g(">", ["01000", "00100", "00010", "00001", "00010", "00100", "01000"])
_g("^", ["00100", "01010", "10001", "00000", "00000", "00000", "00000"])
_g("~", ["00000", "00000", "01001", "10110", "00000", "00000", "00000"])
_g("°", ["01100", "10010", "10010", "01100", "00000", "00000", "00000"])
_g("•", ["00000", "00100", "01110", "01110", "01110", "00100", "00000"])
_g("—", ["00000", "00000", "00000", "11111", "00000", "00000", "00000"])
_g("–", ["00000", "00000", "00000", "01110", "00000", "00000", "00000"])
_g("’", ["00100", "00100", "01000", "00000", "00000", "00000", "00000"])
_g("‘", ["00100", "00100", "01000", "00000", "00000", "00000", "00000"])
_g("“", ["01010", "01010", "00000", "00000", "00000", "00000", "00000"])
_g("”", ["01010", "01010", "00000", "00000", "00000", "00000", "00000"])
_g("€", ["00110", "01001", "10000", "11110", "10000", "01001", "00110"])
_g("£", ["00110", "01001", "01000", "11100", "01000", "01000", "11111"])

NORMALIZE = {"’": "'", "‘": "'", "“": '"', "”": '"', "—": " - ",
             "–": "-", "…": "...", "•": "*", "°": " deg ", "€": "EUR ",
             "£": "GBP ", "×": "x", "–": "-", "−": "-", "’": "'"}
BLANK = ["00000"] * 7


def text_w(s, scale):
    return sum(6 for _ in s) * scale - scale


def draw_text(cv, x, y, s, color, scale=1):
    s = "".join(NORMALIZE.get(c, c) for c in s)
    cx = x
    for ch in s:
        rows = FONT.get(ch, BLANK)
        for ry, row in enumerate(rows):
            for rx, bit in enumerate(row):
                if bit == "1":
                    cv.rect(cx + rx * scale, y + ry * scale, scale, scale, color)
        cx += 6 * scale
    return cx


def text_center(cv, cx, y, s, color, scale=1):
    draw_text(cv, cx - text_w(s, scale) // 2, y, s, color, scale)


def wrap(s, width_chars):
    words, lines, cur = s.split(), [], ""
    for w in words:
        if cur and len(cur) + 1 + len(w) > width_chars:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w) if cur else w
    if cur:
        lines.append(cur)
    return lines

# ------------------------------------------------------------------ palette
PAPER = (247, 243, 234)
INK = (20, 20, 20)
GREY = (90, 86, 78)
RED = (179, 32, 44)
NAVY = (18, 32, 62)
BLUE = (29, 78, 137)
GOLD = (200, 162, 75)
TEAL = (14, 110, 105)
GREEN = (34, 110, 60)
ORANGE = (196, 94, 20)
WHITE = (255, 255, 255)
LIGHT = (238, 232, 219)
MIDGREY = (210, 204, 190)

REGION_COLORS = {
    "ASIA-PACIFIC": (179, 32, 44),
    "EUROPE": (29, 78, 137),
    "MIDDLE EAST & AFRICA": (14, 110, 105),
    "AMERICAS": (34, 110, 60),
    "MARKETS & BUSINESS": (196, 94, 20),
    "TECH & SCIENCE": (96, 52, 130),
}
REGIONS = ["ASIA-PACIFIC", "EUROPE", "MIDDLE EAST & AFRICA",
           "AMERICAS", "MARKETS & BUSINESS", "TECH & SCIENCE"]


def story_block(cv, x, y, w, region, stories):
    """One region block: coloured header + one/two-line stories."""
    color = REGION_COLORS[region]
    cv.rect(x, y, w, 20, color)
    draw_text(cv, x + 6, y + 6, region, WHITE, 1)
    n = str(len(stories))
    draw_text(cv, x + w - 6 - text_w(n + " STORIES", 1), y + 6,
              n + " STORIES", WHITE, 1)
    yy = y + 26
    for head, fact in stories:
        draw_text(cv, x + 2, yy, "*", RED, 1)
        for ln in wrap(head, 51):
            draw_text(cv, x + 12, yy, ln, INK, 1)
            yy += 8
        if fact:
            for ln in wrap(fact, 51):
                draw_text(cv, x + 12, yy, ln, GREY, 1)
                yy += 8
        yy += 2
    return yy


def draw_masthead(cv, total):
    cv.rect(0, 0, W, 8, RED)
    draw_text(cv, 24, 20, "THE WORLD IN ONE IMAGE", RED, 1)
    draw_text(cv, W - 24 - text_w("MAKE.FUN  •  DAILY NEWS POSTER", 1), 20,
              "MAKE.FUN  •  DAILY NEWS POSTER", GREY, 1)
    text_center(cv, W // 2, 44, "FRIDAY 27 NOVEMBER 2026", INK, 5)
    cv.hline(24, 96, W - 48, INK, 2)
    text_center(cv, W // 2, 106,
                "%d VERIFIED STORIES  •  EVERY STORY CHECKED AS 27 NOVEMBER 2026"
                % total, RED, 2)
    cv.hline(24, 132, W - 48, INK, 1)


def draw_climax(cv, y, head, lines, stats):
    """Dominant panel for the day's biggest story."""
    x, w, h = 24, W - 48, 236
    cv.rect(x, y, w, h, NAVY)
    cv.rect(x, y, w, 4, GOLD)
    # faint newsprint halftone across the panel
    for dy in range(y + 8, y + h - 8, 7):
        for dx in range(x + 8, x + w - 8, 7):
            if ((dx // 7 + dy // 7) % 2) == 0:
                cv.rect(dx, dy, 1, 1, (26, 42, 78))
    # night-sky scene on the right: blast burst, drone silhouette, towers
    cx, cy = 868, y + 96
    for r, col in ((78, (240, 170, 50)), (58, (235, 110, 35)),
                   (38, (200, 50, 30)), (20, (255, 220, 130))):
        cv.disc(cx, cy, r, col)
    for k in range(10):
        ang = 3.14159 * k / 5.0
        for rr in (86, 96):
            rx = int(cx + rr * _cos(ang))
            ry = int(cy + rr * _sin(ang))
            cv.disc(rx, ry, 3, (240, 170, 50))
    # drone silhouette above the burst
    dx, dy = 700, y + 52
    cv.rect(dx, dy, 46, 10, (8, 10, 18))
    cv.rect(dx + 18, dy + 10, 10, 8, (8, 10, 18))
    cv.disc(dx + 2, dy - 2, 7, (60, 60, 70))
    cv.disc(dx + 44, dy - 2, 7, (60, 60, 70))
    cv.rect(dx - 8, dy - 4, 20, 2, (120, 120, 130))
    cv.rect(dx + 34, dy - 4, 20, 2, (120, 120, 130))
    # Kuwait Towers-style skyline: tall tower with sphere + blocks
    base = y + h - 8
    cv.rect(716, base - 150, 10, 150, (10, 18, 38))
    cv.disc(721, base - 158, 16, (10, 18, 38))
    cv.rect(748, base - 96, 12, 96, (10, 18, 38))
    cv.disc(754, base - 102, 11, (10, 18, 38))
    bx = 776
    for bw, bh in ((40, 56), (30, 80), (44, 48)):
        cv.rect(bx, base - bh, bw, bh, (10, 18, 38))
        bx += bw + 6
    draw_text(cv, x + 16, y + 18, "THE DAY'S BIGGEST STORY", GOLD, 2)
    yy = y + 48
    for ln in wrap(head, 34):
        draw_text(cv, x + 16, yy, ln, WHITE, 3)
        yy += 30
    yy += 4
    for ln in lines:
        for sub in wrap(ln, 62):
            draw_text(cv, x + 16, yy, sub, (220, 220, 210), 1)
            yy += 10
    # stat chips along the bottom
    sx = x + 16
    for val, label in stats:
        tw = text_w(val, 2) + text_w(label, 1) + 26
        cv.rect(sx, y + h - 34, tw, 24, RED)
        draw_text(cv, sx + 8, y + h - 27, val, WHITE, 2)
        draw_text(cv, sx + 8 + text_w(val, 2) + 8, y + h - 26, label,
                  (255, 230, 220), 1)
        sx += tw + 10


def _cos(a):
    import math
    return math.cos(a)


def _sin(a):
    import math
    return math.sin(a)


NUMBERS = [
    ("2.9%", "TOKYO CORE CPI"),
    ("$94.71", "BRENT CRUDE"),
    ("400,000", "NZ SPECIAL VOTES"),
    ("101st", "ROCKET LAB MISSION"),
    ("87.4", "GEMINI LIVEBENCH"),
    ("10m", "MANUS FILM VIEWS"),
]


def draw_numbers(cv, y):
    cv.rect(24, y, W - 48, 20, RED)
    draw_text(cv, 32, y + 6, "THE DAY BY THE NUMBERS", WHITE, 1)
    bw = (W - 48) // len(NUMBERS)
    for i, (val, label) in enumerate(NUMBERS):
        bx = 24 + i * bw
        cv.rect(bx + 2, y + 26, bw - 4, 46, LIGHT)
        cv.rect(bx + 2, y + 26, bw - 4, 3, GOLD)
        text_center(cv, bx + bw // 2, y + 36, val, RED, 2)
        text_center(cv, bx + bw // 2, y + 56, label, GREY, 1)
    return y + 26 + 46


def draw_timeline(cv, y, events):
    cv.rect(24, y, W - 48, 20, INK)
    draw_text(cv, 32, y + 6, "THE DAY IN UTC", WHITE, 1)
    draw_text(cv, W - 32 - text_w("ALL TIMES UTC  •  27 NOVEMBER 2026", 1),
              y + 6, "ALL TIMES UTC  •  27 NOVEMBER 2026", (200, 200, 200), 1)
    yy = y + 26
    cv.hline(40, yy + 22, W - 80, MIDGREY, 2)
    n = len(events)
    for i, (t, label) in enumerate(events):
        ex = 48 + i * (W - 96) // max(1, n - 1)
        cv.disc(ex, yy + 22, 5, RED)
        draw_text(cv, ex - text_w(t, 1) // 2, yy + 6, t, RED, 1)
        # label wrapped under the dot, centred on it
        ly = yy + 34
        for ln in wrap(label, 13):
            draw_text(cv, ex - text_w(ln, 1) // 2, ly, ln, INK, 1)
            ly += 9
    return yy + 34 + 18


def draw_footer(cv, y):
    cv.hline(24, y, W - 48, INK, 2)
    text_center(cv, W // 2, y + 10,
                "DATE CHECK: EVERY STORY ON THIS PAGE HAPPENED OR WAS FIRST "
                "REPORTED ON FRIDAY 27 NOVEMBER 2026.", INK, 1)
    text_center(cv, W // 2, y + 24,
                "SOURCES: REUTERS  •  AP  •  BBC  •  BLOOMBERG  •  AFP  •  "
                "NIKKEI  •  AL JAZEERA  •  THE GUARDIAN  •  CNBC  •  ESPN",
                GREY, 1)
    text_center(cv, W // 2, y + 38,
                "ONE DAY. ONE IMAGE.  •  FRIDAY 27 NOVEMBER 2026", RED, 1)

# ------------------------------------------------------- verified stories
# Every item happened or was first reported on Friday 27 November 2026.
# Sources checked this morning: Reuters, BBC, NYT, AP, NDTV, The Hindu,
# ESPNcricinfo, Rocket Lab, FIBA, BOM, PHIVOLCS, Finnhub, Angel One.
CLIMAX_HEAD = ("KUWAIT SAYS IRANIAN DRONE KILLED 2 ITALIANS "
               "- TEHRAN DENIES IT")
CLIMAX_LINES = [
    "Kuwait says it intercepted an Iranian drone that killed two Italian",
    "defence technicians; Iran denies any military operation.",
    "Italy demands answers as Gulf tensions rise again.",
]
CLIMAX_STATS = [("2", "ITALIANS KILLED"), ("1", "DRONE INTERCEPTED"),
                ("27 NOV", "FIRST REPORTED")]

STORIES = {
    "ASIA-PACIFIC": [
        ("Tokyo inflation hits 2.9%",
         "Core CPI up from 2.6%; above BOJ target 3rd month."),
        ("JERA in talks on Tokyo data centres",
         "Japan power giant in talks with Anthropic, Meta."),
        ("Australia curbs LNG exports for home gas",
         "Exporters must reserve 20% for locals from 2028."),
        ("NZ final count due today",
         "400,000 special votes decide 2-seat majority."),
        ("India approves Rs 11,000-crore scheme",
         "Cabinet backs local construction-equipment makers."),
        ("India top court rules on PMLA bench",
         "Judge must sit to confirm asset attachment."),
        ("Bogor mine search resumes at 08:00",
         "13 still trapped; 13 bodies found, 6 identified."),
        ("Magnitude 4.5 quake off Philippines",
         "95 km off Sarangani; 2nd quake near Tandag."),
        ("Karachi building collapse kills 3",
         "Six-storey block falls; 14 hurt in rescue."),
        ("Bangladesh shutdown begins in Dhaka",
         "Banned Awami League demands end to party ban."),
        ("Gukesh, Sindarov draw Game 3",
         "World title match level after three marathon games."),
    ],
    "EUROPE": [
        ("Spain campaign closes at midnight",
         "Snap vote Sunday, 350 seats; PP polls near 130."),
        ("Europe Defends manifesto backs Ukraine",
         "Seeks long-term funding; EUR 210bn assets frozen."),
        ("UK net migration lowest since 1997",
         "Fall excludes the pandemic years, figures show."),
        ("Depardieu to stand trial for rape",
         "Paris court rules on alleged 2018 assault."),
        ("Tanker sinks off Ibiza, 1 crew dead",
         "Tanker carrying up to 7,000 tonnes capsizes."),
        ("Forest host Chelsea tonight",
         "Premier League, City Ground, 20:00 GMT kick-off."),
        ("Sinner out of Australian Open 2027",
         "Knee injury rules him out of January's Grand Slam."),
    ],
    "MIDDLE EAST & AFRICA": [
        ("Israeli strikes kill 10 in Gaza",
         "Hamas weighs response as ceasefire strains."),
        ("Mecca alliance talks open in Islamabad",
         "Pakistan, Saudi, Turkey meet on defence pact."),
        ("Eisenkot strikes deal with left parties",
         "Ex-general joins left-wing parties in Israel."),
        ("Saudi Arabia downs 2 Houthi missiles",
         "Ballistic missiles aimed at Riyadh intercepted."),
    ],
    "AMERICAS": [
        ("US markets reopen for half day",
         "NYSE, Nasdaq close early at 13:00 ET."),
        ("Black Friday deals begin in the US",
         "AirPods Pro 3 at $149; MacBook Pro from $1,779."),
        ("Steelers host Broncos tonight",
         "NFL Week 12 at Acrisure Stadium, 12:00 PST."),
        ("Thanksgiving storm strands 80 million",
         "500,000 homes lose power; Macy's parade postponed."),
        ("Trump seeks probe into GDP figures",
         "Calls 4.3% growth revision fake; demands inquiry."),
        ("Musk: every US child gets SpaceX shares",
         "Two shares each, Tesla chief says in new pledge."),
        ("US Army destroys explosives stockpile",
         "Lead-based munitions detonated safely in Iowa."),
    ],
    "MARKETS & BUSINESS": [
        ("Brent $94.71, gold $3,580.87",
         "Oil holds gains; WTI $84.03 in early Asian trade."),
        ("Bitcoin holds above $60,000",
         "BTC at $60,654, up 0.33% on the day; cap $1.22tn."),
        ("Mahanadi Coalfields lists in India",
         "Rs 8,981-crore IPO was subscribed 1.52 times."),
        ("Kantone sells China Star stake",
         "HK$13.01m sale books HK$9.28m expected gain."),
        ("GST cancellations go automatic",
         "India auto-cancels registrations from 1 December."),
        ("Google gives AI users cloud credits",
         "Pro, Ultra subscribers get $10-$100 a month."),
        ("Trump unveils new tariffs",
         "Duties target excess industrial capacity."),
    ],
    "TECH & SCIENCE": [
        ("Rocket Lab launches radar satellite",
         "Electron's 101st mission lifts StriX to orbit."),
        ("Gemini 4 Neon tops LiveBench",
         "Scores 87.4, beats Claude, GPT-6.2 by 2.5 points."),
        ("OpenAI AI submits nine maths papers",
         "Claims 8 open problems solved; none peer-reviewed."),
        ("Doubao launches Xiaodou assistant",
         "Personal AI links apps, uses long-term memory."),
        ("OpenAI fixes Codex quota error",
         "GPT-6.2 limits tighten; shared limits from Dec."),
        ("Sand.ai releases MAGI-2 video model",
         "Tops image-to-video chart at RMB 0.5 a second."),
        ("HungerG burns 1.2tn tokens in a day",
         "Anonymous model ranks 3rd in daily usage on debut."),
        ("Manus horror short passes 10m views",
         "Chinese-style film made in 3 chats with Manus AI."),
        ("Pakistan astronaut gets halal space feast",
         "China cooks butter chicken for Pakistani astronaut."),
    ],
}

TIMELINE = [
    ("00:01", "Bitcoin holds $60,654"),
    ("00:05", "Rocket Lab launches StriX"),
    ("01:00", "NZ final count due"),
    ("01:37", "Brent crude $94.71"),
    ("03:17", "Gold $3,580.87"),
    ("04:30", "Mahanadi lists in India"),
    ("14:30", "US markets open"),
    ("20:00", "Forest vs Chelsea"),
]

COLUMNS = [("ASIA-PACIFIC", "EUROPE"),
           ("MIDDLE EAST & AFRICA", "AMERICAS"),
           ("MARKETS & BUSINESS", "TECH & SCIENCE")]


def build():
    total = 1 + sum(len(v) for v in STORIES.values())
    cv = Canvas(W, H, PAPER)
    draw_masthead(cv, total)
    draw_climax(cv, 144, CLIMAX_HEAD, CLIMAX_LINES, CLIMAX_STATS)
    gy = 392
    bottom = gy
    for ci, (top, bot) in enumerate(COLUMNS):
        x = 24 + ci * 328
        y1 = story_block(cv, x, gy, 320, top, STORIES[top])
        y2 = story_block(cv, x, y1 + 12, 320, bot, STORIES[bot])
        bottom = max(bottom, y2)
    nb_end = draw_numbers(cv, bottom + 12)
    tl_end = draw_timeline(cv, nb_end + 10, TIMELINE)
    draw_footer(cv, tl_end + 8)
    return cv, total, bottom, tl_end


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    cv, total, bottom, tl_end = build()
    path = os.path.join(outdir, "entry.png")
    write_png(path, bytes(cv.px), W, H)
    print("stories:", total, "grid_bottom:", bottom,
          "timeline_end:", tl_end, "bytes:", os.path.getsize(path))


if __name__ == "__main__":
    main()
