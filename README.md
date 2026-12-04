# Virtual Earth · 无名行星 3D 星球展览

一颗完全虚构的类地系外行星的交互式测绘展览。卫星影像、大陆架线框与气候色场均由 AI 生成（TeamoRouter `gpt-image-2.6-sunburst-4k-upscale`），地理结构为原创，不对应地球任何大陆。

## 在线体验

- GitHub Pages：<https://imfufuu.github.io/virtual-earth/>
- 或直接用浏览器打开 `index.html`（单文件、贴图已内嵌、可离线运行）。

## 项目结构

```text
virtual-earth/
├── index.html                          # 3D 展览单页（样式、脚本、贴图均内嵌）
├── .nojekyll                           # 禁用 Jekyll，按纯静态站点发布
├── README.md
└── assets/
    ├── images/                         # 规范化命名的成品图
    │   ├── satellite.png               # 卫星第 0 层，2880 × 2880
    │   ├── outline.png                 # 大陆架线框，2880 × 2880
    │   ├── climate-temperature.png     # 年平均气温色场（红热蓝冷，无大陆线条）
    │   └── climate-precipitation.png   # 年平均降水色场（棕黄干燥、绿蓝湿润，无大陆线条）
    └── tiles/
        └── satellite/
            ├── manifest.json           # 分层、分块、投影与命名元数据
            └── level-1/                # 卫星第 1 层：第 0 层均分 2×2 后逐块 AI 清晰化
                ├── tile-0-0.png        # 左上（西北）
                ├── tile-0-1.png        # 右上（东北）
                ├── tile-1-0.png        # 左下（西南）
                ├── tile-1-1.png        # 右下（东南）
                ├── composite.png       # 第 1 层合成图，5760 × 5760
                └── preview.jpg         # 第 1 层预览，2048 × 2048
```

命名约定：全部小写英文与连字符，不使用版本号后缀；`level-0` 为完整卫星底图，`level-1` 为其 2×2 均分后经 AI 清晰化（2×）的高细节图层。

## 图层说明

| 图层 | 文件 | 说明 |
| --- | --- | --- |
| 卫星第 0 层 | `assets/images/satellite.png` | 无云真彩色卫星影像，Web Mercator，非对称大陆分布 |
| 大陆架线框 | `assets/images/outline.png` | 与卫星图地理细节完全一致的简约边界图 |
| 年平均气温 | `assets/images/climate-temperature.png` | 红 = 炎热，蓝 = 寒冷；无大陆线条，可叠加 |
| 年平均降水 | `assets/images/climate-precipitation.png` | 棕黄 = 干燥，绿蓝 = 湿润；无大陆线条，可叠加 |
| 卫星第 1 层 | `assets/tiles/satellite/level-1/` | 第 0 层均分 4 块后依次回传 AI 清晰化，单块 2880 × 2880，合成 5760 × 5760；查看器放大至 155% 时按需加载并切换高清采样 |

## 操作

- 拖拽旋转星球（带惯性），滚轮 / 双指缩放，双击复位；放大至 155% 自动加载卫星第 1 层高清图块（状态见顶部提示）
- 顶部切换底图（卫星影像 / 大陆架线框）与气候叠加（年平均气温 / 年平均降水），可调不透明度
- 空格暂停 / 继续自转，方向键微调视角，`0` 复位

## 技术

纯原生 JavaScript + Canvas 2D 软件渲染：将 Web Mercator 纹理按经纬度逐像素映射到正交投影球体，含大气辉光、星空背景与明暗 shading，无任何外部依赖。卫星第 1 层已接入：缩放达到 155% 时按需加载 4 块高清 JPEG 图块，采样自动切换到 5760² 细节纹理；加载失败或离线打开单文件时回退到内嵌的标准纹理。
