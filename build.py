#!/usr/bin/env python3
"""Adventruck statik site üreticisi.

Kullanım: python3 build.py  ->  ./site klasörüne tüm siteyi yazar.
Yeni yazı eklemek: icerik/ klasörüne .md dosyası + POSTS listesine bir kayıt.
"""
import html
import json
import re
import shutil
from datetime import date
from pathlib import Path

import markdown

ROOT = Path(__file__).parent
OUT = ROOT / "docs"
import hashlib
CSS_V = hashlib.md5((ROOT / "assets" / "style.css").read_bytes()).hexdigest()[:8]
SITE_URL = "https://adventruck.com"
SITE_NAME = "Adventruck"
FORM_EMAIL = "adventruck@gmail.com"
# Önizleme (github.io/adventruck-site) için "/adventruck-site"; adventruck.com yayınında "" olmalı.
BASE = ""
CUSTOM_DOMAIN = True
YOUTUBE = "https://www.youtube.com/@adventruck"
INSTAGRAM = "https://www.instagram.com/adventruck/"

CATEGORIES = {
    "rehberler": {
        "title": "Rehberler",
        "intro": "Arazide araç kullanımından kış kampına, lastik basıncından kamp malzeme listesine: yola çıkmadan önce bilmeniz gerekenleri kendi deneyimlerimizle anlattığımız rehberler.",
    },
    "ekipman-deneyimleri": {
        "title": "Ekipman Deneyimleri",
        "intro": "Kullandığımız ürünlerin kamp hayatındaki karşılığı. Kurulumdan günlük kullanıma, işimizi kolaylaştıran detaylardan eksik bulduğumuz noktalara kadar deneyimlerimiz.",
    },
    "arac-ve-karavan": {
        "title": "Araç ve Karavan",
        "intro": "Kendi araçlarımızdan kamp yaptığımız karavanlara, merak edip yakından incelediğimiz modellere… Neyi neden seçtiğimizi, kullanımda neler fark ettiğimizi ve zamanla değişen ihtiyaçlarımızı burada paylaşıyoruz.",
    },
}

