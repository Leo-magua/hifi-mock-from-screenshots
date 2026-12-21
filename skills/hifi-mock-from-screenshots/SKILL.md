---
name: hifi-mock-from-screenshots
description: Rebuild design assets and screenshots as high-fidelity offline HTML prototypes, stage branching review workbenches with reference-gap tracking, compare rendered pages with references, and export scene videos. Use for 截图还原、设计稿还原、页面视觉验收、高保真交互原型、分阶段工作台、分支流程对齐、缺参考图对照、按场景录制演示、保留多版本试片 or when a draft 长得不像.
---

# 从截图还原高保真交互原型

先判断用户要看什么。只要求静态还原时，交付重点是像素和版式。要求演示流程或对齐多分支交互时，用同一份状态数据驱动手动操作、分阶段工作台、关键帧和视频。用户指定的平台、已有原型、原始截图和演示脚本决定范围。

以下命令从本技能目录执行，项目路径可使用绝对路径。完整仓库含[阔折分屏示例](https://github.com/Leo-magua/hifi-mock-from-screenshots/tree/main/examples/feishu-yoyo-foldable)。安装时只复制技能目录也能运行脚本。

## 先校准静态页面

从项目中找到对应状态、尺寸和版本的设计资源，先读[设计资源与视觉验收](references/visual-review.md)。已有组件按适用版本复用。新项目可以运行 `python3 scripts/design_resources.py PROJECT`，把参考图、源文件、样式参数和校准记录留在业务项目内。只提供截图时可直接开始。

同一元素按以下顺序取材，优先遵循用户指定的基准。

| 顺序 | 来源 | 使用方式 |
| --- | --- | --- |
| P0 | 设计师交付的原始 SVG、PNG、字体 | 直接使用匹配当前版本的原件 |
| P1 | Figma 等设计稿的组件、导出图与标注 | 按约束、尺寸和样式参数实现 |
| P2 | 原尺寸截图 | 裁切稳定的图标、头像、背景等 |
| P3 | HTML/CSS 重建 | 按实测值实现几何和排版 |
| P4 | 近似绘制 | 缺少精确来源时使用，记录近似项和影响 |

1. 先看参考截图和现有实现。定位最容易失真的区域，例如导航栏、选区、头像和对话栏。区分可复用的真机切图、CSS 几何元素和需要描摹的品牌图形。
2. 优先用项目里的原始切图。需要裁切、羽化、放大对照、模糊壁纸或近似球体时，查看 `python3 scripts/extract_helpers.py --help` 及其各子命令。磨砂背景取自无文字区域，避免整屏模糊后的文字残影。品牌图标缺素材时放大原图描 SVG，交付时标明近似还原。
3. 用 HTML/CSS 重建可变的正文、数值、气泡、按钮和选区。把场景数据与布局分开。选区基于目标元素边界和当前缩放计算，检查边界外相邻文字或单元格。设备圆角内让相邻面板共用底层背景，核对悬浮按钮与原生工具栏有无重叠。
4. 原型使用本地素材，断网后仍能直接打开。已有打包器可继续使用。使用内置打包器时按下面的接口组织文件。

## 单文件 HTML 和对照图

在项目里放 `template.html`、`assets/`、`project.json` 和参考图。模板用 `const ASSETS = __ASSETS_JSON__;` 接收按文件名主干索引的 data URI。每种素材使用唯一主干。页面处理 `?capture=normal` 等参数时隐藏工作台，只保留设备壳。

```json
{
  "html_out": "dist/mock.html",
  "shell_selector": "#mainShell",
  "ready_selector": "#mainShell .device-inner",
  "states": {
    "normal": {"png": "dist/normal.png", "reference": "reference/normal.png"}
  }
}
```

```sh
python3 scripts/build_mock.py PROJECT
python3 scripts/build_mock.py PROJECT --diff
```

仅组装 HTML 用 Python 3。截图需要 Playwright 和 Chromium，`--png` 导出 2× PNG，`--diff` 另需 Pillow 并包含截图步骤。自有构建器可直接用 `visual_review.review` 对比已生成的静帧。

打开 `_diff/index.html`，按状态检查全屏与关键局部。先修比例、分屏边界与布局，再修字体、换行、间距和图标，最后看颜色、圆角、阴影和遮挡。每轮直接修改源组件或样式参数，重新生成并复核所有受影响状态。保留原始参考，禁止靠拉伸、覆盖参考图或放宽阈值消除警告。已有静态画面校准后再串联交互、录制视频。缺参考时做尺寸与溢出走查，明确尚未核对的部分。

## 按用户目标选择扩展

- **搭建分阶段分支交互工作台与参考图缺口对照**。读 [分阶段工作台与参考图缺口对照](references/staged-workbench.md)。把顶部实时模拟器与单节点起播、中部「阶段 × 启动节点」分支矩阵、底部「当前 Mock vs 真机参考图 / 待补参考图缺口 + 可编辑组件文案」收在同一离线页面中，复用 `scripts/workbench_pack.py` 压图、校验路径并打包。
- **串联场景、演示手势、录制单片或横屏合辑**。读 [场景、时间轴与录制](references/scene-video.md)。复用交互页面的渲染函数，提供可重复的 `window.__demo.seek(t)`。录制器负责取帧，触点、圈选、文字和状态切换由页面驱动。
- **保留原型并新增降级版本**。读 [多版本和文本确认](references/variants.md)。区分产品支持的能力和拟议交互。确认卡无法实现时，可用自然语言说明和两段 Markdown 引用，按实际可用的输入方式完成确认。保留旧版独立入口。
- **只改文案或增加同类案例**。沿用现有视觉组件，更新场景表和必要的字幕、语音时间窗。若演示口径与原评测数据有差异，分开记录，避免改写基线。

## 验证与交付

- 用浏览器断网走查用户实际会点的路径。对比初始、预览、确认、取消及最终状态，检查文字裁切、移动端缩放、未选区域和撤回范围。跳转时间后回到同一节点，核对画面一致。
- 保留可复现的源码、素材来源说明和生成命令。交付可直接打开的文件或已验证的预览链接。说明哪些交互是模拟、哪些资源为近似还原，以及仍待实机验证的内容。
- 对公开技能的改进使用通用示例。业务文档、真实录音、私有截图和派生原型留在获准的项目范围内。
