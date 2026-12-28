---
name: codeartist-research-style
description: CodeArtist Research 从参考图提炼配色、笔触和材质，开发或调整可复用画风。照图重建主体用 codeartist-research-redraw，直接使用已有画风用 codeartist-research-draw。
---

# 开发画风

先分清造型与画法。保留参考中最有辨识度的配色、边缘、笔触和明暗层次。只换现有单色套印的主色时直接用 `--hue`，无需新建画风。

S 为本技能目录，R 为可信引擎目录（CodeArtist 仓库中的 `research/` 或独立项目根目录）。修改现有画风直接读其 Python 和 JSON。新建时可从参考图起稿，STYLE 换成短英文 ID。

```sh
python -X utf8 "S/scripts/start.py" "reference.jpg" STYLE --root "R"
```

起稿只生成配色草案。按[渲染接口](references/rendering.md)实现 `styles/STYLE.py` 的分色与笔刷，参数放同名 JSON。整套共用一种画法，保留关键细节和实底，禁止为特定造型写例外。新画风在 `styles/__init__.py` 登记四字中文名与双词英文名。

直接画用户要的主体，复用这张成品检查笔触、层次和小尺寸可读性。只开发画风、没指定主体时选一个合适的造型展示。有问题才按[视觉诊断](references/medium.md)修正。交付画风 ID、代码、参数和实际效果。