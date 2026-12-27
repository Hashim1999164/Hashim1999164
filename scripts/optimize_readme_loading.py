#!/usr/bin/env python3
"""Keep every profile widget, but lazy-load images below the first screen."""

from __future__ import annotations

import re
from pathlib import Path

README = Path(__file__).resolve().parents[1] / "README.md"

# First screen stays eager so the pinned cards still paint immediately.
EAGER_MARKERS = (
    "assets/pins/",
    "assets/header.svg",
    "assets/metrics.svg",
    "readme-typing-svg",
)


def add_lazy(tag: str) -> str:
    if "loading=" in tag:
        return tag
    if any(marker in tag for marker in EAGER_MARKERS):
        return tag
    if tag.endswith("/>"):
        return tag[:-2] + ' loading="lazy" />'
    if tag.endswith(">"):
        return tag[:-1] + ' loading="lazy">'
    return tag


def convert_markdown_image(match: re.Match[str]) -> str:
    alt = match.group(1)
    src = match.group(2)
    tag = f'<img src="{src}" alt="{alt}" />'
    return add_lazy(tag)


def main() -> None:
    text = README.read_text()
    text = re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", convert_markdown_image, text)
    text = re.sub(r"<img\b[^>]*>", lambda m: add_lazy(m.group(0)), text)
    README.write_text(text)
    lazy = text.count('loading="lazy"')
    eager = len(re.findall(r"<img\b", text)) - lazy
    print(f"images={lazy + eager} lazy={lazy} eager={eager}")


if __name__ == "__main__":
    main()
