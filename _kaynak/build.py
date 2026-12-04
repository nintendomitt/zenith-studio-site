#!/usr/bin/env python3
"""Zénith Studio sitesini derler.

Sayfa gövdeleri _kaynak/sayfalar/*.html içinde; üst menü, alt bilgi ve <head>
burada. Çalıştır:  python3 _kaynak/build.py   (website klasöründen ya da her yerden)
Çıktı: website/index.html, dersler.html, ekip.html, fiyatlar.html, iletisim.html

İşletme bilgisi değişirse (telefon, saat, adres) yalnız BILGI sözlüğünü düzelt.
Domain bağlanınca SITE_URL'i yaz ve yeniden derle (canonical, og:url, sitemap).
"""
from pathlib import Path
import re, json

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "_kaynak" / "sayfalar"

SITE_URL = ""  # ör. "https://zenithstudio.com.tr" — domain bağlanınca doldur

BILGI = {
    "ad": "Zénith Studio",
    "telefon": "0534 840 24 90",
    "tel_link": "+905348402490",
    "wa": "905348402490",
    "instagram": "https://www.instagram.com/zenithstudio88/",
    "insta_ad": "@zenithstudio88",
    "adres_1": "Maltepe Mah., Mithatpaşa Cd. No:197",
    "adres_2": "Kat 1, Daire 4 · 35310 Güzelbahçe / İzmir",
    "harita": "https://www.google.com/maps/place/Zenith+Studio/@38.3799316,26.9073849,17z/data=!4m6!3m5!1s0x14bbc368dcc3b325:0x21e84dcfd80ed86a!8m2!3d38.3799316!4d26.9073849",
    "yorumlar": "https://www.google.com/maps/place/Zenith+Studio/@38.3799316,26.9073849,17z/data=!4m8!3m7!1s0x14bbc368dcc3b325:0x21e84dcfd80ed86a!8m2!3d38.3799316!4d26.9073849!9m1!1b1",
    "puan": "4,8",
    "yorum_sayisi": "34",
}
WA_MSG = "Merhaba Zénith Studio, web sitenizden yazıyorum. Dersler ve paketler hakkında bilgi almak istiyorum."

# Fiyatlar (KDV hariç). Değişince yalnız burayı düzelt: fiyat sayfası, SSS,
# şema ve llms.txt buradan üretilir.  (ad, toplam ₺, ders sayısı)
FIYAT = {
    "grup": [("Tek ders", 1000, 1), ("8 ders", 6000, 8), ("10 ders", 7250, 10)],
    "birebir": [("Tek ders", 1500, 1), ("8 ders", 9000, 8), ("10 ders", 11000, 10)],
}
EKIP = ["Ecem", "Gizem", "Elif"]  # hepsi "Eğitmen"
DERSLER = ["Reformer pilates", "Mat pilates", "Hamile pilatesi", "Fonksiyonel antrenman"]

PAGES = [
    # dosya, menü adı, <title>, açıklama
    ("index.html", None,
     "Güzelbahçe Pilates Stüdyosu · Zénith Studio",
     "Güzelbahçe'de reformer pilates, mat pilates, hamile pilatesi ve fonksiyonel antrenman. Grupta en fazla 3 kişi ya da birebir ders; randevu uygulamadan."),
    ("dersler.html", "Dersler",
     "Güzelbahçe Pilates Dersleri: Reformer, Mat, Hamile · Zénith Studio",
     "Güzelbahçe'deki Zénith Studio'da reformer pilates, mat pilates, birebir hamile pilatesi ve fonksiyonel antrenman. Grupta en fazla 3 kişi."),
    ("ekip.html", "Ekip",
     "Eğitmenlerimiz ve Stüdyomuz · Zénith Studio Güzelbahçe",
     "Zénith Studio eğitmenleri Ecem, Gizem ve Elif. Güzelbahçe'de gün ışığı alan, ferah ve temiz bir pilates stüdyosu."),
    ("fiyatlar.html", "Fiyatlar",
     "Güzelbahçe Pilates Fiyatları: Grup ve Birebir · Zénith Studio",
     "Zénith Studio fiyatları: grup tek ders {grup_tek}, birebir tek ders {birebir_tek}; 8 ve 10 derslik paketler. Fiyatlara KDV dahil değildir."),
    ("iletisim.html", "İletişim",
     "İletişim ve Yol Tarifi · Zénith Studio Güzelbahçe",
     "Zénith Studio adres, telefon, WhatsApp ve çalışma saatleri: Mithatpaşa Cd. No:197, Kat 1 Daire 4, Güzelbahçe / İzmir."),
]


