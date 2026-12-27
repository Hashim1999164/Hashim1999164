#!/usr/bin/env python3
"""Minify profile SVGs without dropping widgets, ids, or animation tags."""

from __future__ import annotations

import re
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
README = ROOT / "README.md"
CONFIG = ROOT / "scripts" / "svgo.profile.config.mjs"
ID_RE = re.compile(r'\bid="([^"]+)"')


def readme_svgs() -> list[Path]:
    text = README.read_text()
    found: list[Path] = []
    seen: set[Path] = set()
    for src in re.findall(r'(?:src|srcset)="([^"]+)"', text):
        if src.startswith("http"):
            continue
        rel = src[2:] if src.startswith("./") else src
        path = (ROOT / rel).resolve()
        if path.suffix.lower() == ".svg" and path.exists() and path not in seen:
            seen.add(path)
            found.append(path)
    return found


def fingerprint(text: str) -> tuple[int, int, int, frozenset[str]]:
    return (
        text.count("<animate"),
        text.count("<animateTransform"),
        text.count("@keyframes"),
        frozenset(ID_RE.findall(text)),
    )


def optimize(path: Path) -> tuple[bool, str]:
    original = path.read_text(errors="ignore")
    before = path.stat().st_size
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / path.name
        subprocess.run(
            ["npx", "--yes", "svgo", "--config", str(CONFIG), "-i", str(path), "-o", str(out)],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        optimized = out.read_text(errors="ignore")
        after = out.stat().st_size
        if after >= before:
            return False, f"skip larger {path.relative_to(ROOT)}"
        if fingerprint(original) != fingerprint(optimized):
            return False, f"skip changed animation/ids {path.relative_to(ROOT)}"
        path.write_text(optimized)
        return True, f"{path.relative_to(ROOT)} {before//1024}K -> {after//1024}K"


def main() -> None:
    svgs = readme_svgs()
    print(f"readme svgs: {len(svgs)}")
    changed = 0
    saved = 0
    for path in svgs:
        before = path.stat().st_size
        ok, msg = optimize(path)
        print(msg)
        if ok:
            changed += 1
            saved += before - path.stat().st_size
    print(f"optimized {changed} files, saved {saved//1024}K")


if __name__ == "__main__":
    main()
