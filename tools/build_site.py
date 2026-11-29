#!/usr/bin/env python3
"""Baut die Webseite in docs/ aus den Inhalten in src/<sprache>/<seite>.html.

Aufruf:  python3 tools/build_site.py
Inhalte (Text der Seiten) stehen in src/. Kopf, Menü, Sprachwahl, Fuß, Suchmaschinen-Angaben (Titel, Beschreibung,
canonical, hreflang, Open Graph, JSON-LD), sitemap.xml, robots.txt und 404.html entstehen hier, für alle Seiten gleich.
Gestaltung (style.css, nav.js) übernommen vom NAS Player (brandocz.github.io/nas-player).
"""
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC, OUT = ROOT / "src", ROOT / "docs"
BASE = "https://brandocz.github.io/Spesenfix-Support/"
APP_STORE_ID = ""            # nach dem Start im App Store eintragen: Smart App Banner, Badge und Links
PROVIDER_ID = "129591573"    # App Store Connect Provider-ID (Kampagnen-Links ?pt=…&ct=website)
GOOGLE_VERIFY = ""           # Code aus der Google Search Console (meta google-site-verification)
BING_VERIFY = ""             # Code aus den Bing Webmaster Tools (meta msvalidate.01)
TESTFLIGHT = "https://testflight.apple.com/join/7QZgz5mN"
ISSUES = "https://github.com/BrandoCZ/Spesenfix-Support/issues/new/choose"
THEME = "#0b5fd6"
LANGS = ["de", "en"]          # de im Wurzelordner, en in /en/
LANG_NAMES = {"de": "Deutsch", "en": "English"}

