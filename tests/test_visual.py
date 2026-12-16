"""Visual checks use independent synthetic references, without modifying example output."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from PIL import Image
from playwright.sync_api import sync_playwright

SCRIPTS = Path(__file__).resolve().parents[1] / "skills/hifi-mock-from-screenshots/scripts"
sys.path.insert(0, str(SCRIPTS))
from build_mock import build_html, make_diffs
from design_resources import initialize


class VisualTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def test_resource_kit(self):
        base = initialize(self.root)
        (base/"tokens.json").write_text('{"label":"</script>"}')
        (base/"icons/ok.svg").write_text("<svg/>")
        (base/"references/secret.png").write_bytes(b"private")
        manifest = base/"assets.json"
        item = {"file":"icons/ok.svg", "priority":"P0", "source":"kit"}
        manifest.write_text(json.dumps({"check": item}))
        initialize(self.root)
        cfg = {"html_out":"index.html", "design_resources":True}
        (self.root/"template.html").write_text(
            "<script>const a=__ASSETS_JSON__,t=__TOKENS_JSON__;</script>")
        html = build_html(self.root, cfg).read_text()
        self.assertIn('"check":"data:image/svg+xml;base64,PHN2Zy8+', html)
        self.assertNotIn("cHJpdmF0ZQ==", html)
        self.assertEqual(html.count("</script>"), 1)
        self.assertIn("label", html)
        for edit in ({"file":"references/secret.png"}, {"file":"../secret.png"},
                     {"source":""}, {"priority":"P4"}):
            manifest.write_text(json.dumps({"check":{**item, **edit}}))
            with self.assertRaises(ValueError):
                build_html(self.root, cfg)
        manifest.write_text(json.dumps({"check":item}))
        (self.root/"assets").mkdir()
        (self.root/"assets/check.png").write_bytes(b"")
        with self.assertRaises(ValueError):
            build_html(self.root, cfg)

    def test_protect_reference_across_states(self):
        cfg = {"html_out":"demo.html", "states":{
            "one":{"reference":"a.png","png":"dist/other.png"},
            "two":{"reference":"dist/other.png","png":"b.png"}}}
        with self.assertRaisesRegex(ValueError, "overwrite"):
            build_html(self.root, cfg)

    def test_local_difference_and_aspect_ratio(self):
        ref = Image.new("RGB", (10, 10), "white")
        ref.save(self.root/"ref.png")
        ref.putpixel((0,0), (238,255,255))
        ref.putpixel((1,0), (239,255,255))
        ref.save(self.root/"out.png")
        spec = {"png":"out.png","reference":"ref.png","pixel_delta":16,
                "regions":{"icon":{"box":[0,0,2,1],"max_changed_ratio":.25}}}
        cfg = {"states":{"detail":spec}}
        row = make_diffs(self.root, cfg)["states"][0]
        self.assertEqual([r["ratio"] for r in row["regions"]], [.01,.5])
        self.assertIn("icon",row["issues"][0])
        self.assertTrue((self.root/"_diff/detail_heat.png").is_file())
        Image.new("RGB", (20,10), "white").save(self.root/"out.png")
        row = make_diffs(self.root, cfg)["states"][0]
        self.assertEqual(row["aligned"],[10,5])
        self.assertTrue(row["issues"])
        spec["regions"]["icon"]["box"]=[9,9,2,2]
        with self.assertRaises(ValueError):
            make_diffs(self.root, cfg)

    def test_correct_then_recheck_offline(self):
        cfg = {"html_out":"demo.html", "shell_selector":"main", "ready_selector":"span",
               "states":{"home":{"png":"home.png", "reference":"ref.png",
                         "checks":{"span":{"x":12,"fontSize":"14px","lines":1}},
                         "regions":{"title":{"box":[0,0,120,40]}}}}}
        (self.root/"project.json").write_text(json.dumps(cfg))
        Image.new("RGB", (200,80), "white").save(self.root/"ref.png")

        def run(x, size):
            (self.root/"template.html").write_text(f"""
                <main style="width:200px;height:80px;background:white">
                <span style="display:block;margin-left:{x}px;font-size:{size}px">Title</span></main>
                <script>const a=__ASSETS_JSON__;</script>""")
            status = subprocess.run([sys.executable, SCRIPTS/"build_mock.py", self.root, "--strict"],
                                    capture_output=True, text=True)
            result = json.loads((self.root/"_diff/report.json").read_text())
            return status.returncode, result["states"][0]

        code, bad = run(20,18)
        self.assertEqual(code,1)
        self.assertTrue(any("fontSize" in s for s in bad["issues"]))
        self.assertTrue(any("x " in s for s in bad["issues"]))
        code, fixed = run(12,14)
        self.assertEqual(code,0)
        self.assertFalse(fixed["issues"])
        self.assertTrue(fixed["checks"][0]["actual"]["fonts"])
        with sync_playwright() as pw:
            browser = pw.chromium.launch()
            page = browser.new_page(offline=True)
            page.set_default_timeout(3500)
            page.goto((self.root/"_diff/index.html").as_uri())
            page.get_by_role("button", name="title").click()
            page.get_by_role("button", name="差异图").click()
            self.assertEqual(page.locator("canvas").get_attribute("width"), "120")
            browser.close()