# Yazılar: en yeni en üstte. "tarih" sıralama ve sitemap için kullanılır.
POSTS = [
    {
        "slug": "nerede-kamp-yapilir-nerede-yasak",
        "file": "15-nerede-kamp-yapilir.md",
        "title": "Nerede Kamp Yapılır, Nerede Yasak?",
        "card_title": "Nerede Kamp Yapılır, Nerede Yasak?",
        "seo_title": "Nerede Kamp Yapılır? Orman Yasakları, Serbest Kamp ve Karavan Kuralları (2026 Rehberi)",
        "meta": "Türkiye'de nerede kamp yapmak serbest, nerede yasak? Orman yasakları, cezalar, milli parklarda kamp ve karavanla konaklama kuralları; kampa çıkmadan önce kontrol listesi.",
        "summary": "Orman yasakları, cezalar, milli parklarda kamp ve karavanla konaklama kuralları; kampa çıkmadan önce kontrol listesi.",
        "cats": ["rehberler"],
        "image": "ates-kazani.jpg",
        "date": "2026-12-09",
    },
    {
        "slug": "kampciya-hediye-rehberi",
        "file": "13-kampciya-hediye-rehberi.md",
        "title": "Kampçıya Yılbaşı Hediyesi: Ne Alınır?",
        "card_title": "Kampçıya Yılbaşı Hediyesi: Ne Alınır?",
        "seo_title": "Kampçıya Hediye: Yılbaşı İçin Kamp ve Off-Road Hediye Fikirleri (2026)",
        "meta": "Kamp ve araçla doğa tutkunlarına yılbaşı hediyesi mi arıyorsunuz? Küçük, orta ve büyük bütçe için kendi kullandığımız ekipmanlardan derlediğimiz kamp hediye rehberi.",
        "summary": "Küçük, orta ve büyük bütçe için kendi kullandığımız ekipmanlardan derlediğimiz kamp ve off-road hediye fikirleri.",
        "cats": ["rehberler", "ekipman-deneyimleri"],
        "image": "hediye-rehberi.jpg",
        "date": "2026-12-09",
    },
    {
        "slug": "kis-kampi-malzemeleri",
        "file": "09-kis-kampi-malzemeleri.md",
        "title": 'Kış Kampı: Hangi Ekipmanlar Gerekir, Nelere Dikkat Edilmeli?',
        "card_title": 'Kış Kampı: Hangi Ekipmanlar Gerekir, Nelere Dikkat Edilmeli?',
        "seo_title": 'Kış Kampı Malzemeleri ve Güvenlik Rehberi: Karda Araçla Kamp',
        "meta": 'Kış kampında hangi uyku tulumu, mat ve ısıtma seçenekleri kullanılır? Karbonmonoksit, yoğuşma ve araç hazırlığı dahil kış kampı rehberi.',
        "summary": 'Uyku tulumu ve mattan karbonmonoksit güvenliğine, yoğuşmadan araç hazırlığına kadar kış kampında bilmeniz gerekenler.',
        "cats": ["rehberler"],
        "image": "karli-kamp.jpg",
        "date": "2026-12-09",
    },
    {
        "slug": "arazide-lastik-basinci",
        "file": "07-arazide-lastik-basinci.md",
        "title": 'Arazide Lastik Havası: Ne Kadar İndirilir, Nasıl Geri Basılır?',
        "card_title": 'Arazide Lastik Havası: Ne Kadar İndirilir, Nasıl Geri Basılır?',
        "seo_title": 'Arazide Lastik Basıncı Kaç Olmalı? Off-Road Lastik Havası Rehberi',
        "meta": 'Toprak yol, çamur, kum ve kar için lastik havası kaç bar/psi olmalı? Arazide lastik indirmenin faydaları, sınırları ve dikkat edilmesi gerekenler.',
        "summary": 'Toprak yol, çamur, kum ve kar için lastik basıncı tablosu; indirme yöntemi, sınırlar ve asfalta dönmeden önce yapılması gerekenler.',
        "cats": ["rehberler"],
        "image": "lastik-camur.jpg",
        "date": "2026-12-09",
    },
    {
        "slug": "arazide-arac-kullanimi",
        "file": "06-arazide-arac-kullanimi.md",
        "title": 'Arazide Araç Kullanımı: Yeni Başlayanlar İçin 10 Temel Kural',
        "card_title": 'Arazide Araç Kullanımı: Yeni Başlayanlar İçin 10 Temel Kural',
        "seo_title": 'Off-Road Nasıl Yapılır? Arazide Araç Kullanımı İçin 10 Temel Kural',
        "meta": '4x4 aracınızla ilk kez araziye mi çıkıyorsunuz? Yavaş sürüşten 4L kullanımına, eğimden suya kadar yeni başlayanlar için 10 temel kural.',
        "summary": '4L kullanımından eğim ve su geçişine, kurtarma setinden doğaya saygıya: 4x4 ile ilk kez araziye çıkacaklar için 10 temel kural.',
        "cats": ["rehberler"],
        "image": "konvoy-yayla.jpg",
        "date": "2026-12-09",
    },
    {
        "slug": "arac-ustu-cadir-mi-yer-cadiri-mi",
        "file": "10-arac-ustu-cadir-mi-yer-cadiri-mi.md",
        "title": 'Araç Üstü Çadır mı, Yer Çadırı mı?',
        "card_title": 'Araç Üstü Çadır mı, Yer Çadırı mı?',
        "seo_title": 'Araç Üstü Çadır mı Yer Çadırı mı? Avantajlar, Dezavantajlar ve Deneyimimiz',
        "meta": 'Araç üstü çadır almadan önce bilmeniz gerekenler: kurulum süresi, konfor, ağırlık, otopark yüksekliği ve maliyet. Yer çadırıyla karşılaştırma.',
        "summary": 'Kurulum, konfor, ağırlık, otopark yüksekliği ve maliyet açısından karşılaştırma; ARB Esperance V2 ile kendi deneyimimiz.',
        "cats": ["rehberler"],
        "image": "sisli-kamp.jpg",
        "date": "2026-12-09",
    },
    {
        "slug": "aracla-kamp-malzeme-listesi",
        "file": "08-aracla-kamp-malzeme-listesi.md",
        "title": 'Araçla Kamp Malzeme Listesi',
        "card_title": 'Araçla Kamp Malzeme Listesi',
        "seo_title": 'Araçla Kamp Malzeme Listesi: Yola Çıkmadan Önce Kontrol Edin',
        "meta": 'Araçla kampa çıkarken neleri almalı? Barınma, mutfak, enerji, su, kurtarma ve güvenlik başlıklarında araçla kamp malzeme listesi.',
        "summary": 'Barınma, mutfak, enerji, su, kurtarma ve güvenlik başlıklarında araçla kamp malzeme listesi ve paketleme ipuçları.',
        "cats": ["rehberler"],
        "image": "arb-touring-kamp.jpg",
        "date": "2026-12-09",
    },
    {
        "slug": "toyota-land-cruiser-79-bimobil",
        "file": "14-land-cruiser-79-bimobil.md",
        "title": "Toyota Land Cruiser 79 ve Bimobil: Türkiye'de Bir İlk",
        "card_title": "Toyota Land Cruiser 79 ve Bimobil: Türkiye'de Bir İlk",
        "seo_title": "Toyota Land Cruiser 79 Bimobil Karavan İncelemesi: Land Cruiser Tarihi ve Türkiye'deki Tek Örnek",
        "meta": "Türkiye'de pek görülmeyen Toyota Land Cruiser 79'u Bimobil karavan kabiniyle inceledik: 1951'den bugüne Land Cruiser tarihi, 2.8 dizel otomatik 79'un özellikleri ve aracın Avrupa'ya ve Türkiye'ye nasıl geldiği.",
        "summary": "Özel ithalatla gelen, Euro 6 uyumlu 2.8 dizel otomatik Land Cruiser 79 ve üzerindeki Alman Bimobil kabini; 1951'den bugüne Land Cruiser'ın hikâyesiyle birlikte.",
        "cats": ["arac-ve-karavan"],
        "image": "lc79-kapak.jpg",
        "date": "2026-12-09",
    },
    {
        "slug": "mitsubishi-pajero-expedisyon-kamp-araci",
        "file": "12-mitsubishi-pajero-onur.md",
        "title": "Onur'un Mitsubishi Pajero'su: Dakar Efsanesinden Expedisyon Kamp Aracına",
        "card_title": "Onur'un Mitsubishi Pajero'su: Dakar Efsanesinden Kamp Aracına",
        "seo_title": "Mitsubishi Pajero 3.2 Expedisyon Kamp Aracı İncelemesi: Dakar'ın 12 Zaferi ve Donanımlar",
        "meta": "Dakar'ı 12 kez kazanan Mitsubishi Pajero'yu expedisyon kamp aracına dönüştüren Onur'un aracını inceledik: ARB çadır, Old Man Emu, vinç, Dometic ve özel saklama çözümleri.",
        "summary": "Dakar'ı 12 kez kazanmış bir efsane olan Pajero'yu, Onur'un ARB çadır, Old Man Emu yükseltme ve özel saklama çözümleriyle hazırladığı expedisyon kamp aracı üzerinden anlattık.",
        "cats": ["arac-ve-karavan"],
        "image": "pajero-onur.jpg",
        "date": "2026-12-09",
    },
    {
        "slug": "volkswagen-grand-california-deneyimi",
        "file": "11-volkswagen-grand-california.md",
        "title": "Ekibimizin Locası: Volkswagen Grand California",
        "card_title": "Ekibimizin Locası: Volkswagen Grand California",
        "seo_title": "Volkswagen Grand California 600 4MOTION: Bir Kampçının Gözünden Deneyimimiz",
        "meta": "VW Grand California 600 4MOTION'ı kampçı gözüyle anlattık: yüksek kabin, hazır bekleyen ikinci yatak, 4x4, teknik özellikler ve tek eleştirimiz.",
        "summary": "Yüksek kabinin sağladığı ferahlık, sürgüyle açılan ikinci yatak, 4MOTION dört çeker ve teknik özellikleriyle Grand California 600'ü bir kampçının gözünden anlattık.",
        "cats": ["arac-ve-karavan"],
        "image": "grand-california-yan.jpg",
        "card_image": "grand-california-arka.jpg",
        "date": "2026-12-09",
    },
    {
        "slug": "arb-donanimli-hilux-kamp",
        "file": "05-arb-donanimli-hilux-kamp.md",
        "title": "ARB Donanımlı Hilux ile Tam Donanımlı Bir Kamp",
        "card_title": "ARB Donanımlı Hilux ile Tam Donanımlı Bir Kamp",
        "summary": "Tarotomotiv'in baştan sona ARB ekipmanlarıyla donattığı Hilux ile İznik'te kamp: Esperance V2 araç üstü çadır, kasada mutfak sistemi, Old Man Emu MT64 süspansiyon ve daha fazlası.",
        "cats": ["ekipman-deneyimleri"],
        "image": "arb-demo-hilux.jpg",
        "date": "2026-12-08",
    },
    {
        "slug": "evo-corse-dakar-super-zero",
        "file": "03-evo-corse-dakar-super-zero.md",
        "title": "Evo Corse Dakar Super Zero: Hilux'a İtalyan Dokunuşu",
        "card_title": "EVO Corse Dakar Super Zero: Hilux'ta Neden Bu Jantı Seçtik?",
        "summary": "Hilux'ımızda Dakar Super Zero tercihimizin nedenleri, jant başına 2.000 kg taşıma kapasitesi ve spacer kullanmadan geçtiğimiz yeni kurulum.",
        "cats": ["ekipman-deneyimleri"],
        "image": "evo-corse.jpg",
        "date": "2026-11-15",
    },
    {
        "slug": "arb-base-rack-hilux",
        "file": "02-arb-base-rack.md",
        "title": "ARB BASE Rack: Hilux'un Tavanına Alüminyum Platform Montajı",
        "card_title": "ARB BASE Rack: Hilux'un Tavanına Alüminyum Platform Montajı Yaptık",
        "summary": "ARB BASE Rack'in Hilux üzerindeki kurulumu, kamp ekipmanlarına sağladığı alan ve kullanım deneyimimiz.",
        "cats": ["ekipman-deneyimleri"],
        "image": "arb-base-rack.jpg",
        "date": "2026-11-05",
    },
    {
        "slug": "ironman-270-xl-tente",
        "file": "01-ironman-270-xl-tente.md",
        "title": "Ironman 270 XL Tente: Çok Büyük Bir Gölge Alanımız Var",
        "card_title": "Ironman 270 XL Tente: Kampta Kullanım Deneyimimiz",
        "summary": "Standart modelden XL'a geçişimiz, yan duvarlarla değişen kamp alanımız ve 270 derece tentenin pikap kullanıcısına sağladığı avantaj.",
        "cats": ["ekipman-deneyimleri"],
        "image": "ironman-270-xl.jpg",
        "date": "2026-10-28",
    },
    {
        "slug": "adventruck-hilux",
        "file": "04-adventruck-hilux.md",
        "title": "Adventruck Hilux: Yıllar İçinde Şekillenen Bir Kamp Aracı",
        "card_title": "Adventruck Hilux: Yıllar İçinde Şekillenen Bir Kamp Aracı",
        "summary": "Kasa kabini, süspansiyon, lastik ve jantlar, enerji ve su sistemi: Hilux'ımızı kamp aracına dönüştüren ekipmanlar.",
        "cats": ["arac-ve-karavan"],
        "image": "hilux.jpg",
        "date": "2026-10-20",
    },
]


