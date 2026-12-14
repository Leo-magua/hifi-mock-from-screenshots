#!/usr/bin/env python3
"""Record a frame-exact demo video of a mock.

    python3 record_video.py PROJECT_DIR --state frozen --out dist/demo-frozen.mp4
    python3 record_video.py PROJECT_DIR --state normal --fps 60 --scale 2 --hold-end 1.5
    python3 record_video.py PROJECT_DIR --state frozen --scale 1 --fps 15      # fast preview

How it works: the page exposes a pure time function (the "contract"):

    window.__demo = {
      durations: { <state>: seconds },
      seek(t)  -> string   // put the page in the exact state for second t, return a
                           // signature of the visible state (equal signature == identical frame)
    }

The page is opened as  <html_out>?capture=<state>&demo=1.  For every frame we call seek(t), screenshot
the device shell, and pipe the PNG into ffmpeg (H.264, yuv420p, faststart). Nothing depends on wall-clock
time, so the video has no dropped frames or timing jitter regardless of machine speed.
Frames with an unchanged signature reuse the previous screenshot (static holds are nearly free).

Needs: playwright + chromium, ffmpeg on PATH.
"""
import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("project", type=Path)
    ap.add_argument("--state", required=True, help="state name in project.json (e.g. frozen / normal)")
    ap.add_argument("--out", type=Path, help="default: dist/demo-<state>.mp4 inside the project")
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--scale", type=float, default=2, help="device scale factor (2 = Retina-quality frames)")
    ap.add_argument("--crf", type=int, default=16, help="x264 quality, lower = better (16 is visually lossless)")
    ap.add_argument("--hold-end", type=float, default=1.0, help="seconds to hold the last frame")
    ap.add_argument("--duration", type=float, help="override the page-reported duration")
    a = ap.parse_args()

    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg not found (apt-get install ffmpeg / brew install ffmpeg)")
    from playwright.sync_api import sync_playwright

    root = a.project.resolve()
    cfg = json.loads((root / "project.json").read_text(encoding="utf-8"))
    html = root / cfg["html_out"]
    out = (a.out or root / "dist" / f"demo-{a.state}.mp4").resolve()
    out.parent.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page(viewport={"width": 1100, "height": 800}, device_scale_factor=a.scale)
        page.goto(f"{html.as_uri()}?capture={a.state}&demo=1")
        page.wait_for_selector(cfg["ready_selector"])
        if not page.evaluate("typeof window.__demo === 'object'"):
            sys.exit("page does not expose window.__demo (see the contract in this file's docstring)")
        dur = a.duration or page.evaluate(f"window.__demo.durations[{json.dumps(a.state)}]")
        if not dur:
            sys.exit(f"no duration for state {a.state!r}")
        total = dur + a.hold_end
        n = int(round(total * a.fps))
        shell = page.locator(cfg["shell_selector"])

        ff = subprocess.Popen(
            ["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(a.fps), "-i", "-",
             "-vf", "pad=ceil(iw/2)*2:ceil(ih/2)*2:color=white",
             "-c:v", "libx264", "-preset", "slow", "-crf", str(a.crf), "-pix_fmt", "yuv420p",
             "-movflags", "+faststart", str(out)],
            stdin=subprocess.PIPE)
        last_sig, last_png, shots = None, None, 0
        for i in range(n):
            t = min(dur, i / a.fps)
            sig = page.evaluate("t => window.__demo.seek(t)", t)
            if sig != last_sig or last_png is None:
                last_png = shell.screenshot(omit_background=False)
                last_sig = sig
                shots += 1
            ff.stdin.write(last_png)
            if i % a.fps == 0:
                print(f"  {i / a.fps:5.1f}s / {total:.1f}s  (screenshots so far: {shots})", flush=True)
        ff.stdin.close()
        ff.wait()
        browser.close()
    print(f"VIDEO {out}  {n} frames @ {a.fps}fps = {total:.1f}s  ({shots} unique screenshots)")


if __name__ == "__main__":
    main()
