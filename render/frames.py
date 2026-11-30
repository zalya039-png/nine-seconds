#!/usr/bin/env python3
"""Nine Seconds Before the Deadline — frame generator.

Renders a 1080x1920 (9:16) clip at 30 fps: a make.fun bounty in its final
nine seconds. A giant countdown ticks 9 -> 0 over a live leaderboard whose
scores jitter upward; new entries slide in at t=3s and t=6s; at t=8.2s the
last entry slams in on top — this very video — and at 0 the board locks.
The stake is stated on screen throughout. Deterministic (seeded), no
network, frames written as PNGs for ffmpeg to encode.
"""
import math
import os
import random
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, DUR = 1080, 1920, 30, 9.0
FRAMES = int(FPS * DUR)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "frames")
os.makedirs(OUT, exist_ok=True)

INK = (13, 18, 32)
PANEL = (21, 30, 52)
PANEL_EDGE = (52, 71, 110)
PAPER = (238, 240, 244)
MUTED = (148, 163, 189)
GOLD = (232, 176, 75)
MAGENTA = (196, 28, 131)
GREEN = (64, 199, 132)
RED = (240, 92, 92)

FD = "/usr/share/fonts/truetype/dejavu"


def fit(text, size, maxw, mono=False, start=None):
    """Largest DejaVu Bold font (<= start or size) whose text fits maxw px."""
    path = f"{FD}/DejaVuSansMono-Bold.ttf" if mono else f"{FD}/DejaVuSans-Bold.ttf"
    s = start or size
    probe = ImageDraw.Draw(Image.new("RGB", (8, 8)))
    while s > 18:
        f = ImageFont.truetype(path, s)
        if probe.textlength(text, font=f) <= maxw:
            return f
        s -= 2
    return ImageFont.truetype(path, s)


F_TITLE = ImageFont.truetype(f"{FD}/DejaVuSans-Bold.ttf", 92)
F_TITLE2 = fit("BEFORE THE DEADLINE", 92, 940)
F_PILL = fit("MAKE.FUN BOUNTY", 44, 330)
F_SMALL = ImageFont.truetype(f"{FD}/DejaVuSans.ttf", 36)
F_COUNT = ImageFont.truetype(f"{FD}/DejaVuSans-Bold.ttf", 300)
F_LOCKED = fit("LOCKED", 160, 800)
F_FOOT = fit("AT STAKE: $100 IN USDC · TOP 50 SHARE IT", 40, 940)

# name, base score, colour tag (short display names so rows never collide)
BASE = [
    ("Token Launch Radar", 98420, GOLD),
    ("Rubik's Cube Solver", 87310, GREEN),
    ("Tumbleworks", 76540, GOLD),
    ("Hearth & Ledger", 65120, GREEN),
    ("The World in a Day", 54980, GOLD),
]
ARRIVALS = [
    (3.0, ("Lullock", 61230, GREEN)),
    (6.0, ("Ember vs Tide", 70840, GOLD)),
]
LAST_AT = 8.2
LAST = ("★ THIS VIDEO", 99999, MAGENTA)


def ease(x):
    return 1 - (1 - x) ** 3


def board_at(t, rng):
    rows = [[n, s, c, 1.0] for n, s, c in BASE]  # base rows start fully slid in
    for at, (n, s, c) in ARRIVALS:
        if t >= at:
            rows.append([n, s, c, min(1.0, (t - at) / 0.45)])
    if t >= LAST_AT:
        rows.append([LAST[0], LAST[1], LAST[2], min(1.0, (t - LAST_AT) / 0.3)])
    # scores creep up as if views and likes keep landing
    for r in rows:
        r[1] += int(rng.random() * 90 * max(t, 0.1))
    rows.sort(key=lambda r: -r[1])
    return rows[:6]


def draw_frame(i):
    t = i / FPS
    rng = random.Random(20261129 + i // FPS)  # stable within each second
    img = Image.new("RGB", (W, H), INK)
    d = ImageDraw.Draw(img)
    # faint grid
    for gx in range(0, W, 90):
        d.line([(gx, 0), (gx, H)], fill=(18, 25, 44))
    for gy in range(0, H, 90):
        d.line([(0, gy), (W, gy)], fill=(18, 25, 44))

    # header
    pill_w = d.textlength("MAKE.FUN BOUNTY", font=F_PILL) + 64
    d.rounded_rectangle([70, 64, 70 + pill_w, 140], 38, fill=MAGENTA)
    d.text((102, 86), "MAKE.FUN BOUNTY", font=F_PILL, fill=(255, 255, 255))
    d.text((70, 176), "NINE SECONDS", font=F_TITLE, fill=PAPER)
    d.text((70, 282), "BEFORE THE DEADLINE", font=F_TITLE2, fill=GOLD)

    remain = max(0.0, DUR - t)
    locked = t >= DUR - 1 / FPS
    # countdown block
    big = "LOCKED" if locked else f"{math.ceil(remain)}"
    fnt = F_LOCKED if locked else F_COUNT
    tw = d.textlength(big, font=fnt)
    col = RED if remain <= 3.0 else PAPER
    if locked:
        d.text(((W - tw) / 2, 500), big, font=fnt, fill=RED)
    else:
        d.text(((W - tw) / 2, 420), big, font=fnt, fill=col)
        frac = remain - math.floor(remain)
        d.rectangle([140, 780, 940, 796], fill=PANEL_EDGE)
        d.rectangle([140, 780, 140 + 800 * frac, 796], fill=RED if remain <= 3 else GOLD)
    d.text((70, 830), "ENTRIES LANDING · LEADERBOARD SETTLING", font=F_SMALL, fill=MUTED)

    # leaderboard panel
    rows = board_at(t, rng)
    x0, y0, rh = 60, 920, 118
    d.rounded_rectangle([x0, y0 - 30, W - 60, y0 + rh * 6 + 26], 28, fill=PANEL, outline=PANEL_EDGE, width=3)
    for k, (name, score, tagc, slide) in enumerate(rows):
        y = y0 + k * rh
        off = int((1 - ease(slide)) * 700) if slide < 1.0 else 0
        is_last = name.startswith("★")
        if is_last:
            d.rounded_rectangle([x0 + 18 + off, y + 8, W - 78 + off, y + rh - 10], 18, fill=(64, 20, 52), outline=MAGENTA, width=4)
        sc = f"{score:,}"
        f_score = fit(sc, 46, 250, mono=True)
        sc_w = d.textlength(sc, font=f_score)
        f_row = fit(name, 46, (W - 100 - sc_w - 30) - (x0 + 120))
        d.text((x0 + 44 + off, y + 34), f"{k+1}", font=f_row, fill=GOLD if k == 0 else MUTED)
        d.text((x0 + 120 + off, y + 34), name, font=f_row, fill=(255, 210, 235) if is_last else PAPER)
        d.text((W - 100 - sc_w + off, y + 34), sc, font=f_score, fill=tagc)

    # stake + last-entry statements
    fy = 1740
    if t >= LAST_AT:
        d.text((70, fy), "THE LAST ENTRY WAS THIS VIDEO.", font=F_FOOT, fill=(255, 210, 235))
    else:
        d.text((70, fy), "THE LAST ENTRY IS STILL OUT THERE…", font=F_FOOT, fill=MUTED)
    d.text((70, fy + 62), "AT STAKE: $100 IN USDC · TOP 50 SHARE IT", font=F_FOOT, fill=GOLD)
    img.save(os.path.join(OUT, f"f{i:04d}.png"))


if __name__ == "__main__":
    for i in range(FRAMES):
        draw_frame(i)
    print(f"wrote {FRAMES} frames to {OUT}")
