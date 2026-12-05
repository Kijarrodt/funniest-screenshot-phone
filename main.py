"""Draw the funniest screenshot on your phone — as a program.

make.fun bounty: u-mfnakmal-funniest-screenshot-on-your-phone-69321c41
("Funniest Screenshot on Your Phone").

The program draws a phone screenshot of a short, original wrong-number
chat — the kind of thing that actually sits in a camera roll — and writes
it to /output/entry.png. The gate wants a whole PNG or JPEG, at most
1 MiB and 1024 by 1024 pixels, so the canvas is 768 by 1024.

Pure Python standard library only (struct, zlib, os): no Pillow, no
network, no files read from outside the repository. The picture is drawn
from scratch every run — rectangles, circles, a built-in 5x7 bitmap font —
so the entry is deterministic and self-contained.
"""

import os
import struct
import zlib

OUT_DIR = os.environ.get("OUTPUT_DIR", "/output")
OUT_PATH = os.path.join(OUT_DIR, "entry.png")

# Canvas: a tall phone screenshot, inside the 1024x1024 gate.
W, H = 768, 1024

# WhatsApp-classic palette.
TEAL = (7, 94, 84)        # header / status bar
TEAL_DARK = (5, 76, 68)   # status-bar shade
CHAT_BG = (239, 234, 226)  # chat wallpaper
DOT = (226, 220, 209)     # wallpaper dots
WHITE = (255, 255, 255)
INK = (17, 27, 33)        # message text
MUTED = (134, 150, 160)   # timestamps, placeholders
OUT_GREEN = (220, 248, 198)  # outgoing bubble
CHIP = (205, 231, 245)    # "Today" date chip
CHIP_INK = (60, 80, 95)
HEADER_SUB = (190, 220, 214)  # "online" under the name
TICK_BLUE = (83, 189, 235)
BATTERY_RED = (220, 60, 50)

# ---------------------------------------------------------------- font
# 5x7 bitmap font, one row per string, "#" = pixel on.
# Only the glyphs this screenshot needs.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "a": ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    "b": ("10000", "10000", "10110", "11001", "10001", "10001", "11110"),
    "c": ("00000", "00000", "01110", "10001", "10000", "10001", "01110"),
    "d": ("00001", "00001", "01101", "10011", "10001", "10001", "01111"),
    "e": ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    "f": ("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
    "g": ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    "h": ("10000", "10000", "10110", "11001", "10001", "10001", "10001"),
    "i": ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    "j": ("00010", "00000", "00110", "00010", "00010", "10010", "01100"),
    "k": ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    "l": ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    "m": ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    "n": ("00000", "00000", "10110", "11001", "10001", "10001", "10001"),
    "o": ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    "p": ("00000", "00000", "11110", "10001", "11110", "10000", "10000"),
    "q": ("00000", "00000", "01101", "10011", "01111", "00001", "00001"),
    "r": ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    "s": ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    "t": ("01000", "01000", "11110", "01000", "01000", "01001", "00110"),
    "u": ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    "v": ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    "w": ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    "x": ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    "y": ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    "z": ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
}

# The chat itself: (incoming?, text, time). Original, written for this entry.
CHAT = [
    (True, "hey babe, miss u!", "02:41"),
    (False, "wrong number", "02:41"),
    (True, "sorry! who is this?", "02:42"),
    (False, "her husband", "02:42"),
    (True, "oh no... does she know?", "02:43"),
    (False, "she's next to me. she says you owe her $20", "02:43"),
]

