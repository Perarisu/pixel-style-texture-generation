# pixel-style-texture-generation 示例

[返回 README](../../README.md) · [draw-pixel-art 示例](draw-pixel-art.md)

## 32×32 透明草图 → 16×16 原生贴图

这张 32×32 透明草图是为本示例合成的红色苹果（含果柄与叶片）。使用随包的 `scripts/draft_cell_mapper.py` 按 16×16 网格投票与选色后，得到右侧 16×16 原生成品。示例只演示分格映射，不代表完成美术复核或游戏内验收。

| 输入草图（32×32） | 映射成品（16×16） |
| :---: | :---: |
| ![32×32 透明苹果草图，4× 最近邻预览](assets/pixel-style-texture-generation/draft-4x.png) | ![16×16 透明苹果成品，8× 最近邻预览](assets/pixel-style-texture-generation/item16-8x.png) |

原尺寸文件：[draft.png](assets/pixel-style-texture-generation/draft.png)（32×32）和 [item16.png](assets/pixel-style-texture-generation/item16.png)（16×16）。上面的放大图只用于看清像素，不改变原图。

在本仓库根目录运行同一命令即可复现（需要 Pillow 13.0.0；把输出目录换成你自己的可写目录）：

```sh
python "skills/pixel-style-texture-generation/scripts/draft_cell_mapper.py" "docs/showcase/assets/pixel-style-texture-generation/draft.png" --size 16x16 --require-centered --out "<你的输出目录>/item16.png" --report "<你的输出目录>/item16.json"
```

本次实际运行得到：`size` 为 `16×16`，`source_size` 为 `32×32`，`source_mode` 为 `RGBA`，`review_cell_count` 为 `0`；`centering.centered` 为 `true`，四边留白为左 2、右 2、上 1、下 1 个原生像素。报告共 256 格，其中 115 格为非透明，其余 141 格由透明领先。按 Skill 流程，输出的格票结果仍需复核明暗、轮廓和色簇。

完整绘制流程、参数语义与限制见 [SKILL.md](../../skills/pixel-style-texture-generation/SKILL.md)。
