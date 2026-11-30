# news-image-20261129 v2
# Draws a one-page newspaper front page summing up Sunday 29 November 2026.
# Pure Python standard library: no PIL, no external fonts, no network.
# The program rasterises its own 5x7 bitmap font and writes a PNG with
# zlib, so both runs produce byte-identical output.
import os
import struct
import sys
import zlib

W, H = 1024, 1024

PAPER = (246, 241, 229)
INK = (22, 22, 34)
NAVY = (18, 42, 76)
NAVY2 = (24, 58, 102)
RED = (178, 34, 34)
GOLD = (201, 148, 42)
TEAL = (14, 110, 105)
BLUE = (46, 111, 183)
WHITE = (255, 255, 255)
GREY = (96, 96, 96)
LIGHT = (233, 226, 210)
ORANGE = (232, 116, 28)
YELLOW = (245, 200, 60)
GREEN = (46, 125, 70)

# 5x7 bitmap font. Each glyph is 7 rows of 5 cells; '#' is ink, '.' is empty.
FONT = {
    'A': ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    'B': ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    'C': ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    'D': ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    'E': ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    'F': ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    'G': ["01110", "10001", "10000", "10111", "10001", "10001", "01111"],
    'H': ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    'I': ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    'J': ["00111", "00010", "00010", "00010", "00010", "10010", "01100"],
    'K': ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    'L': ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    'M': ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    'N': ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    'O': ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    'P': ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    'Q': ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
    'R': ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    'S': ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    'T': ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    'U': ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    'V': ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    'W': ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    'X': ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    'Y': ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    'Z': ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    '0': ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    '1': ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    '2': ["01110", "10001", "00001", "00110", "01000", "10000", "11111"],
    '3': ["11111", "00010", "00100", "00010", "00001", "10001", "01110"],
    '4': ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    '5': ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    '6': ["00110", "01000", "10000", "11110", "10001", "10001", "01110"],
    '7': ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    '8': ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    '9': ["01110", "10001", "10001", "01111", "00001", "00010", "01100"],
    ' ': ["00000", "00000", "00000", "00000", "00000", "00000", "00000"],
    '.': ["00000", "00000", "00000", "00000", "00000", "01100", "01100"],
    ',': ["00000", "00000", "00000", "00000", "01100", "00100", "01000"],
    ':': ["00000", "01100", "01100", "00000", "01100", "01100", "00000"],
    ';': ["00000", "01100", "01100", "00000", "01100", "00100", "01000"],
    "'": ["00100", "00100", "01000", "00000", "00000", "00000", "00000"],
    '-': ["00000", "00000", "00000", "01110", "00000", "00000", "00000"],
    '/': ["00001", "00010", "00010", "00100", "01000", "01000", "10000"],
    '(': ["00010", "00100", "01000", "01000", "01000", "00100", "00010"],
    ')': ["01000", "00100", "00010", "00010", "00010", "00100", "01000"],
    '&': ["01100", "10010", "10100", "01000", "10101", "10010", "01101"],
    '%': ["11001", "11010", "00010", "00100", "01000", "01011", "10011"],
    '!': ["00100", "00100", "00100", "00100", "00100", "00000", "00100"],
    '?': ["01110", "10001", "00001", "00110", "00100", "00000", "00100"],
    '+': ["00000", "00100", "00100", "01110", "00100", "00100", "00000"],
    '=': ["00000", "00000", "11111", "00000", "11111", "00000", "00000"],
    '$': ["00100", "01111", "10100", "01110", "00101", "11110", "00100"],
    '*': ["00000", "00100", "10101", "01110", "10101", "00100", "00000"],
    '"': ["01010", "01010", "01010", "00000", "00000", "00000", "00000"],
    '_': ["00000", "00000", "00000", "00000", "00000", "00000", "11111"],
    '>': ["01000", "00100", "00010", "00001", "00010", "00100", "01000"],
    '<': ["00010", "00100", "01000", "10000", "01000", "00100", "00010"],
}


