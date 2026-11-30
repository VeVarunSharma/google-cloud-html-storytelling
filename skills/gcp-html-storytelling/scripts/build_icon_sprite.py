#!/usr/bin/env python3
"""Build an inline <symbol> sprite from OFFICIAL Google Cloud, Antigravity, DeepMind & Material Symbols assets.

Why: decks must use official product icons (never redrawn or emoji), stay a single
offline HTML file, and survive many icons on one page. Official Google SVGs reuse
CSS class names (.st0/.cls-1) and internal IDs (bounding_box, art, clipPath, mask,
filter, gradient), so each icon is sanitized, CSS classes are inlined, internal IDs
are prefixed, and <filter>/<mask>/<linearGradient>/<radialGradient>/<clipPath> defs
are hoisted into the parent sprite <defs> so <use href="#..."> renders identically
across Chromium/Edge, WebKit, and PDF export.

Packs (downloaded on first use from official Google pages, then cached):
  gcp-core   Google Cloud 2025 Core Product icons (19 SVGs)   cloud.google.com/icons
  gcp-cat    Google Cloud 2025 Category icons (26 SVGs)       cloud.google.com/icons
  gcp-svc    Google Cloud Legacy Console services (216 SVGs)  cloud.google.com/icons
  agy        Google Antigravity official Press Assets         antigravity.google/press
  deepmind   Google DeepMind official model marks (Gemma)     deepmind.google/models
  ms         Google Material Symbols (Apache 2.0) for actors, concepts & UI chrome

Spec syntax (value side of the map):
  gcp-core:Vertex AI                             name search inside pack (exact name wins)
  gcp-cat:AIMachineLearning                      category name (CamelCase or spaced)
  gcp-svc:virtual_private_cloud/virtual_private_cloud.svg   exact path suffix inside zip
  agy:antigravity-icon__full-color.svg           or friendly aliases: full-color|icon, one-color|mono, white
  deepmind:gemma                                 official DeepMind model mark
  ms:verified_user:outlined                      ms:<snake_name>:<outlined|rounded|sharp>

Commands:
  fetch   [--packs gcp-core,gcp-cat,gcp-svc,agy,deepmind] [--force] [--zip pack=PATH ...]
  search  TERM [TERM...] [--packs ...] [--limit N] [--zip pack=PATH ...]
  build   (--map FILE.json | --icon ID=SPEC ...) [--out sprite.html] [--inject deck.html]
          [--replace] [--prune] [--manifest FILE.json] [--zip pack=PATH ...]
  list    --inject deck.html                     show symbols currently inside a deck
  gallery deck.html --out icons.html             visual contact sheet to eyeball every icon + source

Examples:
  python build_icon_sprite.py search "vertex" "cloud run" "antigravity" "gemma"
  python build_icon_sprite.py build --map ../assets/icon-map.default.json --inject deck.html --prune
  python build_icon_sprite.py build --icon agy-icon=agy:full-color --icon gdm-gemma=deepmind:gemma --inject deck.html
  python build_icon_sprite.py build --map ../assets/icon-map.default.json --zip agy=Google-Antigravity-Press-Kit.zip --inject deck.html --prune
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

UA = "Mozilla/5.0 (gcp-html-storytelling icon builder)"
START = "<!-- ICON-SPRITE:START -->"
END = "<!-- ICON-SPRITE:END -->"
SVG_NS = "http://www.w3.org/2000/svg"
XLINK_NS = "http://www.w3.org/1999/xlink"

GCP_ICONS_PAGE = "https://cloud.google.com/icons"
GCP_TERMS = (
    "Google Cloud permits use of official product and category icons in architectural diagrams, "
    "presentations, training materials, and technical documentation."
)

PACKS = {
    "gcp-core": {
        "page": GCP_ICONS_PAGE,
        "pattern": r"https://[^\s\"'<>)]+?core-products-icons\.zip",
        "fallback": "https://services.google.com/fh/files/misc/core-products-icons.zip",
        "terms": GCP_TERMS,
    },
    "gcp-cat": {
        "page": GCP_ICONS_PAGE,
        "pattern": r"https://[^\s\"'<>)]+?category-icons\.zip",
        "fallback": "https://services.google.com/fh/files/misc/category-icons.zip",
        "terms": GCP_TERMS,
    },
    "gcp-svc": {
        "page": GCP_ICONS_PAGE,
        "pattern": r"https://[^\s\"'<>)]+?google-cloud-legacy-icons\.zip",
        "fallback": "https://services.google.com/fh/files/misc/google-cloud-legacy-icons.zip",
        "terms": GCP_TERMS,
    },
}
ZIP_PACKS = tuple(PACKS)
MS_STYLES = ("outlined", "rounded", "sharp")
MS_RAW = "https://fonts.gstatic.com/s/i/short-term/release/materialsymbols{style}/{name}/default/24px.svg"

AGY_PRESS_PAGE = "https://antigravity.google/press"
AGY_BASE = "https://antigravity.google/assets/image/brand/"
AGY_ASSETS = (
    "antigravity-icon__full-color.svg",
    "antigravity-icon__one-color.svg",
    "antigravity-icon__white.svg",
)
AGY_ALIASES = {
    "full-color": "antigravity-icon__full-color.svg",
    "full_color": "antigravity-icon__full-color.svg",
    "icon": "antigravity-icon__full-color.svg",
    "one-color": "antigravity-icon__one-color.svg",
    "one_color": "antigravity-icon__one-color.svg",
    "mono": "antigravity-icon__one-color.svg",
    "white": "antigravity-icon__white.svg",
}
AGY_MONO_FILES = {"antigravity-icon__one-color.svg"}

DEEPMIND_MODELS_PAGE = "https://deepmind.google/models/"
DEEPMIND_ASSETS = {
    "gemma": "https://storage.googleapis.com/gdm-deepmind-com-prod-public/media/original_images/models__gemma_N8HCiMv.svg",
}

DEFAULT_PACKS = ",".join((*ZIP_PACKS, "agy", "deepmind"))

_PAGE_CACHE: dict[str, str] = {}


# ----------------------------------------------------------------------------- cache / download
def cache_dir() -> Path:
    env = os.environ.get("GCP_HTML_STORYTELLING_CACHE")
    if env:
        base = Path(env)
    elif os.name == "nt" and os.environ.get("LOCALAPPDATA"):
        base = Path(os.environ["LOCALAPPDATA"]) / "gcp-html-storytelling" / "icon-cache"
    else:
        base = Path.home() / ".cache" / "gcp-html-storytelling" / "icon-cache"
    base.mkdir(parents=True, exist_ok=True)
    return base


def http_get(url: str, timeout: int = 60) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:  # noqa: S310 - official Google URLs only
        return r.read()


def discover_zip_url(pack: str) -> str:
    spec = PACKS[pack]
    page = spec["page"]
    if not page:
        return spec["fallback"]
    try:
        if page not in _PAGE_CACHE:
            _PAGE_CACHE[page] = http_get(page, timeout=30).decode("utf-8", "replace")
        hits = re.findall(spec["pattern"], _PAGE_CACHE[page])
        if hits:
            return hits[0]
    except Exception as exc:  # network or parsing problem: fall back to the verified official URL
        print(f"  ! could not read {page} ({exc}); using fallback URL", file=sys.stderr)
    return spec["fallback"]


def pack_zip(pack: str, overrides: dict[str, str], force: bool = False) -> Path:
    if pack in overrides:
        p = Path(overrides[pack]).expanduser()
        if not p.is_file():
            sys.exit(f"--zip {pack}={p} does not exist")
        return p
    target = cache_dir() / f"{pack}.zip"
    meta = cache_dir() / f"{pack}.source.txt"
    if target.is_file() and not force:
        return target
    url = discover_zip_url(pack)
    print(f"  downloading {pack} icons: {url}", file=sys.stderr)
    data = http_get(url, timeout=180)
    target.write_bytes(data)
    meta.write_text(url + "\n" + PACKS[pack]["terms"] + "\n", encoding="utf-8")
    return target


def pack_source(pack: str) -> str:
    meta = cache_dir() / f"{pack}.source.txt"
    return meta.read_text(encoding="utf-8").splitlines()[0] if meta.is_file() else pack


def fetch_cached(url: str, name: str, force: bool = False) -> bytes:
    p = cache_dir() / "raw" / name
    p.parent.mkdir(parents=True, exist_ok=True)
    if p.is_file() and not force:
        return p.read_bytes()
    data = http_get(url, timeout=60)
    p.write_bytes(data)
    return data


# ----------------------------------------------------------------------------- search inside packs
def norm(s: str) -> str:
    s = Path(s).stem
    s = re.sub(r"(?i)[-_ ]512(?:[-_ ]color)?(?:[-_ ]rgb)?$", "", s)
    s = re.sub(r"^\d+[-_ ]*", "", s)
    s = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", s)
    s = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1 \2", s)
    s = s.replace("&", " and ")
    s = re.sub(r"[-_()\[\],.+]+", " ", s)
    return re.sub(r"\s+", " ", s).strip().lower()


def folder_norm(path_in_zip: str) -> str:
    parts = path_in_zip.split("/")
    if len(parts) >= 3 and parts[-2].upper() == "SVG":
        return norm(parts[-3])
    return ""


def short_zip_path(hit: str) -> str:
    parts = hit.split("/")
    if len(parts) >= 3 and parts[-2].upper() == "SVG":
        return "/".join(parts[-3:])
    return "/".join(parts[-2:]) if len(parts) >= 2 else hit


def zip_svgs(zpath: Path) -> list[str]:
    with zipfile.ZipFile(zpath) as z:
        names = [n for n in z.namelist() if n.lower().endswith(".svg") and "__macosx" not in n.lower()]
    seen, out = set(), []
    for n in sorted(names, key=lambda x: (len(x), x)):
        key = Path(n).name.lower()
        if key in seen:
            continue
        seen.add(key)
        out.append(n)
    return out


def resolve_in_pack(names: list[str], term: str) -> tuple[str | None, list[str]]:
    t = term.strip().replace("\\", "/")
    if t.lower().endswith(".svg"):
        hits = [n for n in names if n.lower().endswith(t.lower()) or Path(n).name.lower() == Path(t).name.lower()]
        hits.sort(key=lambda n: (not n.lower().endswith(t.lower()), len(n), n))
        return (hits[0] if hits else None), hits[1:]
    nt = norm(t)
    ct = nt.replace(" ", "")
    exact = [n for n in names if norm(n) == nt or norm(n).replace(" ", "") == ct]
    if exact:
        return exact[0], exact[1:]
    f_exact = [n for n in names if folder_norm(n) and (folder_norm(n) == nt or folder_norm(n).replace(" ", "") == ct)]
    if f_exact:
        return f_exact[0], f_exact[1:]
    words = nt.split()

    def matches(n: str) -> bool:
        nn = norm(n)
        cn = nn.replace(" ", "")
        fn = folder_norm(n)
        cfn = fn.replace(" ", "")
        hay = f"{nn} {fn}".strip()
        chay = f"{cn} {cfn}".strip()
        return all(w in hay or w in chay for w in words)

    cands = [n for n in names if matches(n)]
    cands.sort(key=lambda n: (
        not norm(n).startswith(nt),
        not all(w in norm(n) or w in norm(n).replace(" ", "") for w in words),
        len(norm(n)),
        n,
    ))
    return (cands[0] if cands else None), cands[1:]


# ----------------------------------------------------------------------------- sanitize -> <symbol>
DROP_TAGS = {"script", "foreignObject", "title", "desc", "metadata", "style", "a"}
CARRY_ATTRS = {
    "fill", "stroke", "stroke-width", "stroke-linecap", "stroke-linejoin", "fill-rule",
    "clip-rule", "opacity", "fill-opacity", "stroke-opacity", "color", "style",
}
URL_REF_RE = re.compile(r"""url\(\s*['"]?#([^)'"]+)['"]?\s*\)""")


def local(name: str) -> str:
    return name.split("}", 1)[1] if name.startswith("{") else name


def ns_of(name: str) -> str:
    return name[1:].split("}", 1)[0] if name.startswith("{") else ""


def parse_css_classes(css: str) -> dict[str, str]:
    rules: dict[str, str] = {}
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    for sel, body in re.findall(r"([^{}]+)\{([^{}]*)\}", css):
        decl = re.sub(r"\s+", " ", body).strip().strip(";")
        if not decl:
            continue
        for s in sel.split(","):
            s = s.strip()
            if re.fullmatch(r"\.[\w-]+", s):
                rules[s[1:]] = (rules.get(s[1:], "") + ";" + decl).strip(";")
    return rules


def esc_attr(v: str) -> str:
    return v.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def esc_text(v: str) -> str:
    return v.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def serialize(el: ET.Element) -> str:
    tag = local(el.tag)
    attrs = "".join(f' {k}="{esc_attr(v)}"' for k, v in el.attrib.items())
    inner = esc_text(el.text) if el.text and el.text.strip() else ""
    for ch in el:
        inner += serialize(ch)
        if ch.tail and ch.tail.strip():
            inner += esc_text(ch.tail)
    return f"<{tag}{attrs}>{inner}</{tag}>" if inner else f"<{tag}{attrs}/>"


def to_symbol(
    svg_bytes: bytes,
    sym_id: str,
    source: str,
    recolor: str | None = None,
    currentcolor_wrap: bool = False,
) -> str:
    text = svg_bytes.decode("utf-8-sig", "replace")
    text = re.sub(r"<\?xml[^>]*\?>", "", text)
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    text = re.sub(r"<!DOCTYPE[^>\[]*>", "", text)
    root = ET.fromstring(text)
    if local(root.tag) != "svg":
        raise ValueError("not an <svg> root")

    classes: dict[str, str] = {}
    for st in root.iter():
        if local(st.tag) == "style" and st.text:
            classes.update(parse_css_classes(st.text))

    def clean(el: ET.Element) -> None:
        for ch in list(el):
            tag = local(ch.tag)
            if (tag in DROP_TAGS and tag != "a") or (ns_of(ch.tag) not in ("", SVG_NS)):
                el.remove(ch)
                continue
            if tag == "a":  # unwrap links: keep artwork, drop navigation
                ch.tag = f"{{{SVG_NS}}}g"
            clean(ch)
        new: dict[str, str] = {}
        for k, v in el.attrib.items():
            ln, ns = local(k), ns_of(k)
            if ln.lower().startswith("on") or ln in ("data-name",):
                continue
            if ns == XLINK_NS and ln == "href":
                ln = "href"
            elif ns not in ("",):
                continue
            if ln == "href" and not v.startswith("#"):
                continue
            new[ln] = v
        cls = new.pop("class", None)
        if cls and classes:
            decl = ";".join(classes[c] for c in cls.split() if c in classes)
            if decl:
                new["style"] = (decl + ";" + new.get("style", "")).strip(";")
        el.attrib.clear()
        el.attrib.update(new)

    clean(root)

    # prefix every internal id and rewrite url(#...) / href="#..." so icons never collide
    ids = [el.get("id") for el in root.iter() if el is not root and el.get("id")]
    mapping = {old: f"{sym_id}-{re.sub(r'[^A-Za-z0-9_-]', '_', old)}" for old in ids}
    for el in root.iter():
        if el is root:
            continue
        for k, v in list(el.attrib.items()):
            if k == "id" and v in mapping:
                el.set(k, mapping[v])
            elif k == "href" and v.startswith("#") and v[1:] in mapping:
                el.set(k, "#" + mapping[v[1:]])
            elif "url(" in v:
                el.set(
                    k,
                    URL_REF_RE.sub(lambda m: f"url(#{mapping.get(m.group(1), m.group(1))})", v),
                )

    if recolor:
        for el in root.iter():
            for k in ("fill", "stroke"):
                v = el.get(k)
                if v and v.lower() in (recolor.lower(), "#1f1f1f", "#212121", "#242424", "black", "#000", "#000000"):
                    el.set(k, "currentColor")

    vb = root.get("viewBox")
    if not vb:
        w = re.sub(r"[^\d.]", "", root.get("width", "24")) or "24"
        h = re.sub(r"[^\d.]", "", root.get("height", "24")) or "24"
        vb = f"0 0 {w} {h}"
    carry = {k: v for k, v in root.attrib.items() if k in CARRY_ATTRS}
    if currentcolor_wrap and "fill" not in carry:
        carry["fill"] = "currentColor"
    body = "".join(serialize(ch) for ch in root)
    if carry:
        attrs = "".join(f' {k}="{esc_attr(v)}"' for k, v in carry.items())
        body = f"<g{attrs}>{body}</g>"
    return f'<symbol id="{sym_id}" viewBox="{esc_attr(vb)}" data-src="{esc_attr(source)}">{body}</symbol>'


# ----------------------------------------------------------------------------- spec resolution
def resolve_agy_filename(term: str) -> str:
    raw = term.strip()
    aliased = AGY_ALIASES.get(raw.lower())
    if aliased:
        return aliased
    hit, _ = resolve_in_pack(list(AGY_ASSETS), raw)
    if hit:
        return hit
    if raw.lower().endswith(".svg"):
        fname = Path(raw.replace("\\", "/")).name
        if re.fullmatch(r"[A-Za-z0-9_.-]+\.svg", fname):
            return fname
    raise LookupError(
        f"unknown Antigravity asset '{term}' "
        f"(use full-color|icon, one-color|mono, white, or an official filename from {AGY_PRESS_PAGE})"
    )


def resolve_spec(sym_id: str, spec: str, overrides: dict[str, str], zip_cache: dict) -> str:
    pack, _, rest = spec.partition(":")
    pack = pack.strip().lower()
    if pack in ZIP_PACKS:
        if pack not in zip_cache:
            zp = pack_zip(pack, overrides)
            zip_cache[pack] = (zp, zip_svgs(zp))
        zp, names = zip_cache[pack]
        hit, alts = resolve_in_pack(names, rest)
        if not hit:
            raise LookupError(f"{sym_id}: no '{rest}' in {pack} pack - run: search \"{rest}\" --packs {pack}")
        if alts:
            print(
                f"  ~ {sym_id}: chose {Path(hit).name}; alternatives: "
                + ", ".join(Path(a).name for a in alts[:4]),
                file=sys.stderr,
            )
        with zipfile.ZipFile(zp) as z:
            data = z.read(hit)
        src = f"{pack}:{short_zip_path(hit)}"
        return to_symbol(data, sym_id, src)
    if pack == "agy":
        if "agy" in overrides:
            if "agy" not in zip_cache:
                zp = pack_zip("agy", overrides)
                zip_cache["agy"] = (zp, zip_svgs(zp))
            zp, names = zip_cache["agy"]
            target = AGY_ALIASES.get(rest.strip().lower(), rest.strip())
            hit, alts = resolve_in_pack(names, target)
            if not hit:
                raise LookupError(f"{sym_id}: no '{rest}' in agy zip {zp}")
            if alts:
                print(
                    f"  ~ {sym_id}: chose {Path(hit).name}; alternatives: "
                    + ", ".join(Path(a).name for a in alts[:4]),
                    file=sys.stderr,
                )
            with zipfile.ZipFile(zp) as z:
                data = z.read(hit)
            fname = Path(hit).name
        else:
            fname = resolve_agy_filename(rest)
            url = AGY_BASE + fname
            try:
                data = fetch_cached(url, f"agy_{fname}")
            except Exception as exc:
                raise LookupError(
                    f"{sym_id}: Antigravity asset '{fname}' not found ({exc}). "
                    f"Browse {AGY_PRESS_PAGE} or pass --zip agy=<Google-Antigravity-Press-Kit.zip>"
                ) from exc
        src = f"agy:{fname}"
        if fname.lower() in AGY_MONO_FILES:
            return to_symbol(data, sym_id, src, recolor="#202124", currentcolor_wrap=True)
        return to_symbol(data, sym_id, src)
    if pack == "deepmind":
        name = rest.strip().lower().removesuffix(".svg").replace(" ", "-").replace("_", "-")
        url = DEEPMIND_ASSETS.get(name)
        if not url:
            raise LookupError(
                f"{sym_id}: unknown DeepMind mark '{rest}' "
                f"(available: {', '.join(sorted(DEEPMIND_ASSETS))}; browse {DEEPMIND_MODELS_PAGE})"
            )
        try:
            data = fetch_cached(url, f"deepmind_{name}.svg")
        except Exception as exc:
            raise LookupError(
                f"{sym_id}: DeepMind mark '{name}' download failed ({exc}). Browse {DEEPMIND_MODELS_PAGE}"
            ) from exc
        return to_symbol(data, sym_id, f"deepmind:{name}")
    if pack == "ms":
        parts = rest.split(":")
        name = parts[0].strip().lower().replace(" ", "_").replace("-", "_")
        style = parts[1].strip().lower() if len(parts) > 1 and parts[1].strip() else "outlined"
        if style not in MS_STYLES:
            raise ValueError(f"{sym_id}: unknown Material Symbols style '{style}' (use {', '.join(MS_STYLES)})")
        url = MS_RAW.format(style=style, name=name)
        try:
            data = fetch_cached(url, f"ms_{style}_{name}_24px.svg")
        except Exception as exc:
            raise LookupError(
                f"{sym_id}: Material Symbol '{name}' ({style}) not found ({exc}). "
                "Browse https://fonts.google.com/icons"
            ) from exc
        return to_symbol(data, sym_id, f"ms:{name}:{style}", currentcolor_wrap=True)
    if pack == "file":
        p = Path(rest).expanduser()
        return to_symbol(p.read_bytes(), sym_id, f"file:{p.name}")
    raise ValueError(f"{sym_id}: unknown pack '{pack}' in spec '{spec}'")


# ----------------------------------------------------------------------------- deck injection
SYMBOL_RE = re.compile(r"<symbol\b[^>]*\bid=\"([^\"]+)\"[^>]*>.*?</symbol>", re.S)
HOIST_TAGS = {"filter", "mask", "linearGradient", "radialGradient", "clipPath"}


def write_lf(path: str | Path, text: str) -> None:
    """Write UTF-8 with LF line endings on every OS, so rebuilt decks diff cleanly."""
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def hoist_sprite_defs(symbol_html: str) -> tuple[str, list[str]]:
    """Hoist <filter>/<mask>/<linearGradient>/<radialGradient>/<clipPath> out of a <symbol>.

    Stamps data-for="{sym_id}" on each hoisted element and unwraps empty <defs/> so
    Chromium/Edge/WebKit/PDF resolve url(#...) paint servers and filters reliably across <use>.
    """
    root = ET.fromstring(symbol_html)
    sym_id = root.get("id", "")
    hoisted: list[str] = []

    def walk(el: ET.Element) -> None:
        for ch in list(el):
            tag = local(ch.tag)
            if tag in HOIST_TAGS:
                el.remove(ch)
                if sym_id:
                    ch.set("data-for", sym_id)
                hoisted.append(serialize(ch))
                continue
            walk(ch)
            if tag == "defs" and len(ch) == 0 and not (ch.text and ch.text.strip()):
                el.remove(ch)

    walk(root)
    return serialize(root), hoisted


def load_sprite_symbols(sprite_block: str) -> dict[str, str]:
    """Read retained <symbol> elements and their hoisted data-for defs from an existing sprite."""
    m = re.search(r"<svg\b[^>]*>.*</svg>", sprite_block, re.S)
    if not m:
        return {sm.group(1): sm.group(0) for sm in SYMBOL_RE.finditer(sprite_block)}
    try:
        svg_root = ET.fromstring(m.group(0))
    except ET.ParseError:
        return {sm.group(1): sm.group(0) for sm in SYMBOL_RE.finditer(sprite_block)}

    defs_el = next((ch for ch in svg_root if local(ch.tag) == "defs"), svg_root)
    symbols: dict[str, ET.Element] = {}
    hoisted_by_sym: dict[str, list[ET.Element]] = {}
    for ch in list(defs_el):
        tag = local(ch.tag)
        if tag == "symbol" and ch.get("id"):
            symbols[ch.get("id", "")] = ch
        elif tag in HOIST_TAGS and ch.get("data-for"):
            hoisted_by_sym.setdefault(ch.get("data-for", ""), []).append(ch)

    out: dict[str, str] = {}
    for sym_id, sym_el in symbols.items():
        extra = hoisted_by_sym.get(sym_id)
        if extra:
            wrap = ET.SubElement(sym_el, "defs")
            for d in extra:
                wrap.append(d)
        out[sym_id] = serialize(sym_el)
    return out


def sprite_html(symbols: dict[str, str]) -> str:
    hoisted: list[str] = []
    cleaned: list[str] = []
    for k in sorted(symbols):
        sym_html, sym_defs = hoist_sprite_defs(symbols[k])
        hoisted.extend(sym_defs)
        cleaned.append(sym_html)
    body = "\n".join(hoisted + cleaned)
    notice = ""
    if 'data-src="ms:' in body or "materialsymbols" in body:
        license_path = Path(__file__).resolve().parents[1] / "assets" / "material-symbols-LICENSE.txt"
        license_text = license_path.read_text(encoding="utf-8").strip()
        notice = "<!-- Material Symbols: https://github.com/google/material-design-icons\n" + license_text + "\n-->\n"
    return (
        f"{START}\n{notice}<svg xmlns=\"http://www.w3.org/2000/svg\" class=\"icon-sprite\" aria-hidden=\"true\" "
        f"focusable=\"false\" style=\"position:absolute;width:0;height:0;overflow:hidden\"><defs>\n"
        f"{body}\n</defs></svg>\n{END}"
    )


def split_deck(html: str) -> tuple[str, str, str]:
    a, b = html.find(START), html.find(END)
    if a < 0 or b < 0 or b < a:
        sys.exit(f"Deck has no {START} ... {END} markers. Start from assets/deck-template.html.")
    return html[:a], html[a:b + len(END)], html[b + len(END):]


def referenced_ids(html_outside_sprite: str) -> set[str]:
    refs = set(re.findall(r"href=\"#([^\"]+)\"", html_outside_sprite))
    refs |= set(re.findall(r"url\(#([^)]+)\)", html_outside_sprite))
    return refs


def cmd_build(a: argparse.Namespace) -> int:
    overrides = dict(z.split("=", 1) for z in (a.zip or []))
    spec_map: dict[str, str] = {}
    if a.map:
        spec_map.update(json.loads(Path(a.map).read_text(encoding="utf-8")))
    for item in a.icon or []:
        k, _, v = item.partition("=")
        spec_map[k.strip()] = v.strip().strip('"')
    spec_map = {k: v for k, v in spec_map.items() if not k.startswith("_")}
    if not spec_map:
        sys.exit("Nothing to build: pass --map or --icon")

    deck_html = None
    if a.inject:
        deck_html = Path(a.inject).read_text(encoding="utf-8")
        pre, sprite, post = split_deck(deck_html)
        used = referenced_ids(pre + post)
        if a.prune:
            spec_map = {k: v for k, v in spec_map.items() if k in used}

    built: dict[str, str] = {}
    errors = 0
    zip_cache: dict = {}
    for sym_id, spec in spec_map.items():
        try:
            built[sym_id] = resolve_spec(sym_id, spec, overrides, zip_cache)
            print(f"  + {sym_id:22} <- {spec}", file=sys.stderr)
        except Exception as exc:
            errors += 1
            print(f"  x {sym_id:22} <- {spec}: {exc}", file=sys.stderr)

    if deck_html is not None:
        existing = {} if a.replace else load_sprite_symbols(sprite)
        existing.update(built)
        if a.prune:
            existing = {k: v for k, v in existing.items() if k in used or k == "ph"}
            missing = sorted(i for i in used if i not in existing and not re.search(rf'\bid="{re.escape(i)}"', pre + post))
            if missing:
                print("  ! referenced but not built: " + ", ".join(missing), file=sys.stderr)
        write_lf(a.inject, pre + sprite_html(existing) + post)
        print(f"Injected {len(existing)} symbols into {a.inject}", file=sys.stderr)
    out = a.out or (None if a.inject else "sprite.html")
    if out:
        write_lf(out, sprite_html(built))
        print(f"Wrote {len(built)} symbols to {out}", file=sys.stderr)
    manifest = {k: spec_map[k] for k in built}
    if a.manifest:
        write_lf(a.manifest, json.dumps(manifest, indent=2) + "\n")
    return 1 if errors else 0


def cmd_search(a: argparse.Namespace) -> int:
    overrides = dict(z.split("=", 1) for z in (a.zip or []))
    requested = [p.strip().lower() for p in a.packs.split(",") if p.strip()]
    indexes: dict[str, list[str]] = {}
    for pack in requested:
        if pack in ZIP_PACKS:
            try:
                indexes[pack] = zip_svgs(pack_zip(pack, overrides))
            except Exception as exc:
                print(f"[{pack}] unavailable: {exc}")
        elif pack == "agy":
            if "agy" in overrides:
                try:
                    indexes["agy"] = zip_svgs(pack_zip("agy", overrides))
                except Exception as exc:
                    print(f"[agy] unavailable: {exc}")
            else:
                indexes["agy"] = list(AGY_ASSETS)
        elif pack == "deepmind":
            indexes["deepmind"] = sorted(DEEPMIND_ASSETS)
    for term in a.terms:
        print(f"'{term}'")
        found = False
        tl = term.strip().lower()
        for pack, names in indexes.items():
            if pack == "agy":
                if tl in ("agy", "antigravity"):
                    rows = names
                else:
                    target = AGY_ALIASES.get(tl, term)
                    hit, alts = resolve_in_pack(names, target)
                    rows = ([hit] if hit else []) + alts
                for r in rows[: a.limit]:
                    found = True
                    print(f"    agy:{Path(r).name}")
                if len(rows) > a.limit:
                    print(f"    ... {len(rows) - a.limit} more in agy")
            elif pack == "deepmind":
                rows = names if tl in ("deepmind", "gdm") else [n for n in names if norm(term) in norm(n) or norm(n) in norm(term)]
                for r in rows[: a.limit]:
                    found = True
                    print(f"    deepmind:{r}")
            else:
                hit, alts = resolve_in_pack(names, term)
                rows = ([hit] if hit else []) + alts
                for r in rows[: a.limit]:
                    found = True
                    print(f"    {pack}:{short_zip_path(r)}")
                if len(rows) > a.limit:
                    print(f"    ... {len(rows) - a.limit} more in {pack}")
        if not found:
            print("    (no match - try a shorter term or check legacy service names in gcp-svc)")
    print("Antigravity:      agy:full-color | agy:one-color | agy:white  catalog: https://antigravity.google/press")
    print("DeepMind:         deepmind:gemma                              catalog: https://deepmind.google/models/")
    print("Material Symbols: ms:<snake_name>:<outlined|rounded|sharp>    catalog: https://fonts.google.com/icons")
    return 0


def cmd_fetch(a: argparse.Namespace) -> int:
    overrides = dict(z.split("=", 1) for z in (a.zip or []))
    for pack in (p.strip().lower() for p in a.packs.split(",") if p.strip()):
        if pack == "ms":
            print("ms             (fetched on demand per glyph from fonts.gstatic.com)")
            continue
        if pack == "agy":
            if "agy" in overrides:
                p = pack_zip("agy", overrides, force=a.force)
                print(f"{pack:14} {p}  ({len(zip_svgs(p))} svg)  source: {p}")
            else:
                for fname in AGY_ASSETS:
                    fetch_cached(AGY_BASE + fname, f"agy_{fname}", force=a.force)
                print(f"{pack:14} {cache_dir() / 'raw'}  ({len(AGY_ASSETS)} svg)  source: {AGY_PRESS_PAGE}")
            continue
        if pack == "deepmind":
            for name, url in DEEPMIND_ASSETS.items():
                fetch_cached(url, f"deepmind_{name}.svg", force=a.force)
            print(f"{pack:14} {cache_dir() / 'raw'}  ({len(DEEPMIND_ASSETS)} svg)  source: {DEEPMIND_MODELS_PAGE}")
            continue
        if pack not in ZIP_PACKS:
            sys.exit(f"Unknown pack '{pack}' (available: {', '.join(ZIP_PACKS)}, agy, deepmind, ms)")
        p = pack_zip(pack, overrides, force=a.force)
        print(f"{pack:14} {p}  ({len(zip_svgs(p))} svg)  source: {pack_source(pack)}")
    return 0


def cmd_list(a: argparse.Namespace) -> int:
    html = Path(a.inject).read_text(encoding="utf-8")
    pre, sprite, post = split_deck(html)
    used = referenced_ids(pre + post)
    syms = [m.group(1) for m in SYMBOL_RE.finditer(sprite)]
    for s in sorted(syms):
        print(f"{'used ' if s in used else 'UNUSED'}  {s}")
    missing = sorted(u for u in used if u not in syms and not re.search(rf'\bid="{re.escape(u)}"', pre + post))
    if missing:
        print("MISSING (referenced, no symbol): " + ", ".join(missing))
    return 1 if missing else 0


def cmd_gallery(a: argparse.Namespace) -> int:
    src = Path(a.source).read_text(encoding="utf-8")
    if START in src:
        _, src, _ = split_deck(src)
    syms = [(m.group(1), re.search(r'data-src="([^"]*)"', m.group(0))) for m in SYMBOL_RE.finditer(src)]
    cells = "".join(
        f'<figure><svg aria-hidden="true"><use href="#{i}"/></svg><figcaption><b>{i}</b>'
        f'<span>{esc_text(d.group(1)) if d else ""}</span></figcaption></figure>'
        for i, d in sorted(syms)
    )
    page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Google Cloud Icon Gallery</title><style>
body{{font:13px "Google Sans",Roboto,"Segoe UI",system-ui,sans-serif;margin:24px;color:#202124;background:#f8f9fa}}
h1{{font-weight:600;font-size:18px}} .g{{display:grid;grid-template-columns:repeat(auto-fill,minmax(160px,1fr));gap:10px}}
figure{{margin:0;background:#fff;border:1px solid #dadce0;border-radius:12px;padding:12px;text-align:center;color:#1a73e8}}
svg{{width:44px;height:44px}} figcaption b{{display:block;font-weight:600;color:#202124;margin-top:6px}}
figcaption span{{display:block;color:#5f6368;font-size:10.5px;word-break:break-all}}</style></head><body>
<h1>{len(syms)} icons &middot; official sources in grey</h1>{src}<div class="g">{cells}</div></body></html>"""
    write_lf(a.out, page)
    print(f"Wrote {a.out} ({len(syms)} icons)")
    return 0


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("fetch")
    f.add_argument("--packs", default=DEFAULT_PACKS)
    f.add_argument("--force", action="store_true")
    f.add_argument("--zip", action="append", help="pack=PATH to a locally downloaded official zip (gcp-core, gcp-cat, gcp-svc, agy)")
    s = sub.add_parser("search")
    s.add_argument("terms", nargs="+")
    s.add_argument("--packs", default=DEFAULT_PACKS)
    s.add_argument("--limit", type=int, default=8)
    s.add_argument("--zip", action="append", help="pack=PATH to a locally downloaded official zip (gcp-core, gcp-cat, gcp-svc, agy)")
    b = sub.add_parser("build")
    b.add_argument("--map")
    b.add_argument("--icon", action="append", help="ID=SPEC, repeatable")
    b.add_argument("--out")
    b.add_argument("--inject", help="deck HTML with ICON-SPRITE markers")
    b.add_argument("--replace", action="store_true", help="drop symbols already in the deck first")
    b.add_argument("--prune", action="store_true", help="only keep symbols the deck references")
    b.add_argument("--manifest", help="write id->spec JSON for traceability")
    b.add_argument("--zip", action="append", help="pack=PATH to a locally downloaded official zip (gcp-core, gcp-cat, gcp-svc, agy)")
    l = sub.add_parser("list")
    l.add_argument("--inject", required=True)
    g = sub.add_parser("gallery", help="visual contact sheet of a deck's (or sprite file's) icons")
    g.add_argument("source", help="deck HTML or sprite HTML")
    g.add_argument("--out", default="icon-gallery.html")
    a = ap.parse_args()
    return {"fetch": cmd_fetch, "search": cmd_search, "build": cmd_build, "list": cmd_list,
            "gallery": cmd_gallery}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
