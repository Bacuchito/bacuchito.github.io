# Sergio Lattke — Portfolio

Personal portfolio for Sergio Lattke (`Bacuchito`): a GitHub-profile-style one-pager aimed at recruiters in Germany.

- English: <https://bacuchito.github.io/>
- German: <https://bacuchito.github.io/de/>

## Stack

- Static HTML and CSS
- No JavaScript, no framework, no build step
- No third-party fonts, images, scripts or trackers
- Hosted on GitHub Pages
- Automatic light/dark themes through `prefers-color-scheme`

## Local preview

```powershell
python -m http.server 8080 --bind 127.0.0.1
```

Then open <http://127.0.0.1:8080/>.

## Checks

```powershell
python -m unittest discover -s tests -v
```

The tests cover both language versions: required files, project cards, project and demo links, local asset resolution, anchors, language switching, image alt text, metadata, CSP and the absence of inline scripts/styles.

## Structure

```text
.
├── index.html              English homepage
├── de/index.html           German homepage
├── 404.html                Custom not-found page
├── assets/
│   ├── avatar.png          Public GitHub profile avatar
│   ├── avatar.png.provenance.json
│   ├── favicon.svg
│   └── styles.css
├── tests/test_site.py      Standard-library structure and link checks
├── robots.txt
├── sitemap.xml
└── .nojekyll
```

## Content sources

- GitHub profile: <https://github.com/Bacuchito>
- Public projects: Anime-Play, Docker-ts-app, Olena-Web, uptime-monitor and Übung B2
- Profile facts and project claims come from the public profile README and the repositories themselves.

## Avatar provenance

`assets/avatar.png` was downloaded from the public GitHub profile of `@Bacuchito` on 2026-12-16. The sidecar `assets/avatar.png.provenance.json` records the source URL.
