#!/usr/bin/env python3
"""
Builds the Trailnama website from src/ into the site root.

    python3 tools/build.py

Where things live:
  src/trips.json      every trip: words, facts, photos, price. One trip = one page at /trips/<slug>/
  src/photos.json     photo captions and alt text (files are in assets/photos/)
  src/blog/*.html     blog posts. The first line holds the title, date, photo and tag.
  src/pages/          the main pages
  src/partials/       shared pieces ({{> name}})
  src/templates/      the layout for a trip page and a blog post

Every page gets the same header, footer and floating buttons, plus its own
title, description, canonical URL and structured data for Google.
"""
import json
import re
from datetime import date
from html import escape
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
SITE = "https://trailnama.vercel.app/"
WA = "918003742763"
PHONE = "+91-8003742763"
EMAIL = "Trailnamaadventures@gmail.com"
IG = "https://www.instagram.com/trailnama_adventures"
FONT = ("https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,600;"
        "1,9..144,600&family=Inter:wght@400;500;600&display=swap")

AGENCY = {
    "@type": "TravelAgency", "@id": SITE + "#agency", "name": "Trailnama Adventures", "url": SITE,
    "logo": SITE + "assets/icons/icon-512.png", "image": SITE + "assets/og.jpg",
    "description": "Guided Himalayan treks, weekend getaways and small-group trips in India.",
    "telephone": PHONE, "email": EMAIL, "areaServed": {"@type": "Country", "name": "India"},
    "sameAs": [IG],
    "founder": {"@type": "Person", "name": "Harsh", "jobTitle": "Founder",
                "sameAs": "https://www.instagram.com/harshbackpack"},
    "contactPoint": {"@type": "ContactPoint", "telephone": PHONE, "contactType": "customer service",
                     "availableLanguage": ["English", "Hindi"]},
}
WEBSITE = {"@type": "WebSite", "@id": SITE + "#website", "url": SITE, "name": "Trailnama Adventures",
           "inLanguage": "en-IN", "publisher": {"@id": SITE + "#agency"}}

NAV = [("home", "", "Home"), ("trips", "trips/", "Trips"), ("pricing", "pricing/", "Pricing"),
       ("gallery", "gallery/", "Gallery"), ("blog", "blog/", "Blog"), ("about", "about/", "About"),
       ("contact", "contact/", "Contact")]

TRIPS = json.loads((SRC / "trips.json").read_text())
PHOTOS = {p["id"]: p for p in json.loads((SRC / "photos.json").read_text())}
KIND_LABEL = {"trek": "Treks", "trip": "Group trips", "weekend": "Weekend"}


def read(p):
    return (SRC / p).read_text()


def include(text, depth=0):
    """Replace {{> name}} with src/partials/name.html (nested allowed)."""
    if depth > 5:
        return text
    return re.sub(r"\{\{>\s*([\w-]+)\s*\}\}",
                  lambda m: include(read(f"partials/{m.group(1)}.html"), depth + 1), text)


def fill(text, values):
    """Replace {{=name}} with generated HTML."""
    return re.sub(r"\{\{=([\w-]+)\}\}", lambda m: values[m.group(1)], text)


def esc(s):
    return escape(str(s), quote=True)


def wa(text):
    return f"https://wa.me/{WA}?text={quote(text, safe='')}"


def fmt_date(iso):
    d = date.fromisoformat(iso)
    return f"{d.day} {d.strftime('%B %Y')}"


# ---------- reusable HTML pieces ----------
def photo(pid, cls="", loading="lazy", alt=None):
    p = PHOTOS[pid]
    c = f' class="{cls}"' if cls else ""
    a = p["alt"] if alt is None else alt
    return (f'<img{c} src="{{{{R}}}}assets/photos/{pid}.jpg" alt="{esc(a)}" width="{p["w"]}" height="{p["h"]}" '
            f'loading="{loading}" decoding="async">')


def lower_name(t):
    return t["name"].lower().replace("himalayan", "Himalayan")


def pid_of(trip):
    return Path(trip["image"]).stem


def price_text(t, long=False):
    if t["price"]:
        return f'From {esc(t["price"])}' + (" per person" if long else "")
    return "Price on request"


