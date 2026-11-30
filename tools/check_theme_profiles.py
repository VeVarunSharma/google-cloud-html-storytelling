#!/usr/bin/env python3
"""Browser regression suite for Cloud Daylight + Cloud Night themes, WCAG AA contrast,
keyboard/menu/fullscreen/reduced-motion/player behaviour, page mode, and icon licenses.

Uses the existing Playwright dependency from skills/gcp-html-storytelling/scripts/requirements.txt.
Usage: python tools/check_theme_profiles.py [--browser auto|chrome|msedge|chromium]
"""
from __future__ import annotations

import argparse
import importlib.util
import inspect
import json
import re
import sys
import tempfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOLS = Path(__file__).resolve().parent
SKILL = ROOT / "skills" / "gcp-html-storytelling"

if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

from build_example import EXAMPLES, example_html  # noqa: E402

THEME_SURFACE_RGB = {
    "light": {"body": "rgb(248, 249, 250)", "slide": "rgb(255, 255, 255)"},  # Cloud Daylight (#f8f9fa / #ffffff)
    "dark": {"body": "rgb(19, 19, 20)", "slide": "rgb(30, 31, 32)"},         # Cloud Night (#131314 / #1e1f20)
}
CONTRAST_SELECTORS = ("h1", "h1 b", "h2", ".lede", ".eyebrow", ".src", "svg.dia text.lbl")


def _load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec and spec.loader, f"Could not load {path}"
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def contrast(fg: list[float], bg: list[float]) -> float:
    def luminance(rgb: list[float]) -> float:
        linear = [
            v / 255 / 12.92 if v / 255 <= 0.04045 else ((v / 255 + 0.055) / 1.055) ** 2.4
            for v in rgb[:3]
        ]
        return sum(v * weight for v, weight in zip(linear, (0.2126, 0.7152, 0.0722)))

    a, b = sorted((luminance(fg), luminance(bg)))
    return (b + 0.05) / (a + 0.05)


