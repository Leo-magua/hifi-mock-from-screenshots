# 设计资源与视觉验收

## 建立可带走的设计基准

先读业务项目已有的设计说明、组件和样式变量。核对页面版本、目标设备、画板尺寸、系统缩放、明暗主题和文案。若设计稿与真机有冲突，按用户指定的来源执行，记录冲突和选择。保留可变文字、控件和选区的真实布局，避免用整屏截图垫底掩盖偏差。

从 Skill 目录运行以下命令。PROJECT 替换为业务项目路径，已有项目可沿用现有组织方式。

```sh
python3 scripts/design_resources.py PROJECT
python3 -m pip install "pillow>=9.1" playwright
python3 -m playwright install chromium
```

初始化只补缺失的目录和文件。将参考图放入项目的 `design-resources/references/`，源素材放入 `icons/`、`images/`、`fonts/`，校准过的组件放入 `components/`。填写生成的 [README 模板](../assets/design-resources.md)、`tokens.json` 和 `assets.json`，把来源、P0–P4 等级和近似项带到下一台设备。空清单可先保留。自定义构建器按原方式引入组件。

内置打包器原有的 `assets/` 仍按文件名主干全部打包。启用 `design_resources` 后，额外只嵌入清单键对应的图标、图片和字体。与旧目录同键时会报错，先在项目中选定唯一来源。参考图、组件源文件和来源说明不随清单自动嵌入。需要样式参数时，在模板中显式读取，例如项目已定义主色和字体文件键时可这样应用。

```html
<script>
const ASSETS = __ASSETS_JSON__;
const TOKENS = __TOKENS_JSON__;
document.documentElement.style.setProperty("--ink", TOKENS.colors.ink);
const face = new FontFace("ProjectSans", "url(" + ASSETS.regular + ")");
document.fonts.add(face);
face.load();
</script>
<style>body { color: var(--ink); font-family: ProjectSans, sans-serif; }</style>
```

## 配置检查

使用设计标注确定检查项。下方的 360 × 800 页面、局部尺寸与阈值只演示配置。为每种状态选择同裁切范围的参考图。先做未编辑的基准状态，再测长文本、分屏和关键操作后的状态。

```json
{
  "html_out": "dist/mock.html",
  "shell_selector": "#device",
  "ready_selector": "#device .title",
  "viewport": {"width": 360, "height": 800},
  "design_resources": true,
  "states": {
    "home": {
      "png": "dist/home.png",
      "reference": "design-resources/references/home.png",
      "pixel_delta": 16,
      "regions": {
        "导航栏": {"box": [0, 0, 360, 64]},
        "搜索图标": {"box": [308, 20, 24, 24], "max_changed_ratio": 0.02}
      },
      "checks": {
        ".title": {"x": 20, "tolerance": 0.5, "fontSize": "18px", "fontWeight": "600", "lineHeight": "24px", "lines": 1},
        ".search": {"width": 24, "height": 24, "borderRadius": "4px"}
      }
    }
  }
}
```

- 页面响应 `?capture=home`，隐藏工作台。将 `ready_selector` 设成实际渲染完成才可见的元素。截图前等待字体就绪。不要让输出路径指向原始参考。
- `regions` 使用**参考图物理像素**，按左、上、宽、高填写。不同状态独立标定。可重叠。文案改变时另设图标、边线等稳定区域来回归。
- `checks` 相对设备壳查询单个可见元素。x、y、width、height 与 tolerance 均为 **CSS 像素**。容差只作用于这四项。其余属性按浏览器计算值精确匹配。传入空对象可先采集实测值。检查默认提示内容溢出和越出设备边界。有意滚动的容器可按预期设置 `"overflow": true`。
- 将 `lines` 用于单一文字块，复杂嵌套和混排需目检。fontFamily 是声明的候选列表，fonts 是 Chromium 报告的实际字体名，宜在直接包含文字的节点取值。可用 `"fonts": ["PingFang SC"]` 检查指定字体。换设备时也要核对字重、回退字体、Chromium 版本、视口与缩放。
- 任一 RGB 通道相差大于 `pixel_delta` 就计入差异像素，默认 16。全屏或单个区域均可选填 0 到 1 的 `max_changed_ratio`。上限来自项目验收标准或已核准基准，未设置时只报告占比。抗锯齿、文案、透明底色都会影响结果。

## 修正与复核

```sh
python3 scripts/build_mock.py PROJECT --diff
python3 scripts/build_mock.py PROJECT --strict
```

两种命令都生成 `_diff/index.html`、`report.json`、并排图、半透明叠图和红色差异图。报告内嵌参考图，可离线打开，只在获准范围内分享。透明区域按白底比较。等比缩放居中后，若留白总量在任一方向超过 1 像素，会提示比例问题。`--strict` 在有比例警告、配置的控件检查不符或超过已设差异上限时返回非零。即使没有警告，也需要人工核对。

1. 先比较同一状态的外框、分屏边界、内容原点和基线。遇到比例警告，先查参考图是否带系统栏、留白或边框。
2. 查看报告并放大局部。用实测字体和行数定位换行问题，检查图标轮廓、控件尺寸、行距、内外边距、对齐、颜色、圆角、阴影、遮挡与截断。
3. 由执行任务的 Agent 修改源文件，重新构建，复查同一参考图及共享组件影响的其他状态。报告会刷新，比较多轮时先在项目内按版本留存上一轮报告。脚本负责检测，不会自行改写设计稿或推断目标样式。
4. 选定的检查项满足目标、关键区域已目检后再继续演示制作。如缺原件或进一步修改没有依据，说明剩余差异、影响区域与需要的资源。保留原始图、最终组件、生成命令和报告。

使用自有构建器时，可在 Python 中将本 Skill 的 scripts 目录加入模块搜索路径，调用 `visual_review.review(Path(project), cfg)`。cfg 使用上述 states 中的 png、reference 和可选 regions，移除需要浏览器采集的 checks。仅凭两张截图不能测出 DOM 或实际字体。
