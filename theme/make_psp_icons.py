#!/usr/bin/env python3
"""PSP mode: original white "glass" category/item icons in the PSP XMB style.

All shapes are drawn here from simple geometry (no Sony artwork). Output:
theme/particles/psp_cat_<id>.png and psp_item_<name>.png, 256x256 RGBA,
embedded in the ELF by gen_particles_header.py (prefix psp_).
Usage: python3 theme/make_psp_icons.py [out_dir]
"""
import math, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageChops

S = 1024                  # drawing size (4x supersampling)
OUT = 256
OUT_DIR = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent / 'particles'


def canvas():
    return Image.new('L', (S, S), 0)


def rr(d, box, r, fill=255):
    d.rounded_rectangle(box, r, fill=fill)


def ell(d, cx, cy, rx, ry=None, fill=255):
    ry = rx if ry is None else ry
    d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=fill)


def ring(m, cx, cy, r, w):
    d = ImageDraw.Draw(m)
    ell(d, cx, cy, r)
    ell(d, cx, cy, r - w, fill=0)


# ---- shapes (mask 0..255 on a 1024 canvas, glyph roughly inside 140..884) ----
def settings():   # toolbox
    m = canvas(); d = ImageDraw.Draw(m)
    rr(d, (150, 360, 874, 800), 70)
    rr(d, (370, 220, 654, 400), 60); rr(d, (430, 280, 594, 400), 20, fill=0)
    d.rectangle((150, 520, 874, 552), fill=0)
    rr(d, (462, 480, 562, 600), 18)
    return m


def photo():      # camera
    m = canvas(); d = ImageDraw.Draw(m)
    rr(d, (130, 330, 894, 820), 90)
    rr(d, (360, 220, 664, 380), 50)
    ell(d, 512, 575, 210, fill=0); ell(d, 512, 575, 150); ell(d, 512, 575, 80, fill=0)
    ell(d, 470, 535, 26)
    rr(d, (720, 390, 820, 440), 20, fill=0)
    return m


def music():      # beamed eighth notes
    m = canvas(); d = ImageDraw.Draw(m)
    ell(d, 330, 770, 120, 90); ell(d, 720, 700, 120, 90)
    d.rectangle((400, 250, 450, 770), fill=255); d.rectangle((790, 180, 840, 700), fill=255)
    d.polygon([(400, 250), (840, 180), (840, 300), (400, 370)], fill=255)
    return m


def video():      # film strip
    m = canvas(); d = ImageDraw.Draw(m)
    rr(d, (120, 300, 904, 724), 40)
    for x in range(170, 860, 92):
        rr(d, (x, 330, x + 52, 380), 10, fill=0); rr(d, (x, 644, x + 52, 694), 10, fill=0)
    for x0 in (170, 432, 694):
        rr(d, (x0, 420, x0 + 160, 604), 14, fill=0)
    return m


def game():       # gamepad: one smooth body with two grips, d-pad, four buttons and two sticks cut out
    m = canvas(); d = ImageDraw.Draw(m)
    rr(d, (220, 320, 804, 560), 120)
    d.polygon([(230, 420), (330, 450), (420, 600), (300, 760), (170, 740), (150, 600)], fill=255)
    d.polygon([(794, 420), (694, 450), (604, 600), (724, 760), (854, 740), (874, 600)], fill=255)
    ell(d, 225, 700, 80); ell(d, 799, 700, 80)
    rr(d, (300, 440, 724, 620), 90)
    m = m.filter(ImageFilter.GaussianBlur(28)).point(lambda v: 255 if v > 128 else 0)
    d = ImageDraw.Draw(m)
    rr(d, (300 - 70, 420, 300 + 70, 462), 10, fill=0); rr(d, (300 - 21, 371, 300 + 21, 511), 10, fill=0)
    for (x, y) in ((724, 380), (724, 510), (659, 445), (789, 445)):
        ell(d, x, y, 30, fill=0)
    for x in (420, 604):
        ell(d, x, 585, 64, fill=0); ell(d, x, 585, 40)
    return m


