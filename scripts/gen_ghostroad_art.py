"""Generate original cover/thumb art for the ghost road driving game.
Pure procedural drawing with PIL - no copyrighted assets involved.
"""
import math
import random
from PIL import Image, ImageDraw, ImageFilter

random.seed(7)

def make_image(w, h, out_path):
    img = Image.new("RGB", (w, h), (5, 6, 10))
    draw = ImageDraw.Draw(img)

    horizon = int(h * 0.42)

    # Sky gradient (near-black to deep indigo near horizon)
    for y in range(0, horizon):
        t = y / max(1, horizon)
        r = int(4 + 10 * t)
        g = int(5 + 12 * t)
        b = int(10 + 26 * t)
        draw.line([(0, y), (w, y)], fill=(r, g, b))

    # Faint moon
    moon_x, moon_y, moon_r = int(w * 0.78), int(horizon * 0.32), int(h * 0.05)
    moon_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    md = ImageDraw.Draw(moon_layer)
    for rr in range(moon_r * 4, moon_r, -2):
        a = int(18 * (1 - rr / (moon_r * 4)))
        md.ellipse([moon_x - rr, moon_y - rr, moon_x + rr, moon_y + rr], fill=(180, 200, 230, a))
    md.ellipse([moon_x - moon_r, moon_y - moon_r, moon_x + moon_r, moon_y + moon_r], fill=(225, 230, 240, 235))
    img.paste(Image.alpha_composite(Image.new("RGBA", (w, h), (0,0,0,0)), moon_layer).convert("RGB"), (0, 0), moon_layer)

    # Silhouette tree line near horizon
    tree_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    td = ImageDraw.Draw(tree_layer)
    x = -20
    base_y = horizon
    while x < w + 20:
        th = random.randint(int(h*0.03), int(h*0.11))
        tw = random.randint(10, 26)
        td.polygon([(x, base_y), (x+tw//2, base_y-th), (x+tw, base_y)], fill=(8, 10, 16, 235))
        x += random.randint(8, 22)
    img.paste(tree_layer, (0, 0), tree_layer)

    # Ground (asphalt) below horizon, dark + slight gradient
    for y in range(horizon, h):
        t = (y - horizon) / max(1, h - horizon)
        r = int(10 + 4 * t)
        g = int(11 + 4 * t)
        b = int(15 + 6 * t)
        draw.line([(0, y), (w, y)], fill=(r, g, b))

    # Perspective road (trapezoid) converging to a vanishing point on horizon
    vp_x = w * 0.5
    bottom_half_w = w * 0.46
    top_half_w = w * 0.03
    road_poly = [
        (vp_x - top_half_w, horizon),
        (vp_x + top_half_w, horizon),
        (vp_x + bottom_half_w, h),
        (vp_x - bottom_half_w, h),
    ]
    draw.polygon(road_poly, fill=(24, 25, 31))

    # Road edge lines
    draw.line([(vp_x - top_half_w, horizon), (vp_x - bottom_half_w, h)], fill=(70, 72, 82), width=3)
    draw.line([(vp_x + top_half_w, horizon), (vp_x + bottom_half_w, h)], fill=(70, 72, 82), width=3)

    # Dashed centre line using perspective scaling
    n_dash = 14
    for i in range(n_dash):
        t0 = i / n_dash
        t1 = (i + 0.45) / n_dash
        if i % 2 == 0:
            continue
        def lerp_w(t):
            return top_half_w + (bottom_half_w - top_half_w) * (t ** 1.8)
        def lerp_y(t):
            return horizon + (h - horizon) * (t ** 1.8)
        y0, y1 = lerp_y(t0), lerp_y(t1)
        hw0, hw1 = lerp_w(t0) * 0.012, lerp_w(t1) * 0.012
        draw.polygon([(vp_x - hw0, y0), (vp_x + hw0, y0), (vp_x + hw1, y1), (vp_x - hw1, y1)], fill=(150, 150, 120))

    # Fog layers (soft white bands, thicker near horizon)
    fog_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    fd = ImageDraw.Draw(fog_layer)
    for i, band_y in enumerate(range(horizon - 10, h, max(18, (h - horizon)//10))):
        alpha = max(10, 150 - i * 14)
        fd.ellipse([-w*0.2, band_y - 30, w*1.2, band_y + 40], fill=(180, 190, 200, alpha))
    fog_layer = fog_layer.filter(ImageFilter.GaussianBlur(18))
    img.paste(Image.alpha_composite(img.convert("RGBA"), fog_layer).convert("RGB"), (0, 0))

    # Headlight cones from bottom centre (two cones)
    light_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ld = ImageDraw.Draw(light_layer)
    car_x = vp_x
    car_y = h + 10
    for dx in (-bottom_half_w*0.22, bottom_half_w*0.22):
        src = (car_x + dx, car_y)
        spread = 55
        length = h * 0.62
        ang = -90
        a1 = math.radians(ang - spread/2)
        a2 = math.radians(ang + spread/2)
        p1 = (src[0] + length*math.cos(a1), src[1] + length*math.sin(a1))
        p2 = (src[0] + length*math.cos(a2), src[1] + length*math.sin(a2))
        ld.polygon([src, p1, p2], fill=(255, 240, 190, 48))
    light_layer = light_layer.filter(ImageFilter.GaussianBlur(14))
    img.paste(Image.alpha_composite(img.convert("RGBA"), light_layer).convert("RGB"), (0, 0))

    # Ghost woman silhouette standing mid-road, glowing faintly, simple dress silhouette
    ghost_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(ghost_layer)
    gx, gy = vp_x + bottom_half_w*0.06, h*0.70
    gh = h * 0.30
    # soft glow
    for rr in range(int(gh*0.9), 0, -4):
        a = int(10 * (1 - rr/(gh*0.9)))
        gd.ellipse([gx-rr*0.5, gy-rr, gx+rr*0.5, gy+rr*0.25], fill=(210, 225, 255, a))
    # dress (traditional long skirt silhouette, flared)
    dress_top_w = gh*0.16
    dress_bot_w = gh*0.42
    dress_top_y = gy - gh*0.55
    dress_bot_y = gy + gh*0.18
    gd.polygon([
        (gx - dress_top_w, dress_top_y),
        (gx + dress_top_w, dress_top_y),
        (gx + dress_bot_w, dress_bot_y),
        (gx - dress_bot_w, dress_bot_y),
    ], fill=(232, 238, 248, 235))
    # torso/arms
    gd.polygon([
        (gx - dress_top_w*0.8, dress_top_y),
        (gx + dress_top_w*0.8, dress_top_y),
        (gx + dress_top_w*1.6, dress_top_y - gh*0.10),
        (gx - dress_top_w*1.6, dress_top_y - gh*0.10),
    ], fill=(224, 230, 244, 225))
    # head
    head_r = gh*0.085
    head_cy = dress_top_y - gh*0.12 - head_r
    gd.ellipse([gx-head_r, head_cy-head_r, gx+head_r, head_cy+head_r], fill=(220, 226, 240, 235))
    # hair (long, dark, flowing past shoulders)
    gd.polygon([
        (gx-head_r*1.1, head_cy-head_r*0.3),
        (gx+head_r*1.1, head_cy-head_r*0.3),
        (gx+head_r*0.9, head_cy+gh*0.30),
        (gx-head_r*0.9, head_cy+gh*0.30),
    ], fill=(14, 13, 18, 235))
    ghost_layer = ghost_layer.filter(ImageFilter.GaussianBlur(1))
    img.paste(Image.alpha_composite(img.convert("RGBA"), ghost_layer).convert("RGB"), (0, 0))

    # Vignette
    vign = Image.new("L", (w, h), 0)
    vd = ImageDraw.Draw(vign)
    vd.ellipse([-w*0.25, -h*0.3, w*1.25, h*1.25], fill=255)
    vign = vign.filter(ImageFilter.GaussianBlur(80))
    dark = Image.new("RGB", (w, h), (0,0,0))
    img = Image.composite(img, dark, vign)

    img.save(out_path, quality=92)
    print("saved", out_path, img.size)

make_image(1280, 720, "/home/claude/fifacraft/ghostroad-cover.png")
make_image(640, 360, "/home/claude/fifacraft/ghostroad-thumb.png")
