---
name: codeartist-research-draw
description: CodeArtist Research 按文字、名称、ID 或 Python 造型绘制科研配图、图标和贴纸。可复用、修改或新建造型。照图重建主体用 codeartist-research-redraw，开发新画风用 codeartist-research-style。
---

# 无图绘制

已知库 ID 或完整中文名就直接出图。只对不确定的主体用 `--find` 批量查询，按姿势和道具核对候选。没有合适的造型就按描述写一个 Python 函数 `draw(d)`，不让用户补图。改现有造型时先用 `--export-only` 取原稿，另存后修改。需要写造型再读[造型语法](references/drawing.md)。

S 为本技能目录。`--style` 直接接受中文名、英文全名或 ID。按用户要求替换主体与画风，可混用库 ID 和 `--scene subject.py`。只运行自己编写或已审查可信的 Python 源码。

```sh
python -X utf8 "S/scripts/icon.py" microscope satellite --style 雾感彩铅
```

只换主色用 `--hue 218` 等色相角。默认每个主体出一张不透明 PNG。看成品的轮廓、识别点和成套比例，确认后交付。新画的造型保留 `.py` 原稿。用户要库中造型的源文件时加 `--source`。