def tl(n):
    return f"{n:,}".replace(",", ".") + " ₺"


def fiyat_alanlari():
    """Sayfalardaki {{...}} fiyat yer tutucuları."""
    out = {}
    for tur, satirlar in FIYAT.items():
        out[f"{tur}_tek"] = tl(satirlar[0][1])
        rows = []
        for ad, top, adet in satirlar:
            alt = f"<small>Ders başı {tl(round(top / adet))}</small>" if adet > 1 else ""
            rows.append(f"          <tr><td>{ad}{alt}</td><td>{tl(top)}</td></tr>")
        out[f"fiyat_{tur}"] = "\n".join(rows).lstrip()
    return out

ICON = {
    "wa": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2Zm0 18.2a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2Zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.2-.4.6-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.7 11.8 11.8 0 0 0 4.5 4c1.7.7 2.3.8 3.2.6.5-.1 1.5-.6 1.7-1.2.2-.6.2-1.1.2-1.2-.1-.1-.3-.2-.5-.3Z"/></svg>',
    "ig": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="1.6" d="M7 3h10a4 4 0 0 1 4 4v10a4 4 0 0 1-4 4H7a4 4 0 0 1-4-4V7a4 4 0 0 1 4-4Z"/><circle cx="12" cy="12" r="4" fill="none" stroke="currentColor" stroke-width="1.6"/><circle cx="17.4" cy="6.6" r="1.1" fill="currentColor"/></svg>',
    "tel": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" d="M5 3h3.5l1.7 4.3-2.2 1.4a11 11 0 0 0 7.3 7.3l1.4-2.2L21 15.5V19a2 2 0 0 1-2 2A16 16 0 0 1 3 5a2 2 0 0 1 2-2Z"/></svg>',
    "pin": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="1.6" d="M12 21s-7-6.1-7-11.5a7 7 0 1 1 14 0C19 14.9 12 21 12 21Z"/><circle cx="12" cy="9.5" r="2.5" fill="none" stroke="currentColor" stroke-width="1.6"/></svg>',
    "clock": '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M12 7v5l3 2" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg>',
    "arrow": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14m-5-5 5 5-5 5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    "app": '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="6" y="2.5" width="12" height="19" rx="3" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M10.5 18.5h3" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg>',
}

LOGO = (ROOT / "assets" / "logo.svg").read_text()
LOGO = re.sub(r"<\?xml[^>]*>\s*", "", LOGO)


def wa_link(msg=WA_MSG):
    from urllib.parse import quote
    return f"https://wa.me/{BILGI['wa']}?text={quote(msg)}"


def head(fname, title, desc):
    canon = f"{SITE_URL}/{'' if fname == 'index.html' else fname}" if SITE_URL else ""
    og_img = f"{SITE_URL}/assets/img/og.jpg" if SITE_URL else "assets/img/og.jpg"
    extra = f'\n  <link rel="canonical" href="{canon}">\n  <meta property="og:url" content="{canon}">' if canon else ""
    return f"""<!DOCTYPE html>
<html lang="tr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <meta name="description" content="{desc}">
  <meta name="theme-color" content="#F5F3EC">
  <meta property="og:type" content="website">
  <meta property="og:locale" content="tr_TR">
  <meta property="og:site_name" content="Zénith Studio">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{desc}">
  <meta property="og:image" content="{og_img}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="geo.region" content="TR-35">
  <meta name="geo.placename" content="Güzelbahçe, İzmir">
  <meta name="geo.position" content="{LAT};{LNG}">
  <meta name="ICBM" content="{LAT}, {LNG}">{extra}
  <link rel="icon" type="image/png" sizes="32x32" href="assets/icons/favicon-32.png">
  <link rel="apple-touch-icon" href="assets/icons/apple-touch-icon.png">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Poppins:wght@300;400;500;600&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="assets/css/site.css?v=1">
</head>"""


