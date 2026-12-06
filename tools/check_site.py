"""Static checks for the generated site. Usage: python3 tools/check_site.py  (exit 1 on errors)

- HTML well-formedness (unclosed/mismatched tags), duplicate ids, <img> alt/width/height
- internal links and assets resolve to files; #anchors exist
- canonical + reciprocal hreflang (incl. x-default) on every landing page
- meta description length, JSON-LD parses (and has no aggregateRating)
- Play link present with id=br.com.baryield.app
- page weight (HTML + CSS + images actually referenced) <= 600 KB
- WCAG contrast of the main text/background pairs
"""
import json
import os
import re
import sys
from html.parser import HTMLParser
from urllib.parse import urljoin, urlparse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://eurafaeldecarvalho.github.io/baryield-site/"
PAGES = {"en": "index.html", "pt": "pt/index.html", "es": "es/index.html", "fr": "fr/index.html", "de": "de/index.html"}
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
errors = []


class P(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack, self.ids, self.links, self.imgs, self.alts, self.metas, self.jsonld = [], [], [], [], [], [], []
        self._in_ld = False
        self.text_ld = ""

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag not in VOID:
            self.stack.append((tag, self.getpos()))
        if "id" in a:
            self.ids.append(a["id"])
        if tag == "a" and "href" in a:
            self.links.append(a["href"])
        if tag == "link":
            self.alts.append(a)
            if a.get("rel") in ("stylesheet", "icon", "apple-touch-icon", "preload"):
                self.links.append(a["href"])
        if tag == "img":
            self.imgs.append(a)
            self.links.append(a["src"])
        if tag == "meta":
            self.metas.append(a)
        if tag == "script" and a.get("type") == "application/ld+json":
            self._in_ld = True

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID and self.stack:
            self.stack.pop()

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if not self.stack:
            errors.append(f"stray </{tag}> at {self.getpos()}")
            return
        top, pos = self.stack.pop()
        if top != tag:
            errors.append(f"mismatch <{top}> opened {pos} closed by </{tag}> at {self.getpos()}")
        if tag == "script":
            self._in_ld = False

    def handle_data(self, data):
        if self._in_ld:
            self.text_ld += data


def lum(hexc):
    h = hexc.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    f = lambda c: c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)