def trip_card(t):
    return f"""        <article class="card tilt" data-trip-name="{esc(t['name'])}" data-trip-desc="{esc(t['short'])}" data-trip-img="{t['image']}" data-trip-url="trips/{t['slug']}/">
          <div class="card-media">{photo(pid_of(t))}<span class="pill">{esc(t['pill'])}</span></div>
          <div class="body">
            <h3>{esc(t['name'])}</h3>
            <p>{esc(t['short'])}</p>
            <p class="meta">{esc(t['meta'])}</p>
            <a href="{{{{R}}}}trips/{t['slug']}/" class="link stretch">View trip<span class="sr-only">: {esc(t['name'])}</span> <span aria-hidden="true">→</span></a>
          </div>
        </article>"""


def trip_row(t):
    facts = "".join(f"<div><dt>{esc(k)}</dt><dd>{esc(v)}</dd></div>" for k, v in t["facts"][:3])
    good = "".join(f"<li>{esc(g)}</li>" for g in t["good_for"])
    return f"""      <article class="trip theme-{t['theme']}" id="{t['slug']}" data-kind="{t['kind']}" data-trip-name="{esc(t['name'])}" data-trip-desc="{esc(t['short'])}" data-trip-img="{t['image']}" data-trip-url="trips/{t['slug']}/">
        <a class="trip-media" href="{{{{R}}}}trips/{t['slug']}/" tabindex="-1" aria-hidden="true">{photo(pid_of(t), alt='')}<span class="pill">{esc(t['pill'])}</span><span class="trip-media-cta">View trip <span aria-hidden="true">→</span></span></a>
        <div class="trip-body">
          <h2><a href="{{{{R}}}}trips/{t['slug']}/">{esc(t['name'])}</a></h2>
          <p class="trip-lead">{esc(t['short'])}</p>
          <p>{esc(t['intro'][0])}</p>
          <dl class="facts">{facts}</dl>
          <h3>Good for</h3>
          <ul class="ticks">{good}</ul>
          <div class="trip-cta">
            <a class="btn" href="{{{{R}}}}trips/{t['slug']}/">View trip details<span class="sr-only">: {esc(t['name'])}</span></a>
            <a class="btn btn-outline" href="{wa(f"Hi Trailnama Adventures, when are the next dates for {lower_name(t)}?")}" target="_blank" rel="noopener">Ask for dates<span class="sr-only"> for {esc(lower_name(t))}</span></a>
          </div>
        </div>
      </article>"""


def gallery_items(ids=None):
    out = []
    for pid in ids or PHOTOS:
        p = PHOTOS[pid]
        out.append(f'<button class="g-item" data-lb data-tags="{" ".join(p["tags"])}" data-cap="{esc(p["caption"])}" '
                   f'aria-label="Open photo: {esc(p["caption"])}">{photo(pid)}<span class="cap">{esc(p["caption"])}</span>'
                   f'<span class="g-zoom" aria-hidden="true"><svg viewBox="0 0 24 24"><circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5M11 8.5v5M8.5 11h5"/></svg></span></button>')
    return "\n        ".join(out)


def post_card(p, big=False):
    return f"""        <article class="post-card tilt{' post-card-big' if big else ''}">
          <div class="post-media">{photo(p['image'], alt='')}<span class="pill">{esc(p['tag'])}</span></div>
          <div class="post-body">
            <p class="post-meta"><time datetime="{p['date']}">{fmt_date(p['date'])}</time> · {esc(p['read'])}</p>
            <h3><a class="stretch" href="{{{{R}}}}blog/{p['slug']}/">{esc(p['title'])}</a></h3>
            <p>{esc(p['description'])}</p>
            <span class="link" aria-hidden="true">Read the guide <span>→</span></span>
          </div>
        </article>"""


def crumbs_html(crumbs):
    parts = ['<a href="{{R}}">Home</a>']
    for i, (name, path) in enumerate(crumbs):
        if i == len(crumbs) - 1:
            parts.append(f'<span aria-current="page">{esc(name)}</span>')
        else:
            parts.append(f'<a href="{{{{R}}}}{path}">{esc(name)}</a>')
    return '<nav class="crumbs" aria-label="Breadcrumb">' + '<span aria-hidden="true">/</span>'.join(parts) + "</nav>"


# ---------- blog ----------
def load_posts():
    posts = []
    for f in sorted((SRC / "blog").glob("*.html")):
        text = f.read_text()
        m = re.match(r"<!--meta\s*(\{.*?\})\s*-->\s*", text, re.S)
        meta = json.loads(m.group(1))
        meta["slug"] = f.stem
        meta["body"] = text[m.end():]
        meta["toc"] = re.findall(r'<h2 id="([\w-]+)">(.*?)</h2>', meta["body"])
        posts.append(meta)
    return sorted(posts, key=lambda p: p["date"], reverse=True)


