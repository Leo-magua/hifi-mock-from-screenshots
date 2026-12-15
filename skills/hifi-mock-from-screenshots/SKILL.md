---
name: hifi-mock-from-screenshots
description: Rebuild reference screenshots into high-fidelity interactive offline HTML, 2x PNGs and deterministic scene videos. Use for 截图还原、高保真交互原型、按场景录制演示、保留多版本试片 or a text-only fallback for an existing mock. Also use when a screenshot-based draft 长得不像.
---

# 从截图还原高保真交互原型

先判断用户要看什么。只要求静态还原时，交付重点是像素和版式。要求演示流程时，用同一份状态数据驱动手动操作、关键帧和视频。用户指定的平台、已有原型、原始截图和演示脚本决定范围。

以下命令从本技能目录执行，项目路径可使用绝对路径。完整仓库含[阔折分屏示例](https://github.com/Leo-magua/hifi-mock-from-screenshots/tree/main/examples/feishu-yoyo-foldable)。安装时只复制技能目录也能运行脚本。

## 还原画面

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

仅组装 HTML 用 Python 3。截图需要 Playwright 和 Chromium，`--png` 导出 2× PNG，`--diff` 另需 Pillow 并包含截图步骤。逐轮查看 `_diff/` 下的并排图和叠加图。文案变化时重点比较字号、行宽、图标位置、间距和遮挡。改模板后重新构建，再检查生成物。

## 按用户目标选择扩展

- **串联场景、演示手势、录制单片或横屏合辑**。读 [场景、时间轴与录制](references/scene-video.md)。复用交互页面的渲染函数，提供可重复的 `window.__demo.seek(t)`。录制器负责取帧，触点、圈选、文字和状态切换由页面驱动。
- **保留原型并新增降级版本**。读 [多版本和文本确认](references/variants.md)。区分产品支持的能力和拟议交互。确认卡无法实现时，可用自然语言说明和两段 Markdown 引用，按实际可用的输入方式完成确认。保留旧版独立入口。
- **只改文案或增加同类案例**。沿用现有视觉组件，更新场景表和必要的字幕、语音时间窗。若演示口径与原评测数据有差异，分开记录，避免改写基线。

## 验证与交付

- 用浏览器断网走查用户实际会点的路径。对比初始、预览、确认、取消及最终状态，检查文字裁切、移动端缩放、未选区域和撤回范围。跳转时间后回到同一节点，核对画面一致。
- 保留可复现的源码、素材来源说明和生成命令。交付可直接打开的文件或已验证的预览链接。说明哪些交互是模拟、哪些资源为近似还原，以及仍待实机验证的内容。
- 对公开技能的改进使用通用示例。业务文档、真实录音、私有截图和派生原型留在获准的项目范围内。
