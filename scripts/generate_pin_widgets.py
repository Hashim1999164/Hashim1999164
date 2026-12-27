#!/usr/bin/env python3
"""Generate animated pinned-repo widgets for the profile README."""

from __future__ import annotations

import json
import os
import re
import ssl
import urllib.error
import urllib.request
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "pins"
README = ROOT / "README.md"
USER = "Hashim1999164"

THEMES = [
    {
        "name": "mango",
        "bg": "#1a0d08",
        "card": "#2a140c",
        "lip": "#120804",
        "accent": "#ffb703",
        "accent2": "#ff7a18",
        "ink": "#fff4de",
        "muted": "#f0c9a0",
        "chip": "#3a1d10",
    },
    {
        "name": "coral",
        "bg": "#1a0814",
        "card": "#2b0f20",
        "lip": "#12060d",
        "accent": "#ff4d8d",
        "accent2": "#ff8fb8",
        "ink": "#ffeaf3",
        "muted": "#f0b7cc",
        "chip": "#3d1528",
    },
    {
        "name": "aqua",
        "bg": "#061614",
        "card": "#0c2421",
        "lip": "#04100e",
        "accent": "#2ee6c5",
        "accent2": "#7af0dc",
        "ink": "#e9fffa",
        "muted": "#a9ddd3",
        "chip": "#12332e",
    },
    {
        "name": "lilac",
        "bg": "#10081c",
        "card": "#1c1030",
        "lip": "#0b0614",
        "accent": "#b388ff",
        "accent2": "#d4b8ff",
        "ink": "#f6efff",
        "muted": "#cbb6ea",
        "chip": "#2a1844",
    },
    {
        "name": "citrus",
        "bg": "#101408",
        "card": "#1b2410",
        "lip": "#0b0e06",
        "accent": "#c6f54d",
        "accent2": "#e7ff9a",
        "ink": "#f6ffe4",
        "muted": "#c5d6a4",
        "chip": "#273318",
    },
    {
        "name": "sky",
        "bg": "#071018",
        "card": "#0e1c2b",
        "lip": "#050b12",
        "accent": "#4cc9f0",
        "accent2": "#90e0ef",
        "ink": "#eef9ff",
        "muted": "#a9c9d8",
        "chip": "#163044",
    },
]


def token() -> str:
    for key in ("GITHUB_TOKEN", "GH_TOKEN"):
        value = os.environ.get(key, "").strip()
        if value:
            return value
    return ""


def graphql(query: str) -> dict:
    payload = json.dumps({"query": query}).encode()
    headers = {
        "Content-Type": "application/json",
        "User-Agent": "pin-widgets",
        "Accept": "application/vnd.github+json",
    }
    auth = token()
    if auth:
        headers["Authorization"] = f"Bearer {auth}"
    req = urllib.request.Request(
        "https://api.github.com/graphql", data=payload, headers=headers, method="POST"
    )
    ctx = ssl.create_default_context()
    with urllib.request.urlopen(req, context=ctx, timeout=30) as resp:
        data = json.loads(resp.read().decode())
    if data.get("errors"):
        raise RuntimeError(data["errors"])
    return data["data"]


def fetch_pins() -> list[dict]:
    query = f"""
    query {{
      user(login: "{USER}") {{
        pinnedItems(first: 6, types: REPOSITORY) {{
          nodes {{
            ... on Repository {{
              name
              description
              url
              stargazerCount
              forkCount
              watchers {{ totalCount }}
              primaryLanguage {{ name color }}
              repositoryTopics(first: 4) {{ nodes {{ topic {{ name }} }} }}
            }}
          }}
        }}
      }}
    }}
    """
    nodes = graphql(query)["user"]["pinnedItems"]["nodes"]
    pins = []
    for node in nodes:
        lang = node.get("primaryLanguage") or {}
        topics = [
            t["topic"]["name"]
            for t in (node.get("repositoryTopics") or {}).get("nodes") or []
        ]
        pins.append(
            {
                "name": node["name"],
                "description": node.get("description") or "Pinned project",
                "url": node["url"],
                "stars": int(node.get("stargazerCount") or 0),
                "forks": int(node.get("forkCount") or 0),
                "watchers": int((node.get("watchers") or {}).get("totalCount") or 0),
                "language": lang.get("name") or "Code",
                "lang_color": lang.get("color") or "#ffb703",
                "topics": topics,
            }
        )
    return pins