# Seite: Schlüssel → je Sprache (Dateiname, Titel, Beschreibung, Menüname)
PAGES = {
    "home": {
        "de": ("index.html", "Spesenfix – Reisekostenabrechnung für iPhone, iPad und Mac",
               "Reisekostenabrechnung nach deutschem Steuerrecht: Verpflegungspauschale 2026, Kilometer, Belege scannen, PDF per Mail. Ohne Konto, ohne Tracking.", "Start"),
        "en": ("index.html", "Spesenfix – travel expense reports for Germany on iPhone and Mac",
               "Travel expense reports by German tax rules: per diem 2026, mileage, scanned receipts and a PDF by mail. No account, no tracking.", "Home")},
    "guide": {
        "de": ("anleitung.html", "Anleitung: Reisekostenabrechnung mit Spesenfix",
               "Schritt für Schritt: Profil anlegen, Reise und Tage erfassen, Belege hinzufügen, PDF per Mail senden, Status, Auswertung und Aufbewahrung.", "Anleitung"),
        "en": ("guide.html", "Guide: expense reports with Spesenfix",
               "Step by step: set up the profile, record trip and days, add receipts, send the PDF by mail, status, statistics and retention.", "Guide")},
    "scan": {
        "de": ("belege-scannen.html", "Belege scannen und zuordnen – Spesenfix",
               "Belege unterwegs mit dem iPhone scannen, Betrag, Datum und Steuersatz auf dem Gerät erkennen lassen und später der Reisekostenabrechnung zuordnen.", "Belege scannen"),
        "en": ("scan-receipts.html", "Scan receipts and assign them later – Spesenfix",
               "Scan receipts with the iPhone on the road, let the device read amount, date and VAT rate, and assign them to the expense report later.", "Scan receipts")},
    "meals": {
        "de": ("bewirtung.html", "Bewirtungsbeleg abrechnen (7 % / 19 %) – Spesenfix",
               "Geschäftsessen richtig abrechnen: Anlass, Gäste, Trinkgeld, Speisen 7 % und Getränke 19 % seit 2026, 30 % nicht abzugsfähig, Bewirtungsnachweis im PDF.", "Bewirtung"),
        "en": ("business-meals.html", "Claim a business meal in Germany – Spesenfix",
               "Business meals in a German expense report: occasion, guests, tip, food at 7 % and drinks at 19 % since 2026, 30 % non-deductible, evidence page in the PDF.", "Business meals")},
    "calc": {
        "de": ("berechnung.html", "Verpflegungspauschale 2026 berechnen – Spesenfix",
               "Verpflegungspauschale 2026 (14 € / 28 €), Kürzung bei Mahlzeiten, Übernachtungspauschale 20 €, Kilometerpauschale 0,30 €, Bewirtung: Sätze, Formeln, Quellen.", "Berechnung"),
        "en": ("calculation.html", "German per diem 2026 and travel expenses – Spesenfix",
               "German per diem 2026 (14 € / 28 €), deductions for meals provided, overnight allowance, mileage 0.30 € per km, business meals: rates, formulas, sources.", "Calculation")},
    "support": {
        "de": ("support.html", "Support und häufige Fragen – Spesenfix",
               "Hilfe zu Spesenfix: Fehler melden, Wünsche einreichen, Fragen zu Daten, iCloud, Mail und Outlook, Aufbewahrung und Barrierefreiheit.", "Support"),
        "en": ("support.html", "Support and FAQ – Spesenfix",
               "Help for Spesenfix: report a bug, send a wish, questions about data, iCloud, mail and Outlook, retention and accessibility.", "Support")},
    "releases": {
        "de": ("versionen.html", "Versionen und Neuerungen – Spesenfix",
               "Was ist neu in Spesenfix? Alle Versionen der Reisekosten-App mit neuen Funktionen und Verbesserungen, von der Testphase bis zum App Store.", "Versionen"),
        "en": ("releases.html", "Releases and what is new – Spesenfix",
               "What is new in Spesenfix? Every version of the travel expense app with new features and improvements, from the beta to the App Store.", "Releases")},
    "upcoming": {
        "de": ("demnaechst.html", "Demnächst: geplante Funktionen – Spesenfix",
               "Ideen für die nächsten Versionen von Spesenfix: Auslandsreisen, Rechenweg je Tag, Scannen vom Sperrbildschirm und mehr. Eigene Wünsche willkommen.", "Demnächst"),
        "en": ("upcoming.html", "Upcoming: planned features – Spesenfix",
               "Ideas for the next versions of Spesenfix: trips abroad, the working per day, scanning from the Lock Screen and more. Your wishes are welcome.", "Upcoming")},
    "privacy": {
        "de": ("datenschutz.html", "Datenschutzerklärung – Spesenfix",
               "Datenschutz bei Spesenfix: kein Konto, kein Server des Entwicklers, keine Werbung, kein Tracking. Daten bleiben auf deinen Geräten und in deinem iCloud.", "Datenschutz"),
        "en": ("privacy.html", "Privacy Policy – Spesenfix",
               "Privacy at Spesenfix: no account, no developer server, no advertising, no tracking. Your data stays on your devices and in your own iCloud.", "Privacy")},
    "imprint": {
        "de": ("impressum.html", "Impressum – Spesenfix Reisekosten-App",
               "Impressum der App Spesenfix nach § 5 DDG: Anbieter, Kontakt, Verantwortlicher für den Inhalt und Hinweise zu Haftung und Unabhängigkeit.", "Impressum"),
        "en": ("imprint.html", "Imprint – Spesenfix travel expense app",
               "Imprint of the Spesenfix app under German law (section 5 DDG): provider, contact, person responsible for the content, liability and independence.", "Imprint")},
}
NAV = ["guide", "calc", "support", "releases", "upcoming"]
FOOT = {
    "de": [("App", ["home", "guide", "scan", "meals", "calc"]), ("Hilfe", ["support", "releases", "upcoming", ISSUES]),
           ("Rechtliches", ["privacy", "imprint"])],
    "en": [("App", ["home", "guide", "scan", "meals", "calc"]), ("Help", ["support", "releases", "upcoming", ISSUES]),
           ("Legal", ["privacy", "imprint"])],
}
T = {
    "de": dict(menu="Hauptmenü", open="Menü öffnen", lang="Sprache", pick="Sprache wählen: Deutsch", langhead="SPRACHE",
               issues="Fehler oder Wunsch melden", gh="Feedback auf GitHub", tf="TestFlight-Einladung",
               legal="Spesenfix ist eine unabhängige App und steht in keiner Verbindung zu HRS, Cytric oder einem Arbeitgeber. Keine Steuerberatung, Angaben ohne Gewähr. Texte: <a href=\"https://creativecommons.org/licenses/by/4.0/deed.de\">CC BY 4.0</a>, Dominik Kunze. Apple, iPhone, iPad, Mac, iCloud, TestFlight und App Store sind Marken der Apple Inc.",
               h1="Reisekosten&shy;abrechnung,<br>fertig in Minuten.", chars=16,
               lead="Spesenfix rechnet Verpflegungspauschale, Übernachtung und Kilometer nach deutschem Steuerrecht, liest Belege auf dem Gerät und schickt die Abrechnung als PDF. Für iPhone, iPad und Mac.",
               cta="Jetzt testen", ctasub="mit TestFlight", note="Kostenlose Testphase · Version 0.7.0",
               shots=[("01-abrechnung.jpg", "Abrechnung mit Fortschritt, Tagen und Erstattungsbetrag"), ("02-eingang.jpg", "Eingang mit gescannten Belegen")],
               pills=["Ohne Konto", "Ohne Tracking", "Belege lesen auf dem Gerät", "Sätze 2026", "iPhone, iPad und Mac"],
               cue="Weiter zu den Funktionen",
               notfound="Diese Seite gibt es nicht."),
    "en": dict(menu="Main menu", open="Open menu", lang="Language", pick="Choose language: English", langhead="LANGUAGE",
               issues="Report a bug or wish", gh="Feedback on GitHub", tf="TestFlight invitation",
               legal="Spesenfix is an independent app and is not affiliated with HRS, Cytric or any employer. Not tax advice, no guarantee. Texts: <a href=\"https://creativecommons.org/licenses/by/4.0/\">CC BY 4.0</a>, Dominik Kunze. Apple, iPhone, iPad, Mac, iCloud, TestFlight and App Store are trademarks of Apple Inc.",
               h1="Travel expenses<br>for Germany, done.", chars=18,
               lead="Spesenfix calculates per diem, overnight allowance and mileage by German tax rules, reads receipts on the device and sends the report as a PDF. For iPhone, iPad and Mac.",
               cta="Join the beta", ctasub="with TestFlight", note="Free beta · version 0.7.0",
               shots=[("01-abrechnung.jpg", "Expense report with progress, days and reimbursement"), ("02-eingang.jpg", "Inbox with scanned receipts")],
               pills=["No account", "No tracking", "Reads receipts on the device", "2026 rates", "iPhone, iPad and Mac"],
               cue="Continue to the features",
               notfound="This page does not exist."),
}
CHEVRON = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 6l6 6-6 6"/></svg>'
CHECK = '<svg width="18" height="18" viewBox="0 0 20 20" aria-hidden="true"><path d="M4.5 10.5l3.5 3.5 7.5-8" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>'
GH = '<svg width="22" height="22" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 .5C5.73.5.5 5.73.5 12c0 5.08 3.29 9.39 7.86 10.91.58.11.79-.25.79-.56v-2c-3.2.7-3.87-1.37-3.87-1.37-.52-1.33-1.28-1.69-1.28-1.69-1.05-.72.08-.7.08-.7 1.16.08 1.77 1.19 1.77 1.19 1.03 1.77 2.7 1.26 3.36.96.1-.75.4-1.26.73-1.55-2.55-.29-5.24-1.28-5.24-5.69 0-1.26.45-2.29 1.19-3.1-.12-.29-.52-1.46.11-3.05 0 0 .97-.31 3.18 1.18a11 11 0 0 1 5.79 0c2.2-1.49 3.17-1.18 3.17-1.18.63 1.59.23 2.76.11 3.05.74.81 1.18 1.84 1.18 3.1 0 4.42-2.69 5.39-5.25 5.68.41.36.78 1.06.78 2.14v3.17c0 .31.21.68.8.56A11.5 11.5 0 0 0 23.5 12C23.5 5.73 18.27.5 12 .5Z"/></svg>'
PLANE = '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 2 11 13M22 2l-7 20-4-9-9-4 20-7Z"/></svg>'