def esc(s):
    return html.escape(s, quote=True)


def read_body(fname):
    text = (ROOT / "icerik" / fname).read_text(encoding="utf-8")
    if text.startswith("---"):
        text = text.split("---", 2)[2]
    # Buton satırları: [Metin ↗](url) dışındaki [Metin] kalıntılarını at
    text = re.sub(r"^\[[^\]]+\]\s*$", "", text, flags=re.M)
    return markdown.markdown(text.strip(), extensions=["extra", "sane_lists"])


def img(name, alt, cls="", eager=False, sizes=None):
    src = f"/img/{name}"
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    c = f' class="{cls}"' if cls else ""
    return f'<img src="{src}" alt="{esc(alt)}"{c} {load} decoding="async">'


ICON_EXT = '<svg aria-hidden="true" width="12" height="12" viewBox="0 0 12 12"><path d="M3 9 9 3M4 3h5v5" fill="none" stroke="currentColor" stroke-width="1.4"/></svg>'

NAV = [
    ("/", "Ana Sayfa"),
    ("/hakkimizda/", "Adventruck Kimdir?"),
    ("/kategori/ekipman-deneyimleri/", "Ekipman Deneyimleri"),
    ("/kategori/arac-ve-karavan/", "Araç ve Karavan"),
    ("/kategori/rehberler/", "Rehberler"),
    ("/iletisim/", "İletişim"),
]


