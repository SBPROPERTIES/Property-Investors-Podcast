"""Build the static catalog and HTML. Run from the repository root."""

from pathlib import Path
import re, json, shutil, datetime
from html import escape as e
from guides import guides
from editorial import notes
from resources import tools, toolurl, tool_for
from chapter_data import seconds
from discovery import publish, anchor

root = Path("dist")
# The compact GitHub transfer keeps media together for easier upload.
if Path("assets.zip").is_file():
    from zipfile import ZipFile

    with ZipFile("assets.zip") as bundle:
        for entry in bundle.namelist():
            assert (
                entry.startswith("assets/")
                and ".." not in Path(entry).parts
                and Path(entry).suffix in {".txt", ".svg", ".webp", ".woff2"}
            )
        bundle.extractall(root)
if (root / "watch").exists():
    shutil.rmtree(root / "watch")
host = "https://propertyinvestorspodcast.com/"


def data(name):
    return json.loads(Path("content/" + name + ".json").read_text())


channels, videos, companies, featured = map(
    data, ["channels", "videos", "companies", "featured"]
)
for v in data("selected") + featured:
    if not any(x["id"] == v["id"] for x in videos):
        videos.append(v)
topics = {
    "Buy to let": r"buy.to.let|\bbtl\b|landlord|tenant|rental|rent\b",
    "HMOs": r"hmo|house.share|co.living",
    "BRRR": r"brr|refinanc",
    "Flipping": r"\bflip|refurb|renovat|rip.out|conversion",
    "Finance": r"mortgag|tax|financ|bank|lending|bridg|interest rate|limited company",
    "Market news": r"market|news|2027|house price|budget|forecast|update",
    "Auctions": r"auction",
    "Development": r"develop|planning|build|commercial",
    "Scotland": r"scott|glasgow|edinburgh|dundee|aberdeen",
}
for v in videos:
    v["tags"] = [
        k
        for k, r in topics.items()
        if re.search(r, v["t"] + " " + channels[v["c"]][0], re.I)
    ]
    v["local"] = (root / ("assets/thumbs/" + v["id"] + ".webp")).exists()


selected = [v for v in videos if v["id"] in notes]


def channel_slug(i):
    return "channels/" + re.sub("[^a-z0-9]+", "-", channels[i][0].lower()).strip("-")


def pack(d):
    return json.dumps(d, ensure_ascii=False, separators=(",", ":")).replace(
        "<", "\\u003c"
    )


(root / "catalog.js").write_text(
    "window.PIP="
    + pack(
        dict(
            ch=channels,
            vid=[{k: v for k, v in row.items() if k != "chapters"} for row in videos],
            modes={k: toolurl(k) for k in tools},
            creatorPaths=[channel_slug(i) for i in range(len(channels))],
            curated=list(notes),
            co=companies,
            feature=featured,
            topics=list(topics),
            guides=[g[:5] for g in guides],
        )
    )
    + ";"
)
(root / ".nojekyll").touch()
(root / "CNAME").write_text("propertyinvestorspodcast.com\n")
(root / "robots.txt").write_text(
    "User-agent: *\nAllow: /\nSitemap: "
    + host
    + "sitemap.xml\nSitemap: "
    + host
    + "video-sitemap.xml\n"
)
logo = '<img src="@assets/mark.svg" width="43" height="43" alt=""><span>Property Investors<small>PODCAST</small></span>'
nav = [
    ("", "Discover"),
    ("channels", "Channels"),
    ("directory", "Directory"),
    ("calculators", "Calculators"),
    ("blog", "Guides"),
]


def sb(slot):
    return (
        "https://sbproperties.uk/?utm_source=propertyinvestorspodcast.com&amp;utm_medium=referral&amp;utm_campaign=scotland_property&amp;utm_content="
        + slot
        + "#contact"
    )


def promo(slot):
    return f"""<aside class="promo"><div><div class="kicker">Featured buyer · SB Properties</div><h2>Selling a property in Scotland?</h2><p>Compare a direct cash offer with the cost of selling on the open market.</p></div><div class="buttons"><a class="btn lime" href="{sb(slot)}">Get a cash offer</a><a href="@selling-in-scotland/" class="textlink">Compare sale options</a></div></aside>"""


