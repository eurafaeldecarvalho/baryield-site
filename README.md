# BarYield site

Public landing page and privacy policy for the Android app **BarYield: Linear Cut Optimizer** (`br.com.baryield.app`).

- Site (en): https://eurafaeldecarvalho.github.io/baryield-site/
- Localized: [/pt/](https://eurafaeldecarvalho.github.io/baryield-site/pt/) · [/es/](https://eurafaeldecarvalho.github.io/baryield-site/es/) · [/fr/](https://eurafaeldecarvalho.github.io/baryield-site/fr/) · [/de/](https://eurafaeldecarvalho.github.io/baryield-site/de/)
- Privacy policy (this exact URL is registered in Google Play, do not move or rename it): https://eurafaeldecarvalho.github.io/baryield-site/privacy.html
- Google Play: https://play.google.com/store/apps/details?id=br.com.baryield.app
- Contact: rafaeldecarvalho.ps@gmail.com

Static HTML/CSS, no JavaScript, no web fonts, no analytics, no backend, no secrets.

## Layout

| Path | What |
|---|---|
| `index.html`, `pt/`, `es/`, `fr/`, `de/` | Landing pages (generated, do not edit by hand) |
| `privacy.html` + `style.css` | Privacy policy (hand-written, en + pt-BR). Keep the URL stable. |
| `assets/site.css` | Landing styles (app brand tokens) |
| `assets/img/{lang}-*.webp` | Real app screenshots, status/navigation bar cropped, 540 px wide |
| `assets/badges/{lang}.png` | Official Google Play badges, unmodified copies |
| `assets/og-{lang}.png` | Open Graph / Twitter images, 1200x630 |
| `sitemap.xml`, `robots.txt` | Sitemap with hreflang alternates |
| `tools/` | Generators and checks (below) |

## Editing

1. Change copy in `tools/content.py` (one dict per language). Only facts about the app: no prices, ratings, user counts, testimonials or "best/#1".
2. `python3 tools/build_site.py` regenerates the five landing pages, `sitemap.xml` and `robots.txt`.
3. `python3 tools/check_site.py` checks HTML structure, internal links, canonical/hreflang, JSON-LD, Play links, page weight (<= 600 KB) and contrast.
4. Images: `python3 tools/make_images.py <store-assets dir> <badges dir>` rebuilds screenshots (WebP), badges and OG images. Badges come from https://play.google.com/intl/en_us/badges/ and must not be edited.

Play links carry `hl=<language>` and `referrer=utm_source=baryield-site&utm_medium=landing` (URL-encoded) so installs from the site show up in Play Console acquisition reports.

## Deploy

Merge to `main` through a pull request. The `sync-gh-pages` workflow copies `main` to the `gh-pages` branch, which GitHub Pages serves (legacy build, root).

Note: `robots.txt` is published at `/baryield-site/robots.txt`. Crawlers only read robots.txt at the host root, so submit `sitemap.xml` in Google Search Console if needed.
