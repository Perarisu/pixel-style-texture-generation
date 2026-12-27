# 像素画 Skill：贴图生成与逐格绘制

这里有两个可以单独安装的像素画 Skill。保留原来的草图转贴图流程，同时提供一个让模型在像素画布上直接绘制的选择。装其中一个就能用，不需要先运行另一个。

| Skill | 做什么 | 输入 | 产物 |
| --- | --- | --- | --- |
| [`pixel-style-texture-generation`](skills/pixel-style-texture-generation/SKILL.md) | 把草图按成品网格分格投票、选色并逐格复核 | 透明 PNG 草图，可加前景蒙版、裁切与明暗提示 | 原生尺寸透明 PNG 与逐格 JSON 报告 |
| [`draw-pixel-art`](skills/draw-pixel-art/SKILL.md) | 让模型在 PixelPad 像素画布上直接绘制和修改 | 照片、文字设定或已有画布 | 可编辑 JSON 画布、原生 1× PNG 与整数倍最近邻放大 PNG |

## 两个 Skill 与调用示例

### pixel-style-texture-generation

用于 Minecraft / RPG 物品、食材、游戏 UI 和高分辨率 BOSS 血条。脚本按目标尺寸把草图分格，每格按覆盖面积与 alpha 给色系和透明计票，再从获胜色系中选该格实际出现的颜色。默认输出 16×16 透明物品图；32×32 版从同一张原草图独立分成 1024 格，不放大 16 版。不用于人物皮肤、实体 UV 或 3D 建模。

在支持 Agent Skills 的会话中按名称显式调用。例如在 Codex 中输入：

> `$pixel-style-texture-generation` 把我提供的透明草图 `draft.png` 做成 16×16 物品图，并检查主体是否居中。

- 输入：透明 PNG 草图；已有合格草图时不需要图像生成服务。没有草图时可用当前环境的图像生成工具先做草图，或自备草图；工具不可用时不用占位图冒充。
- 产物：原生尺寸透明 PNG（`item16.png`）与逐格 JSON 报告（`item16.json`，记录票数、代表色、待复核项与居中检查）。

### draw-pixel-art

让模型在 PixelPad 像素画布上直接绘制和修改像素画。模型负责看图、决定造型与光色并逐格落笔，PixelPad 负责落笔和呈现。支持 1–128 的宽高（可非方形）；未指定时，小物品默认可画成 16×16 透明底。不用于把照片自动像素化、批量马赛克滤镜或生成普通插画。

在支持 Agent Skills 的会话中按名称显式调用。例如：

> `$draw-pixel-art` 用 16×16 透明底画一个红色苹果，保留果柄和亮面。
>
> `$draw-pixel-art` 参考我提供的照片，画一张 32×32 透明底的角色半身像。

- 输入：照片、文字设定或已有画布；已有画布可以继续编辑。参考图需要模型自己看图，不能把脚本输出当作视觉验收。
- 产物：可编辑 JSON 画布、原生 1× 透明 PNG 和整数倍最近邻放大 PNG。画布与预览写入独立可写目录，不写入 Skill 目录。

## 示例

- [pixel-style-texture-generation 示例](docs/showcase/pixel-style-texture-generation.md)：32×32 透明草图映射为 16×16 透明苹果，附可复现命令与实际报告结果。
- [draw-pixel-art 示例](docs/showcase/draw-pixel-art.md)：一张 64×64 精灵弓箭手半身像成品及来源说明（未包含参考图）。

## 安装

两个 Skill 都按 Agent Skills 目录布局独立安装：把整个 `skills/<skill-name>/` 目录复制到客户端的 Skill 搜索目录下，目录名必须与 Skill 名相同。下面以 Codex 使用的 `~/.agents/skills/` 为例；若你的客户端使用其他搜索目录，替换该路径即可。不要把仓库根目录直接放进 Skill 搜索目录，也不要只复制 `SKILL.md`。

先把源码放在 Skill 搜索目录之外（已有本地仓库时把 `SRC` / `$src` 指向仓库根即可；也可以下载 ZIP 解压到搜索目录之外），再复制所选子目录。

