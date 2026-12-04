"""Mix the narration with music (ducking under the voice) to -14 LUFS, then mux with the rendered video.

Run from the build folder (it needs durs_vo.json and video.mp4 there):
    python3 scripts/mix.py vo.mp3 music.mp3 out.mp4
    python3 scripts/mix.py vo.mp3 - out.mp4      # voice only (draft before the music arrives)
    python3 scripts/mix.py - music.mp3 out.mp4   # music only (guide cut)
    MUSIC_GAIN=0.8 python3 scripts/mix.py vo.mp3 music.mp3 out.mp4   # music 20% quieter

- vo.mp3: the continuous ElevenLabs narration, laid in whole starting at 0.3 s. Shot lengths in durs_vo.json were cut
  from its line timings (scripts/align_vo.py), so no per-line splitting is needed.
- sfx.wav in the build folder is added if present.
"""
import sys, json, os, subprocess

SR = 44100
vo = sys.argv[1] if len(sys.argv) > 1 else "-"
music = sys.argv[2] if len(sys.argv) > 2 else "-"
out = sys.argv[3] if len(sys.argv) > 3 else "final.mp4"
MUSIC_GAIN = float(os.environ.get("MUSIC_GAIN", "1"))  # e.g. 0.8 = music 20% quieter
TOT = float(sum(json.load(open("durs_vo.json"))))
fade = TOT - 3.0

ins, fc, mixin = [], [], []
if music == "-":
    ins += ["-f", "lavfi", "-t", f"{TOT:.2f}", "-i", f"anullsrc=r={SR}:cl=stereo"]
    fc.append("[0:a]anull[mus]")
else:
    ins += ["-i", music]
    fc.append(f"[0:a]aresample={SR},apad,atrim=0:{TOT:.2f},afade=t=in:d=1.5,afade=t=out:st={fade:.2f}:d=3,volume={0.8 * MUSIC_GAIN:.3f}[mus]")
idx = 1
if os.path.exists("sfx.wav"):
    ins += ["-i", "sfx.wav"]; fc.append(f"[{idx}:a]volume=0.9[fx]"); idx += 1; mixin.append("[fx]")
if vo != "-":
    ins += ["-i", vo]
    fc.append(f"[{idx}:a]aresample={SR},adelay=300|300,apad,atrim=0:{TOT:.2f},asplit=2[v1][v2]")
    fc.append("[mus][v1]sidechaincompress=threshold=0.035:ratio=5:attack=25:release=450:makeup=1[md]")
    mixin = ["[md]"] + mixin + ["[v2]"]
    w = " ".join(["1"] * (len(mixin) - 1) + ["1.15"])
else:
    mixin = ["[mus]"] + mixin
    w = " ".join(["1"] * len(mixin))
fc.append("".join(mixin) + f"amix=inputs={len(mixin)}:normalize=0:weights={w},loudnorm=I=-14:TP=-1.5[out]")
subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fc), "-map", "[out]", "-ar", str(SR),
                "mix.wav"], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "video.mp4", "-i", "mix.wav", "-map", "0:v", "-map", "1:a",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
print("done", out, round(TOT, 2))
