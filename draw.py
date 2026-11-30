#!/usr/bin/env python3
"""One day of world news, drawn in code — Sunday 29 November 2026.

Renders a 1024x1024 broadsheet with Pillow: a masthead carrying the
day's three leads, region chips, a UTC timeline, thirteen pictured
stories in flat drawn scenes, a numbers panel, thirty-three further
stories listed by region, a world map with numbered pins, a date-check
box and a source-check legend.

Everything pictured happened, or was first reported, on Sunday
29 November 2026 (UTC). Stories from Saturday — Taiwan and Victoria
voting, the Kunar blast, the Moe Bye wedding strike, the LA quake,
Macy's parade — stay out of the pictures and are named in the
date-check box instead.

The render is deterministic: no network, no clock, no randomness.
Two runs write byte-identical files.
"""

import math
import os

from PIL import Image, ImageDraw, ImageFont

# Canvas and palette.
W = H = 1024
PAPER = (246, 241, 231)      # warm newsprint
INK = (26, 26, 26)           # near-black text
NAVY = (28, 43, 74)          # section blue
NAVY_DARK = (20, 32, 58)     # masthead strip
RED = (178, 35, 42)          # accent red
RED_DARK = (150, 28, 34)     # subtitle red
GREY = (110, 108, 100)       # secondary text
LINE = (200, 194, 180)       # panel hairlines
WHITE = (255, 255, 255)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


def _font_loader(filename):
    """Return a callable that loads `filename` at any point size."""
    def load(size):
        return font(filename, size)
    return load


F_SERIF_TITLE = _font_loader("DejaVuSerif-Bold.ttf")
F_SERIF = _font_loader("DejaVuSerif.ttf")
F_SANS = _font_loader("DejaVuSans.ttf")
F_BOLD = _font_loader("DejaVuSans-Bold.ttf")

# Source-check chip colours, keyed by the certainty label.
SURE_COLORS = {
    "OFFICIAL": (46, 107, 52),    # an authority's own word
    "CONFIRMED": (43, 76, 126),   # wire or two sources
    "REPORTED": (176, 134, 11),   # one named outlet
    "CLAIM": (178, 35, 42),       # one side's word, unverified
}


def wrap(text, fnt, width):
    """Split `text` into lines no wider than `width` pixels (greedy)."""
    out = []
    for chunk in text.split("\n"):
        words = chunk.split()
        if not words:
            out.append("")
            continue
        line = words[0]
        for word in words[1:]:
            joined = line + " " + word
            if fnt.getlength(joined) <= width:
                line = joined
            else:
                out.append(line)
                line = word
        out.append(line)
    return out


def draw_wrapped(d, xy, text, fnt, width, fill, leading=None, max_lines=None):
    """Draw `text` wrapped to `width`; return the y below the last line."""
    x, y = xy
    if leading is None:
        leading = int(fnt.size * 1.22)
    shown = wrap(text, fnt, width)
    if max_lines is not None:
        shown = shown[:max_lines]
    for row in shown:
        d.text((x, y), row, font=fnt, fill=fill)
        y += leading
    return y


def text_w(text, fnt):
    return fnt.getlength(text)


def burst(d, cx, cy, r1, r2, n, color):
    """Starburst polygon: 2n points alternating outer/inner radius."""
    points = []
    for step in range(2 * n):
        radius = r1 if step % 2 == 0 else r2
        angle = math.pi * step / n - math.pi / 2
        points.append((cx + radius * math.cos(angle),
                       cy + radius * math.sin(angle)))
    d.polygon(points, fill=color)


def tag_chip(d, x, y, text):
    """Dark tag with amber text at the top-right corner of a scene."""
    label = F_BOLD(8)
    span = int(text_w(text, label)) + 10
    d.rounded_rectangle([x - span, y, x, y + 13], radius=3, fill=(30, 30, 30))
    d.text((x - span + 5, y + 2), text, font=label, fill=(255, 220, 120))


# ---------------------------------------------------------------- scenes
# Each scene draws into (x, y, w, h) — flat vector-style, simple shapes.


