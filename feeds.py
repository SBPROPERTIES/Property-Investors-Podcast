"""Refresh the static snapshot. Individual feed failures retain their previous records."""

import json, re, sys, concurrent.futures as cf, urllib.request, xml.etree.ElementTree as ET
from pathlib import Path
from chapter_data import chapters
from datetime import datetime, timezone

base = Path("content")
channels = json.loads((base / "channels.json").read_text())
file = base / "videos.json"
old = json.loads(file.read_text()) if file.exists() else []


def parse(i, raw, dur):
    root = ET.fromstring(raw)
    videos = []
    for item in root.findall("{*}entry"):
        key = item.findtext("{*}videoId", "")
        if not re.fullmatch("[a-zA-Z0-9_-]{11}", key):
            continue
        stats = item.find(".//{*}statistics")
        title = " ".join(item.findtext("{*}title", "").split())[:240]
        date = item.findtext("{*}published")
        datetime.fromisoformat(date.replace("Z", "+00:00"))
        if title:
            timecodes = chapters(
                item.findtext(".//{*}description", ""), dur.get(key, "")
            )
            videos.append(
                dict(
                    id=key,
                    chapters=timecodes,
                    c=i,
                    t=title,
                    d=date,
                    s="/shorts/" in item.find("{*}link").get("href", ""),
                    v=int(stats.get("views", 0)) if stats is not None else 0,
                    l=dur.get(key, ""),
                )
            )
    if not videos:
        raise ValueError("empty channel")
    return videos


def pull(i):
    try:
        url = "https://www.youtube.com/feeds/videos.xml?channel_id=" + channels[i][1]
        with urllib.request.urlopen(url, timeout=20) as r:
            raw = r.read(2_000_000)
        return parse(i, raw, {v["id"]: v["l"] for v in old})
    except Exception as e:
        print("Retaining previous snapshot for", channels[i][0], e)


def write(rows):
    unique = {v["id"]: v for v in rows}
    out = sorted(unique.values(), key=lambda v: v["d"], reverse=True)
    assert len(out) > 100 and all(
        any(v["c"] == i for v in out) for i in range(len(channels))
    )
    file.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")))
    print(len(out), "videos,", sum(v["s"] for v in out), "Shorts included")


if __name__ == "__main__":
    results = list(cf.ThreadPoolExecutor(4).map(pull, range(len(channels))))
    if not any(results):
        sys.exit("All feeds failed. Keep the previous deployment.")
    merged = []
    for i, row in enumerate(results):
        prior = [v for v in old if v["c"] == i]
        fresh = {v["id"] for v in row or []}
        merged += ((row or []) + [v for v in prior if v["id"] not in fresh])[:60]
    write(merged)
