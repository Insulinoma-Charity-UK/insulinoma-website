#!/usr/bin/env python3
"""Builds the Insulinoma Charity UK static site into dist/.

Each page lives in src/pages/<name>.html. Its first line is a JSON header:
<!-- {"slug": "insulinoma-symptoms", "title": "...", "description": "...", "nav": "About insulinomas"} -->
slug "" is the homepage. Pages are written to dist/<slug>/index.html so the
existing insulinoma.co.uk URLs keep working.
"""
import json, re, shutil
from pathlib import Path

ROOT = Path(__file__).parent
SRC, STATIC, DIST = ROOT / "src", ROOT / "static", ROOT / "dist"
SITE = "Insulinoma Charity UK"

NAV = [
    ("Home", "/"),
    ("About insulinomas", "/about-insulinomas"),
    ("Our stories", "/our-stories"),
    ("About us", "/insulinomacharity"),
    ("Useful resources", "/useful-resources"),
    ("FAQs", "/faqs"),
    ("News", "/news"),
    ("Contact", "/contact"),
]
DONATE = "https://www.justgiving.com/charity/insulinomacharityuk"
# Public contact address: change here once and every page updates.
SITE_URL = "https://insulinoma.co.uk"
LAUNCH = True  # live on insulinoma.co.uk
PUBLIC_EMAIL = "insulinoma@googlemail.com"

HEADER = """<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
  <div class="wrap">
    <a class="logo" href="/" aria-label="Insulinoma Charity UK home"><img src="/assets/img/logo.webp" alt="Insulinoma Charity UK" width="203" height="76"></a>
    <div class="header-right">
      <nav class="main-nav" aria-label="Main">{nav}</nav>
      <a class="btn btn-donate" href="{donate}">DONATE</a>
    </div>
  </div>
</header>"""

FOOTER = """<footer class="site-footer">
  <div class="wrap">
    <div class="footer-info">
      <img class="logo" src="/assets/img/logo-reversed.webp" alt="Insulinoma Charity UK" width="195" height="76">
      <p>Registered charity number 1204926</p>
      <p>Email: <a href="mailto:{{EMAIL}}">{{EMAIL}}</a></p>
      <ul class="footer-links">
        <li><a href="/privacy">Privacy policy</a></li>
        <li><a href="/cookies">Cookies</a></li>
        <li><a href="/accessibility">Accessibility</a></li>
        <li><a href="/terms-and-conditions">Terms and conditions</a></li>
      </ul>
      <div class="badges"><!-- Fundraising Regulator badge and insurer badge go here --></div>
      <div class="social">
        <a href="https://www.facebook.com/insulinoma/" aria-label="Insulinoma Charity UK on Facebook"><svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="#003F4E"><path d="M14 8h3V4h-3c-2.8 0-4 1.8-4 4.5V11H7v4h3v9h4v-9h3l1-4h-4V8.8c0-.5.3-.8 1-.8Z"/></svg></a>
        <a href="https://www.instagram.com/insulinomacharity" aria-label="Insulinoma Charity UK on Instagram"><svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#003F4E" stroke-width="2"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="1" fill="#003F4E"/></svg></a>
      </div>
      <p class="copyright">&copy; Insulinoma Charity UK 2007 to {year}. All rights reserved.</p>
    </div>
    <form class="newsletter" id="newsletter-form" aria-labelledby="nl-title" method="post" action="https://assets.mailerlite.com/jsonp/2853432/forms/206236582755174061/subscribe">
      <h2 id="nl-title">Insulinoma newsletter</h2>
      <p class="intro">Receive our newsletter and updates about Insulinoma Charity UK support, events and charity activities by email.</p>
      <label for="nl-first">First name (optional)</label>
      <input id="nl-first" name="fields[name]" type="text" autocomplete="given-name">
      <label for="nl-last">Last name (optional)</label>
      <input id="nl-last" name="fields[last_name]" type="text" autocomplete="family-name">
      <label for="nl-email">Email address</label>
      <input id="nl-email" name="fields[email]" type="email" autocomplete="email" required>
      <input type="hidden" name="ml-submit" value="1">
      <input type="hidden" name="anticsrf" value="true">
      <button class="btn btn--navy" type="submit">Subscribe by email</button>
      <p class="nl-status" role="status" aria-live="polite" style="font-size:15px;text-align:center;margin:10px 0 0;font-weight:400;color:#00627C" hidden></p>
      <p class="small">By signing up, you agree to receive these emails from Insulinoma Charity UK. You can unsubscribe at any time. See our <a href="/privacy">privacy policy</a>.</p>
    </form>
  </div>
</footer>"""

