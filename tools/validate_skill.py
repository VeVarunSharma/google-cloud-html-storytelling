#!/usr/bin/env python3
"""Offline CI checks for this repository. Run before every commit; CI runs it on each push.

1. Each skills/<name>/SKILL.md has valid YAML frontmatter (name = folder,
   non-empty description <= 1024 chars) and stays within 500 lines.
2. Every relative Markdown link and #anchor resolves across README.md, CHANGELOG.md,
   docs/**/*.md, and skills/<name>/**/*.md.
3. Every Python script compiles and every JSON file parses cleanly.
4. Dual plugin manifests (root plugin.json for GitHub Copilot CLI and
   .antigravity-plugin/plugin.json for Google Antigravity v1 schema) validate and agree.
5. All worked examples match example_html(name) (sprite stripped), pass check_deck.py,
   include clean prefixed sprites (including agy-icon and gdm-gemma in the Antigravity
   example with zero duplicate IDs and zero unprefixed filter/mask IDs), and embed the
   Material Symbols Apache 2.0 notice when ms-* icons are referenced.

Usage: python tools/validate_skill.py
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOLS = Path(__file__).resolve().parent
SKILLS = ROOT / "skills"
SKIP_DIRS = {".git", "__pycache__", ".venv", "venv", "node_modules"}

ANTIGRAVITY_SCHEMA = "https://antigravity.google/schemas/v1/plugin.json"
ANTIGRAVITY_ALLOWED_KEYS = {
    "$schema",
    "name",
    "displayName",
    "description",
    "version",
    "disabled",
    "logo",
    "suggestedPrompts",
    "skills",
    "author",
    "homepage",
    "repository",
    "license",
    "keywords",
    "extensions",
}
FORBIDDEN_NAME_PREFIXES = ("antigravity", "gemini", "claude", "cursor")
FORBIDDEN_DISPLAY_SUFFIXES = ("plugin", "mcp")
KEBAB_NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")

problems: list[str] = []


def err(msg: str) -> None:
    problems.append(msg)
    print(f"ERROR {msg}")


def ok(msg: str) -> None:
    print(f"ok    {msg}")


def read(p: Path) -> str:
    return p.read_text(encoding="utf-8").replace("\r\n", "\n")


def strip_code(md: str) -> str:
    return re.sub(r"```.*?```", "", md, flags=re.S)


def slug(heading: str) -> str:
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", heading.strip())
    s = re.sub(r"`([^`]*)`", r"\1", s.lower())
    s = re.sub(r"[^\w\- ]", "", s)
    return s.replace(" ", "-")


def anchors(md: str) -> set[str]:
    counts: Counter[str] = Counter()
    out: set[str] = set()
    for heading in re.findall(r"^#{1,6}\s+(.+)$", strip_code(md), re.M):
        base = slug(heading)
        if not base:
            continue
        idx = counts[base]
        counts[base] += 1
        out.add(base if idx == 0 else f"{base}-{idx}")
    return out


def check_links(md_path: Path) -> int:
    text = strip_code(read(md_path))
    count = 0
    for link in re.findall(r"\]\(([^)\s]+)\)", text):
        if re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:", link) or link.startswith("<"):
            continue  # external URL (https:, file:, mailto:) or placeholder
        count += 1
        path, _, frag = link.partition("#")
        target = md_path if not path else (md_path.parent / path).resolve()
        rel = md_path.relative_to(ROOT).as_posix()
        if not target.exists():
            err(f"{rel}: broken link ({link})")
        elif frag and target.suffix == ".md" and frag not in anchors(read(target)):
            err(f"{rel}: missing anchor ({link})")
    return count


def frontmatter(skill_md: Path) -> dict[str, str]:
    m = re.match(r"^---\n(.*?)\n---\n", read(skill_md), re.S)
    if not m:
        return {}
    lines, data, i = m.group(1).split("\n"), {}, 0
    while i < len(lines):
        km = re.match(r"^([A-Za-z_-]+):\s*(.*)$", lines[i])
        if km:
            key, val = km.group(1), km.group(2).strip()
            if val in (">", ">-", "|", "|-"):
                block = []
                while i + 1 < len(lines) and (lines[i + 1].startswith((" ", "\t")) or not lines[i + 1].strip()):
                    i += 1
                    block.append(lines[i].strip())
                val = " ".join(b for b in block if b)
            data[key] = val.strip("'\"")
        i += 1
    return data


def check_skill(skill_dir: Path) -> None:
    skill_md = skill_dir / "SKILL.md"
    name = skill_dir.name
    if not skill_md.exists():
        err(f"skills/{name}: SKILL.md missing")
        return
    fm = frontmatter(skill_md)
    if not fm:
        err(f"skills/{name}: missing or invalid YAML frontmatter")
        return
    if fm.get("name") != name:
        err(f"skills/{name}: frontmatter name '{fm.get('name')}' must equal the folder name")
    desc = fm.get("description", "")
    if not desc:
        err(f"skills/{name}: description missing")
    elif len(desc) > 1024:
        err(f"skills/{name}: description is {len(desc)} characters (max 1024)")
    lines = read(skill_md).count("\n") + 1
    if lines > 500:
        err(f"skills/{name}: SKILL.md has {lines} lines (max 500)")
    ok(f"skills/{name}: frontmatter ({len(desc)}-char description), {lines} lines")


def check_python_and_json() -> None:
    py_count = json_count = 0
    for py in sorted(ROOT.rglob("*.py")):
        if any(part in SKIP_DIRS for part in py.parts):
            continue
        py_count += 1
        try:
            compile(read(py), str(py), "exec")
        except SyntaxError as exc:
            err(f"{py.relative_to(ROOT).as_posix()}: does not compile (line {exc.lineno}: {exc.msg})")
    for js in sorted(ROOT.rglob("*.json")):
        if any(part in SKIP_DIRS for part in js.parts):
            continue
        json_count += 1
        try:
            json.loads(read(js))
        except json.JSONDecodeError as exc:
            err(f"{js.relative_to(ROOT).as_posix()}: invalid JSON ({exc})")
    ok(f"{py_count} Python scripts compile and {json_count} JSON files parse")


def _as_str_list(val) -> list[str]:
    if isinstance(val, list):
        return [s for s in val if isinstance(s, str)]
    if isinstance(val, str):
        return [val]
    return []


def check_manifests() -> None:
    copilot_path = ROOT / "plugin.json"
    antigravity_path = ROOT / ".antigravity-plugin" / "plugin.json"
    copilot: dict | None = None
    antigravity: dict | None = None

    # 1. Root plugin.json (Copilot CLI)
    if not copilot_path.exists():
        err("plugin.json missing")
    else:
        try:
            copilot = json.loads(read(copilot_path))
        except json.JSONDecodeError as exc:
            err(f"plugin.json: invalid JSON ({exc})")
        else:
            for field in ("name", "version"):
                if not isinstance(copilot.get(field), str) or not copilot[field].strip():
                    err(f"plugin.json: required '{field}' missing or empty")
            skills = _as_str_list(copilot.get("skills"))
            if not skills:
                err("plugin.json: required 'skills' path(s) missing")
            for s in skills:
                if not (ROOT / s).exists():
                    err(f"plugin.json: skills path '{s}' does not exist")

    # 2. .antigravity-plugin/plugin.json (Antigravity v1 schema)
    if not antigravity_path.exists():
        err(".antigravity-plugin/plugin.json missing")
    else:
        try:
            antigravity = json.loads(read(antigravity_path))
        except json.JSONDecodeError as exc:
            err(f".antigravity-plugin/plugin.json: invalid JSON ({exc})")
        else:
            extra = sorted(set(antigravity.keys()) - ANTIGRAVITY_ALLOWED_KEYS)
            if extra:
                err(f".antigravity-plugin/plugin.json: disallowed v1 schema key(s): {', '.join(extra)}")

            if antigravity.get("$schema") != ANTIGRAVITY_SCHEMA:
                err(
                    f".antigravity-plugin/plugin.json: $schema must be '{ANTIGRAVITY_SCHEMA}' "
                    f"(got {antigravity.get('$schema')!r})"
                )

            ag_name = antigravity.get("name")
            if not isinstance(ag_name, str) or not KEBAB_NAME_RE.fullmatch(ag_name):
                err(f".antigravity-plugin/plugin.json: name {ag_name!r} must match ^[a-z0-9]+(-[a-z0-9]+)*$")
            elif ag_name.startswith(FORBIDDEN_NAME_PREFIXES):
                err(f".antigravity-plugin/plugin.json: name {ag_name!r} must not start with {FORBIDDEN_NAME_PREFIXES}")

            display_name = antigravity.get("displayName")
            if not isinstance(display_name, str) or not display_name.strip():
                err(".antigravity-plugin/plugin.json: displayName missing or empty")
            else:
                dl = display_name.strip().lower()
                if dl.startswith(FORBIDDEN_NAME_PREFIXES):
                    err(
                        f".antigravity-plugin/plugin.json: displayName {display_name!r} "
                        f"must not start with Antigravity/Gemini/Claude/Cursor"
                    )
                if dl.endswith(FORBIDDEN_DISPLAY_SUFFIXES):
                    err(
                        f".antigravity-plugin/plugin.json: displayName {display_name!r} "
                        "must not end with 'Plugin' or 'MCP'"
                    )

            for field in ("version", "description"):
                if not isinstance(antigravity.get(field), str) or not antigravity[field].strip():
                    err(f".antigravity-plugin/plugin.json: required '{field}' missing or empty")

            author = antigravity.get("author")
            valid_author = (isinstance(author, str) and bool(author.strip())) or (
                isinstance(author, dict) and isinstance(author.get("name"), str) and bool(author["name"].strip())
            )
            if not valid_author:
                err(".antigravity-plugin/plugin.json: required 'author' missing or invalid")

            logo = antigravity.get("logo")
            if not isinstance(logo, str) or not logo.strip():
                err(".antigravity-plugin/plugin.json: required 'logo' missing or empty")
            elif not (ROOT / logo).is_file():
                err(f".antigravity-plugin/plugin.json: logo file '{logo}' does not exist")

            prompts = antigravity.get("suggestedPrompts")
            if (
                not isinstance(prompts, list)
                or not (1 <= len(prompts) <= 3)
                or any(not isinstance(item, str) or not item.strip() for item in prompts)
            ):
                err(".antigravity-plugin/plugin.json: suggestedPrompts must be a list of 1..3 non-empty strings")

            if "skills" in antigravity:
                for s in _as_str_list(antigravity.get("skills")):
                    if not (ROOT / s).exists():
                        err(f".antigravity-plugin/plugin.json: skills path '{s}' does not exist")

    # 3. Cross-manifest and skill directory agreement
    if copilot and antigravity:
        pair_copilot = (copilot.get("name"), copilot.get("version"))
        pair_ag = (antigravity.get("name"), antigravity.get("version"))
        if pair_copilot != pair_ag:
            err(f"plugin manifests disagree on name/version: plugin.json={pair_copilot} vs .antigravity-plugin={pair_ag}")
        else:
            name = pair_copilot[0]
            if name != "gcp-html-storytelling" or not (SKILLS / str(name)).is_dir():
                err(f"plugin manifest name {name!r} must match skills/gcp-html-storytelling")
            else:
                ok(f"dual plugin manifests valid and agree: {pair_copilot}")


def sprite_removed(html: str) -> str:
    return re.sub(r"<!-- ICON-SPRITE:START -->.*?<!-- ICON-SPRITE:END -->", "", html, flags=re.S)


URL_REF_RE = re.compile(r"""url\(\s*['"]?#([^)'"]+)['"]?\s*\)""")
SYMBOL_RE = re.compile(r'<symbol\b[^>]*\bid="([^"]+)"[^>]*>.*?</symbol>', re.S)


def extract_sprite(html: str) -> tuple[str, str]:
    start, end = "<!-- ICON-SPRITE:START -->", "<!-- ICON-SPRITE:END -->"
    a, b = html.find(start), html.find(end)
    if a < 0 or b < 0 or b < a:
        return html, ""
    return html[:a] + html[b + len(end):], html[a:b + len(end)]


def _check_sprite_hygiene(name: str, sprite: str) -> None:
    symbols = {m.group(1): m.group(0) for m in SYMBOL_RE.finditer(sprite)}
    sprite_ids = re.findall(r'\bid="([^"]+)"', sprite)
    sprite_id_set = set(sprite_ids)
    dup_ids = sorted(i for i, c in Counter(sprite_ids).items() if c > 1)
    if dup_ids:
        err(f"examples/{name}: duplicate id(s) in embedded sprite: {', '.join(dup_ids[:10])}")

    unprefixed_defs: list[str] = []
    for tag, attrs in re.findall(r"<(filter|mask)\b([^>]*)>", sprite):
        id_match = re.search(r'\bid="([^"]+)"', attrs)
        if not id_match:
            unprefixed_defs.append(f"<{tag}>(missing id)")
            continue
        def_id = id_match.group(1)
        if not any(def_id.startswith((f"{sym}-", f"{sym}_")) for sym in symbols):
            unprefixed_defs.append(f'<{tag} id="{def_id}">')
    if unprefixed_defs:
        err(f"examples/{name}: unprefixed filter/mask id(s) in sprite: {', '.join(unprefixed_defs[:10])}")

    if name == "antigravity-agent-platform-story.html":
        missing_syms: list[str] = []
        sym_issues = False
        for req_sym in ("agy-icon", "gdm-gemma"):
            if req_sym not in symbols:
                missing_syms.append(req_sym)
                continue
            sym_markup = symbols[req_sym]
            if "viewBox=" not in sym_markup:
                err(f"examples/{name}: sprite symbol '{req_sym}' missing viewBox")
                sym_issues = True
            internal_refs = set(URL_REF_RE.findall(sym_markup)) | set(re.findall(r'href="#([^"]+)"', sym_markup))
            for ref_id in sorted(internal_refs):
                if not ref_id.startswith((f"{req_sym}-", f"{req_sym}_")):
                    err(f"examples/{name}: symbol '{req_sym}' references unprefixed id '#{ref_id}'")
                    sym_issues = True
                if ref_id not in sprite_id_set:
                    err(f"examples/{name}: symbol '{req_sym}' references missing sprite id '#{ref_id}'")
                    sym_issues = True
        if missing_syms:
            err(f"examples/{name}: embedded sprite missing required symbol(s): {', '.join(missing_syms)}")
        elif not dup_ids and not unprefixed_defs and not sym_issues:
            ok(
                f"examples/{name}: agy-icon & gdm-gemma embedded cleanly "
                "(0 duplicate sprite IDs, 0 unprefixed filter/mask IDs)"
            )


def check_examples() -> None:
    if str(TOOLS) not in sys.path:
        sys.path.insert(0, str(TOOLS))
    from build_example import EXAMPLES, example_html

    checker = SKILLS / "gcp-html-storytelling" / "scripts" / "check_deck.py"
    for name in EXAMPLES:
        example = ROOT / "examples" / name
        if not example.exists():
            err(f"examples/{name} missing: run python tools/build_example.py")
            continue
        actual = read(example)
        expected = example_html(name)
        if sprite_removed(actual) != sprite_removed(expected):
            err(f"examples/{name} is out of date: run python tools/build_example.py")
        res = subprocess.run(
            [sys.executable, str(checker), str(example)],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        if res.returncode != 0:
            err(f"examples/{name} fails check_deck.py:\n" + res.stdout[-3000:] + res.stderr[-1000:])
        else:
            ok(f"examples/{name} passes check_deck.py")

        outside, sprite = extract_sprite(actual)
        _check_sprite_hygiene(name, sprite)

        refs = set(re.findall(r'href="#([^"]+)"', outside)) | set(re.findall(r"url\(#([^)]+)\)", outside))
        ms_refs = sorted(r for r in refs if r.startswith("ms-"))
        if ms_refs:
            has_apache = "apache" in sprite.lower() and "2.0" in sprite
            if not has_apache:
                err(
                    f"examples/{name}: references {len(ms_refs)} Material Symbols ({', '.join(ms_refs[:5])}) "
                    "but embedded sprite is missing the Apache 2.0 notice"
                )
            else:
                ok(f"examples/{name}: Material Symbols Apache 2.0 notice embedded ({len(ms_refs)} ms-* icons)")


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(errors="replace")
        except (AttributeError, ValueError):
            pass
    argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter).parse_args()

    skill_dirs = sorted(d for d in SKILLS.iterdir() if d.is_dir()) if SKILLS.is_dir() else []
    if not skill_dirs:
        err("no skills found under skills/")
    for d in skill_dirs:
        check_skill(d)

    md_files: list[Path] = []
    for top in (ROOT / "README.md", ROOT / "CHANGELOG.md"):
        if top.exists():
            md_files.append(top)
    if (ROOT / "docs").is_dir():
        md_files.extend(sorted((ROOT / "docs").rglob("*.md")))
    for d in skill_dirs:
        md_files.extend(sorted(d.rglob("*.md")))
    seen_md: list[Path] = list(dict.fromkeys(md_files))
    links = sum(check_links(p) for p in seen_md)
    ok(f"{links} relative links checked in {len(seen_md)} Markdown files")

    check_python_and_json()
    check_manifests()
    check_examples()
    print(f"\n{'FAILED' if problems else 'PASSED'}: {len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
