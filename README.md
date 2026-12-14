# hifi-mock-from-screenshots

基于**已有截图**制作**高保真、可交互、离线单文件 HTML 原型**的方法、工具和 agent skill。

核心思路：位图用真实像素（切图 / 裁剪 / 模糊壁纸），几何用 CSS，品牌图标放大后手描 SVG；每改一轮都和参考图并排对照。不要用通用图标"差不多地画"——那是用户说"长得不像"的根源。

```
skills/hifi-mock-from-screenshots/   给 agent 用的 skill（SKILL.md 即方法论）+ 脚本
  scripts/extract_helpers.py         截图 → 素材：羽化裁切、放大看图、模糊壁纸、3D 球
  scripts/build_mock.py              模板 + 素材 → 单文件 HTML；--png 导出 2x PNG；--diff 生成对照图
examples/feishu-yoyo-foldable/       完整示例：飞书云文档 × 荣耀 YOYO 阔折分屏（白色正常态 / 灰色定帧页）
  dist/                              产物：可交互 HTML + 两张 2x PNG
```

## 快速试用

```bash
pip install pillow playwright && playwright install chromium
python3 skills/hifi-mock-from-screenshots/scripts/build_mock.py examples/feishu-yoyo-foldable --diff
# 打开 examples/feishu-yoyo-foldable/dist/feishu-yoyo-mock.html
# 对照图在 examples/feishu-yoyo-foldable/_diff/
```

## 给 agent 用

把 `skills/hifi-mock-from-screenshots/` 放进 agent 的 skills 目录（或直接让 agent 读 `SKILL.md`），然后：「参考这些截图，用 hifi-mock-from-screenshots 方案做高保真可交互原型，重点还原 X 和 Y」。

## 说明

- 示例里的飞书图标切图、荣耀 MagicOS / YOYO 界面截图属于各自权利方，仅作还原效果的演示与参考，仓库未附带开源许可证。
- 示例中的 YOYO 球与手势图标是目测还原，不是官方素材；间距字号为针对示例截图手调。
