"""Turn examples/<ep>/prompts.md into flow_prompts.json + flow_scenes.js for Google Flow.

Google Flow has no system-instruction box, so a short style block (STYLE below, or the file
examples/<ep>/style.txt if present) is put in front of every scene, and each prompt starts with "SHOT NN:"
so the image can be matched back to its shot later.

usage: python3 scripts/build_flow_prompts.py examples/<ep>
writes examples/<ep>/flow_prompts.json and examples/<ep>/flow_scenes.js (paste-ready for tools/flow_submit.js)
"""
import json, re, sys, os

STYLE = ("Vertical 9:16 illustration in flat Lanna temple-mural style done as layered cut-paper collage on aged grainy "
         "cream paper; muted palette of slate blue, ochre yellow, terracotta red, sage green, warm brown and cream; "
         "simple geometric shapes, gentle hand-painted texture, soft misty blue-green mountains, calm storybook mood. "
         "No text, letters, numbers or logos. Full-bleed, no border. Keep the area 55-70% down from the top simple "
         "and the top fifth calm. ")

ep = sys.argv[1]
sp = os.path.join(ep, "style.txt")
style = open(sp, encoding="utf-8").read().strip() + " " if os.path.exists(sp) else STYLE
scenes = {}
for l in open(os.path.join(ep, "prompts.md"), encoding="utf-8"):
    m = re.match(r"\| (\d\d) \| SHOT \d\d: (.*) \|$", l.strip())
    if m:
        scenes[int(m.group(1))] = m.group(2)
full = {k: f"SHOT {k:02d}: {style}Scene: {v}" for k, v in scenes.items()}
json.dump(full, open(os.path.join(ep, "flow_prompts.json"), "w"), ensure_ascii=False, indent=1)
with open(os.path.join(ep, "flow_scenes.js"), "w", encoding="utf-8") as f:
    f.write("window.__S=" + json.dumps(style + "Scene: ", ensure_ascii=False) + ";\n")
    f.write("window.__SC=" + json.dumps({str(k): v for k, v in scenes.items()}, ensure_ascii=False) + ";\n")
print(len(full), "prompts; style", len(style), "chars")