def network():    # globe
    m = canvas()
    ring(m, 512, 512, 360, 44)
    d = ImageDraw.Draw(m)
    d.rectangle((490, 152, 534, 872), fill=255); d.rectangle((152, 490, 872, 534), fill=255)
    for k in (180, 300):
        e = canvas(); ring(e, 512, 512, 360, 40)
        ImageDraw.Draw(e).rectangle((0, 0, 1024, 1024), fill=0)
        ell_m = canvas(); de = ImageDraw.Draw(ell_m)
        de.ellipse((512 - k, 152, 512 + k, 872), fill=255); de.ellipse((512 - k + 40, 192, 512 + k - 40, 832), fill=0)
        m = ImageChops.lighter(m, ell_m)
    for y in (300, 724):
        band = canvas(); db = ImageDraw.Draw(band)
        w = int(math.sqrt(max(0, 360 ** 2 - (y - 512) ** 2)))
        db.rectangle((512 - w + 20, y - 20, 512 + w - 20, y + 20), fill=255)
        m = ImageChops.lighter(m, band)
    clip = canvas(); ell(ImageDraw.Draw(clip), 512, 512, 362)
    return ImageChops.multiply(m, clip)


def psn():        # blue orb with a ring (generic, not the PlayStation logo)
    m = canvas(); ell(ImageDraw.Draw(m), 512, 512, 360)
    return m


def user():
    m = canvas(); d = ImageDraw.Draw(m)
    ell(d, 512, 360, 170)
    d.pieslice((192, 560, 832, 1200), 180, 360, fill=255)
    d.rectangle((192, 880, 832, 1024), fill=0)
    return m


def friends():
    m = canvas(); d = ImageDraw.Draw(m)
    ell(d, 380, 380, 140); d.pieslice((120, 560, 640, 1080), 180, 360, fill=255)
    ell(d, 680, 330, 120); d.pieslice((470, 500, 890, 920), 180, 360, fill=255)
    d.rectangle((100, 840, 924, 1024), fill=0)
    return m


def item_ms():    # memory card
    m = canvas(); d = ImageDraw.Draw(m)
    rr(d, (150, 330, 874, 694), 40)
    d.polygon([(150, 330), (300, 330), (150, 450)], fill=0)
    rr(d, (200, 480, 300, 560), 10, fill=0)
    return m


def item_folder():
    m = canvas(); d = ImageDraw.Draw(m)
    rr(d, (150, 260, 480, 380), 30); rr(d, (150, 320, 874, 780), 40)
    return m


def item_slideshow():
    m = canvas(); d = ImageDraw.Draw(m)
    rr(d, (260, 220, 874, 660), 30); rr(d, (300, 260, 834, 620), 14, fill=0)
    rr(d, (150, 360, 764, 800), 30); rr(d, (190, 400, 724, 760), 14, fill=0)
    d.polygon([(230, 730), (400, 540), (520, 660), (600, 580), (690, 730)], fill=255)
    ell(d, 620, 490, 40)
    return m


def item_generic():
    m = canvas(); d = ImageDraw.Draw(m)
    rr(d, (220, 220, 804, 804), 90); rr(d, (290, 290, 734, 734), 50, fill=0)
    return m


def item_system():   # a handheld console outline (generic)
    m = canvas(); d = ImageDraw.Draw(m)
    rr(d, (110, 340, 914, 700), 180); rr(d, (330, 390, 694, 650), 20, fill=0)
    ell(d, 220, 520, 45, fill=0); ell(d, 804, 520, 45, fill=0)
    return m


def item_clock():
    m = canvas(); ring(m, 512, 512, 340, 60)
    d = ImageDraw.Draw(m)
    rr(d, (487, 260, 537, 540), 25); rr(d, (487, 487, 700, 537), 25)
    return m


