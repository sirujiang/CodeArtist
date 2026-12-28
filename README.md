<div align="center">

<p align="center"><img src="CodeArtist-website/assets/codeartist-cover.png" alt="CodeArtist — executable programs as transferable art" width="100%"></p>

<h2 align="center">Executable Programs as Transferable Art</h2>

<p>
  <a href="https://sirujiang.github.io/CodeArtist/"><img src="assets/readme/website-link.svg" alt="Visit the official website" height="38"></a>
  &nbsp;
  <a href="https://arxiv.org/abs/2611.38908"><img src="assets/readme/paper-link.svg" alt="Read the paper on arXiv" height="38"></a>
</p>


</div>

CodeArtist turns a painting style into reusable Python code. The scene defines **what moves and where**. The renderer chooses **colors, brushstrokes and texture**. Different coding agents can use the same style without access to the original painting.

## News

- **2026-12-28** · [CodeArtist Research](#scientific-illustration) adds 200 shapes, 8 styles and 3 agent skills for drawing from text, redrawing references and creating new styles.
- **2026-12-17** · We released **CodeArtist** with 2 agent skills and a bilingual [gallery of 24 styles](#style-gallery).

## Start with your agent

Open this repository in a coding agent that can run Python. Pick a task and copy either prompt.

### 1. Paint or animate · 使用已有风格

[codeartist](skills/codeartist/SKILL.md) · [Browse 24 styles ↓](#style-gallery)

```text
Read AGENTS.md and set up CodeArtist. Paint a bookshop on a rainy evening.
Show me the same scene in Lashley, Starry Night and Water Lilies.
Save the editable Python scene.
```

```text
阅读 AGENTS.md 并安装 CodeArtist。画一家雨夜的书店，保持构图不变，
分别用 Lashley、星月夜和睡莲渲染，给我三张对比图和可编辑的 Python 源码。
```

### 2. Create a style · 创建新风格

[codeartist-style-lab](skills/codeartist-style-lab/SKILL.md) · Supply a painting you have permission to use.

```text
Read AGENTS.md and use codeartist-style-lab to study my painting.
Turn its palette and brushwork into a reusable style. Test it on two
unrelated scenes without access to the painting.
```

```text
阅读 AGENTS.md，用 codeartist-style-lab 分析我提供的画作，把配色和笔触
写成可复用的新风格。断开原图访问后，用两个不同场景验证。
```

<details>
<summary><b>Run locally with Python 3.10+</b></summary>

From the repository root, use a [virtual environment](AGENTS.md) and run

```sh
python -m pip install -e "./engine[video]"
python -m artstyle styles
```

Save the [minimal scene](skills/codeartist/SKILL.md#author-a-scene) as `scene.py`, then render a preview.

```sh
python -m artstyle create scene.py --style starry_night --output out/art.png
```

Only run trusted scene scripts. Rendering runs locally without an API key.

</details>

## Scientific Illustration

<p align="center"><a href="https://sirujiang.github.io/CodeArtist/science.html"><img src="CodeArtist-website/assets/research-cover.webp" alt="A colored pencil rocket between a ringed planet and a satellite" width="60%"></a></p>

Open the [research branch](https://github.com/sirujiang/CodeArtist/tree/research/) in your coding agent. Ask it to read [AGENTS.md](https://github.com/sirujiang/CodeArtist/blob/research/AGENTS.md) and set up CodeArtist Research. Pick a task and copy either prompt.

### 1. Draw from text · 文字绘图

[codeartist-research-draw](https://github.com/sirujiang/CodeArtist/blob/research/skills/codeartist-research-draw/SKILL.md) · [200 shapes × 8 styles](https://sirujiang.github.io/CodeArtist/science.html)

```text
Use codeartist-research-draw to draw an animal cell and a satellite
in Misty Pencil. Save each as a separate PNG.
```

```text
用 codeartist-research-draw 画一个动物细胞和一颗人造卫星，
用雾感彩铅，分别保存为 PNG。
```

#### Selected examples

| Style | Cell | Satellite | Robot | Fox | DNA | Rocket | Globe | Idea |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Playful Cartoon | <img src="CodeArtist-website/assets/science/sunday/cell.webp" alt="cell in Playful Cartoon" width="90"> | <img src="CodeArtist-website/assets/science/sunday/satellite.webp" alt="satellite in Playful Cartoon" width="90"> | <img src="CodeArtist-website/assets/science/sunday/robot.webp" alt="robot in Playful Cartoon" width="90"> | <img src="CodeArtist-website/assets/science/sunday/fox.webp" alt="fox in Playful Cartoon" width="90"> | <img src="CodeArtist-website/assets/science/sunday/dna.webp" alt="dna in Playful Cartoon" width="90"> | <img src="CodeArtist-website/assets/science/sunday/rocket.webp" alt="rocket in Playful Cartoon" width="90"> | <img src="CodeArtist-website/assets/science/sunday/globe.webp" alt="globe in Playful Cartoon" width="90"> | <img src="CodeArtist-website/assets/science/sunday/brain_bulb.webp" alt="brain_bulb in Playful Cartoon" width="90"> |
| Burgundy Ink | <img src="CodeArtist-website/assets/science/muji/cell.webp" alt="cell in Burgundy Ink" width="90"> | <img src="CodeArtist-website/assets/science/muji/satellite.webp" alt="satellite in Burgundy Ink" width="90"> | <img src="CodeArtist-website/assets/science/muji/robot.webp" alt="robot in Burgundy Ink" width="90"> | <img src="CodeArtist-website/assets/science/muji/fox.webp" alt="fox in Burgundy Ink" width="90"> | <img src="CodeArtist-website/assets/science/muji/dna.webp" alt="dna in Burgundy Ink" width="90"> | <img src="CodeArtist-website/assets/science/muji/rocket.webp" alt="rocket in Burgundy Ink" width="90"> | <img src="CodeArtist-website/assets/science/muji/globe.webp" alt="globe in Burgundy Ink" width="90"> | <img src="CodeArtist-website/assets/science/muji/brain_bulb.webp" alt="brain_bulb in Burgundy Ink" width="90"> |
| Monochrome Print | <img src="CodeArtist-website/assets/science/tonal/cell.webp" alt="cell in Monochrome Print" width="90"> | <img src="CodeArtist-website/assets/science/tonal/satellite.webp" alt="satellite in Monochrome Print" width="90"> | <img src="CodeArtist-website/assets/science/tonal/robot.webp" alt="robot in Monochrome Print" width="90"> | <img src="CodeArtist-website/assets/science/tonal/fox.webp" alt="fox in Monochrome Print" width="90"> | <img src="CodeArtist-website/assets/science/tonal/dna.webp" alt="dna in Monochrome Print" width="90"> | <img src="CodeArtist-website/assets/science/tonal/rocket.webp" alt="rocket in Monochrome Print" width="90"> | <img src="CodeArtist-website/assets/science/tonal/globe.webp" alt="globe in Monochrome Print" width="90"> | <img src="CodeArtist-website/assets/science/tonal/brain_bulb.webp" alt="brain_bulb in Monochrome Print" width="90"> |
| Bold Pencil | <img src="CodeArtist-website/assets/science/pencil/cell.webp" alt="cell in Bold Pencil" width="90"> | <img src="CodeArtist-website/assets/science/pencil/satellite.webp" alt="satellite in Bold Pencil" width="90"> | <img src="CodeArtist-website/assets/science/pencil/robot.webp" alt="robot in Bold Pencil" width="90"> | <img src="CodeArtist-website/assets/science/pencil/fox.webp" alt="fox in Bold Pencil" width="90"> | <img src="CodeArtist-website/assets/science/pencil/dna.webp" alt="dna in Bold Pencil" width="90"> | <img src="CodeArtist-website/assets/science/pencil/rocket.webp" alt="rocket in Bold Pencil" width="90"> | <img src="CodeArtist-website/assets/science/pencil/globe.webp" alt="globe in Bold Pencil" width="90"> | <img src="CodeArtist-website/assets/science/pencil/brain_bulb.webp" alt="brain_bulb in Bold Pencil" width="90"> |
| Misty Pencil | <img src="CodeArtist-website/assets/science/linen/cell.webp" alt="cell in Misty Pencil" width="90"> | <img src="CodeArtist-website/assets/science/linen/satellite.webp" alt="satellite in Misty Pencil" width="90"> | <img src="CodeArtist-website/assets/science/linen/robot.webp" alt="robot in Misty Pencil" width="90"> | <img src="CodeArtist-website/assets/science/linen/fox.webp" alt="fox in Misty Pencil" width="90"> | <img src="CodeArtist-website/assets/science/linen/dna.webp" alt="dna in Misty Pencil" width="90"> | <img src="CodeArtist-website/assets/science/linen/rocket.webp" alt="rocket in Misty Pencil" width="90"> | <img src="CodeArtist-website/assets/science/linen/globe.webp" alt="globe in Misty Pencil" width="90"> | <img src="CodeArtist-website/assets/science/linen/brain_bulb.webp" alt="brain_bulb in Misty Pencil" width="90"> |
| Oil Pastel | <img src="CodeArtist-website/assets/science/crayon/cell.webp" alt="cell in Oil Pastel" width="90"> | <img src="CodeArtist-website/assets/science/crayon/satellite.webp" alt="satellite in Oil Pastel" width="90"> | <img src="CodeArtist-website/assets/science/crayon/robot.webp" alt="robot in Oil Pastel" width="90"> | <img src="CodeArtist-website/assets/science/crayon/fox.webp" alt="fox in Oil Pastel" width="90"> | <img src="CodeArtist-website/assets/science/crayon/dna.webp" alt="dna in Oil Pastel" width="90"> | <img src="CodeArtist-website/assets/science/crayon/rocket.webp" alt="rocket in Oil Pastel" width="90"> | <img src="CodeArtist-website/assets/science/crayon/globe.webp" alt="globe in Oil Pastel" width="90"> | <img src="CodeArtist-website/assets/science/crayon/brain_bulb.webp" alt="brain_bulb in Oil Pastel" width="90"> |
| Grainy Watercolor | <img src="CodeArtist-website/assets/science/wash/cell.webp" alt="cell in Grainy Watercolor" width="90"> | <img src="CodeArtist-website/assets/science/wash/satellite.webp" alt="satellite in Grainy Watercolor" width="90"> | <img src="CodeArtist-website/assets/science/wash/robot.webp" alt="robot in Grainy Watercolor" width="90"> | <img src="CodeArtist-website/assets/science/wash/fox.webp" alt="fox in Grainy Watercolor" width="90"> | <img src="CodeArtist-website/assets/science/wash/dna.webp" alt="dna in Grainy Watercolor" width="90"> | <img src="CodeArtist-website/assets/science/wash/rocket.webp" alt="rocket in Grainy Watercolor" width="90"> | <img src="CodeArtist-website/assets/science/wash/globe.webp" alt="globe in Grainy Watercolor" width="90"> | <img src="CodeArtist-website/assets/science/wash/brain_bulb.webp" alt="brain_bulb in Grainy Watercolor" width="90"> |
| Liquid Glass | <img src="CodeArtist-website/assets/science/liquid/cell.webp" alt="cell in Liquid Glass" width="90"> | <img src="CodeArtist-website/assets/science/liquid/satellite.webp" alt="satellite in Liquid Glass" width="90"> | <img src="CodeArtist-website/assets/science/liquid/robot.webp" alt="robot in Liquid Glass" width="90"> | <img src="CodeArtist-website/assets/science/liquid/fox.webp" alt="fox in Liquid Glass" width="90"> | <img src="CodeArtist-website/assets/science/liquid/dna.webp" alt="dna in Liquid Glass" width="90"> | <img src="CodeArtist-website/assets/science/liquid/rocket.webp" alt="rocket in Liquid Glass" width="90"> | <img src="CodeArtist-website/assets/science/liquid/globe.webp" alt="globe in Liquid Glass" width="90"> | <img src="CodeArtist-website/assets/science/liquid/brain_bulb.webp" alt="brain_bulb in Liquid Glass" width="90"> |

#### Change the palette · 更改配色

Monochrome Print uses one hue at a time. Each row takes its hue from a classic Office accent color.

```text
Use codeartist-research-draw with Monochrome Print for satchel,
planet, reader_bot, plant_cell, penguin and blueprint. Use hues 215, 0, 80, 265,
192 and 26. Save a separate folder for each hue.
```

```text
用 codeartist-research-draw 的单色套印画书包、行星、读书机器人、
植物细胞、企鹅和蓝图。主色相依次用 215、0、80、265、192、26 度，
每种颜色单独存一个文件夹。
```

| Office | Satchel | Planet | Reader Bot | Plant Cell | Penguin | Blueprint |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Blue | <img src="assets/research/blue-satchel.webp" alt="Blue satchel" width="124"> | <img src="assets/research/blue-planet.webp" alt="Blue planet" width="124"> | <img src="assets/research/blue-reader_bot.webp" alt="Blue reader bot" width="124"> | <img src="assets/research/blue-plant_cell.webp" alt="Blue plant cell" width="124"> | <img src="assets/research/blue-penguin.webp" alt="Blue penguin" width="124"> | <img src="assets/research/blue-blueprint.webp" alt="Blue blueprint" width="124"> |
| Red | <img src="assets/research/red-satchel.webp" alt="Red satchel" width="124"> | <img src="assets/research/red-planet.webp" alt="Red planet" width="124"> | <img src="assets/research/red-reader_bot.webp" alt="Red reader bot" width="124"> | <img src="assets/research/red-plant_cell.webp" alt="Red plant cell" width="124"> | <img src="assets/research/red-penguin.webp" alt="Red penguin" width="124"> | <img src="assets/research/red-blueprint.webp" alt="Red blueprint" width="124"> |
| Green | <img src="assets/research/green-satchel.webp" alt="Green satchel" width="124"> | <img src="assets/research/green-planet.webp" alt="Green planet" width="124"> | <img src="assets/research/green-reader_bot.webp" alt="Green reader bot" width="124"> | <img src="assets/research/green-plant_cell.webp" alt="Green plant cell" width="124"> | <img src="assets/research/green-penguin.webp" alt="Green penguin" width="124"> | <img src="assets/research/green-blueprint.webp" alt="Green blueprint" width="124"> |
| Purple | <img src="assets/research/purple-satchel.webp" alt="Purple satchel" width="124"> | <img src="assets/research/purple-planet.webp" alt="Purple planet" width="124"> | <img src="assets/research/purple-reader_bot.webp" alt="Purple reader bot" width="124"> | <img src="assets/research/purple-plant_cell.webp" alt="Purple plant cell" width="124"> | <img src="assets/research/purple-penguin.webp" alt="Purple penguin" width="124"> | <img src="assets/research/purple-blueprint.webp" alt="Purple blueprint" width="124"> |
| Aqua | <img src="assets/research/aqua-satchel.webp" alt="Aqua satchel" width="124"> | <img src="assets/research/aqua-planet.webp" alt="Aqua planet" width="124"> | <img src="assets/research/aqua-reader_bot.webp" alt="Aqua reader bot" width="124"> | <img src="assets/research/aqua-plant_cell.webp" alt="Aqua plant cell" width="124"> | <img src="assets/research/aqua-penguin.webp" alt="Aqua penguin" width="124"> | <img src="assets/research/aqua-blueprint.webp" alt="Aqua blueprint" width="124"> |
| Orange | <img src="assets/research/orange-satchel.webp" alt="Orange satchel" width="124"> | <img src="assets/research/orange-planet.webp" alt="Orange planet" width="124"> | <img src="assets/research/orange-reader_bot.webp" alt="Orange reader bot" width="124"> | <img src="assets/research/orange-plant_cell.webp" alt="Orange plant cell" width="124"> | <img src="assets/research/orange-penguin.webp" alt="Orange penguin" width="124"> | <img src="assets/research/orange-blueprint.webp" alt="Orange blueprint" width="124"> |

### 2. Redraw from a reference · 素材重绘

[codeartist-research-redraw](https://github.com/sirujiang/CodeArtist/blob/research/skills/codeartist-research-redraw/SKILL.md) · Attach the image you want to redraw.

```text
Use codeartist-research-redraw to redraw the dog at the easel.
Keep the brush touching the canvas and the palette in the other paw.
Save the editable Python drawing and render it in all eight styles.
```

```text
用 codeartist-research-redraw 重绘这只画画的小狗。保留画笔接触画布、
另一只爪子托着调色盘的姿势。保存可编辑的 Python 造型，用八种画风分别出图。
```

| Reference | Playful Cartoon | Burgundy Ink |
| :---: | :---: | :---: |
| <img src="assets/research/original.png" alt="Original" width="300"> | <img src="assets/research/sunday.png" alt="Playful Cartoon" width="300"> | <img src="assets/research/muji.png" alt="Burgundy Ink" width="300"> |

| Monochrome Print | Bold Pencil | Misty Pencil |
| :---: | :---: | :---: |
| <img src="assets/research/tonal.png" alt="Monochrome Print" width="300"> | <img src="assets/research/pencil.png" alt="Bold Pencil" width="300"> | <img src="assets/research/linen.png" alt="Misty Pencil" width="300"> |

| Oil Pastel | Grainy Watercolor | Liquid Glass |
| :---: | :---: | :---: |
| <img src="assets/research/crayon.png" alt="Oil Pastel" width="300"> | <img src="assets/research/wash.png" alt="Grainy Watercolor" width="300"> | <img src="assets/research/liquid.png" alt="Liquid Glass" width="300"> |

[The Little Painter](https://github.com/sirujiang/CodeArtist/blob/research/research/examples/studio/artist.py) · One drawing, eight renderings.

### 3. Create a style · 创建新画风

[codeartist-research-style](https://github.com/sirujiang/CodeArtist/blob/research/skills/codeartist-research-style/SKILL.md) · Attach a style reference you have permission to use.

```text
Use codeartist-research-style to study the deep blues, warm lamplight
and short diagonal strokes in this painting. Create a reusable style
called Blue Hour. Draw a planet, a telescope and a satellite on white.
Save each icon separately along with the style code and palette.
```

```text
用 codeartist-research-style 学习这幅画里的深蓝阴影、暖黄灯光和斜向短笔触，
做成可复用的“暮蓝灯影”画风。用它画行星、望远镜和卫星三个白底小图标，
分别保存，附上画风代码和色板。
```

| Style reference | Planet | Telescope | Satellite |
| :---: | :---: | :---: | :---: |
| <img src="assets/research/blue-hour.jpg" alt="Lamplight at dusk" width="215"> | <img src="assets/research/blue-hour-planet.png" alt="Planet" width="215"> | <img src="assets/research/blue-hour-telescope.png" alt="Telescope" width="215"> | <img src="assets/research/blue-hour-satellite.png" alt="Satellite" width="215"> |

## Style gallery

Same harbor, 24 ways to paint it. Copy a style ID into your prompt or pass it to `--style`. Reference paintings are shown for comparison only. The renderer never reads them.

<table>
<thead><tr><th>Reference → CodeArtist</th><th>Reference → CodeArtist</th></tr></thead>
<tbody>
<tr><td align="center" width="50%"><img src="assets/style-gallery/starry_night-reference.jpg" width="45%" alt="starry_night reference"> <img src="assets/style-gallery/starry_night-harbor.png" width="49%" alt="starry_night harbor"><br><code>starry_night</code></td><td align="center" width="50%"><img src="assets/style-gallery/the_scream-reference.jpg" width="45%" alt="the_scream reference"> <img src="assets/style-gallery/the_scream-harbor.png" width="49%" alt="the_scream harbor"><br><code>the_scream</code></td></tr>
<tr><td align="center" width="50%"><img src="assets/style-gallery/impression_sunrise-reference.jpg" width="45%" alt="impression_sunrise reference"> <img src="assets/style-gallery/impression_sunrise-harbor.png" width="49%" alt="impression_sunrise harbor"><br><code>impression_sunrise</code></td><td align="center" width="50%"><img src="assets/style-gallery/monet_water_lilies-reference.jpg" width="45%" alt="monet_water_lilies reference"> <img src="assets/style-gallery/monet_water_lilies-harbor.png" width="49%" alt="monet_water_lilies harbor"><br><code>monet_water_lilies</code></td></tr>
<tr><td align="center" width="50%"><img src="assets/style-gallery/irises-reference.jpg" width="45%" alt="irises reference"> <img src="assets/style-gallery/irises-harbor.png" width="49%" alt="irises harbor"><br><code>irises</code></td><td align="center" width="50%"><img src="assets/style-gallery/sunflowers-reference.jpg" width="45%" alt="sunflowers reference"> <img src="assets/style-gallery/sunflowers-harbor.png" width="49%" alt="sunflowers harbor"><br><code>sunflowers</code></td></tr>
<tr><td align="center" width="50%"><img src="assets/style-gallery/cafe_terrace_at_night-reference.jpg" width="45%" alt="cafe_terrace_at_night reference"> <img src="assets/style-gallery/cafe_terrace_at_night-harbor.png" width="49%" alt="cafe_terrace_at_night harbor"><br><code>cafe_terrace_at_night</code></td><td align="center" width="50%"><img src="assets/style-gallery/woman_with_parasol-reference.jpg" width="45%" alt="woman_with_parasol reference"> <img src="assets/style-gallery/woman_with_parasol-harbor.png" width="49%" alt="woman_with_parasol harbor"><br><code>woman_with_parasol</code></td></tr>
<tr><td align="center" width="50%"><img src="assets/style-gallery/harmony_in_red-reference.jpg" width="45%" alt="harmony_in_red reference"> <img src="assets/style-gallery/harmony_in_red-harbor.png" width="49%" alt="harmony_in_red harbor"><br><code>harmony_in_red</code></td><td align="center" width="50%"><img src="assets/style-gallery/open_window-reference.jpg" width="45%" alt="open_window reference"> <img src="assets/style-gallery/open_window-harbor.png" width="49%" alt="open_window harbor"><br><code>open_window</code></td></tr>
<tr><td align="center" width="50%"><img src="assets/style-gallery/goldfish-reference.jpg" width="45%" alt="goldfish reference"> <img src="assets/style-gallery/goldfish-harbor.png" width="49%" alt="goldfish harbor"><br><code>goldfish</code></td><td align="center" width="50%"><img src="assets/style-gallery/jack_pine-reference.jpg" width="45%" alt="jack_pine reference"> <img src="assets/style-gallery/jack_pine-harbor.png" width="49%" alt="jack_pine harbor"><br><code>jack_pine</code></td></tr>
<tr><td align="center" width="50%"><img src="assets/style-gallery/lashley-reference.jpg" width="45%" alt="lashley reference"> <img src="assets/style-gallery/lashley-harbor.png" width="49%" alt="lashley harbor"><br><code>lashley</code></td><td align="center" width="50%"><img src="assets/style-gallery/gordonhunt-reference.jpg" width="45%" alt="gordonhunt reference"> <img src="assets/style-gallery/gordonhunt-harbor.png" width="49%" alt="gordonhunt harbor"><br><code>gordonhunt</code></td></tr>
<tr><td align="center" width="50%"><img src="assets/style-gallery/kurtis-reference.jpg" width="45%" alt="kurtis reference"> <img src="assets/style-gallery/kurtis-harbor.png" width="49%" alt="kurtis harbor"><br><code>kurtis</code></td><td align="center" width="50%"><img src="assets/style-gallery/cezanne-reference.jpg" width="45%" alt="cezanne reference"> <img src="assets/style-gallery/cezanne-harbor.png" width="49%" alt="cezanne harbor"><br><code>cezanne</code></td></tr>
<tr><td align="center" width="50%"><img src="assets/style-gallery/luigi_loir-reference.jpg" width="45%" alt="luigi_loir reference"> <img src="assets/style-gallery/luigi_loir-harbor.png" width="49%" alt="luigi_loir harbor"><br><code>luigi_loir</code></td><td align="center" width="50%"><img src="assets/style-gallery/denis_krupchatnikov-reference.jpg" width="45%" alt="denis_krupchatnikov reference"> <img src="assets/style-gallery/denis_krupchatnikov-harbor.png" width="49%" alt="denis_krupchatnikov harbor"><br><code>denis_krupchatnikov</code></td></tr>
<tr><td align="center" width="50%"><img src="assets/style-gallery/kitagishi-reference.jpg" width="45%" alt="kitagishi reference"> <img src="assets/style-gallery/kitagishi-harbor.png" width="49%" alt="kitagishi harbor"><br><code>kitagishi</code></td><td align="center" width="50%"><img src="assets/style-gallery/garybunt-reference.jpg" width="45%" alt="garybunt reference"> <img src="assets/style-gallery/garybunt-harbor.png" width="49%" alt="garybunt harbor"><br><code>garybunt</code></td></tr>
<tr><td align="center" width="50%"><img src="assets/style-gallery/riona-reference.jpg" width="45%" alt="riona reference"> <img src="assets/style-gallery/riona-harbor.png" width="49%" alt="riona harbor"><br><code>riona</code></td><td align="center" width="50%"><img src="assets/style-gallery/saitou-reference.jpg" width="45%" alt="saitou reference"> <img src="assets/style-gallery/saitou-harbor.png" width="49%" alt="saitou harbor"><br><code>saitou</code></td></tr>
<tr><td align="center" width="50%"><img src="assets/style-gallery/garo-reference.jpg" width="45%" alt="garo reference"> <img src="assets/style-gallery/garo-harbor.png" width="49%" alt="garo harbor"><br><code>garo</code></td><td align="center" width="50%"><img src="assets/style-gallery/catherinecordasco-reference.jpg" width="45%" alt="catherinecordasco reference"> <img src="assets/style-gallery/catherinecordasco-harbor.png" width="49%" alt="catherinecordasco harbor"><br><code>catherinecordasco</code></td></tr>
</tbody>
</table>

<br><br>

<p align="center"><img src="assets/readme/title-lantern.svg" alt="The Lantern" width="420"></p>
<p align="center"><strong>A short film by GPT-6.3 Astra with CodeArtist</strong><br>
Lashley style · 22 seconds · 528 frames</p>

<p align="center">
  <a href="https://sirujiang.github.io/CodeArtist/#watch-the-lantern"><img src="CodeArtist-website/assets/shorts/the-lantern.jpg" alt="Watch The Lantern — a pelican shares his lantern with a rabbit on a snowy street" width="85%"></a>
</p>
<p align="center"><a href="https://sirujiang.github.io/CodeArtist/#watch-the-lantern"><strong>▶ Watch The Lantern</strong></a></p>

<br><br>

<p align="center"><img src="assets/readme/title-seasons.svg" alt="The Seasons" width="420"></p>
<p align="center"><strong>15 artistic styles across 4 seasons.</strong></p>

<p align="center">
  <img src="assets/readme/season-1.jpg" alt="Season study 1" width="42%">
  <img src="assets/readme/season-2.jpg" alt="Season study 2" width="42%">
</p>
<p align="center">
  <img src="assets/readme/season-3.jpg" alt="Season study 3" width="42%">
  <img src="assets/readme/season-4.jpg" alt="Season study 4" width="42%">
</p>

<br><br>

<p align="center"><img src="assets/readme/title-ride.svg" alt="The Ride" width="420"></p>
<p align="center"><strong>10 artistic styles across 10 scenes.</strong></p>

<p align="center">
  <img src="assets/readme/pelican-bedroom.jpg" alt="Pelican in the bedroom" width="42%">
  <img src="assets/readme/pelican-cezanne.png" alt="Pelican in a Cézanne-inspired still life" width="42%">
</p>
<p align="center">
  <img src="assets/readme/pelican-p078.png" alt="Pelican — selected frame P078" width="42%">
  <img src="assets/readme/pelican-p023.png" alt="Pelican — selected frame P023" width="42%">
</p>

<br><br>

<p align="center"><img src="assets/readme/title-journey.svg" alt="The Journey" width="420"></p>
<p align="center"><strong>One character across 10 destinations.</strong></p>

<p align="center">
  <img src="assets/readme/claude-selected-1.jpg" alt="Amalfi Coast" width="20%">
  <img src="assets/readme/claude-selected-2.jpg" alt="Guilin" width="20%">
  <img src="assets/readme/claude-selected-3.jpg" alt="Paris" width="20%">
  <img src="assets/readme/claude-selected-4.jpg" alt="California" width="20%">
</p>

<br><br>

<p align="center"><img src="assets/readme/title-hours.svg" alt="The Hours" width="420"></p>
<p align="center"><strong>11 artistic styles across 11 animated scenes.</strong></p>

<p align="center">
  <img src="assets/readme/time-selected-1.jpg" alt="Dinner Time" width="42%">
  <img src="assets/readme/time-selected-2.jpg" alt="Pixel Town" width="42%">
</p>
<p align="center">
  <img src="assets/readme/time-selected-3.jpg" alt="Starry Forest" width="42%">
  <img src="assets/readme/time-selected-4.jpg" alt="Christmas" width="42%">
</p>

<br>

## Paper

**Can Code Carry Artistic Style? Executable Programs as Transferable Art**

Siru Jiang · Yongzhe Lyu · Shuo Lu · Yubin Wang · Jian Liang

NLPR & MAIS, CASIA · PKU · HKUST

[Read on arXiv](https://arxiv.org/abs/2611.38908) · [Download PDF](https://arxiv.org/pdf/2611.38908)

<details>
<summary><b>Cite this work</b></summary>

```bibtex
@misc{jiang2026codeartist,
  title={Can Code Carry Artistic Style? Executable Programs as Transferable Art},
  author={Siru Jiang and Yongzhe Lyu and Shuo Lu and Yubin Wang and Jian Liang},
  year={2026},
  eprint={2611.38908},
  archivePrefix={arXiv},
  primaryClass={cs.AI},
  url={https://arxiv.org/abs/2611.38908}
}
```


</details>
