"""Build the optimized site images from the raw store assets.

Usage (from the repo root):
    python3 tools/make_images.py /path/to/store-assets /path/to/badges

- store-assets: folder with screenshots/{lang}-0N-*.png (1080x2400 phone captures)
- badges: official Google Play badges as downloaded from
  https://play.google.com/intl/en_us/badges/ ({en,pt-br,es-419,fr,de}_badge_web_generic.png).
  The badges are copied byte-for-byte (never edited).

Outputs:
- assets/img/{lang}-{screen}.webp  status bar (top 64 px) and Android navigation
  bar (from y=2266) cropped off, resized to 540 px wide.
- assets/badges/{lang}.png         official badge, unmodified copy.
- assets/og-{lang}.png             1200x630 Open Graph image.
- assets/icon-192.png              header/apple-touch icon.
"""
import os
import shutil
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANGS = ["en", "pt", "es", "fr", "de"]
SCREENS = ["01-result", "02-pieces", "03-shopping-list", "04-stock", "05-settings-units"]
BADGE_SRC = {"en": "en", "pt": "pt-br", "es": "es-419", "fr": "fr", "de": "de"}
CROP = (0, 64, 1080, 2266)

BG = "#F3F0E8"
INK = "#1A211E"
MUTED = "#3E4A44"
ACCENT = "#7C3A16"
GREEN = "#2F6F4E"
KERF = "#E0823D"
PIECES = ["#C4A574", "#4C6E8A", "#8A5A44", "#C4A574", "#6B705C", "#4C6E8A"]

WINFONTS = "/mnt/c/Windows/Fonts"
TAGLINE = {
    "en": ("Cut bars, tubes and profiles", "with less waste."),
    "pt": ("Corte barras, tubos e perfis", "com menos desperdício."),
    "es": ("Corta barras, tubos y perfiles", "con menos desperdicio."),
    "fr": ("Coupez barres, tubes et profilés", "avec moins de chutes."),
    "de": ("Stangen, Rohre und Profile", "mit weniger Verschnitt."),
}
SUB = {
    "en": "Linear cut optimizer · Android · offline, no account",
    "pt": "Otimizador de corte linear · Android · offline, sem conta",
    "es": "Optimizador de corte lineal · Android · sin conexión, sin cuenta",
    "fr": "Optimiseur de coupe linéaire · Android · hors ligne, sans compte",
    "de": "Zuschnittoptimierung · Android · offline, ohne Konto",
}


def font(name, size):
    for path in (os.path.join(WINFONTS, name), "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def rounded(im, radius):
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, im.size[0] - 1, im.size[1] - 1), radius, fill=255)
    return mask


def screenshots(store):
    out = os.path.join(ROOT, "assets", "img")
    os.makedirs(out, exist_ok=True)
    for lang in LANGS:
        for s in SCREENS:
            src = os.path.join(store, "screenshots", f"{lang}-{s}.png")
            im = Image.open(src).convert("RGB").crop(CROP)
            im = im.resize((540, round(540 * im.size[1] / im.size[0])), Image.Resampling.LANCZOS)
            dst = os.path.join(out, f"{lang}-{s.split('-', 1)[1]}.webp")
            im.save(dst, "WEBP", quality=78, method=6)
            print(dst, os.path.getsize(dst))


def badges(badge_dir):
    out = os.path.join(ROOT, "assets", "badges")
    os.makedirs(out, exist_ok=True)
    for lang, code in BADGE_SRC.items():
        dst = os.path.join(out, f"{lang}.png")
        shutil.copyfile(os.path.join(badge_dir, f"badge-{code}.png"), dst)
        print(dst, os.path.getsize(dst))


def icon():
    im = Image.open(os.path.join(ROOT, "icon.png")).convert("RGBA").resize((192, 192), Image.Resampling.LANCZOS)
    dst = os.path.join(ROOT, "assets", "icon-192.png")
    im.save(dst, optimize=True)
    print(dst, os.path.getsize(dst))


def og(store):
    ic = Image.open(os.path.join(ROOT, "icon.png")).convert("RGBA").resize((112, 112), Image.Resampling.LANCZOS)
    for lang in LANGS:
        W, H = 1200, 630
        im = Image.new("RGB", (W, H), BG)
        d = ImageDraw.Draw(im)
        # phone capture, right side, bleeding off the bottom edge
        shot = Image.open(os.path.join(store, "screenshots", f"{lang}-01-result.png")).convert("RGB").crop(CROP)
        shot = shot.resize((380, round(380 * shot.size[1] / shot.size[0])), Image.Resampling.LANCZOS).crop((0, 0, 380, 600))
        frame = Image.new("RGB", (392, 612), "#D9D3C7")
        fm = rounded(frame, 34)
        im.paste(frame, (764, 52), fm)
        im.paste(shot, (770, 58), rounded(shot, 28))
        # brand block
        im.paste(ic, (64, 64), ic)
        d.text((196, 78), "BarYield", font=font("georgiab.ttf", 72), fill=INK)
        l1, l2 = TAGLINE[lang]
        f = font("georgiab.ttf", 50)
        size = 50
        while d.textlength(l1, font=f) > 640 and size > 36:
            size -= 2
            f = font("georgiab.ttf", size)
        d.text((64, 232), l1, font=f, fill=ACCENT)
        d.text((64, 232 + size + 14), l2, font=f, fill=ACCENT)
        fs = 26
        sf = font("segoeui.ttf", fs)
        while d.textlength(SUB[lang], font=sf) > 660 and fs > 18:
            fs -= 1
            sf = font("segoeui.ttf", fs)
        d.text((64, 384), SUB[lang], font=sf, fill=MUTED)
        # the brand bar: pieces, orange saw cuts, green offcut
        x, y, h = 64, 488, 54
        widths = [124, 124, 100, 100, 70, 56]
        for i, w in enumerate(widths):
            d.rectangle((x, y, x + w, y + h), fill=PIECES[i % len(PIECES)])
            x += w
            d.rectangle((x, y - 6, x + 5, y + h + 6), fill=KERF)
            x += 5
        d.rectangle((x, y, 720, y + h), fill=GREEN)
        dst = os.path.join(ROOT, "assets", f"og-{lang}.png")
        im.save(dst, optimize=True)
        print(dst, os.path.getsize(dst))


if __name__ == "__main__":
    store, badge_dir = sys.argv[1], sys.argv[2]
    screenshots(store)
    badges(badge_dir)
    icon()
    og(store)
