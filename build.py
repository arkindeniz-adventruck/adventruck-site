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

from en_data import EN_CATEGORIES, EN_CAT_SLUG, EN_POSTS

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
    "kamp-ve-yol-hikayeleri": {
        "title": "Kamp ve Yol Hikâyeleri",
        "intro": "Gittiğimiz yerler, kurduğumuz kamplar ve yolda başımıza gelenler. Her hikâyenin başında rota kartı, sonunda öğrendiklerimiz ve videosu var.",
    },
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
        "slug": "4x4-arac-muayene-oncesi",
        "file": "25-4x4-arac-muayene-oncesi.md",
        "title": "4x4 Aracını Muayeneye Götürmeden Önce: Demir Tampon, Vinç ve Ekipmanlar",
        "card_title": "4x4 Aracını Muayeneye Götürmeden Önce: Demir Tampon, Vinç ve Ekipmanlar",
        "seo_title": "4x4 Araç Muayenesi: Demir Tampon ve Vinçle TÜVTÜRK Öncesi",
        "meta": "Demir tampon, vinç ve kamp ekipmanlı 4x4 araçla muayeneye gitmeden önce dikkat ettiklerimiz: yükseklik, çeki demiri ve montaj. Kendi deneyimimizden kontrol listesi.",
        "summary": "Demir tamponlu, vinçli kamp aracıyla muayeneye gitmeden önce dikkat ettiğimiz üç şey ve kendi kontrol listemiz.",
        "cats": ["rehberler"],
        "image": "tuvturk-4x4-muayene.jpg",
        "date": "2026-12-27",
    },
    {
        "slug": "menekse-yaylasi-kar-kampi",
        "file": "24-menekse-yaylasi-kar-kampi.md",
        "title": "Menekşe Yaylası'nda Kar Kampı: Kapalı Orman Yolunu Açarak Kampa Ulaştık",
        "card_title": "Menekşe Yaylası'nda Kar Kampı: Kapalı Orman Yolunu Açarak Kampa Ulaştık",
        "seo_title": "Menekşe Yaylası Kar Kampı: 7 Araçla 2 Gece",
        "meta": "Menekşe Yaylası bölgesinde 7 arazi aracıyla iki gecelik kar kampı: karla kapalı orman yolunu açmak, 900 metrede kamp alanı, rota kartı ve öğrendiklerimiz.",
        "summary": "Köyden sonra orman yolu karla kapalıydı. MT lastikli Hilux'la öne geçip yolu ileri geri yaparak açtık, ekip izimizden geldi. 900 metrede bir düzlükte iki gecelik kar kampı.",
        "cats": ["kamp-ve-yol-hikayeleri"],
        "image": "menekse-konvoy.jpg",
        "date": "2026-12-23",
    },
    {
        "slug": "bolu-aladaglar-goksu-kar-kampi",
        "file": "23-bolu-aladaglar-goksu-kar-kampi.md",
        "title": "Bolu Aladağlar'da Kar Kampı: Göksu Çayı Kenarında -15 Derece",
        "card_title": "Bolu Aladağlar'da Kar Kampı: Göksu Çayı Kenarında -15 Derece",
        "seo_title": "Bolu Aladağlar Kar Kampı: Göksu Çayı'nda -15 Derece",
        "meta": "Bolu Aladağlar'da Göksu Çayı kenarında 6 arazi aracıyla iki gecelik kar kampı: rota kartı, saplanan araçlar, -15 derecede ısınma ve öğrendiklerimiz.",
        "summary": "Ağaçlar kar yükünden yola devrilmişti, araçlar tek tek saplandı, ilk gece gölgelikte -15 dereceyle tanıştık. Bolu Aladağlar'da Göksu Çayı kenarında iki gecelik kar kampı.",
        "cats": ["kamp-ve-yol-hikayeleri"],
        "image": "bolu-havadan.jpg",
        "date": "2026-12-12",
    },
    {
        "slug": "uludag-ketenlik-yaylasi-kampi",
        "file": "22-uludag-ketenlik-yaylasi-kampi.md",
        "title": "Uludağ Ketenlik Yaylası: Rotayı Bursa'ya Çevirdik",
        "card_title": "Uludağ Ketenlik Yaylası: Rotayı Bursa'ya Çevirdik",
        "seo_title": "Ketenlik Yaylası Kampı: Uludağ'da 4x4 ile 2 Gece",
        "meta": "Uludağ Ketenlik Yaylası'nda pikaplar ve Bimobil motokaravanlarla iki gecelik kış kampı: rota kartı, yaylanın özellikleri, kamp alanı ve öğrendiklerimiz.",
        "summary": "Bursa'yı hep uzak sanırdık. Bursalı arkadaşların ısrarıyla rotayı Uludağ'a çevirdik ve Ketenlik Yaylası'nda pikaplar ve Bimobil motokaravanlarla iki soğuk ama güzel gece geçirdik.",
        "cats": ["kamp-ve-yol-hikayeleri"],
        "image": "ketenlik-havadan.jpg",
        "date": "2026-12-11",
    },
    {
        "slug": "borka-pro-offroad-kamp-romorku",
        "file": "21-borka-pro-offroad-romork.md",
        "title": "Borka Pro: Karavan Yerine Offroad Kamp Römorku",
        "card_title": "Borka Pro: Karavan Yerine Offroad Kamp Römorku",
        "seo_title": "ÇARPIŞANTÜRK Borka Pro İnceleme: Offroad Kamp Römorku",
        "meta": "ÇARPIŞANTÜRK Borka Pro offroad kamp römorkunu Ayvalık Badavut'ta deniz kampında denedik: bağımsız süspansiyon, arka mutfak, araç üstü çadır, buzdolabı, su ve enerji sistemi, kimler için uygun.",
        "summary": "Ayvalık Badavut'ta ÇARPIŞANTÜRK'ün bağımsız süspansiyonlu offroad kamp römorkunu denedik: mutfağı, çadırı, yük bölmesi ve kimler için biçilmiş kaftan olduğu.",
        "cats": ["arac-ve-karavan"],
        "image": "borka-kapak.jpg",
        "date": "2026-12-10",
    },
    {
        "slug": "ayvalik-maden-adasi-deniz-kampi",
        "file": "20-ayvalik-maden-adasi-deniz-kampi.md",
        "title": "Ayvalık Maden Adası: Rüzgârlı Bir Deniz Kampı",
        "card_title": "Ayvalık Maden Adası: Rüzgârlı Bir Deniz Kampı",
        "seo_title": "Ayvalık Maden Adası Deniz Kampı: Ladik Plajı",
        "meta": "Ayvalık'ta Maden Adası'nın karşısındaki Ladik Plajı'nda 4x4 ve çekme karavanla deniz kampı: rota kartı, rüzgâra göre koy seçimi, kumsala giriş, SUP ile adaya geçiş ve öğrendiklerimiz.",
        "summary": "Kuzey rüzgârından kaçıp Ayvalık'ta güneye bakan bir koya kurulduk: kumsalda karavan, SUP ile Maden Adası ve denizin içinde gölgelik.",
        "cats": ["kamp-ve-yol-hikayeleri"],
        "image": "hikaye-ayvalik-kapak.jpg",
        "date": "2026-12-10",
    },
    {
        "slug": "arb-swag-cadir",
        "file": "19-arb-swag-cadir.md",
        "title": "ARB Swag Çadır: Overlander'ların En Sevdiği Çadır",
        "card_title": "ARB Swag Çadır: Overlander'ların En Sevdiği Çadır",
        "seo_title": "Swag Çadır Nedir? ARB SkyDome Swag Deneyimimiz",
        "meta": "Swag çadır nedir, adı nereden gelir? Kendi yatağıyla katlanan ARB SkyDome swag çadırı ARB kampetle nasıl kullandığımızı, ölçülerini ve kimlere uygun olduğunu anlattık.",
        "summary": "Kendi süngerli yatağıyla katlanan, kampetin üzerinde ev yatağı konforu veren swag çadır: ne olduğu, adının hikâyesi ve ARB deneyimimiz.",
        "cats": ["ekipman-deneyimleri"],
        "image": "arb-swag-kampet.jpg",
        "date": "2026-12-10",
    },
    {
        "slug": "sinekli-yaylasi-kar-kampi",
        "file": "16-sinekli-yaylasi-kar-kampi.md",
        "title": "Sinekli Yaylası'nda Kar Kampı: Karavanın Ayağını Kırdık",
        "card_title": "Sinekli Yaylası'nda Kar Kampı: Karavanın Ayağını Kırdık",
        "seo_title": "Sinekli Yaylası Kar Kampı: Karavan ve 4x4 ile 2 Gece",
        "meta": "Bolu Sinekli Yaylası'nda 6 arazi aracı ve 750 kg altı çekme karavanla kar kampı: rota kartı, yol durumu, zincir ve vinç deneyimi, öğrendiklerimiz ve video.",
        "summary": "1.400 metrede 6 araç ve bir çekme karavanla iki gece: zincir, vinç, donan musluk ve kırılan karavan ayağı.",
        "cats": ["kamp-ve-yol-hikayeleri"],
        "image": "hikaye-sinekli-kapak2.jpg",
        "date": "2026-12-10",
    },
    {
        "slug": "papaz-koyu-deniz-kampi",
        "file": "17-papaz-koyu-deniz-kampi.md",
        "title": "Urla Papaz Koyu: Ege'de Sakin Bir Deniz Kampı",
        "card_title": "Urla Papaz Koyu: Ege'de Sakin Bir Deniz Kampı",
        "seo_title": "Papaz Koyu Kamp Rehberi: Urla'da 4x4 ile Deniz Kampı",
        "meta": "İzmir Urla Papaz Koyu'nda 4x4 deniz kampı: koya iniş yolu, su ve çöp durumu, ne zaman gidilir, surf casting ve öğrendiklerimiz. Rota kartı ve video.",
        "summary": "Taşlı bir iniş, rüzgârlı bir kumsal ve ilk atışta gelen kum çuprası: nisanda Papaz Koyu'nda üç gün.",
        "cats": ["kamp-ve-yol-hikayeleri"],
        "image": "hikaye-papaz-kapak2.jpg",
        "date": "2026-12-10",
    },
    {
        "slug": "turnalik-yaylasi-kar-kampi",
        "file": "18-turnalik-yaylasi-kar-kampi.md",
        "title": "Turnalık Yaylası'na 10 Saatte Ulaştık",
        "card_title": "Turnalık Yaylası'na 10 Saatte Ulaştık",
        "seo_title": "Turnalık Yaylası Kar Kampı: 9 Araçla 4x4 Mücadele",
        "meta": "Sakarya Akyazı Turnalık Yaylası'na karlı yollarda 9 arazi aracıyla 10 saatte ulaştık: rota kartı, yanlış sapak, vinç ve zincir deneyimi, öğrendiklerimiz ve video.",
        "summary": "Yanlış bir sapak, çalışmayan bir vinç kumandası ve el değmemiş sert kar: 9 araçla yaylaya 10 saatte vardık.",
        "cats": ["kamp-ve-yol-hikayeleri"],
        "image": "hikaye-turnalik-kapak2.jpg",
        "date": "2026-12-10",
    },
    {
        "slug": "nerede-kamp-yapilir-nerede-yasak",
        "file": "15-nerede-kamp-yapilir.md",
        "title": "Nerede Kamp Yapılır, Nerede Yasak?",
        "card_title": "Nerede Kamp Yapılır, Nerede Yasak?",
        "seo_title": "Çadır Kurmak Yasak mı? Nerede Kamp Yapılır, Kurallar 2026",
        "meta": "Çadır kurmak yasak mı? Türkiye'de nerede kamp yapmak serbest, nerede yasak? Orman yasakları, cezalar, milli parklarda kamp ve karavanla konaklama kuralları; kampa çıkmadan önce kontrol listesi.",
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
        "seo_title": "Kampçıya Hediye: Yılbaşı İçin Kamp Hediyeleri 2026",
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
        "seo_title": "Kış Kampı Malzemeleri ve Karda Araçla Kamp Rehberi",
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
        "seo_title": "Arazide Lastik Basıncı Kaç Olmalı? Off-Road Rehberi",
        "meta": 'Toprak yol, çamur, kum ve kar için lastik havası kaç bar/psi olmalı? Arazide lastik indirmenin faydaları, sınırları ve dikkat edilmesi gerekenler.',
        "summary": 'Toprak yol, çamur, kum ve kar için lastik basıncı tablosu; indirme yöntemi, sınırlar ve asfalta dönmeden önce yapılması gerekenler.',
        "cats": ["rehberler"],
        "image": "lastik-basinci-olcum.jpg",
        "date": "2026-12-09",
    },
    {
        "slug": "arazide-arac-kullanimi",
        "file": "06-arazide-arac-kullanimi.md",
        "title": 'Arazide Araç Kullanımı: Yeni Başlayanlar İçin 10 Temel Kural',
        "card_title": 'Arazide Araç Kullanımı: Yeni Başlayanlar İçin 10 Temel Kural',
        "seo_title": "Off-Road Nasıl Yapılır? Arazide Sürüşün 10 Kuralı",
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
        "seo_title": "Araç Üstü Çadır mı Yer Çadırı mı? Artı ve Eksiler",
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
        "seo_title": "Kamp Malzemeleri Listesi: Araçla Kampa Çıkarken Kontrol Listesi",
        "meta": 'Kamp malzemeleri listesi: araçla kampa çıkarken neleri almalı? Barınma, mutfak, enerji, su, kurtarma ve güvenlik başlıklarında eksiksiz kontrol listesi.',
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
        "seo_title": "Land Cruiser 79 Bimobil Karavan İncelemesi",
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
        "seo_title": "Mitsubishi Pajero Expedisyon Kamp Aracı İncelemesi",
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
        "seo_title": "VW Grand California 600 4MOTION Kamp Deneyimi",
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
        "seo_title": "Evo Corse Dakar Super Zero Jant: Hilux Deneyimi",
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
        "seo_title": "ARB BASE Rack: Hilux'a Tavan Platformu Montajı",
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
        "seo_title": "Ironman 270 XL Tente İncelemesi",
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
        "seo_title": "Adventruck Hilux: Yıllar İçinde Şekillenen Kamp Aracı",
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
    ("/hakkimizda/", "Adventruck Kimdir?", [
        ("/hakkimizda/", "Adventruck Kimdir?"),
        ("/etkinlikler/", "Etkinlikler: Adventruck Boot Sale"),
        ("/is-birligi/", "Reklam ve İş Birliği"),
    ]),
    ("/kategori/kamp-ve-yol-hikayeleri/", "Kamp ve Yol Hikâyeleri"),
    ("/kategori/ekipman-deneyimleri/", "Ekipman Deneyimleri"),
    ("/kategori/arac-ve-karavan/", "Araç ve Karavan"),
    ("/kategori/rehberler/", "Rehberler", [
        ("/kategori/rehberler/", "Tüm Rehberler"),
        ("/kamp-hesaplayicilari/", "Kamp Hesaplayıcıları"),
        ("/yakit-maliyeti-hesaplayici/", "Yakıt Maliyeti Hesaplayıcı"),
        ("/kamp-hava-durumu/", "Kamp Hava Durumu"),
        ("/kamp-enerji-hesaplayici/", "Kamp Enerji Hesaplayıcı"),
        ("/kamp-araci-agirlik-hesaplayici/", "Kamp Aracı Ağırlık Hesaplayıcı"),
        ("/lastik-ve-jant-hesaplayici/", "Lastik ve Jant Hesaplayıcı"),
        ("/hangi-kampcisin/", "Sen Nasıl Bir Kampçısın?"),
        ("/temizlik-oyunu/", "Temizlik Oyunu"),
    ]),
    ("/iletisim/", "İletişim"),
]


