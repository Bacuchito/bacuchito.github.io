# Sergio Lattke — Portfolio

Personal portfolio for Sergio Lattke (`Bacuchito`): a GitHub-profile-style one-pager aimed at recruiters in Germany.

- English: <https://bacuchito.github.io/>
- German: <https://bacuchito.github.io/de/>

## Stack

- Static HTML and CSS
- No JavaScript, no framework, no build step
- No third-party runtime resources: all images, icons, CSS and fonts are local
- Hosted on GitHub Pages
- Dark theme only

## Local preview

```powershell
python -m http.server 8080 --bind 127.0.0.1
```

Then open <http://127.0.0.1:8080/>.

## Checks

```powershell
python -m unittest discover -s tests -v
```

The tests cover both language versions: required files, project cards and their reference images, project and demo links, local asset resolution, anchors, language switching, image alt text, metadata, CSP, the dark-only policy and the absence of inline scripts/styles.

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
│   ├── styles.css
│   ├── cv/
│   │   └── lebenslauf-sergio-lattke.pdf
│   └── projects/
│       ├── anime-play.webp
│       ├── docker-ts-app.webp
│       ├── github-repositories.webp
│       ├── olena-web.webp
│       ├── ubung-b2.webp
│       ├── uptime-monitor.webp
│       └── provenance.json
├── tests/test_site.py      Standard-library structure and link checks
├── robots.txt
├── sitemap.xml
└── .nojekyll
```

## Public CV

`assets/cv/lebenslauf-sergio-lattke.pdf` is the public, reduced CV: it omits street address, phone number, date of birth, photo and signature. The full application version is kept outside the published site and sent on request.

## Reference imagery

Each repository card carries a local 16:9 WebP reference image.

- **Übung B2** and **Olena Diakonova Portfolio** use captures of their public live sites.
- **Anime-Play** and **uptime-monitor** use captures of clean local runs with temporary demo data. No private database content or API key is included.
- **Docker-ts-app** uses an architecture diagram because it has no browser UI.
- The **All repositories** card uses a capture of the public GitHub repositories tab.

Exact sources, capture methods and SHA-256 hashes are recorded in `assets/projects/provenance.json`.

## Content sources

- GitHub profile: <https://github.com/Bacuchito>
- Public projects: Anime-Play, Docker-ts-app, Olena-Web, uptime-monitor and Übung B2
- Profile facts and project claims come from the public profile README and the repositories themselves.

## Asset provenance

`assets/avatar.png` was downloaded from the public GitHub profile of `@Bacuchito` on 2026-12-16. The sidecar `assets/avatar.png.provenance.json` records the source URL and hash. Project image provenance lives in `assets/projects/provenance.json`.
