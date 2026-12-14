#!/usr/bin/env python3
"""Generic builder: <project>/template.html + <project>/assets/* -> single-file offline HTML,
optional 2x PNG export per state (Playwright) and reference-vs-render diff images (Pillow).

    python3 build_mock.py PROJECT_DIR            # HTML only
    python3 build_mock.py PROJECT_DIR --png      # + PNG per state
    python3 build_mock.py PROJECT_DIR --diff     # + _diff/<state>_side_by_side.png / _blend.png

PROJECT_DIR must contain:
  template.html   with the literal placeholder __ASSETS_JSON__ (a JS object {assetName: dataURI})
  assets/         images; file stem = key in ASSETS
  project.json    {"html_out", "shell_selector", "ready_selector",
                   "states": {name: {"png": ..., "reference": ...}}}
The page must honour ?capture=<state> (hide chrome, show only the device shell).
"""
import argparse
import base64
import json
import mimetypes
import sys
from pathlib import Path


def data_uri(path: Path) -> str:
    mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
    return f"data:{mime};base64,{base64.b64encode(path.read_bytes()).decode()}"


def build_html(root: Path, cfg: dict) -> Path:
    assets = {p.stem: data_uri(p) for p in sorted((root / "assets").iterdir()) if p.is_file()}
    html = (root / "template.html").read_text(encoding="utf-8")
    if "__ASSETS_JSON__" not in html:
        sys.exit("template.html has no __ASSETS_JSON__ placeholder")
    html = html.replace("__ASSETS_JSON__", json.dumps(assets, ensure_ascii=False, separators=(",", ":")))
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


def export_png(root: Path, cfg: dict, html: Path) -> None:
    from playwright.sync_api import sync_playwright

    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page(viewport={"width": 1100, "height": 800}, device_scale_factor=2)
        for state, st in cfg["states"].items():
            page.goto(f"{html.as_uri()}?capture={state}")
            page.wait_for_selector(cfg["ready_selector"])
            page.wait_for_timeout(300)
            out = root / st["png"]
            out.parent.mkdir(parents=True, exist_ok=True)
            page.locator(cfg["shell_selector"]).screenshot(path=str(out), omit_background=True)
            print(f"PNG   {out.relative_to(root)}")
        browser.close()


def make_diffs(root: Path, cfg: dict) -> None:
    from PIL import Image

    d = root / "_diff"
    d.mkdir(exist_ok=True)
    for state, st in cfg["states"].items():
        ref = Image.open(root / st["reference"]).convert("RGB")
        out = Image.open(root / st["png"]).convert("RGB").resize(ref.size, Image.LANCZOS)
        side = Image.new("RGB", (ref.width * 2 + 12, ref.height), "white")
        side.paste(ref, (0, 0))
        side.paste(out, (ref.width + 12, 0))
        side.save(d / f"{state}_side_by_side.png")
        Image.blend(ref, out, 0.5).save(d / f"{state}_blend.png")
        print(f"DIFF  _diff/{state}_side_by_side.png , {state}_blend.png")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("project", type=Path)
    ap.add_argument("--png", action="store_true")
    ap.add_argument("--diff", action="store_true")
    a = ap.parse_args()
    root = a.project.resolve()
    cfg = json.loads((root / "project.json").read_text(encoding="utf-8"))
    html = build_html(root, cfg)
    if a.png or a.diff:
        export_png(root, cfg, html)
    if a.diff:
        make_diffs(root, cfg)
