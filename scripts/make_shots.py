"""Build shots.json from the script table (script.md) + durs_vo.json.

usage: python3 scripts/make_shots.py examples/<ep> "<end title>" "<end subtitle>" [--nosub]

script.md table rows: | # | role | picture | subtitle (lines split by |) | card "title / subtitle" |
- The last row is the title shot (no subtitle, no card); its card text becomes end_title.
- Shots listed in DISSOLVE (edit below or pass --dissolve 5,8,13) cut in with an 8-frame dissolve, the rest hard-cut.
- --nosub writes shots_nosub.json with empty subtitles and overlays_dir "overlays_nosub"
  (render.py draws any subNN.png it finds, so a no-subtitle cut needs its own overlay folder).
"""
import json, re, sys, os

ep = sys.argv[1]
end_title, end_sub = sys.argv[2], sys.argv[3]
nosub = "--nosub" in sys.argv
dis = {5, 8, 13, 14, 15, 22, 26, 29, 31}
if "--dissolve" in sys.argv:
    dis = {int(x) for x in sys.argv[sys.argv.index("--dissolve") + 1].split(",")}

rows = [l for l in open(os.path.join(ep, "script.md"), encoding="utf-8") if re.match(r"\| \d+ \|", l)]
durs = json.load(open(os.path.join(ep, "durs_vo.json")))
assert len(rows) == len(durs), (len(rows), len(durs))
shots, f = [], 0
for r, d in zip(rows, durs):
    c = [x.strip() for x in r.strip().strip("|").split("|")]
    n, scene, label = int(c[0]), c[2], c[-1]
    sub = [s for s in c[3:-1] if s and s != "—"]
    sh = {"shot": n, "start_frame": f, "start": f"{int(f / 30 // 60)}:{f / 30 % 60:05.2f}", "seconds": round(d, 2),
          "cut_in": "dissolve" if n in dis else "cut", "scene": scene, "subtitle": [] if nosub else sub}
    if label and n != len(rows):
        t = label.split(" / ")
        sh["card"] = {"title": t[0], "subtitle": t[1] if len(t) > 1 else ""}
    shots.append(sh)
    f += round(d * 30)

cfg = {"fps": 30, "width": 1080, "height": 1920, "end_frame": f, "dissolve_frames": 8,
       "images_dir": "images", "overlays_dir": "overlays_nosub" if nosub else "overlays",
       "end_title": {"title": end_title, "subtitle": end_sub, "shot": len(rows)}, "shots": shots}
out = os.path.join(ep, "shots_nosub.json" if nosub else "shots.json")
json.dump(cfg, open(out, "w"), ensure_ascii=False, indent=1)
print(out, "shots", len(shots), "end_frame", f)
