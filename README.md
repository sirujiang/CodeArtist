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