def nav_link(fname, current):
    for f, name, *_ in PAGES:
        if f == fname:
            cur = ' aria-current="page"' if f == current else ""
            return f'<a href="{f}"{cur}>{name}</a>'
    raise KeyError(fname)


def header(current):
    return f"""<body>
<a class="sr-only" href="#icerik">İçeriğe geç</a>
<header class="site-header">
  <nav class="wrap nav" aria-label="Ana menü">
    <ul class="nav__links">
      <li>{nav_link("dersler.html", current)}</li>
      <li>{nav_link("ekip.html", current)}</li>
      <li>{nav_link("fiyatlar.html", current)}</li>
    </ul>
    <a class="brand" href="index.html" aria-label="Zénith Studio ana sayfa">{LOGO}</a>
    <ul class="nav__links nav__links--right">
      <li>{nav_link("iletisim.html", current)}</li>
      <li><a class="btn btn--lime" href="{wa_link()}" target="_blank" rel="noopener">Ders al</a></li>
    </ul>
    <button class="menu-btn" type="button" aria-label="Menüyü aç" aria-expanded="false" aria-controls="mobil-menu"><span></span></button>
  </nav>
</header>
<div class="mobile-menu" id="mobil-menu">
  <a href="index.html"{' aria-current="page"' if current == "index.html" else ""}>Ana sayfa</a>
  {nav_link("dersler.html", current)}
  {nav_link("ekip.html", current)}
  {nav_link("fiyatlar.html", current)}
  {nav_link("iletisim.html", current)}
  <a class="btn btn--lime" href="{wa_link()}" target="_blank" rel="noopener">{ICON['wa']} Ders al</a>
  <p class="mobile-menu__meta">{BILGI['adres_1']}<br>{BILGI['telefon']}</p>
</div>
<main id="icerik">"""


def footer():
    return f"""</main>
<footer class="site-footer">
  <div class="wrap footer-grid">
    <div>
      <a class="footer-brand" href="index.html" aria-label="Zénith Studio ana sayfa">{LOGO}</a>
      <p class="muted">Güzelbahçe'de reformer, mat, hamile pilatesi ve fonksiyonel antrenman.</p>
      <div class="socials">
        <a href="{BILGI['instagram']}" target="_blank" rel="noopener" aria-label="Instagram">{ICON['ig']}</a>
        <a href="{wa_link()}" target="_blank" rel="noopener" aria-label="WhatsApp">{ICON['wa']}</a>
        <a href="tel:{BILGI['tel_link']}" aria-label="Telefon">{ICON['tel']}</a>
      </div>
    </div>
    <div>
      <h4>Adres</h4>
      <p>{BILGI['adres_1']}<br>{BILGI['adres_2']}</p>
      <p><a href="{BILGI['harita']}" target="_blank" rel="noopener">Yol tarifi al →</a></p>
    </div>
    <div>
      <h4>Saatler</h4>
      <ul>
        <li>Pazartesi – Cuma · 08:00–21:00</li>
        <li>Cumartesi · 10:00–17:00</li>
        <li>Pazar · Kapalı</li>
      </ul>
    </div>
    <div>
      <h4>Sayfalar</h4>
      <ul>
        <li><a href="dersler.html">Dersler</a></li>
        <li><a href="ekip.html">Ekip ve stüdyo</a></li>
        <li><a href="fiyatlar.html">Fiyatlar</a></li>
        <li><a href="iletisim.html">İletişim</a></li>
      </ul>
    </div>
  </div>
  <div class="wrap footer-big" aria-hidden="true">Zénith <em>studio.</em></div>
  <div class="wrap footer-bottom">
    <span>© <span data-year>2026</span> Zénith Studio · Güzelbahçe / İzmir</span>
    <span>{BILGI['telefon']} · {BILGI['insta_ad']}</span>
  </div>
</footer>
<a class="wa-float" href="{wa_link()}" target="_blank" rel="noopener" aria-label="WhatsApp'tan yaz">{ICON['wa']}</a>
<script src="assets/js/site.js?v=1" defer></script>
</body>
</html>
"""