def page(path, title, description, body, og_image="hero.jpg", jsonld=None, active=None):
    full_title = title if title.endswith(SITE_NAME) else f"{title} | {SITE_NAME}"
    nav = "".join(
        f'<li><a href="{h}"{" aria-current=\"page\"" if h == active else ""}>{esc(t)}</a></li>' for h, t in NAV
    )
    ld = f'<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False)}</script>' if jsonld else ""
    year = date.today().year
    doc = f"""<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(full_title)}</title>
<meta name="description" content="{esc(description)}">
<link rel="canonical" href="{SITE_URL}{path}">
<meta property="og:type" content="{'article' if path.startswith('/yazi/') else 'website'}">
<meta property="og:site_name" content="{SITE_NAME}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{SITE_URL}{path}">
<meta property="og:image" content="{SITE_URL}/img/{og_image}">
<meta property="og:locale" content="tr_TR">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/img/favicon.png">
<link rel="preconnect" href="https://fonts.bunny.net">
<link rel="stylesheet" href="https://fonts.bunny.net/css?family=fraunces:600,700|work-sans:400,500,600&display=swap">
<link rel="stylesheet" href="/style.css?v={CSS_V}">
{ld}
</head>
<body>
<a class="skip" href="#icerik">İçeriğe geç</a>
<header class="site-header">
  <div class="wrap header-row">
    <a class="logo" href="/" aria-label="Adventruck ana sayfa"><img src="/img/logo.png" alt="Adventruck" width="120" height="78"></a>
    <button class="menu-btn" aria-expanded="false" aria-controls="menu">Menü</button>
    <nav id="menu" aria-label="Ana menü"><ul>{nav}</ul></nav>
  </div>
  <div class="wrap social-row">
    <span>Yolda bizi takip edin:</span>
    <a class="chip" href="{YOUTUBE}" target="_blank" rel="noopener">YouTube {ICON_EXT}</a>
    <a class="chip" href="{INSTAGRAM}" target="_blank" rel="noopener">Instagram {ICON_EXT}</a>
  </div>
</header>
<main id="icerik">
{body}
</main>
<footer class="site-footer">
  <div class="wrap footer-grid">
    <div>
      <p class="brand">ADVENTRUCK</p>
      <p>Yola çıkmadan araştır, doğada iz bırakma.</p>
    </div>
    <div>
      <p class="f-head">Keşfet</p>
      <ul>
        <li><a href="/hakkimizda/">Adventruck Kimdir?</a></li>
        <li><a href="/kategori/ekipman-deneyimleri/">Ekipman Deneyimleri</a></li>
        <li><a href="/kategori/arac-ve-karavan/">Araç ve Karavan</a></li>
        <li><a href="/kategori/rehberler/">Rehberler</a></li>
        <li><a href="/iletisim/">İletişim</a></li>
      </ul>
    </div>
    <div>
      <p class="f-head">Takip et</p>
      <ul>
        <li><a href="{YOUTUBE}" target="_blank" rel="noopener">YouTube</a></li>
        <li><a href="{INSTAGRAM}" target="_blank" rel="noopener">Instagram</a></li>
        <li><a href="mailto:{FORM_EMAIL}">{FORM_EMAIL}</a></li>
      </ul>
    </div>
  </div>
  <div class="wrap footer-bottom">
    <span>© {year} Adventruck. Tüm hakları saklıdır.</span>
    <a href="/gizlilik/">Gizlilik ve KVKK Aydınlatma Metni</a>
  </div>
</footer>
<script>
document.querySelector('.menu-btn').addEventListener('click',function(){{var o=document.body.classList.toggle('menu-open');this.setAttribute('aria-expanded',o);}});
</script>
</body>
</html>
"""
    target = OUT / path.lstrip("/") / "index.html" if path.endswith("/") else OUT / path.lstrip("/")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(doc, encoding="utf-8")