def icon(name):
    return '<i data-icon="' + name + '"></i>'


def listing(g):
    return f"""<a class="story" href="@{g[0]}/"><img alt="" loading="lazy" src="@assets/{g[3]}.webp"><span class="kicker">{e(g[1])}</span><h3>{e(g[2])}</h3><p>{e(g[4])}</p></a>"""


def head(title, desc):
    return f'<div class="intro"><h1>{e(title)}</h1><p>{e(desc)}</p></div>'


def txtdate(v):
    return datetime.date.fromisoformat(v["d"][:10]).strftime("%d %b %Y").lstrip("0")


def cover(v):
    return (
        "@assets/thumbs/" + v["id"] + ".webp"
        if v["local"]
        else "https://i.ytimg.com/vi/" + v["id"] + "/mqdefault.jpg"
    )


def item(v):
    return f"""<a href="@watch/{v['id']}/" class="fallback"><img loading="lazy" alt="" src="{cover(v)}"><b>{e(v['t'])}</b><p>{e(channels[v['c']][0])} · {txtdate(v)}</p></a>"""


links = []


def page(
    route,
    title,
    desc,
    body,
    key="",
    kind="WebPage",
    schema=None,
    coverimg=host + "assets/london.webp",
    index=True,
):
    dest = root / route
    dest.mkdir(parents=True, exist_ok=True)
    prefix = "../" * len(Path(route).parts) or "./"
    url = host + (route + "/" if route else "")
    if index:
        links.append(url)
    navs = "".join(
        f'<a href="@{path+"/" if path else ""}" '
        + ('aria-current="page"' if (key or route) == (path or "discover") else "")
        + f">{label}</a>"
        for path, label in nav
    )
    meta = {
        "@context": "https://schema.org",
        "@type": kind,
        "name": title,
        "url": url,
        "description": desc,
        **(schema or {}),
    }
    meta["inLanguage"] = "en-GB"
    meta["isPartOf"] = {
        "@type": "WebSite",
        "@id": host + "#site",
        "name": "Property Investors Podcast",
        "url": host,
    }
    if kind == "Article":
        meta["publisher"] = {
            "@type": "Organization",
            "name": "Property Investors Podcast",
            "url": host + "about/",
        }
    trail = ""
    if route:
        parent = {
            "watch": ("episodes", "Episode notes"),
            "blog": ("blog", "Guides"),
            "calculators": ("calculators", "Calculators"),
            "scotland": ("directory", "Directory"),
            "creator": ("channels", "Channels"),
        }.get(key)
        seq = [("", "Discover")]
        if key == "watch" and not index:
            parent = ("channels", "Channels")
        if parent and parent[0] != route:
            seq.append(parent)
        seq.append((route, title))
        crumbs_ld = {
            "@context": "https://schema.org",
            "@type": "BreadcrumbList",
            "itemListElement": [
                {
                    "@type": "ListItem",
                    "position": pos,
                    "name": label,
                    "item": host + (path + "/" if path else ""),
                }
                for pos, (path, label) in enumerate(seq, 1)
            ],
        }
        trail = '<script type="application/ld+json">' + pack(crumbs_ld) + "</script>"
    else:
        trail = (
            '<script type="application/ld+json">'
            + pack(
                {
                    "@context": "https://schema.org",
                    "@type": "WebSite",
                    "@id": host + "#site",
                    "url": host,
                    "name": "Property Investors Podcast",
                }
            )
            + "</script>"
        )
    if kind == "Article":
        meta.update(
            dateModified="2026-12-14",
            author={
                "@type": "Organization",
                "name": "Property Investors Podcast",
                "url": host + "about/",
            },
            mainEntityOfPage=url,
        )
    meta_desc = desc if len(desc) < 164 else desc[:158].rsplit(" ", 1)[0] + "…"
    block = f"""<!doctype html><html lang="en-GB"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)} | Property Investors Podcast</title><meta name="description" content="{e(meta_desc)}"><link rel="canonical" href="{url}">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{url}"><meta property="og:image" content="{coverimg}"><meta name="twitter:card" content="summary_large_image"><meta name="theme-color" content="#0c0e10">
{'<meta name="robots" content="max-image-preview:large,max-video-preview:-1">' if index else '<meta name="robots" content="noindex">'}
<link rel="icon" href="@assets/mark.svg"><link rel="preload" href="@assets/dm.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="@style.css">
<script type="application/ld+json">{pack(meta)}</script>{trail}<script defer src="@catalog.js"></script><script defer src="@app.js"></script></head>
<body data-page="{key or route}" data-root="{prefix}"><a class="skip" href="#main">Skip to content</a>
<header><div class="wrap top"><a href="@" class="brand">{logo}</a><nav id="nav">{navs}</nav>
<div class="actions"><button id="searchOpen" aria-label="Search videos, channels and companies" title="Search (/)">{icon('search')}</button><a class="saved" href="@saved/" aria-label="Saved">{icon('bookmark')}<span>Saved</span></a><a class="sell" href="{sb('header')}">{icon('home')}Sell a property</a><button aria-label="Menu" id="menu" aria-expanded="false" aria-controls="nav">{icon('menu')}</button></div></div></header>
<main id="main" class="wrap">{body}</main>
<footer><div class="wrap"><div class="line"><a class="brand" href="@">{logo}</a><div class="buttons"><a href="@directory/">Directory</a><a href="@blog/">Guides</a><a href="@episodes/">Episode notes</a><a href="@shorts/">Shorts</a><a href="@directory/scotland/">Scotland</a><a href="@about/">About & privacy</a><a href="{sb('footer')}">SB Properties</a></div></div><p>Videos belong to their respective YouTube creators. Listings are for research only. SB Properties is our featured commercial link.</p><button class="textlink" id="privacy">Analytics preferences</button></div></footer>
<dialog id="dialog"></dialog><div id="toast" role="status"></div></body></html>"""
    block = re.sub(
        r'<a ([^>]*?)href="https://sbproperties.uk/',
        r'<a rel="sponsored" \1href="https://sbproperties.uk/',
        block,
    )
    (dest / "index.html").write_text(re.sub(r'(?<=href=")@|(?<=src=")@', prefix, block))