LAT, LNG = 38.3799316, 26.9073849
MAPS_CID = int("21e84dcfd80ed86a", 16)  # Google Haritalar kaydı
SAATLER = [  # (gün adları, schema günleri, açılış, kapanış)
    ("Pazartesi – Cuma", ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"], "08:00", "21:00"),
    ("Cumartesi", ["Saturday"], "10:00", "17:00"),
]


def mutlak(yol=""):
    return f"{SITE_URL}/{yol}" if SITE_URL else yol


def studyo():
    """Bütün sayfalarda aynı işletme kaydı (yerel SEO ve yapay zekâ aramaları için)."""
    teklifler = []
    for tur, satirlar in FIYAT.items():
        hizmet = "Grup ders (en fazla 3 kişi)" if tur == "grup" else "Birebir ders (hamile pilatesi dahil)"
        for ad, top, adet in satirlar:
            teklifler.append({
                "@type": "Offer",
                "name": f"{hizmet} · {ad}",
                "itemOffered": {"@type": "Service", "name": hizmet},
                "price": top, "priceCurrency": "TRY",
                "priceSpecification": {"@type": "UnitPriceSpecification", "price": top,
                                       "priceCurrency": "TRY", "valueAddedTaxIncluded": False},
            })
    d = {
        "@type": "ExerciseGym",
        "@id": mutlak("#studyo"),
        "name": "Zénith Studio",
        "alternateName": ["Zenith Studio", "Zenith Studio Güzelbahçe"],
        "description": "Güzelbahçe'de pilates stüdyosu: reformer pilates, mat pilates, birebir hamile pilatesi ve fonksiyonel antrenman. Grup derslerinde en fazla 3 kişi; randevular stüdyonun uygulamasından.",
        "telephone": "+90 534 840 24 90",
        "image": mutlak("assets/img/og.jpg"),
        "logo": mutlak("assets/icons/icon-512.png"),
        "priceRange": "₺₺",
        "currenciesAccepted": "TRY",
        "address": {
            "@type": "PostalAddress",
            "streetAddress": "Maltepe Mah., Mithatpaşa Cd. No:197, Kat 1 Daire 4",
            "addressLocality": "Güzelbahçe",
            "addressRegion": "İzmir",
            "postalCode": "35310",
            "addressCountry": "TR",
        },
        "geo": {"@type": "GeoCoordinates", "latitude": LAT, "longitude": LNG},
        "areaServed": [{"@type": "AdministrativeArea", "name": "Güzelbahçe"},
                       {"@type": "City", "name": "İzmir"}],
        "openingHoursSpecification": [
            {"@type": "OpeningHoursSpecification", "dayOfWeek": g, "opens": a, "closes": k}
            for _, g, a, k in SAATLER
        ],
        "knowsAbout": DERSLER,
        "employee": [{"@type": "Person", "name": ad, "jobTitle": "Eğitmen"} for ad in EKIP],
        "hasOfferCatalog": {"@type": "OfferCatalog", "name": "Ders paketleri (KDV hariç)",
                            "itemListElement": teklifler},
        "sameAs": [BILGI["instagram"], f"https://maps.google.com/?cid={MAPS_CID}"],
        "hasMap": BILGI["harita"],
    }
    if SITE_URL:
        d["url"] = SITE_URL + "/"
    return d


def sss(body):
    """Sayfadaki <details> sorularından FAQPage."""
    temiz = lambda s: re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", s)).strip()
    soru = re.findall(r"<details[^>]*>\s*<summary>(.*?)</summary>\s*<p>(.*?)</p>", body, re.S)
    if not soru:
        return None
    return {"@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": temiz(q),
         "acceptedAnswer": {"@type": "Answer", "text": temiz(a)}} for q, a in soru]}


def schema(fname, title, desc, body):
    sayfa_url = mutlak("" if fname == "index.html" else fname)
    graf = [studyo()]
    sayfa = {"@type": "WebPage", "name": title, "description": desc, "inLanguage": "tr-TR",
             "about": {"@id": mutlak("#studyo")}}
    if SITE_URL:
        sayfa["url"] = sayfa_url
        sayfa["@id"] = sayfa_url
        if fname != "index.html":
            ad = next(n for f, n, *_ in PAGES if f == fname)
            sayfa["breadcrumb"] = {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Ana sayfa", "item": SITE_URL + "/"},
                {"@type": "ListItem", "position": 2, "name": ad, "item": sayfa_url}]}
    graf.append(sayfa)
    if fname == "index.html":
        graf.append({"@type": "WebSite", "name": "Zénith Studio", "inLanguage": "tr-TR",
                     **({"url": SITE_URL + "/"} if SITE_URL else {})})
    faq = sss(body)
    if faq:
        graf.append(faq)
    data = {"@context": "https://schema.org", "@graph": graf}
    return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False) + "</script>"