POSTS = load_posts()

# ---------- values used in pages as {{=name}} ----------
GLOBAL = {
    "trip_cards": "\n".join(trip_card(t) for t in TRIPS),
    "trip_rows": "\n".join(trip_row(t) for t in TRIPS),
    "trip_options": "\n".join(f"<option>{esc(t['name'])}</option>" for t in TRIPS) + "\n<option>Custom trip</option>",
    "footer_trips": "\n".join(f'        <li><a href="{{{{R}}}}trips/{t["slug"]}/">{esc(t["name"])}</a></li>' for t in TRIPS),
    "gallery_items": gallery_items(),
    "gallery_teaser": gallery_items(),
    "blog_cards": "\n".join(post_card(p) for p in POSTS[1:]),
    "blog_feature": post_card(POSTS[0], big=True) if POSTS else "",
    "blog_cards_home": "\n".join(post_card(p) for p in POSTS[:3]),
    "price_rows": "\n".join(f"""        <article class="price-card tilt theme-{t['theme']}">
          <div class="price-media">{photo(pid_of(t), alt='')}<span class="pill">{esc(t['pill'])}</span></div>
          <div class="price-body">
            <h3><a href="{{{{R}}}}trips/{t['slug']}/">{esc(t['name'])}</a></h3>
            <p class="price-amount">{price_text(t, True)}</p>
            <ul class="price-facts">{''.join(f'<li><span>{esc(k)}</span>{esc(v)}</li>' for k, v in t['facts'][:3])}</ul>
            <div class="price-cta"><a class="btn btn-sm" href="{wa(f"Hi Trailnama Adventures, could you share the price for {lower_name(t)}? We are __ people, travelling around __.")}" target="_blank" rel="noopener">Get a quote<span class="sr-only"> for {esc(lower_name(t))}</span></a><a class="link" href="{{{{R}}}}trips/{t['slug']}/">Trip details <span aria-hidden="true">→</span></a></div>
          </div>
        </article>""" for t in TRIPS),
}


# ---------- pages ----------
PAGES = [
    {"key": "home", "path": "", "file": "home.html", "nav": "home",
     "title": "Trailnama Adventures | Himalayan Treks & Group Trips in India",
     "description": "Guided Himalayan treks, weekend getaways and small-group trips in India with clear pricing "
                    "and WhatsApp support. Led by trekking creator Harsh (@harshbackpack).",
     "og_title": "Trailnama Adventures | Find your trail beyond the city"},
    {"key": "trips", "path": "trips/", "file": "trips.html", "nav": "trips", "crumbs": [("Trips", "trips/")],
     "title": "Treks & Group Trips | Trailnama Adventures",
     "description": "Himalayan treks, valley and river journeys, weekend getaways and high altitude treks. "
                    "Small groups, a trip lead who knows the route and clear pricing. Ask for the next dates.",
     "og_title": "Treks and group trips | Trailnama Adventures"},
    {"key": "pricing", "path": "pricing/", "file": "pricing.html", "nav": "pricing", "crumbs": [("Pricing", "pricing/")],
     "title": "Trip Prices & What's Included | Trailnama Adventures",
     "description": "How Trailnama trip prices work: what is included, what is not, and how to get a clear quote "
                    "for your dates and group size before you pay.",
     "og_title": "Pricing | Trailnama Adventures"},
    {"key": "gallery", "path": "gallery/", "file": "gallery.html", "nav": "gallery", "crumbs": [("Gallery", "gallery/")],
     "title": "Photo Gallery | Trailnama Adventures",
     "description": "Photos from the trail: Himalayan valleys, snow peaks, waterfalls, rivers and starry nights.",
     "og_title": "Photos from the trail | Trailnama Adventures"},
    {"key": "blog", "path": "blog/", "file": "blog.html", "nav": "blog", "crumbs": [("Blog", "blog/")],
     "title": "Trekking Guides & Tips | Trailnama Adventures Blog",
     "description": "Practical guides for trekkers in India: getting fit for your first trek, packing lists, "
                    "altitude sickness and monsoon safety.",
     "og_title": "Trekking guides and tips | Trailnama Adventures"},
    {"key": "about", "path": "about/", "file": "about.html", "nav": "about", "crumbs": [("About us", "about/")],
     "title": "About Us | Trailnama Adventures, led by Harsh (@harshbackpack)",
     "description": "Trailnama Adventures is led by Harsh, a trekking creator and mountain athlete. "
                    "Small groups, honest pricing and well-planned days outdoors.",
     "og_title": "About Trailnama Adventures"},
    {"key": "contact", "path": "contact/", "file": "contact.html", "nav": "contact", "crumbs": [("Contact", "contact/")],
     "title": "Contact Trailnama Adventures | Plan Your Trek on WhatsApp",
     "description": "Plan your trek or group trip with Trailnama Adventures. WhatsApp +91 80037 42763, "
                    "email Trailnamaadventures@gmail.com or send an enquiry.",
     "og_title": "Contact Trailnama Adventures"},
    {"key": "faq", "path": "faq/", "file": "faq.html", "nav": "", "crumbs": [("FAQ", "faq/")],
     "title": "FAQ: Booking, Safety & Packing | Trailnama Adventures",
     "description": "Answers to common questions about booking a trek, fitness, safety, payments, cancellations "
                    "and what to pack.",
     "og_title": "Frequently asked questions | Trailnama Adventures"},
    {"key": "privacy", "path": "privacy/", "file": "privacy.html", "nav": "", "crumbs": [("Privacy policy", "privacy/")],
     "title": "Privacy Policy | Trailnama Adventures",
     "description": "How Trailnama Adventures handles the information you share with us.",
     "og_title": "Privacy policy | Trailnama Adventures"},
    {"key": "terms", "path": "terms/", "file": "terms.html", "nav": "", "crumbs": [("Terms and conditions", "terms/")],
     "title": "Terms & Conditions | Trailnama Adventures",
     "description": "The terms that apply when you book a trip with Trailnama Adventures.",
     "og_title": "Terms and conditions | Trailnama Adventures"},
]


