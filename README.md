# Abu Al-Najjar — portfolio

Static personal website and project portfolio for `abualnajjar.com`. The site uses plain HTML, CSS and JavaScript, with a small Python build script for the project case studies. Fonts and images are self-hosted. There are no analytics integrations or runtime third-party dependencies.

## Preview locally

Requires Python 3.12 or later.

```sh
python build.py
python -m http.server 8780 --bind 127.0.0.1 --directory dist
```

Open <http://127.0.0.1:8780/>. Rerun `python build.py` after content or asset changes, then refresh the browser.

## Structure

- `content/portfolio.json` contains the professional profile, skills, experience, and project case studies.
- `templates/base.html` holds the shared document structure.
- `build.py` renders the home page, project library, individual case studies, resume, privacy page, and search-engine files.
- `assets/site.css` and `assets/site.js` handle layout and small client-side interactions.
- `assets/globe.js` renders the interactive network atlas using Canvas 2D and local geographic data. Its example routes are simulated and link to the relevant project case studies.
- `dist/` contains generated static pages and is excluded from version control.

The project evidence widgets use the published local HTTP experiment from [Kubernetes Resilience Lab](https://github.com/abedabadoo/kubernetes-resilience-lab/tree/main/results/local-http) and the documented deterministic scenarios from [SLO Release Gate](https://github.com/abedabadoo/slo-release-gate).

## Publishing

The GitHub Pages workflow builds and deploys the static output from the `main` branch after Pages is configured to use GitHub Actions. The intended repository is `abedabadoo/abedabadoo.github.io`.

Before configuring the custom domain, verify ownership in GitHub and preserve the existing mail-related DNS records. Use the official [GitHub Pages custom-domain guide](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site) for the website-only DNS changes and enable HTTPS.

## Assets

- Instrument Sans and IBM Plex Mono are self-hosted under their respective SIL Open Font Licenses, included in `assets/fonts/`.
- The portrait is Abu Al-Najjar's public GitHub profile photo.
- The JobPilot dashboard is the project's public fictional-data screenshot. The ResumeForge preview was produced locally by its actual PDF renderer using a fictional demonstration profile.
- The material study used in social previews is an original generated visual commissioned for this portfolio.
- The network atlas land dots and static poster are derived from [Natural Earth 1:110m land v5.1.2](https://github.com/nvkelso/natural-earth-vector/blob/v5.1.2/geojson/ne_110m_land.geojson), distributed in the [public domain](https://www.naturalearthdata.com/about/terms-of-use/). They are bundled with the site. To reproduce them, download that GeoJSON and run `python tools/build_globe_assets.py path/to/ne_110m_land.geojson` with Pillow installed. The normal site build remains dependency-free.
