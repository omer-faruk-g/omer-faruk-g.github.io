#!/usr/bin/env python3
"""Checks the built site (default _site/): head placeholder, EN/TR parity, no emoji, no binaries, internal links."""
import pathlib
import re
import sys

OUT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent.parent / "_site"
EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿️]")
errors = []
# AdSense publisher: every page loads the script, ads.txt authorizes it, config.js switches slots on.
ADSENSE_PUB = "ca-pub-6679301670173007"
ADSENSE_SRC = f"pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={ADSENSE_PUB}"
ADS_TXT_LINE = "google.com, pub-6679301670173007, DIRECT, f08c47fec0942fa0"
pages = sorted(OUT.glob("*.html"))
if len(pages) < 4:
    errors.append(f"expected at least 4 pages, found {len(pages)}")
for f in OUT.rglob("*"):
    if f.suffix.lower() in {".exe", ".jar", ".dll", ".so", ".apk", ".zip"}:
        errors.append(f"binary file in site: {f}")
for p in pages:
    s = p.read_text(encoding="utf-8")
    head = s.split("</head>", 1)[0]
    if "<!-- GOOGLE_ADSENSE_HEAD_SCRIPT -->" not in head:
        errors.append(f"{p.name}: head placeholder missing")
    if ADSENSE_SRC not in head:
        errors.append(f"{p.name}: AdSense head script ({ADSENSE_PUB}) missing")
    for attr in ("data-title-tr", "data-desc-tr", "<title>", 'name="description"', 'rel="canonical"'):
        if attr not in head:
            errors.append(f"{p.name}: {attr} missing")
    en, tr = len(re.findall(r'\slang="en"', s)), len(re.findall(r'\slang="tr"', s))
    # the <html lang="en"> attribute is counted once on the EN side
    if en - 1 != tr:
        errors.append(f"{p.name}: EN/TR blocks differ ({en - 1} vs {tr})")
    if EMOJI.search(s):
        errors.append(f"{p.name}: emoji found")
    if p.name != "404.html" and 'data-ad-slot="top"' not in s:
        errors.append(f"{p.name}: top ad slot missing")
    for href in re.findall(r'(?:href|src)="([^"#:?]+)(?:#[^"]*)?"', s):
        if href and not (OUT / href).exists():
            errors.append(f"{p.name}: broken link {href}")
    for ref in re.findall(r'sprite\.svg#(i-[a-z-]+)', s):
        if f'id="{ref}"' not in (OUT / "assets/icons/sprite.svg").read_text():
            errors.append(f"{p.name}: missing icon {ref}")
index = (OUT / "index.html").read_text(encoding="utf-8")
for slot in ("top", "middle", "bottom"):
    if f'data-ad-slot="{slot}"' not in index:
        errors.append(f"index.html: ad slot {slot} missing")
for needed in ("buymeacoffee.com/ohe1017fgb", "omer-faruk-g.github.io/Photon-Pulse-Launcher/", 'id="why-ads"', 'id="projects"'):
    if needed not in index:
        errors.append(f"index.html: {needed} missing")
for f in ("robots.txt", "sitemap.xml", "ads.txt", ".nojekyll", "privacy.html", "contact.html"):
    if not (OUT / f).exists():
        errors.append(f"missing {f}")
if (OUT / "ads.txt").exists() and ADS_TXT_LINE not in (OUT / "ads.txt").read_text(encoding="utf-8"):
    errors.append("ads.txt: publisher line missing")
cfg = OUT / "assets/js/config.js"
if not cfg.exists() or not re.search(r"\bads:\s*true\b", cfg.read_text(encoding="utf-8")):
    errors.append("assets/js/config.js: ads must be true")
if errors:
    print("\n".join(errors))
    sys.exit(1)
print(f"site check: OK ({len(pages)} pages)")