### macOS / Linux

```sh
# 1. 源码放在 Skill 搜索目录之外
mkdir -p "$HOME/src"
git clone https://github.com/Perarisu/pixel-style-texture-generation.git "$HOME/src/pixel-style-texture-generation"
SRC="$HOME/src/pixel-style-texture-generation"

# 2. 三选一：只装贴图 Skill / 只装画布 Skill / 两个都装
SKILLS=(pixel-style-texture-generation)
# SKILLS=(draw-pixel-art)
# SKILLS=(pixel-style-texture-generation draw-pixel-art)

# 3. 复制完整子目录到同名目录；目标已存在时停下，不嵌套、不覆盖
mkdir -p "$HOME/.agents/skills"
for name in "${SKILLS[@]}"; do
  dest="$HOME/.agents/skills/$name"
  if [ -e "$dest" ]; then
    echo "目标已存在，请先备份或迁移：$dest" >&2
    continue
  fi
  cp -R "$SRC/skills/$name" "$dest"
done
```

### Windows PowerShell

```powershell
# 1. 源码放在 Skill 搜索目录之外
$srcRoot = Join-Path $HOME 'src'
New-Item -ItemType Directory -Force -Path $srcRoot | Out-Null
git clone https://github.com/Perarisu/pixel-style-texture-generation.git (Join-Path $srcRoot 'pixel-style-texture-generation')
$src = Join-Path $srcRoot 'pixel-style-texture-generation'

# 2. 三选一：只装贴图 Skill / 只装画布 Skill / 两个都装
$skills = @('pixel-style-texture-generation')
# $skills = @('draw-pixel-art')
# $skills = @('pixel-style-texture-generation', 'draw-pixel-art')

# 3. 复制完整子目录到同名目录；目标已存在时停下，不嵌套、不覆盖
$root = Join-Path $HOME '.agents/skills'
New-Item -ItemType Directory -Force -Path $root | Out-Null
foreach ($name in $skills) {
    $dest = Join-Path $root $name
    if (Test-Path -LiteralPath $dest) {
        Write-Host "目标已存在，请先备份或迁移：$dest"
        continue
    }
    Copy-Item -LiteralPath (Join-Path $src "skills/$name") -Destination $dest -Recurse
}
```

安装后打开新的会话，按名称显式调用，例如输入 `$pixel-style-texture-generation` 或 `$draw-pixel-art`。只装其中一个时，另一个不可用是预期行为；同时安装时两个 Skill 各自独立，不会自动串行调用。

## 旧安装迁移（非破坏性）

旧版安装说明曾让用户把仓库根直接克隆到 `~/.agents/skills/pixel-style-texture-generation`。新布局要求搜索目录下安装的是 `skills/<name>/` 子目录；旧目录如果留在搜索路径中，会包含旧的根 `SKILL.md` 并可能与新安装嵌套。**不要直接删除或清空旧目录**：它可能包含你的私有改动和 `.git`。

先确认下面备份路径不在任何 Skill 搜索目录内，再把旧目录整体移过去（连同 `.git` 和私有改动）；确认备份存在后，按上一节重新安装新布局的 `skills/<name>/`。如果 `$BACKUP` / `$backup` 已存在，命令不会覆盖它，请换一个不冲突的名字。若想保留私有改动，从备份中对照新的 `skills/<name>/` 手动合并。

### macOS / Linux

```sh
OLD="$HOME/.agents/skills/pixel-style-texture-generation"
BACKUP="$HOME/src/pixel-style-texture-generation-backup"
if [ -e "$OLD" ]; then
  mkdir -p "$HOME/src"
  if [ -e "$BACKUP" ]; then
    echo "备份路径已存在，请换一个不冲突的名字：$BACKUP" >&2
  else
    mv "$OLD" "$BACKUP"
  fi
fi
# 确认备份包含原仓库与 .git 后，再执行上一节的安装步骤。
```

### Windows PowerShell

