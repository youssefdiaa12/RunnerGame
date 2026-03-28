"""Generate all sprite sheets and sound files for the runner game."""
import math
from PIL import Image, ImageDraw
import os
import struct
import wave
import array

OUT = "runner_game/images"
SND = "runner_game/sounds"
MUS = "runner_game/music"

# ── helpers ──────────────────────────────────────────────────────────────────

def save(img, name):
    img.save(os.path.join(OUT, name + ".png"))

def blank(w, h):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))

# ── HERO sprite sheet  (6 run frames + 4 idle frames = 10 frames, 48×48 each)
# Layout: row 0 = run (6), row 1 = idle (4)
FRAME = 48
HERO_COLS = 6
HERO_ROWS = 2

def draw_hero_frame(draw, ox, oy, frame_idx, is_idle):
    """Draw a simple pixel-art hero in a 48×48 cell."""
    t = frame_idx
    # body colour
    bc = (70, 130, 200)   # blue jacket
    sc = (255, 220, 170)  # skin
    hc = (60, 40, 20)     # hair/shoe dark
    lc = (40, 80, 160)    # leg colour

    # head
    draw.ellipse([ox+18, oy+4, ox+30, oy+18], fill=sc, outline=hc)
    # hair
    draw.rectangle([ox+18, oy+4, ox+30, oy+9], fill=hc)
    # body
    draw.rectangle([ox+16, oy+18, ox+32, oy+34], fill=bc, outline=(40,80,150))

    if is_idle:
        # idle: slight bob
        bob = int(math.sin(t * math.pi / 2) * 2)
        # arms at sides
        draw.rectangle([ox+10, oy+19+bob, ox+15, oy+30+bob], fill=sc)
        draw.rectangle([ox+33, oy+19+bob, ox+38, oy+30+bob], fill=sc)
        # legs straight
        draw.rectangle([ox+17, oy+34, ox+23, oy+44], fill=lc)
        draw.rectangle([ox+25, oy+34, ox+31, oy+44], fill=lc)
        # shoes
        draw.rectangle([ox+15, oy+43, ox+24, oy+47], fill=hc)
        draw.rectangle([ox+24, oy+43, ox+33, oy+47], fill=hc)
    else:
        # run cycle
        angle = t * math.pi / 3
        # left leg
        lly = int(math.sin(angle) * 8)
        rly = int(-math.sin(angle) * 8)
        # arms swing opposite to legs
        lay = -lly
        ray = -rly
        # left arm
        draw.rectangle([ox+10, oy+19+lay, ox+15, oy+30+lay], fill=sc)
        # right arm
        draw.rectangle([ox+33, oy+19+ray, ox+38, oy+30+ray], fill=sc)
        # left leg
        draw.rectangle([ox+17, oy+34+lly, ox+23, oy+44+lly], fill=lc)
        draw.rectangle([ox+15, oy+43+lly, ox+24, oy+47+lly], fill=hc)
        # right leg
        draw.rectangle([ox+25, oy+34+rly, ox+31, oy+44+rly], fill=lc)
        draw.rectangle([ox+24, oy+43+rly, ox+33, oy+47+rly], fill=hc)

sheet = blank(FRAME * HERO_COLS, FRAME * HERO_ROWS)
d = ImageDraw.Draw(sheet)
for i in range(6):
    draw_hero_frame(d, i * FRAME, 0, i, False)
for i in range(4):
    draw_hero_frame(d, i * FRAME, FRAME, i, True)
save(sheet, "hero_sheet")
print("hero_sheet done")

# ── ENEMY 1: Ground Slime (6 run + 4 idle, 40×40) ───────────────────────────
S = 40

def draw_slime_frame(draw, ox, oy, t, is_idle):
    gc = (80, 200, 80)   # green body
    dc = (40, 130, 40)   # dark green
    ec = (255, 255, 255) # eye white
    ep = (0, 0, 0)       # pupil
    if is_idle:
        squish = int(math.sin(t * math.pi / 2) * 2)
    else:
        squish = int(math.sin(t * math.pi / 3) * 3)
    # body ellipse – squish when idle breathing
    body_top = 10 + squish
    draw.ellipse([ox+4, oy+body_top, ox+S-4, oy+S-4], fill=gc, outline=dc)
    # eyes
    draw.ellipse([ox+11, oy+body_top+4, ox+18, oy+body_top+11], fill=ec)
    draw.ellipse([ox+22, oy+body_top+4, ox+29, oy+body_top+11], fill=ec)
    draw.ellipse([ox+13, oy+body_top+6, ox+16, oy+body_top+9], fill=ep)
    draw.ellipse([ox+24, oy+body_top+6, ox+27, oy+body_top+9], fill=ep)
    if not is_idle:
        # little legs
        leg_offset = int(math.sin(t * math.pi / 3) * 4)
        draw.ellipse([ox+8, oy+S-8+leg_offset, ox+16, oy+S], fill=dc)
        draw.ellipse([ox+24, oy+S-8-leg_offset, ox+32, oy+S], fill=dc)

SLIME_COLS = 6
slime_sheet = blank(S * SLIME_COLS, S * 2)
d2 = ImageDraw.Draw(slime_sheet)
for i in range(6):
    draw_slime_frame(d2, i * S, 0, i, False)
for i in range(4):
    draw_slime_frame(d2, i * S, S, i, True)
save(slime_sheet, "slime_sheet")
print("slime_sheet done")

# ── ENEMY 2: Flying Bat (6 fly + 4 idle, 40×32) ─────────────────────────────
BW, BH = 48, 32

