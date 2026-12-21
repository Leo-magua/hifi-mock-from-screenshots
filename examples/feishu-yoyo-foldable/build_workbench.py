#!/usr/bin/env python3
"""Build the YOYOCall-style 6-stage interactive workbench + page-vs-reference catalog
for the Feishu x YOYO foldable mock.

Outputs a single self-contained offline HTML:
  examples/feishu-yoyo-foldable/dist/yoyo-feishu-workbench.html
"""
import base64
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SCRIPTS_DIR = ROOT.parents[1] / "skills" / "hifi-mock-from-screenshots" / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))
import workbench_pack as wp  # noqa: E402

TEMPLATE = ROOT / "template.html"
ASSETS_DIR = ROOT / "assets"
OUT_HTML = ROOT / "dist" / "yoyo-feishu-workbench.html"


def raw_data_uri(path: Path) -> str:
    ext = path.suffix.lstrip(".").lower()
    mime = "image/webp" if ext == "webp" else f"image/{ext}"
    return f"data:{mime};base64,{base64.b64encode(path.read_bytes()).decode()}"


def extract_device_css_and_svg(tpl: str):
    # Extract CSS from /* ================= OUTER DEVICE SHELL ... up to /* Side-by-side Compare Stage */
    css_start = tpl.index("/* ================= OUTER DEVICE SHELL")
    css_end = tpl.index("/* Side-by-side Compare Stage */")
    device_css = tpl[css_start:css_end]

    # Extract SVG + SCENES + RAIL_KEYS
    svg_start = tpl.index("    // Pixel-faithful MagicOS & System SVG Icons")
    svg_end = tpl.index("    const BRANCHES = {")
    svg_and_scenes = tpl[svg_start:svg_end]
    return device_css, svg_and_scenes


def main():
    tpl = TEMPLATE.read_text(encoding="utf-8")
    device_css, svg_and_scenes = extract_device_css_and_svg(tpl)

    assets = {p.stem: raw_data_uri(p) for p in sorted(ASSETS_DIR.iterdir()) if p.is_file()}

    ref_manifest = {
        "R1": "reference/ref_01_normal_chat.png",
        "R2": "reference/ref_02_frozen_before_chat.png",
        "R3": "reference/ref_03_frozen_text_selected.png",
        "R4": "reference/ref_04_frozen_region_lasso.png",
        "R5": "reference/ref_05_frozen_after_chat.png",
        "R6": "reference/ref_06_normal_thinking.png",
        "R7": "reference/ref_07_frozen_lasso_before_send.png",
        "R8": "reference/ref_08_frozen_lasso_after_send.png",
        "E1": {"file": "reference/elements/el_01_voice_capsule.png", "kind": "detail"},
        "E2": {"file": "reference/elements/el_02_status_bar_right.png", "kind": "detail"},
        "E3": {"file": "reference/elements/el_03_reply_footer.png", "kind": "detail"},
        "E4": {"file": "reference/elements/el_04_status_understanding.png", "kind": "detail"},
        "E5": {"file": "reference/elements/el_05_status_executing.png", "kind": "detail"},
        "E6": {"file": "reference/elements/el_06_status_completed.png", "kind": "detail"},
        "E7": {"file": "reference/elements/el_07_corner_resize_arc.png", "kind": "detail"},
    }
    refs = wp.collect_refs(ROOT, ref_manifest, full_max_w=720, detail_max_w=480)
    res = wp.pack_workbench(
        WORKBENCH_HTML,
        assets,
        refs,
        OUT_HTML,
        extra={"__DEVICE_CSS__": device_css, "__SVG_AND_SCENES__": svg_and_scenes},
    )
    print(f"WORKBENCH {res['out']}  {res['bytes']:,} bytes  ({res['refs']} refs embedded)")


