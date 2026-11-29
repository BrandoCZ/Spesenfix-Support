# Spesenfix

Public pages for the Spesenfix iPhone and Mac app (travel expense reports for Germany): description, guides, calculation rules, support and FAQ, release notes, upcoming features, privacy policy and imprint. No app source code in this repository.

- Start: https://brandocz.github.io/Spesenfix-Support/ (German) and https://brandocz.github.io/Spesenfix-Support/en/ (English)
- Guide: [anleitung.html](https://brandocz.github.io/Spesenfix-Support/anleitung.html), [guide.html](https://brandocz.github.io/Spesenfix-Support/en/guide.html)
- Calculation: [berechnung.html](https://brandocz.github.io/Spesenfix-Support/berechnung.html), [calculation.html](https://brandocz.github.io/Spesenfix-Support/en/calculation.html)
- Privacy: [datenschutz.html](https://brandocz.github.io/Spesenfix-Support/datenschutz.html), [privacy.html](https://brandocz.github.io/Spesenfix-Support/en/privacy.html)
- Support: [support.html](https://brandocz.github.io/Spesenfix-Support/support.html), [en/support.html](https://brandocz.github.io/Spesenfix-Support/en/support.html)
- Ideas and bugs: [open an issue](https://github.com/BrandoCZ/Spesenfix-Support/issues/new/choose) (please no real receipts, names or amounts)

## Editing the pages

The page texts live in `src/de/` and `src/en/` (one HTML fragment per page). `python3 tools/build_site.py` builds `docs/` from them: header, menu, language switch, footer, search engine data (title, description, canonical, hreflang, Open Graph, JSON-LD), `sitemap.xml`, `robots.txt` and `404.html`. Do not edit the HTML in `docs/` by hand. Check with `af-site-check docs` before pushing. Design taken over from the NAS Player site.

Texts are licensed under CC BY 4.0, see [LICENSE.md](LICENSE.md). Security reports: [SECURITY.md](SECURITY.md).