TEXT_SCALE = 4   # bubble text: 20 px wide per char, 28 px tall
SMALL_SCALE = 2  # timestamps
CHAR_ADV = 6     # font advance in glyph units (5 px + 1 px gap)


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x0, y0, x1, y1, color):
        for y in range(max(0, y0), min(self.h, y1)):
            i = (y * self.w + max(0, x0)) * 3
            n = min(self.w, x1) - max(0, x0)
            if n > 0:
                self.px[i:i + n * 3] = bytes(color) * n

    def disc(self, cx, cy, r, color):
        for y in range(cy - r, cy + r + 1):
            for x in range(cx - r, cx + r + 1):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                    self.set(x, y, color)

    def circle_outline(self, cx, cy, r, color, thick=2):
        for y in range(cy - r - thick, cy + r + thick + 1):
            for x in range(cx - r - thick, cx + r + thick + 1):
                d = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
                if r - thick < d <= r:
                    self.set(x, y, color)

    def line(self, x0, y0, x1, y1, color, thick=2):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for s in range(steps + 1):
            x = round(x0 + (x1 - x0) * s / steps)
            y = round(y0 + (y1 - y0) * s / steps)
            for dy in range(-(thick // 2), thick // 2 + 1):
                for dx in range(-(thick // 2), thick // 2 + 1):
                    self.set(x + dx, y + dy, color)

    def rrect(self, x0, y0, x1, y1, r, color):
        self.rect(x0 + r, y0, x1 - r, y1, color)
        self.rect(x0, y0 + r, x1, y1 - r, color)
        for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                       (x0 + r, y1 - r), (x1 - r, y1 - r)):
            self.disc(cx, cy, r, color)

    def text(self, x, y, s, scale, color, bold=False):
        cx = x
        for ch in s:
            glyph = FONT.get(ch)
            if glyph is None:
                cx += CHAR_ADV * scale
                continue
            for row, bits in enumerate(glyph):
                for col, bit in enumerate(bits):
                    if bit == "1":
                        self.rect(cx + col * scale, y + row * scale,
                                  cx + (col + 1) * scale,
                                  y + (row + 1) * scale, color)
                        if bold:
                            self.rect(cx + col * scale + 1, y + row * scale,
                                      cx + (col + 1) * scale + 1,
                                      y + (row + 1) * scale, color)
            cx += CHAR_ADV * scale
        return cx

    def text_w(self, s, scale):
        return sum(CHAR_ADV for _ in s) * scale


def wrap(text, max_w, scale):
    """Greedy word wrap; returns list of lines."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if Canvas(1, 1, (0, 0, 0)).text_w(trial, scale) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- png
def write_png(path, canvas):
    def chunk(kind, data):
        c = struct.pack(">I", len(data)) + kind + data
        return c + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    raw = bytearray()
    for y in range(canvas.h):
        raw.append(0)  # filter: none
        raw += canvas.px[y * canvas.w * 3:(y + 1) * canvas.w * 3]
    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    data = b"\x89PNG\r\n\x1a\n"
    data += chunk(b"IHDR", ihdr)
    data += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    data += chunk(b"IEND", b"")
    with open(path, "wb") as fh:
        fh.write(data)
    os.chmod(path, 0o644)


# ---------------------------------------------------------------- draw
def draw_status_bar(cv):
    cv.rect(0, 0, W, 36, TEAL_DARK)
    cv.text(24, 5, "02:47", 2, WHITE, bold=True)
    # signal bars
    bx = W - 210
    for i, hgt in enumerate((6, 10, 14, 18)):
        cv.rect(bx + i * 9, 30 - hgt, bx + i * 9 + 6, 30, WHITE)
    cv.text(bx + 44, 8, "4G", 2, WHITE)
    # wifi: three arcs as stacked bars
    wx = bx + 92
    for i, wdt in enumerate((22, 16, 10)):
        cv.rect(wx + (22 - wdt) // 2, 12 + i * 6, wx + (22 - wdt) // 2 + wdt,
                15 + i * 6, WHITE)
    # battery: outline + 3% red sliver + tip; the "3%" label sits left of
    # it with a clear gap so the two never overlap
    cv.rect(W - 62, 9, W - 26, 27, WHITE)
    cv.rect(W - 60, 11, W - 28, 25, TEAL_DARK)
    cv.rect(W - 60, 11, W - 58, 25, BATTERY_RED)
    cv.rect(W - 26, 14, W - 22, 22, WHITE)
    cv.text(W - 92, 8, "3%", 2, BATTERY_RED, bold=True)


def draw_header(cv):
    cv.rect(0, 36, W, 108, TEAL)
    # back arrow
    cv.line(34, 72, 18, 56, WHITE, 4)
    cv.line(34, 72, 18, 88, WHITE, 4)
    # avatar: grey circle with a "?" — an unsaved number has no photo
    cv.disc(92, 72, 26, (200, 205, 205))
    cv.text(84, 52, "?", 4, (120, 128, 128), bold=True)
    # name + online
    cv.text(132, 48, "Unknown Number", 3, WHITE, bold=True)
    cv.text(132, 76, "online", 2, HEADER_SUB)
    # video camera icon (right)
    vx = W - 116
    cv.rect(vx, 60, vx + 30, 84, WHITE)
    cv.rect(vx + 30, 65, vx + 42, 79, WHITE)
    cv.rect(vx + 4, 64, vx + 26, 80, TEAL)
    # phone handset icon: simple receiver shape
    px = W - 56
    cv.line(px + 4, 58, px + 4, 82, WHITE, 5)
    cv.line(px + 4, 58, px + 20, 66, WHITE, 5)
    cv.line(px + 20, 66, px + 20, 84, WHITE, 5)


def draw_chat_bg(cv):
    cv.rect(0, 108, W, H, CHAT_BG)
    for y in range(130, H, 46):
        for x in range(20, W, 46):
            cv.disc(x, y, 2, DOT)


def draw_chip(cv, y):
    label = "Today"
    wdt = cv.text_w(label, 2) + 28
    x0 = (W - wdt) // 2
    cv.rrect(x0, y, x0 + wdt, y + 30, 15, CHIP)
    cv.text(x0 + 14, y + 8, label, 2, CHIP_INK, bold=True)
    return y + 30


def draw_bubble(cv, y, incoming, text, time):
    scale = TEXT_SCALE
    max_text_w = 500
    lines = wrap(text, max_text_w, scale)
    line_h = 7 * scale + 8
    text_w = max(cv.text_w(line, scale) for line in lines)
    time_w = cv.text_w(time, SMALL_SCALE)
    # time rides at the end of the last line when it fits
    inline = text_w + 14 + time_w + (26 if not incoming else 0) <= max_text_w
    pad_x, pad_top, pad_bot = 20, 16, 14
    bw = text_w + pad_x * 2
    if inline:
        # The timestamp (and the blue ticks on outgoing) ride inside the
        # bubble, so the bubble must be wide enough to hold them too.
        bw += 14 + time_w + (26 if not incoming else 0)
    bh = pad_top + len(lines) * line_h + pad_bot
    if not inline:
        bh += 20  # its own row for the time
    if incoming:
        x0 = 20
    else:
        x0 = W - 20 - bw
    color = WHITE if incoming else OUT_GREEN
    cv.rrect(x0, y, x0 + bw, y + bh, 16, color)
    # tail
    if incoming:
        cv.line(x0 + 8, y + 6, x0 - 6, y + 2, color, 6)
        cv.line(x0 + 8, y + 6, x0 - 2, y + 18, color, 6)
    else:
        cv.line(x0 + bw - 8, y + 6, x0 + bw + 6, y + 2, color, 6)
        cv.line(x0 + bw - 8, y + 6, x0 + bw + 2, y + 18, color, 6)
    ty = y + pad_top
    for line in lines:
        cv.text(x0 + pad_x, ty, line, scale, INK)
        ty += line_h
    # timestamp (+ blue double-tick on outgoing)
    if inline:
        tx = x0 + pad_x + text_w + 14
        tyy = y + pad_top + (len(lines) - 1) * line_h + 10
    else:
        tx = x0 + bw - pad_x - time_w - (26 if not incoming else 0)
        tyy = y + bh - 26
    cv.text(tx, tyy, time, SMALL_SCALE, MUTED)
    if not incoming:
        kx = tx + time_w + 4
        ky = tyy + 4
        cv.line(kx, ky + 5, kx + 5, ky + 10, TICK_BLUE, 2)
        cv.line(kx + 5, ky + 10, kx + 12, ky - 1, TICK_BLUE, 2)
        cv.line(kx + 7, ky + 5, kx + 12, ky + 10, TICK_BLUE, 2)
        cv.line(kx + 12, ky + 10, kx + 19, ky - 1, TICK_BLUE, 2)
    return y + bh


def draw_input_bar(cv):
    y0 = H - 78
    cv.rect(0, y0, W, H, CHAT_BG)
    cv.rrect(16, y0 + 10, W - 92, y0 + 58, 24, WHITE)
    cv.text(40, y0 + 26, "Message...", 3, MUTED)
    # mic button
    cv.disc(W - 46, y0 + 34, 26, TEAL)
    cv.disc(W - 46, y0 + 30, 7, WHITE)
    cv.rect(W - 49, y0 + 30, W - 43, y0 + 44, WHITE)
    cv.rect(W - 52, y0 + 44, W - 40, y0 + 48, WHITE)


def build():
    cv = Canvas(W, H, CHAT_BG)
    draw_status_bar(cv)
    draw_header(cv)
    draw_chat_bg(cv)
    y = draw_chip(cv, 124)
    y += 18
    for incoming, text, time in CHAT:
        y = draw_bubble(cv, y, incoming, text, time)
        y += 14
    draw_input_bar(cv)
    return cv


def main():
    cv = build()
    os.makedirs(OUT_DIR, exist_ok=True)
    write_png(OUT_PATH, cv)
    size = os.path.getsize(OUT_PATH)
    assert cv.w <= 1024 and cv.h <= 1024, "canvas exceeds the gate"
    assert size <= 1_048_576, f"entry.png is {size} bytes, over the 1 MiB gate"
    print(f"wrote {OUT_PATH} ({cv.w}x{cv.h}, {size} bytes)")


if __name__ == "__main__":
    main()