def draw_bat_frame(draw, ox, oy, t, is_idle):
    bc = (80, 30, 120)   # purple body
    wc = (120, 50, 160)  # wing
    ec = (255, 80, 80)   # red eye
    # wing flap angle
    if is_idle:
        flap = int(math.sin(t * math.pi / 2) * 5)
    else:
        flap = int(math.sin(t * math.pi / 3) * 10)
    # body
    draw.ellipse([ox+16, oy+8, ox+32, oy+26], fill=bc)
    # left wing
    pts_l = [ox+16, oy+16, ox+4, oy+12+flap, ox+8, oy+24+flap//2]
    draw.polygon(pts_l, fill=wc)
    # right wing
    pts_r = [ox+32, oy+16, ox+44, oy+12+flap, ox+40, oy+24+flap//2]
    draw.polygon(pts_r, fill=wc)
    # eyes
    draw.ellipse([ox+20, oy+12, ox+24, oy+16], fill=ec)
    draw.ellipse([ox+25, oy+12, ox+29, oy+16], fill=ec)
    # ears
    draw.polygon([ox+18,oy+8, ox+14,oy+2, ox+21,oy+8], fill=bc)
    draw.polygon([ox+30,oy+8, ox+34,oy+2, ox+27,oy+8], fill=bc)

BAT_COLS = 6
bat_sheet = blank(BW * BAT_COLS, BH * 2)
d3 = ImageDraw.Draw(bat_sheet)
for i in range(6):
    draw_bat_frame(d3, i * BW, 0, i, False)
for i in range(4):
    draw_bat_frame(d3, i * BW, BH, i, True)
save(bat_sheet, "bat_sheet")
print("bat_sheet done")

# ── BACKGROUND tiles ─────────────────────────────────────────────────────────
bg = Image.new("RGB", (800, 500), (30, 10, 60))   # night sky
draw_bg = ImageDraw.Draw(bg)
import random
rng = random.Random(42)
for _ in range(80):
    x, y = rng.randint(0, 800), rng.randint(0, 300)
    r = rng.randint(1, 3)
    draw_bg.ellipse([x-r, y-r, x+r, y+r], fill=(255,255,200))
# ground
draw_bg.rectangle([0, 400, 800, 500], fill=(50, 80, 40))
draw_bg.rectangle([0, 390, 800, 405], fill=(70, 110, 50))
bg.save(os.path.join(OUT, "background.png"))
print("background done")

# ground platform strip
plat = Image.new("RGB", (800, 110), (50, 80, 40))
dp = ImageDraw.Draw(plat)
dp.rectangle([0, 0, 800, 15], fill=(70, 110, 50))
plat.save(os.path.join(OUT, "ground.png"))
print("ground done")

# coin sprite sheet (6 frames, 24×24)
COIN_FRAMES = 6
coin_sheet = blank(24 * COIN_FRAMES, 24)
dc = ImageDraw.Draw(coin_sheet)
for i in range(COIN_FRAMES):
    cx = i * 24 + 12
    w = int(abs(math.cos(i * math.pi / COIN_FRAMES)) * 10) + 1
    dc.ellipse([cx - w, 3, cx + w, 21], fill=(255, 215, 0), outline=(200,160,0))
save(coin_sheet, "coin_sheet")
print("coin_sheet done")

# heart / life icon
heart = blank(24, 24)
dh = ImageDraw.Draw(heart)
dh.ellipse([2,4,12,14], fill=(220,30,30))
dh.ellipse([12,4,22,14], fill=(220,30,30))
dh.polygon([2,10, 12,22, 22,10], fill=(220,30,30))
heart.save(os.path.join(OUT, "heart.png"))
print("heart done")

# ── SOUNDS (simple WAV tones) ─────────────────────────────────────────────────
def make_wav(path, freq, duration, volume=0.3, wave_type="sine"):
    rate = 44100
    n = int(rate * duration)
    buf = array.array('h')
    for i in range(n):
        t_ = i / rate
        if wave_type == "sine":
            val = math.sin(2 * math.pi * freq * t_)
        else:  # square
            val = 1.0 if math.sin(2 * math.pi * freq * t_) > 0 else -1.0
        # fade out last 10%
        env = 1.0 if i < n * 0.9 else (n - i) / (n * 0.1)
        buf.append(int(val * volume * 32767 * env))
    with wave.open(path, 'w') as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(rate)
        f.writeframes(buf.tobytes())

make_wav(f"{SND}/jump.wav",     440, 0.15, 0.4)
make_wav(f"{SND}/hit.wav",      180, 0.20, 0.5, "square")
make_wav(f"{SND}/coin.wav",     880, 0.15, 0.35)
make_wav(f"{SND}/gameover.wav", 220, 0.5,  0.4, "square")
make_wav(f"{SND}/win.wav",      660, 0.5,  0.4)
print("sounds done")

# ── MUSIC (looping background music as WAV) ───────────────────────────────────
def make_music(path, duration=8.0):
    rate = 44100
    n = int(rate * duration)
    buf = array.array('h')
    melody = [261, 294, 330, 349, 392, 349, 330, 294]  # C major scale loop
    note_len = int(rate * 0.4)
    for i in range(n):
        note_idx = (i // note_len) % len(melody)
        freq = melody[note_idx]
        t_ = i / rate
        val = (math.sin(2 * math.pi * freq * t_) * 0.3 +
               math.sin(2 * math.pi * freq * 2 * t_) * 0.1)
        pos_in_note = i % note_len
        env = 1.0 if pos_in_note < note_len * 0.8 else (note_len - pos_in_note) / (note_len * 0.2)
        buf.append(int(val * env * 32767))
    with wave.open(path, 'w') as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(rate)
        f.writeframes(buf.tobytes())

make_music(f"{MUS}/theme.wav")
print("music done")
print("All assets generated!")
