#!/usr/bin/env python3
"""Strip job history and employer mentions from the profile README."""

from __future__ import annotations

import re
from pathlib import Path

README = Path(__file__).resolve().parents[1] / "README.md"

DROP_LINE = re.compile(
    r"Easypaisa|easypaisa|Spiretech|Aion Digital|Mercurial Mind|"
    r"FriendiPay|KFH |KFHB|Boubyan|VerifApp|MySmile|JS Bank|"
    r"Available_for_hire|Available for hire|Open to relocate|Relocate-Yes|"
    r"Currently\+at\+Easypaisa|Currently at Easypaisa|"
    r"easypaisa-tile|hud-relocate|hud-tarbiyah|hud-store|hud-wallet|"
    r"relocate-globe|wallet-chip|lock-screen|"
    r"iOS\+years|Shipping\+App\+Store|App\+Store\+Live|"
    r"ProfileKit now|ProfileKit timeline|"
    r"Traject by Derived|Tarbiyah Huda|Tarbiyah privacy|"
    r"digital bank and wallet|Now-Easypaisa",
    re.I,
)


def replace_intro(text: str) -> str:
    text = re.sub(
        r"\[!\[Typing SVG\]\(https://readme-typing-svg\.demolab\.com\?[^)]+\)\]\(https://hashimkhan\.dev\)",
        "[![Typing SVG](https://readme-typing-svg.demolab.com?font=Inter&weight=600&size=22&duration=3200&pause=1200&color=FFB703&center=true&vCenter=true&width=900&lines=Hashim+Khan;Pinned+builds+up+top;MacBoot,+rufusForMac,+doorbell-js;Open+source+on+GitHub)](https://github.com/Hashim1999164)",
        text,
        count=1,
    )
    text = text.replace(
        '  <img src="https://img.shields.io/badge/Now-Easypaisa_iOS-0A84FF?style=for-the-badge" alt="Now at Easypaisa"/>\n',
        "",
    )
    text = text.replace(
        '  <img src="https://img.shields.io/badge/Status-Available_for_hire-00C853?style=for-the-badge" alt="Available for hire"/>\n',
        "",
    )
    text = text.replace(
        '  <img src="https://img.shields.io/badge/Relocate-Yes-0E1422?style=for-the-badge" alt="Open to relocate"/>\n',
        "",
    )
    text = text.replace(
        '  <img src="https://img.shields.io/static/v1?label=App%20Store&message=Live&color=30D158" alt="App Store live"/>\n',
        '  <img src="https://img.shields.io/static/v1?label=Pinned&message=Live&color=FFB703" alt="Pinned live"/>\n',
    )
    text = text.replace(
        '<img src="./assets/metrics.svg" alt="Five years iOS, App Store apps, wallet work, merged OSS" width="100%" />',
        '<img src="./assets/metrics.svg" alt="Pinned repos, stars, open source" width="100%" />',
    )
    text = text.replace(
        '<img src="./assets/header.svg" alt="Hashim Khan, iOS App Developer" width="100%" />',
        '<img src="./assets/header.svg" alt="Hashim Khan" width="100%" />',
    )
    return text


def replace_about_block(text: str) -> str:
    about = '''<a id="about"></a>

## About

I build tools and keep the pinned projects at the top of this page. The cards above stay in sync with GitHub stars, forks, and languages.

'''
    return re.sub(
        r'<a id="about"></a>.*?(?=## Skills)',
        about,
        text,
        count=1,
        flags=re.S,
    )


def drop_work_lines(text: str) -> str:
    kept = []
    for line in text.splitlines(keepends=True):
        if DROP_LINE.search(line):
            continue
        kept.append(line)
    return "".join(kept)


def tidy(text: str) -> str:
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = text.replace("## Skills", "## Skills")
    return text


def main() -> None:
    text = README.read_text()
    text = replace_intro(text)
    text = replace_about_block(text)
    text = drop_work_lines(text)
    text = tidy(text)
    README.write_text(text)
    print("Cleaned README")


if __name__ == "__main__":
    main()
