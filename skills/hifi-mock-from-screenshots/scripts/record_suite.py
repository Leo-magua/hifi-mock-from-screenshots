#!/usr/bin/env python3
"""Render a versioned set of scene videos and a 16:9 review reel.

    python3 record_suite.py PROJECT/show.json --out-dir PROJECT/dist/review-v1
"""
import argparse
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

from record_video import new_page, record, safe_name


def caption_frames(browser, plan, counts, fps):
    panel = browser.new_page(viewport={"width":450,"height":1080}, offline=True)
    template = Path(__file__).resolve().parents[1] / "assets/reel-caption.html"
    panel.goto(template.as_uri())
    for i, (clip, count) in enumerate(zip(plan["clips"], counts), 1):
        cues = clip.get("captions", [[0, "", ""]])
        cuts = [round(t * fps) for t, _, _ in cues] + [count]
        if cuts[0] != 0 or any(b <= a for a, b in zip(cuts, cuts[1:])):
            raise ValueError(f"{clip['id']}: start captions at 0, in order, within the clip")
        for j, (_, heading, detail) in enumerate(cues):
            props = {"index": f"{i:02}  /  {len(counts):02}", "label":plan.get("label",""),
                     "title":clip.get("title",clip["id"]), "heading":heading,
                     "detail":detail, "progress":100*(j+1)/len(cues)}
            if not panel.evaluate("props=>window.caption(props)", props):
                raise ValueError(f"{clip['id']}: caption {j+1} overflows; shorten it")
            png = panel.screenshot()
            for _ in range(cuts[j+1]-cuts[j]):
                yield png
    panel.close()


def make_reel(browser, plan, counts, folder, fps):
    args, filters, streams = [], [], []
    for i, (clip, frames) in enumerate(zip(plan["clips"], counts)):
        path = folder / (clip["id"] + ".mp4")
        info = json.loads(subprocess.check_output([
            "ffprobe","-v","error","-show_entries","stream=codec_type","-of","json",path]))
        audio = any(s["codec_type"]=="audio" for s in info["streams"])
        args.extend(["-i",path])
        filters.append(
            f"[{i}:v]scale=1428:1004:force_original_aspect_ratio=decrease:force_divisible_by=2,"
            f"setsar=1,pad=1470:1080:(ow-iw)/2:(oh-ih)/2:color=0x101621,setpts=PTS-STARTPTS[v{i}]")
        source = f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,apad" if audio else "anullsrc=r=48000:cl=stereo"
        filters.append(f"{source},atrim=duration={frames/fps},asetpts=PTS-STARTPTS[a{i}]")
        streams.append(f"[v{i}][a{i}]")
    n = len(streams)
    filters += [f"{''.join(streams)}concat=n={n}:v=1:a=1[device][audio]",
                f"[{n}:v]format=yuv420p[side]",
                "[side][device]hstack=shortest=1[out]"]
    cmd = ["ffmpeg","-nostdin","-loglevel","error",*args,"-f","image2pipe","-framerate",str(fps),
           "-i","-","-filter_complex",";".join(filters),"-map","[out]","-map","[audio]",
           "-c:v","libx264","-crf","16","-preset","fast","-pix_fmt","yuv420p",
           "-c:a","aac","-b:a","128k","-movflags","+faststart",folder/"reel.mp4"]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as ff:
        try:
            for frame in caption_frames(browser,plan,counts,fps):
                ff.stdin.write(frame)
        finally:
            ff.stdin.close()
        if ff.wait():
            raise RuntimeError("Failed to encode review reel")


def run(plan_path, dest, fps=30, scale=2, speech_dirs=()):
    if dest.exists() or dest.is_symlink():
        raise FileExistsError(f"Version already exists: {dest}. Choose a new --out-dir.")
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    root = plan_path.resolve().parent
    cfg = json.loads((root/"project.json").read_text(encoding="utf-8"))
    cfg.setdefault("matte", "#101621")
    clips = plan["clips"]
    ids = [safe_name(c["id"]).casefold() for c in clips]
    if not ids or len(set(ids)) != len(ids) or "reel" in ids:
        raise ValueError("Give each clip a unique id. The name reel is reserved.")
    from playwright.sync_api import sync_playwright
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp, sync_playwright() as pw:
        folder = Path(tmp)/"bundle"
        folder.mkdir()
        html = folder/"index.html"
        shutil.copyfile(root/cfg["html_out"], html)
        shutil.copyfile(plan_path, folder/"show.json")
        browser = pw.chromium.launch()
        counts = []
        try:
            for clip in clips:
                page = new_page(browser,cfg,scale)
                out = folder/(clip["id"]+".mp4")
                counts.append(record(page,html,cfg,clip,out,fps=fps,speech_dirs=speech_dirs))
                page.close()
            make_reel(browser,plan,counts,folder,fps)
        finally:
            browser.close()
        folder.rename(dest)
    print(f"BUNDLE {dest}  {len(clips)} clips  {sum(counts)/fps:.2f}s",flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan",type=Path,help="show.json next to project.json")
    parser.add_argument("--out-dir",type=Path,required=True)
    parser.add_argument("--fps",type=int,default=30)
    parser.add_argument("--scale",type=float,default=2)
    parser.add_argument("--speech-dir",type=Path,action="append",default=[])
    args = parser.parse_args()
    run(args.plan,args.out_dir,args.fps,args.scale,args.speech_dir)