def check_icons() -> None:
    builder = _load_module("icon_builder", SKILL / "scripts" / "build_icon_sprite.py")
    sig = inspect.signature(builder.to_symbol)
    kwargs = {"currentcolor_wrap": True} if "currentcolor_wrap" in sig.parameters else {}
    res = builder.to_symbol(
        b'<svg viewBox="0 0 24 24"><path d="M0 0H24V24Z"/></svg>',
        "ms-test",
        "ms:home:24",
        **kwargs,
    )
    symbol = res[0] if isinstance(res, tuple) else res
    sprite = builder.sprite_html({"ms-test": symbol})
    assert "apache" in sprite.lower() and "2.0" in sprite, "Material Symbols sprite missing Apache 2.0 notice"
    retained = {m.group(1): m.group(0) for m in builder.SYMBOL_RE.finditer(sprite)}
    reinjected = builder.sprite_html(retained)
    assert "apache" in reinjected.lower() and "2.0" in reinjected, "reinjection lost the Apache 2.0 notice"
    empty_sprite = builder.sprite_html({})
    assert "apache" not in empty_sprite.lower(), "unrelated empty sprite gained Material Symbols attribution"

    url_ref_re = re.compile(r"""url\(\s*['"]?#([^)'"]+)['"]?\s*\)""")
    icon_map = json.loads((SKILL / "assets" / "icon-map.default.json").read_text(encoding="utf-8"))
    for name in EXAMPLES:
        path = ROOT / "examples" / name
        if not path.exists():
            raise AssertionError(f"{name} missing: run python tools/build_example.py")
        before, embedded, after = builder.split_deck(path.read_text(encoding="utf-8"))
        symbols = {m.group(1): m.group(0) for m in builder.SYMBOL_RE.finditer(embedded)}
        sprite_ids = re.findall(r'\bid="([^"]+)"', embedded)
        dup_ids = sorted(i for i, c in Counter(sprite_ids).items() if c > 1)
        assert not dup_ids, (name, "duplicate IDs in sprite", dup_ids)
        ms_count = 0
        for icon in builder.referenced_ids(before + after):
            source = icon_map.get(icon, "")
            if not (icon.startswith("ms-") or source.startswith("ms:")):
                continue
            ms_count += 1
            assert icon in symbols, (name, "missing Material Symbol", icon)
            assert "viewBox=" in symbols[icon], (name, icon, "missing viewBox")
            assert "currentColor" in symbols[icon], (name, icon, "missing currentColor")
        assert ms_count > 0, (name, "expected at least one ms-* icon reference")
        assert "apache" in embedded.lower() and "2.0" in embedded, (name, "missing Apache 2.0 notice")

        if name == "antigravity-agent-platform-story.html":
            hoisted = builder.SYMBOL_RE.sub("", embedded)
            sprite_id_set = set(sprite_ids)

            for tag, attrs in re.findall(r"<(filter|mask)\b([^>]*)>", embedded):
                id_m = re.search(r'\bid="([^"]+)"', attrs)
                assert id_m, (name, f"sprite <{tag}> missing id attribute")
                def_id = id_m.group(1)
                assert any(def_id.startswith((f"{s}-", f"{s}_")) for s in symbols), (
                    name, f"unprefixed sprite <{tag}> id", def_id
                )

            assert "agy-icon" in symbols, (name, "missing agy-icon symbol")
            assert "viewBox=" in symbols["agy-icon"], (name, "agy-icon missing viewBox")
            hoisted_masks = [m.group(1) for m in re.finditer(r'<mask\b[^>]*\bid="([^"]+)"', hoisted)]
            hoisted_filters = [m.group(1) for m in re.finditer(r'<filter\b[^>]*\bid="([^"]+)"', hoisted)]
            agy_masks = [i for i in hoisted_masks if i.startswith(("agy-icon-", "agy-icon_"))]
            agy_filters = [i for i in hoisted_filters if i.startswith(("agy-icon-", "agy-icon_"))]
            assert agy_masks, (name, "agy-icon missing hoisted prefixed <mask> def in sprite <defs>")
            assert agy_filters, (name, "agy-icon missing hoisted prefixed <filter> def in sprite <defs>")
            agy_refs = set(url_ref_re.findall(symbols["agy-icon"]))
            assert agy_refs, (name, "agy-icon expected to reference hoisted url(#...) mask/filter defs")
            for ref_id in sorted(agy_refs):
                assert ref_id.startswith(("agy-icon-", "agy-icon_")), (name, "agy-icon unprefixed ref", ref_id)
                assert ref_id in sprite_id_set, (name, "agy-icon unresolved ref", ref_id)

            assert "gdm-gemma" in symbols, (name, "missing gdm-gemma symbol")
            assert "viewBox=" in symbols["gdm-gemma"], (name, "gdm-gemma missing viewBox")
            hoisted_grads = [m.group(1) for m in re.finditer(r'<linearGradient\b[^>]*\bid="([^"]+)"', hoisted)]
            gemma_grads = [i for i in hoisted_grads if i.startswith(("gdm-gemma-", "gdm-gemma_"))]
            assert gemma_grads, (name, "gdm-gemma missing hoisted prefixed <linearGradient> def in sprite <defs>")
            gemma_refs = set(url_ref_re.findall(symbols["gdm-gemma"]))
            assert gemma_refs, (name, "gdm-gemma expected to reference hoisted url(#...) linearGradient def")
            for ref_id in sorted(gemma_refs):
                assert ref_id.startswith(("gdm-gemma-", "gdm-gemma_")), (name, "gdm-gemma unprefixed ref", ref_id)
                assert ref_id in sprite_id_set, (name, "gdm-gemma unresolved ref", ref_id)