def banner():
    v = featured[0]
    return f"""<section class="hero" id="hero" aria-label="Featured videos"><img class="scene" src="@assets/london.webp" alt="" fetchpriority="high"><div class="copy"><div class="kicker">{icon('wave')} Featured video</div><h1>{e(v['headline'])}</h1><div class="by"><img src="@assets/channels/{v['c']}.webp" width="30" height="30" alt="">{e(channels[v['c']][0])} · {txtdate(v)} · {v['l']}</div><a class="btn lime" href="@watch/{v['id']}/">Watch now</a></div></section>"""


def feed(short=False):
    return (
        '<section id="feed"><h2>Explore videos</h2><div class="grid">'
        + "".join(item(v) for v in [v for v in videos if v["s"] == short][:12])
        + "</div></section>"
    )


def crumbs(parent, slug, label):
    return f'<div class="crumb"><a href="@">Discover</a><span>/</span><a href="@{slug}/">{e(parent)}</a><span>/</span>{e(label)}</div>'


def accordion(rows):
    return (
        '<section class="faq"><h2>Questions and answers</h2>'
        + "".join(
            f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>"
            for q, a in rows
        )
        + "</section>"
    )


def tool_links():
    return (
        '<div class="tool-links">'
        + "".join(
            f'<a href="@{toolurl(k)}"><strong>{e(t[1])}</strong><p>{e(t[2])}</p></a>'
            for k, t in tools.items()
        )
        + "</div>"
    )


def picks(rows, title="Watch with notes"):
    return (
        f'<section class="picks"><h2>{e(title)}</h2><div class="grid">'
        + "".join(item(v) for v in rows)
        + "</div></section>"
    )