NL_JS = r"""// Sends the footer newsletter form to MailerLite without loading any MailerLite script,
// so the site sets no cookies. Without JavaScript the form still posts normally.
(function () {
  var form = document.getElementById('newsletter-form');
  if (!form || !window.fetch || !window.FormData) return;
  var status = form.querySelector('.nl-status');
  var button = form.querySelector('button[type="submit"]');
  function show(msg) { status.textContent = msg; status.hidden = false; }
  form.addEventListener('submit', function (e) {
    e.preventDefault();
    button.disabled = true;
    fetch(form.action, { method: 'POST', body: new FormData(form), mode: 'no-cors' })
      .then(function () {
        form.reset();
        show('Thank you. Please check your inbox and click the link in our email to confirm your subscription.');
      })
      .catch(function () {
        show('Sorry, something went wrong. Please try again later.');
      })
      .then(function () { button.disabled = false; });
  });
})();"""

PAGE = """<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{description}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{description}">
<meta property="og:site_name" content="Insulinoma Charity UK">
<meta property="og:locale" content="en_GB">
<link rel="preload" href="/assets/fonts/poppins-latin-300-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/css/site.css">
</head>
<body>
{header}
<main id="main">
{body}
</main>
{footer}
<script src="/assets/js/newsletter.js" defer></script>
</body>
</html>
"""

MED_NAV = [
    ("/about-insulinomas", "About insulinomas"),
    ("/suspected-insulinoma", "Suspected insulinoma"),
    ("/insulinoma-symptoms", "Symptoms"),
    ("/insulinoma-diagnosis", "Diagnosis"),
    ("/tests-for-insulinomas", "Testing for an insulinoma"),
    ("/scanning-insulinoma", "Scans for an insulinoma"),
    ("/insulinoma-surgery", "Surgery"),
    ("/insulinomas-treatments", "Treatments"),
    ("/insulinoma-care", "Care"),
    ("/how-to-manage-hypoglycemia", "Managing hypoglycaemia"),
    ("/insulinoma-diet", "Diet"),
    ("/insulinomatosis/niphs", "Insulinomatosis and NIPHS"),
    ("/faqs", "FAQs"),
]

ARROW = '<span class="arrow" aria-hidden="true"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#003F4E" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14M13 6l6 6-6 6"/></svg></span>'

# Story photos: page slug -> (static/assets/img/story-<file>.webp, person's name).
# Stories not listed here show the placeholder silhouette.
STORY_PHOTOS = {
    "our-stories/teeclarke": ("tee", "Tee Clarke"),
    "our-stories/alexspencerbrown": ("alex", "Alex Spencer-Brown"),
    "our-stories/daniellewalker": ("danielle", "Danielle Walker"),
    "our-stories/enola-wright": ("enola", "Enola Wright"),
    "our-stories/2024/1/30/debbies-story": ("debbie", "Debbie"),
    "our-stories/2020/2/21/paul-roberts-story": ("paul", "Paul Roberts"),
    "our-stories/2016/12/3/marjories-story": ("marjorie", "Marjorie Brown"),
    "our-stories/2016/12/3/paulas-story": ("paula", "Paula"),
    "our-stories/2016/12/3/paulas-story-part-2": ("paula", "Paula"),
    "our-stories/2016/12/3/fleurs-story": ("fleur", "Fleur"),
    "our-stories/2016/12/3/grahams-story": ("graham", "Graham"),
}

