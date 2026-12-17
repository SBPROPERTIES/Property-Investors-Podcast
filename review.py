"""List candidates for editorial review in GitHub Actions, outside the public site."""

from pathlib import Path
import re
import json
from editorial import notes
from resources import tool_for, tools


def read(name):
    return json.loads(Path(f"content/{name}.json").read_text())


def plain(value):
    # Treat creator names and feed titles as plain text in the job summary.
    return re.sub(r"[^\w\s'£%?!.,–-]", " ", value).replace("\n", " ").strip()


def report():
    channels = read("channels")
    rows = [v for v in read("videos") if not v["s"] and v["id"] not in notes]
    catalog = json.loads(
        Path("dist/catalog.js").read_text().split("=", 1)[1].rstrip(";\n")
    )
    tags = {v["id"]: v["tags"] for v in catalog["vid"]}
    for v in rows:
        v["tags"] = tags[v["id"]]
    rows.sort(key=lambda v: v["d"], reverse=True)
    print("## Episodes to review\n")
    print(
        "Check the video, its sources and any commercial interests. Add an original example only if it helps a reader make a decision. These suggestions do not affect indexing.\n"
    )
    seen = set()
    for mode, (_, tool, *_) in tools.items():
        candidates = [v for v in rows if tool_for(v) == mode]
        ranked = [v for v in candidates if v.get("chapters")][:1] + candidates
        print("### " + tool + "\n")
        count = 0
        for v in ranked:
            key = v["id"]
            if v["c"] in seen or not re.fullmatch("[a-zA-Z0-9_-]{11}", key):
                continue
            seen.add(v["c"])
            print(
                f"- [{plain(v['t'])}](https://www.youtube.com/watch?v={key}) · {plain(channels[v['c']][0])} · {v['d'][:10]} · {len(v.get('chapters',[]))} chapters"
            )
            count += 1
            if count >= 3:
                break
        if not count:
            print("No new matches.")
        print()


if __name__ == "__main__":
    report()
