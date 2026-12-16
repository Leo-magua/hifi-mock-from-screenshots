#!/usr/bin/env python3
"""Generic builder: <project>/template.html + <project>/assets/* -> single-file offline HTML,
optional 2x PNG export per state (Playwright) and reference-vs-render diff images (Pillow).

    python3 build_mock.py PROJECT_DIR            # HTML only
    python3 build_mock.py PROJECT_DIR --png      # + PNG per state
    python3 build_mock.py PROJECT_DIR --diff     # + _diff/index.html, report.json and comparison PNGs
    python3 build_mock.py PROJECT_DIR --strict   # as --diff, exit 1 on review warnings

PROJECT_DIR must contain:
  template.html   with the literal placeholder __ASSETS_JSON__ (a JS object {assetName: dataURI})
  assets/         images; file stem = key in ASSETS
  project.json    {"html_out", "shell_selector", "ready_selector",
                   "states": {name: {"png": ..., "reference": ...}}}
The page must honour ?capture=<state> (hide chrome, show only the device shell).
"""
import argparse
import base64
from html import escape
import json
import mimetypes
import re
import sys
from pathlib import Path
from urllib.parse import urlencode

from design_resources import KIT, selected_assets


def data_uri(path: Path) -> str:
    mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
    return f"data:{mime};base64,{base64.b64encode(path.read_bytes()).decode()}"


def render_reply(markdown: str) -> str:
    """Render plain paragraphs, bold labels and two quoted excerpts. Escape raw HTML."""
    fragments = []
    quotes = 0
    for block in re.split(r"\n[ \t]*\n+", markdown.strip()):
        lines = block.splitlines()
        if lines[0].startswith(">"):
            if not all(line.startswith(">") for line in lines):
                raise ValueError("Prefix each quoted line with >")
            text = [escape(line[1:].strip()) for line in lines if line[1:].strip()]
            if not text:
                raise ValueError("Empty quotation in reply")
            quotes += 1
            fragments.append("<blockquote>" + "<br>".join(text) + "</blockquote>")
        elif re.fullmatch(r"\*\*[^*\n]+\*\*", block):
            fragments.append("<strong>" + escape(block[2:-2]) + "</strong>")
        else:
            fragments.append("<p>" + escape(block) + "</p>")
    if quotes != 2:
        raise ValueError("Expected two Markdown quote blocks for before and after")
    return "".join(fragments)


def protect_references(root: Path, cfg: dict):
    states = cfg.get("states", {}).values()
    references = {(root / s["reference"]).resolve() for s in states if s.get("reference")}
    outputs = [cfg["html_out"]] + [s["png"] for s in states if s.get("png")]
    for dest in outputs:
        if (root / dest).resolve() in references:
            raise ValueError(f"Output would overwrite a reference image: {dest}")


def build_html(root: Path, cfg: dict) -> Path:
    protect_references(root, cfg)
    assets = {key: data_uri(path) for key, path in selected_assets(root, cfg).items()}
    html = (root / "template.html").read_text(encoding="utf-8")
    if "__ASSETS_JSON__" not in html:
        sys.exit("template.html has no __ASSETS_JSON__ placeholder")
    if "__TOKENS_JSON__" in html:
        tokens = json.loads((root / KIT / "tokens.json").read_text(encoding="utf-8"))
        html = html.replace("__TOKENS_JSON__", json.dumps(tokens, ensure_ascii=False).replace("<", r"\u003c"))
    html = html.replace("__ASSETS_JSON__", json.dumps(assets, ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c"))
    if "__REPLIES_JSON__" in html or "replies" in cfg:
        if "__REPLIES_JSON__" not in html or not cfg.get("replies"):
            raise ValueError("Configure project.json replies and template __REPLIES_JSON__ together")
        replies = {key: render_reply((root / file).read_text(encoding="utf-8"))
                   for key, file in cfg["replies"].items()}
        data = json.dumps(replies, ensure_ascii=False, separators=(",", ":"))
        html = html.replace("__REPLIES_JSON__", data.replace("<", r"\u003c"))
    left = [t for t in ("__EXTRA_HEAD__",) if t in html]
    if left:
        sys.exit(f"unreplaced placeholder(s) in output: {left}")
    if "https://" in html.replace("http://www.w3.org", "") and "src=\"http" in html:
        print("WARN  template loads a remote script/resource; mock will not be fully offline")
    out = root / cfg["html_out"]
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    print(f"HTML  {out.relative_to(root)}  {len(html):,} bytes")
    return out


def export_png(root: Path, cfg: dict, html: Path) -> dict:
    from playwright.sync_api import sync_playwright

    viewport = cfg.get("viewport", {"width": 1100, "height": 800})
    results = {}
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page(viewport=viewport, device_scale_factor=2, offline=True)
        for state, st in cfg["states"].items():
            page.goto(html.as_uri() + "?" + urlencode({"capture": state}))
            page.wait_for_selector(cfg["ready_selector"])
            page.wait_for_timeout(300)
            page.evaluate("async () => { await document.fonts.ready; }")
            shell = page.locator(cfg["shell_selector"])
            if st.get("checks"):
                from visual_review import check_elements
                results[state] = check_elements(shell, st["checks"])
            out = root / st["png"]
            out.parent.mkdir(parents=True, exist_ok=True)
            shell.screenshot(path=str(out), omit_background=True)
            print(f"PNG   {out.relative_to(root)}")
        version = browser.version
        browser.close()
    return {"chromium": version, "viewport": viewport, "scale": 2, "checks": results}


def make_diffs(root: Path, cfg: dict, capture=None):
    from visual_review import review
    return review(root, cfg, capture)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("project", type=Path)
    ap.add_argument("--png", action="store_true")
    ap.add_argument("--diff", action="store_true")
    ap.add_argument("--strict", action="store_true", help="Run --diff and exit 1 on audit failures")
    a = ap.parse_args()
    root = a.project.resolve()
    cfg = json.loads((root / "project.json").read_text(encoding="utf-8"))
    html = build_html(root, cfg)
    if a.png or a.diff or a.strict:
        capture = export_png(root, cfg, html)
    if a.diff or a.strict:
        report = make_diffs(root, cfg, capture)
        if a.strict and any(row["issues"] for row in report["states"]):
            sys.exit(1)