def story_photo_html(slug, cls, size, eager=False, named=True):
    """Round photo for a story. The placeholder has empty alt text because it
    shows no one. On the story cards the name is already in the heading next
    to the photo, so the cards use empty alt text too (named=False)."""
    name, person = STORY_PHOTOS.get(slug, ("placeholder", ""))
    alt = f"Photo of {person}" if person and named else ""
    lazy = "" if eager else ' loading="lazy"'
    return f'<img class="{cls}" src="/assets/img/story-{name}.webp" alt="{alt}" width="{size}" height="{size}"{lazy}>'

def story_cards(body):
    """Adds each story's photo to its card on the Our stories page. The
    page's own wording is left exactly as written."""
    return re.sub(
        r'<a class="story-card" href="/([^"]+)">',
        lambda m: m.group(0) + story_photo_html(m.group(1), "story-thumb", 88, named=False),
        body)

def medical_layout(meta, body):
    """Wraps locked medical content: page head, side menu and Next card. The
    content itself is inserted exactly as written in the source file."""
    slug = "/" + meta["slug"]
    icon = meta.get("icon")
    icon_html = f'<img src="/assets/img/{icon}.webp" alt="" width="80" height="96">' if icon else ""
    if meta["slug"].startswith("our-stories/"):
        icon_html = story_photo_html(meta["slug"], "story-head-photo", 96, eager=True)
    ph, pl = meta.get("parent", ["/about-insulinomas", "About insulinomas"])
    parent_li = f'<li><a href="{ph}">{pl}</a></li>' if ph != slug else ""
    head = f"""<div class="page-head">
  <div class="wrap">
    {icon_html}
    <div>
      <nav class="breadcrumb" aria-label="Breadcrumb"><ol><li><a href="/">Home</a></li>{parent_li}<li aria-current="page">{meta["crumb"]}</li></ol></nav>
      <h1>{meta["h1"]}</h1>
    </div>
  </div>
</div>"""
    nxt = ""
    if meta.get("next"):
        href, label, nicon = meta["next"]
        nimg = f'<img src="/assets/img/{nicon}.webp" alt="" width="54" height="64">' if nicon else ""
        nxt = f'<a class="next-card" href="{href}">{nimg}<span class="label"><span>NEXT</span><strong>{label}</strong></span>{ARROW}</a>'
    cur = ' aria-current="page"'
    links = "\n".join(
        f'<a href="{h}"{cur if h == slug else ""}>{l}</a>' for h, l in MED_NAV)
    side = f"""<aside class="side" aria-labelledby="side-title">
  <h2 id="side-title">About insulinomas</h2>
  <nav aria-label="About insulinomas">
{links}
  </nav>
  <div class="side-box">
    <p class="title">Talk to others who understand</p>
    <p>Join one of our Facebook support groups.</p>
    <a class="btn" href="/#groups-title">Find a group</a>
  </div>
</aside>"""
    if meta.get("side") is False:
        side = ""
    return f"""{head}
<div class="page-body">
  <div class="wrap">
    <article class="content">
{body}
{nxt}
    </article>
    {side}
  </div>
</div>"""

# Fundraising Regulator badge, home page footer only. Embed code exactly as
# issued in the Regulator's Registered Users' Area. Registration runs to
# 28 February 2027: check the badge still validates after renewal.
FR_BADGE = '<a href="https://www.fundraisingregulator.org.uk/validate?registrant=INSULINOMA+CHARITY+UK" class="fr-digital-badge" style="height: auto; width: 150px; text-decoration: none; display: inline-block;"><img src="https://www.fundraisingregulator.org.uk/fr-badge/5351bf2f-84f5-46cb-9d60-cc3ff21bada4/en/colour" width="100%" alt="Fundraising Regulator badge with validation link" loading="lazy"></a>'
BADGE_SLOT = '<div class="badges"><!-- Fundraising Regulator badge and insurer badge go here --></div>'