```powershell
$old = Join-Path $HOME '.agents/skills/pixel-style-texture-generation'
$backup = Join-Path $HOME 'src/pixel-style-texture-generation-backup'
if (Test-Path -LiteralPath $old) {
    New-Item -ItemType Directory -Force -Path (Split-Path -Parent $backup) | Out-Null
    if (Test-Path -LiteralPath $backup) {
        Write-Host "备份路径已存在，请换一个不冲突的名字：$backup"
    } else {
        Move-Item -LiteralPath $old -Destination $backup
    }
}
# 确认备份包含原仓库与 .git 后，再执行上一节的安装步骤。
```

备份确认后再安装新布局；不需要、也不应该通过删除旧仓库来完成迁移。

## 要求和可选工具

- 两个 Skill 都遵循 Agent Skills 目录布局，互不依赖；装其中一个就能用，不需要先运行另一个。同时安装时，两者的 `scripts/` 互不依赖；若共用同一个 Python 环境，安装 `Pillow==13.0.0` 可同时满足两者的 Pillow 要求，也可分别使用各自的环境。
- `pixel-style-texture-generation`：映射脚本需要 Python 环境可安装 `Pillow==13.0.0`；原技能记录的本包验证环境为 Python 3.12.14、Pillow 13.0.0。已有合格草图时无需图像生成服务；从零生成草图需要可用的图像生成工具，或由你提供草图。使用相同草图、参数和运行环境可以复现映射结果；从文字生成新草图不保证每次相同。脚本只处理你指定的本地输入，不下载参考素材。
- `draw-pixel-art`：需要 Python 3.10+；自动预览和 PNG 导出需要 Pillow 10.1+，纯 JSON 编辑可加 `--no-preview`。绘制需要能读取本地文件、运行本地命令并把图片交给模型查看的代理；模型需亲自看图并参与逐格绘制，会消耗 Token，不保证零消耗。
- 可选 MCP：`draw-pixel-art` 不强制启用 MCP。无 MCP 时，使用 `scripts/pixelpad.py` 的完整 CLI 路径即可创建、绘制、检查与导出。宿主支持 MCP 工具返回 `ImageContent` 时，可选择把 `scripts/pixelpad_mcp.py` 配为本地 stdio 服务（无需安装 MCP SDK）；所有文件参数按 `PIXELPAD_MCP_ROOT` 指定的工作根解析，未设置时为进程当前目录。可选 HTML 工作台默认随 MCP 启动，只使用本机 Node.js 内置模块并监听 `127.0.0.1`；设置 `PIXELPAD_WORKBENCH=0` 可完全关闭，设置 `PIXELPAD_WORKBENCH_OPEN=0` 仅关闭自动打开浏览器。工具与配置见 [references/pixelpad.md](skills/draw-pixel-art/references/pixelpad.md)。

## 随包脚本用法

下面区分在仓库根运行和安装后运行。示例的输入与输出都放在你自己的目录；画布、预览和导出不要写进 Skill 目录。

### pixel-style-texture-generation：草图映射

仓库根运行：

```sh
python -m pip install Pillow==13.0.0
python "skills/pixel-style-texture-generation/scripts/draft_cell_mapper.py" draft.png --size 16x16 --require-centered --out item16.png --report item16.json
```

安装后（从已安装的 Skill 目录运行，路径与 SKILL.md 的用法一致；输入输出换成独立工作目录的路径）：

```sh
cd "$HOME/.agents/skills/pixel-style-texture-generation"
python scripts/draft_cell_mapper.py "/path/to/draft.png" --size 16x16 --require-centered --out "/path/to/item16.png" --report "/path/to/item16.json"
```

Windows PowerShell 中把 `/path/to/...` 换成自己的完整路径（含空格时保留双引号）。

`item16.png` 是原生尺寸透明贴图；`item16.json` 记录每格票数、代表色、待复核项和居中检查。做 32×32 版时，对同一张原草图把 `--size` 改为 `32x32`，不要放大 16 版。主要参数与限制：

