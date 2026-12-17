"""Read timestamp lists from public creator descriptions. Discard marketing and unstructured text."""

import re


def seconds(label):
    value = 0
    for part in label.split(":"):
        value = 60 * value + int(part)
    return value


def chapters(description, length=""):
    out = []
    for line in description.splitlines():
        line = line.strip().strip("*").lstrip(" -•⏱️▶")
        m = re.match(r"((?:\d{1,2}:)?\d{1,2}:[0-5]\d)\b[\s:|–—-]+(.+)", line)
        alt = re.match(r"(.{3,80}?)\s+\(((?:\d{1,2}:)?\d{1,2}:[0-5]\d)\):", line)
        if not m and not alt:
            continue
        t, label = m.groups() if m else alt.groups()[::-1]
        n = seconds(t)
        label = " ".join(label.strip("* ").split())
        if (
            (length and seconds(length) <= n)
            or n > 28800
            or len(label) > 100
            or len(label) < 3
        ):
            continue
        if re.search(
            r"@|http|www\.|\.com|whatsapp|call us|sponsor|promo code|discount code|subscribe|https|t\.me",
            label,
            re.I,
        ):
            continue
        if out and n <= out[-1][0]:
            continue
        out.append([n, label])
    return out[:30] if len(out) >= 3 else []