# Tells search engines the site's name (shown above search results) and that
# "Insulinoma Support Network" is the charity's former name. Home page only.
SITE_NAME_JSONLD = '<script type="application/ld+json">' + json.dumps({
    "@context": "https://schema.org",
    "@graph": [
        {
            "@type": "WebSite",
            "@id": SITE_URL + "/#website",
            "name": SITE,
            "alternateName": ["Insulinoma Support Network", "ICUK"],
            "url": SITE_URL + "/",
            "publisher": {"@id": SITE_URL + "/#organization"},
        },
        {
            "@type": "NGO",
            "@id": SITE_URL + "/#organization",
            "name": SITE,
            "alternateName": "Insulinoma Support Network",
            "url": SITE_URL + "/",
            "logo": SITE_URL + "/assets/img/logo.webp",
            "foundingDate": "2007",
            "description": "The first UK registered charity dedicated exclusively to supporting people affected by an insulinoma and related conditions. Registered charity number 1204926.",
            "sameAs": [
                "https://www.facebook.com/insulinoma/",
                "https://www.instagram.com/insulinomacharity",
            ],
        },
    ],
}, ensure_ascii=False) + '</script>'

def nav_html(current):
    out = []
    for label, href in NAV:
        cur = ' aria-current="page"' if label == current else ""
        out.append(f'<a href="{href}"{cur}>{label}</a>')
    return "".join(out)

def build():
    if DIST.exists():
        shutil.rmtree(DIST)
    shutil.copytree(STATIC, DIST)
    pages = []
    indexable = []
    for f in sorted((SRC / "pages").glob("*.html")):
        text = f.read_text(encoding="utf-8")
        m = re.match(r"<!--\s*(\{.*?\})\s*-->\n", text, re.S)
        if not m:
            raise SystemExit(f"{f.name}: missing JSON header")
        meta = json.loads(m.group(1))
        body = text[m.end():]
        if meta["slug"] == "our-stories":
            body = story_cards(body)
        if meta.get("layout") == "medical":
            body = medical_layout(meta, body)
        title = meta["title"] if meta["slug"] == "" else f'{meta["title"]} | {SITE}'
        html = PAGE.format(
            title=title, description=meta["description"],
            header=HEADER.format(nav=nav_html(meta.get("nav", "")), donate=DONATE),
            body=body, footer=FOOTER.replace("{year}", "2026"))
        html = html.replace("{{EMAIL}}", PUBLIC_EMAIL)
        html = html.replace('<script src="/assets/js/newsletter.js" defer></script>', "<script>\n" + NL_JS + "\n</script>")
        if meta["slug"] == "":
            html = html.replace("</head>", SITE_NAME_JSONLD + "\n</head>", 1)
            assert html.count(BADGE_SLOT) == 1, "footer badge slot not found"
            html = html.replace(BADGE_SLOT, '<div class="badges">' + FR_BADGE + '</div>')
        if meta.get("noindex"):
            html = html.replace("<meta charset=\"utf-8\">", "<meta charset=\"utf-8\">\n<meta name=\"robots\" content=\"noindex\">")
        if meta.get("file"):
            out = DIST / meta["file"]
        else:
            out = DIST / meta["slug"] / "index.html" if meta["slug"] else DIST / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(html, encoding="utf-8")
        pages.append(meta["slug"] or "/")
        if not meta.get("noindex"):
            indexable.append(meta["slug"])
    # Sitemap of every indexable page
    urls = "".join(f"<url><loc>{SITE_URL}/{s + '/' if s else ''}</loc></url>\n" for s in sorted(indexable))
    (DIST / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + "</urlset>\n")
    # robots.txt: preview stays out of search engines; set LAUNCH = True at go-live
    if LAUNCH:
        (DIST / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n")
    else:
        (DIST / "robots.txt").write_text("User-agent: *\nDisallow: /\n")
    print(f"Built {len(pages)} pages:", ", ".join(pages))

if __name__ == "__main__":
    build()