def ratio(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def main():
    parsed = {}
    for lang, rel in PAGES.items():
        path = os.path.join(ROOT, rel)
        src = open(path, encoding="utf-8").read()
        p = P()
        p.feed(src)
        parsed[lang] = p
        tag = f"[{lang}]"
        if p.stack:
            errors.append(f"{tag} unclosed tags: {p.stack[:5]}")
        dup = {i for i in p.ids if p.ids.count(i) > 1}
        if dup:
            errors.append(f"{tag} duplicate ids {dup}")
        for im in p.imgs:
            if "alt" not in im:
                errors.append(f"{tag} img without alt {im.get('src')}")
            if not (im.get("width") and im.get("height")):
                errors.append(f"{tag} img without width/height {im.get('src')}")
        # links
        page_url = urljoin(BASE, rel.replace("index.html", ""))
        weight = len(src.encode())
        seen = set()
        for href in p.links:
            if href.startswith(("mailto:", "https://play.google.com/")):
                continue
            full = urljoin(page_url, href)
            u = urlparse(full)
            if not full.startswith(BASE):
                errors.append(f"{tag} external link not expected: {href}")
                continue
            local = u.path[len(urlparse(BASE).path):] or "index.html"
            if local.endswith("/"):
                local += "index.html"
            fp = os.path.join(ROOT, local)
            if not os.path.isfile(fp):
                errors.append(f"{tag} broken link {href} -> {local}")
                continue
            if u.fragment:
                target = open(fp, encoding="utf-8").read()
                if f'id="{u.fragment}"' not in target:
                    errors.append(f"{tag} missing anchor {href}")
            if local not in seen and not local.endswith(".html"):
                seen.add(local)
                weight += os.path.getsize(fp)
        print(f"{tag} page weight (html+css+images+icons): {weight / 1024:.0f} KB")
        if weight > 600 * 1024:
            errors.append(f"{tag} page weight {weight} > 600 KB")
        # canonical + hreflang
        canon = [a["href"] for a in p.alts if a.get("rel") == "canonical"]
        if canon != [page_url]:
            errors.append(f"{tag} canonical {canon} != {page_url}")
        hl = {a["hreflang"]: a["href"] for a in p.alts if a.get("rel") == "alternate"}
        expected = {"en": BASE, "pt": BASE + "pt/", "es": BASE + "es/", "fr": BASE + "fr/", "de": BASE + "de/", "x-default": BASE}
        if hl != expected:
            errors.append(f"{tag} hreflang set {hl}")
        # meta description
        desc = [m["content"] for m in p.metas if m.get("name") == "description"]
        if not desc or not (70 <= len(desc[0]) <= 165):
            errors.append(f"{tag} meta description length {len(desc[0]) if desc else 0}")
        else:
            print(f"{tag} description {len(desc[0])} chars")
        for prop in ("og:title", "og:image", "og:url", "og:description"):
            if not any(m.get("property") == prop for m in p.metas):
                errors.append(f"{tag} missing {prop}")
        if not any(m.get("name") == "twitter:card" for m in p.metas):
            errors.append(f"{tag} missing twitter:card")
        og = [m["content"] for m in p.metas if m.get("property") == "og:image"][0]
        if not os.path.isfile(os.path.join(ROOT, og[len(BASE):])):
            errors.append(f"{tag} og image file missing {og}")
        # json-ld
        try:
            ld = json.loads(p.text_ld)
            assert ld["@type"] == "SoftwareApplication" and ld["operatingSystem"] == "Android"
            assert ld["offers"]["price"] == "0"
            assert "aggregateRating" not in ld and "review" not in ld
        except Exception as ex:  # noqa: BLE001
            errors.append(f"{tag} JSON-LD problem: {ex!r}")
        # play link
        plays = [h for h in p.links if h.startswith("https://play.google.com/store/apps/details?id=br.com.baryield.app")]
        if len(plays) < 2:
            errors.append(f"{tag} play links: {len(plays)}")
        # banned claims
        low = src.lower()
        for word in ("aggregaterating", "#1", "nº1", "best ", "melhor ", "testimonial", "depoimento"):
            if word in low:
                errors.append(f"{tag} banned word {word!r}")
        if re.search(r"(R\$|US\$|\$|€)\s?\d", re.sub(r"<[^>]+>", " ", src)):
            errors.append(f"{tag} price-like text in page")
    # sitemap / robots
    sm = open(os.path.join(ROOT, "sitemap.xml"), encoding="utf-8").read()
    for u in [BASE, BASE + "pt/", BASE + "es/", BASE + "fr/", BASE + "de/", BASE + "privacy.html"]:
        if f"<loc>{u}</loc>" not in sm:
            errors.append(f"sitemap missing {u}")
    import xml.dom.minidom
    xml.dom.minidom.parseString(sm.encode())
    if "Sitemap: " + BASE + "sitemap.xml" not in open(os.path.join(ROOT, "robots.txt")).read():
        errors.append("robots.txt missing sitemap")
    # contrast
    pairs = {
        "ink/bg": ("#1A211E", "#F3F0E8"), "muted/bg": ("#3E4A44", "#F3F0E8"), "muted/surface": ("#3E4A44", "#FFFCF7"),
        "accent/bg": ("#7C3A16", "#F3F0E8"), "green link/bg": ("#1F5C50", "#F3F0E8"), "green link/surface": ("#1F5C50", "#FFFCF7"),
        "cream/green band": ("#F3F0E8", "#1F5C50"), "light text/green band": ("#E4EDE8", "#1F5C50"), "surface/green th": ("#FFFCF7", "#1F5C50"),
        "eyebrow green/bg": ("#1F5C50", "#F3F0E8"),
    }
    for name, (fg, bg) in pairs.items():
        r = ratio(fg, bg)
        print(f"contrast {name}: {r:.2f}")
        if r < 4.5:
            errors.append(f"contrast {name} {r:.2f} < 4.5")
    if errors:
        print("\nERRORS:")
        for e in errors:
            print(" -", e)
        sys.exit(1)
    print("\nall checks passed")


if __name__ == "__main__":
    main()
