"""Generate the localized landing pages, sitemap.xml and robots.txt.

Usage (from the repo root):  python3 tools/build_site.py
Content lives in tools/content.py (one dict per language). Only facts from the
app brief go there: no prices, ratings, user counts or testimonials.
"""
import html
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from content import CONTENT, LANGS  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://eurafaeldecarvalho.github.io/baryield-site/"
PKG = "br.com.baryield.app"
EMAIL = "rafaeldecarvalho.ps@gmail.com"
REFERRER = "utm_source%3Dbaryield-site%26utm_medium%3Dlanding"
LASTMOD = "2026-12-06"
BAR = [(24, "p1"), (24, "p1"), (20, "p2"), (20, "p2"), (11.6, "p3"), (9, "p4"), (9, "p4")]


def url(lang):
    return BASE if lang == "en" else f"{BASE}{lang}/"


def play(lang):
    hl = CONTENT[lang]["hl"]
    return f"https://play.google.com/store/apps/details?id={PKG}&hl={hl}&referrer={REFERRER}"


def e(s):
    return html.escape(s, quote=True)


def badge(lang, rel, c):
    cls = "badge padded" if lang == "en" else "badge"
    return (
        f'<a class="{cls}" href="{e(play(lang))}">'
        f'<img src="{rel}assets/badges/{lang}.png" width="646" height="250" alt="{e(c["badge_alt"])}"></a>'
    )


def shot(lang, rel, name, alt, eager=False):
    load = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    return (
        f'<figure class="phone"><img src="{rel}assets/img/{lang}-{name}.webp" width="540" height="1101" '
        f'{load} alt="{e(alt)}"></figure>'
    )


def jsonld(lang, c):
    data = {
        "@context": "https://schema.org",
        "@type": "SoftwareApplication",
        "name": "BarYield",
        "alternateName": c["app_title"],
        "description": c["meta_description"],
        "url": url(lang),
        "operatingSystem": "Android",
        "applicationCategory": "BusinessApplication",
        "applicationSubCategory": c["subcategory"],
        "inLanguage": c["bcp47"],
        "image": f"{BASE}assets/og-{lang}.png",
        "screenshot": f"{BASE}assets/img/{lang}-result.webp",
        "downloadUrl": f"https://play.google.com/store/apps/details?id={PKG}",
        "installUrl": f"https://play.google.com/store/apps/details?id={PKG}",
        "author": {"@type": "Person", "name": "Rafael de Carvalho", "email": EMAIL},
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD", "category": "free"},
        "featureList": c["feature_list"],
    }
    return json.dumps(data, ensure_ascii=False, indent=1).replace("</", "<\\/")