def slim(v):
    return f"""<a class="mini" href="@watch/{v['id']}/"><img width="128" height="72" loading="lazy" src="{cover(v)}" alt=""><span><b>{e(v['t'])}</b><small>{e(channels[v['c']][0])}</small></span></a>"""


def guide_card(g):
    return f"""<aside class="readnext"><span class="kicker">Related guide</span><a href="@{g[0]}/">{e(g[2])}</a><p>{e(g[4])}</p></aside>"""


def category(v):
    return notes[v["id"]][0] if v["id"] in notes else tool_for(v)


def topic_picks(k):
    return [x for x in selected if category(x) == k]


guide_modes = [
    "sale",
    "rental",
    "rental",
    "rental",
    "loan",
    "flip",
    "sale",
    "sale",
    "flip",
    "recycle",
]


def guide_links(i):
    key = guide_modes[i]
    more = {
        0: [6, 7, 8],
        1: [9, 4],
        2: [1, 6],
        3: [1, 5],
        4: [9, 5],
        5: [8, 4],
        6: [0, 7],
        7: [0, 6],
        8: [0, 9],
        9: [1, 4],
    }[i]
    refs = {
        0: [
            (
                "Home Report rules and exceptions",
                "https://www.mygov.scot/sell-home/first-steps",
            )
        ],
        6: [
            (
                "Closing dates and offers",
                "https://www.mygov.scot/sell-home/closing-date-and-offers",
            )
        ],
        7: [
            (
                "When missives become binding",
                "https://www.mygov.scot/sell-home/missives",
            ),
            (
                "Home Report rules and exceptions",
                "https://www.mygov.scot/sell-home/first-steps",
            ),
        ],
    }
    links = "".join(
        f'<a class="textlink" href="{u}">{e(label)}</a>' for label, u in refs.get(i, [])
    )
    return (
        f'<section class="reading"><div class="buttons">{links}</div><h2>Further reading</h2>'
        + "".join(
            f'<a class="textlink" href="@{guides[j][0]}/">{e(guides[j][2])}</a>'
            for j in more
        )
        + "</section>"
    )


def calculator_pages():
    for k, (slug, title, desc, method, heading, example, faq, gi) in tools.items():
        body = crumbs(
            "Calculators", "calculators", title.split(" calculator")[0]
        ) + head(title, desc)
        body += f'<section id="calc" data-mode="{k}"><noscript>Enable JavaScript to change the example figures.</noscript></section>'
        body += f'<section class="method"><article><span class="kicker">Worked example</span><h2>{e(heading)}</h2><p>{e(example)}</p><h3>How the calculation works</h3><p>{e(method)}</p><small>Illustrations in pounds, before income or gains tax. Enter your own taxes, costs and quotes. Seek independent advice before committing.</small></article>{accordion(faq)}</section>'
        body += guide_card(guides[9 if k == "recycle" else 8 if k == "flip" else gi])
        if k == "sale":
            body += promo("calculator-sale")
        body += picks(topic_picks(k)[:4])
        page(toolurl(k).rstrip("/"), title, desc, body, "calculators", "WebPage")


def channel_pages():
    for i, (name, cid) in enumerate(channels):
        rows = [v for v in videos if v["c"] == i]
        videos_only = [v for v in rows if not v["s"]]
        shorts = [v for v in rows if v["s"]]
        body = (
            crumbs("Channels", "channels", name)
            + f'<section class="intro" data-creator="{i}"><h1>{e(name)}</h1><div class="buttons"><img src="@assets/channels/{i}.webp" alt="" class="avatar"><button class="btn" data-toggle="following" data-id="{i}">Follow</button><a class="btn" href="https://www.youtube.com/channel/{cid}">Visit YouTube</a></div></section>'
        )
        for group, label in [(videos_only, "Videos"), (shorts, "Shorts")]:
            if group:
                body += picks(group, label)
        page(
            channel_slug(i),
            name + " videos and Shorts",
            f"Browse {len(rows)} uploads from {name}. Open individual episodes or follow this channel in your saved library.",
            body + promo("channel"),
            "creator",
            "CollectionPage",
            index=False,
        )


