# hifi-mock-from-screenshots

基于**已有截图**制作**高保真、可交互、离线单文件 HTML 原型与分阶段评审工作台**的方法、工具和 agent skill。支持多分支「阶段 × 启动节点」单步演示、Mock 与真机参考图/缺口并排对照、组件文案实时编辑，以及按场景导出 MP4、关键帧和横屏合辑。

**先校准页面，再串联交互。** 优先使用设计原件、Figma 导出和实机切图，保留可编辑的正文与控件。每轮对照相同状态的参考图修正源组件，把确认过的资源和样式留在项目里。

```
skills/hifi-mock-from-screenshots/   给 agent 用的 skill（SKILL.md 即方法论）+ 脚本
  scripts/extract_helpers.py         截图 → 素材：羽化裁切、放大看图、模糊壁纸、3D 球
  scripts/design_resources.py        初始化业务项目的设计资源目录与清单
  scripts/build_mock.py              打包离线 HTML，导出 2× PNG 和视觉核对报告
  scripts/workbench_pack.py          压缩参考图为离线 WebP、校验阶段/节点/缺口并打包分阶段工作台
  scripts/visual_review.py           等比对齐、局部差异、字体与控件检查
  scripts/record_video.py            逐帧渲染 → ffmpeg，输出帧精确的高保真演示视频（mp4）
  scripts/record_suite.py            批量导出分场景 MP4、时间点截图和 16:9 合辑
  references/                        分阶段工作台与缺口对照、视觉验收、场景时间轴、多版本与文本确认
examples/feishu-yoyo-foldable/       完整示例：飞书云文档 × 荣耀 YOYO 阔折分屏（三分支 × 6 阶段工作台）
  build_workbench.py                 示例工作台构建器（复用 workbench_pack.py 内联 14 张参考图）
  dist/                              产物：分阶段工作台 HTML、单页交互 HTML、2x PNG、演示视频
docs/
  改展示内容.md                      后续怎么改文案 / 加场景 / 重新生成
  做演示视频.md                      怎么做高保真演示视频：时间轴、录制、后期、当前局限
```

## 快速试用

```bash
python3 -m pip install "pillow>=9.1" playwright && python3 -m playwright install chromium
python3 skills/hifi-mock-from-screenshots/scripts/build_mock.py examples/feishu-yoyo-foldable --diff
python3 examples/feishu-yoyo-foldable/build_workbench.py
# 打开 examples/feishu-yoyo-foldable/dist/yoyo-feishu-workbench.html（推荐：分阶段工作台 + 参考图/缺口对照）
# 打开 examples/feishu-yoyo-foldable/dist/feishu-yoyo-mock.html（单页交互原型）
# 打开 examples/feishu-yoyo-foldable/_diff/index.html（像素对照报告）
```

报告可离线单独打开，拖动分界线对照原型和参考图，选择状态栏、文档区或输入区放大。示例包含不同文案与画幅，定帧态会提示比例差异。像素差异包含文案和抗锯齿变化，不能直接换算成还原度。

## 在其他项目复用

从仓库根目录运行 `python3 skills/hifi-mock-from-screenshots/scripts/design_resources.py PROJECT`，将 PROJECT 换成业务项目路径。重复运行只补缺失文件。按[设计资源与视觉验收](skills/hifi-mock-from-screenshots/references/visual-review.md)登记资源、检查目标字体和布局、定义局部阈值。已有平铺的 `assets/` 仍可使用。换设备时同时带上业务项目和完整 Skill 目录。

## 后续：改内容、做演示视频

三步走，对应三份说明：

1. **还原**：按 `SKILL.md` 把截图还原成高保真可交互原型（本仓库的主线）。
2. **改内容**：文案和场景都在 `SCENES` 表里，改完重新生成 → [docs/改展示内容.md](docs/改展示内容.md)
3. **做视频**：页面是"时间的纯函数"，逐帧截图喂 ffmpeg，不是录屏 → [docs/做演示视频.md](docs/做演示视频.md)

```bash
python3 skills/hifi-mock-from-screenshots/scripts/record_video.py examples/feishu-yoyo-foldable --state frozen
```

## 一次录制多个场景

先运行上面的 HTML 构建命令，再使用[示例清单](examples/feishu-yoyo-foldable/show.json)。

```sh
python3 skills/hifi-mock-from-screenshots/scripts/record_suite.py examples/feishu-yoyo-foldable/show.json --out-dir examples/feishu-yoyo-foldable/dist/review-v1
```

录制需要 FFmpeg 和 ffprobe。默认输出两段单片、三张关键帧和 24 秒的 1080p 横屏合辑。导出目录已存在时会停止。用新目录保留不同版本，例如确认卡版与纯文本版。已有语音的接入见[时间轴与录制](skills/hifi-mock-from-screenshots/references/scene-video.md)。

如果产品暂时不能展示确认卡，参考[多版本和文本确认](skills/hifi-mock-from-screenshots/references/variants.md)与[回复示例](skills/hifi-mock-from-screenshots/assets/reply.md)。打包器可从一份 Markdown 生成两个引用块，原文也可交给开发核对。

从仓库根目录执行 `python3 -m unittest discover -s tests -v`，检查资源打包、视觉偏差与修正、离线报告、回复、语音文件选择、导出帧数和版本保护。

## 给 agent 用

把 `skills/hifi-mock-from-screenshots/` 放进 agent 的 skills 目录（或直接让 agent 读 `SKILL.md`），然后：「参考这些截图，用 hifi-mock-from-screenshots 方案做高保真可交互原型，重点还原 X 和 Y」。

## 说明

- 示例里的飞书图标切图、荣耀 MagicOS / YOYO 界面截图属于各自权利方，仅作还原效果的演示与参考，仓库未附带开源许可证。
- 示例中的 YOYO 球与手势图标是目测还原，不是官方素材；间距字号为针对示例截图手调。