def page(lang):
    c = CONTENT[lang]
    rel = "" if lang == "en" else "../"
    alternates = "\n".join(
        f'<link rel="alternate" hreflang="{CONTENT[l]["hreflang"]}" href="{url(l)}">' for l in LANGS
    ) + f'\n<link rel="alternate" hreflang="x-default" href="{BASE}">'
    og_locales = "\n".join(
        f'<meta property="og:locale:alternate" content="{CONTENT[l]["og_locale"]}">' for l in LANGS if l != lang
    )
    langnav = "".join(
        f'<li><a href="{rel}{"" if l == "en" else l + "/"}" hreflang="{CONTENT[l]["hreflang"]}" lang="{CONTENT[l]["bcp47"]}"'
        + (' aria-current="page"' if l == lang else "")
        + f'>{CONTENT[l]["lang_name"]}</a></li>'
        for l in LANGS
    )
    bar = "".join(
        f'<span class="pc" style="--w:{w};background:var(--{p})"></span><span class="k"></span>' for w, p in BAR
    ) + '<span class="off" style="--w:12"></span>'
    steps = "".join(
        f'<li><span class="num">0{i + 1}</span><h3>{s["title"]}</h3><p>{s["text"]}</p>'
        f'{shot(lang, rel, s["img"], s["alt"])}</li>'
        for i, s in enumerate(c["how"]["steps"])
    )
    spec = "".join(f'<div class="row"><dt>{dt}</dt><dd>{dd}</dd></div>' for dt, dd in c["details"]["spec"])
    def cell(v):
        if v == "✓":
            return f'<td class="yes"><span aria-hidden="true">✓</span><span class="sr-only">{c["plans"]["yes"]}</span></td>'
        if v == "—":
            return f'<td class="no"><span aria-hidden="true">—</span><span class="sr-only">{c["plans"]["no"]}</span></td>'
        if v.startswith("✓ "):
            return f'<td class="yes"><span class="ck" aria-hidden="true">✓ </span>{v[2:]}</td>'
        return f"<td>{v}</td>"

    rows = "".join(
        f'<tr><th scope="row">{r[0]}</th>' + "".join(cell(v) for v in r[1:]) + "</tr>" for r in c["plans"]["rows"]
    )
    privacy = "".join(f"<li><strong>{t}</strong>{d}</li>" for t, d in c["privacy"]["items"])
    faq = "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in c["faq"]["items"])
    facts = "".join(f"<li>{f}</li>" for f in c["hero"]["facts"])
    h = c["hero"]
    return f"""<!doctype html>
<html lang="{c['bcp47']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(c['title'])}</title>
<meta name="description" content="{e(c['meta_description'])}">
<link rel="canonical" href="{url(lang)}">
{alternates}
<meta name="theme-color" content="#F3F0E8">
<link rel="icon" href="{rel}favicon.png" type="image/png">
<link rel="apple-touch-icon" href="{rel}assets/icon-192.png">
<link rel="preload" as="image" href="{rel}assets/img/{lang}-result.webp" type="image/webp">
<link rel="stylesheet" href="{rel}assets/site.css">
<meta property="og:type" content="website">
<meta property="og:site_name" content="BarYield">
<meta property="og:title" content="{e(c['og_title'])}">
<meta property="og:description" content="{e(c['meta_description'])}">
<meta property="og:url" content="{url(lang)}">
<meta property="og:image" content="{BASE}assets/og-{lang}.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(c['og_alt'])}">
<meta property="og:locale" content="{c['og_locale']}">
{og_locales}
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(c['og_title'])}">
<meta name="twitter:description" content="{e(c['meta_description'])}">
<meta name="twitter:image" content="{BASE}assets/og-{lang}.png">
<meta name="twitter:image:alt" content="{e(c['og_alt'])}">
<script type="application/ld+json">
{jsonld(lang, c)}
</script>
</head>
<body>
<a class="skip" href="#main">{c['skip']}</a>
<header class="wrap top">
<a class="brand" href="{rel}{'' if lang == 'en' else lang + '/'}"><img src="{rel}assets/icon-192.png" width="40" height="40" alt="">BarYield</a>
<nav class="langs" aria-label="{c['lang_label']}"><ul>{langnav}</ul></nav>
</header>
<main id="main">
<div class="wrap hero">
<div>
<p class="eyebrow">{h['eyebrow']}</p>
<h1{' class="long"' if h.get('h1_long') else ''}>{h['h1']}</h1>
<p class="lede">{h['lede']}</p>
<div class="cta">{badge(lang, rel, c)}<small>{h['cta_note']}</small></div>
<ul class="facts">{facts}</ul>
</div>
{shot(lang, rel, 'result', h['img_alt'], eager=True)}
</div>
<div class="wrap cutbar">
<div class="bar" role="img" aria-label="{e(c['bar']['aria'])}">{bar}</div>
<ul class="legend"><li><i style="background:var(--p1)"></i>{c['bar']['piece']}</li><li><i style="background:var(--kerf)"></i>{c['bar']['kerf']}</li><li><i style="background:var(--offcut)"></i>{c['bar']['offcut']}</li></ul>
</div>

<section class="band" id="how" aria-labelledby="how-h">
<div class="wrap">
<div class="sec-head"><h2 id="how-h">{c['how']['h2']}</h2><p>{c['how']['p']}</p></div>
<ol class="steps">{steps}</ol>
</div>
</section>

<section id="details" aria-labelledby="details-h">
<div class="wrap">
<div class="sec-head"><h2 id="details-h">{c['details']['h2']}</h2><p>{c['details']['p']}</p></div>
<div class="spec"><dl>{spec}</dl>{shot(lang, rel, 'settings-units', c['details']['alt'])}</div>
</div>
</section>

<section class="band" id="pro" aria-labelledby="pro-h">
<div class="wrap">
<div class="sec-head"><h2 id="pro-h">{c['plans']['h2']}</h2><p>{c['plans']['p']}</p></div>
<table class="plans">
<caption class="sr-only">{c['plans']['caption']}</caption>
<thead><tr><th scope="col">{c['plans']['col0']}</th><th scope="col">{c['plans']['free']}</th><th scope="col">Pro</th></tr></thead>
<tbody>{rows}</tbody>
</table>
<p class="note">{c['plans']['note']}</p>
</div>
</section>

<section class="private" id="privacy" aria-labelledby="privacy-h">
<div class="wrap">
<div class="sec-head"><h2 id="privacy-h">{c['privacy']['h2']}</h2><p>{c['privacy']['p']}</p></div>
<ul>{privacy}</ul>
<p class="more"><a href="{rel}privacy.html{'#pt-br' if lang == 'pt' else ''}">{c['privacy']['link']}</a></p>
</div>
</section>

<section id="faq" aria-labelledby="faq-h">
<div class="wrap"><div class="faq">
<div class="sec-head"><h2 id="faq-h">{c['faq']['h2']}</h2></div>
{faq}
</div></div>
</section>

<section class="band" id="support" aria-labelledby="support-h">
<div class="wrap final">
<div><h2 id="support-h">{c['final']['h2']}</h2><p>{c['final']['p']} <a href="mailto:{EMAIL}">{EMAIL}</a></p></div>
<div class="cta">{badge(lang, rel, c)}</div>
</div>
</section>
</main>
<footer class="wrap">
<div class="cols">
<p>BarYield · Android · <span class="mono">{PKG}</span><br>{c['footer']['dev']}: Rafael de Carvalho · <a href="mailto:{EMAIL}">{EMAIL}</a></p>
<ul><li><a href="{rel}privacy.html{'#pt-br' if lang == 'pt' else ''}">{c['footer']['privacy']}</a></li><li><a href="{e(play(lang))}">Google Play</a></li></ul>
</div>
<p class="legal">{c['footer']['aid']} {c['footer']['tm']}</p>
</footer>
</body>
</html>
"""


def sitemap():
    alts = "".join(
        f'\n    <xhtml:link rel="alternate" hreflang="{CONTENT[l]["hreflang"]}" href="{url(l)}"/>' for l in LANGS
    ) + f'\n    <xhtml:link rel="alternate" hreflang="x-default" href="{BASE}"/>'
    items = "".join(
        f"\n  <url>\n    <loc>{url(l)}</loc>\n    <lastmod>{LASTMOD}</lastmod>{alts}\n  </url>" for l in LANGS
    )
    items += f"\n  <url>\n    <loc>{BASE}privacy.html</loc>\n  </url>"
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
        'xmlns:xhtml="http://www.w3.org/1999/xhtml">' + items + "\n</urlset>\n"
    )


def main():
    for lang in LANGS:
        out = os.path.join(ROOT, "index.html" if lang == "en" else os.path.join(lang, "index.html"))
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, "w", encoding="utf-8") as f:
            f.write(page(lang))
        print(out, os.path.getsize(out))
    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write(sitemap())
    with open(os.path.join(ROOT, "robots.txt"), "w", encoding="utf-8") as f:
        f.write(f"User-agent: *\nAllow: /\n\nSitemap: {BASE}sitemap.xml\n")


if __name__ == "__main__":
    main()