def llms_txt():
    """Yapay zekâ asistanları için kısa, doğru bilgi özeti (llms.txt)."""
    satir = lambda tur: "; ".join(
        f"{ad} {tl(top)}" + (f" (ders başı {tl(round(top / adet))})" if adet > 1 else "")
        for ad, top, adet in FIYAT[tur])
    saat = "; ".join(f"{g} {a}–{k}" for g, _, a, k in SAATLER) + "; Pazar kapalı"
    link = lambda f, ad: f"- [{ad}]({mutlak(f) or f})"
    return f"""# Zénith Studio (Zenith Studio)

> Güzelbahçe / İzmir'de pilates stüdyosu. Reformer pilates, mat pilates, birebir hamile pilatesi ve fonksiyonel antrenman. Grup derslerinde en fazla 3 kişi; birebir ders de var. Randevular stüdyonun uygulamasından, alınan pakete göre.

## Temel bilgiler
- Adres: {BILGI['adres_1']}, {BILGI['adres_2'].replace(' · ', ', ')}
- Telefon ve WhatsApp: {BILGI['telefon']}
- Instagram: {BILGI['insta_ad']} ({BILGI['instagram']})
- Çalışma saatleri: {saat}
- Google Haritalar: {BILGI['harita']}
- Eğitmenler: {", ".join(EKIP)}

## Dersler
{chr(10).join("- " + d for d in DERSLER)}
- Hamile pilatesi yalnız birebir verilir; başlamadan önce doktor onayı istenir.

## Fiyatlar (KDV hariç, Türk lirası)
- Grup (en fazla 3 kişi): {satir('grup')}
- Birebir: {satir('birebir')}
- Deneme dersi yoktur; paket almadan tek ders satın alınabilir.
- MultiSport kartı geçerli değildir. Meditopia Wellness Pass üyeliği grup derslerinde geçerlidir. Bowliva'da Zénith üyelerine %10 indirim vardır.

## Sayfalar
{link("index.html", "Ana sayfa")}
{link("dersler.html", "Dersler")}
{link("ekip.html", "Eğitmenler ve stüdyo")}
{link("fiyatlar.html", "Fiyatlar")}
{link("iletisim.html", "İletişim ve yol tarifi")}
"""


def render(body):
    # {{anahtar}} yer tutucuları
    fiyat = fiyat_alanlari()
    def rep(m):
        k = m.group(1)
        if k == "wa_link":
            return wa_link()
        if k.startswith("icon_"):
            return ICON[k[5:]]
        if k in fiyat:
            return fiyat[k]
        return BILGI[k]
    return re.sub(r"\{\{(\w+)\}\}", rep, body)


def main():
    from datetime import date
    fiyat = fiyat_alanlari()
    for fname, _, title, desc in PAGES:
        desc = desc.format(**fiyat)
        body = render((SRC / fname).read_text())
        html = head(fname, title, desc) + "\n" + header(fname) + "\n" + body + "\n" + footer()
        html = html.replace("</head>", "  " + schema(fname, title, desc, body) + "\n</head>", 1)
        (ROOT / fname).write_text(html)
        print("yazıldı:", fname, f"{len(html)//1024} KB")
    (ROOT / "llms.txt").write_text(llms_txt())
    # robots + sitemap
    robots = "User-agent: *\nAllow: /\n" + (f"\nSitemap: {SITE_URL}/sitemap.xml\n" if SITE_URL else "")
    (ROOT / "robots.txt").write_text(robots)
    if SITE_URL:
        bugun = date.today().isoformat()
        urls = "".join(f"  <url><loc>{SITE_URL}/{'' if f == 'index.html' else f}</loc><lastmod>{bugun}</lastmod></url>\n" for f, *_ in PAGES)
        (ROOT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n')


if __name__ == "__main__":
    main()
