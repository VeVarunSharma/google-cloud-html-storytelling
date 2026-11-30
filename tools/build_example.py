#!/usr/bin/env python3
"""Rebuild the worked Google Cloud example decks from the shared template with official icons.

Run after changing assets/deck-template.html, assets/gcp-landing-zone-slides.html,
assets/antigravity-agent-platform-slides.html, or assets/icon-map.default.json.
The first run downloads the official icon packs (cached locally afterwards).

Usage: python tools/build_example.py [--zip pack=PATH ...] [example-name ...]
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "gcp-html-storytelling"
OUT = ROOT / "examples"

EXAMPLES: dict[str, dict[str, str]] = {
    "sample-deck.html": {
        "title": "Sample deck · gcp-html-storytelling (Cloud Daylight)",
        "description": (
            "Sample deck showing every slide pattern of the gcp-html-storytelling skill, "
            "built with official Google Cloud icons and Material Symbols."
        ),
        "architecture": "reference-architecture",
    },
    "gcp-landing-zone-story.html": {
        "slides": "gcp-landing-zone-slides.html",
        "title": "Enterprise Landing Zone on Google Cloud",
        "description": (
            "Google Cloud enterprise landing zone: resource hierarchy, Shared VPC, "
            "hybrid connectivity, VPC Service Controls, deployment archetypes, "
            "and Well-Architected trade-offs."
        ),
        "brand_text": "Cymbal · Enterprise Landing Zone",
        "brand_icon": "gcp-org",
        "architecture": "lz-architecture",
    },
    "antigravity-agent-platform-story.html": {
        "slides": "antigravity-agent-platform-slides.html",
        "title": "Google Antigravity on Gemini Enterprise Agent Platform",
        "description": (
            "Enterprise Google Antigravity connected privately to Gemini Enterprise Agent Platform: "
            "Cloud SSO, BYOID WIF, ADC, Global and Regional Private Service Connect, "
            "VPC Service Controls, and Model Garden governance."
        ),
        "brand_text": "Cymbal · Antigravity on Agent Platform",
        "brand_icon": "agy-icon",
        "architecture": "agy-architecture",
    },
}


def strip_data_sample(html: str) -> str:
    return re.sub(r'\s+data-sample(?==|\b)(?:="[^"]*")?', "", html)


def _replace_title(html: str, title: str) -> str:
    updated, count = re.subn(r"<title>.*?</title>", lambda _: f"<title>{title}</title>", html, count=1, flags=re.S)
    if count != 1:
        raise ValueError("Template <title> element not found; update tools/build_example.py")
    return updated


def _replace_description(html: str, description: str) -> str:
    pat = r'(<meta\b[^>]*\bname="description"[^>]*\bcontent=")[^"]*(")'
    updated, count = re.subn(pat, lambda m: f"{m.group(1)}{description}{m.group(2)}", html, count=1, flags=re.S | re.I)
    if count != 1:
        pat_alt = r'(<meta\b[^>]*\bcontent=")[^"]*("[^>]*\bname="description")'
        updated, count = re.subn(pat_alt, lambda m: f"{m.group(1)}{description}{m.group(2)}", html, count=1, flags=re.S | re.I)
    if count != 1:
        raise ValueError("Template <meta name=\"description\"> tag not found; update tools/build_example.py")
    return updated


def _replace_brand(html: str, brand_text: str, brand_icon: str) -> str:
    icon_pat = r'(<div\s+class="brand"[^>]*>.*?<use\b[^>]*\bhref="#)[^"]+(")'
    html, icon_count = re.subn(icon_pat, lambda m: f"{m.group(1)}{brand_icon}{m.group(2)}", html, count=1, flags=re.S)
    if icon_count != 1:
        raise ValueError("Template top-bar .brand <use href> not found; update tools/build_example.py")

    span_pat = r'(<span\s+class="brand-text"[^>]*>).*?(</span>)'
    updated, span_count = re.subn(span_pat, lambda m: f"{m.group(1)}{brand_text}{m.group(2)}", html, count=1, flags=re.S)
    if span_count == 1:
        return updated

    # Fallback if the template puts text directly after </svg> inside <div class="brand">.
    fallback_pat = r'(<div\s+class="brand"[^>]*>.*?</svg>).*?(</div>)'
    updated, fb_count = re.subn(
        fallback_pat,
        lambda m: f'{m.group(1)}<span class="brand-text">{brand_text}</span>{m.group(2)}',
        html,
        count=1,
        flags=re.S,
    )
    if fb_count != 1:
        raise ValueError("Template top-bar .brand text not found; update tools/build_example.py")
    return updated


def example_html(name: str) -> str:
    if name not in EXAMPLES:
        raise ValueError(f"Unknown example: {name}")
    meta = EXAMPLES[name]
    html = (SKILL / "assets" / "deck-template.html").read_text(encoding="utf-8").replace("\r\n", "\n")
    html = _replace_title(html, meta["title"])
    html = _replace_description(html, meta["description"])

    if "slides" in meta:
        start, end = "<!-- SLIDES:START -->", "<!-- SLIDES:END -->"
        if start not in html or end not in html:
            raise ValueError(f"Template missing {start} ... {end} markers")
        before, rest = html.split(start, 1)
        _, after = rest.split(end, 1)
        slides = (SKILL / "assets" / meta["slides"]).read_text(encoding="utf-8").replace("\r\n", "\n").strip("\n")
        html = before + start + "\n" + slides + "\n" + end + after
        html = _replace_brand(html, meta["brand_text"], meta["brand_icon"])

    return strip_data_sample(html)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument(
        "examples",
        nargs="*",
        help=f"specific example filenames to rebuild (default: all; valid: {', '.join(EXAMPLES)})",
    )
    ap.add_argument(
        "--zip",
        action="append",
        help="pack=PATH forwarded to build_icon_sprite.py (repeatable)",
    )
    args = ap.parse_args()
    unknown = [n for n in args.examples if n not in EXAMPLES]
    if unknown:
        ap.error(f"unknown example(s): {', '.join(unknown)} (choose from: {', '.join(EXAMPLES)})")
    targets = args.examples or list(EXAMPLES)

    for name in targets:
        out = OUT / name
        html = example_html(name)
        out.parent.mkdir(parents=True, exist_ok=True)
        with open(out, "w", encoding="utf-8", newline="\n") as f:
            f.write(html)
        cmd = [
            sys.executable,
            str(SKILL / "scripts" / "build_icon_sprite.py"),
            "build",
            "--map",
            str(SKILL / "assets" / "icon-map.default.json"),
            "--inject",
            str(out),
            "--prune",
        ]
        for z in args.zip or []:
            cmd.extend(["--zip", z])
        res = subprocess.run(cmd)
        if res.returncode != 0:
            return res.returncode
        print(f"Rebuilt {out.relative_to(ROOT).as_posix()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
