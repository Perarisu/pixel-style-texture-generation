# draw-pixel-art 示例

[返回 README](../../README.md) · [pixel-style-texture-generation 示例](pixel-style-texture-generation.md)

## 64×64 精灵弓箭手半身像

这是加载 `draw-pixel-art` 后，由模型在 PixelPad 上逐格绘制并导出的 64×64 透明底成品。下图是 4× 最近邻预览，原尺寸文件为 [elf-archer-64.png](assets/draw-pixel-art/elf-archer-64.png)（64×64 RGBA PNG）。

![精灵弓箭手半身像 64×64，4× 最近邻预览](assets/draw-pixel-art/elf-archer-64-4x.png)

- **来源**：Pixel Painter 仓库（<https://github.com/SanZiNEO/pixel-painter>）提交 `57c883c` 中的 `docs/showcase/gpt-6.3-astra/archer-64/a.png`，为该展示中加载 `draw-pixel-art` 的成品。
- **范围**：本页只引用这一张成品；绘制时使用的参考图和其余过程图、对照图没有随本仓分发，也不在本目录的许可范围内。
- **原理**：模型负责观察、决定造型与光色并逐格落笔，PixelPad 负责落笔和呈现；这不是把照片自动像素化的滤镜示例。完整提示词与绘制过程见来源仓库的展示页。

Skill 的绘制原则和画板操作见 [SKILL.md](../../skills/draw-pixel-art/SKILL.md) 与 [pixelpad.md](../../skills/draw-pixel-art/references/pixelpad.md)。