WORKBENCH_HTML = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>飞书云文档 × YOYO 阔折编辑 · 6 阶段交互工作台与参考图对照</title>
  <style>
    :root {
      --bg: #f4f6fb;
      --fg: #181c24;
      --card: #ffffff;
      --muted: #646a73;
      --border: #dfe4ee;
      --secondary: #eef1f8;
      --indigo: #4f46e5;
      --indigo-soft: rgba(79, 70, 229, 0.10);
      --blue: #1456f0;
      --amber: #d97706;
      --amber-soft: rgba(217, 119, 6, 0.12);
      --rose: #e11d48;
      --rose-soft: rgba(225, 29, 72, 0.10);
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      background: var(--bg);
      color: var(--fg);
      font-family: "PingFang SC", "HarmonyOS Sans SC", "Noto Sans CJK SC", -apple-system, BlinkMacSystemFont, "Microsoft YaHei", sans-serif;
      -webkit-font-smoothing: antialiased;
    }

    /* Sticky Top Nav (matching YOYOCall workbench header) */
    .wb-header {
      position: sticky;
      top: 0;
      z-index: 60;
      background: rgba(255, 255, 255, 0.94);
      backdrop-filter: blur(12px);
      border-bottom: 1px solid var(--border);
      padding: 10px 20px;
      box-shadow: 0 1px 4px rgba(15, 23, 42, 0.04);
    }
    .wb-header-inner {
      max-width: 1460px;
      margin: 0 auto;
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
    }
    .wb-brand {
      display: flex;
      align-items: center;
      gap: 11px;
    }
    .wb-logo {
      width: 36px;
      height: 36px;
      border-radius: 11px;
      background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%);
      color: #fff;
      font-weight: 800;
      font-size: 13px;
      display: flex;
      align-items: center;
      justify-content: center;
      box-shadow: 0 2px 8px rgba(79, 70, 229, 0.25);
    }
    .wb-brand h1 {
      margin: 0;
      font-size: 15px;
      font-weight: 800;
      letter-spacing: -0.01em;
    }
    .wb-brand p {
      margin: 2px 0 0;
      font-size: 11.5px;
      color: var(--muted);
    }
    .wb-nav-btns {
      display: flex;
      align-items: center;
      gap: 8px;
      flex-wrap: wrap;
    }
    .wb-btn {
      border: 1px solid var(--border);
      background: var(--secondary);
      color: var(--fg);
      padding: 6px 12px;
      border-radius: 10px;
      font-size: 12px;
      font-weight: 600;
      cursor: pointer;
      font-family: inherit;
      transition: all 0.14s ease;
    }
    .wb-btn:hover { border-color: var(--indigo); color: var(--indigo); }
    .wb-btn.white { background: var(--card); }
    .wb-btn.primary { background: var(--indigo); border-color: var(--indigo); color: #fff; }
    .wb-btn.primary:hover { opacity: 0.92; color: #fff; }
    .wb-btn:disabled { opacity: 0.42; cursor: not-allowed; }

    .wb-main {
      max-width: 1460px;
      margin: 0 auto;
      padding: 18px 20px 52px;
      display: flex;
      flex-direction: column;
      gap: 20px;
    }

    /* TOP WORKSPACE: Left Sticky Foldable Simulator + Right Playback & Stage Matrix */
    .wb-hero {
      display: grid;
      grid-template-columns: minmax(520px, 680px) minmax(420px, 1fr);
      gap: 20px;
      align-items: start;
    }
    @media (max-width: 1180px) {
      .wb-hero { grid-template-columns: 1fr; }
    }

    .sim-col {
      position: sticky;
      top: 70px;
      display: flex;
      flex-direction: column;
      gap: 10px;
    }
    @media (max-width: 1180px) {
      .sim-col { position: static; }
    }

    .sim-meta-bar {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 8px 12px;
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      font-size: 11.5px;
    }
    .sim-cmp-pill {
      font-weight: 700;
      color: var(--indigo);
    }
    .sim-spec-link {
      border: none;
      background: var(--indigo-soft);
      color: var(--indigo);
      font-weight: 700;
      font-size: 11px;
      padding: 4px 10px;
      border-radius: 8px;
      cursor: pointer;
      font-family: inherit;
    }
    .sim-spec-link:hover { background: rgba(79, 70, 229, 0.18); }

    .sim-viewport {
      width: 100%;
      aspect-ratio: 1024 / 721;
      position: relative;
      overflow: hidden;
      border-radius: 24px;
      box-shadow: 0 18px 46px rgba(15, 23, 42, 0.18);
      background: #23262c;
    }
    .sim-viewport .device-shell {
      position: absolute;
      top: 0;
      left: 0;
      transform-origin: top left;
      box-shadow: none !important;
    }

    .sim-quick-controls {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      padding: 2px 4px;
      font-size: 11.5px;
      color: var(--muted);
    }
    .sim-quick-controls label {
      display: inline-flex;
      align-items: center;
      gap: 5px;
      cursor: pointer;
    }
    .sim-quick-controls select {
      border: 1px solid var(--border);
      background: var(--card);
      color: var(--fg);
      border-radius: 7px;
      padding: 3px 8px;
      font-size: 11.5px;
      font-family: inherit;
    }

    /* Playback Controller Card (exact YOYOCall pattern) */
    .play-card {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 16px;
      padding: 15px 16px;
      box-shadow: 0 2px 8px rgba(15, 23, 42, 0.03);
      display: flex;
      flex-direction: column;
      gap: 12px;
    }
    .play-top {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
    }
    .play-tag {
      background: var(--indigo-soft);
      color: var(--indigo);
      font-size: 11px;
      font-weight: 700;
      padding: 3px 8px;
      border-radius: 7px;
    }
    .play-branch-name {
      font-size: 15px;
      font-weight: 800;
    }
    .play-stepper {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      background: #f8faff;
      border: 1px solid #e4e9f7;
      border-radius: 12px;
      padding: 10px 12px;
    }
    .play-step-info {
      flex: 1;
      text-align: center;
      min-width: 0;
    }
    .play-step-head {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      flex-wrap: wrap;
      justify-content: center;
      font-size: 13px;
      font-weight: 700;
    }
    .step-badge {
      background: var(--indigo);
      color: #fff;
      font-size: 11px;
      font-weight: 700;
      padding: 2px 8px;
      border-radius: 999px;
    }
    .cmp-chip {
      background: var(--amber-soft);
      color: var(--amber);
      font-size: 10.5px;
      font-weight: 700;
      padding: 2px 7px;
      border-radius: 6px;
    }
    .play-next-hint {
      font-size: 11.5px;
      color: var(--muted);
      margin-top: 4px;
    }

    .chain-head {
      display: flex;
      align-items: center;
      justify-content: space-between;
      font-size: 11px;
      color: var(--muted);
    }
    .chain-pills {
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
    }
    .chain-pill {
      border: 1px solid var(--border);
      background: var(--card);
      color: var(--fg);
      border-radius: 999px;
      padding: 5px 11px;
      font-size: 11.5px;
      font-weight: 600;
      cursor: pointer;
      font-family: inherit;
      transition: all 0.14s ease;
    }
    .chain-pill:hover { border-color: var(--indigo); color: var(--indigo); }
    .chain-pill.active {
      background: var(--indigo);
      border-color: var(--indigo);
      color: #fff;
    }
    .play-explain {
      background: var(--bg);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 9px 12px;
      font-size: 12px;
      line-height: 1.55;
      color: #334155;
    }
    .play-explain b { color: var(--fg); }

    /* 6-Stage x Launch Node Matrix (exact YOYOCall pattern) */
    .section-card {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 16px;
      padding: 16px 18px;
      box-shadow: 0 2px 8px rgba(15, 23, 42, 0.03);
      scroll-margin-top: 72px;
    }
    .section-title {
      margin: 0;
      font-size: 15px;
      font-weight: 800;
    }
    .section-sub {
      margin: 4px 0 0;
      font-size: 12px;
      color: var(--muted);
    }

    .matrix-grid {
      margin-top: 14px;
      display: grid;
      grid-template-columns: repeat(6, minmax(175px, 1fr));
      gap: 10px;
      overflow-x: auto;
      padding-bottom: 4px;
    }
    .stage-col {
      display: flex;
      flex-direction: column;
      gap: 8px;
    }
    .stage-col-head {
      font-size: 12.5px;
      font-weight: 800;
      color: var(--fg);
      padding-bottom: 6px;
      border-bottom: 2px solid #e6eaf4;
    }
    .node-card {
      text-align: left;
      width: 100%;
      border: 1px solid var(--border);
      background: var(--card);
      border-radius: 12px;
      padding: 10px 11px;
      cursor: pointer;
      font-family: inherit;
      transition: all 0.14s ease;
      display: flex;
      flex-direction: column;
      gap: 4px;
    }
    .node-card:hover {
      border-color: var(--indigo);
      box-shadow: 0 4px 12px rgba(79, 70, 229, 0.08);
    }
    .node-card.active {
      border-color: var(--indigo);
      background: #f5f6ff;
      box-shadow: 0 0 0 2px rgba(79, 70, 229, 0.18);
    }
    .node-kind {
      font-size: 10.5px;
      font-weight: 700;
      color: var(--indigo);
    }
    .node-kind.branch { color: #0284c7; }
    .node-kind.stop { color: var(--rose); }
    .node-title {
      font-size: 12.5px;
      font-weight: 800;
      color: var(--fg);
      line-height: 1.3;
    }
    .node-desc {
      font-size: 11px;
      line-height: 1.45;
      color: var(--muted);
    }
    .node-next {
      margin-top: 2px;
      font-size: 10.5px;
      font-weight: 600;
      color: var(--indigo);
    }

    /* Page & Component Catalog (Left: Current Mock, Right: Reference Screenshots + Gap Slot, Bottom: Editable Specs) */
    .catalog-head-card {
      display: flex;
      flex-direction: column;
      gap: 12px;
    }
    .catalog-top-row {
      display: flex;
      flex-wrap: wrap;
      align-items: flex-start;
      justify-content: space-between;
      gap: 10px;
    }
    .catalog-pills {
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
    }
    .page-entry {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 16px;
      padding: 16px 18px;
      display: flex;
      flex-direction: column;
      gap: 12px;
      scroll-margin-top: 74px;
    }
    .page-entry-head {
      display: flex;
      flex-wrap: wrap;
      align-items: flex-start;
      justify-content: space-between;
      gap: 8px;
    }
    .page-entry h3 {
      margin: 0;
      font-size: 14.5px;
      font-weight: 800;
    }
    .page-entry-sub {
      margin: 3px 0 0;
      font-size: 11.5px;
      color: var(--muted);
    }
    .page-compare-grid {
      display: grid;
      grid-template-columns: minmax(340px, 540px) minmax(300px, 1fr);
      gap: 18px;
      align-items: start;
    }
    @media (max-width: 980px) {
      .page-compare-grid { grid-template-columns: 1fr; }
    }
    .col-cap {
      font-size: 11.5px;
      font-weight: 800;
      margin-bottom: 8px;
      color: var(--fg);
      display: flex;
      align-items: center;
      gap: 6px;
    }
    .mock-thumb-box {
      width: 100%;
      aspect-ratio: 1024 / 721;
      position: relative;
      overflow: hidden;
      border-radius: 18px;
      background: #23262c;
      box-shadow: 0 8px 24px rgba(15, 23, 42, 0.12);
      cursor: pointer;
    }
    .mock-thumb-box .device-shell {
      position: absolute;
      top: 0;
      left: 0;
      transform-origin: top left;
      box-shadow: none !important;
      pointer-events: none;
    }

    .ref-gallery {
      display: flex;
      flex-wrap: wrap;
      gap: 12px;
      align-items: flex-start;
    }
    .ref-fig {
      margin: 0;
      max-width: 340px;
      display: flex;
      flex-direction: column;
      gap: 5px;
    }
    .ref-fig.small { max-width: 240px; }
    .ref-fig img {
      width: 100%;
      border-radius: 12px;
      border: 1px solid var(--border);
      background: #181c24;
      box-shadow: 0 4px 12px rgba(15, 23, 42, 0.08);
      display: block;
    }
    .ref-fig figcaption {
      font-size: 11px;
      color: var(--muted);
      line-height: 1.45;
    }
    .ref-missing {
      width: 100%;
      min-height: 180px;
      border: 1.5px dashed #cbd5e1;
      border-radius: 14px;
      background: #f8fafc;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      text-align: center;
      padding: 18px;
      gap: 6px;
      color: var(--muted);
      font-size: 12px;
    }
    .ref-missing-tag {
      font-size: 11px;
      font-weight: 700;
      color: var(--amber);
      background: var(--amber-soft);
      padding: 2px 9px;
      border-radius: 999px;
    }

    /* Collapsible Component Spec Editor (matching YOYOCall details block) */
    .spec-details {
      border: 1px solid var(--border);
      border-radius: 12px;
      background: var(--bg);
    }
    .spec-details summary {
      cursor: pointer;
      padding: 9px 12px;
      font-size: 11.5px;
      font-weight: 700;
      color: var(--fg);
      user-select: none;
    }
    .spec-body {
      padding: 0 12px 12px;
      display: flex;
      flex-direction: column;
      gap: 10px;
    }
    .spec-card {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 11px;
      padding: 11px 12px;
      display: flex;
      flex-direction: column;
      gap: 8px;
    }
    .spec-card.hot {
      border-color: var(--indigo);
      box-shadow: 0 0 0 2px rgba(79, 70, 229, 0.18);
    }
    .spec-card-head {
      display: flex;
      flex-wrap: wrap;
      align-items: flex-start;
      justify-content: space-between;
      gap: 8px;
    }
    .spec-fields {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
      gap: 8px;
    }
    .spec-fields label {
      display: flex;
      flex-direction: column;
      gap: 4px;
      font-size: 11px;
      font-weight: 700;
      color: var(--muted);
    }
    .spec-fields input {
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 6px 9px;
      font-size: 12px;
      color: var(--fg);
      background: var(--bg);
      font-family: inherit;
    }

    /* ================= EMBEDDED DEVICE SIMULATOR CSS ================= */
    __DEVICE_CSS__
  </style>
</head>
<body>
  <header class="wb-header">
    <div class="wb-header-inner">
      <div class="wb-brand">
        <div class="wb-logo">YO</div>
        <div>
          <h1>飞书云文档 × YOYO 阔折编辑 · 分阶段交互工作台</h1>
          <p>参考 YOYOCall 评审方式：点一个阶段节点就从那里往后走（支持 ← / → 翻步）；参考截图与缺失标注在「页面与组件」里与对应页面并排对照。</p>
        </div>
      </div>
      <div class="wb-nav-btns">
        <button type="button" class="wb-btn" onclick="document.getElementById('stage-matrix').scrollIntoView({behavior:'smooth',block:'start'})">阶段图谱 (6×15)</button>
        <button type="button" class="wb-btn" onclick="document.getElementById('page-catalog').scrollIntoView({behavior:'smooth',block:'start'})">页面与组件对照</button>
        <button type="button" class="wb-btn white" onclick="WB.resetAll()">↺ 重置演示</button>
      </div>
    </div>
  </header>

  <main class="wb-main">
    <!-- TOP INTERACTIVE WORKSPACE -->
    <section class="wb-hero">
      <!-- LEFT: LIVE FOLDABLE SIMULATOR -->
      <div class="sim-col">
        <div class="sim-meta-bar">
          <div>
            <span style="color:var(--muted);">当前画面模块：</span>
            <span id="activeCmpLabel" class="sim-cmp-pill">CMP-01 · 伴随态空白页</span>
          </div>
          <button type="button" class="sim-spec-link" onclick="WB.jumpToCurrentSpec()">🧩 查看/改规格 →</button>
        </div>

        <div id="simViewport" class="sim-viewport">
          <div id="mainShell" class="device-shell mode-normal"></div>
        </div>

        <div class="sim-quick-controls">
          <div style="display:flex;gap:12px;flex-wrap:wrap;align-items:center;">
            <label>文档场景
              <select id="sceneSelect">
                <option value="budget">季度项目资源计划（中文）</option>
                <option value="aurora_cn">晨星项目方案（含高亮块 + 表格）</option>
                <option value="aurora_en">Aurora Project Proposal（英文）</option>
              </select>
            </label>
            <label><input id="toggleRail" type="checkbox" checked /> 飞书左侧应用栏</label>
            <label><input id="toggleOutline" type="checkbox" checked /> 飞书文档目录</label>
          </div>
          <span>点击画布内 <b>执行中 ⌄ / 已完成 ⌄</b> 可展开过程明细 · 按住飞书页右下角<b>彩色弧条</b>左右拖动可调分屏宽度</span>
        </div>
      </div>

      <!-- RIGHT: SINGLE-NODE PLAYBACK CONTROLLER -->
      <div style="display:flex;flex-direction:column;gap:14px;">
        <div class="play-card">
          <div class="play-top">
            <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;">
              <span class="play-tag">单节点起播</span>
              <span id="playNodeTitle" class="play-branch-name">1.1 不圈选 · 白色空白伴随页</span>
            </div>
            <div style="display:flex;gap:6px;">
              <button type="button" class="wb-btn white" onclick="WB.startNode('n1_direct')">分支 A · 不圈选</button>
              <button type="button" class="wb-btn white" onclick="WB.startNode('n2_text_sel')">分支 B · 划选文字</button>
              <button type="button" class="wb-btn white" onclick="WB.startNode('n2_lasso')">分支 C · 圈选区域</button>
            </div>
          </div>

          <div class="play-stepper">
            <button id="btnPrev" type="button" class="wb-btn white" onclick="WB.prev()">◀ 上一步</button>
            <div class="play-step-info">
              <div class="play-step-head">
                <span id="stepCounter" class="step-badge">步骤 1 / 6</span>
                <span id="stepTitle">A1 · 白色空白伴随页</span>
                <span id="stepCmp" class="cmp-chip">CMP-02</span>
              </div>
              <div id="stepNextHint" class="play-next-hint">下一步：输入框键入「把第一段改成表格」（未发送）</div>
            </div>
            <button id="btnNext" type="button" class="wb-btn primary" onclick="WB.next()">下一步 ▶</button>
          </div>

          <div>
            <div class="chain-head">
              <span>📍 当前路径节点流转链（点任意节点直达该状态，并继续往后推进）</span>
              <span>支持键盘 ← / → 键单步控制</span>
            </div>
            <div id="chainPills" class="chain-pills" style="margin-top:8px;"></div>
          </div>

          <div id="stepExplain" class="play-explain"></div>
        </div>

        <!-- Quick Branch Summary Strip -->
        <div class="section-card" style="padding:13px 15px;">
          <div style="font-size:12.5px;font-weight:800;margin-bottom:6px;">三条编辑输入分支核心差异（同一任务：把第一段改成表格）</div>
          <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:8px;font-size:11.5px;line-height:1.5;color:var(--muted);">
            <div style="padding:8px 10px;border-radius:10px;background:var(--bg);border:1px solid var(--border);">
              <b style="color:var(--blue);">分支 A · 不圈选</b><br/>全程白页无定帧；直接输入发送，无引用卡/缩略图；确认后左侧直接更新表格（无「页面内容已更新」提示条）。
            </div>
            <div style="padding:8px 10px;border-radius:10px;background:var(--bg);border:1px solid var(--border);">
              <b style="color:var(--indigo);">分支 B · 划选文字</b><br/>灰膜定帧 + 蓝水滴把手 + 发前文字引用条；点击发送后选区立即消失，回到无选中定帧态（对齐 R5）；写回后退定帧更新表格。
            </div>
            <div style="padding:8px 10px;border-radius:10px;background:var(--bg);border:1px solid var(--border);">
              <b style="color:#7c3aed;">分支 C · 圈选区域/图片</b><br/>灰膜定帧 + 8 控点微光白框 + 发前玻璃预览框(带×)；点击发送后框选立即消失，回到无选中定帧态（对齐 R5）；写回后退定帧更新表格。
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- MIDDLE: 6-STAGE x LAUNCH NODE MATRIX (exact YOYOCall layout) -->
    <section id="stage-matrix" class="section-card">
      <h2 class="section-title">阶段 × 启动节点</h2>
      <p class="section-sub">六个阶段、15 个起点并排陈列。点一个节点，上方阔折模拟器就从那里开始，后面的步骤沿着对应分支接着走。</p>
      <div id="matrixGrid" class="matrix-grid"></div>
    </section>

    <!-- BOTTOM: PAGE & COMPONENT CATALOG (Left: Current Mock, Right: Reference Screenshots & Missing Gaps, Bottom: Editable Specs) -->
    <section id="page-catalog" style="display:flex;flex-direction:column;gap:14px;"></section>
  </main>

  <script>
    const ASSETS = __ASSETS_JSON__;
    const REFS = __REFS_JSON__;

    __SVG_AND_SCENES__

    // ================= COMPONENT SPECS (Editable & synced to localStorage like YOYOCall) =================
    const SPEC_KEY = "feishu-yoyo-wb-specs-v4";
    const SPEC_DEFAULTS = {
      "CMP-01": { statusTime: "02:14 11月11日周三", battery: "100" },
      "CMP-02": { holdSpeak: "按住说话", queryDirect: "把第一段改成表格", queryText: "把这段改成表格", queryLasso: "把框选内容改成表格" },
      "CMP-03": { understanding: "正在理解任务", execLabel: "执行中", execLineDoc: "正在读取飞书文档技能", execLineImg: "正在识别截图并读取文档技能", doneLabel: "已完成" },
      "CMP-04": { hintPill: "试试圈选文字或物体", scanPill: "识别屏幕" },
      "CMP-05": { confirmAsk: "要按这版表格替换原文档第一段吗？", confirmReply: "好的，写入文档", disclaimer: "YOYO 是AI，其回答未必正确无误" },
      "CMP-06": { doneReceipt: "已将原文档第一段替换为预算分配表，并自动保存。" },
      "CMP-07": { cancelReply: "取消，先不改", cancelOutcome: "已取消本次写入，原文档内容保持不变。" },
      "CMP-08": {
        greeting: "下午好，喝杯咖啡~ ☕",
        heroMeta: "今日日程 · 飞书会议",
        heroStart: "15:00",
        heroStartSub: "项目资源评审会",
        heroEnd: "16:00",
        heroEndSub: "会议室 A302",
        heroFoot: "15 分钟后开始 · 6 人参会",
        heroCta: "一键入会",
        sectionTitle: "其他功能",
        rec1: "把第一段预算内容改成表格，并补充各项占比",
        rec2: "快速总结当前文档要点，标出待确认事项",
        rec3: "根据交付说明创建评审日程，并提醒负责人"
      }
    };

    const SPEC_META = [
      { id: "CMP-01", name: "整屏顶部状态栏", where: "整屏左上时间 + 整屏右上 Wi-Fi(双向三角) / 4G / 5G / 实心胶囊电量", fields: [["statusTime", "左上时间日期"], ["battery", "右上胶囊电量数字"]] },
      { id: "CMP-08", name: "阶段一 · YOYO 伴随推荐卡片", where: "阶段 1（A1 / B1 / C1）右侧对话页：问候语 + 日程/生活主卡 + 「其他功能」综合推荐（编辑只是其中之一，另含总结、建日程等，对齐 R2）", fields: [["greeting", "顶部问候语"], ["heroMeta", "主卡来源标签"], ["heroStart", "主卡左侧时间"], ["heroStartSub", "主卡左侧副标题"], ["heroEnd", "主卡右侧时间"], ["heroEndSub", "主卡右侧副标题"], ["heroFoot", "主卡底部提示"], ["heroCta", "主卡白色按钮"], ["sectionTitle", "推荐区小标题"], ["rec1", "推荐 1（文档编辑）"], ["rec2", "推荐 2（阅读总结）"], ["rec3", "推荐 3（创建日程）"]] },
      { id: "CMP-02", name: "统一玻璃输入框（透明左钮）", where: "全流程统一 54px 玻璃胶囊，左钮恒透明，右钮按空闲/待发/生成切换 ⌨ / ↑ / ■", fields: [["holdSpeak", "语音占位文案"], ["queryDirect", "分支 A 提示词"], ["queryText", "分支 B 提示词"], ["queryLasso", "分支 C 提示词"]] },
      { id: "CMP-03", name: "三段就地执行态（理解/执行中/已完成）", where: "同一位置原地切换：正在理解任务 → 执行中⌄+虚线+单行进度 → 已完成⌄+虚线", fields: [["understanding", "状态 1 文案"], ["execLabel", "状态 2 标题"], ["execLineDoc", "文本分支进度行"], ["execLineImg", "圈选分支进度行"], ["doneLabel", "状态 3 标题"]] },
      { id: "CMP-04", name: "定帧页提示与快捷胶囊（无选中定帧态）", where: "进入定帧未选区，以及划字/圈选发送后选区消失时：左侧顶部渐变胶囊 + 底部快捷排 + 右侧「识别屏幕」", fields: [["hintPill", "顶部渐变提示"], ["scanPill", "右侧扫描胶囊"]] },
      { id: "CMP-05", name: "方案确认追问与回复底栏 4 按钮", where: "所有完成回复底部（说明文字 + 4 个 MagicOS 方圆钮）", fields: [["confirmAsk", "二次确认追问"], ["confirmReply", "用户确认口令"], ["disclaimer", "底部免责说明"]] },
      { id: "CMP-06", name: "写回完成与对话回执（无文档刷新轻提示）", where: "确认写入后，左侧直接变为原生表格（当前演示不含「页面内容已更新」提示条），右侧保留完成回执", fields: [["doneReceipt", "写入完成回执"]] },
      { id: "CMP-07", name: "取消写入分支", where: "确认环节选择不写入，原文档保持不变", fields: [["cancelReply", "用户取消口令"], ["cancelOutcome", "已取消回复"]] }
    ];

    // ================= 6 STAGES x 15 LAUNCH NODES =================
    const STAGES = [
      { id: 1, name: "阶段 1 · 唤起入口" },
      { id: 2, name: "阶段 2 · 选区与输入" },
      { id: 3, name: "阶段 3 · 发送与执行" },
      { id: 4, name: "阶段 4 · 方案与确认" },
      { id: 5, name: "阶段 5 · 写回与更新" },
      { id: 6, name: "阶段 6 · 追问与取消" }
    ];

    const NODES = [
      // Stage 1
      { id: "n1_direct", stage: 1, kind: "main", cmp: "CMP-08", state: "A1", title: "1.1 白色伴随态（含综合推荐卡）", desc: "飞书白页 + 右侧日程主卡与「其他功能」（含编辑/总结/建日程），无定帧灰膜。", next: "点选编辑或键入提示词", path: ["A1", "A2", "A3", "A4", "A5", "A6", "A7"] },
      { id: "n1_frozen", stage: 1, kind: "branch", cmp: "CMP-04", state: "B1", title: "1.2 进入定帧问屏（含综合推荐卡）", desc: "灰膜定帧 + 顶部「试试圈选文字或物体」+ 右侧日程主卡、其他功能与「识别屏幕」（对齐 R2）。", next: "划选文字或圈选区域", path: ["B1", "B2", "B3", "B4", "B5", "B6"] },
      // Stage 2
      { id: "n2_direct_type", stage: 2, kind: "main", cmp: "CMP-02", state: "A2", title: "2.1 不圈选 · 键入未发送", desc: "提示词「把第一段改成表格」留在输入框（带光标 + ↑），对话区保持空白。", next: "发送进入理解态", path: ["A1", "A2", "A3", "A4", "A5", "A6", "A7"] },
      { id: "n2_text_sel", stage: 2, kind: "branch", cmp: "CMP-02", state: "B2", title: "2.2 划选文字 · 文字引用条", desc: "白矩形挖洞 + 蓝水滴把手 + 工具条；右侧挂出文字引用条 + 键入未发送。", next: "发送后选区消失", path: ["B1", "B2", "B3", "B4", "B5", "B6"] },
      { id: "n2_lasso", stage: 2, kind: "branch", cmp: "CMP-02", state: "C2", title: "2.3 圈选区域 · 缩略图预览", desc: "8 控点微光白框 + 两排胶囊；右侧透明玻璃预览框(带×) + 键入未发送。", next: "发送后框选消失", path: ["C1", "C2", "C3", "C4", "C5", "C6"] },
      // Stage 3
      { id: "n3_understand", stage: 3, kind: "main", cmp: "CMP-03", state: "A3", title: "3.1 状态 1：正在理解任务", desc: "点击发送后上屏 query 气泡，下方纯单行「正在理解任务」，右钮切为 ■ 停止。", next: "就地切执行中", path: ["A1", "A2", "A3", "A4", "A5", "A6", "A7"] },
      { id: "n3_exec_doc", stage: 3, kind: "main", cmp: "CMP-03", state: "A4", title: "3.2 状态 2：执行中 ⌄", desc: "就地切「执行中 ⌄」+ 虚线 + 单行「正在读取飞书文档技能 >」（点 ⌄ 展开）。", next: "流式输出 3 列表格", path: ["A1", "A2", "A3", "A4", "A5", "A6", "A7"] },
      { id: "n3_exec_img", stage: 3, kind: "branch", cmp: "CMP-03", state: "C4", title: "3.3 圈选截图执行中（选区已消失）", desc: "发送后左侧框选立即消失回无选中定帧态；右侧携局部截图显示「正在识别截图并读取文档技能 >」。", next: "流式输出待确认", path: ["C1", "C2", "C3", "C4", "C5", "C6"] },
      // Stage 4
      { id: "n4_direct_done", stage: 4, kind: "main", cmp: "CMP-05", state: "A5", title: "4.1 不圈选 · 已完成 ⌄ 确认", desc: "就地切「已完成 ⌄」+ 虚线 + 3 列预算表 + 确认追问 + 新版 4 钮。", next: "原地写回表格", path: ["A1", "A2", "A3", "A4", "A5", "A6", "A7"] },
      { id: "n4_text_done", stage: 4, kind: "branch", cmp: "CMP-05", state: "B5", title: "4.2 划字发后 · 无选中定帧待确认", desc: "左侧保持无选中灰膜定帧态（对齐 R5）；右侧展示文字引用卡、表格、确认追问与「识别屏幕」。", next: "确认并退定帧", path: ["B1", "B2", "B3", "B4", "B5", "B6"] },
      { id: "n4_lasso_done", stage: 4, kind: "branch", cmp: "CMP-05", state: "C5", title: "4.3 圈选发后 · 无选中定帧待确认", desc: "左侧保持无选中灰膜定帧态（对齐 R5）；右侧展示局部截图、表格、确认追问与「识别屏幕」。", next: "确认并退定帧", path: ["C1", "C2", "C3", "C4", "C5", "C6"] },
      // Stage 5
      { id: "n5_direct_write", stage: 5, kind: "main", cmp: "CMP-06", state: "A6", title: "5.1 不圈选 · 原地直接更新表格", desc: "同一对话上滚保留确认句，确认后左侧第一段直接变为原生表格（无「页面内容已更新」提示条）。", next: "继续追问或撤回", path: ["A1", "A2", "A3", "A4", "A5", "A6", "A7"] },
      { id: "n5_frozen_write", stage: 5, kind: "branch", cmp: "CMP-06", state: "C6", title: "5.2 定帧确认 · 退定帧更新表格", desc: "确认写入后退出灰膜定帧恢复白页与 YOYO 球，左侧直接更新为原生表格（无提示条）。", next: "继续追问或撤回", path: ["C1", "C2", "C3", "C4", "C5", "C6"] },
      // Stage 6
      { id: "n6_followup", stage: 6, kind: "main", cmp: "CMP-06", state: "A7", title: "6.1 多轮追问补充「用途说明」", desc: "在同一对话中继续追问补充用途列，飞书表格实时扩为 4 列完整表。", next: "完成多轮闭环", path: ["A1", "A2", "A3", "A4", "A5", "A6", "A7"] },
      { id: "n6_cancel", stage: 6, kind: "stop", cmp: "CMP-07", state: "X6", title: "6.2 取消写入 · 保留原文", desc: "回复「取消，先不改」，左侧飞书文档保持原文不变，右侧记录已取消。", next: "重新发起编辑", path: ["A1", "A2", "A3", "A4", "A5", "X6"] }
    ];

    const STEP_META = {
      A1: { title: "A1 · 不圈选 · 伴随初始页（含综合推荐卡）", cmp: "CMP-08", desc: "刚打开伴随态：左侧飞书云文档正常浏览，右侧为 MagicOS 伴随首页（今日日程主卡 + 「其他功能」含文档编辑、要点总结、创建日程），编辑只是其中一种推荐操作。" },
      A2: { title: "A2 · 不圈选 · 输入框键入未发送", cmp: "CMP-02", desc: "用户在底部统一输入框键入「把第一段改成表格」（带输入光标），右钮切为 ↑ 发送圆钮；此时对话区仍为空白，尚未上屏气泡。" },
      A3: { title: "A3 · 不圈选 · 状态 1 正在理解任务", cmp: "CMP-03", desc: "点击发送后首次上屏用户气泡（无引用卡/缩略图），下方显示纯单行「正在理解任务」，右钮切为 ■ 停止生成。" },
      A4: { title: "A4 · 不圈选 · 状态 2 执行中 ⌄", cmp: "CMP-03", desc: "同一位置就地切为「执行中 ⌄」+ 横向虚线 + 当前单行进度「正在读取飞书文档技能 >」，过程不全部摊开；点击 ⌄ 可展开查看过程明细。" },
      A5: { title: "A5 · 不圈选 · 状态 3 已完成 ⌄ 确认", cmp: "CMP-05", desc: "就地切为「已完成 ⌄」+ 虚线 + 流式呈现 3 列预算表 + 二次确认追问 + 新版说明与 4 个圆润方圆钮，左侧文档尚未写入。" },
      A6: { title: "A6 · 不圈选 · 确认写入直接更新", cmp: "CMP-06", desc: "同一对话向上滚动保留确认追问，用户确认后无需退出定帧，左侧飞书文档第一段原地替换为原生 3 列表格（当前演示不含「页面内容已更新」轻提示）。" },
      A7: { title: "A7 · 多轮继续追问 · 扩为 4 列详细表", cmp: "CMP-06", desc: "继续在同一对话内追问补充每项预算用途，飞书原生表格无缝更新为 4 列详细表，保留完整历史上下文。" },
      X6: { title: "X6 · 取消写入 · 保留原文不变", cmp: "CMP-07", desc: "用户在确认阶段回复「取消，先不改」，右侧记录已取消本次写入，左侧飞书文档第一段保持原文不变。" },

      B1: { title: "B1 · 定帧问屏 · 进入定帧页（对话前）", cmp: "CMP-08", desc: "对齐 R2：左侧柔和灰膜（无粗蓝框）+ 顶部渐变胶囊「试试圈选文字或物体」+ 底部快捷胶囊排；右侧「AI 伴随中」+ 日程主卡 +「其他功能」（编辑/总结/建日程）+「识别屏幕」。" },
      B2: { title: "B2 · 划选文字 · 文字引用条 + 键入未发送", cmp: "CMP-02", desc: "左侧划选第一段呈白色矩形挖洞 + 蓝水滴把手 +「AI解读 复制 全选 翻译 分享 搜索」；右侧输入框上方挂出文字引用条 + 键入「把这段改成表格」与 ↑ 发送。" },
      B3: { title: "B3 · 划选文字 · 发后选区消失 + 正在理解任务", cmp: "CMP-03", desc: "点击发送后左侧划字选区立即消失，回到无选中的灰色定帧态（顶部「试试圈选文字或物体」+ 底部快捷胶囊，对齐 R5）；右侧上屏灰底文字引用卡 + 用户气泡 + 单行「正在理解任务」。" },
      B4: { title: "B4 · 划选文字 · 状态 2 执行中 ⌄", cmp: "CMP-03", desc: "左侧保持无选中灰膜定帧态；右侧保留灰底文字引用卡与气泡，下方就地切为「执行中 ⌄」+ 虚线 + 单行「正在读取飞书文档技能 >」。" },
      B5: { title: "B5 · 划选文字 · 状态 3 已完成 ⌄ 待确认", cmp: "CMP-05", desc: "对齐 R5：左侧保持无选中灰膜定帧态（无蓝水滴选区）；右侧保留文字引用卡，切为「已完成 ⌄」+ 3 列预算表 + 确认追问 + 新版 4 钮 +「识别屏幕」。" },
      B6: { title: "B6 · 划选文字 · 确认写入并退出定帧", cmp: "CMP-06", desc: "同一对话上滚保留确认句，确认写入后退出灰膜定帧恢复白页与 YOYO 3D 球，左侧更新为原生表格（无「页面内容已更新」轻提示）。" },

      C1: { title: "C1 · 定帧问屏 · 进入定帧页（对话前）", cmp: "CMP-08", desc: "对齐 R2：进入定帧问屏，左侧柔和灰膜 + 顶部渐变胶囊 + 底部快捷胶囊排；右侧「AI 伴随中」+ 日程主卡 +「其他功能」（编辑/总结/建日程）+「识别屏幕」。" },
      C2: { title: "C2 · 圈选区域 · 玻璃缩略图预览 + 键入未发送", cmp: "CMP-02", desc: "左侧 8 控点微光白框框选区域 + 两排胶囊（问 YOYO 保存 分享 / 选文本）；右侧透明玻璃预览框内含带 × 局部截图 + 输入框键入「把框选内容改成表格」与 ↑。" },
      C3: { title: "C3 · 圈选区域 · 发后框选消失 + 正在理解任务", cmp: "CMP-03", desc: "点击发送后左侧 8 控点白框与两排胶囊立即消失，回到无选中的灰色定帧态（对齐 R5）；右侧上屏右对齐圆角局部截图（无 ×）+ 用户气泡 + 单行「正在理解任务」。" },
      C4: { title: "C4 · 圈选区域 · 状态 2 执行中 ⌄", cmp: "CMP-03", desc: "左侧保持无选中灰膜定帧态；右侧保留局部截图与气泡，下方就地切为「执行中 ⌄」+ 虚线 + 单行「正在识别截图并读取文档技能 >」。" },
      C5: { title: "C5 · 圈选区域 · 状态 3 已完成 ⌄ 待确认", cmp: "CMP-05", desc: "左侧保持无选中灰膜定帧态（对齐 R5，无 8 控点白框）；右侧保留右对齐局部截图，切为「已完成 ⌄」+ 3 列预算表 + 确认追问 + 新版 4 钮 +「识别屏幕」。" },
      C6: { title: "C6 · 圈选区域 · 确认写入并退出定帧", cmp: "CMP-06", desc: "同一对话上滚保留确认句，确认写入后退出灰膜定帧恢复白页与 YOYO 3D 球，左侧更新为原生表格（无「页面内容已更新」轻提示）。" }
    };

    // ================= PAGE & COMPONENT CATALOG (Left: Mock, Right: Real Refs + Missing Gaps) =================
    const PAGES = [
      {
        id: "p_blank", state: "A1", name: "白色伴随态 · 初始推荐页（分支 A）",
        when: "阶段 1 主线：刚唤起伴随态，右侧展示日程主卡与「其他功能」（编辑只是其中之一，另含总结/建日程），全程无定帧页",
        components: ["CMP-08", "CMP-01", "CMP-02"],
        refs: [] // Explicitly marks missing P0 reference for white initial state!
      },
      {
        id: "p_typing", state: "A2", name: "不圈选 · 输入框键入未发送（分支 A）",
        when: "阶段 2 主线：提示词停留在输入框中（带光标与 ↑ 发送钮），右侧对话区保持空白",
        components: ["CMP-02"],
        refs: [{ key: "E1", small: true, note: "E1 局部特写：高通透玻璃胶囊 + 透明无底圆左钮" }]
      },
      {
        id: "p_understand", state: "A3", name: "状态 1 · 正在理解任务",
        when: "阶段 3 主线：点击发送后上屏 query 气泡，先进入纯单行「正在理解任务」+ 停止钮",
        components: ["CMP-03", "CMP-02"],
        refs: [
          { key: "R6", note: "R6 整页参考：白色正常态 + 柔和边缘光晕 + 正在理解任务" },
          { key: "E4", small: true, note: "E4 局部特写：纯单行「正在理解任务」（无箭头、无虚线）" }
        ]
      },
      {
        id: "p_executing", state: "A4", name: "状态 2 · 执行中 ⌄ + 虚线 + 单行进度",
        when: "阶段 3 主线：就地切换「执行中 ⌄」+ 横向虚线 + 单行进度（过程不摊开，点 ⌄ 展开）",
        components: ["CMP-03"],
        refs: [{ key: "E5", small: true, note: "E5 局部特写：「执行中 ⌄」+ 横向虚线 + 当前单行进度 >" }]
      },
      {
        id: "p_done_direct", state: "A5", name: "状态 3 · 已完成 ⌄ + 方案预览与底部 4 钮（分支 A）",
        when: "阶段 4 主线：就地切「已完成 ⌄」+ 虚线 + 表格方案 + 确认追问 + 新版 4 个方圆钮",
        components: ["CMP-03", "CMP-05", "CMP-01"],
        refs: [
          { key: "R1", note: "R1 整页参考：白色伴随态对话完成页" },
          { key: "E6", small: true, note: "E6 局部特写：「已完成 ⌄」+ 虚线 + 结果与底部 4 按钮" },
          { key: "E3", small: true, note: "E3 局部特写：回复底部说明与 4 个圆润方圆按钮" },
          { key: "E2", small: true, note: "E2 局部特写：整屏右上角 Wi-Fi(双三角) + 4G/5G + 100 电池" },
          { key: "E7", small: true, note: "E7 局部特写：飞书页右下角青蓝→淡紫粉拖拽条（按住左右拖可调分屏宽度）" }
        ]
      },
      {
        id: "p_frozen_idle", state: "B1", name: "定帧页 · 对话前（含综合推荐卡，分支 B / C 共用入口）",
        when: "阶段 1 分支：灰膜定帧 + 顶部渐变「试试圈选文字或物体」+ 右侧日程主卡与「其他功能」（编辑/总结/建日程）+「识别屏幕」",
        components: ["CMP-08", "CMP-04", "CMP-01"],
        refs: [
          { key: "R2", note: "R2 整页参考：定帧页对话前推荐卡片样式（编辑只是其中之一，另含日程主卡与总结/建日程，忽略橙线）" }
        ]
      },
      {
        id: "p_text_pre", state: "B2", name: "定帧 · 划选文字 · 发消息前（分支 B）",
        when: "阶段 2 分支 B：白矩形挖洞 + 蓝水滴把手 +「AI解读 复制 全选 翻译 分享 搜索」，右侧挂出文字引用条 + 键入未发送",
        components: ["CMP-02"],
        refs: [{ key: "R3", note: "R3 整页参考：划字水滴选区视觉参考（发消息后选区即消失回 R5 无选中定帧态）" }]
      },
      {
        id: "p_text_post", state: "B5", name: "定帧 · 划选文字 · 发消息后（选区消失回无选中定帧态）",
        when: "阶段 3–4 分支 B：点击发送后左侧划字选区消失，恢复无选中的灰膜定帧页（顶渐变提示 + 底部快捷胶囊）；右侧展示灰底文字引用卡与回复",
        components: ["CMP-04", "CMP-03", "CMP-05"],
        refs: [{ key: "R5", note: "R5 整页参考：定帧页对话后（左侧无选中状态 + 顶部渐变胶囊 + 底部快捷胶囊 + 右侧识别屏幕）" }]
      },
      {
        id: "p_lasso_pre", state: "C2", name: "定帧 · 圈选区域 · 发消息前（分支 C）",
        when: "阶段 2 分支 C：8 控点微光白框 + 两排胶囊（问 YOYO 保存 分享 / 选文本）；右侧透明玻璃预览框(带 ×) + 键入未发送",
        components: ["CMP-02"],
        refs: [
          { key: "R7", note: "R7 整页参考：圈选后发消息前（8 控点框 + 两排胶囊 + 玻璃预览框 + ↑发送）" },
          { key: "R4", note: "R4 真机参考：8 控点白色取景框与局部截图缩略图实拍" }
        ]
      },
      {
        id: "p_lasso_post", state: "C5", name: "定帧 · 圈选区域 · 发消息后（选区消失回无选中定帧态）",
        when: "阶段 3–4 分支 C：点击发送后左侧 8 控点白框与两排胶囊消失，恢复无选中的灰膜定帧页；右侧保留右对齐局部截图 + 三段执行态 + 表格确认",
        components: ["CMP-04", "CMP-03", "CMP-05"],
        refs: [
          { key: "R5", note: "R5 整页参考：发消息后左侧选区消失，回到无选中灰膜定帧态" },
          { key: "R8", note: "R8 右栏布局参考：右对齐局部截图缩略图（无 ×）+ 回复与 4 钮（左侧已按最新结论改为无选中态）" }
        ]
      },
      {
        id: "p_writeback", state: "C6", name: "确认写入 · 退出定帧并更新飞书表格",
        when: "阶段 5：确认写入后退出定帧恢复白页，左侧直接更新为原生表格（当前演示不含「页面内容已更新」轻提示），右侧连续上滚保留回执",
        components: ["CMP-06"],
        refs: [] // Missing real-device screenshot for post-writeback transition!
      },
      {
        id: "p_cancel", state: "X6", name: "取消写入 / 撤回分支",
        when: "阶段 6 分支：用户取消写入，左侧文档保持原文不变",
        components: ["CMP-07"],
        refs: [] // Missing real-device screenshot for cancel/undo branch!
      }
    ];

    // ================= DEVICE RENDERER (Driven by live specs!) =================
    const WB = {
      specs: {},
      scene: "budget",
      showRail: true,
      showOutline: true,
      nodeId: "n1_direct",
      path: ["A1", "A2", "A3", "A4", "A5", "A6", "A7"],
      stepIdx: 0,

      loadSpecs() {
        let saved = {};
        try { saved = JSON.parse(localStorage.getItem(SPEC_KEY) || "{}"); } catch (e) {}
        this.specs = {};
        Object.keys(SPEC_DEFAULTS).forEach(k => {
          this.specs[k] = Object.assign({}, SPEC_DEFAULTS[k], saved[k] || {});
        });
      },
      spec(id, key) {
        return (this.specs[id] && this.specs[id][key]) ?? SPEC_DEFAULTS[id][key];
      },
      saveSpec(id, key, val) {
        this.specs[id][key] = val;
        localStorage.setItem(SPEC_KEY, JSON.stringify(this.specs));
        document.querySelectorAll(`input[data-spec="${id}"][data-key="${key}"]`).forEach(el => {
          if (el.value !== val) el.value = val;
        });
        this.renderSim();
        this.renderCatalogMocks();
      },
      resetSpecs() {
        localStorage.removeItem(SPEC_KEY);
        this.loadSpecs();
        this.renderAll();
      },
      resetAll() {
        this.nodeId = "n1_direct";
        this.path = NODES[0].path.slice();
        this.stepIdx = 0;
        this.renderAll();
      },
      startNode(nodeId) {
        const n = NODES.find(x => x.id === nodeId) || NODES[0];
        this.nodeId = n.id;
        this.path = n.path.slice();
        this.stepIdx = Math.max(0, this.path.indexOf(n.state));
        this.renderTop();
        this.renderMatrix();
      },
      jumpStep(idx) {
        this.stepIdx = Math.max(0, Math.min(this.path.length - 1, idx));
        this.renderTop();
        this.renderMatrix();
      },
      prev() { this.jumpStep(this.stepIdx - 1); },
      next() { this.jumpStep(this.stepIdx + 1); },
      previewStateInSim(stateId) {
        const matchNode = NODES.find(n => n.state === stateId) || NODES.find(n => n.path.includes(stateId)) || NODES[0];
        this.nodeId = matchNode.id;
        this.path = matchNode.path.slice();
        const idx = this.path.indexOf(stateId);
        this.stepIdx = idx >= 0 ? idx : 0;
        this.renderTop();
        this.renderMatrix();
        document.getElementById("simViewport").scrollIntoView({ behavior: "smooth", block: "center" });
      },
      jumpToCurrentSpec() {
        const st = this.path[this.stepIdx];
        const cmpId = (STEP_META[st] && STEP_META[st].cmp) || "CMP-01";
        this.renderCatalog(cmpId);
        const target = document.getElementById("cmp-" + cmpId);
        if (target) {
          const det = target.closest("details");
          if (det) det.open = true;
          target.scrollIntoView({ behavior: "smooth", block: "center" });
        }
      },
      shellClass(stateId) {
        const branch = stateId[0];
        const stage = Number(stateId.slice(1));
        const isFrozen = (branch === "B" || branch === "C") && stage >= 1 && stage <= 5;
        const isBText = branch === "B" && stage === 2;
        return `device-shell mode-${isFrozen ? "frozen" : "normal"}${isFrozen && !isBText ? " tl-nosel" : ""}`;
      },
      renderDeviceHTML(stateId, editable) {
        const s = SCENES[this.scene];
        const ed = editable ? 'contenteditable="true" spellcheck="false"' : '';
        const branch = stateId[0]; // A | B | C | X
        const stage = Number(stateId.slice(1));
        const isEn = this.scene === "aurora_en";
        const isFrozen = (branch === "B" || branch === "C") && stage >= 1 && stage <= 5;
        const isTextSel = branch === "B" && stage === 2;
        const isRegionLasso = branch === "C" && stage === 2;
        const showFrozenIdleChrome = isFrozen && !isTextSel && !isRegionLasso;
        const isUpdated3 = (branch === "A" || branch === "B" || branch === "C") && stage === 6;
        const isUpdated4 = branch === "A" && stage === 7;
        const isUpdatedDoc = isUpdated3 || isUpdated4;

        const q1 = branch === "B" ? this.spec("CMP-02", "queryText")
                 : branch === "C" ? this.spec("CMP-02", "queryLasso")
                 : this.spec("CMP-02", "queryDirect");
        const qConfirm = this.spec("CMP-05", "confirmReply");
        const holdSpeak = isEn ? "Hold to speak" : this.spec("CMP-02", "holdSpeak");
        const disclaimer = isEn ? s.frozen.disclaimer : this.spec("CMP-05", "disclaimer");

        const railItemsHTML = RAIL_KEYS.map((rk, idx) => `
          <div class="rail-item ${rk === "docs" ? "active" : ""}">
            <img src="${ASSETS["rail_" + rk]}" alt="" />
            <span>${s.railLabels[idx]}</span>
          </div>
        `).join("");

        const tbLeftHTML = this.showOutline
          ? `<img class="feishu-tb-left-img" src="${ASSETS.tb_left}" alt="" />`
          : `<div style="display:flex;align-items:center;"><img class="feishu-tb-left-img" src="${ASSETS.tb_left_no_toc}" alt="" />${SVG.tocGray}</div>`;

        const calloutHTML = s.callout ? `<div class="feishu-callout-box"><span>💡</span><div ${ed}>${s.callout}</div></div>` : "";
        const tableHTML = s.table ? `<table class="feishu-table"><thead><tr>${s.table[0].map(c => `<th>${c}</th>`).join("")}</tr></thead><tbody>${s.table.slice(1).map(r => `<tr>${r.map(c => `<td>${c}</td>`).join("")}</tr>`).join("")}</tbody></table>` : "";

        const voiceCapsule = (label, rightMode) => `
          <div class="yoyo-voice-capsule">
            <span class="voice-left-bare">${SVG.honorTouchSparkle}</span>
            ${rightMode === "send"
              ? `<span class="voice-typing-text" ${ed}>${label}<span class="voice-caret"></span></span><span class="voice-send-circle">${SVG.sendArrowUp}</span>`
              : `<span class="voice-center-label">${label}</span>${rightMode === "stop"
                  ? `<span class="voice-stop-circle">${SVG.stopSquare}</span>`
                  : `<span class="voice-kbd-bare">${SVG.keyboard}</span>`}`}
          </div>
        `;

        const feedbackRow = `
          <div class="yoyo-feedback-row">
            <span class="yoyo-sq-btn">${SVG.copyRects}</span>
            <span class="yoyo-sq-btn">${SVG.speakerMute}</span>
            <span class="yoyo-sq-btn">${SVG.thumbUp}</span>
            <span class="yoyo-sq-btn">${SVG.thumbDown}</span>
          </div>
        `;

        const execStatusBar = (label, logs, liveLine) => `
          <div class="yoyo-exec-block">
            <span class="yoyo-exec-toggle" data-exec-toggle="1"><span>${label}</span>${SVG.execChevDown}</span>
            <div class="yoyo-exec-drawer">${logs.map(l => `<div>· ${l}</div>`).join("")}</div>
            <div class="yoyo-exec-dash"></div>
            ${liveLine ? `<div class="yoyo-exec-live"><span>${liveLine}</span>${SVG.execChevRight}</div>` : ""}
          </div>
        `;

        const t1Logs = branch === "C"
          ? ["识别圈选区域截图内容", "读取飞书云文档编辑 Skill", "生成 3 列预算分配表方案"]
          : branch === "B"
            ? ["绑定划选原文片段", "读取飞书云文档编辑 Skill", "生成 3 列预算分配表方案"]
            : ["读取飞书云文档编辑 Skill", "定位《季度项目资源计划》第一段预算数据", "生成 3 列预算分配表方案"];
        const writeLogs = ["读取飞书云文档写入 Skill", "正在写入云文档第一段", "已同步保存云文档版本"];

        const table3Col = `
          <table class="yoyo-mini-table">
            <thead><tr><th>预算项</th><th>金额</th><th>占比</th></tr></thead>
            <tbody>
              <tr><td>研发</td><td>30 万元</td><td>60%</td></tr>
              <tr><td>运营</td><td>15 万元</td><td>30%</td></tr>
              <tr><td>预留</td><td>5 万元</td><td>10%</td></tr>
              <tr><td><b>合计</b></td><td><b>50 万元</b></td><td><b>100%</b></td></tr>
            </tbody>
          </table>`;

        const feishuTable3 = `
          <div class="feishu-updated-table-wrap">
            <table class="feishu-table">
              <thead><tr><th>预算项</th><th>预算金额</th><th>占比</th></tr></thead>
              <tbody>
                <tr><td>研发</td><td>30 万元</td><td>60%</td></tr>
                <tr><td>运营</td><td>15 万元</td><td>30%</td></tr>
                <tr><td>预留</td><td>5 万元</td><td>10%</td></tr>
                <tr><td><b>合计</b></td><td><b>50 万元</b></td><td><b>100%</b></td></tr>
              </tbody>
            </table>
          </div>`;

        const feishuTable4 = `
          <div class="feishu-updated-table-wrap">
            <table class="feishu-table">
              <thead><tr><th>预算项</th><th>预算金额</th><th>占比</th><th>用途说明</th></tr></thead>
              <tbody>
                <tr><td>研发</td><td>30 万元</td><td>60%</td><td>核心功能开发与测试</td></tr>
                <tr><td>运营</td><td>15 万元</td><td>30%</td><td>推广、用户维护及日常支持</td></tr>
                <tr><td>预留</td><td>5 万元</td><td>10%</td><td>应对临时需求与潜在风险</td></tr>
                <tr><td><b>合计</b></td><td><b>50 万元</b></td><td><b>100%</b></td><td>按月跟踪支出与执行进度</td></tr>
              </tbody>
            </table>
          </div>`;

        const sentContextHTML = branch === "B"
          ? `<div class="yoyo-quote-card">${SVG.quoteForward}<div ${ed}>${s.frozen.quoteText}</div></div>`
          : branch === "C"
            ? `<div class="yoyo-crop-thumb"><div class="ct-h">${s.h1}</div><div class="ct-p">${s.targetParagraph}</div></div>`
            : "";

        const preSendAttachHTML = branch === "B"
          ? `<div class="yoyo-draft-quote"><span class="yoyo-draft-quote-text">${SVG.quoteForward}<span>${s.frozen.quoteText}</span></span><span class="yoyo-draft-quote-x">×</span></div>`
          : branch === "C"
            ? `<div class="yoyo-attach-panel"><div class="yoyo-attach-thumb"><span class="yoyo-attach-del">×</span><div class="ct-h">${s.h1}</div><div class="ct-p">${s.targetParagraph}</div></div></div>`
            : "";

        const turn1Done = `
          ${sentContextHTML}
          <div class="yoyo-user-bubble" ${ed}>${q1}</div>
          ${execStatusBar(this.spec("CMP-03", "doneLabel"), t1Logs, "")}
          <div class="yoyo-prose" ${ed}>已将第一段整理为预算分配表：</div>
          ${table3Col}
          <div class="yoyo-confirm-line" ${ed}>${this.spec("CMP-05", "confirmAsk")}</div>
          <div class="yoyo-disclaimer">${disclaimer}</div>
          ${feedbackRow}
        `;

        const turn2Write = `
          <div class="yoyo-turn-sep"></div>
          <div class="yoyo-user-bubble" ${ed}>${qConfirm}</div>
          ${execStatusBar(this.spec("CMP-03", "doneLabel"), writeLogs, "")}
          <div class="yoyo-confirm-line" ${ed}>${this.spec("CMP-06", "doneReceipt")}</div>
          <div class="yoyo-diff-block" ${ed}>变更位置：预算与资源 · 第一段。已保留历史版本，随时可说「撤销刚才的修改」。</div>
          <div class="yoyo-disclaimer">${disclaimer}</div>
          ${feedbackRow}
        `;

        const turn3Followup = `
          <div class="yoyo-turn-sep"></div>
          <div class="yoyo-user-bubble" ${ed}>补充每项预算用途</div>
          ${execStatusBar(this.spec("CMP-03", "doneLabel"), ["读取当前 3 列表格", "补充「用途说明」列并写回飞书文档"], "")}
          <div class="yoyo-confirm-line" ${ed}>已为表格追加「用途说明」列并同步保存到文档。</div>
          <div class="yoyo-disclaimer">${disclaimer}</div>
          ${feedbackRow}
        `;

        const turnCancel = `
          <div class="yoyo-turn-sep"></div>
          <div class="yoyo-user-bubble" ${ed}>${this.spec("CMP-07", "cancelReply")}</div>
          <div class="yoyo-prose" ${ed}>${this.spec("CMP-07", "cancelOutcome")}</div>
          <div class="yoyo-disclaimer">${disclaimer}</div>
          ${feedbackRow}
        `;

        const headerHTML = isFrozen
          ? `<div class="yoyo-header"><div class="yoyo-brand" style="font-size:18px;font-weight:700;">${s.frozen.headerTitle}</div><span class="glass-circle-close">${SVG.closeX}</span></div>`
          : `<div class="yoyo-header"><div class="yoyo-brand"><img class="yoyo-orb-img" src="${ASSETS.yoyo_orb}" alt="YOYO" /><span>YOYO</span></div><span class="glass-circle-close">${SVG.closeX}</span></div>`;

        let bodyClass = "yoyo-body", bodyHTML = "", footerHTML = "";
        if (branch === "X") {
          bodyClass = "yoyo-body scrolled";
          bodyHTML = turn1Done + turnCancel;
          footerHTML = voiceCapsule(holdSpeak, "kbd");
        } else if (stage === 1) {
          const recGreeting = isEn ? "Good afternoon, grab a coffee~ ☕" : this.spec("CMP-08", "greeting");
          const recMeta = isEn ? "Today · Feishu Meeting" : this.spec("CMP-08", "heroMeta");
          const recStartLbl = isEn ? "Start" : "开始";
          const recEndLbl = isEn ? "End" : "结束";
          const recStartVal = this.spec("CMP-08", "heroStart");
          const recStartSub = isEn ? "Resource Review" : this.spec("CMP-08", "heroStartSub");
          const recEndVal = this.spec("CMP-08", "heroEnd");
          const recEndSub = isEn ? "Room A302" : this.spec("CMP-08", "heroEndSub");
          const recFoot = isEn ? "Starts in 15 min · 6 attendees" : this.spec("CMP-08", "heroFoot");
          const recCta = isEn ? "Join Now" : this.spec("CMP-08", "heroCta");
          const recSec = isEn ? "Other features" : this.spec("CMP-08", "sectionTitle");
          const recItems = isEn
            ? [
                ["blue", SVG.recTable, "Convert paragraph 1 budget into a table with shares", true],
                ["indigo", SVG.recSummary, "Summarize key takeaways and flag open questions", false],
                ["amber", SVG.recCalendar, "Create a review schedule from deliverables & notify owners", false]
              ]
            : [
                ["blue", SVG.recTable, this.spec("CMP-08", "rec1"), true],
                ["indigo", SVG.recSummary, this.spec("CMP-08", "rec2"), false],
                ["amber", SVG.recCalendar, this.spec("CMP-08", "rec3"), false]
              ];
          bodyHTML = `
            <div class="yoyo-stage1-rec">
              <div class="yoyo-rec-greeting" ${ed}>${recGreeting}</div>
              <div class="yoyo-rec-hero">
                <div class="yoyo-rec-hero-meta">${SVG.recCalBadge}<span>${recMeta}</span></div>
                <div class="yoyo-rec-times">
                  <div class="yoyo-rec-time-col">
                    <span class="yoyo-rec-time-lbl">${recStartLbl}</span>
                    <span class="yoyo-rec-time-val">${recStartVal}</span>
                    <span class="yoyo-rec-time-sub" ${ed}>${recStartSub}</span>
                  </div>
                  <div class="yoyo-rec-time-col">
                    <span class="yoyo-rec-time-lbl">${recEndLbl}</span>
                    <span class="yoyo-rec-time-val">${recEndVal}</span>
                    <span class="yoyo-rec-time-sub" ${ed}>${recEndSub}</span>
                  </div>
                </div>
                <div class="yoyo-rec-hero-foot">
                  <span class="yoyo-rec-hero-sub" ${ed}>${recFoot}</span>
                  <span class="yoyo-rec-cta">${recCta}</span>
                </div>
              </div>
              <div class="yoyo-rec-section-title">${recSec}</div>
              <div class="yoyo-rec-list">
                ${recItems.map(([tone, icon, txt, go]) => `
                  <div class="yoyo-rec-item" ${go ? 'data-rec-go="1"' : ""}>
                    <span class="yoyo-rec-icon ${tone}">${icon}</span>
                    <span class="yoyo-rec-text" ${ed}>${txt}</span>
                    <span class="yoyo-rec-arrow">${SVG.recArrowRight}</span>
                  </div>`).join("")}
              </div>
            </div>
          `;
          const scanPill = showFrozenIdleChrome ? `<div class="glass-scan-pill">${SVG.scanScreen}<span>${this.spec("CMP-04", "scanPill")}</span></div>` : "";
          footerHTML = `${scanPill}${voiceCapsule(holdSpeak, "kbd")}`;
        } else if (stage === 2) {
          footerHTML = `${preSendAttachHTML}${voiceCapsule(q1, "send")}`;
        } else if (stage === 3) {
          bodyHTML = `${sentContextHTML}<div class="yoyo-user-bubble" ${ed}>${q1}</div><div class="yoyo-thinking-line">${this.spec("CMP-03", "understanding")}</div>`;
          footerHTML = voiceCapsule(holdSpeak, "stop");
        } else if (stage === 4) {
          const live = branch === "C" ? this.spec("CMP-03", "execLineImg") : this.spec("CMP-03", "execLineDoc");
          bodyHTML = `${sentContextHTML}<div class="yoyo-user-bubble" ${ed}>${q1}</div>${execStatusBar(this.spec("CMP-03", "execLabel"), t1Logs.slice(0, 2), live)}`;
          footerHTML = voiceCapsule(holdSpeak, "stop");
        } else if (stage === 5) {
          bodyHTML = turn1Done;
          const scanPill5 = showFrozenIdleChrome ? `<div class="glass-scan-pill">${SVG.scanScreen}<span>${this.spec("CMP-04", "scanPill")}</span></div>` : "";
          footerHTML = `${scanPill5}${voiceCapsule(holdSpeak, "kbd")}`;
        } else if (stage === 6) {
          bodyClass = "yoyo-body scrolled";
          bodyHTML = turn1Done + turn2Write;
          footerHTML = voiceCapsule(holdSpeak, "kbd");
        } else if (stage === 7) {
          bodyClass = "yoyo-body scrolled";
          bodyHTML = turn1Done + turn2Write + turn3Followup;
          footerHTML = voiceCapsule(holdSpeak, "kbd");
        }

        const section1HTML = isRegionLasso
          ? `<div class="region-crop-box">
               <span class="rc-corner tl"></span><span class="rc-corner tr"></span>
               <span class="rc-corner bl"></span><span class="rc-corner br"></span>
               <span class="rc-mid t"></span><span class="rc-mid b"></span>
               <span class="rc-mid l"></span><span class="rc-mid r"></span>
               <h2 class="feishu-h2 first" style="margin-top:0;" ${ed}>${s.h1}</h2>
               <div class="feishu-p" style="margin-bottom:0;" ${ed}>${s.targetParagraph}</div>
             </div>
             <div class="region-action-stack">
               <div class="region-action-pill">
                 <span class="ask-yoyo-item">${SVG.aiSparkleDual}<span>问 YOYO</span></span>
                 <span>保存</span><span>分享</span>
               </div>
               <div class="region-action-pill">
                 <span class="ask-yoyo-item" style="font-weight:500;">${SVG.selectTextIcon}<span>选文本</span></span>
               </div>
             </div>`
          : `<h2 class="feishu-h2 first" ${ed}>${s.h1}</h2>
             ${isUpdated4 ? feishuTable4 : isUpdated3 ? feishuTable3 : isTextSel
               ? `<div class="feishu-p"><span class="sel-cutout-box"><span class="cursor-bar start"></span><span class="sel-highlight-span" ${ed}>${s.targetParagraph}</span><span class="cursor-bar end"></span></span></div>`
               : `<div class="feishu-p" ${ed}>${s.targetParagraph}</div>`}
             ${isTextSel ? `<div class="sel-mini-dash"></div><div class="magicos-sel-pill"><span class="ai-read-item">${SVG.aiSparkleDual}<span>${s.toolbarItems[0]}</span></span>${s.toolbarItems.slice(1).map(t => `<span>${t}</span>`).join("")}</div>` : ""}`;

        const toastHTML = "";
        const hintHTML = showFrozenIdleChrome ? `<div class="frozen-hint-pill"><span>${this.spec("CMP-04", "hintPill")}</span></div>` : "";
        const qpillsHTML = showFrozenIdleChrome ? `<div class="frozen-bottom-pills">
          <span class="frozen-qpill">${SVG.qpAsk}<span>屏幕问答</span><span style="font-size:10px;opacity:.6;">⌃</span></span>
          <span class="frozen-qpill">${SVG.qpTrans}<span>帮我翻译</span></span>
          <span class="frozen-qpill">${SVG.qpImg}<span>提取原图</span></span>
          <span class="frozen-qpill">${SVG.qpScan}<span>文档扫描</span></span>
          <span class="frozen-qpill">${SVG.qpCal}<span>创建日程</span></span>
          <span class="frozen-qpill"><span>全选</span></span>
        </div>` : "";

        return `
          <div class="device-inner">
            <div class="global-status-bar">
              <span class="global-status-left">${this.spec("CMP-01", "statusTime")}</span>
              ${SVG.statusRightGlobal(this.spec("CMP-01", "battery"))}
            </div>
            <section class="left-pane">
              <div class="normal-aura"></div>
              <div class="frozen-veil"></div>
              ${toastHTML}${hintHTML}
              <span class="frozen-sys-btn left">${SVG.sysBack}</span>
              <span class="frozen-sys-btn right">${SVG.sysMoreV}</span>
              ${qpillsHTML}
              <div class="pad-status-spacer ${this.showRail ? "with-rail" : ""}"></div>
              <div class="feishu-app-row">
                <aside class="feishu-rail ${this.showRail ? "" : "hidden"}">
                  <img class="rail-avatar" src="${ASSETS.sb_avatar}" alt="" />
                  <span class="rail-circle-action"><img src="${ASSETS.sb_search}" alt="" /></span>
                  <span class="rail-circle-action"><img src="${ASSETS.sb_plus}" alt="" /></span>
                  <div class="rail-divider"></div>
                  ${railItemsHTML}
                </aside>
                <div class="feishu-doc-col">
                  <header class="feishu-doc-topbar">
                    ${tbLeftHTML}
                    <div class="feishu-tb-title" ${ed}>${s.title}</div>
                    <img class="feishu-tb-right-img" src="${ASSETS.tb_right}" alt="" />
                  </header>
                  <div class="feishu-doc-body">
                    <aside class="feishu-outline-col ${this.showOutline ? "" : "hidden"}">
                      <div class="fo-active">${s.outline[0]}</div>
                      ${s.outline.slice(1).map(item => `<div class="fo-sub">${item}</div>`).join("")}
                    </aside>
                    <article class="feishu-paper ${this.showOutline ? "" : "wide-pad"}">
                      <h1 class="feishu-h1" ${ed}>${s.title}</h1>
                      <div class="feishu-author-line">
                        <img src="${ASSETS.author_avatar}" alt="" />
                        <span class="feishu-author-name" ${ed}>${s.authorName}</span>
                        <span>${isUpdatedDoc ? "刚刚更新" : s.authorTime}</span>
                      </div>
                      ${calloutHTML}
                      ${section1HTML}
                      <h2 class="feishu-h2" style="margin-top:${isTextSel ? "26px" : isRegionLasso ? "18px" : isUpdatedDoc ? "20px" : "56px"};" ${ed}>${s.h2}</h2>
                      <p class="feishu-p" ${ed}>${s.secondParagraph}</p>
                      ${tableHTML}
                    </article>
                  </div>
                  <img class="feishu-fab-real" src="${ASSETS.fab_docx}" alt="" />
                </div>
              </div>
              <div class="home-bar-pill"></div>
              <span class="corner-resize-handle" data-split-resize="1" title="按住左右拖动调整分屏尺寸（双击恢复默认）">${SVG.cornerResizeArc()}</span>
            </section>
            <aside class="right-pane" style="background-image:url('${ASSETS.yoyo_bg}')">
              ${headerHTML}
              <div class="${bodyClass}">${bodyHTML}</div>
              <div class="yoyo-footer">${footerHTML}</div>
            </aside>
          </div>
          <div class="bezel-orange-pill"></div>
        `;
      },

      scaleBoxes() {
        document.querySelectorAll(".sim-viewport, .mock-thumb-box").forEach(box => {
          const shell = box.querySelector(".device-shell");
          if (!shell) return;
          shell.style.transform = `scale(${box.clientWidth / 1024})`;
        });
      },

      bindSplitDrag(shell) {
        const handle = shell.querySelector("[data-split-resize]");
        if (!handle) return;
        const applyW = (w) => {
          this.splitLeft = Math.max(612, Math.min(748, Math.round(w)));
          shell.style.setProperty("--split-left", this.splitLeft + "px");
        };
        if (this.splitLeft) shell.style.setProperty("--split-left", this.splitLeft + "px");
        handle.addEventListener("dblclick", (ev) => {
          ev.stopPropagation();
          applyW(708);
        });
        handle.addEventListener("pointerdown", (ev) => {
          ev.preventDefault();
          ev.stopPropagation();
          const startX = ev.clientX;
          const startW = this.splitLeft || 708;
          const scale = shell.parentElement ? (shell.parentElement.clientWidth / 1024) : 1;
          handle.setPointerCapture?.(ev.pointerId);
          const onMove = (m) => applyW(startW + (m.clientX - startX) / (scale || 1));
          const onUp = () => {
            window.removeEventListener("pointermove", onMove);
            window.removeEventListener("pointerup", onUp);
          };
          window.addEventListener("pointermove", onMove);
          window.addEventListener("pointerup", onUp);
        });
      },

      renderSim() {
        const st = this.path[this.stepIdx];
        const shell = document.getElementById("mainShell");
        shell.className = this.shellClass(st);
        shell.innerHTML = this.renderDeviceHTML(st, true);
        shell.querySelectorAll("[data-exec-toggle]").forEach(el => {
          el.addEventListener("click", () => el.closest(".yoyo-exec-block")?.classList.toggle("open"));
        });
        shell.querySelectorAll("[data-rec-go]").forEach(el => {
          el.addEventListener("click", (ev) => {
            if (ev.target && ev.target.isContentEditable) return;
            this.next();
          });
        });
        this.bindSplitDrag(shell);
        requestAnimationFrame(() => this.scaleBoxes());
      },

      renderTop() {
        const st = this.path[this.stepIdx];
        const meta = STEP_META[st] || STEP_META.A1;
        const node = NODES.find(n => n.id === this.nodeId) || NODES[0];
        const cmpMeta = SPEC_META.find(c => c.id === meta.cmp);

        document.getElementById("activeCmpLabel").textContent = `${meta.cmp} · ${cmpMeta ? cmpMeta.name : ""}`;
        document.getElementById("playNodeTitle").textContent = node.title;
        document.getElementById("stepCounter").textContent = `步骤 ${this.stepIdx + 1} / ${this.path.length}`;
        document.getElementById("stepTitle").textContent = meta.title;
        document.getElementById("stepCmp").textContent = meta.cmp;

        const nextSt = this.path[this.stepIdx + 1];
        document.getElementById("stepNextHint").textContent = nextSt
          ? `下一步：${STEP_META[nextSt].title}`
          : "已到达本路径终点（可切换左侧阶段图谱里的其他分支）";

        document.getElementById("btnPrev").disabled = this.stepIdx <= 0;
        document.getElementById("btnNext").disabled = this.stepIdx >= this.path.length - 1;

        document.getElementById("chainPills").innerHTML = this.path.map((sid, idx) =>
          `<button type="button" class="chain-pill ${idx === this.stepIdx ? "active" : ""}" onclick="WB.jumpStep(${idx})">${idx + 1}. ${STEP_META[sid].title}</button>`
        ).join("");

        document.getElementById("stepExplain").innerHTML = `<b>${meta.title}：</b>${meta.desc}`;
        this.renderSim();
      },

      renderMatrix() {
        const curState = this.path[this.stepIdx];
        const kindLabel = { main: "主线", branch: "分支", stop: "取消/拦截" };
        document.getElementById("matrixGrid").innerHTML = STAGES.map(stg => {
          const list = NODES.filter(n => n.stage === stg.id);
          return `
            <div class="stage-col">
              <div class="stage-col-head">${stg.name}</div>
              ${list.map(n => `
                <button type="button" class="node-card ${n.state === curState ? "active" : ""}" onclick="WB.startNode('${n.id}')">
                  <span class="node-kind ${n.kind}">${kindLabel[n.kind]}</span>
                  <span class="node-title">${n.title}</span>
                  <span class="node-desc">${n.desc}</span>
                  <span class="node-next">往后：${n.next}</span>
                </button>
              `).join("")}
            </div>
          `;
        }).join("");
      },

      renderCatalogMocks() {
        PAGES.forEach(pg => {
          const slot = document.getElementById("mock-live-" + pg.id);
          if (!slot) return;
          slot.innerHTML = `<div class="${this.shellClass(pg.state)}">${this.renderDeviceHTML(pg.state, false)}</div>`;
        });
        requestAnimationFrame(() => this.scaleBoxes());
      },

      renderCatalog(focusCmpId) {
        const root = document.getElementById("page-catalog");
        const seen = {};
        const esc = v => String(v ?? "").replace(/&/g, "&amp;").replace(/"/g, "&quot;").replace(/</g, "&lt;");

        const headCard = `
          <div class="section-card catalog-head-card">
            <div class="catalog-top-row">
              <div>
                <h2 class="section-title">页面与组件对照（左：当前 Mock · 右：真机参考图 / 缺口标注）</h2>
                <p class="section-sub">共整理 12 个关键页面、15 张真机参考图（8 张整页 + 7 张组件特写）。缺真机截图的页面已直接标明。点左侧任意 Mock 图可直达模拟器操作；组件文案收在每页下方，改一处同步生效。</p>
              </div>
              <button type="button" class="wb-btn white" onclick="WB.resetSpecs()">恢复默认文案规格</button>
            </div>
            <div class="catalog-pills">
              ${PAGES.map(pg => `<button type="button" class="chain-pill" onclick="document.getElementById('page-${pg.id}').scrollIntoView({behavior:'smooth',block:'start'})">${pg.name}${pg.refs.length ? "" : "（缺参考图）"}</button>`).join("")}
            </div>
          </div>
        `;

        const pageCards = PAGES.map(pg => {
          const refHTML = pg.refs.length
            ? `<div class="ref-gallery">${pg.refs.map(r => `
                <figure class="ref-fig ${r.small ? "small" : ""}">
                  <img src="${REFS[r.key]}" alt="${esc(r.note)}" />
                  <figcaption>${r.note}</figcaption>
                </figure>`).join("")}</div>`
            : `<div class="ref-missing">
                 <span class="ref-missing-tag">待补参考图</span>
                 <b>这一页还没有真机截图</b>
                 <span>当前按已有视觉规范与产品流程推演，如后续补到真机图可直接替换对照。</span>
               </div>`;

          const specsHTML = pg.components.map(cid => {
            const meta = SPEC_META.find(m => m.id === cid);
            if (!meta) return "";
            const anchor = !seen[cid];
            seen[cid] = true;
            const others = PAGES.filter(x => x.id !== pg.id && x.components.includes(cid)).map(x => x.name);
            return `
              <article ${anchor ? `id="cmp-${cid}"` : ""} class="spec-card ${focusCmpId === cid ? "hot" : ""}">
                <div class="spec-card-head">
                  <div>
                    <div style="font-size:10.5px;font-weight:800;color:var(--muted);">组件 · ${cid}</div>
                    <div style="font-size:12.5px;font-weight:800;">${meta.name}</div>
                    <div style="font-size:11px;color:var(--muted);margin-top:2px;">${others.length ? "同一组件还出现在：" + others.join("、") : meta.where}</div>
                  </div>
                  <button type="button" class="wb-btn primary" style="padding:4px 10px;font-size:11px;" onclick="WB.previewStateInSim('${pg.state}')">在模拟器里看</button>
                </div>
                <div class="spec-fields">
                  ${meta.fields.map(([k, lbl]) => `
                    <label>${lbl}
                      <input data-spec="${cid}" data-key="${k}" value="${esc(this.spec(cid, k))}" onchange="WB.saveSpec('${cid}','${k}',this.value)" />
                    </label>`).join("")}
                </div>
              </article>
            `;
          }).join("");

          return `
            <section id="page-${pg.id}" class="page-entry">
              <div class="page-entry-head">
                <div>
                  <h3>${pg.name}</h3>
                  <p class="page-entry-sub">${pg.when}</p>
                </div>
                <button type="button" class="wb-btn" onclick="WB.previewStateInSim('${pg.state}')">▶ 在模拟器中打开</button>
              </div>
              <div class="page-compare-grid">
                <div>
                  <div class="col-cap">当前 mock <span style="font-weight:500;color:var(--muted);">（点击直达模拟器）</span></div>
                  <div id="mock-live-${pg.id}" class="mock-thumb-box" onclick="WB.previewStateInSim('${pg.state}')"></div>
                </div>
                <div>
                  <div class="col-cap">参考截图</div>
                  ${refHTML}
                </div>
              </div>
              <details class="spec-details">
                <summary>改这一页上的组件文案（${pg.components.join(" / ")}）</summary>
                <div class="spec-body">${specsHTML}</div>
              </details>
            </section>
          `;
        }).join("");

        root.innerHTML = headCard + pageCards;
        this.renderCatalogMocks();
      },

      renderAll() {
        this.renderTop();
        this.renderMatrix();
        this.renderCatalog();
      }
    };

    document.getElementById("sceneSelect").addEventListener("change", e => {
      WB.scene = e.target.value;
      WB.renderSim();
      WB.renderCatalogMocks();
    });
    document.getElementById("toggleRail").addEventListener("change", e => {
      WB.showRail = e.target.checked;
      WB.renderSim();
      WB.renderCatalogMocks();
    });
    document.getElementById("toggleOutline").addEventListener("change", e => {
      WB.showOutline = e.target.checked;
      WB.renderSim();
      WB.renderCatalogMocks();
    });
    window.addEventListener("resize", () => WB.scaleBoxes());
    window.addEventListener("keydown", e => {
      if (["INPUT", "TEXTAREA", "SELECT"].includes(document.activeElement?.tagName) || document.activeElement?.isContentEditable) return;
      if (e.key === "ArrowLeft") WB.prev();
      if (e.key === "ArrowRight") WB.next();
    });

    WB.loadSpecs();
    WB.renderAll();
  </script>
</body>
</html>
"""

if __name__ == "__main__":
    main()
