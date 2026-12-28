# CodeArtist Research 绘制接口

Python 3.10+，安装 numpy、opencv-python、Pillow。S 为技能目录，R 为引擎根目录。使用 S/scripts/icon.py，显式传入 --root 时只使用指定目录。否则依次检查 CODEARTIST_RESEARCH_ROOT、技能所属项目、当前工作目录、同级 codeartist-research-draw/assets/engine 和本技能的 assets/engine。只使用可信项目。

- 可混用库 ID 和多个 --scene subject.py，每个 ID 唯一。只在需要检索时用 --find。默认输出 768 像素、seed 41、sunday，重复 --style 可选多种，--all 选择全部，--hue 210 直接用单色套印。
- 按画面选择。sunday 童趣卡通，muji 酒红墨绘，tonal 单色套印，pencil 浓色彩铅，linen 雾感彩铅，crayon 油性粉彩，wash 颗粒水彩，liquid 流光玻璃。以 --find 实际返回为准。
- 省略 --out 会在 out/ 下自动新建目录。指定时使用新的或空的目录。默认只有 png/，命令返回保存路径。--source 额外导出 source/ 下的单文件 Python 原稿，--export-only 只导出造型。
- 开发排错才加 --proof，附带源文件、64 像素直绘、灰阶、预览板和 manifest.json。inspect 是人工复查提示。trace 用于诊断，不能作为造型输入。

## 单文件 Python 造型

只运行自己编写或已审查可信的代码。不要加载外部图片、依赖旁边的脚本或在导入时出图。把辅助函数和循环放进同一文件。保存为 `radio.py`。文件名是默认 ID，也可以在文件中指定 `ID`。`COLORS` 可选，用于覆盖原生色。每个造型只需提供 `draw(d)`，坐标范围为 0 到 100。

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
python -X utf8 "S/scripts/icon.py" --scene radio.py --style linen --style wash
```

画布 100×100，左上为原点。常留 6–10 单位空白。用小写英文和下划线作为文件名。类别写在 d.scene["category"] 中，可取 animal、aquatic、mechanical、object 等。COLORS 是可选的六位 RGB 覆盖。色彩角色 ink、glint、cream、base、secondary、shade、accent、gold、skin、blush、leaf、water、patch。角色影响分色，原生色不保证等于输出色。

- 按从后到前顺序。oval 用中心和半径，box 用左上角、宽、高、圆角半径。draw 自动闭合，line 在路径后给宽度及色彩角色。路径首对为起点，后续坐标对为直线。Q 加两对，C 加三对。不要写 M、L、Z 或省略小数的前导 0。
- group 支持 x、y、angle 角度、flip 取 -1 水平镜像、scale 等比缩放。旋转围绕局部原点。小部件可用 scale_width 让笔宽跟随局部缩放。给会增删、调序的部件稳定 key。
- purpose 可用 body、structure、symbol、accent、line、ornament。眼鼻、关键表情和图形标志用 symbol。装饰可以标 ornament。内耳和腮红等贴合色块可用 material 为 mark。玻璃嵌件用 glass。浅图案变黑时检查下层明度和 symbol，避免把大块填色当五官。例如雾感彩铅 把吊篮画成蓝灰时，想保留麦色可把主体分给 gold，背光处用 patch。相邻两块同色时先看大色面，再试 secondary。inspect 只检查信号，不判断颜色是否符合参考。不要为某个风格另造一份几何。
