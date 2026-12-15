#!/usr/bin/env python3
"""Record a local mock with window.__demo = {durations, seek(t), tracks?}.

    python3 record_video.py PROJECT --state frozen
    python3 record_video.py PROJECT --state normal --scene aurora_en --out preview.mp4
    python3 record_video.py PROJECT --state review --speech-dir PROJECT/voice

Only --speech-dir enables audio. Each track names a local spoken cue by its key.
See references/scene-video.md for the page contract and batch recording.
"""
import argparse
import json
import math
import re
import subprocess
import tempfile
from pathlib import Path
from urllib.parse import urlencode


def safe_name(name):
    if not isinstance(name, str) or not re.fullmatch(r"[\w-]+", name):
        raise ValueError(f"Use a nonempty name with letters, digits, _ or -: {name!r}")
    return name


def speech_args(tracks, folders, total):
    """Build delayed speech inputs. Never infer an audio source from page URLs."""
    if not folders or not tracks:
        return [], ["-an"]
    inputs, filters = [], []
    for i, track in enumerate(tracks, 1):
        key = safe_name(track["key"])
        start = float(track["start"])
        stop = float(track.get("end", total))
        if not 0 <= start < stop <= total + 1e-6:
            raise ValueError(f"{key}: invalid speech window {start}..{stop} in {total}s")
        paths = [folder / (key + ext) for folder in folders for ext in (".mp3", ".wav", ".m4a")]
        audio = next((p for p in paths if p.is_file() and not p.is_symlink()), None)
        if audio is None:
            raise FileNotFoundError(f"No local speech clip for {key} in {folders}")
        length = float(subprocess.check_output([
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "default=nw=1:nk=1", audio], text=True))
        if length > stop - start + .05:
            raise ValueError(f"{key}: {length:.3f}s of speech exceeds its window; retime the demo")
        inputs.extend(["-i", audio])
        filters.append(f"[{i}:a]aresample=48000,adelay={round(start*1000)}:all=1[a{i}]")
    labels = "".join(f"[a{i}]" for i in range(1, len(tracks)+1))
    filters.append(f"{labels}amix=inputs={len(tracks)}:normalize=0,apad,atrim=duration={total}[speech]")
    return inputs, ["-filter_complex", ";".join(filters), "-map", "0:v", "-map", "[speech]",
                    "-c:a", "aac", "-b:a", "128k"]


def record(page, html, cfg, clip, out, *, fps=30, crf=16, speech_dirs=()):
    """Render one scene. The caller provides a fresh offline Playwright page."""
    state = clip["state"]
    params = {"capture": state, "demo": 1}
    if clip.get("scene"):
        params["scene"] = clip["scene"]
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("request", lambda r: errors.append("remote resource in offline mock")
            if r.url.startswith(("http://", "https://")) else None)
    page.goto(html.resolve().as_uri() + "?" + urlencode(params))
    page.wait_for_selector(cfg["ready_selector"], timeout=10000)
    page.evaluate("document.fonts.ready")
    if cfg.get("matte"):
        page.evaluate("color=>document.documentElement.style.backgroundColor=color", cfg["matte"])
    reported = page.evaluate("k=>window.__demo?.durations?.[k]", state)
    if not reported:
        raise ValueError(f"Missing window.__demo.durations[{state!r}]")
    dur = float(clip.get("duration", reported))
    hold = float(clip.get("hold_end", 0))
    if not 0 < dur <= float(reported) or not math.isfinite(dur+hold) or hold < 0 or fps < 1:
        raise ValueError("Check duration, hold_end and fps")
    n = round((dur+hold)*fps)
    if n < 1:
        raise ValueError("Timeline shorter than one frame")
    tracks = page.evaluate("window.__demo.tracks || []") if speech_dirs else []
    inputs, audio = speech_args(tracks, speech_dirs, n/fps)
    shell = page.locator(cfg["shell_selector"])
    last_sig, last_png, shots = None, None, 0

    def seek(t):
        sig = page.evaluate("t=>window.__demo.seek(t)", t)
        if errors:
            raise RuntimeError(errors[0])
        return sig

    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        stage = Path(tmp) / "film.mp4"
        for name, seconds in clip.get("keyframes", {}).items():
            if not 0 <= seconds <= dur:
                raise ValueError(f"Keyframe {name} outside 0..{dur}")
            seek(seconds)
            shell.screenshot(path=Path(tmp) / f"{out.stem}-{safe_name(name)}.png")
        cmd = ["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-f", "image2pipe",
               "-framerate", str(fps), "-i", "-", *inputs, *audio,
               "-vf", "pad=ceil(iw/2)*2:ceil(ih/2)*2:color=white",
               "-c:v", "libx264", "-preset", "fast", "-crf", str(crf), "-pix_fmt", "yuv420p",
               "-movflags", "+faststart", stage]
        with subprocess.Popen(cmd, stdin=subprocess.PIPE) as ff:
            try:
                for i in range(n):
                    sig = seek(min(dur, i/fps))
                    if sig is None or sig != last_sig or last_png is None:
                        last_png = shell.screenshot()
                        last_sig = sig
                        shots += 1
                    ff.stdin.write(last_png)
            finally:
                ff.stdin.close()
            if ff.wait():
                raise RuntimeError(f"ffmpeg failed for {state}")
        if errors:
            raise RuntimeError(errors[0])
        for png in Path(tmp).glob("*.png"):
            png.replace(out.parent / png.name)
        stage.replace(out)
    print(f"VIDEO {out.name}  {n} frames @ {fps}fps  ({shots} unique screenshots)", flush=True)
    return n


def new_page(browser, cfg, scale):
    return browser.new_page(viewport=cfg.get("viewport", {"width":1100,"height":800}),
                            device_scale_factor=scale, offline=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("project", type=Path)
    ap.add_argument("--state", required=True)
    ap.add_argument("--scene", help="optional ?scene= key supported by the page")
    ap.add_argument("--out", type=Path)
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--scale", type=float, default=2)
    ap.add_argument("--crf", type=int, default=16)
    ap.add_argument("--hold-end", type=float, default=1.0)
    ap.add_argument("--duration", type=float)
    ap.add_argument("--speech-dir", type=Path, action="append", default=[])
    a = ap.parse_args()
    from playwright.sync_api import sync_playwright

    root = a.project.resolve()
    cfg = json.loads((root / "project.json").read_text(encoding="utf-8"))
    clip = {"state":a.state, "scene":a.scene, "hold_end":a.hold_end}
    if a.duration is not None:
        clip["duration"] = a.duration
    suffix = "-" + safe_name(a.scene) if a.scene else ""
    out = a.out or root / "dist" / f"demo-{safe_name(a.state)}{suffix}.mp4"
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        try:
            record(new_page(browser, cfg, a.scale), root / cfg["html_out"], cfg, clip,
                   out.resolve(), fps=a.fps, crf=a.crf, speech_dirs=a.speech_dir)
        finally:
            browser.close()


if __name__ == "__main__":
    main()