def path_of(key, lang):
    f = PAGES[key][lang][0]
    return f if lang == "de" else f"en/{f}"


def url_of(key, lang):
    p = path_of(key, lang)
    return BASE + (p[:-len("index.html")] if p.endswith("index.html") else p)


def href(from_lang, key, to_lang):
    """Relativer Link von einer Seite in from_lang auf key in to_lang."""
    target = path_of(key, to_lang)
    return ("../" + target) if from_lang != "de" else target


def esc(s):
    return html.escape(s, quote=True)


def app_link():
    return f"https://apps.apple.com/app/apple-store/id{APP_STORE_ID}?pt={PROVIDER_ID}&amp;ct=website&amp;mt=8"


def head(key, lang, extra=""):
    f, title, desc, _ = PAGES[key][lang]
    up = "../" if lang != "de" else ""
    alts = "".join(f'<link rel="alternate" hreflang="{l}" href="{url_of(key, l)}">' for l in LANGS)
    alts += f'<link rel="alternate" hreflang="x-default" href="{url_of(key, "de")}">'
    metas = ""
    if APP_STORE_ID:
        metas += f'<meta name="apple-itunes-app" content="app-id={APP_STORE_ID}">'
    if GOOGLE_VERIFY and key == "home" and lang == "de":
        metas += f'<meta name="google-site-verification" content="{GOOGLE_VERIFY}">'
    if BING_VERIFY and key == "home" and lang == "de":
        metas += f'<meta name="msvalidate.01" content="{BING_VERIFY}">'
    og = (f'<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}">'
          f'<meta property="og:type" content="website"><meta property="og:url" content="{url_of(key, lang)}">'
          f'<meta property="og:site_name" content="Spesenfix"><meta property="og:locale" content="{"de_DE" if lang == "de" else "en_US"}">'
          f'<meta property="og:image" content="{BASE}og-icon.png"><meta name="twitter:card" content="summary">')
    return (f'<!doctype html>\n<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">'
            f'<meta name="theme-color" content="{THEME}">\n<title>{esc(title)}</title><meta name="description" content="{esc(desc)}">'
            f'<link rel="stylesheet" href="{up}style.css"><link rel="icon" type="image/png" href="{up}favicon.png"><link rel="apple-touch-icon" href="{up}apple-touch-icon.png">'
            f'<link rel="canonical" href="{url_of(key, lang)}">{alts}{metas}{og}{extra}</head>\n')