NAV_EN = [
    ("/en/", "Home"),
    ("/en/about/", "About Us"),
    ("/en/category/stories/", "Camp & Road Stories"),
    ("/en/category/gear/", "Gear Reviews"),
    ("/en/category/vehicles/", "Vehicles & Campers"),
    ("/en/category/guides/", "Guides"),
    ("/en/contact/", "Contact"),
]

STR = {
    "tr": {"skip": "İçeriğe geç", "home_aria": "Adventruck ana sayfa", "menu": "Menü", "menu_aria": "Ana menü",
           "follow": "Yolda bizi takip edin:", "tagline": "Doğada yaşananlar doğada kalmasın.",
           "explore": "Keşfet", "followh": "Takip et", "rights": "Tüm hakları saklıdır.", "usage": "Sitedeki fotoğraf ve yazılar izinsiz kullanılamaz. İzin için",
           "privacy": "Gizlilik ve KVKK Aydınlatma Metni", "privacy_href": "/gizlilik/",
           "switch": "English", "switch_home": "/en/", "locale": "tr_TR", "read": "Yazıyı oku →", "search": "Ara", "search_ph": "Ara: çadır, ARB, kar kampı, lastik…", "search_none": "Sonuç bulunamadı. Başka bir kelime dene.", "search_close": "Kapat", "search_hint": "Yazılarda, rehberlerde ve hesaplayıcılarda ara"},
    "en": {"skip": "Skip to content", "home_aria": "Adventruck home", "menu": "Menu", "menu_aria": "Main menu",
           "follow": "Follow us on the road:", "tagline": "What happens in nature shouldn't stay in nature.",
           "explore": "Explore", "followh": "Follow", "rights": "All rights reserved.", "usage": "Photos and text on this site may not be used without permission. For permission:",
           "privacy": "Privacy notice (in Turkish)", "privacy_href": "/gizlilik/",
           "switch": "Türkçe", "switch_home": "/", "locale": "en_GB", "read": "Read more →", "search": "Search", "search_ph": "Search: rooftop tent, ARB, snow camp, tyres…", "search_none": "No results. Try another word.", "search_close": "Close", "search_hint": "Search stories, guides and gear"},
}


