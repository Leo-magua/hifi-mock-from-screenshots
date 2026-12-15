"""Behavior checks using a tiny, synthetic offline mock and temporary output."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from playwright.sync_api import sync_playwright

SKILL = Path(__file__).resolve().parents[1] / "skills/hifi-mock-from-screenshots"
sys.path.insert(0, str(SKILL / "scripts"))
from build_mock import build_html, render_reply
from record_suite import run
from record_video import speech_args


class DemoTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def test_text_confirmation(self):
        sample = (SKILL / "assets/reply.md").read_text(encoding="utf-8")
        with self.assertRaises(ValueError):
            render_reply("**Before**\n\n> One quotation")
        (self.root / "reply.md").write_text(sample + "\n\n</script><i>literal</i>", encoding="utf-8")
        (self.root / "template.html").write_text("""
        <meta charset="utf-8"><article></article>
        <script>const assets=__ASSETS_JSON__, replies=__REPLIES_JSON__;
        document.querySelector('article').innerHTML=replies.time;</script>""", encoding="utf-8")
        html = build_html(self.root, {"html_out":"index.html","replies":{"time":"reply.md"}})
        with sync_playwright() as pw:
            browser = pw.chromium.launch()
            page = browser.new_page(offline=True)
            page.goto(html.as_uri())
            quotes = page.locator("blockquote").all_text_contents()
            self.assertEqual(len(quotes), 2)
            self.assertIn("09:00", quotes[0])
            self.assertIn("09:30", quotes[1])
            self.assertFalse(page.locator("article i, article button").count())
            self.assertIn("</script>", page.locator("article").inner_text())
            browser.close()

    def test_speech_is_opt_in(self):
        cue = [{"key":"missing", "start":0}]
        self.assertEqual(speech_args(cue, [], 1), ([], ["-an"]))
        with self.assertRaises(FileNotFoundError):
            speech_args(cue, [self.root], 1)
        with self.assertRaises(ValueError):
            speech_args([{"key":"../outside", "start":0}], [self.root], 1)

    def test_suite_preserves_versions(self):
        (self.root / "index.html").write_text("""
        <main style="width:100px;height:80px"></main>
        <script>
        const el=document.querySelector('main'), p=new URLSearchParams(location.search);
        const color=p.get('scene')==='day'?'white':'navy';
        window.__demo={durations:{review:1}, seek(t){
          el.style.background=t<.5?color:'orange';
          return el.style.background;
        }};
        </script>""", encoding="utf-8")
        config = {"html_out":"index.html","shell_selector":"main","ready_selector":"main"}
        (self.root / "project.json").write_text(json.dumps(config))
        plan = self.root / "show.json"
        clips = [{"id":k,"state":"review","scene":k,"keyframes":{"before":.25,"after":.75},
                  "captions":[[0,"Preview",""],[.5,"Result",""]]} for k in ["day","night"]]
        plan.write_text(json.dumps({"clips":clips}))
        out = self.root / "v1"
        run(plan, out, fps=4, scale=1)
        self.assertNotEqual((out/"day-before.png").read_bytes(), (out/"night-before.png").read_bytes())
        self.assertEqual((out/"day-after.png").read_bytes(), (out/"night-after.png").read_bytes())
        reel = out / "reel.mp4"
        video = json.loads(subprocess.check_output([
            "ffprobe","-v","error","-select_streams","v:0","-show_entries",
            "stream=width,height,nb_frames","-of","json",reel]))["streams"][0]
        self.assertEqual((video["width"],video["height"],int(video["nb_frames"])),(1920,1080,8))
        previous = reel.read_bytes()
        with self.assertRaises(FileExistsError):
            run(plan, out)
        self.assertEqual(previous, reel.read_bytes())
        plan.write_text(json.dumps({"clips":[clips[0],clips[0]]}))
        with self.assertRaises(ValueError):
            run(plan, self.root/"duplicate")
        self.assertFalse((self.root/"duplicate").exists())


if __name__ == "__main__":
    unittest.main()
