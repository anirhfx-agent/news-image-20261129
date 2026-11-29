#!/usr/bin/env python3
"""The World in One Day -- 29 November 2026.

Renders a dense, dated newspaper front page summarising verified
29 November 2026 world news as a single 1024x1024 PNG.

Python 3 standard library ONLY (math, os, struct, zlib). No network,
no Pillow, no randomness. Two runs produce byte-identical output.

Writes exactly one file: $MAKEFUN_OUTPUT_DIR/entry.png
(default /output/entry.png).
"""

import os
import struct
import zlib

W = 1024
H = 1024

PAPER = (246, 241, 227)
INK = (17, 17, 17)
RED = (166, 30, 30)
BLUE = (30, 58, 95)
GREY = (90, 86, 76)
LIGHT = (232, 226, 208)
RULE = (120, 112, 96)

# ---------------------------------------------------------------- font: 5x7
# Each glyph is 7 rows; each row is a 5-bit value (bit 4 = leftmost pixel).
FONT = {
    'A': (0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    'B': (0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E),
    'C': (0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E),
    'D': (0x1E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x1E),
    'E': (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F),
    'F': (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10),
    'G': (0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F),
    'H': (0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    'I': (0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    'J': (0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C),
    'K': (0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11),
    'L': (0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F),
    'M': (0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11),
    'N': (0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11),
    'O': (0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    'P': (0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10),
    'Q': (0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D),
    'R': (0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11),
    'S': (0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E),
    'T': (0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    'U': (0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    'V': (0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04),
    'W': (0x11, 0x11, 0x11, 0x15, 0x15, 0x1B, 0x11),
    'X': (0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11),
    'Y': (0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04),
    'Z': (0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F),
    '0': (0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E),
    '1': (0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E),
    '2': (0x0E, 0x11, 0x01, 0x06, 0x08, 0x10, 0x1F),
    '3': (0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E),
    '4': (0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02),
    '5': (0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E),
    '6': (0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E),
    '7': (0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08),
    '8': (0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E),
    '9': (0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C),
    ' ': (0, 0, 0, 0, 0, 0, 0),
    '.': (0, 0, 0, 0, 0, 0x0C, 0x0C),
    ',': (0, 0, 0, 0, 0x0C, 0x04, 0x08),
    ':': (0, 0x0C, 0x0C, 0, 0x0C, 0x0C, 0),
    ';': (0, 0x0C, 0x0C, 0, 0x0C, 0x04, 0x08),
    "'": (0x04, 0x04, 0x08, 0, 0, 0, 0),
    '"': (0x0A, 0x0A, 0, 0, 0, 0, 0),
    '!': (0x04, 0x04, 0x04, 0x04, 0x04, 0, 0x04),
    '?': (0x0E, 0x11, 0x01, 0x02, 0x04, 0, 0x04),
    '-': (0, 0, 0, 0x0E, 0, 0, 0),
    '(': (0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02),
    ')': (0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08),
    '/': (0x01, 0x01, 0x02, 0x04, 0x08, 0x10, 0x10),
    '&': (0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D),
    '%': (0x19, 0x19, 0x02, 0x04, 0x08, 0x13, 0x13),
    '$': (0x04, 0x0F, 0x14, 0x0E, 0x05, 0x1E, 0x04),
    '+': (0, 0x04, 0x04, 0x1F, 0x04, 0x04, 0),
    '=': (0, 0, 0x1F, 0, 0x1F, 0, 0),
    '•': (0, 0x04, 0x0E, 0x0E, 0x0E, 0x04, 0),
    '—': (0, 0, 0, 0x1F, 0, 0, 0),
    '×': (0, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0),
    '>': (0x08, 0x04, 0x02, 0x01, 0x02, 0x04, 0x08),
    '<': (0x02, 0x04, 0x08, 0x10, 0x08, 0x04, 0x02),
}

CHAR_W = 6  # advance per glyph, in font units


def text_width(text, scale):
    return len(text) * CHAR_W * scale - scale


def wrap_text(text, scale, max_w):
    """Greedy word wrap. Returns list of lines (each fits max_w)."""
    words = text.split(' ')
    lines = []
    cur = ''
    for w in words:
        trial = w if not cur else cur + ' ' + w
        if text_width(trial, scale) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            # a single word longer than max_w: hard-split it
            while text_width(w, scale) > max_w:
                n = max_w // (CHAR_W * scale)
                lines.append(w[:n])
                w = w[n:]
            cur = w
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.buf = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def set_px(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i] = c[0]
            self.buf[i + 1] = c[1]
            self.buf[i + 2] = c[2]

    def fill_rect(self, x, y, w, h, c):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.buf[i] = c[0]
                self.buf[i + 1] = c[1]
                self.buf[i + 2] = c[2]

    def hline(self, x, y, w, c, thick=1):
        for t in range(thick):
            self.fill_rect(x, y + t, w, 1, c)

    def vline(self, x, y, h, c, thick=1):
        for t in range(thick):
            self.fill_rect(x + t, y, 1, h, c)

    def rect(self, x, y, w, h, c, thick=1):
        self.hline(x, y, w, c, thick)
        self.hline(x, y + h - thick, w, c, thick)
        self.vline(x, y, h, c, thick)
        self.vline(x + w - thick, y, h, c, thick)

    def line(self, x0, y0, x1, y1, c):
        # Bresenham
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set_px(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def draw_text(self, x, y, text, scale, color):
        text = text.upper()
        cx = x
        for ch in text:
            glyph = FONT.get(ch, FONT['?'])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits & (1 << (4 - col)):
                        self.fill_rect(cx + col * scale, y + row * scale,
                                       scale, scale, color)
            cx += CHAR_W * scale
        return cx

    def draw_text_centered(self, cx, y, text, scale, color):
        w = text_width(text, scale)
        self.draw_text(cx - w // 2, y, text, scale, color)

    def draw_wrapped(self, x, y, text, scale, color, max_w, max_lines):
        lines = wrap_text(text, scale, max_w)
        if len(lines) > max_lines:
            lines = lines[:max_lines]
            # mark truncation
            last = lines[-1]
            while text_width(last + '...', scale) > max_w and len(last) > 3:
                last = last[:-1]
            lines[-1] = last + '...'
        for i, ln in enumerate(lines):
            self.draw_text(x, y + i * (7 * scale + 2), ln, scale, color)
        return len(lines)


# ---------------------------------------------------------------- stories
# All stories verified live on 29 Nov 2026 (The Hindu, NYT, BBC, Reuters,
# USGS, CENTCOM, ANI, India Today). Every story carries its own date.

HEROES = [
    {
        'tag': 'AMERICAS  •  DISASTER',
        'headline': 'M5.0 QUAKE RATTLES LOS ANGELES',
        'body': "M5.0 quake off California shakes Los Angeles; 40+ aftershocks. "
                "A pilot aborts landing at LAX; smoke rises at Chevron's El "
                "Segundo refinery.",
        'date': '29 NOV 2026  —  USGS',
    },
    {
        'tag': 'EUROPE  •  POLITICS',
        'headline': 'SPAIN VOTES IN SNAP ELECTION',
        'body': "Spaniards vote in a snap general election; polls close at 8pm. "
                "The vote could bring a government with the far right, a first "
                "since Franco.",
        'date': '29 NOV 2026',
    },
]

LEADS = [
    {
        'tag': 'MIDDLE EAST  •  CONFLICT',
        'headline': 'HORMUZ TANKER WAR ESCALATES',
        'body': "Iran's Guards say two more tankers hit mines near the Strait "
                "of Hormuz, a claim not yet confirmed. The US says it disabled "
                "the Palau-flagged Pacific Archer in the Gulf of Oman after it "
                "tried to breach the blockade.",
        'date': '29 NOV 2026',
    },
    {
        'tag': 'MIDDLE EAST  •  POLITICS',
        'headline': 'NETANYAHU OFFERS RIVAL THE TOP JOB',
        'body': "Israel's prime minister proposes a unity government in which "
                "rival Gadi Eisenkot becomes prime minister first. The two are "
                "to hold coalition talks on 29 November as unity talks stall.",
        'date': '29 NOV 2026',
    },
    {
        'tag': 'ASIA  •  DISASTER',
        'headline': 'SCHOOL BLAST KILLS 10 IN AFGHANISTAN',
        'body': "At least 10 people were killed and more than 100 injured in "
                "an explosion at a school in eastern Afghanistan.",
        'date': '29 NOV 2026',
    },
]

GRID = [
    {
        'tag': 'ASIA-PACIFIC  •  POLITICS',
        'headline': "TAIWAN'S WARM-UP VOTE LEADS THE DAY",
        'body': "Taiwan's warm-up vote leads the day. The DPP loses Taipei as "
                "the KMT retains the capital.",
        'date': '29 NOV 2026',
    },
    {
        'tag': 'ASIA-PACIFIC  •  POLITICS',
        'headline': 'NEW ZEALAND VOTE ENDS IN DEADLOCK',
        'body': "New Zealand's vote ends in deadlock. The coalition falls "
                "short; an outsider is kingmaker.",
        'date': '29 NOV 2026',
    },
    {
        'tag': 'MIDDLE EAST  •  CONFLICT',
        'headline': 'SAUDI INTERCEPTS HOUTHI MISSILES',
        'body': "Saudi intercepts missiles as Houthis claim attacks on Riyadh "
                "airport and energy sites.",
        'date': '29 NOV 2026',
    },
    {
        'tag': 'EUROPE  •  CONFLICT',
        'headline': "UKRAINE'S DEEP STRIKES GROW",
        'body': "Ukraine's deep strikes grow in scale and scope across Russia "
                "and beyond, the NYT reports.",
        'date': '29 NOV 2026',
    },
    {
        'tag': 'AMERICAS  •  CONFLICT',
        'headline': 'BRAZILIANS DUPED INTO FIGHTING FOR RUSSIA',
        'body': "Lured by high salaries, some Brazilians were duped into "
                "fighting for Russia, the NYT reports.",
        'date': '29 NOV 2026',
    },
    {
        'tag': 'EUROPE  •  UNREST',
        'headline': 'FAR-RIGHT VIGILANTES INFLAME FRANCE',
        'body': "Far-right vigilantes have inflamed France's unrest, officials "
                "say.",
        'date': '29 NOV 2026',
    },
    {
        'tag': 'AMERICAS  •  TECH',
        'headline': 'US AIR FORCE CLOUD HACKED',
        'body': "Hackers breach the USAF's Cloud One platform. Critical parts "
                "were not hit, a report says.",
        'date': '28 NOV 2026',
    },
    {
        'tag': 'ASIA  •  CONFLICT',
        'headline': 'MYANMAR STRIKES KILL 35 CIVILIANS',
        'body': "Myanmar airstrikes leave 35+ civilians dead, from a school to "
                "a wedding house.",
        'date': '28 NOV 2026',
    },
    {
        'tag': 'EUROPE  •  MIGRATION',
        'headline': 'UK MIGRATION LOWEST SINCE 1997',
        'body': "UK net migration falls to its lowest level since 1997.",
        'date': '29 NOV 2026',
    },
    {
        'tag': 'MIDDLE EAST  •  DIPLOMACY',
        'headline': 'ERDOGAN SIGNS MECCA DEFENCE PACT',
        'body': "Erdogan approves the Mecca Joint Defence Agreement of Pakistan "
                "and Saudi Arabia.",
        'date': '29 NOV 2026',
    },
    {
        'tag': 'ASIA-PACIFIC  •  DEFENCE',
        'headline': 'CHINA TESTS TAIWAN LANDING TACTICS',
        'body': "China's military tests new Taiwan landing tactics in coastal "
                "drills.",
        'date': '29 NOV 2026',
    },
    {
        'tag': 'AFRICA  •  MIGRATION',
        'headline': '8 MIGRANTS DEAD OFF CANARY ISLANDS',
        'body': "8 migrants dead, 6 in hospital, after a boat carrying 100 is "
                "rescued off the Canary Islands.",
        'date': '28 NOV 2026',
    },
]

BRIEF = [
    ('SPORT', 'DAVIS CUP: ALCARAZ SENDS SPAIN TO FINAL 2-0', '29 NOV'),
    ('SPORT', 'CHESS: GUKESH V SINDAROV, GAME 4 DRAWN, 2-2', '29 NOV'),
    ('SPORT', 'CRICKET: PANT PASSES STOKES AS TOP WTC SIX-HITTER', '29 NOV'),
    ('SPORT', 'F1: RUSSELL BEATS CHAMPION ANTONELLI', '29 NOV'),
    ('INDIA', 'DELIMITATION: DMK BACKS BILL, 97 SEATS CHANGE', '29 NOV'),
    ('SPORT', 'TENNIS: KANABAR, 14, BREAKS SANIA MIRZA RECORD', '28 NOV'),
    ('AMERICAS', 'CANADA: 290,000 SIGN TO REMOVE TRUMP ENVOY', '29 NOV'),
    ('AMERICAS', 'ARGENTINA LOSES FALKLANDS OIL DRILLING BID', '29 NOV'),
    ('ASIA-PACIFIC', 'AUSTRALIA: GRADUATES TO PAY $1,500 MORE TO STAY', '28 NOV'),
]

TIMELINE = [
    ('19:31 UTC', 'SCHOOL BLAST, EASTERN AFGHANISTAN'),
    ('19:43 UTC', 'M5.0 QUAKE OFF CALIFORNIA (USGS)'),
    ('20:56 UTC', 'SAUDI INTERCEPTS HOUTHI MISSILES'),
    ('21:06 UTC', 'ALCARAZ SENDS SPAIN TO DAVIS CUP FINAL'),
    ('21:12 UTC', 'GUKESH-SINDAROV GAME 4 DRAWN 2-2'),
    ('19:00 UTC', 'SPAIN POLLS CLOSE (20:00 CET)'),
]

NUMBERS = ('BY THE NUMBERS  —  M5.0 QUAKE  •  40+ AFTERSHOCKS  •  10 KILLED, '
           '100+ HURT IN AFGHANISTAN  •  158 VESSELS REDIRECTED  •  6 DISABLED  •  '
           '290,000 SIGNATURES  •  97 MPS\' SEATS CHANGED  •  $1,500 AUSTRALIA FEE')

SOURCES = ('SOURCES: THE HINDU  •  NEW YORK TIMES  •  BBC  •  REUTERS  •  USGS  •  '
           'CENTCOM  •  ANI  •  INDIA TODAY  —  EVERY STORY DATED 28-29 NOV 2026')


# ---------------------------------------------------------------- drawing
def story_box(cv, x, y, w, h, tag, headline, body, date,
              hscale=2, bscale=1, tag_color=RED):
    cv.rect(x, y, w, h, RULE, 1)
    pad = 8
    ix = x + pad
    iw = w - 2 * pad
    cy = y + 7
    cv.draw_text(ix, cy, tag, 1, tag_color)
    cy += 11
    n = cv.draw_wrapped(ix, cy, headline, hscale, INK, iw, 2)
    cy += n * (7 * hscale + 2) + 3
    body_lines = (h - (cy - y) - 16) // (7 * bscale + 2)
    if body_lines < 1:
        body_lines = 1
    n2 = cv.draw_wrapped(ix, cy, body, bscale, INK, iw, body_lines)
    cy += n2 * (7 * bscale + 2)
    cv.draw_text(ix, y + h - 13, date, 1, GREY)


def render():
    cv = Canvas(W, H, PAPER)

    # ---- masthead
    cv.draw_text_centered(W // 2, 14, 'THE WORLD IN ONE DAY', 6, INK)
    cv.draw_text_centered(
        W // 2, 64,
        'SUNDAY, 29 NOVEMBER 2026  •  26 STORIES  •  9 REGIONS  •  8 FIELDS',
        2, RED)
    cv.hline(24, 88, W - 48, INK, 2)
    cv.hline(24, 92, W - 48, INK, 1)

    # ---- heroes (2 across)
    hy, hh = 100, 152
    hw = 480
    for i, s in enumerate(HEROES):
        hx = 24 + i * (hw + 16)
        cv.rect(hx, hy, hw, hh, INK, 2)
        pad = 10
        ix = hx + pad
        iw = hw - 2 * pad
        cy = hy + 8
        cv.draw_text(ix, cy, s['tag'], 1, RED)
        cy += 12
        n = cv.draw_wrapped(ix, cy, s['headline'], 3, INK, iw, 2)
        cy += n * 23 + 4
        body_lines = (hy + hh - cy - 16) // 16
        if body_lines < 1:
            body_lines = 1
        cv.draw_wrapped(ix, cy, s['body'], 2, INK, iw, body_lines)
        cv.draw_text(ix, hy + hh - 14, s['date'], 1, GREY)

    # ---- leads (3 across)
    ly, lh = 260, 128
    lw = 304
    for i, s in enumerate(LEADS):
        lx = 24 + i * (lw + 16)
        story_box(cv, lx, ly, lw, lh, s['tag'], s['headline'], s['body'],
                  s['date'], hscale=2, bscale=1)

    # ---- grid (3 cols x 4 rows)
    gy = 396
    gh = 90
    gw = 304
    for r in range(4):
        for c in range(3):
            s = GRID[r * 3 + c]
            gx = 24 + c * (gw + 16)
            story_box(cv, gx, gy + r * (gh + 4), gw, gh,
                      s['tag'], s['headline'], s['body'], s['date'],
                      hscale=2, bscale=1)

    # ---- in brief
    by = 772
    cv.fill_rect(24, by, W - 48, 104, LIGHT)
    cv.rect(24, by, W - 48, 104, INK, 1)
    cv.draw_text(32, by + 7, 'IN BRIEF — 29 NOVEMBER 2026', 2, RED)
    cv.hline(32, by + 26, W - 64, RULE, 1)
    bw = 304
    for i, (tag, text, date) in enumerate(BRIEF):
        r, c = divmod(i, 3)
        bx = 32 + c * (bw + 16)
        yy = by + 32 + r * 24
        cv.draw_text(bx, yy, tag + '  •  ' + date, 1, BLUE)
        cv.draw_wrapped(bx, yy + 10, text, 1, INK, bw - 8, 1)

    # ---- UTC timeline
    ty = 884
    cv.draw_text(24, ty, 'UTC TIMELINE — 28 NOV 19:31 UTC TO 29 NOV 19:00 UTC', 2, INK)
    cv.hline(24, ty + 18, W - 48, INK, 1)
    tw = 320
    for i, (t, ev) in enumerate(TIMELINE):
        r, c = divmod(i, 3)
        tx = 24 + c * (tw + 8)
        yy = ty + 26 + r * 16
        cv.draw_text(tx, yy, t, 1, RED)
        cv.draw_text(tx + 66, yy, ev, 1, INK)

    # ---- footer: by the numbers + sources
    fy = 962
    cv.hline(24, fy, W - 48, INK, 2)
    cv.draw_wrapped(24, fy + 8, NUMBERS, 1, INK, W - 48, 2)
    cv.draw_wrapped(24, fy + 28, SOURCES, 1, GREY, W - 48, 2)
    cv.draw_text_centered(W // 2, 1006, 'THE WORLD IN ONE DAY  •  29 NOVEMBER 2026',
                          1, GREY)
    return cv


# ---------------------------------------------------------------- png
def chunk(ctype, data):
    out = struct.pack('>I', len(data)) + ctype + data
    out += struct.pack('>I', zlib.crc32(ctype + data) & 0xFFFFFFFF)
    return out


def write_png(cv, path):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)  # filter: none
        start = y * cv.w * 3
        raw += cv.buf[start:start + cv.w * 3]
    ihdr = struct.pack('>IIBBBBB', cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b'\x89PNG\r\n\x1a\n'
    png += chunk(b'IHDR', ihdr)
    png += chunk(b'IDAT', zlib.compress(bytes(raw), 6))
    png += chunk(b'IEND', b'')
    with open(path, 'wb') as f:
        f.write(png)
    return len(png)


def main():
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, 'entry.png')
    cv = render()
    n = write_png(cv, path)
    print('Wrote %s (%d bytes)' % (path, n))


if __name__ == '__main__':
    main()
