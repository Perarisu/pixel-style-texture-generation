# 像素风格贴图生成

一个用于绘制 Minecraft / RPG 物品、食材和游戏 UI 的 Codex 技能。它把一张草图按目标尺寸分格，在每格内比较色系与透明度的占比，然后从获胜色系中选择草图里实际出现的颜色。默认输出 16×16 透明物品图；32×32 版从原草图独立计算，不把小图放大。

## 安装到 Codex

将本仓库克隆到用户技能目录（也可以从 GitHub 下载 ZIP，解压后将目录改名为 `pixel-style-texture-generation`）：

```sh
git clone https://github.com/Perarisu/pixel-style-texture-generation.git ~/.agents/skills/pixel-style-texture-generation
```

如果用 Windows PowerShell，请将上面命令的目标路径写成 `"$HOME/.agents/skills/pixel-style-texture-generation"`。打开新的 Codex 对话，输入 `$pixel-style-texture-generation`，例如：“把我提供的透明草图做成 16×16 物品图，并检查主体是否居中。”

## 单独运行映射工具

准备自己的透明 PNG 草图，在本仓库目录的 Python 环境中运行：

```sh
python -m pip install Pillow==13.0.0
python scripts/draft_cell_mapper.py draft.png --size 16x16 --require-centered --out item16.png --report item16.json
```

`item16.png` 是原生尺寸贴图；`item16.json` 记录每格票数、代表色和待复核项。`--require-centered` 会拒绝空图或偏心结果，不会偷偷平移图案。其他参数见 `python scripts/draft_cell_mapper.py --help`。

使用相同草图、参数和运行环境可以复现映射结果；从文字生成新草图需要可用的图像生成工具，不保证每次相同。完整绘制流程和视觉验收标准见 [SKILL.md](SKILL.md)。

## 许可证

技能说明和脚本以 [MIT 许可证](LICENSE) 发布。仓库不提供美术素材。