def scotland():
    options = [
        (
            "Cash buyers",
            "Ask who will be named as the buyer, when funds can be evidenced and whether the price may change after an inspection. Compare the offer with the amount left after an open-market sale.",
        ),
        (
            "Estate agents",
            "Request two valuations with recent comparable sales. Ask whether the fee includes VAT, photography, portal listings and accompanied viewings.",
        ),
        (
            "Surveying",
            "For a Home Report or a valuation, check availability and ask how recent common repairs or outstanding notices will be recorded.",
        ),
        (
            "Research",
            "Check previous sales for the same type of property. Confirm the correct flat, sale date and whether conditions have changed since the transaction.",
        ),
    ]
    body = head(
        "Selling a home in Scotland",
        "Compare cash buyers, estate agents and surveyors. Check the likely proceeds and the terms of each offer before agreeing a date.",
    )
    body += '<div class="buttons"><a class="btn lime" href="@calculators/house-sale-proceeds/">Compare sale proceeds</a><a class="btn" href="@directory/?area=Scotland">All Scottish listings</a></div>'
    body += '<section class="route-grid">'
    for label, check in options:
        cards = "".join(
            f'<li><a href="{sb("scottish-directory") if i==0 else e(u)}">{e(n)}</a>{" · Featured buyer" if i==0 else ""}</li>'
            for i, (n, u, c, r, t) in enumerate(companies)
            if c == label and r == "Scotland"
        )
        body += f"<article><h2>{label}</h2><p>{e(check)}</p><ul>{cards}</ul></article>"
    body += "</section><p>SB Properties has a promotional placement. Listings are starting points for research. Check identity, professional status and terms independently.</p>"
    body += (
        '<div class="stories">'
        + "".join(listing(guides[i]) for i in [0, 6, 7])
        + "</div>"
        + promo("scottish-selling")
    )
    page(
        "directory/scotland",
        "Selling a home in Scotland | Compare buyers and agents",
        "Compare Scottish sale routes, find local providers and check net proceeds, asking prices and offer conditions.",
        body,
        "scotland",
        "CollectionPage",
    )


