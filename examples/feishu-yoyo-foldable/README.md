# 示例：飞书云文档 × YOYO 阔折伴随态 Mock（含阶段图谱工作台）

把参考图里左侧的钉钉文档页换成飞书云文档，右侧保留荣耀 YOYO 对话栏，并按 **YOYOCall 风格交互工作台** 呈现三条分支路径（**不圈选直接伴随** / **定帧划选文字** / **定帧圈选区域**）、15 个阶段启动节点，以及 12 页「当前 Mock vs 真机参考图 / 缺口标注」对照。

| 文件 | 说明 |
|---|---|
| `dist/yoyo-feishu-workbench.html` | **推荐打开**：YOYOCall 风格离线工作台（顶部阔折模拟器 + 6×15 阶段节点矩阵 + 12 页 Mock/参考图对照 + 可编辑组件文案） |
| `build_workbench.py` | 一键打包离线工作台 HTML（内联全部素材与 14 张真机参考图） |
| `reference/` | 14 张已归档真机参考图（`ref_01`–`ref_08` 整页 + `elements/el_01`–`el_06` 组件特写）及缺口清单 `reference/README.md` |
| `assets/*.webp` | 真实像素素材：飞书 Pad 顶栏/应用栏/编辑笔切图、头像、YOYO 磨砂背景、3D 球。文件名 = 模板里的 `ASSETS.<名字>` |
| `template.html` | 单页高保真模板：CSS + `SCENES` 文案表（中/英）+ 三分支渲染函数 + `?capture=normal\|frozen\|A1..C6` |
| `project.json` | 构建配置：输出路径、截图选择器、各状态 PNG 与参考图 |
| `dist/` | 产物：`yoyo-feishu-workbench.html`、`feishu-yoyo-mock.html`、`normal.png`、`frozen.png`、`branches/`、演示视频 |

```bash
# 重新打包离线单页 Mock
python3 ../../skills/hifi-mock-from-screenshots/scripts/build_mock.py . --diff

# 重新打包 YOYOCall 风格离线工作台
python3 build_workbench.py
```

## 关键还原点

- 整屏系统状态栏：位于整个阔折屏幕顶部（左上时间日期；右上 MagicOS Wi-Fi 双三角 + 4G/5G 五格 + 实心胶囊电量 `100`），左页右上角保持干净。
- 左侧飞书 Pad：真机图标（应用栏 8 项、顶栏 `✕ ◰ ▤` / `💬 🔔 ↱ ⋯`、右下蓝色编辑笔）；定帧态采用柔和粉紫蓝边缘光晕与灰膜（无粗电蓝框），支持未选区提示胶囊、划选文字（白矩形挖洞 + 蓝水滴把手 + `AI解读 复制 全选 翻译 分享 搜索`）和圈选区域（8 控点微光白框 + 两排胶囊）。
- 右侧 YOYO 栏：统一 `54px` 高通透玻璃输入框（左钮恒透明无底圆，右钮按空闲/键入/生成切 `⌨` / `↑` / `■`）；三段就地执行态（`正在理解任务` → `执行中 ⌄` + 虚线 + 单行进度 → `已完成 ⌄` + 虚线 + 回复底栏 4 个方圆钮）；同一对话连续上滚保留完整上下文。

## 演示视频

单页模板顶部「▶ 播放演示」按当前分支播放时间轴；录成视频：

```bash
python3 ../../skills/hifi-mock-from-screenshots/scripts/record_video.py . --state frozen   # 或 normal
```

时间表在 `template.html` 的 `DEMO`，文案在 `SCENES`。详见 `docs/做演示视频.md`、`docs/改展示内容.md`。