def to_page_mode(html: str) -> str:
    m = re.search(r"<html\b[^>]*>", html, flags=re.I)
    if not m:
        raise ValueError("No <html> opening tag found")
    tag = m.group(0)
    if re.search(r"\bdata-mode=", tag, flags=re.I):
        new_tag = re.sub(r'(\bdata-mode=")[^"]*(")', r"\g<1>page\g<2>", tag, count=1, flags=re.I)
    else:
        new_tag = tag[:-1] + ' data-mode="page">'
    return html[: m.start()] + new_tag + html[m.end() :]


def check_slide_contrast(page, name: str, theme: str, arch_idx: int) -> None:
    """Verify WCAG AA (>= 4.5:1) contrast across title slide, architecture slide, and #next button."""
    probe = """(selectors) => {
      const parseRgba = (value) => {
        const m = (value || '').match(/[\\d.]+/g);
        if (!m || m.length < 3) return null;
        const r = Number(m[0]), g = Number(m[1]), b = Number(m[2]);
        const a = m.length >= 4 ? Number(m[3]) : 1;
        return [r, g, b, a];
      };
      const blend = (fg, bg) => {
        const a = fg[3];
        return [
          fg[0] * a + bg[0] * (1 - a),
          fg[1] * a + bg[1] * (1 - a),
          fg[2] * a + bg[2] * (1 - a),
        ];
      };
      const slide = document.querySelector('.stage > .slide.active') || document.querySelector('.slide');
      const slideBg = parseRgba(getComputedStyle(slide).backgroundColor);
      const out = [];
      for (const sel of selectors) {
        const el = slide.querySelector(sel);
        if (!el) continue;
        const cs = getComputedStyle(el);
        const raw = el instanceof SVGElement ? cs.fill : cs.color;
        const fg = parseRgba(raw);
        if (!fg) continue;
        out.push({ selector: sel, fg: blend(fg, slideBg), bg: slideBg.slice(0, 3) });
      }
      return out;
    }"""

    seen_selectors: set[str] = set()
    page.evaluate("deck.go(0)")
    page.wait_for_timeout(80)
    samples = page.evaluate(probe, list(CONTRAST_SELECTORS))

    next_pair = page.evaluate("""() => {
      const parseRgba = (v) => {
        const m = (v || '').match(/[\\d.]+/g);
        return m ? m.slice(0, 4).map(Number) : null;
      };
      const btn = document.getElementById('next');
      const cs = getComputedStyle(btn);
      const bg = parseRgba(cs.backgroundColor);
      const fg = parseRgba(cs.color);
      const a = fg.length >= 4 ? fg[3] : 1;
      return {
        selector: '#next',
        fg: [fg[0] * a + bg[0] * (1 - a), fg[1] * a + bg[1] * (1 - a), fg[2] * a + bg[2] * (1 - a)],
        bg: bg.slice(0, 3),
      };
    }""")
    samples.append(next_pair)

    if arch_idx >= 0:
        page.evaluate("i => deck.go(i)", arch_idx)
        page.wait_for_timeout(80)
        samples.extend(page.evaluate(probe, list(CONTRAST_SELECTORS)))

    # Fall back to any other content slide if a requested selector was not on slide 0 or arch slide
    for sel in CONTRAST_SELECTORS:
        if any(s["selector"] == sel for s in samples):
            continue
        extra = page.evaluate(
            """(sel) => {
              const parseRgba = (v) => {
                const m = (v || '').match(/[\\d.]+/g);
                if (!m || m.length < 3) return null;
                return [Number(m[0]), Number(m[1]), Number(m[2]), m.length >= 4 ? Number(m[3]) : 1];
              };
              const el = document.querySelector('.stage > .slide ' + sel);
              if (!el) return null;
              const slide = el.closest('.slide');
              const bg = parseRgba(getComputedStyle(slide).backgroundColor);
              const cs = getComputedStyle(el);
              const fg = parseRgba(el instanceof SVGElement ? cs.fill : cs.color);
              if (!fg || !bg) return null;
              const a = fg[3];
              return {
                selector: sel,
                fg: [fg[0] * a + bg[0] * (1 - a), fg[1] * a + bg[1] * (1 - a), fg[2] * a + bg[2] * (1 - a)],
                bg: bg.slice(0, 3),
              };
            }""",
            sel,
        )
        if extra:
            samples.append(extra)

    for item in samples:
        ratio = contrast(item["fg"], item["bg"])
        seen_selectors.add(item["selector"])
        assert ratio >= 4.5, (name, theme, item["selector"], item["fg"], item["bg"], f"contrast={ratio:.2f}")

    missing = (set(CONTRAST_SELECTORS) | {"#next"}) - seen_selectors
    assert not missing, (name, theme, "selectors not found for contrast check", sorted(missing))
    page.evaluate("deck.go(0)")