def slug(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def wrap(text: str, width: int, lines: int) -> list[str]:
    words = text.split()
    out: list[str] = []
    current = ""
    for word in words:
        trial = word if not current else f"{current} {word}"
        if len(trial) <= width:
            current = trial
        else:
            if current:
                out.append(current)
            current = word
        if len(out) == lines:
            break
    if current and len(out) < lines:
        out.append(current)
    if len(out) == lines and words:
        joined = " ".join(out)
        if len(joined) < len(text):
            last = out[-1]
            out[-1] = (last[: max(0, width - 1)] + "…") if len(last) >= width else last + "…"
    return out or ["Pinned project"]


def star_path(cx: float, cy: float, r: float) -> str:
    pts = []
    for i in range(10):
        ang = -90 + i * 36
        rad = r if i % 2 == 0 else r * 0.42
        from math import cos, radians, sin

        pts.append(f"{cx + rad * cos(radians(ang)):.2f},{cy + rad * sin(radians(ang)):.2f}")
    return "M" + " L".join(pts) + " Z"


def sparkles(theme: dict, seed: int) -> str:
    bits = []
    spots = [
        (48, 36, 0.0),
        (530, 42, 0.4),
        (86, 250, 0.8),
        (500, 268, 1.2),
        (300, 28, 1.6),
        (410, 300, 0.2),
    ]
    for i, (x, y, delay) in enumerate(spots):
        bits.append(
            f'''<g opacity="0.0">
      <circle cx="{x}" cy="{y}" r="{2.2 + (i + seed) % 3}" fill="{theme["accent"]}"/>
      <animate attributeName="opacity" values="0;0.95;0" dur="2.8s" begin="{delay}s" repeatCount="indefinite"/>
      <animateTransform attributeName="transform" type="translate" values="0 8; 0 -10; 0 8" dur="3.4s" begin="{delay}s" repeatCount="indefinite"/>
    </g>'''
        )
    return "\n    ".join(bits)


def banner_svg(pins: list[dict]) -> str:
    total_stars = sum(p["stars"] for p in pins)
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 210" width="1200" height="210" role="img" aria-label="Pinned projects">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#14081f"/>
      <stop offset="55%" stop-color="#1d0f33"/>
      <stop offset="100%" stop-color="#0b0614"/>
    </linearGradient>
    <linearGradient id="shine" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#ffb703" stop-opacity="0"/>
      <stop offset="50%" stop-color="#fff4de" stop-opacity="0.55"/>
      <stop offset="100%" stop-color="#ff4d8d" stop-opacity="0"/>
    </linearGradient>
    <filter id="soft"><feGaussianBlur stdDeviation="10"/></filter>
  </defs>
  <rect width="1200" height="210" rx="28" fill="url(#bg)"/>
  <circle cx="160" cy="40" r="70" fill="#ff4d8d" opacity="0.16" filter="url(#soft)">
    <animate attributeName="cx" values="140;190;140" dur="7s" repeatCount="indefinite"/>
  </circle>
  <circle cx="1040" cy="170" r="80" fill="#2ee6c5" opacity="0.14" filter="url(#soft)">
    <animate attributeName="cy" values="150;180;150" dur="6.2s" repeatCount="indefinite"/>
  </circle>
  <circle cx="980" cy="36" r="46" fill="#ffb703" opacity="0.18" filter="url(#soft)">
    <animate attributeName="r" values="40;54;40" dur="4.8s" repeatCount="indefinite"/>
  </circle>
  <rect x="0" y="0" width="180" height="210" fill="url(#shine)" opacity="0.0">
    <animate attributeName="x" values="-180;1200" dur="4.6s" repeatCount="indefinite"/>
    <animate attributeName="opacity" values="0;0.35;0" dur="4.6s" repeatCount="indefinite"/>
  </rect>
  <g font-family="Trebuchet MS, Avenir Next, Segoe UI, sans-serif">
    <rect x="42" y="34" width="148" height="34" rx="17" fill="#ff4d8d"/>
    <text x="116" y="57" text-anchor="middle" font-size="14" font-weight="800" fill="#fff4de" letter-spacing="2">PINNED</text>
    <text x="42" y="118" font-size="52" font-weight="800" fill="#fff4de">Play the builds</text>
    <text x="42" y="158" font-size="20" fill="#f0c9a0">Live star cards for the repos pinned here.</text>
    <g transform="translate(860 58)">
      <rect x="0" y="18" width="280" height="96" rx="24" fill="#2a140c"/>
      <rect x="0" y="10" width="280" height="96" rx="24" fill="#ffb703"/>
      <text x="140" y="52" text-anchor="middle" font-size="16" font-weight="800" fill="#1a0d08" letter-spacing="1.5">STAR BANK</text>
      <text x="140" y="88" text-anchor="middle" font-size="36" font-weight="800" fill="#1a0d08">{total_stars}
        <animate attributeName="opacity" values="1;0.55;1" dur="1.8s" repeatCount="indefinite"/>
      </text>
    </g>
  </g>
  <g>
    <path d="{star_path(812, 48, 11)}" fill="#ffb703">
      <animateTransform attributeName="transform" type="rotate" values="0 812 48; 18 812 48; 0 812 48" dur="3.2s" repeatCount="indefinite"/>
    </path>
    <path d="{star_path(1168, 168, 9)}" fill="#2ee6c5">
      <animateTransform attributeName="transform" type="rotate" values="0 1168 168; -22 1168 168; 0 1168 168" dur="2.7s" repeatCount="indefinite"/>
    </path>
  </g>
</svg>
'''


def scoreboard_svg(pins: list[dict]) -> str:
    max_stars = max([p["stars"] for p in pins] + [1])
    rows = []
    top = 78
    for i, pin in enumerate(pins):
        theme = THEMES[i % len(THEMES)]
        y = top + i * 52
        width = 40 + int(620 * (pin["stars"] / max_stars))
        rows.append(
            f'''<g>
      <text x="48" y="{y + 22}" font-size="18" font-weight="800" fill="#fff4de">{escape(pin["name"])}</text>
      <rect x="280" y="{y}" width="680" height="28" rx="14" fill="#241433"/>
      <rect x="280" y="{y}" width="{width}" height="28" rx="14" fill="{theme["accent"]}">
        <animate attributeName="width" values="18;{width}" dur="1.1s" begin="{0.12 * i:.2f}s" fill="freeze"/>
      </rect>
      <text x="980" y="{y + 21}" font-size="18" font-weight="800" fill="{theme["accent"]}">{pin["stars"]} ★</text>
    </g>'''
        )
    height = 78 + max(len(pins), 1) * 52 + 28
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 {height}" width="1200" height="{height}" role="img" aria-label="Pinned star counts">
  <rect width="1200" height="{height}" rx="28" fill="#14081f"/>
  <g font-family="Trebuchet MS, Avenir Next, Segoe UI, sans-serif">
    <text x="48" y="46" font-size="26" font-weight="800" fill="#fff4de">Star board</text>
    <text x="220" y="46" font-size="16" fill="#f0c9a0">each pinned repo, counted live</text>
    {"".join(rows)}
  </g>
</svg>
'''


def card_svg(pin: dict, index: int) -> str:
    theme = THEMES[index % len(THEMES)]
    desc_lines = wrap(pin["description"], 42, 3)
    desc_svg = []
    for i, line in enumerate(desc_lines):
        desc_svg.append(
            f'<text x="36" y="{168 + i * 24}" font-size="16" fill="{theme["muted"]}">{escape(line)}</text>'
        )
    topics = pin["topics"][:3]
    chips = []
    x = 36
    lang_w = max(72, 40 + len(pin["language"]) * 8)
    chips.append(
        f'''<g>
      <rect x="{x}" y="248" width="{lang_w}" height="28" rx="14" fill="{theme["chip"]}"/>
      <circle cx="{x + 14}" cy="262" r="5" fill="{pin["lang_color"]}"/>
      <text x="{x + 26}" y="267" font-size="13" font-weight="700" fill="{theme["ink"]}">{escape(pin["language"])}</text>
    </g>'''
    )
    x += lang_w + 10
    for topic in topics:
        w = max(48, 20 + len(topic) * 8)
        chips.append(
            f'''<g>
      <rect x="{x}" y="248" width="{w}" height="28" rx="14" fill="{theme["chip"]}"/>
      <text x="{x + w / 2}" y="267" text-anchor="middle" font-size="12" font-weight="700" fill="{theme["muted"]}">{escape(topic)}</text>
    </g>'''
        )
        x += w + 8
        if x > 500:
            break

    star_meter = min(220, 28 + pin["stars"] * 18)
    fork_meter = min(220, 28 + pin["forks"] * 22)
    watch_meter = min(220, 28 + pin["watchers"] * 18)

    return f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 560 390" width="560" height="390" role="img" aria-label="{escape(pin["name"])} pinned card">
  <defs>
    <linearGradient id="cardbg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{theme["card"]}"/>
      <stop offset="100%" stop-color="{theme["bg"]}"/>
    </linearGradient>
    <linearGradient id="sweep" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{theme["accent"]}" stop-opacity="0"/>
      <stop offset="50%" stop-color="#ffffff" stop-opacity="0.28"/>
      <stop offset="100%" stop-color="{theme["accent"]}" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="clip">
      <rect x="10" y="8" width="540" height="360" rx="30"/>
    </clipPath>
  </defs>
  <rect x="10" y="22" width="540" height="360" rx="30" fill="{theme["lip"]}"/>
  <g>
    <animateTransform attributeName="transform" type="translate" values="0 0; 0 -6; 0 0" dur="{3.4 + index * 0.35:.2f}s" repeatCount="indefinite"/>
    <rect x="10" y="8" width="540" height="360" rx="30" fill="url(#cardbg)" stroke="{theme["accent"]}" stroke-width="3"/>
    <g clip-path="url(#clip)">
      <rect x="-80" y="8" width="90" height="360" fill="url(#sweep)">
        <animate attributeName="x" values="-90;560" dur="3.8s" begin="{index * 0.4:.2f}s" repeatCount="indefinite"/>
      </rect>
    </g>
    {sparkles(theme, index)}
    <g font-family="Trebuchet MS, Avenir Next, Segoe UI, sans-serif">
      <rect x="36" y="32" width="92" height="28" rx="14" fill="{theme["accent"]}"/>
      <text x="82" y="51" text-anchor="middle" font-size="12" font-weight="800" fill="{theme["bg"]}" letter-spacing="1.4">PIN {index + 1:02d}</text>
      <g transform="translate(430 28)">
        <rect x="0" y="10" width="94" height="52" rx="16" fill="{theme["lip"]}"/>
        <rect x="0" y="4" width="94" height="52" rx="16" fill="{theme["accent"]}"/>
        <path d="{star_path(22, 30, 9)}" fill="{theme["bg"]}"/>
        <text x="58" y="37" text-anchor="middle" font-size="22" font-weight="800" fill="{theme["bg"]}">{pin["stars"]}</text>
      </g>
      <text x="36" y="112" font-size="32" font-weight="800" fill="{theme["ink"]}">{escape(pin["name"])}</text>
      {"".join(desc_svg)}
      {"".join(chips)}
      <g font-size="13" font-weight="700" fill="{theme["muted"]}">
        <text x="36" y="308">STARS</text>
        <rect x="96" y="296" width="220" height="14" rx="7" fill="{theme["chip"]}"/>
        <rect x="96" y="296" width="{star_meter}" height="14" rx="7" fill="{theme["accent"]}">
          <animate attributeName="width" values="12;{star_meter}" dur="0.9s" fill="freeze"/>
        </rect>
        <text x="328" y="308">{pin["stars"]}</text>
        <text x="36" y="334">FORKS</text>
        <rect x="96" y="322" width="220" height="14" rx="7" fill="{theme["chip"]}"/>
        <rect x="96" y="322" width="{fork_meter}" height="14" rx="7" fill="{theme["accent2"]}">
          <animate attributeName="width" values="12;{fork_meter}" dur="1.05s" fill="freeze"/>
        </rect>
        <text x="328" y="334">{pin["forks"]}</text>
        <text x="380" y="308">WATCH</text>
        <text x="448" y="308" fill="{theme["ink"]}">{pin["watchers"]}</text>
        <text x="380" y="334">OPEN</text>
        <text x="448" y="334" fill="{theme["accent"]}">repo →</text>
      </g>
    </g>
  </g>
</svg>
'''


def readme_block(pins: list[dict]) -> str:
    cards = []
    for pin in pins:
        cards.append(
            f'  <a href="{pin["url"]}"><img src="./assets/pins/card-{slug(pin["name"])}.svg" width="48%" alt="{escape(pin["name"])} pinned card, {pin["stars"]} stars"/></a>'
        )
    cards_html = "\n".join(cards)
    return f"""<!-- PIN_WIDGETS_START -->
<div align="center">

<img src="./assets/pins/banner.svg" width="100%" alt="Pinned projects arcade banner"/>

<img src="./assets/pins/scoreboard.svg" width="100%" alt="Pinned repo star board"/>

{cards_html}

</div>
<!-- PIN_WIDGETS_END -->
"""


def update_readme(pins: list[dict]) -> None:
    text = README.read_text()
    block = readme_block(pins)
    if "<!-- PIN_WIDGETS_START -->" in text and "<!-- PIN_WIDGETS_END -->" in text:
        text = re.sub(
            r"<!-- PIN_WIDGETS_START -->.*?<!-- PIN_WIDGETS_END -->\n?",
            block,
            text,
            count=1,
            flags=re.S,
        )
    else:
        text = block + "\n" + text
    README.write_text(text)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    pins = fetch_pins()
    if not pins:
        raise SystemExit("No pinned repositories found")
    (OUT / "banner.svg").write_text(banner_svg(pins))
    (OUT / "scoreboard.svg").write_text(scoreboard_svg(pins))
    keep = {"banner.svg", "scoreboard.svg"}
    for i, pin in enumerate(pins):
        name = f"card-{slug(pin['name'])}.svg"
        (OUT / name).write_text(card_svg(pin, i))
        keep.add(name)
    for path in OUT.glob("*.svg"):
        if path.name not in keep:
            path.unlink()
    (OUT / "pins.json").write_text(json.dumps(pins, indent=2) + "\n")
    update_readme(pins)
    print(f"Wrote {len(pins)} pin cards")


if __name__ == "__main__":
    main()