def scene_spain(d, x, y, w, h):
    """A 350-seat hemicycle: PP in blue, PSOE in red, Vox in green, the rest grey."""
    d.rectangle([x, y, x + w, y + h], fill=(232, 238, 244))
    cx, cy = x + w // 2, y + h - 6
    # seat blocks: PP 132, PSOE 116, Vox 52, others 50
    blocks = [((43, 76, 126), 132), ((178, 35, 42), 116),
              ((46, 125, 80), 52), ((150, 150, 150), 50)]
    seat = 0
    seats = 350
    for colour, count in blocks:
        for _ in range(count // 4):
            ang = math.pi * (1 - (seat + 0.5) / (seats // 4))
            rad = 26 + (seat % 3) * 9
            px = cx + rad * math.cos(ang)
            py = cy - rad * math.sin(ang) * 0.75
            d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=colour)
            seat += 1
    # majority line at 176 of 350
    maj = math.pi * (1 - 176 / 350)
    d.line([cx, cy, cx + 62 * math.cos(maj), cy - 62 * math.sin(maj) * 0.75],
           fill=(26, 26, 26), width=2)
    d.rectangle([x, y + h - 8, x + w, y + h], fill=(43, 76, 126))


def scene_hormuz(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(217, 232, 242))
    d.rectangle([x, y + 34, x + w, y + h], fill=(111, 168, 200))
    # tanker: dark hull, red deck, white bridge
    d.polygon([(x + 30, y + 30), (x + 160, y + 30), (x + 150, y + 46),
               (x + 40, y + 46)], fill=(50, 55, 65))
    d.rectangle([x + 34, y + 24, x + 156, y + 30], fill=(178, 35, 42))
    d.rectangle([x + 132, y + 12, x + 148, y + 24], fill=(240, 240, 240))
    for port in (48, 66, 84, 102):
        d.rectangle([x + port, y + 32, x + port + 8, y + 38],
                    fill=(255, 220, 120))
    # sea mine: spiked circle
    mx, my = x + 168, y + 52
    d.ellipse([mx - 7, my - 7, mx + 7, my + 7], fill=(30, 30, 30))
    for dx, dy in ((-8, 0), (8, 0), (0, -8), (0, 8), (-6, -6), (6, -6)):
        d.line([mx, my, mx + dx, my + dy], fill=(30, 30, 30), width=2)
    # explosion above the tanker
    burst(d, x + 96, y + 18, 14, 6, 8, (240, 140, 30))
    burst(d, x + 96, y + 18, 8, 3, 8, (255, 205, 60))
    d.ellipse([x + 118, y + 4, x + 134, y + 16], fill=(110, 110, 110))
    # waves
    for wy in (52, 59):
        for wx in range(0, w, 24):
            d.arc([x + wx, y + wy, x + wx + 20, y + wy + 8], 0, 180,
                  fill=(255, 255, 255), width=2)


def scene_kyiv(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(28, 36, 64))
    # stars
    for star_x, star_y in ((12, 8), (40, 14), (70, 6), (110, 12),
                           (150, 8), (180, 16), (95, 4)):
        d.ellipse([x + star_x, y + star_y, x + star_x + 2, y + star_y + 2],
                  fill=(255, 255, 255))
    # a white flag on its pole: the truce offer
    d.rectangle([x + 92, y + 10, x + 95, y + 52], fill=(200, 200, 200))
    d.polygon([(x + 95, y + 10), (x + 132, y + 18), (x + 95, y + 26)],
              fill=(255, 255, 255))
    # drones, each with a red light
    for drone_x, drone_y in ((30, 22), (60, 16), (150, 22), (170, 14)):
        d.ellipse([x + drone_x, y + drone_y, x + drone_x + 3, y + drone_y + 3],
                  fill=(255, 255, 255))
        d.ellipse([x + drone_x + 1, y + drone_y + 1, x + drone_x + 2,
                   y + drone_y + 2], fill=(255, 60, 60))
    # skyline blocks with lit windows
    for base_x, base_w, base_h in ((8, 26, 26), (38, 20, 34), (62, 30, 22),
                                   (122, 26, 20), (152, 24, 32), (180, 14, 24)):
        d.rectangle([x + base_x, y + h - base_h, x + base_x + base_w, y + h],
                    fill=(12, 16, 30))
        for win_y in range(y + h - base_h + 4, y + h - 4, 7):
            d.rectangle([x + base_x + 4, win_y, x + base_x + 8, win_y + 3],
                        fill=(255, 200, 90))


def scene_taipei(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(220, 235, 245))
    # Taipei 101-style tapered tower, widest at the top
    for half_w, top in ((10, 8), (14, 16), (18, 24), (22, 32), (26, 40)):
        d.rectangle([x + 96 - half_w // 2, y + top,
                     x + 96 + half_w // 2, y + top + 8],
                    fill=(70, 90, 120))
    d.rectangle([x + 88, y + 48, x + 104, y + h], fill=(70, 90, 120))
    for base, height in ((48, 16), (34, 30), (20, 22)):
        d.rectangle([x + 8, y + h - height, x + 8 + base, y + h],
                    fill=(150, 165, 180))
    # ballot box with a paper slip and a green tick
    d.rectangle([x + 140, y + 34, x + 178, y + 58], fill=(255, 255, 255))
    d.rectangle([x + 140, y + 34, x + 178, y + 40], fill=(178, 35, 42))
    d.rectangle([x + 154, y + 22, x + 164, y + 36], fill=(255, 255, 255))
    d.rectangle([x + 154, y + 22, x + 164, y + 36], outline=(26, 26, 26))
    d.line([x + 182, y + 14, x + 187, y + 20, x + 196, y + 8],
           fill=(46, 125, 80), width=3)
    d.rectangle([x, y + 58, x + w, y + h], fill=(170, 190, 150))


def scene_swiss(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(240, 240, 240))
    # Swiss flag: red square with a white cross, built from its corners
    fx0, fy0, fx1, fy1 = x + 70, y + 8, x + 124, y + 52
    d.rectangle([fx0, fy0, fx1, fy1], fill=(218, 41, 28))
    d.rectangle([fx0 + 22, fy0 + 8, fx1 - 22, fy1 - 8], fill=(255, 255, 255))
    d.rectangle([fx0 + 8, fy0 + 18, fx1 - 8, fy1 - 18], fill=(255, 255, 255))
    # ballot box with a paper slip
    bx0, by0, bx1, by1 = x + 138, y + 30, x + 176, y + 56
    d.rectangle([bx0, by0, bx1, by1], fill=(255, 255, 255),
                outline=(26, 26, 26))
    d.rectangle([bx0, by0, bx1, by0 + 6], fill=(43, 76, 126))
    d.rectangle([bx0 + 14, by0 - 12, bx0 + 24, by0 + 2], fill=(255, 255, 255))
    d.rectangle([bx0 + 14, by0 - 12, bx0 + 24, by0 + 2], outline=(26, 26, 26))
    # mountains, snow on the taller peak
    peak_a = [(x, y + h), (x + 40, y + 30), (x + 80, y + h)]
    peak_b = [(x + 60, y + h), (x + 110, y + 22), (x + 160, y + h)]
    cap = [(x + 100, y + 28), (x + 110, y + 22), (x + 120, y + 28)]
    d.polygon(peak_a, fill=(150, 165, 180))
    d.polygon(peak_b, fill=(120, 140, 160))
    d.polygon(cap, fill=(255, 255, 255))
    d.rectangle([x, y + h - 6, x + w, y + h], fill=(120, 150, 110))


def scene_tennis(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(70, 140, 90))
    # court: blue playing area inside a green surround
    left, top, right, bottom = x + 20, y + 10, x + w - 20, y + h - 8
    d.rectangle([left, top, right, bottom], fill=(60, 110, 180))
    d.rectangle([left, top, right, top + 14], fill=(70, 140, 90))
    d.rectangle([left, bottom - 14, right, bottom], fill=(70, 140, 90))
    mid = y + h // 2
    d.line([left, mid, right, mid], fill=(255, 255, 255), width=2)
    d.line([x + w // 2, top, x + w // 2, bottom], fill=(255, 255, 255), width=1)
    # net across the middle
    d.rectangle([left, mid - 4, right, mid + 4], fill=(40, 40, 40))
    # trophy
    d.polygon([(x + 88, y + 26), (x + 104, y + 26), (x + 100, y + 44),
               (x + 92, y + 44)], fill=(240, 200, 60))
    d.rectangle([x + 90, y + 44, x + 102, y + 50], fill=(200, 160, 40))
    d.arc([x + 80, y + 26, x + 90, y + 38], 90, 270, fill=(240, 200, 60), width=3)
    d.arc([x + 102, y + 26, x + 112, y + 38], 270, 90, fill=(240, 200, 60), width=3)
    # ball
    d.ellipse([x + 140, y + 40, x + 152, y + 52], fill=(220, 230, 60))


def scene_f1(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(28, 32, 58))
    # floodlit track: dark asphalt between white edge lines
    d.rectangle([x, y + 30, x + w, y + h - 10], fill=(50, 50, 55))
    d.line([x, y + 30, x + w, y + 30], fill=(255, 255, 255), width=2)
    d.line([x, y + h - 10, x + w, y + h - 10], fill=(255, 255, 255), width=2)
    for dash_x in range(6, w, 22):
        d.line([x + dash_x, y + 48, x + dash_x + 10, y + 48],
               fill=(255, 220, 60), width=2)
    # race car: low body, cockpit, rear wing, wheels
    body = [(x + 60, y + 36), (x + 130, y + 36), (x + 142, y + 44),
            (x + 130, y + 50), (x + 60, y + 50)]
    d.polygon(body, fill=(180, 30, 40))
    d.rectangle([x + 92, y + 28, x + 112, y + 38], fill=(120, 20, 30))
    d.rectangle([x + 52, y + 32, x + 60, y + 50], fill=(30, 30, 30))
    for wheel_x in (70, 126):
        d.ellipse([x + wheel_x, y + 44, x + wheel_x + 12, y + 56],
                  fill=(20, 20, 20))
        d.ellipse([x + wheel_x + 3, y + 47, x + wheel_x + 9, y + 53],
                  fill=(120, 120, 120))
    # chequered flag, top-right
    for row in range(2):
        for col in range(4):
            shade = (255, 255, 255) if (row + col) % 2 == 0 else (20, 20, 20)
            d.rectangle([x + 156 + col * 8, y + 8 + row * 8,
                         x + 164 + col * 8, y + 16 + row * 8], fill=shade)
    d.rectangle([x + 156, y + 8, x + 188, y + 24], outline=(255, 255, 255))


def scene_space(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(20, 26, 52))
    # stars
    for star_x, star_y in ((14, 10), (44, 6), (90, 12),
                           (140, 8), (170, 14), (120, 4)):
        d.ellipse([x + star_x, y + star_y, x + star_x + 2, y + star_y + 2],
                  fill=(255, 255, 255))
    # parachute: red-white canopy with shroud lines
    d.pieslice([x + 62, y + 2, x + 130, y + 44], 180, 360, fill=(220, 60, 50))
    d.pieslice([x + 76, y + 2, x + 116, y + 44], 180, 360, fill=(255, 255, 255))
    for x0, y0, x1, y1 in ((70, 30, 90, 48), (122, 30, 102, 48),
                           (96, 22, 96, 48)):
        d.line([x + x0, y + y0, x + x1, y + y1], fill=(255, 255, 255), width=1)
    # capsule under the canopy
    d.pieslice([x + 82, y + 44, x + 110, y + 62], 0, 180, fill=(200, 200, 205))
    d.rectangle([x + 82, y + 44, x + 110, y + 52], fill=(200, 200, 205))
    d.rectangle([x + 90, y + 48, x + 102, y + 54], fill=(60, 90, 140))
    # ground and a small sun
    d.rectangle([x, y + h - 8, x + w, y + h], fill=(170, 150, 110))
    d.ellipse([x + 150, y + 44, x + 158, y + 52], fill=(240, 200, 90))


def scene_ebola(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(229, 216, 200))
    # clinic: white block with a green cross sign and two windows
    cx0, cy0, cx1, cy1 = x + 52, y + 22, x + 132, y + 58
    d.rectangle([cx0, cy0, cx1, cy1], fill=(250, 248, 242))
    d.rectangle([cx0, cy0, cx1, cy0 + 6], fill=(120, 130, 140))
    d.rectangle([cx0 + 34, cy0 + 10, cx0 + 46, cy0 + 22], fill=(46, 125, 80))
    d.rectangle([cx0 + 30, cy0 + 14, cx0 + 50, cy0 + 18], fill=(46, 125, 80))
    for win_x in (60, 112):
        d.rectangle([x + win_x, y + 34, x + win_x + 10, y + 44],
                    fill=(70, 110, 140))
    # health worker in a protective suit
    d.rectangle([x + 148, y + 30, x + 162, y + 58], fill=(255, 255, 255))
    d.ellipse([x + 150, y + 20, x + 160, y + 30], fill=(255, 220, 180))
    d.rectangle([x, y + 58, x + w, y + h], fill=(170, 160, 130))
    # virus: spiked circle, muted red
    vx, vy = x + 30, y + 24
    d.ellipse([vx - 8, vy - 8, vx + 8, vy + 8], fill=(120, 60, 60))
    for dx, dy in ((-10, 0), (10, 0), (0, -10), (0, 10), (-7, -7), (7, -7)):
        d.line([vx, vy, vx + dx, vy + dy], fill=(120, 60, 60), width=2)


def scene_opec(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 222, 200))
    # oil barrels in a row, each with two white bands
    for barrel_x, shade in ((28, (40, 60, 90)), (62, (178, 35, 42)),
                            (96, (40, 60, 90)), (130, (60, 90, 60))):
        d.rectangle([x + barrel_x, y + 26, x + barrel_x + 26, y + 56],
                    fill=shade)
        d.rectangle([x + barrel_x, y + 26, x + barrel_x + 26, y + 30],
                    fill=(255, 255, 255))
        d.rectangle([x + barrel_x, y + 40, x + barrel_x + 26, y + 43],
                    fill=(255, 255, 255))
    # pumpjack silhouette: beam, post, diagonal brace
    beam = [(x + 160, y + 12), (x + 186, y + 12), (x + 186, y + 20),
            (x + 160, y + 20)]
    d.polygon(beam, fill=(60, 60, 60))
    d.line([x + 172, y + 20, x + 172, y + 56], fill=(60, 60, 60), width=3)
    d.line([x + 172, y + 20, x + 156, y + 34], fill=(60, 60, 60), width=2)
    d.rectangle([x, y + 56, x + w, y + h], fill=(140, 120, 90))


def scene_kohlu(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 217, 192))
    # sun
    d.ellipse([x + 158, y + 6, x + 180, y + 28], fill=(245, 200, 110))
    # mountains, snow on the taller peak
    ridge_a = [(x, y + h), (x + 50, y + 16), (x + 100, y + h)]
    ridge_b = [(x + 80, y + h), (x + 130, y + 8), (x + 190, y + h)]
    snow = [(x + 120, y + 16), (x + 130, y + 8), (x + 140, y + 16)]
    d.polygon(ridge_a, fill=(150, 130, 100))
    d.polygon(ridge_b, fill=(130, 112, 86))
    d.polygon(snow, fill=(255, 255, 255))
    # two trucks on a road
    d.rectangle([x, y + 50, x + w, y + h], fill=(120, 110, 95))
    for truck_x in (30, 108):
        d.rectangle([x + truck_x, y + 38, x + truck_x + 52, y + 50],
                    fill=(90, 110, 140))
        d.rectangle([x + truck_x + 36, y + 30, x + truck_x + 52, y + 40],
                    fill=(70, 90, 120))
        for wheel_x in (truck_x + 6, truck_x + 40):
            d.ellipse([x + wheel_x, y + 48, x + wheel_x + 8, y + 56],
                      fill=(30, 30, 30))


def scene_sudan(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(238, 220, 180))
    # sun
    d.ellipse([x + 160, y + 6, x + 182, y + 28], fill=(245, 190, 80))
    # dunes
    dune = [(x, y + 44), (x + 60, y + 30), (x + 120, y + 44), (x + w, y + 36),
            (x + w, y + h), (x, y + h)]
    d.polygon(dune, fill=(200, 170, 110))
    # drone silhouette with two rotors
    d.rectangle([x + 84, y + 14, x + 112, y + 20], fill=(60, 60, 70))
    for rotor_x in (80, 108):
        d.ellipse([x + rotor_x, y + 10, x + rotor_x + 10, y + 14],
                  fill=(90, 90, 95))
    d.line([x + 84, y + 17, x + 78, y + 12], fill=(60, 60, 70), width=2)
    d.line([x + 112, y + 17, x + 118, y + 12], fill=(60, 60, 70), width=2)
    # small car on the road
    d.rectangle([x + 30, y + 48, x + 62, y + 56], fill=(140, 60, 50))
    d.rectangle([x + 38, y + 42, x + 54, y + 48], fill=(120, 50, 45))
    for wheel_x in (34, 54):
        d.ellipse([x + wheel_x, y + 54, x + wheel_x + 7, y + 60],
                  fill=(30, 30, 30))
    # smoke column
    d.ellipse([x + 140, y + 26, x + 156, y + 38], fill=(150, 150, 150))
    d.ellipse([x + 150, y + 18, x + 164, y + 30], fill=(170, 170, 170))


def scene_tirana(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 213, 192))
    # government building with a pediment and five columns
    bx0, by0, bx1, by1 = x + 56, y + 18, x + 138, y + 52
    d.rectangle([bx0, by0, bx1, by1], fill=(200, 190, 170))
    roof = [(x + 52, y + 20), (x + 97, y + 8), (x + 142, y + 20)]
    d.polygon(roof, fill=(170, 155, 130))
    for col_x in (64, 78, 92, 106, 120):
        d.rectangle([x + col_x, y + 26, x + col_x + 5, y + 50],
                    fill=(230, 222, 200))
    # crowd: heads and shoulders
    for head_x in range(8, w - 8, 18):
        d.ellipse([x + head_x, y + 46, x + head_x + 9, y + 55],
                  fill=(50, 45, 40))
        d.pieslice([x + head_x - 2, y + 54, x + head_x + 11, y + 66], 180, 360,
                   fill=(70, 60, 55))
    # tear-gas puffs
    for x0, y0, x1, y1, shade in ((150, 10, 172, 26, (235, 235, 235)),
                                 (164, 18, 182, 32, (220, 220, 220)),
                                 (14, 14, 30, 26, (235, 235, 235))):
        d.ellipse([x + x0, y + y0, x + x1, y + y1], fill=shade)


SCENES = {
    "spain": scene_spain,
    "hormuz": scene_hormuz,
    "kyiv": scene_kyiv,
    "taipei": scene_taipei,
    "swiss": scene_swiss,
    "tennis": scene_tennis,
    "f1": scene_f1,
    "space": scene_space,
    "ebola": scene_ebola,
    "opec": scene_opec,
    "kohlu": scene_kohlu,
    "sudan": scene_sudan,
    "tirana": scene_tirana,
}


# ---------------------------------------------------------------- data
PANELS = [
    dict(num=1, scene="spain", loc="MADRID, SPAIN · ELECTION", color=(43, 76, 126),
         head="Spain's right wins; Sánchez concedes",
         body="PP 132, Vox 52, PSOE 116; right bloc 186 of 350, with UPN's 2 seats.",
         why="Ends eight years of Socialist rule.",
         src="Interior Ministry · Reuters", sure="OFFICIAL", tag="186 OF 350"),
    dict(num=2, scene="hormuz", loc="STRAIT OF HORMUZ · SHIPPING", color=(140, 90, 43),
         head="Iran says two tankers hit mines in Hormuz",
         body="Two tankers hit mines; a 2M-barrel supertanker blew up.",
         why="The Gulf's only outlet to the sea.",
         src="IRGC · Tasnim · Reuters", sure="CLAIM", tag="2 TANKERS · CLAIM"),
    dict(num=3, scene="kyiv", loc="KYIV · WAR & DIPLOMACY", color=(43, 76, 126),
         head="Zelensky: a truce where the armies stand",
         body="Stop where we stand, then talk. 140 drones overnight; 101 downed.",
         why="Kyiv's first offer of a freeze.",
         src="Al Jazeera · Ukraine Air Force", sure="CONFIRMED", tag="TRUCE OFFER"),
    dict(num=4, scene="taipei", loc="TAIPEI, TAIWAN · ELECTION", color=(150, 60, 120),
         head="DPP doubles its haul; KMT keeps Taipei",
         body="Count confirmed Sunday: KMT 11 of 22, DPP 10. Nuclear vote passes, 7,434,677 yes.",
         src="CEC · Taipei Times", sure="CONFIRMED", tag="KMT 11 · DPP 10"),
    dict(num=5, scene="swiss", loc="BERN, SWITZERLAND · REFERENDUMS", color=(43, 110, 90),
         head="Swiss vote to ease arms exports",
         body="54.3% back easing the war-materiel law; fireworks curbed 59.8%. The pension VAT rise fails.",
         src="Swissinfo · AFP", sure="OFFICIAL", tag="54.3% YES"),
    dict(num=6, scene="tennis", loc="BOLOGNA, ITALY · TENNIS", color=(43, 110, 90),
         head="Italy take a fourth straight Davis Cup",
         body="Hosts beat Spain 2–1; Musetti and Vavassori take the deciding doubles 6–2, 7–5.",
         src="Reuters · ATP", sure="CONFIRMED", tag="4TH IN A ROW"),
    dict(num=7, scene="f1", loc="LUSAIL, QATAR · FORMULA 1", color=(28, 43, 74),
         head="Antonelli wins in Qatar as debris hits Russell",
         body="10th win of the season for the new champion. Russell 2nd after debris; Piastri 3rd.",
         src="Reuters · Formula 1", sure="CONFIRMED", tag="10TH WIN"),
    dict(num=8, scene="space", loc="INNER MONGOLIA · SPACE", color=(28, 43, 74),
         head="Tiangong's first foreign guest comes home",
         body="Shenzhou-23 lands 21:21 UTC with Pakistani Muhammad Zeeshan Ali, the first foreign visitor to Tiangong.",
         src="Xinhua · Reuters", sure="OFFICIAL", tag="21:21 UTC"),
    dict(num=9, scene="ebola", loc="DR CONGO · HEALTH", color=(120, 60, 40),
         head="DR Congo Ebola toll passes 6,000",
         body="Government count: 6,025 dead, 12,254 cases in eight provinces. The worst outbreak on record.",
         src="Govt data · Reuters", sure="OFFICIAL", tag="6,025 DEAD"),
    dict(num=10, scene="opec", loc="VIENNA · ENERGY", color=(140, 90, 43),
         head="OPEC+ leaves 2027 quotas undecided",
         body="No deal on 2027 levels; targets stay unchanged into Q1. Iraq challenged the capacity review.",
         src="OPEC · Reuters", sure="REPORTED", tag="NO 2027 DEAL"),
    dict(num=11, scene="kohlu", loc="KOHLU, PAKISTAN · ATTACK", color=(120, 60, 40),
         head="11 coal miners shot dead in Kohlu",
         body="Two trucks ambushed in Kohlu; the miners were taken to the hills and shot. The drivers were freed.",
         src="Reuters · AP", sure="REPORTED", tag="11 KILLED"),
    dict(num=12, scene="sudan", loc="W. KORDOFAN, SUDAN · WAR", color=(120, 60, 40),
         head="14 civilians killed in drone strikes",
         body="Eight in a car bound for market among the dead. Witnesses blame the army; it denies the charge.",
         src="Reuters · AP", sure="REPORTED", tag="14 DEAD"),
    dict(num=13, scene="tirana", loc="TIRANA, ALBANIA · PROTEST", color=(120, 60, 40),
         head="Tirana clashes run into a second day",
         body="12 more hurt Sunday, 20 held; an MP is hit by a rubber bullet. Crowds demand PM Rama quit.",
         src="Reuters · AP", sure="REPORTED", tag="DAY 2"),
]

NUMBERS = [
    ("186", "right-bloc seats of 350 in Spain"),
    ("2", "tankers Iran claims mined in Hormuz"),
    ("6,025", "Ebola deaths in DR Congo"),
    ("54.3%", "Swiss yes to easing arms exports"),
    ("79.6%", "Spain turnout, highest since 1982"),
    ("21:21", "UTC, Shenzhou-23 touches down"),
    ("4th", "Davis Cup in a row for Italy"),
]

ALSO = [
    (14, "AUSTRALIA", "Victoria: Coalition past 45, Wilson premier", "ABC"),
    (15, "ISRAEL", "Netanyahu–Eisenkot unity talks fail", "Reuters"),
    (16, "GAZA", "Israel backs US-led force pilot for Rafah", "France 24"),
    (17, "YEMEN", "24 Houthi targets hit by coalition", "Reuters"),
    (18, "SAUDI ARABIA", "Three Houthi missiles intercepted", "SPA"),
    (19, "PAKISTAN", "Troops to Saudi Arabia under pact", "AP"),
    (20, "ECUADOR", "Local polls amid floods; turnout 80%+", "Reuters"),
    (21, "MEXICO", "Refineries hit record 1.4M barrels/day", "La Jornada"),
    (22, "FRANCE", "France beat S. Africa 40–34", "World Rugby"),
    (23, "ENGLAND", "Arsenal 2–2 Man City, top of table", "Reuters"),
    (24, "N. ZEALAND", "Christchurch D3: NZ lead India by 243", "AFP"),
    (25, "CRETE", "190 more migrants rescued Sunday", "Reuters"),
    (26, "US", "63M under weather alerts; 5,280 flights late", "FlightAware"),
    (27, "SWITZERLAND", "Gukesh leads Sindarov 3–2, game 5", "FIDE"),
    (28, "CHINA", "Long March-6C launches four satellites", "Xinhua"),
    (29, "INDONESIA", "Java landslide kills 4, two missing", "BNPB"),
    (30, "N. ZEALAND", "10 helicopters fight wetland fire", "FENZ"),
    (31, "US", "Cygnus XL lifts off to the ISS, about 5 tonnes", "NASA"),
    (32, "INDIA", "Opposition fights seat-expansion bill", "The Hindu"),
    (33, "UK", "Net migration falls to lowest since 1997", "UK govt"),
    (34, "FRANCE", "Far-right vigils inflame unrest in Paris", "NYT"),
    (35, "INDIA", "307 new Lok Sabha seats by 2051", "NDTV"),
    (36, "S. KOREA", "Lee says Kim trip to China is possible", "Yonhap"),
    (37, "PHILIPPINES", "30 children lured to Russia", "Japan Times"),
    (38, "UKRAINE", "Kharkiv strike claim; 11 hurt", "Kyiv Independent"),
    (39, "N. ZEALAND", "Coalition one seat short", "Wire reports"),
    (40, "URUGUAY", "Libertadores goes to Palmeiras", "CONMEBOL"),
    (41, "ECUADOR", "El Niño floods kill 34 since August", "Reuters"),
    (42, "UKRAINE", "Strikes kill 5+; girl pulled from rubble", "Reuters"),
    (43, "RUSSIA", "Peskov: Europe hindering peace", "Reuters"),
    (44, "VATICAN", "Pope Leo XIV opens Advent", "Vatican News"),
    (45, "UK", "Benefits sites offline after hacking attempt", "DW"),
    (46, "AUSTRALIA", "Cross of Valour for Bondi hero", "Reuters"),
]

CHIPS = [
    ("EUROPE 16", (43, 76, 126)), ("MIDDLE EAST 6", (138, 90, 43)),
    ("OCEANIA 5", (63, 127, 184)), ("EAST ASIA 4", (179, 84, 30)),
    ("SOUTH ASIA 4", (122, 74, 138)), ("LATIN AM. 4", (106, 138, 47)),
    ("N. AMERICA 2", (46, 125, 107)), ("AFRICA 2", (201, 138, 27)),
    ("SE ASIA 2", (163, 58, 107)), ("GLOBAL 1", (85, 85, 85)),
]

TIMELINE = ("SUNDAY IN UTC — 00:10 Taiwan count · 07:00 Spain polls open "
            "· 11:00 Pope opens Advent · 15:47 Cygnus up · 19:00 Spain polls "
            "close · 21:21 Shenzhou lands")

DATE_CHECK = [
    "DATE CHECK — NOT ON THIS PAGE: Taiwan and Victoria VOTED Saturday — only their final counts came Sunday · Kunar school blast Sat · Moe Bye wedding strike Sat · LA M5.0 quake Sat",
    "Macy's 100th parade Sat · Uganda Ebola trial launch Fri 27 Nov · Nizhyn strike Fri 27 Nov · Jazan refinery strike Thu 27 Nov. Not yet: Spain's new parliament convenes 23 Dec · Cygnus reaches the ISS 1 Dec.",
]

FOOTER = ("SOURCE CHECK — OFFICIAL: an authority's own word · CONFIRMED: wire or two sources · "
          "REPORTED: one named outlet · CLAIM: one side's word, unverified. "
          "Every scene here is a drawing, not a photograph.")


# ---------------------------------------------------------------- panels
def draw_panel(d, x, y, w, h, p, big=False):
    d.rectangle([x, y, x + w, y + h], fill=WHITE, outline=LINE, width=1)
    SCENES[p["scene"]](d, x + 1, y + 1, w - 2, 64)
    # red number badge, top-left
    d.ellipse([x + 5, y + 5, x + 27, y + 27], fill=RED)
    label = str(p["num"])
    badge_f = F_BOLD(13)
    d.text((x + 16 - text_w(label, badge_f) / 2, y + 8), label,
           font=badge_f, fill=WHITE)
    tag_chip(d, x + w - 4, y + 5, p["tag"])
    # location line, shrinking the font until it fits the panel
    loc_f = F_BOLD(10)
    for size in (10, 9, 8):
        loc_f = F_BOLD(size)
        if text_w(p["loc"], loc_f) <= w - 12:
            break
    d.text((x + 6, y + 69), p["loc"], font=loc_f, fill=p["color"])
    # headline: two lines in the big panels (a WHY line follows), else three
    head_f = F_BOLD(13)
    head_lines = 2 if big else 3
    draw_wrapped(d, (x + 6, y + 84), p["head"], head_f, w - 12, INK,
                 leading=15, max_lines=head_lines)
    # body text
    body_f = F_SANS(10)
    body_grey = (60, 58, 52)
    if big:
        draw_wrapped(d, (x + 6, y + 116), p["body"], body_f, w - 12,
                     body_grey, leading=12, max_lines=2)
        d.text((x + 6, y + 142), "WHY IT MATTERS", font=F_BOLD(8), fill=RED)
        why_f = F_SERIF(10)
        draw_wrapped(d, (x + 6, y + 153), p["why"], why_f, w - 12, INK,
                     leading=11, max_lines=1)
    else:
        draw_wrapped(d, (x + 6, y + 130), p["body"], body_f, w - 12,
                     body_grey, leading=12, max_lines=3)
    # source line and the SOURCE CHECK chip, bottom-right
    src_f = F_SANS(8)
    d.text((x + 6, y + h - 13), p["src"], font=src_f, fill=GREY)
    chip_f = F_BOLD(8)
    chip_w = int(text_w(p["sure"], chip_f)) + 10
    d.rounded_rectangle([x + w - 6 - chip_w, y + h - 16, x + w - 6, y + h - 3],
                        radius=3, fill=SURE_COLORS[p["sure"]])
    d.text((x + w - 6 - chip_w + 5, y + h - 14), p["sure"], font=chip_f,
           fill=WHITE)


def draw_numbers(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=NAVY, outline=LINE, width=1)
    title_f = F_BOLD(12)
    d.text((x + 10, y + 8), "SUNDAY IN NUMBERS", font=title_f,
           fill=(255, 220, 120))
    num_f = F_BOLD(16)
    lab_f = F_SANS(10)
    row_y = y + 30
    for figure, caption in NUMBERS:
        d.text((x + 10, row_y), figure, font=num_f, fill=WHITE)
        d.text((x + 108, row_y + 3), caption, font=lab_f, fill=(210, 215, 225))
        row_y += 21


def draw_masthead(d):
    def centred(y, text, fnt, fill):
        d.text(((W - text_w(text, fnt)) / 2, y), text, font=fnt, fill=fill)

    # top strip: the day's totals
    d.rectangle([0, 0, W, 24], fill=NAVY_DARK)
    strip_f = F_BOLD(12)
    strip = ("46 STORIES · 11 REGIONS · 13 DRAWN SCENES · 24 SOURCES — "
             "EVERY ONE FROM SUNDAY 29 NOVEMBER 2026")
    centred(5, strip, strip_f, WHITE)
    # kicker
    kick_f = F_BOLD(14)
    kick = "O N E   D A Y   ·   E V E R Y W H E R E"
    centred(32, kick, kick_f, RED)
    # title
    title = "Sunday 29 November 2026"
    title_f = F_SERIF_TITLE(46)
    centred(50, title, title_f, INK)
    # subtitle: the three leads
    sub = ("Right takes Spain as Sánchez concedes · Two tankers hit mines in "
           "Hormuz, Iran's Guards say · Zelensky offers a truce on the line")
    sub_f = F_SERIF(15)
    centred(100, sub, sub_f, RED_DARK)
    # region chips, centred as a row
    chip_f = F_BOLD(10)
    spans = [int(text_w(name, chip_f)) + 16 for name, _ in CHIPS]
    row_w = sum(spans) + 6 * (len(CHIPS) - 1)
    pen_x = (W - row_w) / 2
    for (name, colour), span in zip(CHIPS, spans):
        d.rounded_rectangle([pen_x, 122, pen_x + span, 142], radius=10,
                            fill=colour)
        d.text((pen_x + 8, 127), name, font=chip_f, fill=WHITE)
        pen_x += span + 6
    # timeline strip
    d.rectangle([14, 146, W - 14, 166], fill=NAVY)
    time_f = F_BOLD(10)
    centred(151, TIMELINE, time_f, WHITE)


# ---------------------------------------------------------------- map
CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-75, 73), (-60, 62),
     (-55, 47), (-70, 42), (-75, 35), (-80, 26), (-90, 21), (-97, 16),
     (-105, 20), (-115, 28), (-125, 40), (-125, 49), (-145, 60), (-165, 60)],
    # Greenland
    [(-45, 60), (-30, 68), (-20, 70), (-35, 76), (-55, 74)],
    # South America
    [(-78, 7), (-60, 10), (-50, 0), (-35, -8), (-40, -20), (-48, -28),
     (-58, -35), (-65, -45), (-70, -52), (-73, -40), (-80, -20), (-81, -5)],
    # Europe
    [(-10, 36), (-9, 43), (0, 48), (-2, 50), (5, 53), (8, 57), (12, 55),
     (18, 56), (21, 59), (25, 60), (30, 62), (30, 70), (20, 70), (12, 65),
     (5, 60), (0, 55), (-5, 50), (-10, 44)],
    # Africa
    [(-6, 35), (10, 37), (20, 32), (32, 31), (35, 28), (43, 12), (51, 11),
     (48, 0), (40, -12), (35, -20), (32, -29), (25, -34), (18, -35),
     (12, -18), (8, 4), (-8, 5), (-16, 12), (-17, 20), (-15, 27)],
    # Asia
    [(30, 36), (35, 42), (40, 45), (45, 48), (50, 52), (60, 55), (70, 60),
     (80, 68), (100, 72), (120, 73), (140, 72), (160, 70), (178, 66),
     (170, 60), (162, 55), (158, 50), (142, 45), (140, 40), (130, 35),
     (127, 33), (120, 30), (110, 20), (108, 10), (103, 5), (100, 8),
     (95, 15), (90, 22), (85, 20), (80, 15), (75, 8), (70, 20), (65, 25),
     (60, 25), (55, 26), (50, 28), (48, 30), (43, 32), (40, 36), (35, 36)],
    # Australia
    [(113, -22), (114, -30), (120, -34), (130, -32), (137, -35), (140, -38),
     (147, -39), (150, -37), (153, -32), (146, -19), (142, -11), (136, -12),
     (132, -12), (126, -14), (122, -17), (118, -20)],
]