def trip_page(t):
    others = [o for o in TRIPS if o is not t]
    li = lambda items: "".join(f"<li>{esc(i)}</li>" for i in items)
    values = {
        "slug": t["slug"], "theme": t["theme"], "name": esc(t["name"]), "pill": esc(t["pill"]),
        "tagline": esc(t["tagline"]), "short": esc(t["short"]),
        "hero_img": photo(pid_of(t), loading="eager"),
        "hero_bg": f'{{{{R}}}}{t["image"]}',
        "intro": "".join(f"<p>{esc(p)}</p>" for p in t["intro"]),
        "facts": "".join(f'<div><dt>{esc(k)}</dt><dd>{esc(v)}</dd></div>' for k, v in t["facts"]),
        "highlights": "".join(f'<li class="hl"><span class="hl-n">{i + 1:02d}</span><div><h3>{esc(a)}</h3><p>{esc(b)}</p></div></li>'
                              for i, (a, b) in enumerate(t["highlights"])),
        "day": "".join(f'<li><b aria-hidden="true"></b><div><strong>{esc(a)}</strong><span>{esc(b)}</span></div></li>' for a, b in t["day"]),
        "good_for": li(t["good_for"]), "included": li(t["included"]), "excluded": li(t["excluded"]), "pack": li(t["pack"]),
        "faqs": "\n".join(f"      <details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in t["faqs"]),
        "gallery": gallery_items(t["gallery"]),
        "related": "\n".join(trip_card(o) for o in others),
        "price": price_text(t, True),
        "wa_dates": wa(f"Hi Trailnama Adventures, when are the next dates for {lower_name(t)}?"),
        "wa_price": wa(f"Hi Trailnama Adventures, could you share the price and dates for {lower_name(t)}?"),
        "enquire": f"{{{{R}}}}contact/?trip={quote(t['name'])}#enquiry",
        "crumbs": crumbs_html([("Trips", "trips/"), (t["name"], f"trips/{t['slug']}/")]),
    }
    return fill(read("templates/trip.html"), values)


def post_page(p):
    more = [o for o in POSTS if o is not p][:3]
    values = {
        "title": esc(p["title"]), "description": esc(p["description"]), "tag": esc(p["tag"]), "read": esc(p["read"]),
        "date": p["date"], "date_text": fmt_date(p["date"]),
        "cover": photo(p["image"], loading="eager"), "cover_bg": f"{{{{R}}}}assets/photos/{p['image']}.jpg",
        "caption": esc(PHOTOS[p["image"]]["caption"]),
        "toc": "".join(f'<li><a href="#{i}">{esc(re.sub("<[^>]+>", "", h))}</a></li>' for i, h in p["toc"]),
        "body": p["body"],
        "share_wa": "https://wa.me/?text=" + quote(f"{p['title']} {SITE}blog/{p['slug']}/", safe=""),
        "url": f"{SITE}blog/{p['slug']}/",
        "more": "\n".join(post_card(o) for o in more),
        "crumbs": crumbs_html([("Blog", "blog/"), (p["title"], f"blog/{p['slug']}/")]),
    }
    return fill(read("templates/post.html"), values)


for t in TRIPS:
    PAGES.append({
        "key": "trip", "path": f"trips/{t['slug']}/", "html": trip_page(t), "nav": "trips",
        "crumbs": [("Trips", "trips/"), (t["name"], f"trips/{t['slug']}/")], "trip": t,
        "title": f"{t['name']} | Trailnama Adventures",
        "description": f"{t['short']} Small groups, a trip lead who knows the route and a clear price before you pay.",
        "og_title": f"{t['name']} with Trailnama Adventures", "og_image": t["image"]})
for p in POSTS:
    PAGES.append({
        "key": "post", "path": f"blog/{p['slug']}/", "html": post_page(p), "nav": "blog",
        "crumbs": [("Blog", "blog/"), (p["title"], f"blog/{p['slug']}/")], "post": p,
        "title": f"{p['title']} | Trailnama Adventures", "description": p["description"],
        "og_title": p["title"], "og_image": f"assets/photos/{p['image']}.jpg", "og_type": "article"})


def jsonld(page, body):
    graph = [AGENCY, WEBSITE]
    url = SITE + page["path"]
    if page.get("crumbs"):
        items = [("Home", "")] + page["crumbs"]
        graph.append({"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + p} for i, (n, p) in enumerate(items)]})
    if page["key"] in ("home", "trips", "pricing"):
        graph.append({"@type": "ItemList", "name": "Trailnama trips", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "url": f"{SITE}trips/{t['slug']}/"} for i, t in enumerate(TRIPS)]})
    if page["key"] == "trip":
        t = page["trip"]
        node = {"@type": "TouristTrip", "name": t["name"], "description": t["short"], "url": url,
                "image": SITE + t["image"], "touristType": t["good_for"], "provider": {"@id": SITE + "#agency"}}
        graph.append(node)
    if page["key"] == "post":
        p = page["post"]
        graph.append({"@type": "BlogPosting", "headline": p["title"], "description": p["description"],
                      "image": f"{SITE}assets/photos/{p['image']}.jpg", "datePublished": p["date"], "dateModified": p["date"],
                      "url": url, "mainEntityOfPage": url, "inLanguage": "en-IN",
                      "author": {"@id": SITE + "#agency"}, "publisher": {"@id": SITE + "#agency"}})
    if page["key"] == "blog":
        graph.append({"@type": "Blog", "url": url, "name": "Trailnama Adventures blog", "blogPost": [
            {"@type": "BlogPosting", "headline": p["title"], "url": f"{SITE}blog/{p['slug']}/", "datePublished": p["date"]}
            for p in POSTS]})
    if page["key"] == "about":
        graph.append({"@type": "AboutPage", "url": url, "name": page["title"], "about": {"@id": SITE + "#agency"}})
    if page["key"] == "contact":
        graph.append({"@type": "ContactPage", "url": url, "name": page["title"]})
    if page["key"] == "gallery":
        graph.append({"@type": "ImageGallery", "url": url, "name": page["title"], "image": [
            {"@type": "ImageObject", "contentUrl": f"{SITE}assets/photos/{k}.jpg", "caption": v["caption"]} for k, v in PHOTOS.items()]})
    faqs = re.findall(r"<details><summary>(.*?)</summary><p>(.*?)</p></details>", body)
    if faqs and page["key"] in ("faq", "trip"):
        strip = lambda s: re.sub(r"<[^>]+>", "", s).replace("&amp;", "&").replace("&#x27;", "'")
        graph.append({"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": strip(q), "acceptedAnswer": {"@type": "Answer", "text": strip(a)}} for q, a in faqs]})
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, indent=1, ensure_ascii=False)


