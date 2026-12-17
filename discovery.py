"""Generate readable, source-linked text from the same records as the canonical pages."""

import re
from guides import guides
from resources import tools, toolurl
from editorial import notes


def anchor(label):
    return re.sub("[^a-z0-9]+", "-", label.lower()).strip("-")


def publish(root, host, selected, channels, companies, links):
    title = "# Property Investors Podcast"
    intro = "> UK property videos, worked examples, investment calculators and practical guides for investors and Scottish home sellers."
    policy = (
        "Financial illustrations use pounds sterling. They are educational examples, not valuations or personalised advice. "
        "Law and processes vary by jurisdiction. Follow the references to check for updates. "
        "SB Properties UK is the site's featured commercial buyer in Scotland. Placement is promotional. Directory entries are research leads, with no ranking or verification of credentials."
    )
    index = [title, intro, policy]
    full = [title, intro, policy, f"[About and editorial policy]({host}about/)"]

    def line(name, path, description):
        label = name.replace("[", "(").replace("]", ")")
        url = host + path
        assert url in links
        return f"- [{label}]({url}): {description}"

    index += [
        "## Start here",
        "\n".join(
            [
                line("Discover", "", "Browse the video dashboard."),
                line(
                    "Property guides",
                    "blog/",
                    "Worked examples and primary references.",
                ),
                line(
                    "Scottish sellers",
                    "directory/scotland/",
                    "Compare routes to sale, buyers, agents and surveyors.",
                ),
                line(
                    "UK property directory",
                    "directory/",
                    f"{len(companies)} company and resource listings.",
                ),
                line(
                    "Calculators",
                    "calculators/",
                    "Test a deal with your own assumptions.",
                ),
                line(
                    "Episode notes",
                    "episodes/",
                    "Summaries, practical checks and worked examples.",
                ),
                line("Channels", "channels/", "Browse creators."),
                line("Shorts", "shorts/", "Short-form videos."),
                line("About", "about/", "Sources, commercial links and privacy."),
            ]
        ),
    ]
    index.append("## Guides")
    group = []
    for slug, tag, name, img, desc, sections, source, ref in guides:
        group.append(line(name, slug + "/", desc))
        url = host + slug + "/"
        full += [
            f"## {name}",
            f"Canonical page <{url}>",
            f"{tag} · Reviewed 14 December 2026",
            desc,
        ]
        for label, body in sections:
            full += [f"### [{label}]({url}#{anchor(label)})", body]
        full.append(f"Source · [{source}]({ref})")
    index += ["\n".join(group), "## Calculators"]
    group = []
    for key, (slug, name, desc, method, label, example, faq, gi) in tools.items():
        group.append(line(name, toolurl(key), desc))
        full += [
            f"## {name}",
            f"Canonical page <{host}{toolurl(key)}>",
            desc,
            method,
            "### " + label,
            example,
        ]
        for q, a in faq:
            full += ["### " + q, a]
    index += ["\n".join(group), "## Selected episodes"]
    group = []
    disclosure = "These notes are based on the creator’s description and available chapter information. They are not transcripts. Worked examples are independent illustrations."
    for v in selected:
        key = v["id"]
        mode, summary, c1, c2, q, a = notes[key]
        creator = channels[v["c"]][0]
        path = f"watch/{key}/"
        group.append(
            line(v["t"], path, f"{creator} · {v['d'][:10]} · {tools[mode][1]}")
        )
        full += [
            "## " + v["t"],
            f"Canonical page <{host}{path}>",
            f"[{creator} on YouTube](https://www.youtube.com/watch?v={key}) · Published {v['d'][:10]}",
            disclosure,
            summary,
            "### What to check",
            f"- {c1}\n- {c2}",
            "### " + q,
            a,
        ]
    index += [
        "\n".join(group),
        "## Optional",
        f"- [Guides, calculation methods and selected episode notes]({host}llms-full.txt)\n- [XML sitemap]({host}sitemap.xml)\n- [Video sitemap]({host}video-sitemap.xml)",
    ]
    for file, lines in [("llms.txt", index), ("llms-full.txt", full)]:
        (root / file).write_text("\n\n".join(lines) + "\n", encoding="utf-8")
