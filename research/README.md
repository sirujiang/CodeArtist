# CodeArtist Research

CodeArtist Research 是 CodeArtist 的科研绘图系列，用 Python 绘制图标和插图。造型和画风分别保存，同一份造型可以切换画风，也可以把一整组图标画成统一风格。内置 200 个造型和 8 种画风，默认输出 768 × 768 的白底不透明 RGB PNG。

## 直接让 Agent 画

打开[三个 Skill 的中英文提示词和示例](../README.md#scientific-illustration)，选择文字绘图、素材重绘或创建新画风。

普通出图只渲染指定的对象和画风。库存、文字新画和素材重绘都使用 Python 绘图函数。照片交给 Agent 看，`--scene` 只接收可信的 `.py` 造型源码，执行时具有普通 Python 脚本的权限。

## 快速开始

在仓库的 research/ 目录使用 Python 3.10 或更高版本。

```sh
python -m pip install -r requirements.txt
python -X utf8 render.py --list-styles
python -X utf8 render.py --search 熊猫
python -X utf8 render.py 熊猫抱竹 --style 雾感彩铅
python render.py robot cat laptop --style sunday --out out/stickers
```

成品保存在 `out/`。命令行、Python 接口和两个绘图技能默认只画一种画风，使用童趣卡通（Playful Cartoon，`sunday`）。使用 `--size` 控制尺寸，默认随机种子为 41。配置与画法详见 [画风手册](docs/styles.md)。

## 渲染示例

在 `research/` 下运行。所有画风共用造型，从同一份源文件输出。

```sh
python examples/studio/artist.py --all --width 1440
python examples/figure.py --style coastal_print --lang zh
python examples/palettes.py
python render.py microscope satellite robot panda --style tonal --hue 218 --out out/cobalt
python examples/selected.py
python examples/blue_hour.py
```

- [狗狗画家](examples/studio/README.md)用 Python 路径重建。八个版本在 `out/studio/`，大色块与小笔触分层渲染。
- [科研流程图](examples/figure.py)把两份自定义造型和两个库存造型合成一张 SVG。可改文字与箭头，插图以 PNG 嵌入。
- [单色套印](examples/palettes.py)为六个造型生成六组 Office 主色 PNG。`--hue` 接受大于等于 0 且小于 360 的色相角度。
- [暮蓝灯影](examples/blue_hour.py)是独立画风示例。默认画行星、望远镜和卫星，也可以在命令后追加其他造型 ID。运行时无需参考图。
- [精选对照](examples/selected.py)只渲染八个造型 × 八种画风。

## 画风

[查看八种画风和六组配色](../README.md#selected-examples)

画风用四字中文名和双词英文名展示。绘图命令的 `--style` 支持中文名、双词英文名或 ID。Python 接口和输出文件使用稳定 ID。

| ID | 中文名 | English | 视觉特征 |
|---|---|---|---|
| `sunday` | 童趣卡通 | Playful Cartoon | 深色线条、奶白留白和鲜色配件 |
| `muji` | 酒红墨绘 | Burgundy Ink | 单色墨线、局部实填和反白 |
| `tonal` | 单色套印 | Monochrome Print | 同一色相的明暗分版，可用 `--hue` 调色 |
| `pencil` | 浓色彩铅 | Bold Pencil | 清晰排线、重叠笔道和露纸颗粒 |
| `linen` | 雾感彩铅 | Misty Pencil | 柔和薄涂、冷暖反光和轻擦边缘 |
| `crayon` | 油性粉彩 | Oil Pastel | 油画棒侧锋铺色、厚重回笔和碎蜡 |
| `wash` | 颗粒水彩 | Grainy Watercolor | 水痕、湿边和颜料沉积 |
| `liquid` | 流光玻璃 | Liquid Glass | 透亮色层、折射和边缘高光 |

## 素材转图标和造型库

项目的三个 CodeArtist Research 技能在 `../skills` 下。按图片在任务中的作用选择。

| 任务 | 技能 | 产出 |
| --- | --- | --- |
| 看图学习笔触、调色、材质 | `$codeartist-research-style` | 可复用的画风 Python、参数 JSON 和实际效果 |
| 按文字出图或复用已有造型 | `$codeartist-research-draw` | 命中复用，缺少的由 agent 按描述绘制 |
| 给定照片或插画，保留主体和姿势 | `$codeartist-research-redraw` | Agent 重建的可编辑 Python 造型 |

一张图给造型、另一张图给画风时，两项独立完成，再用同一个项目根目录、同一份造型和指定的画风 ID 合成。两种绘制共用 `scripts/icon.py` 参数。下列调用从 research/ 目录运行。

```sh
python -X utf8 -B ../skills/codeartist-research-draw/scripts/icon.py --find 熊猫 热气球
python -X utf8 -B ../skills/codeartist-research-draw/scripts/icon.py panda --scene ../skills/codeartist-research-draw/assets/vintage_balloon.py --style linen --out out/example-set
python -X utf8 -B ../skills/codeartist-research-redraw/scripts/icon.py --scene ../skills/codeartist-research-redraw/assets/turtle_with_chick.py --style sunday --style linen --out out/example-redraw
```

默认只出所需的 PNG，省略 --out 时自动创建新目录。需要可编辑造型加 --source，只取造型加 --export-only。开发排错时才用 --proof 输出源文件、小图和检查报告。导出的 `source/*.py` 保留辅助函数、循环和参数，可以直接编辑。用 `--scene` 载入同一份源码即可换画风。

### 自己画一个造型

保存为 `radio.py`。文件名是默认 ID，也可以在文件中指定 `ID`。`COLORS` 可选，用于覆盖原生色。每个造型只需提供 `draw(d)`，坐标范围为 0 到 100。

```python
COLORS = {"base": "84b5c5", "accent": "db6849"}


def draw(d):
    d.line("aerial", "56 31 76 9", 2, "shade")
    d.box("case", "base", 9, 27, 82, 58, 9)
    d.oval("speaker", "shade", 35, 56, 19)
    d.oval("cone", "secondary", 35, 56, 13)
    d.box("dial", "cream", 58, 39, 25, 10, 2)
    for x in (63, 78):
        d.oval("knob", "accent", x, 65, 6)
```

```sh
python illustrate.py --scene radio.py --style linen --style wash
```

更多示例见[探测车](examples/rover.py)和[地面站](examples/station.py)。以下命令可查询造型或直接渲染。

```sh
python -X utf8 render.py --search 熊猫 --json
python -X utf8 render.py --category space
python -X utf8 render.py panda mail_bot rocket --style sunday --size 768 --out out/stickers --json
python -X utf8 render.py --scene ../skills/codeartist-research-redraw/assets/winter_penguin.py --style sunday --style liquid --out out/demo
```

`--list` 列出所有造型，`--category` 接受大类或子类，`--search` 支持中文、英文和标签。两者可以组合。精确调用可用 ID 或完整中文名，如 `熊猫抱竹`。查询加 `--json` 返回可用风格、造型 ID、标签和造型参数默认值，出图加 `--json` 返回文件路径和渲染信息。重复传 --style 可选择多种画风，--all 才渲染全部画风。--hue 218 可直接指定单色套印色相。自定义造型的 `--scene` 输入规范见技能，`--trace` 导出的分析文件另作诊断用。

内置 200 个造型，分为动物 animals、机器人 robots、校园与文具 school、科学与太空 science、数字科技 technology、办公与商业 business、人物与创意 people，共 25 个子类。

```python
from prototypes import search, list_icons, CATALOG
from render import render

print(search("竹叶"), list_icons("space"), CATALOG["alarm_clock"]["params"])
render("熊猫抱竹", style="sunday").save("panda.png")
```

可选离线图鉴用 `python gallery.py --styles sunday linen --out out/library` 生成，浏览器打开 out/library/index.html。预览为压缩 WebP，原始 PNG 在 out/library/png。省略 --styles 将重新渲染全部画风和造型。

## 项目结构

| 路径 | 内容 |
|---|---|
| illustrate.py | 两个绘图技能共用的出图入口 |
| editable.py、proofs.py | 需要时才加载的造型导出和诊断工具 |
| `render.py` | 命令行和 Python 渲染入口 |
| `scene.py`、`planning.py` | 载入 Python 造型、分析几何和图层关系 |
| `prototypes/` | 造型、分类、标签和几何绘制函数 |
| `styles/` | 画风模块、同名参数 JSON 和展示名 |
| `gallery.py`、`templates/` | 生成离线图鉴及其 HTML 模板 |
| `../skills/` | 三个可选的 CodeArtist Research 技能 |
| `check_harbor.py`、`tests/` | 三场景验证和当前回归测试 |
| `docs/` | [风格参数](docs/styles.md) 和 [开发指南](docs/development.md) |

## 可选的开发者验证

```sh
python -m unittest -v
python check_harbor.py --style wash --size 256
```

扩展画风、添加造型和理解渲染流程请参阅 [开发指南](docs/development.md)。
