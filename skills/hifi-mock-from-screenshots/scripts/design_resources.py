"""Create a non-destructive project resource kit and resolve explicitly selected assets."""
import argparse
import json
from pathlib import Path

KIT = "design-resources"
LEVELS = {"P0", "P1", "P2", "P3", "P4"}


def initialize(project):
    base = project / KIT
    for folder in ("references", "icons", "images", "fonts", "components"):
        (base / folder).mkdir(parents=True, exist_ok=True)
        if not any((base / folder).iterdir()):
            (base / folder / ".gitkeep").touch(exist_ok=True)
    templates = Path(__file__).resolve().parents[1] / "assets"
    files = {
        "README.md": (templates / "design-resources.md").read_text(encoding="utf-8"),
        "assets.json": "{}\n",
        "tokens.json": json.dumps({"colors": {}, "typography": {}, "spacing": {},
                                   "radii": {}, "shadows": {}}, indent=2) + "\n",
    }
    for name, content in files.items():
        path = base / name
        if not path.exists():
            with path.open("x", encoding="utf-8") as f:
                f.write(content)
    return base


def selected_assets(root, cfg):
    """Legacy flat directory plus opt-in manifest. Never walk the reference library."""
    files = {}
    for path in sorted((root / "assets").glob("*")):
        if path.is_file() and not path.name.startswith("."):
            if path.stem in files:
                raise ValueError(f"Duplicate asset key {path.stem} in assets/")
            files[path.stem] = path
    if not cfg.get("design_resources"):
        return files
    base = (root / KIT).resolve()
    manifest = json.loads((base / "assets.json").read_text(encoding="utf-8"))
    for key, entry in manifest.items():
        if not key or key in files:
            raise ValueError(f"Empty or duplicate asset key {key!r}")
        if entry.get("priority") not in LEVELS or not entry.get("source", "").strip():
            raise ValueError(f"{key}: supply priority P0–P4 and source")
        if entry["priority"] == "P4" and not entry.get("note", "").strip():
            raise ValueError(f"{key}: describe approximation in note")
        folder = Path(entry["file"])
        if folder.is_absolute() or ".." in folder.parts:
            raise ValueError(f"{key}: use a relative asset path")
        path = (base / folder).resolve()
        if not any((base / name) in path.parents for name in ("icons", "images", "fonts")):
            raise ValueError(f"{key}: use icons/, images/ or fonts/ within {KIT}")
        if not path.is_file():
            raise FileNotFoundError(path)
        files[key] = path
    return files


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    print(initialize(parser.parse_args().project.resolve()))