def watch_pages():
    for v in videos:
        key = v["id"]
        name = channels[v["c"]][0]
        poster = f"https://i.ytimg.com/vi/{key}/hqdefault.jpg"
        embed = f"https://www.youtube-nocookie.com/embed/{key}"
        mode = category(v)
        entry = notes.get(key)
        g = guides[
            {"recycle": 9, "flip": 8, "sale": 0, "loan": 4, "rental": 1}.get(mode, 2)
        ]
        if "epc" in v["t"].lower():
            g = guides[5]
        cs = v.get("chapters", [])
        desc = entry[1] if entry else f'{name} · {v["t"]}. Published {txtdate(v)}.'
        context = ""
        if entry:
            _, summary, first, second, q, a = entry
            context = f"""<section class="analysis"><span class="kicker">Viewing notes</span><h2>What this episode covers</h2><p>{e(summary)}</p><small>Based on the creator’s description and chapter information where available. Figures in the discussion are the creator’s claims.</small><h2>What to check</h2><ul><li>{e(first)}</li><li>{e(second)}</li></ul><div class="worked"><span class="kicker">Our worked example</span><h3>{e(q)}</h3><p>{e(a)}</p></div></section>"""
        if not entry and mode:
            context += (
                f'<section class="analysis"><h2>Try the numbers</h2><p>{e(tools[mode][4])}</p><p>{e(tools[mode][5])}</p>'
                + accordion(tools[mode][6])
                + "</section>"
            )
        if mode:
            context += f'<a class="btn lime toolbutton" href="@{toolurl(mode)}">{e(tools[mode][1])}</a>'
        rail = ""
        if cs:
            rail = (
                '<section class="chapterbox"><h2>Chapters</h2><div class="chapters">'
                + "".join(
                    f'<a data-time="{s}" class="chapter" href="?t={s}"><time>{s//60}:{s%60:02}</time>{e(t)}</a>'
                    for s, t in cs
                )
                + "</div></section>"
            )
        related = sorted(
            [x for x in videos if x != v],
            key=lambda x: (
                x["id"] in notes and category(x) == mode and bool(mode),
                len(set(x["tags"]) & set(v["tags"])),
                v["c"] == x["c"],
                x["d"],
            ),
            reverse=True,
        )[:4]
        rail += (
            '<section class="upcoming"><h2>Watch next</h2>'
            + "".join(map(slim, related))
            + "</section>"
        )
        if mode == "sale" or "Scotland" in v["tags"]:
            rail += f'<aside class="local"><span class="kicker">Featured buyer</span><h3>Selling in Scotland?</h3><p>Compare a written offer from SB Properties with your likely sale proceeds.</p><a class="textlink" href="{sb("scotland-video")}">Request a cash offer</a><a href="@directory/scotland/">Explore other routes</a></aside>'
        body = (
            (
                crumbs("Episode notes", "episodes", name)
                if entry
                else crumbs("Channels", "channels", name)
            )
            + f"""<section class="watch episode" data-video="{key}"><div class="episode-main"><div id="player"><iframe src="{embed}" title="{e(v['t'])}" referrerpolicy="strict-origin-when-cross-origin" allow="autoplay; encrypted-media; picture-in-picture; fullscreen" allowfullscreen></iframe></div><h1>{e(v['t'])}</h1><div class="by"><a href="@{channel_slug(v['c'])}/"><img class="avatar" alt="" src="@assets/channels/{v['c']}.webp">{e(name)}</a><em></em>{txtdate(v)}{(' · '+v['l']) if v['l'] else ''}</div><div id="watchTools"><a class="textlink" href="https://www.youtube.com/watch?v={key}">Watch on YouTube</a></div>{context}{guide_card(g)}</div><aside class="rail">{rail}</aside></section>"""
        )
        if mode != "sale" and "Scotland" not in v["tags"]:
            body += promo("watch")
        schema = {
            "uploadDate": v["d"],
            "thumbnailUrl": poster,
            "embedUrl": embed,
            "author": {
                "@type": "Organization",
                "name": name,
                "url": "https://www.youtube.com/channel/" + channels[v["c"]][1],
            },
        }
        if v["l"]:
            schema["duration"] = "PT" + str(seconds(v["l"])) + "S"
        if cs and entry:
            schema["hasPart"] = [
                {
                    "@type": "Clip",
                    "name": t,
                    "startOffset": s,
                    "url": host + "watch/" + key + "/?t=" + str(s),
                }
                for s, t in cs
            ]
        page(
            "watch/" + key,
            v["t"],
            desc,
            body,
            "watch",
            "VideoObject",
            schema,
            poster,
            index=bool(entry),
        )


def make_video_map():
    import xml.etree.ElementTree as etree

    doc = etree.Element(
        "urlset",
        xmlns="http://www.sitemaps.org/schemas/sitemap/0.9",
        **{"xmlns:video": "http://www.google.com/schemas/sitemap-video/1.1"},
    )
    for v in selected:
        key = v["id"]
        row = etree.SubElement(doc, "url")
        etree.SubElement(row, "loc").text = host + "watch/" + key + "/"
        video = etree.SubElement(row, "video:video")
        fields = {
            "thumbnail_loc": f"https://i.ytimg.com/vi/{key}/hqdefault.jpg",
            "title": v["t"],
            "description": notes[key][1],
            "player_loc": "https://www.youtube-nocookie.com/embed/" + key,
            "publication_date": v["d"],
        }
        if v["l"]:
            fields["duration"] = str(seconds(v["l"]))
        for k, value in fields.items():
            etree.SubElement(video, "video:" + k).text = value
    etree.ElementTree(doc).write(
        root / "video-sitemap.xml", encoding="utf-8", xml_declaration=True
    )


