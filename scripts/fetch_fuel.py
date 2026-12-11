"""Opet'in il bazlı akaryakıt fiyatlarını çekip data/yakit-fiyatlari.json dosyasına yazar.

GitHub Actions'ta günde birkaç kez çalışır (.github/workflows/yakit.yml).
Veri gelmezse ya da yarısından azı gelirse eski dosyaya dokunmaz.
"""
import json
import statistics
import sys
import time
import urllib.request
from datetime import datetime, timezone, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "yakit-fiyatlari.json"
SAMPLE = ROOT / "data" / "opet-ornek-34.json"
URL = "https://api.opet.com.tr/api/fuelprices/prices?ProvinceCode={}"
HEADERS = {
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "tr-TR,tr;q=0.9",
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0 Safari/537.36",
    "Origin": "https://www.opet.com.tr",
    "Referer": "https://www.opet.com.tr/akaryakit-fiyatlari",
}
NAME_KEYS = ("productName", "ProductName", "productShortName", "name", "Name", "fuelName", "title")
PRICE_KEYS = ("amount", "Amount", "price", "Price", "value", "Value", "unitPrice")


def get(code):
    req = urllib.request.Request(URL.format(code), headers=HEADERS)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def walk(o):
    if isinstance(o, dict):
        yield o
        for v in o.values():
            yield from walk(v)
    elif isinstance(o, list):
        for v in o:
            yield from walk(v)


def num(v):
    if isinstance(v, (int, float)):
        return float(v)
    if isinstance(v, str):
        try:
            return float(v.replace(",", "."))
        except ValueError:
            return None
    return None


def category(name):
    n = name.lower().replace("ı", "i").replace("ş", "s").replace("ü", "u").replace("ğ", "g").replace("ö", "o").replace("ç", "c")
    if any(x in n for x in ("gaz yag", "fuel oil", "kalorifer", "kerosen", "gazyag")):
        return None
    if "motorin" in n or "diesel" in n or "dizel" in n:
        return "motorin"
    if "otogaz" in n or "lpg" in n:
        return "lpg"
    if ("benzin" in n or "kursunsuz" in n) and "97" not in n and "98" not in n:
        return "benzin"
    return None


def parse(data):
    by_name = {}
    for d in walk(data):
        name = next((d[k] for k in NAME_KEYS if isinstance(d.get(k), str)), None)
        price = next((num(d[k]) for k in PRICE_KEYS if k in d and num(d[k])), None)
        if name and price and 5 < price < 1000:
            by_name.setdefault(name.strip(), []).append(price)
    out = {}
    for name, prices in by_name.items():
        cat = category(name)
        if not cat:
            continue
        med = round(statistics.median(prices), 2)
        # Aynı kategoride birden fazla ürün varsa (ör. standart ve premium motorin) en ucuzu standarttır.
        if cat not in out or med < out[cat]:
            out[cat] = med
    return out


def main():
    provinces = {}
    for code in range(1, 82):
        try:
            data = get(code)
        except Exception as e:  # noqa: BLE001
            print(f"{code:02d}: hata {e}", file=sys.stderr)
            continue
        if code == 34 and not SAMPLE.exists():
            SAMPLE.parent.mkdir(exist_ok=True)
            SAMPLE.write_text(json.dumps(data, ensure_ascii=False)[:20000], encoding="utf-8")
        p = parse(data)
        if p.get("benzin") or p.get("motorin"):
            provinces[f"{code:02d}"] = p
        print(f"{code:02d}: {p}")
        time.sleep(0.4)
    if len(provinces) < 40:
        print(f"Yeterli veri yok ({len(provinces)} il). Eski dosya korunuyor.", file=sys.stderr)
        return 0
    now = datetime.now(timezone(timedelta(hours=3))).strftime("%Y-%m-%dT%H:%M:%S+03:00")
    old = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    if old.get("iller") == provinces:
        print("Fiyatlar değişmemiş.")
        return 0
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps({"guncelleme": now, "kaynak": "Opet", "iller": provinces}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"{len(provinces)} il yazıldı.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