def assert_surface_colors(page, name: str, theme: str) -> None:
    expected = THEME_SURFACE_RGB[theme]
    actual_body = page.locator("body").evaluate("el => getComputedStyle(el).backgroundColor")
    actual_slide = page.locator(".slide").first.evaluate("el => getComputedStyle(el).backgroundColor")
    assert actual_body == expected["body"], (name, theme, "body bg", actual_body, expected["body"])
    assert actual_slide == expected["slide"], (name, theme, "slide bg", actual_slide, expected["slide"])


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(errors="replace")
        except (AttributeError, ValueError):
            pass

    renderer = _load_module("render_check", SKILL / "scripts" / "render_check.py")

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument(
        "--browser",
        default="auto",
        choices=renderer.BROWSER_CHOICES,
        help="browser to launch: auto (default: chrome -> msedge -> chromium), chrome, msedge, or chromium",
    )
    args = ap.parse_args()

    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("Playwright is not installed: pip install -r skills/gcp-html-storytelling/scripts/requirements.txt")
        return 2

    check_icons()

    with sync_playwright() as pw, tempfile.TemporaryDirectory(prefix="gcp-story-theme-") as temp:
        browser, launched = renderer.launch_browser(pw, args.browser)
        print(f"Browser: {launched}")
        context = browser.new_context(viewport={"width": 1366, "height": 768}, reduced_motion="reduce")
        page = context.new_page()
        external: list[str] = []
        errors: list[str] = []
        page.on(
            "request",
            lambda r: external.append(r.url) if not r.url.startswith(("file:", "data:", "about:", "blob:")) else None,
        )
        page.on("pageerror", lambda err: errors.append(f"pageerror: {err}"))
        page.on("console", lambda msg: errors.append(f"console.{msg.type}: {msg.text}") if msg.type == "error" else None)

        for name, meta in EXAMPLES.items():
            url = (ROOT / "examples" / name).as_uri()
            page.goto(url)
            page.wait_for_function("window.deck && deck.count() > 0")
            page.evaluate("localStorage.clear()")

            # Default light theme, ?theme=dark override, invalid fallback
            for query, expected_theme in (("", "light"), ("?theme=dark", "dark"), ("?theme=invalid", "light")):
                page.goto(url + query)
                page.wait_for_function("window.deck && deck.count() > 0")
                assert page.locator("html").get_attribute("data-theme") == expected_theme, (name, query)
                assert_surface_colors(page, name, expected_theme)

            # Toggle between Cloud Daylight and Cloud Night via #themeBtn + contrast + reduced motion
            page.goto(url + "?theme=light")
            page.wait_for_function("window.deck && deck.count() > 0")
            count, ids = page.evaluate("[deck.count(), deck.ids()]")
            arch_id = meta["architecture"]
            arch_idx = ids.index(arch_id) if arch_id in ids else -1
            assert arch_idx >= 0, (name, f"missing expected architecture slide #{arch_id}", ids)

            for theme in ("light", "dark"):
                if theme == "dark":
                    page.locator("#themeBtn").click()
                    page.wait_for_function("t => document.documentElement.dataset.theme === t", arg="dark")
                assert page.locator("html").get_attribute("data-theme") == theme
                assert_surface_colors(page, name, theme)
                assert page.evaluate("[deck.count(), deck.ids()]") == [count, ids]
                check_slide_contrast(page, name, theme, arch_idx)

                # Reduced motion collapses animations
                anim_dur = page.locator(".slide.active .rv").first.evaluate(
                    "el => parseFloat(getComputedStyle(el).animationDuration)"
                )
                assert anim_dur < 0.01, (name, theme, f"animationDuration={anim_dur}")

                # Keyboard navigation
                page.keyboard.press("End")
                assert page.evaluate("deck.index()") == count - 1
                assert page.locator("#next").is_disabled()
                page.keyboard.press("Home")
                assert page.evaluate("deck.index()") == 0
                assert page.locator("#prev").is_disabled()
                page.keyboard.press("ArrowRight")
                assert page.evaluate("deck.index()") == 1
                page.keyboard.press("ArrowLeft")
                assert page.evaluate("deck.index()") == 0

                # Slide menu + Escape restores focus to #menuBtn
                page.keyboard.press("m")
                assert page.locator("#menu").is_visible()
                assert page.locator("#menu .item[aria-current='step']").count() == 1
                page.keyboard.press("Escape")
                assert not page.locator("#menu").is_visible()
                assert page.evaluate("document.activeElement && document.activeElement.id") == "menuBtn"

            # Fullscreen button click + F toggle + aria-pressed
            page.locator("#fsBtn").click()
            page.wait_for_function(
                "Boolean(document.fullscreenElement) && document.getElementById('fsBtn').getAttribute('aria-pressed') === 'true'"
            )
            assert page.locator("#fsBtn").get_attribute("aria-pressed") == "true"
            page.keyboard.press("f")
            page.wait_for_function(
                "!document.fullscreenElement && document.getElementById('fsBtn').getAttribute('aria-pressed') === 'false'"
            )
            assert page.locator("#fsBtn").get_attribute("aria-pressed") == "false"

            # localStorage persistence vs query precedence (last toggle saved "dark")
            page.goto(url + "?theme=light")
            page.wait_for_function("window.deck && deck.count() > 0")
            assert page.locator("html").get_attribute("data-theme") == "light", "query must override saved dark theme"
            page.goto(url)
            page.wait_for_function("window.deck && deck.count() > 0")
            assert page.locator("html").get_attribute("data-theme") == "dark", "saved localStorage theme was lost"

            # Animated workflow player on sample-deck.html
            if name == "sample-deck.html":
                player_count = page.locator("[data-player]").count()
                assert player_count >= 1, "sample-deck.html should contain at least one [data-player]"
                player_issues = renderer.player_checks(page, url + "?theme=light", ids, "deck")
                assert not player_issues, (name, "player checks failed", player_issues)

            # Verify agy-icon visible bounding box and hoisted mask/filter DOM resolution
            if name == "antigravity-agent-platform-story.html":
                page.goto(url + "?theme=light")
                page.wait_for_function("window.deck && deck.count() > 0")
                agy_check = page.evaluate("""() => {
                  const uses = Array.from(document.querySelectorAll('use')).filter(
                    u => (u.getAttribute('href') || u.getAttribute('xlink:href')) === '#agy-icon'
                  );
                  const boxes = uses.map(u => {
                    const r = u.getBoundingClientRect();
                    return { width: r.width, height: r.height };
                  });
                  const visible = boxes.filter(b => b.width > 10 && b.height > 10);

                  const sym = document.getElementById('agy-icon');
                  const sprite = sym ? sym.closest('svg') : null;
                  const refRe = /url\\(\\s*['"]?#([^)'"]+)['"]?\\s*\\)/g;
                  const refIds = [];
                  const queue = [sym ? sym.innerHTML : ''];
                  while (queue.length > 0) {
                    const chunk = queue.shift();
                    refRe.lastIndex = 0;
                    let m;
                    while ((m = refRe.exec(chunk)) !== null) {
                      if (!refIds.includes(m[1])) {
                        refIds.push(m[1]);
                        const target = document.getElementById(m[1]);
                        if (target) queue.push(target.innerHTML);
                      }
                    }
                  }
                  const resolved = refIds.map(id => {
                    const el = document.getElementById(id);
                    return {
                      id,
                      found: Boolean(el),
                      tag: el ? el.tagName.toLowerCase() : null,
                      hoisted: Boolean(el && sprite && sprite.contains(el) && !sym.contains(el)),
                    };
                  });
                  return {
                    useCount: uses.length,
                    visibleCount: visible.length,
                    boxes,
                    hasSymbol: Boolean(sym),
                    refIds,
                    resolved,
                  };
                }""")
                assert agy_check["hasSymbol"], (name, "missing #agy-icon symbol in DOM")
                assert agy_check["useCount"] > 0, (name, "no <use href='#agy-icon'> found in DOM")
                assert agy_check["visibleCount"] > 0, (
                    name,
                    "expected visible <use href='#agy-icon'> with width > 10 && height > 10",
                    agy_check["boxes"],
                )
                assert agy_check["refIds"], (name, "#agy-icon references no url(#...) mask/filter defs")
                missing_refs = [r["id"] for r in agy_check["resolved"] if not r["found"]]
                assert not missing_refs, (name, "#agy-icon referenced def IDs missing in DOM", missing_refs)
                unhoisted_refs = [r for r in agy_check["resolved"] if r["tag"] in ("mask", "filter") and not r["hoisted"]]
                assert not unhoisted_refs, (name, "#agy-icon mask/filter defs not hoisted outside <symbol>", unhoisted_refs)
                resolved_tags = {r["tag"] for r in agy_check["resolved"]}
                assert "mask" in resolved_tags and "filter" in resolved_tags, (
                    name,
                    "#agy-icon expected resolved hoisted <mask> and <filter> defs in DOM",
                    agy_check["resolved"],
                )

            # One-page scrolling mode (data-mode="page") on desktop + phone + anchor scroll
            raw_html = (ROOT / "examples" / name).read_text(encoding="utf-8")
            expected_ids = re.findall(r'<section class="slide[^"]*" id="([^"]+)"', example_html(name))
            page_file = Path(temp) / name
            page_file.write_text(to_page_mode(raw_html), encoding="utf-8")

            page.set_viewport_size({"width": 1366, "height": 768})
            page.goto(page_file.as_uri() + "?theme=light")
            page.wait_for_function("window.deck && deck.mode() === 'page'")
            assert page.evaluate("deck.ids()") == expected_ids
            assert page.locator(".slide:visible").count() == len(expected_ids)
            assert page.locator(".slide[inert]").count() == 0
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), (name, "desktop page overflow")

            page.set_viewport_size({"width": 390, "height": 844})
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), (name, "phone page overflow")
            assert page.locator(".slide:visible").count() == len(expected_ids)
            assert page.locator(".slide[inert]").count() == 0
            page.keyboard.press("m")
            assert page.locator("#menu").is_visible()
            page.keyboard.press("Escape")

            page.goto(page_file.as_uri() + "?theme=dark#" + arch_id)
            page.wait_for_function("window.deck && deck.mode() === 'page'")
            page.wait_for_timeout(300)
            assert page.locator("#" + arch_id).is_visible()
            assert page.evaluate("window.scrollY") > 0, (name, f"#{arch_id} anchor did not scroll")

            page.set_viewport_size({"width": 1366, "height": 768})
            print(f"ok    {name} (themes, contrast, nav, fullscreen, reduced motion, page mode)")

        assert not external, f"Runtime network requests detected: {external}"
        assert not errors, f"Browser console/page errors detected: {errors}"
        browser.close()

    print(
        "PASSED: Cloud Daylight/Night themes, WCAG AA contrast, keyboard/menu/fullscreen, "
        "reduced motion, player, offline page mode, hoisted agy-icon/gdm-gemma defs, and Material Symbols licenses"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
