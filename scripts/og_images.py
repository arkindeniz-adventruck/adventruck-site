"""Hesaplayıcı, test ve oyun sayfaları için 1200x630 bağlantı önizleme (og:image) görselleri üretir.

Kullanım: python3 scripts/og_images.py  →  assets/img/og-*.jpg
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
IMG = ROOT / "assets" / "img"
SERIF = "/usr/share/fonts/truetype/google-fonts/Lora-Variable.ttf"
SANS = "/usr/share/fonts/truetype/google-fonts/ofl/dmsans/DMSans[opsz,wght].ttf"
FOREST, CREAM, GOLD, RUST = (23, 35, 28), (248, 244, 236), (233, 176, 124), (210, 125, 79)

CARDS = [
    ("og-yakit.jpg", "ketenlik-konvoy.jpg", "Yakıt Maliyeti Hesaplayıcı", "Kampa kaça gideriz? Güncel fiyatla kamp fişin hazır."),
    ("og-enerji.jpg", "borka-buzdolabi.jpg", "Powerstation Kaç Saat Dayanır?", "Buzdolabından drone'a kamp enerjisi hesabı."),
    ("og-hava.jpg", "hikaye-turnalik-batis.jpg", "Bu Hafta Sonu Kamp Olur mu?", "Yerini seç, 10 üzerinden kamp puanını gör."),
    ("og-test.jpg", "ekip-ates.jpg", "Sen Nasıl Bir Kampçısın?", "Dokuz soruda kamp ekibindeki rolünü öğren."),
    ("og-oyun.jpg", None, "Bulduğundan Temiz Bırak", "Doğada temizlik oyunu. Sen kaç çöp toplarsın?"),
    ("og-lastik.jpg", "lastik-camur.jpg", "Lastik ve Jant Hesaplayıcı", "Büyük lastiğe geçmeden önce farkı hesapla."),
    ("og-agirlik.jpg", "kamp-araci-tasarla.jpg", "Kamp Aracı Ağırlık Hesaplayıcı", "Ekipmanlar aracına kaç kilo ekliyor?"),
    ("og-hesaplayicilar.jpg", "hero.jpg", "Kamp Hesaplayıcıları", "Yakıt, enerji, hava, ağırlık, lastik. Bir de test ve oyun."),
]


def font(path, size, weight):
    f = ImageFont.truetype(path, size)
    try:
        f.set_variation_by_axes([weight] if "Lora" in path else [14, weight])
    except Exception:  # noqa: BLE001
        pass
    return f


def wrap(d, text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) > maxw and cur:
            lines.append(cur)
            cur = w
        else:
            cur = t
    lines.append(cur)
    return lines


def cover(src, w, h):
    im = Image.open(src).convert("RGB")
    r = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS)
    l, t = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((l, t, l + w, t + h))


def make(out, photo, title, sub, game_shot=None):
    W, H, PW = 1200, 630, 520
    im = Image.new("RGB", (W, H), FOREST)
    src = game_shot if photo is None else IMG / photo
    ph = cover(src, W - PW, H)
    im.paste(ph, (PW, 0))
    d = ImageDraw.Draw(im)
    x = 56
    d.text((x, 64), "ADVENTRUCK", font=font(SANS, 26, 700), fill=GOLD)
    maxw = PW - x - 36
    for size in (62, 56, 50, 44):
        tf = font(SERIF, size, 700)
        lines = wrap(d, title, tf, maxw)
        if len(lines) <= 3 and all(d.textlength(l, font=tf) <= maxw for l in lines):
            break
    y = 130
    for ln in lines:
        d.text((x, y), ln, font=tf, fill=CREAM)
        y += int(tf.size * 1.18)
    y += 18
    sf = font(SANS, 30, 400)
    for ln in wrap(d, sub, sf, maxw):
        d.text((x, y), ln, font=sf, fill=(220, 215, 200))
        y += 40
    d.rectangle((x, H - 92, x + 64, H - 86), fill=RUST)
    d.text((x, H - 72), "adventruck.com", font=font(SANS, 28, 700), fill=GOLD)
    im.save(IMG / out, quality=86, optimize=True, progressive=True)
    print("yazıldı:", out)


if __name__ == "__main__":
    shot = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    for out, photo, title, sub in CARDS:
        if photo is None and (shot is None or not shot.exists()):
            print("oyun görüntüsü verilmedi, atlandı:", out)
            continue
        make(out, photo, title, sub, shot)