PINS = [
    (1, -3.7, 40.4), (2, 56.5, 26.5), (3, 30.5, 50.45),
    (4, 121.56, 25.03), (5, 7.45, 46.95), (6, 11.34, 44.49),
    (7, 51.5, 25.4), (8, 100.3, 41.3), (9, 23.0, -2.0),
    (10, 16.37, 48.2), (11, 69.5, 29.9), (12, 28.0, 12.0),
    (13, 19.8, 41.3),
]

MAP_LEGEND = [
    "1 Madrid · 2 Hormuz · 3 Kyiv · 4 Taipei · 5 Bern · 6 Bologna · 7 Lusail",
    "8 Mongolia · 9 DR Congo · 10 Vienna · 11 Kohlu · 12 W. Kordofan · 13 Tirana",
]


def draw_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(220, 232, 238), outline=LINE, width=1)

    def project(lon, lat):
        px = x + (lon + 170) / 360 * w
        py = y + h - (lat + 55) / 140 * h
        return (px, py)

    land = (185, 196, 166)
    coast = (138, 154, 118)
    for outline in CONTINENTS:
        d.polygon([project(lon, lat) for lon, lat in outline],
                  fill=land, outline=coast)
    pin_f = F_BOLD(7)
    for number, lon, lat in PINS:
        px, py = project(lon, lat)
        d.ellipse([px - 6, py - 6, px + 6, py + 6], fill=RED,
                  outline=WHITE, width=1)
        glyph = str(number)
        d.text((px - text_w(glyph, pin_f) / 2, py - 5), glyph, font=pin_f,
               fill=WHITE)