def stamp_copyright(folder):
    """JPEG'lere yeniden sıkıştırmadan EXIF telif bilgisi yazar (APP1 segmentini değiştirir)."""
    from PIL import Image as _I
    ex = _I.Exif()
    ex[0x013B] = "Adventruck"                                   # Artist
    ex[0x8298] = f"Copyright (c) {date.today().year} Adventruck - adventruck.com. Izinsiz kullanilamaz / All rights reserved."  # Copyright
    ex[0x010E] = "adventruck.com"                               # ImageDescription
    payload = b"Exif\x00\x00" + ex.tobytes()
    seg = b"\xff\xe1" + (len(payload) + 2).to_bytes(2, "big") + payload
    for f in folder.glob("*.jpg"):
        d = f.read_bytes()
        if d[:2] != b"\xff\xd8":
            continue
        i, out = 2, bytearray(b"\xff\xd8")
        while i + 4 <= len(d) and d[i] == 0xFF and d[i + 1] not in (0xDA, 0xD9):
            ln = int.from_bytes(d[i + 2:i + 4], "big")
            segm = d[i:i + 2 + ln]
            if not (d[i + 1] == 0xE1 and segm[4:10] == b"Exif\x00\x00"):
                out += segm
            i += 2 + ln
        # APP0 (JFIF) varsa ondan sonra, yoksa başa ekle
        rest = bytes(out[2:])
        if rest[:2] == b"\xff\xe0":
            l0 = 2 + int.from_bytes(rest[2:4], "big")
            new = b"\xff\xd8" + rest[:l0] + seg + rest[l0:] + d[i:]
        else:
            new = b"\xff\xd8" + seg + rest + d[i:]
        f.write_bytes(new)


IMG_SIZES = {}


