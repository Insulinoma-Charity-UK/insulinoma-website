# Insulinoma Charity UK website

Source for www.insulinoma.co.uk, run by Insulinoma Charity UK (registered charity 1204926).

## How it works

- `src/pages/` holds one file per page. Each starts with a short settings line (title, address, description), followed by the page content.
- `static/` holds everything copied as it is: styles, fonts, images, the video, PDFs (`static/s/`, kept at their original Squarespace addresses) and `_redirects`.
- `build.py` wraps each page in the shared header, menu and footer and writes the finished site to `dist/`.
- Netlify runs `python3 build.py` on every change and publishes `dist/` (see `netlify.toml`).

## Rules for this site

- Medical pages: wording is locked until the trustees review it. Do not edit without approval.
- Brand guidelines apply strictly: Poppins, the charity palette, coral only on navy or as buttons with navy text.
- UK spelling and grammar.
- No third-party trackers or embeds: fonts and video are self-hosted, so the site sets no cookies.

## Settings in build.py

- `PUBLIC_EMAIL`: the contact address shown on every page.
- `LAUNCH`: keep `False` while the site is a preview; set `True` when the domain moves to Netlify, so search engines can list it.
