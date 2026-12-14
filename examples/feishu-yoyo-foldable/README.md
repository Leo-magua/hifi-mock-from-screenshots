# 示例：飞书云文档 × YOYO 阔折伴随态 Mock

把参考图里左侧的钉钉文档页换成飞书云文档，右侧保留荣耀 YOYO 对话栏，做成两种状态：**白色正常态** 和 **灰色定帧页**。

| 文件 | 说明 |
|---|---|
| `reference/ref_normal.png`, `ref_frozen.png` | 目标参考图 |
| `assets/*.webp` | 真实像素素材：飞书 Pad 顶栏/应用栏/编辑笔切图、头像、YOYO 磨砂背景、3D 球。文件名 = 模板里的 `ASSETS.<名字>` |
| `template.html` | 页面：CSS + `SCENES` 文案表（中/英）+ 渲染函数 + `?capture=normal\|frozen` |
| `project.json` | 构建配置：输出路径、截图选择器、各状态 PNG 与参考图 |
| `dist/` | 产物：`feishu-yoyo-mock.html`（可交互，离线）、`normal.png`、`frozen.png`（2048×1442）、`demo-frozen.mp4`、`demo-normal.mp4`（2048×1442，30fps，约 13 秒） |

```bash
python3 ../../skills/hifi-mock-from-screenshots/scripts/build_mock.py . --diff
```

## 关键还原点

- 左侧：真机飞书 Pad 图标（应用栏 8 项、顶栏 `✕ ◰ ▤` / `💬 🔔 ↱ ⋯`、右下蓝色编辑笔）；定帧态加灰膜、电蓝边框、悬浮 `<` `⋮`、白色矩形选区 + 竖向光标条 + 水滴把手、`AI解读 复制 全选 翻译 分享 搜索` 胶囊。
- 右侧：多色磨砂壁纸、3D YOYO 球、毛玻璃圆钮、非对称气泡、底部发光"按住说话"胶囊。正常态左裸图标 + 右停止钮；定帧态左圆钮图标 + 右键盘图标 + 橙色小条。
- 版面坑：右栏与左侧圆角卡片重叠铺在同一块背景上，避免出现黑缝。

## 可切换项

页面顶部：状态（正常 / 定帧 / 双态对比）、文档场景（季度计划 / 晨星方案 / Aurora 英文）、是否显示飞书应用栏与目录；文字均可点击直接修改。

## 演示视频

页面顶部「▶ 播放演示」按当前状态播放时间轴；录成视频：

```bash
python3 ../../skills/hifi-mock-from-screenshots/scripts/record_video.py . --state frozen   # 或 normal
```

- 定帧态：选中文字 → 浮出 `AI解读 复制 全选…` 工具条 → 引用卡 + 提问 → 回答逐字生成 → 确认句 → 反馈按钮。
- 正常态：用户指令 → 「扩写前 / 扩展后」逐字生成 → 「改动点」渐显。
- 时间表在 `template.html` 的 `DEMO`，文案在 `SCENES`。详见 `docs/做演示视频.md`、`docs/改展示内容.md`。