page(
    "",
    "UK property investment videos, channels and tools",
    "Explore UK property investing videos, follow channels, research property companies and test rental deals.",
    banner()
    + feed()
    + '<div class="pathways"><a href="@episodes/">Episode notes</a><a href="@directory/scotland/">Selling in Scotland</a><a href="@calculators/buy-to-let-yield/">Check rental yield</a></div>'
    + promo("discover")
    + '<div class="line"><h2>Investor guides</h2><a class="textlink" href="@blog/">All guides</a></div><section class="stories">'
    + "".join(map(listing, guides[:3]))
    + "</section>",
    "discover",
    "CollectionPage",
)
page(
    "shorts",
    "UK property Shorts",
    "Browse short clips from property channels.",
    head("Property Shorts", "Short clips from UK property channels.")
    + feed(True)
    + promo("shorts"),
    kind="CollectionPage",
)
page(
    "channels",
    "Property channels",
    "Explore UK property YouTube creators and save your own channel list.",
    head(
        "Channels",
        f"Browse {len(channels)} property channels. Follow your favourites to build a personal video feed.",
    )
    + '<section id="channels">'
    + "".join(
        f'<p><a href="@{channel_slug(i)}/">{e(n)}</a></p>'
        for i, (n, id) in enumerate(channels)
    )
    + "</section>"
    + promo("channels"),
    kind="CollectionPage",
)
page(
    "directory",
    "UK property company directory",
    "Find property buyers, estate agents, lenders, auction houses, surveyors and research tools across the UK.",
    head(
        "Property directory",
        f"Explore {len(companies)} companies and resources by service or location. Check current coverage and terms with each provider.",
    )
    + '<a class="textlink" href="@directory/scotland/">Scottish buyers, agents and surveyors</a>'
    + promo("directory")
    + '<section id="directory">'
    + "".join(
        f'<p><a href="{e(u) if i else sb("listing")}">{e(n)}</a> · {e(c)} · {e(r)}</p>'
        for i, (n, u, c, r, t) in enumerate(companies)
    )
    + "</section>",
    kind="CollectionPage",
)
page(
    "calculators",
    "Property investment calculators",
    "Estimate buy-to-let cash flow, mortgage payments, returns after refinancing and net sale proceeds.",
    head(
        "Property calculators",
        "Change the example figures to test a deal. All results are estimates in pounds, before income or gains tax.",
    )
    + '<section id="calc"><noscript>Enable JavaScript for interactive calculations.</noscript></section>'
    + tool_links()
    + promo("calculator"),
)
page(
    "blog",
    "Property investor guides",
    "Practical UK guides to rental yields, local research, energy costs and selling property.",
    head(
        "Investor guides",
        "Worked examples and checklists for buying, letting and selling property.",
    )
    + '<section class="stories">'
    + "".join(map(listing, guides))
    + "</section>"
    + promo("guides"),
    kind="CollectionPage",
)
for i, (slug, tag, title, img, desc, sections, source, ref) in enumerate(guides):
    body = (
        f"""<article class="article"><a class="kicker" href="@blog/">Guides / {e(tag)}</a><h1>{e(title)}</h1><p class="lead">{e(desc)}</p><img src="@assets/{img}.webp" alt=""><small>Reviewed 14 December 2026 · Educational information</small>"""
        + "".join(f'<h2 id="{anchor(h)}">{e(h)}</h2><p>{e(p)}</p>' for h, p in sections)
        + f"""<a class="textlink" href="{ref}">{e(source)}</a><div class="buttons"><a class="lime btn" href="@{toolurl(guide_modes[i])}">{e(tools[guide_modes[i]][1])}</a><a class="btn" href="@directory/">Browse directory</a></div></article>"""
    )
    if slug == "article-finance-epc-2026":
        body += '<aside class="readnext"><span class="kicker">From the original video selection</span><a href="https://www.youtube.com/watch?v=UijuvhxB7vQ">David Smart · The Rip-Out Process on This Flip is INSANE</a></aside>'
    page(
        slug,
        title,
        desc,
        body + guide_links(i) + picks(topic_picks(guide_modes[i])[:4]) + promo(slug),
        "blog",
        "Article",
        {
            "headline": title,
            "image": host + "assets/" + img + ".webp",
            "citation": ref,
            "articleSection": tag,
        },
        host + "assets/" + img + ".webp",
    )