def header(key, lang, home=False):
    t = T[lang]
    up = "../" if lang != "de" else ""
    cur = lambda k: ' aria-current="page"' if k == key else ""
    links = "".join(f'<li><a href="{href(lang, k, lang)}"{cur(k)}>{PAGES[k][lang][3]}</a></li>' for k in NAV)
    panel = "".join(f'<li><a href="{href(lang, k, lang)}"{cur(k)}>{PAGES[k][lang][3]}{CHEVRON}</a></li>' for k in NAV)
    def lang_a(l, label):
        c = ' aria-current="true"' if l == lang else ""
        return f'<a href="{href(lang, key, l)}" hreflang="{l}" lang="{l}"{c}>{label}</a>'
    inline = "".join(f"<li>{lang_a(l, l.upper())}</li>" for l in LANGS)
    pop = "".join(f'<li>{lang_a(l, LANG_NAMES[l] + "<span class=\"code\">" + l.upper() + "</span>")}</li>' for l in LANGS)
    return (f'<body><div class="heroband {"homeA" if home else "slim"}"><div class="hero-inner">\n'
            f'<header class="sitehead"><a class="brand" href="{href(lang, "home", lang)}"><img src="{up}apple-touch-icon.png" width="40" height="40" alt=""><span>Spesenfix</span></a>\n'
            f'<nav class="mainnav" aria-label="{t["menu"]}"><ul class="navlinks">{links}</ul>'
            f'<ul class="lang-inline" aria-label="{t["lang"]}">{inline}</ul>'
            f'<details class="lang-pop"><summary aria-label="{t["pick"]}">{lang.upper()}</summary><ul>{pop}</ul></details>'
            f'<details class="menu-pop"><summary aria-label="{t["open"]}"><svg class="iconopen" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg><svg class="iconclose" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg></summary>'
            f'<div class="menu-panel"><ul class="links">{panel}</ul><p class="langhead">{t["langhead"]}</p><ul class="chips">{inline}</ul></div></details></nav></header>\n')


