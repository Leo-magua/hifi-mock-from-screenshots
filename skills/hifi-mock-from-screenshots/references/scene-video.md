# 场景、时间轴与录制

## 先把流程跑通

取用用户指定的演示脚本、对应原始画面和实际产品能力。把业务数据、语音口令、节点时间、可用操作分开维护。把一次完整任务设计成一个可从头播放的场景。需要演示跨状态操作时，由页面在时间轴内切换状态，例如进入问屏、圈选、发问、退出定帧、核对预览、确认、写入和撤回。按实际情况取舍。

交互与录制使用同一个渲染函数。按节点跳转时从初始数据和当前时间推导结果，避免在上一帧的表格上重复追加。播放器可以用 `requestAnimationFrame` 推进时间，录制路径只依赖传入的秒数。播放暂停、进度条、单节点起播和演示说明放在设备壳外，导出时隐藏。

## 页面接口

脚本读取项目的 `project.json`。已有自定义构建器时，只需提供 `html_out`、`shell_selector`、`ready_selector`，以及可选的 `viewport`（如 `{"width":1024,"height":720}`）。录制前生成可独立移动的单文件 HTML。录制器离线打开 `?capture=STATE&demo=1`，可附带 `scene`。示例中 `state` 切换正常和定帧，`scene` 选择文档。自有项目也可以用 `state` 表示一段跨状态流程。

```js
// renderFrame 根据时刻更新所有可见元素，并返回描述画面的对象。
window.__demo = {
  durations: { review: 12 },
  tracks: [{key: "request", start: 2, end: 5}],
  seek(t) {
    const frame = renderFrame(t);
    return JSON.stringify(frame);
  }
};
```

- 同一签名会复用前一张截图。签名要包含状态、文本进度、滚动位置、触点、蒙层、提示是否可见。无法判断是否相同时返回 `null`，逐帧截图。
- 点击动画以目标元素中心为基准，坐标减去设备壳左上角，再除以实际缩放比。拖动或圈选可用 SVG 路径的 `getPointAtLength` 和 `stroke-dashoffset` 共同驱动。透明度与手势进度都按 `t` 计算。切换正常和定帧时保持设备外框尺寸稳定。
- `tracks` 可省略，仅包含当前场景的本地语音片段及秒数。录制器不采集系统声音，也不生成语音。仅在明确传入 `--speech-dir` 时混入该目录的已有语音文件。支持 `.mp3`、`.wav`、`.m4a`，文件名主干与 key 一致。可重复指定目录，按给定顺序查找。检查每段语音在其窗口内播完，前后留足阅读时间。
- 时间轴先测首帧、关键帧、末帧和反向跳转。移动端检查换行、长文本和输入栏。检查实际导出的视频还原了网页动作，语音准确落在相应的时间窗。

## 生成单片

依赖 Python 3、Playwright Chromium、FFmpeg 和 ffprobe。以下命令从技能目录运行。

```sh
python3 scripts/record_video.py PROJECT --state review --out PROJECT/review-v1.mp4 --hold-end 0
```

可选参数有 `--scene`、`--scale`、`--fps`、`--crf`、`--duration`、`--speech-dir`。单片默认末帧多停 1 秒。短预览用 `--scale 1 --fps 8`。单片命令会替换同名输出，保留另一版时指定新路径。

## 生成分场景视频和横屏合辑

将下列内容改为项目实际配置，存为 `project.json` 同目录下的 `show.json`。

```json
{
  "label": "交互预演",
  "clips": [
    {
      "id": "meeting",
      "state": "review",
      "title": "调整采访时间",
      "keyframes": {"before": 1, "preview": 6, "after": 10},
      "captions": [
        [0, "提出修改要求", "只调整时间，保留地点与人员。"],
        [5, "核对修改前后", "确认后再写入。"]
      ]
    }
  ]
}
```

```sh
python3 scripts/record_suite.py PROJECT/show.json --out-dir PROJECT/dist/review-v1
```

- 每个 clip 需要唯一的 `id` 和 `state`。可选 `scene`、`title`、`duration`、`hold_end`、`keyframes` 和 `captions`。文件标识只含文字、数字、下划线或连字符，保留名为 `reel`。字幕按起始秒数递增，第一条从 0 开始。每条依次为时间、短标题、说明。
- 默认每秒 30 帧、2 倍像素，批量导出没有额外停留时间。合辑在左侧排说明文字，右侧等比显示设备画面。若原型已有暗色或透明背景，先检查圆角，必要时用 `project.json` 的 `matte` 配置页面底色。
- 产物是可独立打开的 `index.html`、录制清单、各场景 MP4、指定时刻 PNG 和 1920×1080 的 `reel.mp4`。目录已经存在时会停止。新版本另选目录，保留可复现的源项目和语音文件。
- 用 ffprobe 检查帧数和时长。抽查每段开始、结束、字幕切换和写入前后。切换场景时特别核对片头是否有上一段的内容残留。合辑时长应等于所有单片时长之和。
