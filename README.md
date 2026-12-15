# hifi-mock-from-screenshots

基于**已有截图**制作**高保真、可交互、离线单文件 HTML 原型**的方法、工具和 agent skill。支持按场景导出 MP4、关键帧和横屏合辑，也可以从两段 Markdown 引用构建文本确认回复。

核心思路：位图用真实像素（切图 / 裁剪 / 模糊壁纸），几何用 CSS，品牌图标放大后手描 SVG；每改一轮都和参考图并排对照。不要用通用图标"差不多地画"——那是用户说"长得不像"的根源。

```
skills/hifi-mock-from-screenshots/   给 agent 用的 skill（SKILL.md 即方法论）+ 脚本
  scripts/extract_helpers.py         截图 → 素材：羽化裁切、放大看图、模糊壁纸、3D 球
  scripts/build_mock.py              模板 + 素材 → 单文件 HTML；--png 导出 2x PNG；--diff 生成对照图
  scripts/record_video.py            逐帧渲染 → ffmpeg，输出帧精确的高保真演示视频（mp4）
  scripts/record_suite.py            批量导出分场景 MP4、时间点截图和 16:9 合辑
  references/                        场景时间轴、语音同步、版本保留与文本确认
examples/feishu-yoyo-foldable/       完整示例：飞书云文档 × 荣耀 YOYO 阔折分屏（白色正常态 / 灰色定帧页）
  dist/                              产物：可交互 HTML、两张 2x PNG、两段演示视频
docs/
  改展示内容.md                      后续怎么改文案 / 加场景 / 重新生成
  做演示视频.md                      怎么做高保真演示视频：时间轴、录制、后期、当前局限
```

## 快速试用

```bash
pip install pillow playwright && playwright install chromium
python3 skills/hifi-mock-from-screenshots/scripts/build_mock.py examples/feishu-yoyo-foldable --diff
# 打开 examples/feishu-yoyo-foldable/dist/feishu-yoyo-mock.html
# 对照图在 examples/feishu-yoyo-foldable/_diff/
```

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

从仓库根目录执行 `python3 -m unittest discover -s tests -v`，检查离线回复、语音文件选择、导出帧数和版本保护。

## 给 agent 用

把 `skills/hifi-mock-from-screenshots/` 放进 agent 的 skills 目录（或直接让 agent 读 `SKILL.md`），然后：「参考这些截图，用 hifi-mock-from-screenshots 方案做高保真可交互原型，重点还原 X 和 Y」。

## 说明

- 示例里的飞书图标切图、荣耀 MagicOS / YOYO 界面截图属于各自权利方，仅作还原效果的演示与参考，仓库未附带开源许可证。
- 示例中的 YOYO 球与手势图标是目测还原，不是官方素材；间距字号为针对示例截图手调。
