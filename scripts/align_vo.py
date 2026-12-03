"""Split one continuous narration file into one segment per line (silence detection + DP), then write
vo_segs.json and durs_vo.json (shot k starts at 0.3 s + line k start; last shot +0.9 s; title shot 4.5 s).
usage (from the build folder): python3 scripts/align_vo.py vo.mp3 examples/<ep>/vo_prompt.txt
vo_prompt.txt = the ElevenLabs prompt, one line per shot; [tags] and … are stripped before counting."""
import re, json, subprocess, sys
src, vo = sys.argv[1], sys.argv[2]
lines = [re.sub(r'\[[a-z ]+\]|…', '', l).strip() for l in open(vo, encoding='utf-8') if l.strip()]
def w(s): return len([c for c in s if c.strip() and not ('ั' <= c <= 'ฺ' or '็' <= c <= '๎')])
W = [w(s) for s in lines]
out = subprocess.run(['ffmpeg', '-i', src, '-af', 'silencedetect=noise=-38dB:d=0.12', '-f', 'null', '-'], capture_output=True, text=True).stderr
h, m, s = re.findall(r'Duration: (\d+):(\d+):([\d.]+)', out)[0]; dur = 60*float(m)+float(s)
st = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', out)]; en = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', out)]
sil = list(zip(st, en + [dur]*(len(st)-len(en))))
s0 = sil[0][1] if sil and sil[0][0] < 0.1 else 0.0
s1 = sil[-1][0] if sil and sil[-1][1] >= dur-0.05 else dur
cands = [(a, b) for a, b in sil if a > s0+0.3 and b < s1-0.3]
k = (s1-s0-sum(b-a for a, b in cands)*0.7)/sum(W)
pts = [(s0, s0)]+cands+[(s1, s1)]
N, P, INF = len(W), len(pts), 1e18
dp = [[INF]*P for _ in range(N+1)]; bk = [[None]*P for _ in range(N+1)]; dp[0][0] = 0
for i in range(1, N+1):
    for j in range(1, P):
        if (i == N) != (j == P-1): continue
        for p in range(j):
            if dp[i-1][p] >= INF: continue
            d = pts[j][0]-pts[p][1]; e = k*W[i-1]
            c = ((d-e)/(0.35*e+0.5))**2
            if 0 < j < P-1: c -= 2.0*min(pts[j][1]-pts[j][0], 1.0)
            c += 2.0*sum(min(pts[q][1]-pts[q][0], 1.0) for q in range(p+1, j) if pts[q][1]-pts[q][0] > 0.3)
            if dp[i-1][p]+c < dp[i][j]: dp[i][j] = dp[i-1][p]+c; bk[i][j] = p
j = P-1; segs = []
for i in range(N, 0, -1):
    p = bk[i][j]; segs.append((pts[p][1], pts[j][0])); j = p
segs = segs[::-1]
for i, (a, b) in enumerate(segs): print(i+1, f"{a:6.2f}-{b:6.2f} {b-a:5.2f} exp {k*W[i]:5.2f}", lines[i][:40])
json.dump(segs, open("vo_segs.json", "w"))
# shot durations: shot k starts at 0.3 + seg start k; last +0.9; title 4.5
starts = [0.0]+[0.3+a for a, b in segs[1:]]
durs = [starts[i+1]-starts[i] for i in range(N-1)] + [0.3+segs[-1][1]+0.9-starts[-1]] + [4.5]
json.dump([round(d, 3) for d in durs], open("durs_vo.json", "w"))
print("total", round(sum(durs), 2), "shots", len(durs))
