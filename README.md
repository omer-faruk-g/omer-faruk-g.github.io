# omer-faruk-g.github.io

Personal developer and project hub of Ömer Faruk G.: https://omer-faruk-g.github.io/
Each project keeps its own site in its own repository, for example
[Photon Pulse Launcher](https://omer-faruk-g.github.io/Photon-Pulse-Launcher/).

## How it is built

- `src/pages/*.html`: page bodies (EN and TR side by side, `lang="en"` / `lang="tr"`).
- `src/projects.json`: the project cards. **To add a project, add one object here and push.** The entry with
  `"featured": true` becomes the large card.
- `tools/build.py`: adds the shared head, header, footer and ad slots and writes `_site/`.
- `tools/check.py`: checks the result (head placeholder, EN/TR parity, links, no binaries).
- `.github/workflows/pages.yml`: runs both on every push to `main` and publishes to GitHub Pages.

Preview locally: `python3 tools/build.py && python3 -m http.server -d _site 8000`.

## Ads (Google AdSense)

Active since 13 Dec 2026: publisher `ca-pub-6679301670173007` (head script in `tools/build.py`, `ads: true`, `src/ads.txt`).
Slots without an ad unit inside stay hidden, so Auto ads decide placement until manual units are added.

To change it later:


1. Paste the AdSense code in place of `<!-- GOOGLE_ADSENSE_HEAD_SCRIPT -->` in `tools/build.py` (one place, every page).
2. Set `ads: true` in `src/assets/js/config.js`. Ad slots are hidden until then (`?ads=preview` shows them).
3. Put your ad unit code in place of the `<!-- ADSENSE_SLOT_* -->` comments if you use manual units.
4. Replace the comment in `src/ads.txt` with your line from AdSense. This file is served at
   `https://omer-faruk-g.github.io/ads.txt`.

---

# omer-faruk-g.github.io (Türkçe)

Ömer Faruk G.'nin kişisel geliştirici ve proje merkezi. Yeni proje eklemek için `src/projects.json` içine bir kayıt ekleyip
`main`'e göndermen yeterli. Reklam kodu `tools/build.py` içindeki `<!-- GOOGLE_ADSENSE_HEAD_SCRIPT -->` yerine bir kez
yapıştırılır, sonra `src/assets/js/config.js` içinde `ads: true` yapılır ve `src/ads.txt` AdSense'in verdiği satırla doldurulur.