page(
    "saved",
    "Saved library",
    "Your saved videos, companies and followed channels.",
    head("Saved", "Your library is stored in this browser on this device.")
    + '<section id="library"></section>',
    index=False,
)
page(
    "about",
    "About and privacy",
    "How the video feed, directory and local preferences work.",
    """<article class="article"><h1>About this site</h1><p>Property Investors Podcast brings together UK property videos, research tools and company listings. Each creator is responsible for their own claims. Video dates and views come from public YouTube feeds and can lag behind YouTube. Titles in the featured carousel are edited for length. Topic matches are automatic. We select episodes for search based on the availability of original notes, practical checks and a worked example. Unreviewed uploads remain in the library. The creator supplies chapter names. Examples are our own and do not verify a creator’s financial results.</p><h2>Commercial links</h2><p>This site promotes SB Properties, a direct buyer in Scotland. Its featured position is promotional. The directory lists research leads. We have not ranked providers or verified their credentials. Check terms, funding, professional registers and alternatives yourself. Cash offers can be below market value. Seek independent advice.</p><h2>Reading formats</h2><p>Use the <a class="textlink" href="@llms.txt">plain-text index</a> or read the <a class="textlink" href="@llms-full.txt">guides, calculation methods and episode notes together</a>. Each entry links back to its source page.</p><h2>Privacy and storage</h2><p>Saved items, followed channels, recent plays and display preferences stay in this browser. Search and calculator entries are processed on your device. YouTube may receive network information when remote thumbnails load. Opening a watch page or selecting a player loads YouTube’s privacy-enhanced embed and connects to YouTube. External sites have their own privacy policies. SB Properties links include campaign and placement tags. We do not send your calculations or searches with them. Optional Google Analytics records page visits, video and chapter selections, calculator link clicks and SB referrals if you enable it in the footer. You can withdraw permission there.</p><button class="btn" id="clear">Clear my local library</button></article>""",
)
calculator_pages()
channel_pages()
scotland()
page(
    "episodes",
    "Property investment podcast notes and case studies",
    "Compare investor case studies, jump to key moments and test the numbers behind rental properties, renovations, borrowing and house sales.",
    head(
        "Episode notes",
        "Selected videos with practical checks, chapter links where available and our own worked examples.",
    )
    + "".join(
        picks(topic_picks(k), title[1].split(" calculator")[0])
        for k, title in tools.items()
    )
    + promo("episode-notes"),
    "episodes",
    "CollectionPage",
    {
        "mainEntity": {
            "@type": "ItemList",
            "itemListElement": [
                {
                    "@type": "ListItem",
                    "position": i + 1,
                    "url": host + "watch/" + v["id"] + "/",
                }
                for i, v in enumerate([v for k in tools for v in topic_picks(k)])
            ],
        }
    },
)
watch_pages()
make_video_map()
for path in ["directory"] + [g[0] for g in guides if g[0].startswith("article-")]:
    (root / (path + ".html")).write_text(
        f'<!doctype html><html lang="en"><title>Page moved</title><link rel="canonical" href="{host}{path}/"><meta http-equiv="refresh" content="0;url=./{path}/"><a href="./{path}/">Visit {path}</a></html>'
    )
(root / "404.html").write_text(
    f'<!doctype html><html lang="en"><meta name="viewport" content="width=device-width"><title>Page unavailable</title><body style="background:#0c0e10;color:white;font:18px system-ui;margin:10%"><h1>This page is unavailable</h1><a style="color:#b6f64a" href="{host}">Explore property videos</a></body></html>'
)
(root / "sitemap.xml").write_text(
    '<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
    + "".join("<url><loc>" + u + "</loc></url>" for u in links)
    + "</urlset>"
)
publish(root, host, selected, channels, companies, links)
print(len(links), "indexable URLs")
