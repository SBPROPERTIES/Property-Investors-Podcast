"""Link, catalogue, referral, schema and data-integrity checks. No external requests."""

from pathlib import Path
from urllib.parse import urlsplit, parse_qs
from html.parser import HTMLParser
from xml.etree import ElementTree as xml
import re, json, subprocess

base = Path("dist").resolve()
host = "https://propertyinvestorspodcast.com/"
catalog = json.loads((base / "catalog.js").read_text().split("=", 1)[1].rstrip(";\n"))
ids = {v["id"] for v in catalog["vid"]}
assert len(ids) == len(catalog["vid"])
assert all(re.fullmatch("[a-zA-Z0-9_-]{11}", i) for i in ids)
assert len({c[1] for c in catalog["co"]}) == len(catalog["co"])
assert all(row[1].startswith("https://") for row in catalog["co"])
for i, (_, channel_id) in enumerate(catalog["ch"]):
    assert re.fullmatch("UC[A-Za-z0-9_-]{22}", channel_id)
    assert (base / f"assets/channels/{i}.webp").is_file()
for v in catalog["feature"]:
    assert v["id"] in ids and (base / ("assets/" + v["pic"] + ".webp")).exists()
for id in ids:
    assert (base / "watch" / id / "index.html").is_file()
paths = {e.text for e in xml.parse(base / "sitemap.xml").findall(".//{*}loc")}
assert host in paths
for url in paths:
    assert (
        url.startswith(host) and (base / url[len(host) :] / "index.html").exists()
    ), url


class Checker(HTMLParser):
    count = 0

    def handle_starttag(self, tag, attrs):
        pair = dict(attrs)
        for k in ["href", "src"]:
            url = pair.get(k, "")
            if not url:
                continue
            u = urlsplit(url)
            if u.hostname == "sbproperties.uk":
                assert u.fragment == "contact" and parse_qs(u.query).get(
                    "utm_content"
                ), url
            if u.scheme or not u.path:
                continue
            dest = (self.path.parent / u.path).resolve()
            assert dest.is_relative_to(base) and dest.exists(), (self.path, url)
            if dest.is_dir():
                assert (dest / "index.html").is_file(), dest
            self.count += 1


check = Checker()
for p in base.rglob("*.html"):
    s = p.read_text()
    if p.name == "index.html":
        assert (
            s.count("<h1") == 1
            and '<link rel="canonical"' in s
            and 'name="description"' in s
        ), p
        ld = json.loads(s.split('application/ld+json">')[1].split("</script>")[0])
        if "noindex" not in s:
            assert ld["url"] in paths, p
        if "/watch/" in ld["url"]:
            assert ld["@type"] == "VideoObject" and ld["uploadDate"]
    check.path = p
    check.feed(s)
    check.close()
subprocess.run(["node", "--check", "dist/app.js"], check=True)
print(
    "PASS",
    len(paths),
    "sitemap URLs,",
    len(ids),
    "videos,",
    len(catalog["co"]),
    "listings,",
    check.count,
    "local references",
)

# Search checks run before every deployment, even on scheduled feed refreshes.
from urllib.parse import urljoin
from html import unescape
from chapter_data import chapters

assert chapters(
    "0:00 Intro\n0:20 Rent\n0:32 Fees\n0:42 http://example.com\n0:51 Value", "0:50"
) == [[0, "Intro"], [20, "Rent"], [32, "Fees"]]
assert chapters("0:00 Intro\n0:00 Duplicate\n0:01 More") == []
assert len(paths) == len(xml.parse(base / "sitemap.xml").getroot())
video_rows = xml.parse(base / "video-sitemap.xml").getroot()
video_paths = {row.findtext("{*}loc"): row.find("{*}video") for row in video_rows}
expected = {host + "watch/" + video_id + "/" for video_id in catalog["curated"]}
assert expected == set(video_paths) == {url for url in paths if "/watch/" in url}
assert len(video_paths) == len(video_rows)
assert all(
    "Sitemap: " + host + f in (base / "robots.txt").read_text()
    for f in ("sitemap.xml", "video-sitemap.xml")
)
titles = set()
descriptions = set()
graph = {}
clips = 0
for p in base.rglob("index.html"):
    s = p.read_text()
    url = host + p.relative_to(base).as_posix().removesuffix("index.html")
    assert s.count('rel="canonical"') == 1 and f'rel="canonical" href="{url}"' in s, p
    ld, trail = [
        json.loads(block)
        for block in re.findall(
            r'<script type="application/ld\+json">(.*?)</script>', s, re.S
        )
    ]
    assert ld["url"] == url, p
    indexable = 'name="robots" content="noindex' not in s
    assert indexable == (url in paths), url
    if url != host:
        assert (
            trail["@type"] == "BreadcrumbList"
            and trail["itemListElement"][-1]["item"] == url
        ), p
    if "/watch/" in url:
        assert f'<iframe src="{ld["embedUrl"]}"' in s, p
    if not indexable:
        continue
    title = unescape(re.search("<title>(.*?)</title>", s, re.S)[1])
    desc = unescape(re.search('<meta name="description" content="([^"]+)"', s)[1])
    assert title and title not in titles and desc not in descriptions, url
    titles.add(title)
    descriptions.add(desc)
    graph[url] = {
        urljoin(url, unescape(href)).split("#")[0].split("?")[0]
        for href in re.findall(r'<a [^>]*?href="([^"]+)"', s)
    }
    if url in expected:
        row = video_paths[url]
        for field, prop in [
            ("title", "name"),
            ("description", "description"),
            ("player_loc", "embedUrl"),
            ("publication_date", "uploadDate"),
            ("thumbnail_loc", "thumbnailUrl"),
        ]:
            assert row.findtext("{*}" + field) == ld[prop], (url, field)
        for clip in ld.get("hasPart", []):
            t = clip["startOffset"]
            assert (
                clip["url"] == url + "?t=" + str(t)
                and f'data-time="{t}"' in s
                and f'href="?t={t}"' in s
            ), url
            clips += 1
reachable = {host}
steps = 0
while True:
    following = reachable.union(*(graph[u] & paths for u in reachable))
    if following == reachable:
        break
    reachable = following
    steps += 1
assert paths == reachable, paths - reachable
print(
    f"PASS all {len(paths)} indexable pages reachable within {steps} clicks in static HTML, {len(expected)} video entries, {clips} marked-up chapters."
)

# Check source parity and links in both machine-readable reading formats.
from guides import guides
from editorial import notes
from resources import tools

index = (base / "llms.txt").read_text()
full = (base / "llms-full.txt").read_text()
targets = set(re.findall(r"\]\((https://[^)]+)\)", index))
assert targets == paths | {
    host + f for f in ["llms-full.txt", "sitemap.xml", "video-sitemap.xml"]
}, (paths - targets)
for url in re.findall(r"\]\((https://[^)]+)\)", full):
    if not url.startswith(host):
        continue
    location, _, identifier = url.partition("#")
    if not identifier:
        assert location in paths
        continue
    assert (
        location in paths
        and f'id="{identifier}"'
        in (base / location[len(host) :] / "index.html").read_text()
    )
for entry in guides:
    assert entry[-1] in full and all(p in full for _, p in entry[5])
for entry in notes.values():
    assert all(t in full for t in entry[1:])
for entry in tools.values():
    assert entry[3] in full and entry[5] in full
assert "User-agent: *\nAllow: /" in (base / "robots.txt").read_text()
print(
    "PASS reading index matches main sitemap, full text includes all guides, methods, notes and source references."
)