def card(p):
    cats = " / ".join(CATEGORIES[c]["title"] for c in p["cats"])
    return f"""<article class="card">
  <a href="/yazi/{p['slug']}/" class="card-link">
    <div class="card-img">{img(p.get('card_image', p['image']), p['card_title'])}</div>
    <div class="card-body">
      <p class="eyebrow">{esc(cats)}</p>
      <h3>{esc(p['card_title'])}</h3>
      <p>{esc(p['summary'])}</p>
      <span class="more">Yazıyı oku →</span>
    </div>
  </a>
</article>"""


def build():
    if OUT.exists():
        for child in OUT.iterdir():
            if child.name in ("img",):
                continue
            shutil.rmtree(child) if child.is_dir() else child.unlink()
    OUT.mkdir(exist_ok=True)
    shutil.copy(ROOT / "assets" / "style.css", OUT / "style.css")
    if (ROOT / "assets" / "img").exists():
        shutil.copytree(ROOT / "assets" / "img", OUT / "img", dirs_exist_ok=True)

    posts = sorted(POSTS, key=lambda p: p["date"], reverse=True)

    # Ana sayfa
    latest = "".join(card(p) for p in [q for q in posts if "rehberler" not in q["cats"]][:3])
    home = f"""
<section class="hero">
  {img('hero.jpg', 'Orman içinde kamp düzeni kurulmuş Hilux ve kamp yatağı', 'hero-img', eager=True)}
  <div class="wrap hero-text">
    <p class="eyebrow light">Kamp / Doğa / Expedisyon</p>
    <h1>Rotamız Doğa</h1>
    <p class="lead">Kamplardan yol hikâyelerine, araç hazırlığından ekipman deneyimlerine: Adventruck ile keşfe katıl.</p>
    <div class="btns">
      <a class="btn" href="#son-yazilar">İçerikleri keşfet →</a>
      <a class="btn ghost" href="{YOUTUBE}" target="_blank" rel="noopener">YouTube'da izle {ICON_EXT}</a>
    </div>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <p class="eyebrow">Nereden başlamalı?</p>
    <h2>Merak ettiğin yerden başla.</h2>
    <div class="grid three">
      <a class="tile" href="/kategori/ekipman-deneyimleri/">{img('kategori-ekipman.jpg', 'Kamp alanında kurulu tente ve araçlar')}<span><strong>Ekipman Deneyimleri</strong><em>Kullandığımız ürünler ve gerçek kullanım notlarımız →</em></span></a>
      <a class="tile" href="/kategori/arac-ve-karavan/">{img('kategori-arac.jpg', 'Kamp alanında karavan ve Adventruck soğutucusu')}<span><strong>Araç ve Karavan</strong><em>Hilux'ımız ve incelediğimiz karavanlar →</em></span></a>
      <a class="tile" href="/kategori/rehberler/">{img('karli-kamp.jpg', 'Karlı ormanda kamp')}<span><strong>Rehberler</strong><em>Arazi sürüşü, lastik basıncı, kış kampı ve daha fazlası →</em></span></a>
    </div>
  </div>
</section>

<section class="section alt" id="son-yazilar">
  <div class="wrap">
    <h2>Son Yazılar</h2>
    <div class="grid three">{latest}</div>
  </div>
</section>

<section class="section">
  <div class="wrap split">
    <div>
      <p class="eyebrow">Birlikte yolda</p>
      <h2>Adventruck Ekibi</h2>
      <p>Birlikte kamp yapma, keşfetme ve öğrendiklerimizi paylaşma fikrinin arkasındaki insanlara ayrılan alan.</p>
      <a class="btn" href="/hakkimizda/">Adventruck Kimdir? →</a>
    </div>
    {img('ekip-kamp.jpg', 'Adventruck ekibi kamp sandalyelerinde sohbet ederken')}
  </div>
</section>

<section class="cta">
  <div class="wrap cta-row">
    <div>
      <h2>Yol hikâyeleri devam ediyor.</h2>
      <p>Kamp videolarımızı YouTube'da izle, yoldan ve kamptan günlük paylaşımlarımızı Instagram'da takip et.</p>
    </div>
    <div class="btns">
      <a class="btn" href="{YOUTUBE}" target="_blank" rel="noopener">YouTube {ICON_EXT}</a>
      <a class="btn" href="{INSTAGRAM}" target="_blank" rel="noopener">Instagram {ICON_EXT}</a>
      <a class="btn ghost" href="/iletisim/">İletişime geç →</a>
    </div>
  </div>
</section>
"""
    page("/", "Kamp, Araç Hazırlığı ve Ekipman Deneyimleri",
         "Adventruck: kamp ve yol hikâyeleri, Hilux araç hazırlığı ve gerçek kullanımla test edilmiş kamp ekipmanı deneyimleri.",
         home, jsonld={"@context": "https://schema.org", "@type": "WebSite", "name": SITE_NAME, "url": SITE_URL},
         active="/")

    # Kategori sayfaları
    for slug, c in CATEGORIES.items():
        items = [p for p in posts if slug in p["cats"]]
        body = f"""
<section class="page-head"><div class="wrap">
  <p class="eyebrow light">Adventruck / İçerikler</p>
  <h1>{esc(c['title'])}</h1>
  <p class="lead">{esc(c['intro'])}</p>
</div></section>
<section class="section"><div class="wrap"><div class="grid three">{''.join(card(p) for p in items)}</div></div></section>
"""
        page(f"/kategori/{slug}/", c["title"], c["intro"][:155], body, active=f"/kategori/{slug}/")

    # Yazılar
    for p in posts:
        cats = " / ".join(f'<a href="/kategori/{c}/">{esc(CATEGORIES[c]["title"])}</a>' for c in p["cats"])
        related = [q for q in posts if q is not p and set(q["cats"]) & set(p["cats"])][:3]
        rel_html = "".join(card(q) for q in related)
        body = f"""
<article class="post">
  <header class="wrap narrow post-head">
    <a class="back" href="/kategori/{p['cats'][0]}/">← {esc(CATEGORIES[p['cats'][0]]['title'])}</a>
    <p class="eyebrow">{cats}</p>
    <h1>{esc(p['title'])}</h1>
    <p class="lead">{esc(p['summary'])}</p>
  </header>
  <figure class="wrap post-cover">{img(p['image'], p['title'], eager=True)}</figure>
  <div class="wrap narrow prose">{read_body(p['file'])}</div>
</article>
<section class="section alt"><div class="wrap">
  <h2>İlgili yazılar</h2>
  <div class="grid three">{rel_html}</div>
</div></section>
"""
        ld = {"@context": "https://schema.org", "@type": "BlogPosting", "headline": p["title"],
              "description": p["summary"], "datePublished": p["date"], "image": f"{SITE_URL}/img/{p['image']}",
              "author": {"@type": "Organization", "name": SITE_NAME}, "mainEntityOfPage": f"{SITE_URL}/yazi/{p['slug']}/"}
        page(f"/yazi/{p['slug']}/", p.get("seo_title", p["title"]), p.get("meta", p["summary"]), body, og_image=p["image"], jsonld=ld)

    # Hakkımızda
    page("/hakkimizda/", "Adventruck Kimdir?",
         "Adventruck, şehir hayatına kısa bir mola verip doğada vakit geçirmeyi sevenlerin yol hikâyesi. Ekibimizi ve bu sitede neler bulacağınızı tanıyın.",
         (ROOT / "assets" / "hakkimizda.html").read_text(encoding="utf-8"), active="/hakkimizda/")

    # İletişim
    contact = (ROOT / "assets" / "iletisim.html").read_text(encoding="utf-8").replace("{FORM_EMAIL}", FORM_EMAIL).replace("{SITE_URL}", SITE_URL)
    page("/iletisim/", "İletişim", "Kamp ve içerikler hakkında genel sorularınız veya marka proje talepleriniz için Adventruck'a yazın.", contact, active="/iletisim/")
    page("/iletisim/tesekkurler/", "Mesajınız alındı", "Mesajınız Adventruck'a ulaştı.",
         '<section class="section"><div class="wrap narrow"><h1>Teşekkürler!</h1><p class="lead">Mesajınız bize ulaştı. En kısa sürede dönüş yapacağız.</p><a class="btn" href="/">Ana sayfaya dön →</a></div></section>')

    # Gizlilik
    page("/gizlilik/", "Gizlilik ve KVKK Aydınlatma Metni", "Adventruck gizlilik politikası ve 6698 sayılı KVKK kapsamında aydınlatma metni.",
         (ROOT / "assets" / "gizlilik.html").read_text(encoding="utf-8").replace("{FORM_EMAIL}", FORM_EMAIL))

    # 404
    page("/404.html", "Sayfa bulunamadı", "Aradığınız sayfa bulunamadı.",
         '<section class="section"><div class="wrap narrow"><h1>Bu rota kapalı görünüyor.</h1><p class="lead">Aradığınız sayfa taşınmış ya da hiç var olmamış olabilir.</p><a class="btn" href="/">Ana sayfaya dön →</a></div></section>')

    # sitemap, robots, CNAME
    urls = ["/", "/hakkimizda/", "/iletisim/", "/gizlilik/"] + [f"/kategori/{c}/" for c in CATEGORIES] + [f"/yazi/{p['slug']}/" for p in posts]
    sm = "".join(f"<url><loc>{SITE_URL}{u}</loc></url>" for u in urls)
    (OUT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>', encoding="utf-8")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n", encoding="utf-8")
    if CUSTOM_DOMAIN:
        (OUT / "CNAME").write_text("adventruck.com\n", encoding="utf-8")
    if BASE:
        for f in OUT.rglob("*.html"):
            h = f.read_text(encoding="utf-8")
            h = re.sub(r'(href|src|action)="/(?!/)', lambda m: f'{m.group(1)}="{BASE}/', h)
            f.write_text(h, encoding="utf-8")
    (OUT / ".nojekyll").write_text("", encoding="utf-8")
    print(f"Site oluşturuldu: {len(urls)} sayfa -> {OUT}")


if __name__ == "__main__":
    build()