def hero(lang):
    t = T[lang]
    up = "../" if lang != "de" else ""
    if APP_STORE_ID:
        cta = f'<a class="appbadge" href="{app_link()}"><img src="{up}badges/app-store-black-{lang}.svg" height="56" alt="App Store"></a>'
    else:
        cta = f'<a class="tfbutton" href="{TESTFLIGHT}">{PLANE}<span><strong>{t["cta"]}</strong><small>{t["ctasub"]}</small></span></a>'
    imgs = []
    for i, (f, alt) in enumerate(t["shots"]):
        extra = ' fetchpriority="high"' if i == 0 else ""
        imgs.append(f'<img src="{up}screens/{lang}/{f}" width="600" height="1305" alt="{esc(alt)}"{extra} decoding="async">')
    pills = "".join(f"<li>{CHECK}{p}</li>" for p in t["pills"])
    return (f'<section class="herogrid" aria-labelledby="hero-title"><div class="herotext" style="--chars:{t["chars"]}"><h1 id="hero-title">{t["h1"]}</h1>'
            f'<p class="lead">{t["lead"]}</p><p class="getit">{cta}<span class="note">{t["note"]}</span></p></div>'
            f'<div class="heroshots">{"".join(imgs)}</div></section></div>\n'
            f'<div class="herostrip"><ul class="pills">{pills}</ul><a class="scrollcue" href="#features" aria-label="{t["cue"]}"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 5v14M6 13l6 6 6-6"/></svg></a></div></div>\n')


def footer(lang):
    t = T[lang]
    groups = ""
    for name, keys in FOOT[lang]:
        items = ""
        for k in keys:
            if k.startswith("http"):
                items += f'<li><a href="{k}">{t["issues"]}</a></li>'
            else:
                items += f'<li><a href="{href(lang, k, lang)}">{PAGES[k][lang][3]}</a></li>'
        groups += f'<details class="fg"><summary>{name}</summary><ul>{items}</ul></details>'
    icons = f'<a href="{TESTFLIGHT}" aria-label="{t["tf"]}">{PLANE}</a><a href="{ISSUES}" aria-label="{t["gh"]}">{GH}</a>'
    up = "../" if lang != "de" else ""
    return (f'<footer class="sitefoot"><div class="foot-top"><div class="foot-in">{groups}</div></div><div class="foot-bottom"><div class="foot-in">'
            f'<div class="foot-row"><span>© 2026 Spesenfix</span><span class="foot-icons">{icons}</span></div><hr><p class="foot-legal">{t["legal"]}</p></div></div></footer>'
            f'<script src="{up}nav.js" defer></script></body></html>\n')


