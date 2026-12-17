import json
from pathlib import Path
def load_style():return json.loads(Path(__file__).with_name("style.json").read_text(encoding="utf-8"))
