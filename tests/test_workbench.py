import sys
import tempfile
import unittest
from pathlib import Path
from PIL import Image

SCRIPTS = Path(__file__).resolve().parents[1] / "skills" / "hifi-mock-from-screenshots" / "scripts"
sys.path.insert(0, str(SCRIPTS))
import workbench_pack as wp  # noqa: E402


class WorkbenchPackTests(unittest.TestCase):
    def test_collect_refs_and_resize(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "reference" / "elements").mkdir(parents=True)
            Image.new("RGB", (1440, 1000), (240, 240, 240)).save(root / "reference" / "full.png")
            Image.new("RGBA", (960, 200), (10, 20, 30, 220)).save(root / "reference" / "elements" / "bar.png")

            refs = wp.collect_refs(root, {
                "R1": "reference/full.png",
                "E1": {"file": "reference/elements/bar.png", "kind": "detail"},
            }, full_max_w=360, detail_max_w=240)
            self.assertTrue(refs["R1"].startswith("data:image/webp;base64,"))
            self.assertTrue(refs["E1"].startswith("data:image/webp;base64,"))

            with self.assertRaises(ValueError):
                wp.collect_refs(root, {"BAD": "../outside.png"})

    def test_validate_workbench_spec_and_gap_tracking(self):
        spec = {
            "stages": [{"id": 1, "name": "Entry"}, {"id": 2, "name": "Action"}],
            "nodes": [
                {"id": "n1", "stage": 1, "state": "A1", "path": ["A1", "A2"]},
                {"id": "n2", "stage": 2, "state": "A2", "path": ["A1", "A2"]},
            ],
            "pages": [
                {"id": "p1", "state": "A1", "refs": [{"key": "R1"}]},
                {"id": "p2", "state": "A2", "refs": []},
            ],
        }
        summary = wp.validate_workbench_spec(spec, available_refs={"R1"})
        self.assertEqual(summary, {"stages": 2, "nodes": 2, "pages": 2, "gap_pages": ["p2"]})

        # Broken state not in path
        bad_node_spec = dict(spec, nodes=[{"id": "n1", "stage": 1, "state": "Z9", "path": ["A1", "A2"]}])
        with self.assertRaises(ValueError):
            wp.validate_workbench_spec(bad_node_spec, available_refs={"R1"})

        # Missing reference key
        with self.assertRaises(ValueError):
            wp.validate_workbench_spec(spec, available_refs=set())

    def test_pack_workbench(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "dist" / "wb.html"
            tpl = "<style>__CSS__</style><script>const A=__ASSETS_JSON__,R=__REFS_JSON__;</script>"
            res = wp.pack_workbench(tpl, {"logo": "data:image/png;base64,AA=="}, {"R1": "data:image/webp;base64,BB=="}, out, {"__CSS__": "body{}"})
            self.assertEqual(res["assets"], 1)
            self.assertEqual(res["refs"], 1)
            text = out.read_text(encoding="utf-8")
            self.assertIn("body{}", text)
            self.assertIn('"R1":"data:image/webp;base64,BB=="', text)


if __name__ == "__main__":
    unittest.main()
