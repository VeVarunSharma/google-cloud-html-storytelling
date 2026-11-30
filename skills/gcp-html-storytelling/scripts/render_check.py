#!/usr/bin/env python3
"""Render a deck in a real browser and check every slide the way an audience sees it.

Per slide and viewport: screenshot, text overflowing the slide, clipped containers,
truncated text, text-on-text overlaps, labels spilling out of diagram boxes,
connector lines crossing labels or icons, icons covering text, unbalanced slides
(one empty band > 25% of the slide), and diagram text too small to read on phones.
Once per run: console/page errors, network requests (offline guarantee), keyboard,
hash deep links, menu, inert hidden slides, animated-workflow players, and optional
print-to-PDF page count. Works for decks and for one-page (data-mode="page") explainers.

Usage:
  python render_check.py deck.html [--out qa] [--sizes 1920x1080,1366x768,390x844]
                         [--slides id1,id2] [--theme light|dark|both] [--pdf]
                         [--browser auto|chrome|msedge|chromium]
Setup: pip install -r requirements.txt
       --browser auto (default) tries Chrome, then Microsoft Edge, then Playwright
       Chromium (`python -m playwright install chromium`).
Exit code 1 when any ERROR is found. Review the contact sheets in --out afterwards.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

BROWSER_CHOICES = ("auto", "chrome", "msedge", "chromium")

PROBE_JS = r"""
(arg) => {
  const all = document.querySelectorAll('.stage > .slide');
  const slide = arg && arg.idx != null ? all[arg.idx] : document.querySelector('.stage > .slide.active');
  if (!slide) return { error: 'no active slide' };
  const S = slide.getBoundingClientRect();
  const shown = (el) => {
    for (let e = el; e && e !== slide.parentElement; e = e.parentElement) {
      const cs = getComputedStyle(e);
      if (cs.display === 'none' || cs.visibility === 'hidden' || parseFloat(cs.opacity) === 0) return false;
    }
    return true;
  };
  const name = (el) => {
    const t = (el.textContent || '').trim().replace(/\s+/g, ' ').slice(0, 48);
    const c = (el.getAttribute('class') || '').trim().split(/\s+/).filter(Boolean).slice(0, 2).join('.');
    return el.tagName.toLowerCase() + (c ? '.' + c : '') + (t ? ' "' + t + '"' : '');
  };
  const inter = (a, b) => {
    const w = Math.min(a.x + a.w, b.x + b.w) - Math.max(a.x, b.x);
    const h = Math.min(a.y + a.h, b.y + b.h) - Math.max(a.y, b.y);
    return w > 0 && h > 0 ? { w, h, area: w * h } : null;
  };
  const texts = [];
  const tw = document.createTreeWalker(slide, NodeFilter.SHOW_TEXT);
  let n;
  while ((n = tw.nextNode())) {
    if (!n.nodeValue.trim()) continue;
    const el = n.parentElement;
    if (!el || el.closest('svg') || el.closest('.corner') || !shown(el)) continue;
    const r = document.createRange(); r.selectNodeContents(n);
    for (const b of r.getClientRects()) if (b.width > 1 && b.height > 1) texts.push({ x: b.left, y: b.top, w: b.width, h: b.height, el, svg: false });
  }
  slide.querySelectorAll('svg text').forEach((t) => {
    if (!shown(t)) return;
    const b = t.getBoundingClientRect();
    if (b.width > 1 && b.height > 1) texts.push({ x: b.left, y: b.top, w: b.width, h: b.height, el: t, svg: true });
  });
  const icons = [];
  slide.querySelectorAll('svg use, svg image').forEach((u) => {
    if (!shown(u)) return;
    const b = u.getBoundingClientRect();
    let x = b.left, y = b.top, r = b.right, bt = b.bottom;
    if (u.tagName.toLowerCase() === 'use' && u.hasAttribute('width') && u.hasAttribute('height') && u.getScreenCTM) {
      const ux = parseFloat(u.getAttribute('x') || '0'), uy = parseFloat(u.getAttribute('y') || '0');
      const uw = parseFloat(u.getAttribute('width')), uh = parseFloat(u.getAttribute('height'));
      const ctm = u.getScreenCTM();
      if (ctm && uw > 0 && uh > 0) {
        const pts = [[ux, uy], [ux + uw, uy], [ux, uy + uh], [ux + uw, uy + uh]].map(([px, py]) => new DOMPoint(px, py).matrixTransform(ctm));
        const vx0 = Math.min(...pts.map((p) => p.x)), vy0 = Math.min(...pts.map((p) => p.y));
        const vx1 = Math.max(...pts.map((p) => p.x)), vy1 = Math.max(...pts.map((p) => p.y));
        x = Math.max(x, vx0); y = Math.max(y, vy0); r = Math.min(r, vx1); bt = Math.min(bt, vy1);
      }
    }
    if (r - x > 2 && bt - y > 2) icons.push({ x, y, w: r - x, h: bt - y, el: u });
  });
  const out = { overflow: [], clipped: [], truncated: [], overlaps: [], spills: [], crossings: [], iconText: [], bands: [], phoneWarn: [], phoneInfo: [], texts: texts.length };
  const narrow = (arg && arg.page) || window.matchMedia('(max-width: 860px)').matches;
  // 1. text outside the slide
  for (const t of texts) {
    const off = narrow ? (t.x + t.w > S.right + 1 || t.x < S.left - 1) : (t.x < S.left - 1 || t.y < S.top - 1 || t.x + t.w > S.right + 1 || t.y + t.h > S.bottom + 1);
    if (off) out.overflow.push(name(t.el));
  }
  // 2. clipped or truncated containers
  if (!narrow && slide.scrollHeight > slide.clientHeight + 2) out.clipped.push('slide content is ' + (slide.scrollHeight - slide.clientHeight) + 'px taller than the slide');
  slide.querySelectorAll('*').forEach((el) => {
    if (el.closest('svg') || !shown(el)) return;
    const cs = getComputedStyle(el);
    const hid = (v) => v === 'hidden' || v === 'clip';
    if (el.classList.contains('title-art') || el.classList.contains('bar')) return;
    if (cs.textOverflow === 'ellipsis' && el.scrollWidth > el.clientWidth + 1) { out.truncated.push(name(el)); return; }
    if (hid(cs.overflowY) && el.scrollHeight > el.clientHeight + 2 && el !== slide) out.clipped.push(name(el) + ' hides ' + (el.scrollHeight - el.clientHeight) + 'px');
    if (hid(cs.overflowX) && el.scrollWidth > el.clientWidth + 2 && el !== slide) out.clipped.push(name(el) + ' hides ' + (el.scrollWidth - el.clientWidth) + 'px wide');
  });
  // 3. text on text
  for (let i = 0; i < texts.length; i++) for (let j = i + 1; j < texts.length; j++) {
    const a = texts[i], b = texts[j];
    if (a.el === b.el || a.el.contains(b.el) || b.el.contains(a.el)) continue;
    const k = inter(a, b);
    if (k && k.w > 2 && k.h > 2 && k.area > 0.08 * Math.min(a.w * a.h, b.w * b.h)) out.overlaps.push(name(a.el) + '  x  ' + name(b.el));
  }
  // 4. svg labels spilling out of the box they sit in
  const boxes = Array.from(slide.querySelectorAll('svg rect.box, svg circle.box')).filter(shown).map((r) => { const b = r.getBoundingClientRect(); return { x: b.left, y: b.top, w: b.width, h: b.height }; });
  for (const t of texts.filter((t) => t.svg)) {
    if (t.el.closest('.pill') || t.el.getAttribute('transform')) continue;
    const cx = t.x + Math.min(t.w, 12) / 2 + (t.el.classList.contains('c') ? t.w / 2 - 6 : 0), cy = t.y + t.h / 2;
    const host = boxes.filter((b) => cx >= b.x && cx <= b.x + b.w && cy >= b.y && cy <= b.y + b.h).sort((p, q) => p.w * p.h - q.w * q.h)[0];
    if (host && (t.x < host.x - 1.5 || t.x + t.w > host.x + host.w + 1.5 || t.y + t.h > host.y + host.h + 3)) out.spills.push(name(t.el));
  }
  // 5. connectors crossing labels or icons
  const labels = texts.filter((t) => t.svg && !t.el.closest('.pill') && !t.el.classList.contains('pin-t'));
  slide.querySelectorAll('svg path.flow, svg path.ln, svg line.ln, svg polyline.ln, svg polyline.flow').forEach((p) => {
    if (!shown(p) || typeof p.getTotalLength !== 'function') return;
    const L = p.getTotalLength(), m = p.getScreenCTM();
    if (!L || !m) return;
    const steps = Math.min(800, Math.ceil(L / 2));
    const hitT = new Set(), hitI = new Set();
    for (let k = 0; k <= steps; k++) {
      const q = p.getPointAtLength((L * k) / steps);
      const x = m.a * q.x + m.c * q.y + m.e, y = m.b * q.x + m.d * q.y + m.f;
      labels.forEach((t, i) => { if (x > t.x + 1.5 && x < t.x + t.w - 1.5 && y > t.y + 2 && y < t.y + t.h - 2) hitT.add(i); });
      icons.forEach((c, i) => { if (x > c.x + 3 && x < c.x + c.w - 3 && y > c.y + 3 && y < c.y + c.h - 3) hitI.add(i); });
    }
    hitT.forEach((i) => out.crossings.push('line crosses label ' + name(labels[i].el)));
    hitI.forEach((i) => out.crossings.push('line crosses icon ' + (icons[i].el.getAttribute('href') || '')));
  });
  // 6. icons covering text, and whole SVG graphics (art, diagrams) sitting on HTML text
  for (const c of icons) for (const t of texts) {
    if (c.el.closest('svg') && t.el.closest && t.el.closest('svg') === c.el.closest('svg') && t.svg) {
      const k = inter(c, t);
      if (k && k.area > Math.max(6, 0.15 * t.w * t.h)) out.iconText.push((c.el.getAttribute('href') || 'icon') + ' covers ' + name(t.el));
      continue;
    }
    const k = inter(c, t);
    if (k && k.area > 6 && (k.area > 0.1 * c.w * c.h || k.area > 0.1 * t.w * t.h)) out.iconText.push((c.el.getAttribute('href') || 'icon') + ' covers ' + name(t.el));
  }
  const htmlText = texts.filter((t) => !t.svg);
  slide.querySelectorAll('svg').forEach((g) => {
    if (g.closest('svg') !== g || !shown(g)) return;
    const b = g.getBoundingClientRect();
    if (b.width < 60 && b.height < 60) return;
    const box = { x: b.left, y: b.top, w: b.width, h: b.height };
    for (const t of htmlText) {
      if (g.contains(t.el)) continue;
      const k = inter(box, t);
      if (k && k.area > 20) { out.overlaps.push('graphic ' + name(g) + ' sits on ' + name(t.el)); break; }
    }
  });
  // 7. balance: the largest empty horizontal band inside the content area (desktop deck mode only)
  const k810 = S.height / 810;
  if (!narrow && !slide.classList.contains('title') && !slide.classList.contains('chapter')) {
    const src = slide.querySelector('.src');
    const top = S.top + 40 * k810;
    const bottom = (src && shown(src) && src.textContent.trim()) ? src.getBoundingClientRect().top - 4 * k810 : S.bottom - 40 * k810;
    const iv = [];
    const push = (y0, y1) => { if (y1 > top && y0 < bottom && y1 - y0 > 0.5) iv.push([Math.max(top, y0), Math.min(bottom, y1)]); };
    texts.forEach((t) => push(t.y, t.y + t.h));
    icons.forEach((c) => push(c.y, c.y + c.h));
    slide.querySelectorAll('.card, .step, .callout, table, .stamp, .chip, svg.dia rect, svg.dia path, svg.dia circle, svg.dia line, svg.dia polygon').forEach((el) => {
      if (!shown(el) || el.closest('.corner')) return;
      const b = el.getBoundingClientRect();
      if (b.width > 0.5) push(b.top, b.bottom);
    });
    iv.sort((p, q) => p[0] - q[0]);
    let cursor = top, gap = 0, at = top;
    for (const [y0, y1] of iv) { if (y0 - cursor > gap) { gap = y0 - cursor; at = cursor; } cursor = Math.max(cursor, y1); }
    if (bottom - cursor > gap) { gap = bottom - cursor; at = cursor; }
    if (gap / S.height > 0.25) out.bands.push(Math.round(100 * gap / S.height) + '% of the slide is one empty band (y ' + Math.round((at - S.top) / k810) + '-' + Math.round((at + gap - S.top) / k810) + ' of 810): centre the main block with .fill, enlarge the visual, or add content');
  }
  // 8. phones: diagram text that renders too small to read
  if (!(arg && arg.page) && window.matchMedia('(max-width: 860px)').matches) {
    slide.querySelectorAll('svg.dia').forEach((g) => {
      if (!shown(g) || g.getAttribute('aria-hidden') === 'true' || g.closest('[aria-hidden="true"]')) return;
      const vb = g.viewBox && g.viewBox.baseVal;
      const b = g.getBoundingClientRect();
      if (!vb || !vb.width || b.width < 1) return;
      const px = 13 * b.width / vb.width;
      if (px >= 6) return;
      const alt = Array.from(slide.querySelectorAll('.legend, .player-cap, ul, ol, table, .track, .arrowrow, .card')).some((e) => !g.contains(e) && shown(e) && e.textContent.trim().length > 40);
      (alt ? out.phoneInfo : out.phoneWarn).push('diagram text renders at ' + px.toFixed(1) + 'px on this screen' + (alt ? ' (a text legend/list explains it)' : ': add a .legend or list that explains it in text'));
    });
  }
  for (const k of Object.keys(out)) if (Array.isArray(out[k])) out[k] = Array.from(new Set(out[k]));
  return out;
}
"""

ERROR_KEYS = ("overflow", "clipped", "overlaps", "spills", "crossings", "iconText")
WARN_KEYS = ("truncated", "bands", "phoneWarn")
INFO_KEYS = ("phoneInfo",)


def launch_browser(pw, choice: str = "auto"):
    """Launch a Chromium-family browser. 'auto' tries Chrome -> Edge -> Playwright Chromium."""
    if choice == "auto":
        candidates = [
            ("chrome", {"channel": "chrome"}),
            ("msedge", {"channel": "msedge"}),
            ("chromium", {}),
        ]
    elif choice in ("chrome", "msedge"):
        candidates = [(choice, {"channel": choice})]
    elif choice == "chromium":
        candidates = [("chromium", {})]
    else:
        raise ValueError(f"Unsupported --browser value: {choice}")

    attempts: list[str] = []
    for label, kwargs in candidates:
        try:
            return pw.chromium.launch(**kwargs), label
        except Exception as exc:
            attempts.append(f"{label}: {exc}")
    raise RuntimeError(
        f"Could not launch browser ({choice}). Attempts: {'; '.join(attempts)}. "
        "Install Google Chrome or Microsoft Edge, or run `python -m playwright install chromium`."
    )


def count_pdf_pages(data: bytes) -> int:
    """Count pages in a Chromium/Chrome/Edge headless print PDF reliably."""
    page_objs = len(re.findall(rb"/Type\s*/Page(?![A-Za-z0-9_])", data))
    if page_objs:
        return page_objs
    counts = [int(m) for m in re.findall(rb"/Type\s*/Pages\b[^>]*?/Count\s+(\d+)", data, re.S)]
    return max(counts) if counts else 0


def contact_sheets(
    files: list[Path],
    out: Path,
    prefix: str,
    cols: int = 3,
    thumb_w: int = 640,
    per: int = 9,
    max_h: int = 1400,
) -> list[Path]:
    """Grid of thumbnails; rows take the tallest thumbnail so full-page phone shots fit too."""
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        return []
    sheets = []
    for start in range(0, len(files), per):
        batch = files[start:start + per]
        thumbs = []
        for f in batch:
            im = Image.open(f).convert("RGB")
            th = im.resize((thumb_w, max(1, int(thumb_w * im.height / im.width))))
            thumbs.append(th.crop((0, 0, thumb_w, min(th.height, max_h))))
        rows = [thumbs[i:i + cols] for i in range(0, len(thumbs), cols)]
        heights = [max(t.height for t in r) for r in rows]
        sheet = Image.new("RGB", (cols * thumb_w + (cols + 1) * 12, sum(heights) + len(rows) * 30 + 12), "#f1f3f4")
        d = ImageDraw.Draw(sheet)
        y = 12
        for r, (row, h) in enumerate(zip(rows, heights)):
            for c, th in enumerate(row):
                x = 12 + c * (thumb_w + 12)
                sheet.paste(th, (x, y))
                d.text((x, y + h + 6), batch[r * cols + c].stem, fill="#202124")
            y += h + 30
        p = out / f"{prefix}-sheet-{start // per + 1:02d}.png"
        sheet.save(p)
        sheets.append(p)
    return sheets


def deck_nav_checks(page, url: str, count: int, ids: list[str], out: Path, pdf: bool, report: dict) -> list[str]:
    nav: list[str] = []
    page.keyboard.press("End")
    if page.evaluate("deck.index()") != count - 1:
        nav.append("End key did not reach the last slide")
    if page.evaluate("location.hash") != "#" + ids[-1]:
        nav.append("hash not updated on navigation")
    if not page.evaluate("document.getElementById('next').disabled"):
        nav.append("Next not disabled on last slide")
    page.keyboard.press("Home")
    if page.evaluate("deck.index()") != 0:
        nav.append("Home key did not reach the first slide")
    if not page.evaluate("document.getElementById('prev').disabled"):
        nav.append("Previous not disabled on first slide")
    page.keyboard.press("ArrowRight")
    if count > 1 and page.evaluate("deck.index()") != 1:
        nav.append("ArrowRight did not advance")
    page.keyboard.press("ArrowLeft")
    page.keyboard.press("m")
    if not page.evaluate("document.getElementById('menu').classList.contains('open')"):
        nav.append("M did not open the slide menu")
    page.keyboard.press("Escape")
    if page.evaluate("document.getElementById('menu').classList.contains('open')"):
        nav.append("Escape did not close the slide menu")
    bad_inert = page.evaluate(
        "Array.from(document.querySelectorAll('.stage > .slide:not(.active)')).filter(s => !s.hasAttribute('inert')).length"
    )
    if bad_inert:
        nav.append(f"{bad_inert} hidden slides are not inert (focus can land on invisible controls)")
    if count > 2:
        page.goto(url + "#" + ids[2])
        page.wait_for_timeout(200)
        if page.evaluate("deck.index()") != 2:
            nav.append("deep link #<slide-id> did not open that slide")
    page.goto(url + "#no-such-slide")
    page.wait_for_timeout(200)
    if page.evaluate("deck.index()") != 0:
        nav.append("unknown hash did not fall back to the first slide")
    if pdf:
        page.emulate_media(media="print")
        try:
            data = page.pdf(
                width="1440px",
                height="810px",
                margin={"top": "0px", "right": "0px", "bottom": "0px", "left": "0px"},
                prefer_css_page_size=False,
                print_background=True,
                path=str(out / "print.pdf"),
            )
            pages = count_pdf_pages(data)
            report["global"]["pdf_pages"] = pages
            if pages != count:
                nav.append(f"print produced {pages} pages for {count} slides")
        finally:
            page.emulate_media(media="screen")
    return nav


def player_checks(page, url: str, ids: list[str], mode: str) -> list[str]:
    """Every [data-player]: starts complete, Play steps through, leaving the slide restores the full view."""
    nav: list[str] = []
    page.goto(url)
    page.wait_for_function("window.deck && window.deck.count() > 0")
    players = page.evaluate("""() => Array.from(document.querySelectorAll('[data-player]')).map(p => {
        const s = p.closest('.slide'); return { slide: s ? s.id : '', steps: p.querySelectorAll('[data-step]').length,
        ms: +p.dataset.interval || 1800 }; })""")
    for n, p in enumerate(players):
        where = f"player on #{p['slide']}"
        if p["steps"] < 2:
            nav.append(f"{where} has fewer than two [data-step] groups")
            continue
        if mode == "deck":
            page.evaluate("i => deck.go(i)", ids.index(p["slide"]))
        sel = f"document.querySelectorAll('[data-player]')[{n}]"
        on = lambda: page.evaluate(f"{sel}.querySelectorAll('[data-step].on').length")
        if on() != p["steps"]:
            nav.append(f"{where} does not start in the complete static state")
        page.evaluate(f"{sel}.querySelector('[data-act=\"toggle\"]').click()")
        first = on()
        cap = page.evaluate(f"{sel}.querySelector('.player-cap').textContent.trim()")
        page.wait_for_timeout(int(p["ms"] * 1.6))
        if not (0 < first < on() <= p["steps"]):
            nav.append(f"{where} did not advance step by step after Play")
        if not cap:
            nav.append(f"{where} shows no caption while stepping")
        if mode == "deck":
            other = 0 if ids.index(p["slide"]) else 1
            page.evaluate("i => deck.go(i)", other)
            if on() != p["steps"]:
                nav.append(f"{where} did not reset to the complete view after leaving the slide")
    return nav


def main() -> int:
    for stream in (sys.stdout, sys.stderr):  # never crash on consoles that cannot encode slide text
        try:
            stream.reconfigure(errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("deck")
    ap.add_argument("--out", default=None, help="output folder (default: <deck>-qa next to the deck)")
    ap.add_argument("--sizes", default="1920x1080,1366x768,390x844")
    ap.add_argument("--slides", default="", help="comma-separated slide ids (default: all)")
    ap.add_argument("--theme", default="light", choices=["light", "dark", "both"])
    ap.add_argument("--pdf", action="store_true", help="print to PDF and compare page count with slide count")
    ap.add_argument(
        "--browser",
        default="auto",
        choices=BROWSER_CHOICES,
        help="browser to launch: auto (default: chrome -> msedge -> chromium), chrome, msedge, or chromium",
    )
    ap.add_argument("--no-shots", action="store_true", help="skip screenshots (faster)")
    a = ap.parse_args()

    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("Playwright is not installed: pip install -r requirements.txt")
        return 2

    deck = Path(a.deck).resolve()
    out = Path(a.out) if a.out else deck.with_name(deck.stem + "-qa")
    out.mkdir(parents=True, exist_ok=True)
    url = deck.as_uri()
    themes = ["light", "dark"] if a.theme == "both" else [a.theme]
    sizes = [tuple(int(v) for v in s.lower().split("x")) for s in a.sizes.split(",") if s]
    report: dict = {"deck": str(deck), "runs": [], "global": {}}
    errors = warns = 0

    with sync_playwright() as p:
        try:
            browser, launched = launch_browser(p, a.browser)
        except Exception as exc:
            print(str(exc))
            return 2
        report["global"]["browser"] = launched
        print(f"Browser: {launched}")
        console: list[str] = []
        external: set[str] = set()

        def new_page(w: int, h: int):
            ctx = browser.new_context(viewport={"width": w, "height": h}, reduced_motion="reduce", device_scale_factor=1)
            page = ctx.new_page()
            page.on("console", lambda m: console.append(f"console.{m.type}: {m.text}") if m.type == "error" else None)
            page.on("pageerror", lambda e: console.append(f"pageerror: {e}"))
            page.on(
                "request",
                lambda r: external.add(r.url) if not r.url.startswith(("file:", "data:", "blob:", "about:")) else None,
            )
            return ctx, page

        # ---- navigation and behaviour checks (desktop, once) ----------------
        ctx, page = new_page(1600, 900)
        page.goto(url)
        page.wait_for_function("window.deck && window.deck.count() > 0", timeout=10000)
        nav: list[str] = []
        count = page.evaluate("deck.count()")
        ids = page.evaluate("deck.ids()")
        mode = page.evaluate("deck.mode ? deck.mode() : 'deck'")
        report["global"]["mode"] = mode
        if mode == "page":
            page.keyboard.press("m")
            if not page.evaluate("document.getElementById('menu').classList.contains('open')"):
                nav.append("M did not open the section menu")
            page.keyboard.press("Escape")
            if count > 2:
                page.goto(url + "#" + ids[2])
                page.wait_for_timeout(400)
                if page.evaluate("window.scrollY") < 50:
                    nav.append("deep link #<section-id> did not scroll to that section")
            if a.pdf:
                page.emulate_media(media="print")
                try:
                    data = page.pdf(
                        width="1440px",
                        height="810px",
                        margin={"top": "0px", "right": "0px", "bottom": "0px", "left": "0px"},
                        prefer_css_page_size=False,
                        print_background=True,
                        path=str(out / "print.pdf"),
                    )
                    report["global"]["pdf_pages"] = count_pdf_pages(data)
                finally:
                    page.emulate_media(media="screen")
        else:
            nav += deck_nav_checks(page, url, count, ids, out, a.pdf, report)
        nav += player_checks(page, url, ids, mode)
        ctx.close()
        report["global"]["slides"] = count
        report["global"]["navigation"] = nav

        # ---- per viewport / theme / slide -----------------------------------
        wanted = [s for s in a.slides.split(",") if s] or ids
        for theme in themes:
            for (w, h) in sizes:
                ctx, page = new_page(w, h)
                page.goto(f"{url}?theme={theme}")
                page.wait_for_function("window.deck && window.deck.count() > 0", timeout=10000)
                page.evaluate("document.fonts && document.fonts.ready")
                tag = f"{theme}-{w}x{h}"
                shot_dir = out / tag
                shot_dir.mkdir(exist_ok=True)
                files: list[Path] = []
                run: dict = {"viewport": tag, "slides": {}}
                hscroll = page.evaluate("document.documentElement.scrollWidth > document.documentElement.clientWidth + 1")
                if hscroll:
                    run["page"] = "horizontal page scrollbar"
                if mode == "page":
                    for i, sid in enumerate(ids):
                        if sid not in wanted:
                            continue
                        res = page.evaluate(PROBE_JS, {"idx": i, "page": True})
                        issues = {k: v for k, v in res.items() if isinstance(v, list) and v}
                        if issues:
                            run["slides"][sid] = issues
                    if not a.no_shots:
                        f = shot_dir / "page.png"
                        page.screenshot(path=str(f), full_page=True)
                        run["sheets"] = [str(f)]
                    report["runs"].append(run)
                    ctx.close()
                    continue
                for sid in wanted:
                    if sid not in ids:
                        continue
                    i = ids.index(sid)
                    page.evaluate("i => deck.go(i)", i)
                    page.wait_for_timeout(120)
                    res = page.evaluate(PROBE_JS)
                    issues = {k: v for k, v in res.items() if isinstance(v, list) and v}
                    if issues:
                        run["slides"][sid] = issues
                    if not a.no_shots:
                        f = shot_dir / f"{i + 1:02d}-{sid}.png"
                        page.screenshot(path=str(f), full_page=w < 861)
                        files.append(f)
                if files:
                    cols, tw, per = (3, 640, 9) if w >= 861 else (6, 300, 12)
                    run["sheets"] = [str(s) for s in contact_sheets(files, out, tag, cols, tw, per)]
                report["runs"].append(run)
                ctx.close()
        browser.close()
        report["global"]["console"] = console
        report["global"]["network"] = sorted(external)

    # ---- summary ------------------------------------------------------------
    g = report["global"]
    print(
        f"Deck: {deck}\n"
        f"Slides: {g['slides']}  |  mode: {g.get('mode', 'deck')}  |  "
        f"browser: {g.get('browser', a.browser)}  |  output: {out}"
    )
    for item in g["navigation"]:
        print(f"ERROR nav: {item}")
        errors += 1
    for item in g["console"]:
        print(f"ERROR {item}")
        errors += 1
    for item in g["network"]:
        print(f"ERROR network request (deck is not offline-safe): {item}")
        errors += 1
    for run in report["runs"]:
        if run.get("page"):
            print(f"ERROR [{run['viewport']}] {run['page']}")
            errors += 1
        for sid, issues in run["slides"].items():
            for k, vals in issues.items():
                sev = "ERROR" if k in ERROR_KEYS else "INFO" if k in INFO_KEYS else "WARN"
                for v in vals[:6]:
                    print(f"{sev} [{run['viewport']}] {sid} {k}: {v}")
                if len(vals) > 6:
                    print(f"{sev} [{run['viewport']}] {sid} {k}: ... {len(vals) - 6} more")
                if sev == "ERROR":
                    errors += len(vals)
                elif sev == "WARN":
                    warns += len(vals)
        for s in run.get("sheets", []):
            print(f"sheet: {s}")
    if "pdf_pages" in g:
        print(f"print: {g['pdf_pages']} PDF pages")
    (out / "render-report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"\nRESULT: {errors} error(s), {warns} warning(s). Report: {out / 'render-report.json'}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