def draw_also(d):
    head_f = F_BOLD(12)
    d.text((14, 734), "MORE FROM SUNDAY 29 NOVEMBER — 33 STORIES, BY REGION",
           font=head_f, fill=INK)
    d.text((648, 734), "ON THE MAP — numbers match the pictured stories",
           font=head_f, fill=INK)
    num_f = F_BOLD(9)
    reg_f = F_BOLD(9)
    txt_f = F_SANS(9)
    for i, (num, region, text, src) in enumerate(ALSO):
        left_col = i < 17
        lx = 14 if left_col else 330
        ly = 754 + (i % 17) * 12
        d.text((lx, ly), str(num), font=num_f, fill=RED)
        rx = lx + 20
        d.text((rx, ly), region, font=reg_f, fill=INK)
        tx = rx + text_w(region, reg_f) + 4
        d.text((tx, ly), "— " + text, font=txt_f, fill=(60, 58, 52))
        sx = tx + text_w("— " + text, txt_f) + 3
        d.text((sx, ly), "(" + src + ")", font=txt_f, fill=GREY)
    draw_map(d, 648, 752, 362, 156)
    leg_f = F_SANS(9)
    leg_y = 912
    for line in MAP_LEGEND:
        d.text((648, leg_y), line, font=leg_f, fill=(60, 58, 52))
        leg_y += 13