class Canvas:
    """An RGB pixel buffer with tiny vector drawing helpers."""

    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.buf = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def px(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i], self.buf[i + 1], self.buf[i + 2] = color

    def fill_rect(self, x, y, w, h, color):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.buf[i], self.buf[i + 1], self.buf[i + 2] = color

    def rect(self, x, y, w, h, color, t=2):
        self.fill_rect(x, y, w, t, color)
        self.fill_rect(x, y + h - t, w, t, color)
        self.fill_rect(x, y, t, h, color)
        self.fill_rect(x + w - t, y, t, h, color)

    def hline(self, x, y, w, color, t=1):
        self.fill_rect(x, y, w, t, color)

    def vline(self, x, y, h, color, t=1):
        self.fill_rect(x, y, t, h, color)

    def line(self, x0, y0, x1, y1, color, t=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        x, y = x0, y0
        while True:
            self.fill_rect(x - t // 2, y - t // 2, t, t, color)
            if x == x1 and y == y1:
                return
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy

    def circle(self, cx, cy, r, color, t=3, fill=False):
        # Midpoint circle; fill=True paints a solid disc.
        if fill:
            for yy in range(-r, r + 1):
                half = int((r * r - yy * yy) ** 0.5)
                self.fill_rect(cx - half, cy + yy, 2 * half + 1, 1, color)
            return
        x, y, d = 0, r, 3 - 2 * r
        while y >= x:
            for sx, sy in ((x, y), (y, x), (-x, y), (-y, x),
                           (x, -y), (y, -x), (-x, -y), (-y, -x)):
                self.fill_rect(cx + sx - t // 2, cy + sy - t // 2, t, t, color)
            x += 1
            if d > 0:
                y -= 1
                d += 4 * (x - y) + 10
            else:
                d += 4 * x + 6

    def poly(self, pts, color):
        # Scanline fill of a simple polygon.
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                self.fill_rect(int(xs[j]), y, max(1, int(xs[j + 1]) - int(xs[j])), 1, color)


def png_bytes(canvas):
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)
        raw += canvas.buf[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        return out + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", comp) + chunk(b"IEND", b""))


def text_w(s, scale):
    return sum(6 * scale if ch != ' ' else 6 * scale for ch in s) - scale


def draw_text(c, x, y, s, scale, color):
    cx = x
    for ch in s:
        g = FONT.get(ch.upper(), FONT[' '])
        for r in range(7):
            row = g[r]
            for col in range(5):
                if row[col] == '1':
                    c.fill_rect(cx + col * scale, y + r * scale, scale, scale, color)
        cx += 6 * scale
    return cx


def draw_text_center(c, cx, y, s, scale, color):
    draw_text(c, cx - text_w(s, scale) // 2, y, s, scale, color)


def wrap(s, max_w, scale):
    words, lines, cur = s.split(' '), [], ''
    for wd in words:
        trial = wd if not cur else cur + ' ' + wd
        if text_w(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


# ---- pictograms (flat, bold shapes; drawn with the helpers above) ----

def icon_globe(c, cx, cy, r, color):
    c.circle(cx, cy, r, color, t=4)
    c.vline(cx, cy - r, 2 * r, color, t=3)
    c.hline(cx - r, cy, 2 * r, color, t=3)
    c.hline(cx - r + 8, cy - r // 2, 2 * r - 16, color, t=3)
    c.hline(cx - r + 8, cy + r // 2, 2 * r - 16, color, t=3)
    c.circle(cx - r // 3, cy - r // 4, r // 4, color, t=2, fill=True)


def icon_ballot(c, x, y, s):
    # Ballot box with a paper slip carrying a red check.
    c.fill_rect(x + s // 8, y + s // 2, s * 7 // 8, s // 2, NAVY2)
    c.rect(x + s // 8, y + s // 2, s * 7 // 8, s // 2, INK, t=3)
    c.fill_rect(x, y + s * 3 // 8, s, s // 8, NAVY)
    c.hline(x + s // 4, y + s * 7 // 16, s // 2, INK, t=3)
    c.fill_rect(x + s // 4, y + s // 16, s // 2, s * 5 // 16, WHITE)
    c.rect(x + s // 4, y + s // 16, s // 2, s * 5 // 16, INK, t=3)
    c.line(x + s * 5 // 16, y + s * 3 // 16, x + s * 7 // 16, y + s * 5 // 16, RED, t=4)
    c.line(x + s * 7 // 16, y + s * 5 // 16, x + s * 11 // 16, y + s // 16, RED, t=4)


def icon_tanker(c, x, y, s):
    # Oil tanker on waves, one container on fire.
    c.poly([(x, y + s * 5 // 8), (x + s, y + s * 5 // 8),
            (x + s * 7 // 8, y + s * 7 // 8), (x + s // 8, y + s * 7 // 8)], NAVY)
    c.fill_rect(x + s // 8, y + s * 3 // 8, s // 4, s // 4, RED)
    c.fill_rect(x + s * 3 // 8, y + s * 3 // 8, s // 4, s // 4, GOLD)
    c.fill_rect(x + s * 5 // 8, y + s * 3 // 8, s // 4, s // 4, TEAL)
    c.fill_rect(x + s * 7 // 8, y + s // 4, s // 8, s * 3 // 8, INK)
    c.poly([(x + s // 2, y), (x + s * 5 // 8, y + s // 4),
            (x + s * 3 // 8, y + s // 4)], ORANGE)
    c.poly([(x + s * 15 // 32, y + s // 8), (x + s * 17 // 32, y + s // 4),
            (x + s * 13 // 32, y + s // 4)], YELLOW)
    c.line(x, y + s * 15 // 16, x + s // 3, y + s * 15 // 16, BLUE, t=4)
    c.line(x + s * 2 // 5, y + s * 15 // 16, x + s, y + s * 15 // 16, BLUE, t=4)


def icon_drone(c, x, y, s):
    cx, cy = x + s // 2, y + s // 2
    c.circle(cx, cy, s // 6, INK, t=2, fill=True)
    c.line(x + s // 8, y + s // 8, cx, cy, INK, t=4)
    c.line(x + s * 7 // 8, y + s // 8, cx, cy, INK, t=4)
    c.line(x + s // 8, y + s * 7 // 8, cx, cy, INK, t=4)
    c.line(x + s * 7 // 8, y + s * 7 // 8, cx, cy, INK, t=4)
    for rx, ry in ((x + s // 8, y + s // 8), (x + s * 7 // 8, y + s // 8),
                   (x + s // 8, y + s * 7 // 8), (x + s * 7 // 8, y + s * 7 // 8)):
        c.circle(rx, ry, s // 8, INK, t=3)
    c.circle(cx, cy, s // 16, RED, t=2, fill=True)
    c.line(x + s // 8, y + s // 2, x + s // 4, y + s // 2, GREY, t=3)


def icon_clinic(c, x, y, s):
    c.fill_rect(x + s // 8, y + s * 3 // 8, s * 3 // 4, s * 5 // 8, WHITE)
    c.rect(x + s // 8, y + s * 3 // 8, s * 3 // 4, s * 5 // 8, INK, t=3)
    c.fill_rect(x, y + s // 4, s, s // 8, NAVY)
    c.fill_rect(x + s * 7 // 16, y + s // 16, s // 8, s * 3 // 16, RED)
    c.fill_rect(x + s * 3 // 8, y + s // 8, s // 4, s // 16, RED)
    c.fill_rect(x + s * 7 // 16, y + s * 3 // 4, s // 8, s // 4, NAVY)
    c.fill_rect(x + s // 4, y + s // 2, s // 8, s // 8, BLUE)
    c.fill_rect(x + s * 5 // 8, y + s // 2, s // 8, s // 8, BLUE)


def icon_island(c, x, y, s):
    c.poly([(x + s // 4, y + s // 8), (x + s * 5 // 8, y + s // 16),
            (x + s * 7 // 8, y + s * 3 // 8), (x + s * 3 // 4, y + s * 3 // 4),
            (x + s * 3 // 8, y + s * 15 // 16), (x + s // 8, y + s * 5 // 8)],
           GREEN)
    c.line(x + s // 4, y + s * 3 // 8, x + s * 7 // 16, y + s * 5 // 8, RED, t=5)
    c.line(x + s * 7 // 16, y + s * 5 // 8, x + s * 3 // 4, y + s // 4, RED, t=5)


def icon_quake(c, x, y, s):
    cx, cy = x + s // 2, y + s // 2
    c.circle(cx, cy - s // 8, s // 10, RED, t=3)
    c.circle(cx, cy - s // 8, s // 5, RED, t=3)
    c.circle(cx, cy - s // 8, s * 3 // 10, RED, t=3)
    c.fill_rect(x + s // 8, y + s * 3 // 8, s // 4, s * 5 // 8, NAVY2)
    c.fill_rect(x + s * 5 // 8, y + s * 1 // 4, s // 4, s * 3 // 4, NAVY)
    c.line(x + s // 8, y + s // 2, x + s // 4, y + s * 5 // 8, GOLD, t=4)
    c.line(x + s // 4, y + s * 5 // 8, x + s * 3 // 8, y + s // 2, GOLD, t=4)
    c.hline(x, y + s * 15 // 16, s, INK, t=4)


def panel(c, x, y, w, h, bar_color):
    c.fill_rect(x, y, w, h, WHITE)
    c.fill_rect(x, y, w, 8, bar_color)
    c.rect(x, y, w, h, INK, t=2)


def grid_panel(c, x, y, w, h, bar_color, kicker, head1, head2, sub, icon):
    panel(c, x, y, w, h, bar_color)
    draw_text(c, x + 18, y + 20, kicker, 2, bar_color)
    draw_text(c, x + 18, y + 48, head1, 4, INK)
    draw_text(c, x + 18, y + 80, head2, 4, INK)
    icon(c, x + w - 108, y + 26, 84)
    lines = wrap(sub, w - 36, 2)
    yy = y + 122
    for ln in lines[:3]:
        draw_text(c, x + 18, yy, ln, 2, INK)
        yy += 20


def main():
    c = Canvas(W, H, PAPER)
    c.rect(8, 8, W - 16, H - 16, NAVY, t=4)

    # Masthead.
    c.fill_rect(16, 16, W - 32, 112, NAVY)
    icon_globe(c, 84, 72, 34, WHITE)
    draw_text_center(c, 560, 30, "THE WORLD IN ONE DAY", 5, WHITE)
    c.hline(330, 78, 460, GOLD, t=3)
    draw_text_center(c, 560, 88, "SUNDAY, 29 NOVEMBER 2026", 3, GOLD)

    # Tagline.
    draw_text_center(c, 512, 140, "SIX STORIES THAT DEFINED THE DAY", 2, INK)

    # Lead story: Spain.
    panel(c, 24, 166, 976, 258, RED)
    icon_ballot(c, 52, 206, 176)
    draw_text(c, 280, 192, "EUROPE  -  ELECTION", 2, RED)
    draw_text(c, 280, 222, "SPAIN TURNS RIGHT", 6, INK)
    c.hline(280, 276, 660, GOLD, t=4)
    lines = wrap("PEOPLE'S PARTY WINS 132 SEATS; WITH VOX'S 52, THE RIGHT "
                 "HOLDS 184 OF 350. SANCHEZ CONCEDES DEFEAT.", 700, 3)
    yy = 292
    for ln in lines:
        draw_text(c, 280, yy, ln, 3, INK)
        yy += 27
    draw_text(c, 280, 384, "FEIJOO POISED TO TAKE OVER AS PRIME MINISTER", 2, GREY)

    # Grid: four stories.
    grid_panel(c, 24, 440, 476, 192, RED, "MIDDLE EAST  -  GULF",
               "TANKERS HIT", "BY MINES",
               "TWO OIL TANKERS BURN IN THE STRAIT OF HORMUZ AS GULF "
               "TENSIONS RISE", icon_tanker)
    grid_panel(c, 524, 440, 476, 192, NAVY2, "EUROPE  -  WAR",
               "DRONE WAR", "RAGES ON",
               "CIVILIANS KILLED AS DRONE STRIKES HIT BOTH SIDES IN "
               "UKRAINE", icon_drone)
    grid_panel(c, 24, 648, 476, 192, TEAL, "MIDDLE EAST  -  GAZA",
               "AID WORKERS", "KILLED IN GAZA",
               "CLINIC STRIKE KILLS TWO; NETANYAHU OFFERS RIVAL A "
               "POWER-SHARING DEAL", icon_clinic)
    grid_panel(c, 524, 648, 476, 192, GOLD, "ASIA  -  TAIWAN",
               "TAIWAN VOTES,", "BEIJING WARNS",
               "DPP WINS 10 OF 22 LOCAL RACES; CHINA RENEWS ITS "
               "REUNIFICATION CALL", icon_island)

    # Quake band.
    panel(c, 24, 856, 976, 100, TEAL)
    icon_quake(c, 44, 868, 76)
    draw_text(c, 150, 878, "5.0 QUAKE RATTLES LOS ANGELES", 4, INK)
    draw_text(c, 150, 918, "MORE THAN 90 AFTERSHOCKS RECORDED OFF MANHATTAN BEACH",
              2, GREY)

    # Footer.
    draw_text_center(c, 512, 972,
                     "AS REPORTED ON SUNDAY 29 NOVEMBER 2026 - SOURCES: "
                     "REUTERS, BBC, AP, ABC7", 2, GREY)

    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(outdir, exist_ok=True)
    data = png_bytes(c)
    path = os.path.join(outdir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    print("wrote %s (%d bytes, %dx%d)" % (path, len(data), W, H))


if __name__ == "__main__":
    main()
