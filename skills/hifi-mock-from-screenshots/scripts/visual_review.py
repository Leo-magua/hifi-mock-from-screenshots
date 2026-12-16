"""Offline, aspect-preserving visual comparison for build_mock.py."""
import base64
import io
import json
from pathlib import Path

from PIL import Image, ImageChops, ImageOps


def check_elements(shell, checks):
    """Measure one visible element per selector, relative to the captured shell."""
    rows = []
    # The CSS font stack alone doesn't tell us which fallback actually drew the text.
    session = shell.page.context.new_cdp_session(shell.page)
    session.send("DOM.enable")
    session.send("CSS.enable")
    document = session.send("DOM.getDocument")["root"]["nodeId"]
    for selector, expected in checks.items():
        target = shell.locator(selector)
        issues = []
        row = {"selector": selector, "issues": issues}
        rows.append(row)
        if target.count() != 1 or not target.is_visible():
            issues.append("需匹配一个可见元素")
            continue
        actual = target.evaluate("""(el, shell) => {
            const s = getComputedStyle(el), b = el.getBoundingClientRect();
            const p = shell.getBoundingClientRect();
            const r = {x:b.x-p.x, y:b.y-p.y, width:b.width, height:b.height};
            for (const k of ['fontFamily','fontSize','fontWeight','lineHeight','letterSpacing',
                'color','backgroundColor','borderRadius','boxShadow','padding','gap','textAlign'])
                r[k] = s[k];
            const range = document.createRange();
            range.selectNodeContents(el);
            r.lines = new Set([...range.getClientRects()].filter(a=>a.width && a.height)
                .map(a=>Math.round(a.top))).size;
            r.overflow = !!(el.clientWidth && el.clientHeight &&
                (el.scrollWidth > el.clientWidth + 1 || el.scrollHeight > el.clientHeight + 1));
            r.outside = b.left < p.left-1 || b.top < p.top-1 ||
                b.right > p.right+1 || b.bottom > p.bottom+1;
            return r;
        }""", shell.element_handle())
        row["actual"] = actual
        path = target.evaluate("""el => {
            const path = [];
            while (el && el.parentElement) {
                const n = Array.from(el.parentElement.children).indexOf(el) + 1;
                path.unshift(':nth-child(' + n + ')');
                el = el.parentElement;
            }
            return 'html > ' + path.join(' > ');
        }""")
        node = session.send("DOM.querySelector", {"nodeId": document, "selector": path})["nodeId"]
        actual["fonts"] = []
        if node:
            used = session.send("CSS.getPlatformFontsForNode", {"nodeId": node})["fonts"]
            actual["fonts"] = sorted({font["familyName"] for font in used})
        for key, wanted in {"overflow": False, "outside": False, **expected}.items():
            if key == "tolerance":
                continue
            if key not in actual:
                raise ValueError(f"Unknown check {selector}.{key}")
            value = actual[key]
            matches = value == wanted
            if key in ("x", "y", "width", "height"):
                matches = abs(value - wanted) <= expected.get("tolerance", 0)
            if not matches:
                issues.append(f"{key} 预期 {wanted}，实测 {value}")
    session.detach()
    return rows


def opaque(path):
    with Image.open(path) as img:
        rgba = ImageOps.exif_transpose(img).convert("RGBA")
        return Image.alpha_composite(Image.new("RGBA", rgba.size, "white"), rgba).convert("RGB")


def inline(img):
    buf = io.BytesIO()
    img.save(buf, "PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def compare(root, folder, state, spec, checks):
    if not state or any(c in state for c in "/\\"):
        raise ValueError("Use a state name without path separators")
    ref = opaque(root / spec["reference"])
    raw = opaque(root / spec["png"])
    fit = ImageOps.contain(raw, ref.size, method=Image.Resampling.LANCZOS)
    issues = []
    if max(ref.width - fit.width, ref.height - fit.height) > 1:
        issues.append("宽高比不一致，已等比居中留白，先核对裁切与设备外框")
    aligned = Image.new("RGB", ref.size, "white")
    aligned.paste(fit, ((ref.width - fit.width)//2, (ref.height - fit.height)//2))
    side = Image.new("RGB", (ref.width * 2 + 12, ref.height), "white")
    side.paste(ref)
    side.paste(aligned, (ref.width + 12, 0))
    side.save(folder / f"{state}_side_by_side.png")
    Image.blend(ref, aligned, .5).save(folder / f"{state}_blend.png")
    r, g, b = ImageChops.difference(ref, aligned).split()
    peak = ImageChops.lighter(r, ImageChops.lighter(g, b))
    threshold = spec.get("pixel_delta", 16)
    if not isinstance(threshold, int) or not 0 <= threshold <= 255:
        raise ValueError("pixel_delta must be an integer from 0 to 255")
    mask = peak.point(lambda v: 255 if v > threshold else 0)
    heat = Image.blend(ref.convert("L").convert("RGB"), Image.new("RGB", ref.size, "white"), .54)
    heat.paste("#e32254", mask=mask)
    heat.save(folder / f"{state}_heat.png")

    def measure(name, item, box):
        x, y, w, h = box
        if not all(type(n) is int for n in box) or min(x, y) < 0 or min(w, h) < 1 or (
                x+w > ref.width or y+h > ref.height):
            raise ValueError(f"{state}/{name}: invalid reference region {box}")
        changed = mask.crop((x, y, x+w, y+h)).histogram()[255]
        ratio = changed / (w*h)
        limit = item.get("max_changed_ratio")
        if limit is not None:
            if not 0 <= limit <= 1:
                raise ValueError("max_changed_ratio must be between 0 and 1")
            if ratio > limit:
                issues.append(f"{name} 差异占比 {ratio:.2%} 超过 {limit:.2%}")
        return {"name": name, "box": box, "changed": changed, "ratio": ratio, "limit": limit}

    stats = [measure("全屏", spec, [0, 0, *ref.size])]
    stats.extend(measure(key, value, value["box"]) for key, value in spec.get("regions", {}).items())
    for check in checks:
        issues.extend(f"{check['selector']} · {msg}" for msg in check["issues"])
    return ({"name": state, "reference": list(ref.size), "render": list(raw.size),
             "aligned": list(fit.size), "pixel_delta": threshold, "regions": stats,
             "checks": checks, "issues": issues},
            {"ref": inline(ref), "out": inline(aligned), "heat": inline(heat)})


def review(root, cfg, capture=None):
    folder = root / "_diff"
    folder.mkdir(exist_ok=True)
    capture = capture or {}
    report = {"environment": {k: v for k, v in capture.items() if k != "checks"}, "states": []}
    images = []
    if not cfg.get("states"):
        raise ValueError("Configure at least one state for --diff")
    for name, spec in cfg["states"].items():
        checks = capture.get("checks", {}).get(name, [])
        if spec.get("checks") and not checks:
            raise ValueError(f"{name}: DOM checks require a fresh capture")
        row, files = compare(root, folder, name, spec, checks)
        report["states"].append(row)
        images.append(files)
        print(f"DIFF  {name}  {row['regions'][0]['ratio']:.2%} changed")
        for issue in row["issues"]:
            print("WARN ", issue)
    template = Path(__file__).resolve().parents[1] / "assets" / "review.html"
    payload = json.dumps({**report, "images": images}, ensure_ascii=False).replace("<", r"\u003c")
    page = template.read_text(encoding="utf-8").replace("__REPORT_JSON__", payload)
    (folder / "index.html").write_text(page, encoding="utf-8")
    (folder / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print("REVIEW  _diff/index.html  _diff/report.json")
    return report