def draw_bottom(d):
    # date-check box, red outline
    d.rectangle([14, 966, W - 14, 998], outline=RED, width=2)
    check_f = F_SANS(9)
    d.text((22, 970), DATE_CHECK[0], font=check_f, fill=INK)
    d.text((22, 984), DATE_CHECK[1], font=check_f, fill=INK)
    # footer, centred
    foot_f = F_SANS(9)
    d.text(((W - text_w(FOOTER, foot_f)) / 2, 1004), FOOTER, font=foot_f,
           fill=GREY)


def validate():
    """Check the story data is internally consistent before drawing.

    Catches edits that would silently misnumber the page: every panel
    needs a scene that exists, panel numbers must run 1..13, the ALSO
    list must continue 14..46, and every map pin must match a panel.
    """
    assert len(PANELS) == 13, "need 13 pictured panels"
    assert [p["num"] for p in PANELS] == list(range(1, 14))
    assert all(p["scene"] in SCENES for p in PANELS)
    assert all(p["sure"] in SURE_COLORS for p in PANELS)
    assert len(ALSO) == 33, "need 33 further stories"
    assert [row[0] for row in ALSO] == list(range(14, 47))
    assert [pin[0] for pin in PINS] == list(range(1, 14))
    assert len(NUMBERS) == 7 and len(CHIPS) == 10


def build():
    validate()
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    draw_masthead(d)
    # first row: the three big panels, then the numbers box
    cols = [14, 214, 414, 614, 814]
    rows = [172, 359, 546]
    for i in range(3):
        draw_panel(d, cols[i], rows[0], 194, 182, PANELS[i], big=True)
    draw_numbers(d, cols[3], rows[0], 394, 182)
    # second and third rows: panels 4-13
    for i in range(5):
        draw_panel(d, cols[i], rows[1], 194, 182, PANELS[3 + i])
        draw_panel(d, cols[i], rows[2], 194, 182, PANELS[8 + i])
    draw_also(d)
    draw_bottom(d)
    return img


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "out"
    os.makedirs(outdir, exist_ok=True)
    img = build()
    path = os.path.join(outdir, "entry.png")
    img.save(path, format="PNG", optimize=True)
    size = os.path.getsize(path)
    width, height = img.size
    print(f"wrote {path}: {width}x{height}, {size} bytes")
    if size > 1048576:
        raise SystemExit("entry.png exceeds 1 MiB")


if __name__ == "__main__":
    main()
