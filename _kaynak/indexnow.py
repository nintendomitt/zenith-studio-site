#!/usr/bin/env python3
"""Site haritasındaki adresleri IndexNow ile Bing ve Yandex'e bildirir (Google desteklemez).
Yayından sonra çalıştır:  python3 _kaynak/indexnow.py
Anahtar dosyası site kökünde: 2942b5658521604471497f22a8ee43f8.txt (silme)."""
import json, re, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KEY = "2942b5658521604471497f22a8ee43f8"
HOST = "zenithstudio.info"
urls = re.findall(r"<loc>(.*?)</loc>", (ROOT / "sitemap.xml").read_text())
body = json.dumps({"host": HOST, "key": KEY, "keyLocation": f"https://{HOST}/{KEY}.txt", "urlList": urls}).encode()
req = urllib.request.Request("https://api.indexnow.org/indexnow", data=body,
                             headers={"Content-Type": "application/json; charset=utf-8"})
try:
    with urllib.request.urlopen(req, timeout=30) as r:
        print(r.status, len(urls), "adres bildirildi")
except urllib.error.HTTPError as e:
    print(e.code, e.read()[:300])
