"""Reusable helpers for packing offline staged review workbenches with embedded WebP references."""
import argparse
import base64
import io
import json
from pathlib import Path
from PIL import Image


def encode_ref_webp(path: Path, max_w: int = 720, quality: int = 84) -> str:
    """Resize a reference screenshot and return an offline WebP data URI."""
    im = Image.open(path)
    if im.mode not in ("RGB", "RGBA"):
        im = im.convert("RGBA")
    if max_w > 0 and im.width > max_w:
        nh = max(1, round(im.height * max_w / im.width))
        im = im.resize((max_w, nh), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "WEBP", quality=quality, method=5)
    return "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def collect_refs(root: Path, manifest: dict, full_max_w: int = 720, detail_max_w: int = 480, quality: int = 84) -> dict:
    """Resolve and encode a reference map `{key: rel_path | {file, kind}}` under `root`.

    `kind` defaults to `"full"` (`full_max_w`); pass `"detail"` (or `"element"`) for close-up crops (`detail_max_w`).
    """
    base = root.resolve()
    refs = {}
    for key, entry in manifest.items():
        if isinstance(entry, (str, Path)):
            rel, kind = Path(entry), "full"
        elif isinstance(entry, dict) and entry.get("file"):
            rel, kind = Path(entry["file"]), entry.get("kind", "full")
        else:
            raise ValueError(f"{key}: expected relative path or {{file, kind}}")
        if rel.is_absolute() or ".." in rel.parts:
            raise ValueError(f"{key}: reference path must stay relative inside project root")
        target = (base / rel).resolve()
        if base != target and base not in target.parents:
            raise ValueError(f"{key}: reference escapes project root")
        if not target.is_file():
            raise FileNotFoundError(target)
        max_w = detail_max_w if kind in ("detail", "element", "small") else full_max_w
        refs[key] = encode_ref_webp(target, max_w=max_w, quality=quality)
    return refs


def validate_workbench_spec(spec: dict, available_refs=None) -> dict:
    """Validate stages, launch nodes, step paths, and catalog pages before packing.

    Returns a summary dict `{stages, nodes, pages, gap_pages}` or raises ValueError on broken links.
    """
    stages = spec.get("stages") or []
    nodes = spec.get("nodes") or []
    pages = spec.get("pages") or []
    stage_ids = {s["id"] for s in stages if "id" in s}
    if not stage_ids:
        raise ValueError("workbench spec requires at least one stage with an 'id'")

    seen_nodes = set()
    for n in nodes:
        nid = n.get("id")
        if not nid or nid in seen_nodes:
            raise ValueError(f"duplicate or empty node id: {nid!r}")
        seen_nodes.add(nid)
        if n.get("stage") not in stage_ids:
            raise ValueError(f"node {nid!r} references unknown stage {n.get('stage')!r}")
        path = n.get("path") or []
        if not path or n.get("state") not in path:
            raise ValueError(f"node {nid!r} state {n.get('state')!r} must be present in its path")

    ref_keys = set(available_refs) if available_refs is not None else None
    gap_pages = []
    seen_pages = set()
    for pg in pages:
        pid = pg.get("id")
        if not pid or pid in seen_pages:
            raise ValueError(f"duplicate or empty page id: {pid!r}")
        seen_pages.add(pid)
        pg_refs = pg.get("refs") or []
        if not pg_refs:
            gap_pages.append(pid)
        elif ref_keys is not None:
            for r in pg_refs:
                rk = r["key"] if isinstance(r, dict) else r
                if rk not in ref_keys:
                    raise ValueError(f"page {pid!r} references missing ref key {rk!r}")

    return {
        "stages": len(stages),
        "nodes": len(nodes),
        "pages": len(pages),
        "gap_pages": gap_pages,
    }


def pack_workbench(template_html: str, assets: dict, refs: dict, out_html: Path, extra: dict = None) -> dict:
    """Assemble a self-contained offline workbench HTML by injecting assets, refs, and extra placeholders."""
    html = template_html
    html = html.replace("__ASSETS_JSON__", json.dumps(assets, ensure_ascii=False, separators=(",", ":")))
    html = html.replace("__REFS_JSON__", json.dumps(refs, ensure_ascii=False, separators=(",", ":")))
    for placeholder, value in (extra or {}).items():
        html = html.replace(placeholder, value)
    out_html.parent.mkdir(parents=True, exist_ok=True)
    out_html.write_text(html, encoding="utf-8")
    return {
        "out": str(out_html),
        "bytes": len(html.encode("utf-8")),
        "assets": len(assets),
        "refs": len(refs),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path, help="JSON file with {refs, spec} to validate or inspect")
    parser.add_argument("--root", type=Path, default=None, help="Project root for resolving relative ref paths")
    args = parser.parse_args()
    data = json.loads(args.manifest.read_text(encoding="utf-8"))
    root = (args.root or args.manifest.parent).resolve()
    refs = collect_refs(root, data.get("refs") or {})
    summary = validate_workbench_spec(data.get("spec") or {}, available_refs=refs.keys())
    summary["refs_encoded"] = len(refs)
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
