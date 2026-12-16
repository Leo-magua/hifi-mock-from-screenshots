# 项目设计资源

先查已校准组件与对应版本的设计稿。每个视觉元素选一份匹配当前状态的最高优先级来源，记录取舍。已有项目目录可保留。

| 目录 | 内容 |
| --- | --- |
| references/ | 原尺寸参考图、画板导出和目标状态说明，保留原文件 |
| icons/、images/、fonts/ | 实际使用的图标、切图和允许嵌入的字体 |
| components/ | 已核对的 HTML/CSS 或框架组件，标明适用尺寸和状态 |
| tokens.json | 写入实测色值、字体、行高、间距、圆角和阴影，长度标明单位 |
| assets.json | 按模板里的资源键登记要打包的文件 |

## 来源记录

P0 为设计原件，P1 为设计稿导出，P2 为截图切图，P3 为按标注重建，P4 为近似绘制。P4 在 note 中写明偏差。示例中的文件名需换成项目实际文件。无需发布整套参考图。

```json
{
  "search": {"file":"icons/search.svg","priority":"P0","source":"设计交付包 / 24px"},
  "avatar": {"file":"images/avatar.png","priority":"P2","source":"references/home.png 左上角"}
}
```

在内置打包器的 project.json 设置 `"design_resources": true` 启用清单。模板以 `const ASSETS = __ASSETS_JSON__;` 获取资源，按需用 `const TOKENS = __TOKENS_JSON__;` 获取样式数据。仅登记允许随原型分发的文件。字体需要在模板中声明并应用。组件按项目现有方式引入。

## 校准记录

| 状态与组件 | 参考图或画板版本 | 视口、缩放与字体 | 允许的内容差异 | 待修偏差或复核结果 |
| --- | --- | --- | --- | --- |