def item_theme():    # palette
    m = canvas(); d = ImageDraw.Draw(m)
    ell(d, 512, 512, 360, 300)
    ell(d, 640, 650, 70, fill=0)
    for (x, y) in ((330, 420), (470, 330), (630, 360), (330, 590)):
        ell(d, x, y, 50, fill=0)
    return m


def item_power():
    m = canvas(); ring(m, 512, 540, 300, 64)
    d = ImageDraw.Draw(m)
    d.rectangle((420, 150, 604, 520), fill=0)
    rr(d, (480, 170, 544, 520), 32)
    return m


def gradient(top, bottom):
    g = Image.linear_gradient('L').resize((S, S))
    r = Image.new('RGB', (S, S))
    return Image.composite(Image.new('RGB', (S, S), bottom), Image.new('RGB', (S, S), top), g)


def glass(mask, top=(255, 255, 255), bottom=(196, 196, 236), glow=0.55):
    """White glass glyph: vertical gradient, top gloss, thin bright rim, soft glow."""
    body = gradient(top, bottom).convert('RGBA')
    body.putalpha(mask)
    # gloss: brighter upper half of the glyph
    gl = Image.linear_gradient('L').resize((S, S)).point(lambda v: 120 if v < 470 else 0)
    gloss = Image.new('RGBA', (S, S), (255, 255, 255, 0)); gloss.putalpha(ImageChops.multiply(gl, mask))
    # rim: inner edge highlight
    inner = mask.filter(ImageFilter.MinFilter(17))
    rim = ImageChops.subtract(mask, inner)
    rimimg = Image.new('RGBA', (S, S), (255, 255, 255, 0)); rimimg.putalpha(rim)
    out = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    small = mask.resize((S // 4, S // 4), Image.LANCZOS).filter(ImageFilter.GaussianBlur(9)).resize((S, S), Image.BILINEAR)
    halo = Image.new('RGBA', (S, S), (235, 235, 255, 0)); halo.putalpha(small.point(lambda v: int(v * glow)))
    for layer in (halo, body, gloss, rimimg):
        out = Image.alpha_composite(out, layer)
    return out.resize((OUT, OUT), Image.LANCZOS)


PSN_LOGO = Path(__file__).resolve().parent / 'psp_psn_logo.png'   # supplied by the theme owner (RGBA)


def psn_icon():
    if PSN_LOGO.is_file():
        im = Image.open(PSN_LOGO).convert('RGBA')
        im = im.crop(im.getbbox())
        side = int(max(im.size) * 1.08)
        sq = Image.new('RGBA', (side, side), (0, 0, 0, 0))
        sq.paste(im, ((side - im.width) // 2, (side - im.height) // 2), im)
        return sq.resize((OUT, OUT), Image.LANCZOS)
    m = psn()
    orb = glass(m, (150, 170, 255), (40, 60, 190), 0.4)
    mark = canvas(); ring(mark, 512, 512, 230, 60)
    d = ImageDraw.Draw(mark); d.polygon([(512, 300), (560, 460), (720, 470), (590, 560), (640, 720), (512, 620), (384, 720), (434, 560), (304, 470), (464, 460)], fill=255)
    return Image.alpha_composite(orb, glass(mark, glow=0.0))


CATS = {'settings': settings, 'photo': photo, 'music': music, 'video': video, 'game': game,
        'network': network, 'user': user, 'friends': friends}
ITEMS = {'ms': item_ms, 'folder': item_folder, 'slideshow': item_slideshow, 'generic': item_generic,
         'system': item_system, 'clock': item_clock, 'theme': item_theme, 'power': item_power, 'setting': settings}

if __name__ == '__main__':
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for k, fn in CATS.items():
        glass(fn()).save(OUT_DIR / f'psp_cat_{k}.png')
    psn_icon().save(OUT_DIR / 'psp_cat_psn.png')
    for k, fn in ITEMS.items():
        glass(fn()).save(OUT_DIR / f'psp_item_{k}.png')
    print('PSP icons written to', OUT_DIR)
