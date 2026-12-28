---
name: codeartist-research-redraw
description: CodeArtist Research 照照片、草图或插画重绘指定主体，保留姿态、道具和遮挡，支持同一造型换画风。图片仅提供画法时用 codeartist-research-style，文字绘图用 codeartist-research-draw。
---

# 有图重绘

看原图，认准主体的剪影、比例、朝向和关键接触点。素材表只取用户指定部分，保留多物件的相对位置。由你按[造型语法](references/drawing.md)写一个可编辑的 Python 函数 `draw(d)`，先大形再细节，按遮挡顺序画。保存成独立的 `.py` 文件，重复部件用循环或辅助函数。只执行自己编写或已审查可信的源码。照片用于观察，不能直接传给 `--scene`。

S 为本技能目录。`--style` 直接接受中文名、英文全名或 ID。直接按目标尺寸渲染，多个画风重复传 `--style`，共用这份造型。

```sh
python -X utf8 "S/scripts/icon.py" --scene subject.py --style pencil
```

把成品和原图对照，检查轮廓、表情、握持与遮挡。有偏差就修对应部件。交付 PNG 和 `.py` 原稿，注明明显简化之处。只有用户要求时才加入造型库。