def nav_html(active):
    current = ' class="active" aria-current="page"'
    return "\n".join(
        f'      <a href="{{{{R}}}}{href}"{current if key == active else ""}>{label}</a>'
        for key, href, label in NAV)


def render(page):
    depth = page["path"].count("/")
    R = "../" * depth
    body = page.get("html") or read(f"pages/{page['file']}")
    values = dict(GLOBAL, crumbs=crumbs_html(page.get("crumbs", [])))
    body = fill(include(body), values)
    url = SITE + page["path"]
    og_img = SITE + page.get("og_image", "assets/og.jpg")
    is_default_og = "og_image" not in page
    og_size = ('<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n'
               if is_default_og else "")
    head = f"""<!doctype html>
<html lang="en-IN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(page['title'])}</title>
<meta name="description" content="{esc(page['description'])}">
<meta name="robots" content="index, follow, max-image-preview:large">
<link rel="canonical" href="{url}">
<meta name="theme-color" content="#22120e">

<meta property="og:type" content="{page.get('og_type', 'website')}">
<meta property="og:locale" content="en_IN">
<meta property="og:site_name" content="Trailnama Adventures">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{esc(page['og_title'])}">
<meta property="og:description" content="{esc(page['description'])}">
<meta property="og:image" content="{og_img}">
{og_size}<meta property="og:image:alt" content="{esc(page['og_title'])}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(page['og_title'])}">
<meta name="twitter:description" content="{esc(page['description'])}">
<meta name="twitter:image" content="{og_img}">

<link rel="icon" href="{R}favicon.ico" sizes="any">
<link rel="icon" href="{R}assets/icons/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="{R}assets/icons/apple-touch-icon.png">
<link rel="manifest" href="{R}site.webmanifest">

{read('partials/intro-script.html').strip()}

<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="preload" as="style" href="{FONT}">
<link rel="stylesheet" href="{FONT}" media="print" onload="this.media='all'">
<noscript><link rel="stylesheet" href="{FONT}"></noscript>
<link rel="stylesheet" href="{R}styles.css">

<script type="speculationrules">{{"prerender":[{{"where":{{"and":[{{"href_matches":"/*"}},{{"not":{{"href_matches":"/assets/*"}}}}]}},"eagerness":"moderate"}}]}}</script>
<script type="application/ld+json">
{jsonld(page, body)}
</script>
</head>
<body data-page="{page['key']}"{f' class="theme-{page["trip"]["theme"]}"' if page["key"] == "trip" else ""}>
<div id="top" tabindex="-1"></div>

{include(read('partials/loader.html')).strip()}

<a class="skip" href="#main">Skip to content</a>
<div class="progress" aria-hidden="true"><i></i></div>

<header class="nav">
  <div class="nav-inner">
    <a href="{{{{R}}}}" class="brand" aria-label="Trailnama Adventures home"><img src="{{{{R}}}}assets/logo-crop.jpeg" alt="Trailnama Adventures" width="56" height="48"></a>
    <button class="menu-btn" aria-label="Menu" aria-expanded="false" aria-controls="links"><span></span><span></span><span></span></button>
    <nav class="links" id="links" aria-label="Main">
{nav_html(page['nav'])}
      <a href="{{{{R}}}}contact/#enquiry" class="btn btn-sm">Enquire</a>
    </nav>
  </div>
</header>

<main id="main">
"""
    tail = f"""</main>

{fill(include(read('partials/footer.html')), values).strip()}

{include(read('partials/floats.html')).strip()}

<script src="{{{{R}}}}content.js"></script>
<script src="{{{{R}}}}script.js"></script>
<script src="{{{{R}}}}motion.js"></script>
</body>
</html>
"""
    html = head + body.rstrip() + "\n" + tail
    html = html.replace("{{R}}", R).replace("{{year}}", str(date.today().year))
    leftover = re.findall(r"\{\{[^}]*\}\}", html)
    if leftover:
        raise SystemExit(f"unfilled placeholders in {page['path'] or 'home'}: {leftover[:5]}")
    out = ROOT / page["path"] / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html)
    return out


def sitemap():
    today = date.today().isoformat()
    urls = []
    for p in PAGES:
        weekly = p["key"] in ("home", "trips", "blog", "trip")
        prio = "1.0" if p["key"] == "home" else "0.3" if p["key"] in ("privacy", "terms") else "0.8"
        urls.append(f"""  <url>
    <loc>{SITE}{p['path']}</loc>
    <lastmod>{p['post']['date'] if p['key'] == 'post' else today}</lastmod>
    <changefreq>{'weekly' if weekly else 'monthly'}</changefreq>
    <priority>{prio}</priority>
  </url>""")
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(urls) + "\n</urlset>\n")


if __name__ == "__main__":
    for p in PAGES:
        print("built", render(p).relative_to(ROOT))
    sitemap()
    print("built sitemap.xml")
