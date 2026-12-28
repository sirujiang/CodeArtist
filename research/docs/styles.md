# 画风手册

[返回项目首页](../README.md)。在仓库的 `research/` 目录运行 `python -X utf8 render.py --list-styles --json` 查询实际安装的画风和展示名。所有画风共用 `--size`、`--seed`、`--out` 和 `--trace`。以下是各画风的特征和常用参数。

## 童趣卡通 · Playful Cartoon (`sunday`)

沿轮廓弧长模拟落笔、轻微偏移和压力变化。奶白主体由暖黑线分开，用鲜红和明黄强调小配件。大块黑色保留少量干笔空隙，避开五官和符号。小图省略干笔与落地线。参数在 styles/sunday.json 中。

所有风格在导出时把绘制层合成到实色纸面。纸色按六位 RGB 十六进制配置。再次渲染到相同目录会覆盖同名文件。

## 酒红墨绘 · Burgundy Ink (`muji`)

同一种墨色可以描线、实涂，也可在深色面上反白。`styles/muji.json` 用 `ink` 设定墨色，`wander` 控制轮廓摆动，`pressure` 调节笔压起伏。

## 单色套印 · Monochrome Print (`tonal`)

默认使用橙色系。不同造型共享同一组十档油墨，从深棕、橙色、浅杏、麦黄到纸白。主色取 30°，每档保留参考色的色相偏移。造型的颜色角色决定候选色，可见面积和邻接对比决定最终选择。内部可以留白，露在外面的线条优先用深色。成品用白底。

```sh
python check_harbor.py --style tonal --size 768 --out out/orange
python render.py harbor --style tonal --hue 211 --out out/blue
```

`--hue` 接受 0 至 360 之间的角度，不含 360。换色时维持每档的加权灰度和部件分配。不同颜色请使用不同的 --out，避免同名输出被覆盖。Python 可调用 `adapt(scene, "tonal", size=768, hue=30)`。原始色板和色相基准在 styles/tonal.json 中。运行时无需参考图。

print 配置中的 grain 控制纸纹，wear 控制掉墨和深色斑点，wander 控制边缘起伏，engraving 控制短刻线，pressure 控制笔画粗细变化。小尺寸会关闭刻线和局部反白细边，保留主体与关键符号。

## 浓色彩铅 · Bold Pencil (`pencil`)

用有方向的排线叠加色块，保留局部纸白。`styles/pencil.json` 中 `pencil.diameter` 调整笔触宽度，`spacing` 调整间距，`grain` 调整纸纹。`linen` 使用较轻的薄涂和擦揉。

## 雾感彩铅 · Misty Pencil (`linen`)

`python render.py panda mail_bot rocket --style linen --size 768` 可以一次生成一套。不改原造型即可切换，换成 `--scene my_icon.json` 可画自己的造型。

从物件的主色提取色相，落到雾蓝、浅桃、燕麦、灰绿等低饱和色阶。主要色面共享米白亮部、冷色阴影和浅桃反光，眼睛和符号保留深浅反差。运笔顺着部件比例变向，局部排线、断续的轮廓复笔和轻擦形成纸上半透的效果。每张贴纸输出不透明 RGB PNG。

`styles/linen.json` 里 `tones.tint` 调节色调统一程度，`tones.bloom` 控制冷暖反光。`brush.veil` 越小，下层透得越多。`feather` 控制边缘过渡，`smudge` 调节擦揉程度，`drag` 调节排线。

## 油性粉彩 · Oil Pastel (`crayon`)

`python render.py elephant cat robot laptop --style crayon --size 768` 生成白底油画棒贴纸。也可以用 `--scene` 加载自己的造型。固定 `--seed 41` 可复现同一轮笔触，换种子会改变笔压和碎屑分布。

`styles/crayon.json` 中每组色阶依次用于浅底、侧锋、回笔和笔尖。大色块用侧锋铺色，边缘用同色系重描，细线和五官按底色调整对比度。修改 `brush` 中的 `rim` 控制描边宽度，`tooth` 控制露底颗粒，`drag` 控制侧擦纹，`wobble` 控制手绘偏移，`retrace` 控制复笔。

## 颗粒水彩 · Grainy Watercolor (`wash`)

styles/wash.json 中每种颜料有深、中、浅三档。以可见面积最大的 base 面的固有色选取暖色、草木、矿物或浆果色组。缺少 base 时使用矿物色组。细小强调色和符号会参考下层与较大邻接面调整颜色。

| 参数 | 调整效果 |
|---|---|
| grain | 纸粒与局部颜料浓淡 |
| bloom | 大片水痕和局部明暗变化 |
| pool | 边缘积色深度 |
| wander | 湿边起伏 |
| bleed | 晕染宽度，取正值 |
| glaze | 重叠处的叠染深度 |

先检查 flat 的大色块，再检查水彩边缘、颗粒和笔触。参考图纸色记录在配置中，导出时统一合成在白底上。

## 流光玻璃 · Liquid Glass (`liquid`)

层层叠加玻璃表面，使用统一的光场表现折射和边缘高光。在 `styles/liquid.json` 的 `apple` 配置组中，`refraction` 调节折射，`edge` 调节边缘，`shadow` 调节阴影。这里沿用配置键名，以兼容已有参数文件。
