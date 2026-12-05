"""Copy each slide's section of docs/PRESENTATION_SCRIPT.md into deck/content.json speaker notes."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KEYS = ["title", "problem", "dataset", "pipeline", "choices", "prompts", "demo", "testing", "errors", "close"]

md = (ROOT / "docs" / "PRESENTATION_SCRIPT.md").read_text(encoding="utf-8")
sections = re.split(r"^## Slide \d+ · ", md, flags=re.M)[1:]
assert len(sections) == len(KEYS), len(sections)

content_path = ROOT / "deck" / "content.json"
content = json.loads(content_path.read_text(encoding="utf-8"))
for key, sec in zip(KEYS, sections):
    sec = sec.split("\n---")[0]                     # stop at the divider
    head, _, body = sec.partition("\n")
    text = f"{head.strip()}\n{body.strip()}"
    text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)    # drop markdown bold
    content["notes"][key] = text
content_path.write_text(json.dumps(content, indent=2, ensure_ascii=False), encoding="utf-8")
print("notes updated:", ", ".join(KEYS))
