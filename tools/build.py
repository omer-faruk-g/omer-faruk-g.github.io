#!/usr/bin/env python3
"""Builds the static site into _site/ (or the folder given as the first argument).

Pages live in src/pages/*.html as bodies with placeholders; this script adds the shared <head>, header, footer and
ad slots. Project cards come from src/projects.json: to add a project, add one object there (the first entry with
"featured": true becomes the large card) and push. No dependencies beyond Python 3.
"""
import html as H
import json
import pathlib
import re
import shutil
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
OUT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "_site"
BASE = "https://omer-faruk-g.github.io/"

PAGES = [
    {"file": "index.html",
     "title_en": "Ömer Faruk G. - Open-Source Developer & Project Hub",
     "title_tr": "Ömer Faruk G. - Açık Kaynak Geliştirici ve Proje Merkezi",
     "desc_en": "Free, open-source software for players by Ömer Faruk G.: Photon Pulse Launcher, PPL Android and more, with no pay-to-win.",
     "desc_tr": "Ömer Faruk G.'den oyuncular için ücretsiz, açık kaynak yazılımlar: Photon Pulse Launcher, PPL Android ve dahası, parayla avantaj olmadan."},
    {"file": "contact.html",
     "title_en": "Contact & FAQ - Ömer Faruk G.",
     "title_tr": "İletişim ve SSS - Ömer Faruk G.",
     "desc_en": "How to report bugs, ask questions or send security reports for Ömer Faruk G.'s open-source projects, and answers to common questions.",
     "desc_tr": "Ömer Faruk G.'nin açık kaynak projeleri için hata, soru ve güvenlik bildirimi nasıl yapılır, sık sorulan soruların cevapları."},
    {"file": "privacy.html",
     "title_en": "Privacy Policy - Ömer Faruk G.",
     "title_tr": "Gizlilik Politikası - Ömer Faruk G.",
     "desc_en": "Privacy policy of omer-faruk-g.github.io: hosting, Google AdSense and advertising cookies, local storage and your rights.",
     "desc_tr": "omer-faruk-g.github.io gizlilik politikası: barındırma, Google AdSense ve reklam çerezleri, yerel depolama ve hakların."},
    {"file": "404.html", "noindex": True, "no_bottom_ad": True,
     "title_en": "Page not found - Ömer Faruk G.",
     "title_tr": "Sayfa bulunamadı - Ömer Faruk G.",
     "desc_en": "This page does not exist.", "desc_tr": "Bu sayfa yok."},
]

NAV = [("index.html", "Home", "Ana sayfa"), ("index.html#projects", "Projects", "Projeler"),
       ("index.html#why-ads", "Transparency", "Şeffaflık"), ("contact.html", "Contact", "İletişim")]


def t(en, tr):
    return f'<span lang="en">{en}</span><span lang="tr">{tr}</span>'


def ad(kind, slot):
    return (f'<div class="ad-slot ad-{kind}" data-ad-slot="{slot}" role="complementary" aria-label="Advertisement">'
            f'<div class="ad-frame"><span class="ad-label">Advertisement / Reklam</span>'
            f'<!-- ADSENSE_SLOT_{slot.upper()} --></div></div>')


def head(p):
    e = {k: H.escape(v) for k, v in p.items() if isinstance(v, str)}
    url = BASE + ("" if p["file"] == "index.html" else p["file"])
    robots = '\n<meta name="robots" content="noindex">' if p.get("noindex") else ""
    return f'''<!DOCTYPE html>
<html lang="en" data-lang="en" data-title-en="{e["title_en"]}" data-title-tr="{e["title_tr"]}" data-desc-en="{e["desc_en"]}" data-desc-tr="{e["desc_tr"]}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<!-- GOOGLE_ADSENSE_HEAD_SCRIPT -->
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-6679301670173007" crossorigin="anonymous"></script>
<title>{e["title_en"]}</title>
<meta name="description" content="{e["desc_en"]}">{robots}
<link rel="canonical" href="{url}">
<meta name="theme-color" content="#0F1115">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Ömer Faruk G.">
<meta property="og:title" content="{e["title_en"]}">
<meta property="og:description" content="{e["desc_en"]}">
<meta property="og:url" content="{url}">
<link rel="icon" href="assets/img/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="assets/css/site.css">
<script src="assets/js/config.js"></script>
<script src="assets/js/site.js" defer></script>
</head>
<body>
<a class="skip" href="#main">{t("Skip to content", "İçeriğe geç")}</a>
'''


def header(p):
    links = "\n".join(
        f'      <a href="{f}"{" aria-current=\"page\"" if f == p["file"] else ""}>{t(en, tr)}</a>' for f, en, tr in NAV)
    return f'''<header class="site-header">
  <div class="wrap">
    <a class="brand" href="index.html"><img class="brand-mark" src="assets/img/favicon.svg" alt="" width="30" height="30">Ömer Faruk G.</a>
    <button class="menu-btn" type="button" aria-expanded="false" aria-controls="site-nav"><svg class="icon"><use href="assets/icons/sprite.svg#i-menu"/></svg><span class="skip">Menu</span></button>
    <nav class="nav" id="site-nav" aria-label="Main">
{links}
      <div class="lang-toggle" role="group" aria-label="Language / Dil"><button type="button" data-lang-set="en" aria-pressed="true">EN</button><button type="button" data-lang-set="tr" aria-pressed="false">TR</button></div>
    </nav>
  </div>
</header>
'''


