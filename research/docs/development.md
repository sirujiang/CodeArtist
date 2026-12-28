# 开发指南

所有命令在仓库的 `research/` 目录执行。测试使用 `python -m unittest -v`。默认导出时将内部透明工作层合成至实色背景。

## 渲染流程

1. `prototypes.build` 生成 512 单位的场景。造型代码一般在 100 × 100 坐标内编写，原点在左上。
2. `planning.analyze` 在 512 网格计算可见区域、共享边界、主要下层和外轮廓。测量使用不透明遮挡近似，绘制仍保留叠层。画布外的操作不进入计划。小于 1.35 输出像素的装饰可被省略。
3. `styles/<风格>.plan(scene, cfg)` 根据材质、部件功能和几何信息规划画法。可用 `render.plan` 独立查看计划。这里计算的可见面积先于风格自己的省略规则。
4. `apply(doc, cfg, size, seed)` 接收已规划、过滤的操作，返回 Pillow RGBA 工作层。外部调用使用 `render.adapt` 或 `render.render`，两者都按风格配置中的 background 合成为不透明 RGB，默认白底。

```python
from prototypes import build
from render import adapt, plan

scene = build("robot", tilt=8, colors={"base": "579EDC"})
print(plan(scene, "wash", 256)["palette"])
for style in ("wash", "liquid", "muji", "sunday"):
    adapt(scene, style, size=768, seed=41).save(f"robot-{style}.png")
```

## 添加造型

在 prototypes 已注册的模块中编写同名函数，并把 `"badge": ("徽章", "office", "奖章 badge", {})` 加到该模块的 CATALOG。四项依次是唯一中文名、子类、空格分隔的标签和原生色覆盖。新模块还需在 prototypes/__init__.py 导入并加入注册循环。draw 定义闭合面，line 定义笔画，按绘制次序叠放。旧调用方式仍可用。

```python
def badge(d):
    d.scene["category"] = "mechanical"
    with d.group(key="front"):
        d.box("case", "base", 20, 20, 60, 60, 10, key="shell", material="glass")
        d.oval("button", "accent", 50, 50, 12, purpose="accent")
        d.line("tick", [(44, 50), (49, 55), (57, 45)], 2, "ink", purpose="symbol")
```

- key 用于稳定标识。未指定时采用分组、feature 和同类出现序号。会重排或增删的同类部件应显式指定不同的 key。
- feature 默认为部件名的小写形式。若显示名可变，请固定 feature 和 key。purpose 可选 body、structure、symbol、accent、line、ornament。
- material 可指定 glass、inlay、mark。scale_width=True 时线宽跟随局部缩放，默认只跟随基础坐标归一化。
- Liquid Glass 根据源颜色和统一光场着色，玻璃效果使用固定光照模拟。Burgundy Ink 根据下层墨色选择正画或反白。

## 添加风格

在 styles 中添加同名的 .json 和 .py。可选的 plan 函数向操作副本写入绘制决策，保留原始点列和元数据。apply 负责执行绘制。不要按测试场景名或固定坐标写分支。直接用目标主体出图并检查效果。

## 可选的 Harbor 回归验证

这组检查只供维护引擎时使用，日常出图和画风开发无需运行。它使用 prototypes/harbor.py 中三个参数不变的场景。

```sh
python check_harbor.py --style wash
python check_harbor.py --style wash --size 64 --out out/small
python -m unittest -v
```

默认输出到 out/harbor，尺寸 256 px。每个场景保存 PNG 和带检查结果的 JSON。给所有操作提供 rgb 计划色的画风还会导出不含纹理的配色图。大图复现用 `python check_harbor.py --style wash --size 768 --seed 41`。

| 场景 | 自动检查 | 目视检查 |
|---|---|---|
| laptop | 两个尖括号和斜杠 | 指示灯区分、屏幕层次与键盘缝隙 |
| robot | 两只眼睛和微笑 | 关节连接、面罩反白和躯干遮挡 |
| cat | 两只眼睛和鼻子 | 脸部弧线、尾巴层次与胡须收笔 |

检查器要求 64 px 以上（含 64）。在白底合成后比较每个标记中心与周围一圈的灰度中位数，差值至少 20/255。以任一通道与纸色相差超过 22 的像素估算可见边距，要求至少 1 像素。任一标记缺失、对比度不足或触边，命令返回非零状态。这些阈值是回归警报，仍要看整组图的视觉重量、颜色和表情。

### 画风注册与取色记录

`styles/` 下的同名 Python 模块和 JSON 由渲染器发现。在 `styles/__init__.py` 的 `STYLE_NAMES` 登记四字中文名和双词英文名，即可同步更新 `--list-styles` 和图鉴。没有登记名称时会显示原 ID。

开发技能会在本地生成可选的 `research/<id>/` 取色统计。此目录默认由 Git 忽略。缺少它时仍可渲染和运行 Harbor，参考色相对比只在有取色记录时可用。