- `--mask mask.png`：对无透明通道的草图提供与原图同尺寸的灰度前景蒙版（白色保留、黑色隐藏）。确实要保留整个不透明背景时才用 `--opaque`；二者互斥。脚本不会猜背景色。
- `--crop 左,上,右,下`：在原草图上固定裁切，右、下边界不含在内。
- `--hints hints.json`：按格给出明暗提示，例如 `{"25":{"shade":"light","reason":"此格位于受光面"}}`；格号从 1 开始，从左到右、从上到下排列。提示只接受 `shade`（`auto` / `dark` / `mid` / `light`）与 `reason`，不覆盖色系或透明度投票。
- `--overwrite`：默认不覆盖已存在的 `--out` 或 `--report`；输出和报告必须是两个不同路径，且不能覆盖输入。
- `--require-centered`：拒绝空图或偏心结果，失败时不写输出、不报告成功，也不会自动平移投票结果；它只检查完整可见 alpha 的包围盒，不识别语义主体或游离噪点。
- 脚本输出的是格票候选，仍需按 SKILL.md 复核明暗、轮廓和色簇；不做自动阴影检测、背景移除、同色簇拆分、美术验收或游戏内验证。完整绘制流程和限制见 [SKILL.md](skills/pixel-style-texture-generation/SKILL.md)；`python scripts/draft_cell_mapper.py --help` 可查看全部参数。

### draw-pixel-art：PixelPad CLI

仓库根运行（沿用上游的最小示例：在新的 16×16 画布上画一条红黄短线）：

```sh
python -X utf8 "skills/draw-pixel-art/scripts/pixelpad.py" create "work/item.json" --size 16x16 --palette "1=#C13436;2=#FBB244"
python -X utf8 "skills/draw-pixel-art/scripts/pixelpad.py" paint "work/item.json" --do "row 3 4 1 1 2 2 1"
python -X utf8 "skills/draw-pixel-art/scripts/pixelpad.py" export "work/item.json" --scale 8
```

安装后（使用已安装 Skill 目录下的脚本路径，`work/` 是你自己的独立工作目录）：

```sh
python -X utf8 "$HOME/.agents/skills/draw-pixel-art/scripts/pixelpad.py" create "work/item.json" --size 16x16 --palette "1=#C13436;2=#FBB244"
python -X utf8 "$HOME/.agents/skills/draw-pixel-art/scripts/pixelpad.py" paint "work/item.json" --do "row 3 4 1 1 2 2 1"
python -X utf8 "$HOME/.agents/skills/draw-pixel-art/scripts/pixelpad.py" export "work/item.json" --scale 8
```

打开 `work/item.png` 查看原生尺寸成品，或打开 `work/item-8x.png` 查看 128×128 的最近邻放大预览。再次试画时换一个画布文件名，避免覆盖已有作品。画布读写、对象与图层操作、自动预览以及可选的 `pixelpad_mcp.py` 见 [references/pixelpad.md](skills/draw-pixel-art/references/pixelpad.md)。

## Contributors

本项目由以下贡献者共同开发和维护。

| 贡献者 | 主要贡献 |
| --- | --- |
| [@Perarisu](https://github.com/Perarisu) | `pixel-style-texture-generation`，像素风格纹理生成、草图映射与转换工具 |
| [@SanZiNEO](https://github.com/SanZiNEO) | `draw-pixel-art`，像素画绘制方法、PixelPad 画布与 MCP 工具 |

## 许可证

- 根目录 [LICENSE](LICENSE) 保留上游原样：Copyright (c) 2026 Perarisu，MIT 许可证，适用于原有的技能说明与脚本。
- `skills/draw-pixel-art/` 保留 Pixel Painter 的原始 MIT 许可证全文与署名：Copyright (c) 2026 ShanZhi，见 [LICENSE](skills/draw-pixel-art/LICENSE) 与 [NOTICE.md](skills/draw-pixel-art/NOTICE.md)。该许可适用于该目录中的技能说明、参考文档、脚本与工作台静态资源；不包含参考图片或其他第三方素材。
- [pixel-style-texture-generation 示例](docs/showcase/pixel-style-texture-generation.md)的草图为本示例合成的透明 PNG，成品由本仓库脚本实际生成；[draw-pixel-art 示例](docs/showcase/draw-pixel-art.md)引用 Pixel Painter 的一张成品并注明来源，未包含参考图。参考图片不随本仓库分发。