FOOT = f'''<footer class="site-footer">
  <div class="wrap">
    <div class="footer-grid">
      <div>
        <a class="brand" href="index.html"><img class="brand-mark" src="assets/img/favicon.svg" alt="" width="30" height="30">Ömer Faruk G.</a>
        <p style="margin-top:12px">{t("Free, open-source software for players. No pay-to-win.", "Oyuncular için ücretsiz, açık kaynak yazılımlar. Parayla avantaj yok.")}</p>
      </div>
      <div><h4>{t("Projects", "Projeler")}</h4><ul>
        <li><a href="https://omer-faruk-g.github.io/Photon-Pulse-Launcher/">Photon Pulse Launcher</a></li>
        <li><a href="https://github.com/omer-faruk-g/PPL-Android" rel="noopener">PPL Android</a></li>
        <li><a href="https://github.com/omer-faruk-g/PPL-Catalog" rel="noopener">PPL Catalog</a></li>
      </ul></div>
      <div><h4>{t("This site", "Bu site")}</h4><ul>
        <li><a href="contact.html">{t("Contact &amp; FAQ", "İletişim ve SSS")}</a></li>
        <li><a href="privacy.html">{t("Privacy Policy", "Gizlilik Politikası")}</a></li>
        <li><a href="index.html#why-ads">{t("Why ads?", "Neden reklam?")}</a></li>
      </ul></div>
      <div><h4>{t("Links", "Bağlantılar")}</h4><ul>
        <li><a href="https://github.com/omer-faruk-g" rel="noopener">GitHub</a></li>
        <li><a href="https://buymeacoffee.com/ohe1017fgb" rel="noopener">Buy Me a Coffee</a></li>
      </ul></div>
    </div>
    <p class="legal">&copy; <span id="year">2026</span> Ömer Faruk G. {t("Minecraft is a trademark of Mojang Studios. These projects are not affiliated with or endorsed by Mojang Studios or Microsoft.", "Minecraft, Mojang Studios'un ticari markasıdır. Bu projeler Mojang Studios veya Microsoft ile bağlantılı değildir ve onlar tarafından desteklenmez.")}</p>
  </div>
</footer>
'''


def project_cards(projects):
    out = []
    featured = [p for p in projects if p.get("featured")][:1]
    rest = [p for p in projects if p not in featured]

    def links(p):
        main = (f'<a class="btn btn-primary" href="{H.escape(p["url"])}"><svg class="icon"><use href="assets/icons/sprite.svg#i-external"/></svg>'
                f'{t(H.escape(p["cta_en"]), H.escape(p["cta_tr"]))}</a>')
        src = ""
        if p.get("repo") and p["repo"] != p["url"]:
            src = (f'<a class="btn btn-ghost" href="{H.escape(p["repo"])}" rel="noopener"><svg class="icon"><use href="assets/icons/sprite.svg#i-github"/></svg>'
                   f'{t("Source code", "Kaynak kod")}</a>')
        return f'<div class="hero-actions">{main}{src}</div>'

    def meta(p):
        bits = [x for x in (p.get("badge"), p.get("license"), p.get("platforms")) if x]
        tags = "".join(f'<span class="tag">{t(H.escape(a), H.escape(b))}</span>' for a, b in zip(p.get("tags_en", []), p.get("tags_tr", [])))
        return (f'<p class="project-meta">{" · ".join(H.escape(b) for b in bits)}</p>' if bits else "") + \
               (f'<div class="tags">{tags}</div>' if tags else "")

    for p in featured:
        out.append(f'''    <article class="panel glass project project-featured" id="p-{H.escape(p["id"])}">
      <img class="project-icon" src="{H.escape(p["icon"])}" width="72" height="72" alt="">
      <div>
        <p class="eyebrow">{t("Featured project", "Öne çıkan proje")}</p>
        <h3>{H.escape(p["name"])}</h3>
        {meta(p)}
        <p>{t(H.escape(p["summary_en"]), H.escape(p["summary_tr"]))}</p>
        {links(p)}
      </div>
    </article>''')
    cards = []
    for p in rest:
        cards.append(f'''      <article class="panel card project" id="p-{H.escape(p["id"])}">
        <img class="project-icon" src="{H.escape(p["icon"])}" width="44" height="44" alt="">
        <h3>{H.escape(p["name"])}</h3>
        {meta(p)}
        <p>{t(H.escape(p["summary_en"]), H.escape(p["summary_tr"]))}</p>
        {links(p)}
      </article>''')
    cards.append(f'''      <article class="panel card project project-next">
        <div class="icon-badge"><svg class="icon lg"><use href="assets/icons/sprite.svg#i-zap"/></svg></div>
        <h3>{t("Next project", "Sıradaki proje")}</h3>
        <p>{t("New projects will be added here as they are released.", "Yeni projeler yayınlandıkça buraya eklenecek.")}</p>
      </article>''')
    out.append('    <div class="grid grid-3 projects-grid">\n' + "\n".join(cards) + "\n    </div>")
    return "\n".join(out)


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(SRC / "assets", OUT / "assets")
    for f in ("robots.txt", "sitemap.xml", "ads.txt", ".nojekyll"):
        shutil.copy(SRC / f, OUT / f)
    projects = json.loads((SRC / "projects.json").read_text(encoding="utf-8"))
    for p in PAGES:
        body = (SRC / "pages" / p["file"]).read_text(encoding="utf-8")
        body = (body.replace("{{PROJECTS}}", project_cards(projects))
                    .replace("{{AD_TOP}}", ad("leader", "top"))
                    .replace("{{AD_MIDDLE}}", ad("article", "middle"))
                    .replace("{{AD_BOTTOM}}", ad("leader", "bottom")))
        if "{{" in body:
            sys.exit(f"{p['file']}: unknown placeholder {re.search(r'{{[A-Z_]+}}', body).group(0)}")
        page = head(p) + header(p) + body + FOOT + "</body>\n</html>\n"
        (OUT / p["file"]).write_text(page, encoding="utf-8")
        print("wrote", p["file"], len(page))


if __name__ == "__main__":
    main()