def make_variants(folder):
    """Telefonlar için 800 px genişliğinde küçük kopyalar üretir (önbellekli)."""
    from PIL import Image as _I
    cache = ROOT / ".imgcache"
    cache.mkdir(exist_ok=True)
    for f in folder.glob("*.jpg"):
        if f.stem.endswith("-800"):
            continue
        src = ROOT / "assets" / "img" / f.name
        with _I.open(f) as im:
            w, h = im.size
        IMG_SIZES[f.name] = (w, h)
        if w <= 1000:
            continue
        c = cache / f"{f.stem}-800.jpg"
        if not c.exists() or (src.exists() and c.stat().st_mtime < src.stat().st_mtime):
            with _I.open(f) as im:
                im = im.convert("RGB")
                im.thumbnail((800, 800 * h // w), _I.LANCZOS)
                im.save(c, "JPEG", quality=78, optimize=True, progressive=True)
        shutil.copy(c, folder / f"{f.stem}-800.jpg")


def responsive(doc):
    def rep(m):
        tag, name = m.group(0), m.group(1)
        if "srcset=" in tag or name not in IMG_SIZES or IMG_SIZES[name][0] <= 1000:
            return tag
        w = IMG_SIZES[name][0]
        stem = name[:-4]
        sizes = "100vw" if "hero-img" in tag else "(max-width: 900px) 100vw, 900px"
        return tag.replace(f'src="/img/{name}"', f'src="/img/{name}" srcset="/img/{stem}-800.jpg 800w, /img/{name} {w}w" sizes="{sizes}"', 1)
    return re.sub(r'<img [^>]*src="/img/([^"/]+\.jpg)"[^>]*>', rep, doc)


def share_box(path, title, lang="tr"):
    """Yazı sonunda WhatsApp / link kopyala / (telefonda) paylaş düğmeleri."""
    from urllib.parse import quote
    url = f"{SITE_URL}{path}"
    wa = "https://wa.me/?text=" + quote(f"{title} {url}")
    t = {"tr": ("Beğendiysen kamp ekibinle paylaş", "WhatsApp", "Linki kopyala", "Paylaş", "Link kopyalandı"),
         "en": ("Enjoyed it? Share it with your camp crew", "WhatsApp", "Copy link", "Share", "Link copied")}[lang]
    return f"""<div class="wrap narrow share-box" data-url="{esc(url)}" data-title="{esc(title)}" data-ok="{t[4]}">
  <p>{t[0]}</p>
  <div class="share-btns">
    <a class="sh-wa" href="{wa}" target="_blank" rel="noopener" onclick="shareEv('wa')">{t[1]}</a>
    <button type="button" class="sh-copy" onclick="shareCopy(this)">{t[2]}</button>
    <button type="button" class="sh-native" hidden onclick="shareNative(this)">{t[3]}</button>
  </div>
</div>"""


TOOLS = [("/yakit-maliyeti-hesaplayici/", "⛽", "Yakıt Maliyeti"), ("/kamp-hava-durumu/", "⛅", "Kamp Hava Durumu"),
         ("/kamp-enerji-hesaplayici/", "🔋", "Enerji Hesaplayıcı"), ("/kamp-araci-agirlik-hesaplayici/", "⚖️", "Ağırlık Hesaplayıcı"),
         ("/lastik-ve-jant-hesaplayici/", "🛞", "Lastik ve Jant"), ("/hangi-kampcisin/", "🔥", "Kampçı Testi"),
         ("/temizlik-oyunu/", "🌲", "Temizlik Oyunu")]
CALCS = TOOLS[:5]
FUN = [("/temizlik-oyunu/", "🌲", "Temizlik Oyunu: Bulduğundan Temiz Bırak"), ("/hangi-kampcisin/", "🔥", "Sen Nasıl Bir Kampçısın?")]


def tool_more(path, title):
    """Araç sayfalarının altına paylaş kutusu ve diğer hesaplayıcılar şeridi."""
    links = "".join(f'<a href="{u}"><span>{e}</span>{esc(n)}</a>' for u, e, n in TOOLS if u != path)
    return f"""<section class="section alt tools-more">{share_box(path, title)}
<div class="wrap"><h2>Diğer kamp hesaplayıcıları</h2><div class="tools-row">{links}</div>
<p><a class="more-link" href="/kamp-hesaplayicilari/">Hepsini gör →</a></p></div></section>"""


def page(path, title, description, body, og_image="hero.jpg", jsonld=None, active=None, lang="tr", alt=None):
    L = STR[lang]
    navlist = NAV_EN if lang == "en" else NAV
    full_title = title if (title.endswith(SITE_NAME) or len(title) + len(SITE_NAME) + 3 > 60) else f"{title} | {SITE_NAME}"
    def cur(h):
        return ' aria-current="page"' if h == active else ""
    nav = ""
    for item in navlist:
        h, t = item[0], item[1]
        sub = item[2] if len(item) > 2 else None
        if sub:
            on = any(sh == active for sh, _ in sub)
            subs = "".join(f'<li><a href="{sh}"{cur(sh) if sh != h else ""}>{esc(st)}</a></li>' for sh, st in sub)
            nav += (f'<li class="has-sub"><a href="{h}"{" aria-current=\"page\"" if on else ""} aria-haspopup="true">{esc(t)}'
                    f'<svg class="caret" aria-hidden="true" width="10" height="10" viewBox="0 0 10 10"><path d="M2 3.5 5 6.5 8 3.5" fill="none" stroke="currentColor" stroke-width="1.5"/></svg></a>'
                    f'<ul class="sub">{subs}</ul></li>')
        else:
            nav += f'<li><a href="{h}"{cur(h)}>{esc(t)}</a></li>'
    none_js = json.dumps(L['search_none'], ensure_ascii=False)
    idx_url = '/search-en.json' if lang == 'en' else '/search-tr.json'
    def dd(cls, mid, icon, label, items, all_link=None):
        js = ("var o=this.getAttribute('aria-expanded')!=='true';document.querySelectorAll('.calc-wrap.open').forEach(function(w){w.classList.remove('open');w.firstChild.setAttribute('aria-expanded','false')});"
              "this.setAttribute('aria-expanded',o);this.parentNode.classList.toggle('open',o)")
        lis = "".join(f'<li><a href="{u}"><span aria-hidden="true">{e}</span>{esc(n)}</a></li>' for u, e, n in items)
        if all_link:
            lis += f'<li class="all"><a href="{all_link}">Hepsini gör →</a></li>'
        return (f'<div class="calc-wrap"><button type="button" class="chip {cls}" aria-expanded="false" aria-controls="{mid}" onclick="{js}">'
                f'{icon}{label}<svg class="caret" aria-hidden="true" width="10" height="10" viewBox="0 0 10 10"><path d="M2 3.5 5 6.5 8 3.5" fill="none" stroke="currentColor" stroke-width="1.6"/></svg></button>'
                f'<ul class="calc-menu" id="{mid}">{lis}</ul></div>')
    calc_icon = '<svg aria-hidden="true" width="14" height="14" viewBox="0 0 16 16"><rect x="3" y="1.5" width="10" height="13" rx="1.5" fill="none" stroke="currentColor" stroke-width="1.4"/><path d="M5.5 4.5h5M5.5 8h1M9.5 8h1M5.5 11h1M9.5 11h1" stroke="currentColor" stroke-width="1.4" stroke-linecap="round"/></svg>'
    fun_icon = '<svg aria-hidden="true" width="15" height="15" viewBox="0 0 16 16"><rect x="1.5" y="4.5" width="13" height="8" rx="4" fill="none" stroke="currentColor" stroke-width="1.4"/><path d="M5 7v3M3.5 8.5h3" stroke="currentColor" stroke-width="1.4" stroke-linecap="round"/><circle cx="10.5" cy="7.6" r=".9" fill="currentColor"/><circle cx="12" cy="9.4" r=".9" fill="currentColor"/></svg>'
    calc = "" if lang == "en" else (dd("calc", "calcMenu", calc_icon, "Kamp Hesaplayıcıları", CALCS, "/kamp-hesaplayicilari/")
                                    + dd("fun", "funMenu", fun_icon, "Oyun ve Test", FUN))
    foot_extra = [("/en/work-with-us/", "Work With Us")] if lang == "en" else [("/kamp-hesaplayicilari/", "Kamp Hesaplayıcıları"), ("/temizlik-oyunu/", "Temizlik Oyunu"), ("/etkinlikler/", "Etkinlikler"), ("/is-birligi/", "Reklam ve İş Birliği")]
    foot_links = "".join(f'<li><a href="{i[0]}">{esc(i[1])}</a></li>' for i in list(navlist[1:]) + foot_extra)
    switch_href = alt or L["switch_home"]
    hreflang = ""
    if alt:
        tr_url, en_url = (path, alt) if lang == "tr" else (alt, path)
        hreflang = (f'<link rel="alternate" hreflang="tr" href="{SITE_URL}{tr_url}">\n'
                    f'<link rel="alternate" hreflang="en" href="{SITE_URL}{en_url}">\n'
                    f'<link rel="alternate" hreflang="x-default" href="{SITE_URL}{tr_url}">')
    ld = f'<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False)}</script>' if jsonld else ""
    year = date.today().year
    doc = f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(full_title)}</title>
<meta name="description" content="{esc(description)}">
<link rel="canonical" href="{SITE_URL}{path}">
{hreflang}
<meta property="og:type" content="{'article' if ('/yazi/' in path or '/blog/' in path) else 'website'}">
<meta property="og:site_name" content="{SITE_NAME}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{SITE_URL}{path}">
<meta property="og:image" content="{SITE_URL}/img/{og_image}">
<meta property="og:locale" content="{L['locale']}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/img/favicon.png">
<link rel="preconnect" href="https://fonts.bunny.net">
<link rel="stylesheet" href="https://fonts.bunny.net/css?family=fraunces:600,700|work-sans:400,500,600&display=swap">
<link rel="stylesheet" href="/style.css?v={CSS_V}">
{ld}
</head>
<body>
<a class="skip" href="#icerik">{L['skip']}</a>
<header class="site-header">
  <div class="wrap header-row">
    <a class="logo" href="{navlist[0][0]}" aria-label="{L['home_aria']}"><img src="/img/logo.png" alt="Adventruck" width="120" height="78"></a>
    <button class="menu-btn" aria-expanded="false" aria-controls="menu">{L['menu']}</button>
    <nav id="menu" aria-label="{L['menu_aria']}"><ul>{nav}</ul></nav>
    <button class="search-btn" type="button" aria-label="{L['search']}" aria-haspopup="dialog"><svg width="20" height="20" viewBox="0 0 24 24" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5" fill="none" stroke="currentColor" stroke-width="2"/><path d="M15.5 15.5 21 21" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg></button>
  </div>
  <div class="wrap social-row">
    <span>{L['follow']}</span>
    <a class="chip" href="{YOUTUBE}" target="_blank" rel="noopener">YouTube {ICON_EXT}</a>
    <a class="chip" href="{INSTAGRAM}" target="_blank" rel="noopener">Instagram {ICON_EXT}</a>
    <a class="chip lang" href="{switch_href}" hreflang="{'en' if lang == 'tr' else 'tr'}">{L['switch']}</a>
    <button class="search-btn sb-row" type="button" aria-label="{L['search']}" aria-haspopup="dialog"><svg width="20" height="20" viewBox="0 0 24 24" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5" fill="none" stroke="currentColor" stroke-width="2"/><path d="M15.5 15.5 21 21" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg></button>
    {calc}
  </div>
</header>
<div class="search-ov" hidden role="dialog" aria-modal="true" aria-label="{L['search']}">
  <div class="search-box">
    <div class="search-top"><svg width="20" height="20" viewBox="0 0 24 24" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5" fill="none" stroke="currentColor" stroke-width="2"/><path d="M15.5 15.5 21 21" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg><input type="search" placeholder="{L['search_ph']}" aria-label="{L['search']}" autocomplete="off"><button type="button" class="search-x">{L['search_close']}</button></div>
    <p class="search-hint">{L['search_hint']}</p>
    <ul class="search-res"></ul>
  </div>
</div>
<main id="icerik">
{body}
</main>
<footer class="site-footer">
  <div class="wrap footer-grid">
    <div>
      <p class="brand">ADVENTRUCK</p>
      <p>{L['tagline']}</p>
    </div>
    <div>
      <p class="f-head">{L['explore']}</p>
      <ul>{foot_links}</ul>
    </div>
    <div>
      <p class="f-head">{L['followh']}</p>
      <ul>
        <li><a href="{YOUTUBE}" target="_blank" rel="noopener">YouTube</a></li>
        <li><a href="{INSTAGRAM}" target="_blank" rel="noopener">Instagram</a></li>
        <li><a href="mailto:{FORM_EMAIL}">{FORM_EMAIL}</a></li>
      </ul>
    </div>
  </div>
  <div class="wrap footer-bottom">
    <span>© {year} Adventruck. {L['rights']} {L['usage']} <a href="mailto:adventruck@gmail.com">adventruck@gmail.com</a></span>
    <a href="{L['privacy_href']}">{L['privacy']}</a>
  </div>
</footer>
<script>
document.querySelector('.menu-btn').addEventListener('click',function(){{var o=document.body.classList.toggle('menu-open');this.setAttribute('aria-expanded',o);}});
</script>
<script>
(function(){{
var ov=document.querySelector('.search-ov'),inp=ov.querySelector('input'),res=ov.querySelector('.search-res'),hint=ov.querySelector('.search-hint'),idx=null,sent='';
var NONE={none_js};
function norm(t){{return (t||'').toLocaleLowerCase('tr').replace(/[çğıöşüâîû]/g,function(c){{return {{'ç':'c','ğ':'g','ı':'i','ö':'o','ş':'s','ü':'u','â':'a','î':'i','û':'u'}}[c];}});}}
function esc(t){{return t.replace(/[&<>"]/g,function(c){{return {{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}}[c];}});}}
function load(){{if(idx)return Promise.resolve(idx);return fetch('{idx_url}').then(function(r){{return r.json();}}).then(function(d){{idx=d.map(function(e){{e.n=norm(e.t);e.m=norm(e.t+' '+e.s+' '+e.c+' '+(e.k||''));return e;}});return idx;}});}}
function open(){{ov.hidden=false;document.body.classList.add('search-open');inp.focus();load();}}
function close(){{ov.hidden=true;document.body.classList.remove('search-open');track();}}
function track(){{var q=inp.value.trim();if(q.length>1&&q!==sent&&window.goatcounter&&goatcounter.count){{sent=q;goatcounter.count({{path:'arama/'+q.toLocaleLowerCase('tr'),title:'Arama: '+q,event:true}});}}}}
function run(){{var q=norm(inp.value.trim());if(!q){{res.innerHTML='';hint.hidden=false;return;}}hint.hidden=true;
load().then(function(d){{var w=q.split(/\\s+/).map(function(x){{return new RegExp('(^|[^a-z0-9])'+x.replace(/[.*+?^${{}}()|[\\]\\\\]/g,'\\\\$&'));}});var r=d.filter(function(e){{return w.every(function(x){{return x.test(e.m);}});}}).map(function(e){{var sc=0;w.forEach(function(x){{if(x.test(e.n))sc+=3;}});if(e.p)sc+=1;return [sc,e];}}).sort(function(a,b){{return b[0]-a[0];}}).slice(0,12);
res.innerHTML=r.length?r.map(function(x){{var e=x[1];return '<li><a href="'+e.u+'"><span class="sr-c">'+esc(e.c)+'</span><strong>'+esc(e.t)+'</strong><span class="sr-s">'+esc(e.s)+'</span></a></li>';}}).join(''):'<li class="sr-none">'+NONE+'</li>';}});}}
document.querySelectorAll('.search-btn').forEach(function(b){{b.addEventListener('click',open);}});
ov.querySelector('.search-x').addEventListener('click',close);
ov.addEventListener('click',function(e){{if(e.target===ov)close();}});
inp.addEventListener('input',run);
inp.addEventListener('keydown',function(e){{if(e.key==='Enter'){{var a=res.querySelector('a');if(a){{track();location.href=a.href;}}}}}});
res.addEventListener('click',function(e){{if(e.target.closest('a'))track();}});
document.addEventListener('keydown',function(e){{if(e.key==='Escape'&&!ov.hidden)close();if(e.key==='/'&&ov.hidden&&!/INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName)){{e.preventDefault();open();}}}});
}})();
</script>
<script>
function shareEv(k){{if(window.goatcounter&&goatcounter.count)goatcounter.count({{path:'paylas-'+k+location.pathname,event:true}});}}
function shareCopy(b){{var box=b.closest('.share-box'),u=box.dataset.url;(navigator.clipboard?navigator.clipboard.writeText(u):Promise.reject()).then(function(){{var t=b.textContent;b.textContent=box.dataset.ok+' ✓';setTimeout(function(){{b.textContent=t;}},2500);}},function(){{prompt('',u);}});shareEv('link');}}
function shareNative(b){{var box=b.closest('.share-box');navigator.share({{title:box.dataset.title,url:box.dataset.url}}).catch(function(){{}});shareEv('native');}}
if(navigator.share)document.querySelectorAll('.sh-native').forEach(function(b){{b.hidden=false;}});
</script>
<script data-goatcounter="https://adventruck.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>
</body>
</html>
"""
    target = OUT / path.lstrip("/") / "index.html" if path.endswith("/") else OUT / path.lstrip("/")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(responsive(doc), encoding="utf-8")


def post_url(p, lang="tr"):
    return f"/en/blog/{p['slug']}/" if lang == "en" else f"/yazi/{p['slug']}/"


def cat_url(c, lang="tr"):
    return f"/en/category/{EN_CAT_SLUG[c]}/" if lang == "en" else f"/kategori/{c}/"


def card(p, lang="tr"):
    cmap = EN_CATEGORIES if lang == "en" else CATEGORIES
    cats = " / ".join(cmap[c]["title"] for c in p["cats"])
    return f"""<article class="card">
  <a href="{post_url(p, lang)}" class="card-link">
    <div class="card-img">{img(p.get('card_image', p['image']), p['card_title'])}</div>
    <div class="card-body">
      <p class="eyebrow">{esc(cats)}</p>
      <h3>{esc(p['card_title'])}</h3>
      <p>{esc(p['summary'])}</p>
      <span class="more">{STR[lang]['read']}</span>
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
        make_variants(OUT / "img")
        stamp_copyright(OUT / "img")

    posts = sorted(POSTS, key=lambda p: p["date"], reverse=True)
    en_by_tr = {p["tr_slug"]: p for p in EN_POSTS}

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
    <div class="grid four">
      <a class="tile" href="/kategori/kamp-ve-yol-hikayeleri/">{img('hikaye-papaz-kapak2.jpg', 'Papaz Koyu turkuaz suyu ve kumsaldaki kamp, havadan görünüm')}<span><strong>Kamp ve Yol Hikâyeleri</strong><em>Gittiğimiz yerler ve yolda yaşadıklarımız →</em></span></a>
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
      <p class="eyebrow">Yeni</p>
      <h2>Kamp aracı ağırlık hesaplayıcı</h2>
      <p>Araca eklediğimiz her ekipman sürüşü ve konforu etkiliyor. Ruhsatındaki ağırlıkları gir, lastikten çadıra ekipmanlarını seç; toplam ağırlığı, kalan taşıma kapasiteni ve tavan yükünü anında gör.</p>
      <a class="btn" href="/kamp-araci-agirlik-hesaplayici/">Hesaplamaya başla →</a>
    </div>
    <a href="/kamp-araci-agirlik-hesaplayici/">{img('kamp-araci-tasarla.jpg', 'Arazi lastikli, tavan çadırı ve tenteli bir kamp pikabının çizimi')}</a>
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
         active="/", alt="/en/")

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
        page(f"/kategori/{slug}/", c["title"], c["intro"][:155], body, active=f"/kategori/{slug}/", alt=cat_url(slug, "en"))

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
    {disclose(p['slug'])}
    <p class="lead">{esc(p['summary'])}</p>
  </header>
  <figure class="wrap post-cover">{img(p['image'], p['title'], eager=True)}</figure>
  <div class="wrap narrow prose">{read_body(p['file'])}</div>
  {share_box(f"/yazi/{p['slug']}/", p['title'])}
</article>
<section class="section alt"><div class="wrap">
  <h2>İlgili yazılar</h2>
  <div class="grid three">{rel_html}</div>
</div></section>
"""
        ld = {"@context": "https://schema.org", "@type": "BlogPosting", "headline": p["title"],
              "description": p["summary"], "datePublished": p["date"], "image": f"{SITE_URL}/img/{p['image']}",
              "author": {"@type": "Organization", "name": SITE_NAME}, "mainEntityOfPage": f"{SITE_URL}/yazi/{p['slug']}/"}
        enp = en_by_tr.get(p["slug"])
        page(f"/yazi/{p['slug']}/", p.get("seo_title", p["title"]), p.get("meta", p["summary"]), body, og_image=p["image"], jsonld=ld,
             alt=post_url(enp, "en") if enp else None)

    # Hakkımızda
    page("/hakkimizda/", "Adventruck Kimdir?",
         "Adventruck, şehir hayatına kısa bir mola verip doğada vakit geçirmeyi sevenlerin yol hikâyesi. Ekibimizi ve bu sitede neler bulacağınızı tanıyın.",
         (ROOT / "assets" / "hakkimizda.html").read_text(encoding="utf-8"), active="/hakkimizda/", alt="/en/about/")

    # Etkinlikler
    page("/etkinlikler/", "Etkinlikler: Adventruck Boot Sale",
         "Adventruck Boot Sale: kampçıların fazla ekipmanlarını bagajda sergileyip takas ettiği ve tanıştığı buluşma. Boot sale nedir, Aralık 2025 ve Mayıs 2026 etkinliklerinden fotoğraflar.",
         (ROOT / "assets" / "etkinlikler.html").read_text(encoding="utf-8"), og_image="bootsale-genel.jpg", active="/etkinlikler/")

    # Reklam ve iş birliği
    page("/is-birligi/", "Reklam ve İş Birliği",
         "Adventruck ile marka iş birliği: ürün deneyimi, araç ve karavan incelemesi, kamp sponsorluğu ve ortak etkinlikler. 16.000+ Instagram, 8.100+ YouTube takipçisi.",
         (ROOT / "assets" / "is-birligi.html").read_text(encoding="utf-8"), active="/is-birligi/", alt="/en/work-with-us/")

    # Lastik ve jant
    page("/lastik-ve-jant-hesaplayici/", "Lastik Ebat Hesaplama ve Jant Hesaplayıcı: Dönüşüm Tablosu",
         "Lastik ebat değişim hesaplama: yeni lastiğin çapı, inç karşılığı ve kilometre saati farkı. 4x4 lastik dönüşüm tablosu, jant çapı nasıl ölçülür, jant ET ve PCD rehberi.",
         (ROOT / "assets" / "lastik-jant.html").read_text(encoding="utf-8") + tool_more("/lastik-ve-jant-hesaplayici/", "Lastik ve Jant Hesaplayıcı"), og_image="og-lastik.jpg", active="/lastik-ve-jant-hesaplayici/")

    # Kamp hesaplayıcıları
    page("/kamp-hesaplayicilari/", "Kamp Hesaplayıcıları: Yakıt, Enerji, Hava ve Daha Fazlası",
         "Kamp planlarken işine yarayacak araçlar: yakıt maliyeti, kamp hava durumu, powerstation enerji hesabı, araç ağırlığı, lastik ve jant hesaplayıcı. Bir de kampçı testi ve temizlik oyunu.",
         (ROOT / "assets" / "hesaplayicilar.html").read_text(encoding="utf-8"), og_image="og-hesaplayicilar.jpg", active="/kamp-hesaplayicilari/")

    # Yakıt maliyeti
    page("/yakit-maliyeti-hesaplayici/", "Yakıt Maliyeti Hesaplayıcı: Kampa Kaça Gideriz?",
         "Kampa gidiş-dönüş yakıt masrafını güncel benzin, motorin ve LPG fiyatıyla hesapla. 81 ilin Opet fiyatları otomatik gelir; sonucu kamp fişi olarak ekibinle paylaş.",
         (ROOT / "assets" / "yakit-maliyeti.html").read_text(encoding="utf-8") + tool_more("/yakit-maliyeti-hesaplayici/", "Yakıt Maliyeti Hesaplayıcı"), og_image="og-yakit.jpg", active="/yakit-maliyeti-hesaplayici/")
    page("/kamp-enerji-hesaplayici/", "Kamp Enerji Hesaplayıcı: Powerstation Kaç Saat Dayanır?",
         "Buzdolabı, lamba, telefon ve drone için günlük enerji ihtiyacını hesapla. Taşınabilir güç kaynağının kaç gün yeteceğini ve kaç watt güneş paneli gerektiğini gör.",
         (ROOT / "assets" / "enerji.html").read_text(encoding="utf-8") + tool_more("/kamp-enerji-hesaplayici/", "Kamp Enerji Hesaplayıcı"), og_image="og-enerji.jpg", active="/kamp-enerji-hesaplayici/")
    page("/kamp-hava-durumu/", "Kamp Hava Durumu: Bu Hafta Sonu Kamp Olur mu?",
         "Kamp yerini ve günü seç; gece en düşük sıcaklık, rüzgâr ve yağışa göre 10 üzerinden kamp puanını, uyku tulumu önerisini gör ve ekibinle paylaş.",
         (ROOT / "assets" / "kamp-hava.html").read_text(encoding="utf-8") + tool_more("/kamp-hava-durumu/", "Bu hafta sonu kamp olur mu?"), og_image="og-hava.jpg", active="/kamp-hava-durumu/")
    page("/hangi-kampcisin/", "Sen Nasıl Bir Kampçısın? Kampçı Testi",
         "Ateş Ustası mı, Ekipman Delisi mi, Son Dakika Kampçısı mı? Dokuz soruluk kampçı testini çöz, kamp ekibindeki rolünü öğren ve sonucunu hikâyende paylaş.",
         (ROOT / "assets" / "kampci-testi.html").read_text(encoding="utf-8") + tool_more("/hangi-kampcisin/", "Sen Nasıl Bir Kampçısın?"), og_image="og-test.jpg", active="/hangi-kampcisin/")
    page("/temizlik-oyunu/", "Bulduğundan Temiz Bırak: Doğada Temizlik Oyunu",
         "Piknikçiler kalkınca arkalarında kalan çöpleri topla, geri dönüşüme at, doğayı canlandır. İki dakikalık eğlenceli bir oyun ve küçük bir hatırlatma: Kamp yerini bulduğundan temiz bırak.",
         (ROOT / "assets" / "temizlik-oyunu.html").read_text(encoding="utf-8") + tool_more("/temizlik-oyunu/", "Bulduğundan Temiz Bırak"), og_image="og-oyun.jpg", active="/temizlik-oyunu/")
    if (ROOT / "data" / "yakit-fiyatlari.json").exists():
        shutil.copy(ROOT / "data" / "yakit-fiyatlari.json", OUT / "yakit-fiyatlari.json")

    # Kamp aracını tasarla
    page("/kamp-araci-agirlik-hesaplayici/", "Kamp Aracı Ağırlık Hesaplayıcı",
         "Kamp ve offroad ekipmanları aracına kaç kilo ekliyor? Ruhsatındaki ağırlıkları gir, lastikten çadıra ekipmanları seç; toplam ağırlığı, kalan taşıma kapasitesini ve tavan yükünü hesapla.",
         (ROOT / "assets" / "arac-tasarla.html").read_text(encoding="utf-8") + tool_more("/kamp-araci-agirlik-hesaplayici/", "Kamp Aracı Ağırlık Hesaplayıcı"), og_image="og-agirlik.jpg", active="/kamp-araci-agirlik-hesaplayici/")

    # İletişim
    contact = (ROOT / "assets" / "iletisim.html").read_text(encoding="utf-8").replace("{FORM_EMAIL}", FORM_EMAIL).replace("{SITE_URL}", SITE_URL)
    page("/iletisim/", "İletişim", "Kamp ve içerikler hakkında genel sorularınız veya marka proje talepleriniz için Adventruck'a yazın.", contact, active="/iletisim/", alt="/en/contact/")
    page("/iletisim/tesekkurler/", "Mesajınız alındı", "Mesajınız Adventruck'a ulaştı.",
         '<section class="section"><div class="wrap narrow"><h1>Teşekkürler!</h1><p class="lead">Mesajınız bize ulaştı. En kısa sürede dönüş yapacağız.</p><a class="btn" href="/">Ana sayfaya dön →</a></div></section>')

    # Gizlilik
    page("/gizlilik/", "Gizlilik ve KVKK Aydınlatma Metni", "Adventruck gizlilik politikası ve 6698 sayılı KVKK kapsamında aydınlatma metni.",
         (ROOT / "assets" / "gizlilik.html").read_text(encoding="utf-8").replace("{FORM_EMAIL}", FORM_EMAIL))

    # 404
    page("/404.html", "Sayfa bulunamadı", "Aradığınız sayfa bulunamadı.",
         '<section class="section"><div class="wrap narrow"><h1>Bu rota kapalı görünüyor.</h1><p class="lead">Aradığınız sayfa taşınmış ya da hiç var olmamış olabilir.</p><a class="btn" href="/">Ana sayfaya dön →</a></div></section>')

    en_urls = build_en(posts)

    # arama dizinleri
    def _cat_title(cmap, c):
        return cmap.get(c, {}).get("title", "")
    tr_idx = [{"t": p["title"], "s": p["summary"], "u": f"/yazi/{p['slug']}/", "c": _cat_title(CATEGORIES, p["cats"][0]), "p": 1} for p in posts]
    tr_idx += [{"t": v["title"], "s": v.get("intro", ""), "u": f"/kategori/{c}/", "c": "Kategori"} for c, v in CATEGORIES.items()]
    tr_idx += [
        {"t": "Kamp Aracı Ağırlık Hesaplayıcı", "s": "Aracına taktığın ekipmanların kaç kilo eklediğini, ruhsat ve tavan yük sınırını hesapla.", "u": "/kamp-araci-agirlik-hesaplayici/", "c": "Hesaplayıcı", "k": "kantar tarti yuk kilo agirlik ekipman"},
        {"t": "Kamp Hesaplayıcıları", "s": "Yakıt, hava, enerji, ağırlık ve lastik hesaplayıcıları; kampçı testi ve temizlik oyunu bir arada.", "u": "/kamp-hesaplayicilari/", "c": "Hesaplayıcı", "k": "hesaplayici hesaplama arac araclar tool"},
        {"t": "Kamp Enerji Hesaplayıcı", "s": "Powerstation kaç saat dayanır? Buzdolabı, lamba, telefon için günlük Wh ve güneş paneli hesabı.", "u": "/kamp-enerji-hesaplayici/", "c": "Hesaplayıcı", "k": "enerji powerstation guc kaynagi ecoflow aku gunes paneli wh watt buzdolabi elektrik"},
        {"t": "Bu Hafta Sonu Kamp Olur mu?", "s": "Kamp yeri ve güne göre 10 üzerinden kamp puanı, gece sıcaklığı, rüzgâr ve uyku tulumu önerisi.", "u": "/kamp-hava-durumu/", "c": "Hesaplayıcı", "k": "hava durumu ruzgar yagmur kar sicaklik tahmin hafta sonu uyku tulumu"},
        {"t": "Sen Nasıl Bir Kampçısın?", "s": "Dokuz soruluk kampçı testi. Ateş Ustası mı, Ekipman Delisi mi?", "u": "/hangi-kampcisin/", "c": "Test", "k": "test kisilik quiz kampci tipi"},
        {"t": "Bulduğundan Temiz Bırak", "s": "Piknikçilerin bıraktığı çöpleri topladığın doğa temizlik oyunu.", "u": "/temizlik-oyunu/", "c": "Oyun", "k": "oyun cop temizlik piknik doga game"},
        {"t": "Yakıt Maliyeti Hesaplayıcı", "s": "Kampa gidiş-dönüş yakıt masrafını güncel benzin, motorin ve LPG fiyatıyla hesapla, kamp fişini paylaş.", "u": "/yakit-maliyeti-hesaplayici/", "c": "Hesaplayıcı", "k": "yakit benzin motorin mazot lpg fiyat masraf maliyet akaryakit opet tuketim"},
        {"t": "Lastik ve Jant Hesaplayıcı", "s": "Büyük lastiğe geçerken çap, yükseklik ve kilometre saati farkını; jant ET ve genişlik değişimini hesapla. A/T, M/T, R/T ve kış lastiği rehberi.", "u": "/lastik-ve-jant-hesaplayici/", "c": "Hesaplayıcı", "k": "lastik jant ebat inc offset et pcd at mt rt kis lastigi 33 35 donusum tablosu hesaplama cap olcme"},
        {"t": "Etkinlikler: Adventruck Boot Sale", "s": "Kampçıların fazla ekipmanlarını bagajda sergileyip takas ettiği buluşmalar.", "u": "/etkinlikler/", "c": "Etkinlik", "k": "bootsale takas ikinci el bulusma"},
        {"t": "Reklam ve İş Birliği", "s": "Markalar için Adventruck ile iş birliği, ürün deneyimi ve sponsorluk.", "u": "/is-birligi/", "c": "Sayfa", "k": "reklam sponsor marka"},
        {"t": "Adventruck Kimdir?", "s": "Adventruck ekibi, aracımız ve hikâyemiz.", "u": "/hakkimizda/", "c": "Sayfa"},
        {"t": "İletişim", "s": "Bize ulaşın: adventruck@gmail.com", "u": "/iletisim/", "c": "Sayfa"},
    ]
    (OUT / "search-tr.json").write_text(json.dumps(tr_idx, ensure_ascii=False), encoding="utf-8")
    trmap = {p["slug"]: p for p in posts}
    en_idx = []
    for e in EN_POSTS:
        tp = trmap.get(e["tr_slug"])
        if not tp:
            continue
        en_idx.append({"t": e["title"], "s": e["summary"], "u": f"/en/blog/{e['slug']}/", "c": _cat_title(EN_CATEGORIES, tp["cats"][0]), "p": 1})
    en_idx += [{"t": v["title"], "s": v.get("intro", ""), "u": cat_url(c, "en"), "c": "Category"} for c, v in EN_CATEGORIES.items()]
    en_idx += [
        {"t": "Work With Us", "s": "Partnerships, product experiences and sponsorship with Adventruck.", "u": "/en/work-with-us/", "c": "Page"},
        {"t": "About Us", "s": "The Adventruck crew, our vehicle and our story.", "u": "/en/about/", "c": "Page"},
        {"t": "Contact", "s": "Get in touch: adventruck@gmail.com", "u": "/en/contact/", "c": "Page"},
    ]
    (OUT / "search-en.json").write_text(json.dumps(en_idx, ensure_ascii=False), encoding="utf-8")

    # sitemap, robots, CNAME
    urls = ["/", "/hakkimizda/", "/etkinlikler/", "/is-birligi/", "/kamp-araci-agirlik-hesaplayici/", "/lastik-ve-jant-hesaplayici/", "/yakit-maliyeti-hesaplayici/", "/kamp-hesaplayicilari/", "/kamp-enerji-hesaplayici/", "/kamp-hava-durumu/", "/hangi-kampcisin/", "/temizlik-oyunu/", "/iletisim/", "/gizlilik/"] + [f"/kategori/{c}/" for c in CATEGORIES] + [f"/yazi/{p['slug']}/" for p in posts] + en_urls
    sm = "".join(f"<url><loc>{SITE_URL}{u}</loc></url>" for u in urls)
    (OUT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>', encoding="utf-8")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n", encoding="utf-8")
    (OUT / "google9e20a38b67bf4e1b.html").write_text("google-site-verification: google9e20a38b67bf4e1b.html", encoding="utf-8")
    if CUSTOM_DOMAIN:
        (OUT / "CNAME").write_text("adventruck.com\n", encoding="utf-8")
    if BASE:
        for f in OUT.rglob("*.html"):
            h = f.read_text(encoding="utf-8")
            h = re.sub(r'(href|src|action)="/(?!/)', lambda m: f'{m.group(1)}="{BASE}/', h)
            f.write_text(h, encoding="utf-8")
    (OUT / ".nojekyll").write_text("", encoding="utf-8")
    print(f"Site oluşturuldu: {len(urls)} sayfa -> {OUT}")


# Reklam / iş birliği bildirimleri (Ticari Reklam Yönetmeliği md. 23/A): TR yazı slug'ına göre
DISCLOSE = {
    "arb-base-rack-hilux": ("Bu yazıdaki ürün Tarotomotiv (Taroto Store) tarafından sağlandı.", "The product in this post was provided by Tarotomotiv (Taroto Store)."),
    "arb-donanimli-hilux-kamp": ("Bu kamptaki araç ve ARB ekipmanları Tarotomotiv (Taroto Store) tarafından sağlandı.", "The vehicle and ARB equipment at this camp were provided by Tarotomotiv (Taroto Store)."),
    "arb-swag-cadir": ("Bu yazıdaki ürün Tarotomotiv (Taroto Store) tarafından sağlandı.", "The product in this post was provided by Tarotomotiv (Taroto Store)."),
    "ironman-270-xl-tente": ("Bu yazıdaki ürün Huma Oto tarafından sağlandı.", "The product in this post was provided by Huma Oto."),
    "evo-corse-dakar-super-zero": ("Bu yazıdaki ürün Huma Oto tarafından sağlandı.", "The product in this post was provided by Huma Oto."),
    "adventruck-hilux": ("Bu yazıdaki bazı ARB ürünleri Tarotomotiv (Taroto Store), Ironman ürünleri Huma Oto tarafından sağlandı.", "Some of the ARB products in this post were provided by Tarotomotiv (Taroto Store) and the Ironman products by Huma Oto."),
    "borka-pro-offroad-kamp-romorku": ("", ""),
    "ayvalik-maden-adasi-deniz-kampi": ("Bu yazı ÇARPIŞANTÜRK ile ücretli iş birliği içerir; Cross karavan ÇARPIŞANTÜRK tarafından sağlandı.", "This post includes a paid partnership with ÇARPIŞANTÜRK; the Cross caravan was provided by ÇARPIŞANTÜRK."),
    "kampciya-hediye-rehberi": ("Bu rehberde Tarotomotiv (Taroto Store) ve Huma Oto'nun ürünlerine yer verilmiştir. Hepsiburada linkleri satış ortaklığı (Link Gelir) linkidir; bu linklerden yapılan alışverişlerden komisyon alırız.", "This guide features products from Tarotomotiv (Taroto Store) and Huma Oto. The Hepsiburada links are affiliate links; we earn a commission on purchases made through them."),
}


def disclose(slug, lang="tr"):
    if slug not in DISCLOSE:
        return ""
    text = "#Reklam #İşBirliği" if lang == "tr" else "#Ad #Partnership"
    return f'<p class="ad-label"><strong>{text}</strong></p>'


def build_en(tr_posts):
    """İngilizce sayfalar: /en/ altında."""
    tr_by_slug = {p["slug"]: p for p in tr_posts}
    merged = []
    for p in EN_POSTS:
        tr = tr_by_slug[p["tr_slug"]]
        base = {k: tr[k] for k in ("image", "card_image", "date", "cats") if k in tr}
        merged.append({**base, **p})
    order = [q["slug"] for q in tr_posts]
    posts = sorted(merged, key=lambda p: order.index(p["tr_slug"]))
    urls = ["/en/", "/en/about/", "/en/work-with-us/", "/en/contact/"]

    latest = "".join(card(p, "en") for p in [q for q in posts if "rehberler" not in q["cats"]][:3])
    home = f"""
<section class="hero">
  {img('hero.jpg', 'Toyota Hilux with a camp set up in a forest', 'hero-img', eager=True)}
  <div class="wrap hero-text">
    <p class="eyebrow light">Camping / Nature / Overland</p>
    <h1>Our Route Is Nature</h1>
    <p class="lead">Camp stories, vehicle builds and honest gear reviews from the road, from an overland crew based in Türkiye.</p>
    <div class="btns">
      <a class="btn" href="#latest">Explore the stories →</a>
      <a class="btn ghost" href="{YOUTUBE}" target="_blank" rel="noopener">Watch on YouTube {ICON_EXT}</a>
    </div>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <p class="eyebrow">Where to start?</p>
    <h2>Start wherever you're curious.</h2>
    <div class="grid four">
      <a class="tile" href="/en/category/stories/">{img('hikaye-papaz-kapak2.jpg', 'Aerial view of the turquoise water at Papaz Bay and the camp on the beach')}<span><strong>Camp & Road Stories</strong><em>Where we've been and what happened on the way →</em></span></a>
      <a class="tile" href="/en/category/gear/">{img('kategori-ekipman.jpg', 'Awning and vehicles at a campsite')}<span><strong>Gear Reviews</strong><em>The kit we use and what we learned in the field →</em></span></a>
      <a class="tile" href="/en/category/vehicles/">{img('kategori-arac.jpg', 'Camper and Adventruck cooler at a campsite')}<span><strong>Vehicles & Campers</strong><em>Our Hilux and the rigs we've reviewed →</em></span></a>
      <a class="tile" href="/en/category/guides/">{img('karli-kamp.jpg', 'Camping in a snowy forest')}<span><strong>Guides</strong><em>Off-road driving, tyre pressure, winter camping and more →</em></span></a>
    </div>
  </div>
</section>

<section class="section alt" id="latest">
  <div class="wrap">
    <h2>Latest Stories</h2>
    <div class="grid three">{latest}</div>
  </div>
</section>

<section class="section">
  <div class="wrap split">
    <div>
      <p class="eyebrow">On the road together</p>
      <h2>The Adventruck Crew</h2>
      <p>Meet the people behind the idea of camping, exploring and sharing what we learn along the way.</p>
      <a class="btn" href="/en/about/">About us →</a>
    </div>
    {img('ekip-kamp.jpg', 'The Adventruck crew chatting in camp chairs')}
  </div>
</section>

<section class="cta">
  <div class="wrap cta-row">
    <div>
      <h2>The road stories continue.</h2>
      <p>Watch our camp videos on YouTube and follow our daily updates from the road on Instagram.</p>
    </div>
    <div class="btns">
      <a class="btn" href="{YOUTUBE}" target="_blank" rel="noopener">YouTube {ICON_EXT}</a>
      <a class="btn" href="{INSTAGRAM}" target="_blank" rel="noopener">Instagram {ICON_EXT}</a>
      <a class="btn ghost" href="/en/contact/">Get in touch →</a>
    </div>
  </div>
</section>
"""
    page("/en/", "Overland Camping, Vehicle Builds and Gear Reviews",
         "Adventruck: overland camping stories from Türkiye, Toyota Hilux and camper builds, and gear reviews tested in real use.",
         home, jsonld={"@context": "https://schema.org", "@type": "WebSite", "name": SITE_NAME, "url": f"{SITE_URL}/en/", "inLanguage": "en"},
         active="/en/", lang="en", alt="/")

    for key, c in EN_CATEGORIES.items():
        items = [p for p in posts if key in p["cats"]]
        if not items:
            continue
        body = f"""
<section class="page-head"><div class="wrap">
  <p class="eyebrow light">Adventruck / Stories</p>
  <h1>{esc(c['title'])}</h1>
  <p class="lead">{esc(c['intro'])}</p>
</div></section>
<section class="section"><div class="wrap"><div class="grid three">{''.join(card(p, 'en') for p in items)}</div></div></section>
"""
        u = cat_url(key, "en")
        page(u, c["title"], c["intro"][:155], body, active=u, lang="en", alt=f"/kategori/{key}/")
        urls.append(u)

    for p in posts:
        cats = " / ".join(f'<a href="{cat_url(c, "en")}">{esc(EN_CATEGORIES[c]["title"])}</a>' for c in p["cats"])
        related = [q for q in posts if q is not p and set(q["cats"]) & set(p["cats"])][:3]
        body = f"""
<article class="post">
  <header class="wrap narrow post-head">
    <a class="back" href="{cat_url(p['cats'][0], 'en')}">← {esc(EN_CATEGORIES[p['cats'][0]]['title'])}</a>
    <p class="eyebrow">{cats}</p>
    <h1>{esc(p['title'])}</h1>
    {disclose(p['tr_slug'], 'en')}
    <p class="lead">{esc(p['summary'])}</p>
  </header>
  <figure class="wrap post-cover">{img(p['image'], p['title'], eager=True)}</figure>
  <div class="wrap narrow prose">{read_body(p['file'])}</div>
  {share_box(post_url(p, "en"), p['title'], "en")}
</article>
<section class="section alt"><div class="wrap">
  <h2>Related stories</h2>
  <div class="grid three">{''.join(card(q, 'en') for q in related)}</div>
</div></section>
"""
        u = post_url(p, "en")
        ld = {"@context": "https://schema.org", "@type": "BlogPosting", "headline": p["title"], "inLanguage": "en",
              "description": p["summary"], "datePublished": p["date"], "image": f"{SITE_URL}/img/{p['image']}",
              "author": {"@type": "Organization", "name": SITE_NAME}, "mainEntityOfPage": f"{SITE_URL}{u}"}
        tr = tr_by_slug.get(p["tr_slug"])
        page(u, p.get("seo_title", p["title"]), p.get("meta", p["summary"]), body, og_image=p["image"], jsonld=ld,
             lang="en", alt=post_url(tr) if tr else None)
        urls.append(u)

    page("/en/work-with-us/", "Work With Us",
         "Partner with Adventruck: product experiences, vehicle and caravan reviews, camp sponsorship and joint events. 16,000+ Instagram and 8,100+ YouTube followers.",
         (ROOT / "assets" / "en" / "work-with-us.html").read_text(encoding="utf-8"), active="/en/work-with-us/", lang="en", alt="/is-birligi/")
    page("/en/about/", "About Us",
         "Adventruck is the road story of people who love trading city life for time outdoors. Meet the crew and see what you'll find here.",
         (ROOT / "assets" / "en" / "about.html").read_text(encoding="utf-8"), active="/en/about/", lang="en", alt="/hakkimizda/")
    contact = (ROOT / "assets" / "en" / "contact.html").read_text(encoding="utf-8").replace("{FORM_EMAIL}", FORM_EMAIL).replace("{SITE_URL}", SITE_URL)
    page("/en/contact/", "Contact", "Questions about camping and our stories, or brand partnership requests: get in touch with Adventruck.",
         contact, active="/en/contact/", lang="en", alt="/iletisim/")
    page("/en/contact/thanks/", "Message received", "Your message has reached Adventruck.",
         '<section class="section"><div class="wrap narrow"><h1>Thank you!</h1><p class="lead">Your message has reached us. We will get back to you as soon as we can.</p><a class="btn" href="/en/">Back to home →</a></div></section>',
         lang="en")
    return urls


if __name__ == "__main__":
    build()