def jsonld_app(lang):
    d = {"@context": "https://schema.org", "@type": "SoftwareApplication", "name": "Spesenfix",
         "applicationCategory": "FinanceApplication", "operatingSystem": "iOS, iPadOS, macOS",
         "description": PAGES["home"][lang][2], "inLanguage": lang, "url": url_of("home", lang),
         "softwareVersion": "0.7.0", "image": BASE + "og-icon.png",
         "offers": {"@type": "Offer", "price": "0", "priceCurrency": "EUR"},
         "author": {"@type": "Person", "name": "Dominik Kunze"}}
    if APP_STORE_ID:
        d["downloadUrl"] = d["installUrl"] = f"https://apps.apple.com/app/id{APP_STORE_ID}"
    return f'<script type="application/ld+json">{json.dumps(d, ensure_ascii=False)}</script>'


def strip_tags(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", s))).strip()


def jsonld_faq(body):
    part = body.rsplit("<h2>", 1)[-1]
    qa = re.findall(r"<h3>(.*?)</h3>\s*<p>(.*?)</p>", part, re.S)
    d = {"@context": "https://schema.org", "@type": "FAQPage",
         "mainEntity": [{"@type": "Question", "name": strip_tags(q),
                         "acceptedAnswer": {"@type": "Answer", "text": strip_tags(a)}} for q, a in qa]}
    return f'<script type="application/ld+json">{json.dumps(d, ensure_ascii=False)}</script>'


def build_page(key, lang):
    body = (SRC / lang / f"{key}.html").read_text(encoding="utf-8")
    up = "../" if lang != "de" else ""
    if key == "home":
        extra = jsonld_app(lang) + f'<link rel="preload" as="image" href="{up}screens/{lang}/{T[lang]["shots"][0][0]}" fetchpriority="high">'
        out = head(key, lang, extra) + header(key, lang, home=True) + hero(lang) + f'<main class="home">\n{body}</main>' + footer(lang)
    else:
        extra = jsonld_faq(body) if key == "support" else ""
        out = head(key, lang, extra) + header(key, lang) + '</div></div>\n' + f'<main>\n{body}</main>' + footer(lang)
    target = OUT / path_of(key, lang)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(out, encoding="utf-8")
    return target


def build_404():
    names = " · ".join(T[l]["notfound"] for l in ["en", "de"])
    links = " · ".join(f'<a href="/Spesenfix-Support/{path_of("home", l)}">{LANG_NAMES[l]}</a>' for l in ["de", "en"])
    (OUT / "404.html").write_text(
        '<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">\n'
        '<title>404 – Spesenfix</title><meta name="description" content="Page not found. Seite nicht gefunden. Spesenfix, travel expense reports for Germany on iPhone and Mac."><meta name="robots" content="noindex">'
        '<link rel="stylesheet" href="/Spesenfix-Support/style.css"><link rel="icon" type="image/png" href="/Spesenfix-Support/favicon.png"></head>\n'
        '<body><main class="notfound"><img class="appicon" src="/Spesenfix-Support/apple-touch-icon.png" width="96" height="96" alt="Spesenfix">'
        f'<h1>404</h1><p>{names}</p><p>{links}</p></main></body></html>\n', encoding="utf-8")


def main():
    built = [build_page(k, l) for l in LANGS for k in PAGES]
    build_404()
    urls = "".join(f'  <url><loc>{url_of(k, l)}</loc>'
                   + "".join(f'<xhtml:link rel="alternate" hreflang="{a}" href="{url_of(k, a)}"/>' for a in LANGS)
                   + "</url>\n" for l in LANGS for k in PAGES)
    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
                                     'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + urls + "</urlset>\n", encoding="utf-8")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {BASE}sitemap.xml\n", encoding="utf-8")
    print(f"{len(built)} Seiten, 404.html, sitemap.xml, robots.txt in {OUT}")


if __name__ == "__main__":
    main()
