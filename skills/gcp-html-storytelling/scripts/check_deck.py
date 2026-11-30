#!/usr/bin/env python3
"""Static quality gate for a single-file HTML deck built from assets/deck-template.html.

Severity: ERROR fails the run (exit 1) · WARN must be reviewed · INFO is advisory.

  structure  slides, unique ids, data-title / data-chapter, leftover markers, sample slides
  icons      every href="#id" / url(#id) resolves; unused symbols; placeholder icon in use
  offline    no external script/style/font/image/iframe/fetch (hyperlinks in <a href> are fine)
  hygiene    emoji or dingbat glyphs used as icons; raster images; duplicate ids; TODO / lorem
  evidence   content slides without a source footer; Preview / Deprecated stage tags
  density    visible words per slide; inline font sizes below the readability floor
  privacy    e-mail addresses, Google Workspace / enterprise internal links, meeting chatter
  links      --links: request every external link and report failures (needs network)

Usage: python check_deck.py deck.html [--links] [--max-words 140] [--json report.json]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.error
import urllib.request
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
from pathlib import Path

VOID = {
    "area", "base", "br", "col", "embed", "hr", "img", "input",
    "link", "meta", "param", "source", "track", "wbr",
}
EMOJI = re.compile("[\U0001F000-\U0001FAFF\u2600-\u27BF\u2B00-\u2BFF\u2300-\u23FF\uFE0F]")
SHAPES = re.compile("[\u25A0-\u25FF]")
PRIVATE_LINK = re.compile(
    r"https?://[^\s\"'<>]*("
    r"docs\.google\.com|drive\.google\.com|mail\.google\.com|meet\.google\.com|"
    r"chat\.google\.com|slides\.google\.com|sheets\.google\.com|sites\.google\.com|"
    r"calendar\.google\.com|"
    r"sharepoint\.com|-my\.sharepoint|teams\.microsoft\.com|seismic\.com|"
    r"loop\.(cloud\.)?microsoft|outlook\.office|onedrive\.live"
    r")",
    re.I,
)
CHATTER = re.compile(
    r"\b(work iq (said|told|says)|according to (the )?(transcript|meeting)|"
    r"as discussed (in|on|during)|meeting notes|per our (call|sync|meeting))\b",
    re.I,
)
LEFTOVER = re.compile(
    r"(@@[A-Z0-9]+@@|\bTODO\b|\bTBD\b|lorem ipsum|\{\{[^}]*\}\}|\bPLACEHOLDER\b)",
    re.I,
)


class DeckParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.stack: list[tuple[str, dict]] = []
        self.slides: list[dict] = []
        self.cur: dict | None = None
        self.cur_depth = 0
        self.skip = 0          # inside script/style
        self.hidden: list[int] = []  # depths of aria-hidden subtrees
        self.svg: list[int] = []     # depths of svg subtrees
        self.src_depth: int | None = None  # depth of .src footer inside current slide
        self.ids: Counter = Counter()
        self.symbols: list[str] = []
        self.anchors: list[str] = []
        self.title = ""
        self.in_title = False

    def _classes(self, a: dict) -> list[str]:
        return (a.get("class") or "").split()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self._open(tag, a, self_closing=tag in VOID)

    def handle_startendtag(self, tag, attrs):
        self._open(tag, dict(attrs), self_closing=True)

    def _open(self, tag, a, self_closing):
        cls = self._classes(a)
        if a.get("id"):
            self.ids[a["id"]] += 1
        if tag == "symbol" and a.get("id"):
            self.symbols.append(a["id"])
        if tag == "title" and not self.stack_has("svg"):
            self.in_title = True
        if tag == "a" and a.get("href", "").startswith("http"):
            self.anchors.append(a["href"])
        if tag == "section" and "slide" in cls and self.cur is None:
            self.cur = {
                "id": a.get("id", ""),
                "classes": cls,
                "title": a.get("data-title"),
                "chapter": a.get("data-chapter"),
                "sample": "data-sample" in a,
                "nosource": "data-nosource" in a,
                "line": self.getpos()[0],
                "html": [],
                "svgtext": [],
                "src_links": 0,
                "has_src": False,
                "pv_tag": False,
                "no_tag": False,
                "placeholder": 0,
                "raster": 0,
                "small_fonts": [],
                "refs": False,
            }
            self.cur_depth = len(self.stack) + 1
        if self.cur is not None:
            c = self.cur
            if "refs" in cls:
                c["refs"] = True
            if "src" in cls:
                c["has_src"] = True
                self.src_depth = len(self.stack) + 1
            if tag == "a" and self.src_depth and a.get("href", "").startswith("http"):
                c["src_links"] += 1
            if "tag" in cls and "pv" in cls:
                c["pv_tag"] = True
            if "tag" in cls and "no" in cls:
                c["no_tag"] = True
            if tag == "use" and a.get("href") == "#ph":
                c["placeholder"] += 1
            if tag == "img":
                s = a.get("src", "")
                if not (s.lower().endswith(".svg") or s.startswith("data:image/svg")):
                    c["raster"] += 1
            for m in re.finditer(r"font-size\s*:\s*([\d.]+)px", a.get("style", "")):
                if float(m.group(1)) < 11:
                    c["small_fonts"].append(m.group(1))
            if a.get("font-size") and re.fullmatch(r"[\d.]+", a["font-size"]) and float(a["font-size"]) < 11:
                c["small_fonts"].append(a["font-size"])
        if self_closing:
            return
        self.stack.append((tag, a))
        depth = len(self.stack)
        if tag in ("script", "style"):
            self.skip += 1
        if a.get("aria-hidden") == "true":
            self.hidden.append(depth)
        if tag == "svg":
            self.svg.append(depth)

    def stack_has(self, tag):
        return any(t == tag for t, _ in self.stack)

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if tag == "title":
            self.in_title = False
        idx = next((i for i in range(len(self.stack) - 1, -1, -1) if self.stack[i][0] == tag), None)
        if idx is None:
            return
        while len(self.stack) > idx:
            t, _ = self.stack.pop()
            depth = len(self.stack) + 1
            if t in ("script", "style"):
                self.skip -= 1
            if self.hidden and self.hidden[-1] == depth:
                self.hidden.pop()
            if self.svg and self.svg[-1] == depth:
                self.svg.pop()
            if self.src_depth and depth == self.src_depth:
                self.src_depth = None
            if self.cur is not None and depth == self.cur_depth:
                self.slides.append(self.cur)
                self.cur = None

    def handle_data(self, data):
        if self.in_title:
            self.title += data
        if self.skip or self.cur is None or self.hidden or self.src_depth:
            return
        (self.cur["svgtext"] if self.svg else self.cur["html"]).append(data)


def check_links(urls: list[str]) -> list[tuple[str, str]]:
    def probe(u: str) -> tuple[str, str]:
        for method in ("HEAD", "GET"):
            try:
                req = urllib.request.Request(u, method=method, headers={"User-Agent": "Mozilla/5.0 deck-link-check"})
                with urllib.request.urlopen(req, timeout=20) as r:  # noqa: S310 - checking the deck's own links
                    final = r.geturl()
                    final_l = final.lower()
                    note = ""
                    if any(tok in final_l for tok in ("/previous-versions/", "archived", "deprecated", "retired")):
                        note = f" -> redirects to archived/deprecated page {final}"
                    return u, f"{r.status}{note}"
            except urllib.error.HTTPError as e:
                if method == "HEAD" and e.code in (403, 404, 405, 429):
                    continue
                return u, f"HTTP {e.code}"
            except Exception as e:  # DNS, TLS, timeout
                if method == "HEAD":
                    continue
                return u, f"ERR {e.__class__.__name__}"
        return u, "ERR"

    with ThreadPoolExecutor(8) as ex:
        return list(ex.map(probe, sorted(set(urls))))


def main() -> int:
    for stream in (sys.stdout, sys.stderr):  # never crash on consoles that cannot encode slide text
        try:
            stream.reconfigure(errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("deck")
    ap.add_argument("--links", action="store_true", help="request every external link (network)")
    ap.add_argument(
        "--max-words",
        type=int,
        default=140,
        help="visible words per content slide, excluding the source footer (brief slides get +50%%)",
    )
    ap.add_argument("--json", help="write findings report to JSON file")
    a = ap.parse_args()

    raw = Path(a.deck).read_text(encoding="utf-8")
    p = DeckParser()
    p.feed(raw)
    findings: list[tuple[str, str, str]] = []

    def add(sev: str, where: str, msg: str) -> None:
        findings.append((sev, where, msg))

    # structure ---------------------------------------------------------------
    slides = p.slides
    if not slides:
        add("ERROR", "deck", 'no <section class="slide"> elements found')
    seen = Counter(s["id"] for s in slides)
    for s in slides:
        where = s["id"] or f"line {s['line']}"
        if not s["id"]:
            add("WARN", where, "slide has no id (deep links will use s1, s2 ...)")
        elif seen[s["id"]] > 1:
            add("ERROR", where, "duplicate slide id")
        if not s["title"]:
            add("WARN", where, "missing data-title (used by the slide menu and screen readers)")
        if not s["chapter"]:
            add("WARN", where, "missing data-chapter (drives the chapter progress bar)")
        if s["sample"]:
            add("WARN", where, "template sample slide still marked data-sample: replace its content or delete it")
    for k, v in p.ids.items():
        if v > 1:
            add("ERROR", "deck", f'id "{k}" is used {v} times (breaks <use>, markers and anchors)')
    for m in ("ICON-SPRITE:START", "ICON-SPRITE:END"):
        if m not in raw:
            add("WARN", "deck", f"marker <!-- {m} --> missing: icons cannot be rebuilt with build_icon_sprite.py")
    if "window.deck" not in raw:
        add("WARN", "deck", "deck engine API (window.deck) not found: render_check.py needs it")
    if "Replace with one sentence" in raw:
        add("WARN", "deck", "<meta name=description> still has template text")
    if p.title.strip().startswith("Cymbal · Agentic AI on Google Cloud"):
        add("WARN", "deck", "<title> still has the template title")

    # icons -------------------------------------------------------------------
    a_, b_ = raw.find("<!-- ICON-SPRITE:START -->"), raw.find("<!-- ICON-SPRITE:END -->")
    outside = raw[:a_] + raw[b_:] if a_ >= 0 and b_ > a_ else raw
    refs = set(re.findall(r'href="#([^"]+)"', outside)) | set(re.findall(r"url\(#([^)]+)\)", outside))
    for r in sorted(refs):
        if r and r not in p.ids:
            add("ERROR", "icons", f'reference "#{r}" has no matching id (icon or anchor will be blank)')
    unused = [s for s in p.symbols if s not in refs and s != "ph"]
    if unused:
        add(
            "INFO",
            "icons",
            f"{len(unused)} unused symbols (run build_icon_sprite.py build ... --prune): {', '.join(unused[:12])}",
        )
    for s in slides:
        if s["placeholder"]:
            add("WARN", s["id"], f"{s['placeholder']} placeholder icon(s) (#ph): replace with official icons or tell the user why")

    # offline -----------------------------------------------------------------
    offline = [
        (r"<script[^>]+\bsrc\s*=", "external <script src>"),
        (r"<link[^>]+href\s*=\s*[\"']?(https?:)?//", "external <link> (stylesheet/font/preconnect)"),
        (r"@import", "CSS @import"),
        (r"url\(\s*[\"']?(https?:)?//", "remote url() in CSS"),
        (r"<(img|image|use|source|video|audio)\b[^>]+(src|href)\s*=\s*[\"']?(https?:)?//", "remote media / icon reference"),
        (r"<iframe", "iframe"),
        (r"fonts\.googleapis|fonts\.gstatic|cdn\.jsdelivr|unpkg\.com|cdnjs\.", "CDN reference"),
    ]
    for pat, what in offline:
        for m in re.finditer(pat, raw, re.I):
            line = raw.count("\n", 0, m.start()) + 1
            add("ERROR", f"line {line}", f"not offline-safe: {what}")
    for script in re.findall(r"<script[^>]*>(.*?)</script>", raw, re.S | re.I):
        if re.search(r"\bfetch\(|XMLHttpRequest|sendBeacon|new WebSocket|import\(", script):
            add("ERROR", "script", "runtime network call in script (fetch/XHR/WebSocket/import)")

    # hygiene, evidence, density, privacy -------------------------------------
    for s in slides:
        sid = s["id"] or f"line {s['line']}"
        html_text = " ".join(s["html"])
        all_text = html_text + " " + " ".join(s["svgtext"])
        words = len(re.findall(r"[A-Za-z0-9][\w'’.-]*", html_text))
        limit = int(a.max_words * (1.5 if "brief" in s["classes"] else 1))
        content = not any(c in s["classes"] for c in ("title", "chapter"))
        if EMOJI.search(all_text):
            add("ERROR", sid, f"emoji/dingbat glyph used ({''.join(sorted(set(EMOJI.findall(all_text))))}): use official SVG icons instead")
        if SHAPES.search(all_text):
            add("WARN", sid, "geometric glyphs (■●◆...) in text: use CSS/SVG markers or icons")
        if s["raster"]:
            add("WARN", sid, f"{s['raster']} raster image(s): only for real screenshots the user supplied; prefer SVG")
        if LEFTOVER.search(all_text):
            add("ERROR", sid, f"leftover placeholder text: {LEFTOVER.search(all_text).group(0)!r}")
        if content and not s["refs"] and words > limit:
            add("WARN", sid, f"{words} visible words (limit {limit}): cut prose, move detail to a diagram or another slide")
        if content and sid != "references" and not s["nosource"] and not (s["has_src"] and s["src_links"]):
            add("WARN", sid, 'no source footer with an official link (<div class="src">); mark opinion/plan slides data-nosource')
        if re.search(r"\bpreview\b", all_text, re.I) and not s["pv_tag"]:
            add("INFO", sid, 'mentions \'preview\' without a Preview tag (<span class="tag pv">)')
        if re.search(r"\bdeprecated\b", all_text, re.I) and not s["no_tag"]:
            add("INFO", sid, 'mentions \'deprecated\' without a Deprecated tag (<span class="tag no">)')
        if s["small_fonts"]:
            add("WARN", sid, f"inline font sizes below 11px: {', '.join(sorted(set(s['small_fonts'])))}")
        if re.search(r"[\w.+-]+@[\w-]+\.[\w.]+", all_text):
            add("WARN", sid, "e-mail address in visible text")
        if CHATTER.search(all_text):
            add("WARN", sid, f"meeting/provenance chatter in a shareable deck: {CHATTER.search(all_text).group(0)!r}")
    for m in PRIVATE_LINK.finditer(raw):
        add("WARN", "links", f"internal/private link in deck: {m.group(0)[:90]}")

    # links -------------------------------------------------------------------
    if a.links:
        for u, status in check_links(p.anchors):
            ok = status.startswith(("2", "3")) and "archived" not in status and "deprecated" not in status
            add("INFO" if ok else "WARN", "link", f"{status}  {u}")

    # report ------------------------------------------------------------------
    order = {"ERROR": 0, "WARN": 1, "INFO": 2}
    findings.sort(key=lambda f: (order[f[0]], f[1]))
    counts = Counter(f[0] for f in findings)
    print(f"Deck: {a.deck}")
    print(
        f"Slides: {len(slides)}  |  symbols: {len(p.symbols)}  |  "
        f"errors {counts['ERROR']}  warnings {counts['WARN']}  info {counts['INFO']}"
    )
    by: dict[str, list[str]] = defaultdict(list)
    for sev, where, msg in findings:
        by[sev].append(f"  [{where}] {msg}")
    for sev in ("ERROR", "WARN", "INFO"):
        if by[sev]:
            print(f"\n{sev}")
            print("\n".join(by[sev]))
    if a.json:
        Path(a.json).write_text(
            json.dumps([{"severity": s, "where": w, "message": m} for s, w, m in findings], indent=2),
            encoding="utf-8",
        )
    return 1 if counts["ERROR"] else 0


if __name__ == "__main__":
    sys.exit(main())
