"""Prepare an external voiceover: tighten pauses, speed to a target length, force-align every word.

    python bounce/tools/vo_prep.py <clip_dir> <script.txt> [target_seconds=89] [max_pause=0.22]

Reads <clip_dir>/audio/vo_raw.(mp3|wav). Writes <clip_dir>/audio/vo.wav (48 kHz mono) and
<clip_dir>/timings.json = {"words": [...], "times": [[start, end], ...]}.
"""
import json
import os
import subprocess
import sys
import wave

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "audio_tools"))
import narrate as N  # noqa: E402

clip, script = sys.argv[1], sys.argv[2]
target = float(sys.argv[3]) if len(sys.argv) > 3 else 89.0
maxp = float(sys.argv[4]) if len(sys.argv) > 4 else 0.22
A = os.path.join(clip, "audio")
raw = [os.path.join(A, f) for f in os.listdir(A) if f.startswith("vo_raw")][0]
SR = N.SR


def read(path, sr):
    tmp = os.path.join(A, "_tmp.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-ar", str(sr), "-ac", "1", tmp], check=True)
    f = wave.open(tmp)
    a = np.frombuffer(f.readframes(f.getnframes()), np.int16).astype(np.float32) / 32768
    f.close()
    return a


def write(path, a, sr):
    w = wave.open(path, "w")
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
    w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()


def token_times(words, toks):
    """Tempos do edge-tts (por palavra falada) -> um (inicio, fim) por palavra do script, casando letra a letra."""
    import difflib
    key = lambda w: "".join(c for c in w.lower() if c.isalnum())
    src = [(c, s, e) for w, s, e in words for c in key(w)]
    dst = [(c, i) for i, t in enumerate(toks) for c in key(t)]
    T = [None] * len(toks)
    sm = difflib.SequenceMatcher(None, [c for c, *_ in dst], [c for c, *_ in src], autojunk=False)
    for i, j, n in sm.get_matching_blocks():
        for k in range(n):
            ti, (_, s, e) = dst[i + k][1], src[j + k]
            T[ti] = [s, e] if T[ti] is None else [min(T[ti][0], s), max(T[ti][1], e)]
    return T


a = read(raw, SR)
wj = os.path.join(A, "edge_words.json")        # so vale se for mais novo que o audio (gravacao propria vence)
EDGE = json.load(open(wj, encoding="utf8")) if os.path.exists(wj) and os.path.getmtime(wj) >= os.path.getmtime(raw) - 60 else None
if EDGE:       # corta silencio das pontas e pausas > max_pause, movendo os tempos junto
    keep, shift, pos = [], [], max(0.0, EDGE[0][1] - 0.02)
    removed = pos
    for k, (w, s, e) in enumerate(EDGE):
        gap = EDGE[k + 1][1] - e if k + 1 < len(EDGE) else 0.0
        shift.append([w, s - removed, e - removed])
        if gap > maxp:
            keep.append((pos, e + maxp / 2))
            pos = EDGE[k + 1][1] - maxp / 2
            removed += gap - maxp
    keep.append((pos, min(len(a) / SR, EDGE[-1][2] + 0.15)))
    a = np.concatenate([a[int(s * SR):int(e * SR)] for s, e in keep])
    EDGE = shift
else:
    a = N.tidy(a, SR, maxp)
d0 = len(a) / SR
speed = min(1.25, max(1.0, d0 / target))
tight = os.path.join(A, "_tight.wav")
write(tight, a, SR)
out48 = os.path.join(A, "vo.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tight, "-filter:a", "atempo=%.4f" % speed, "-ar", "48000",
                "-ac", "1", out48], check=True)
a = read(out48, SR)
dur = len(a) / SR
toks = open(script, encoding="utf8").read().split()
if EDGE:
    T0 = token_times([[w, s / speed, e / speed] for w, s, e in EDGE], toks)
else:
    align = N.aligner()
    T0 = align(a, toks)
miss = sum(1 for x in T0 if x is None)
T = N.fill(T0, toks, dur)
json.dump(dict(words=toks, times=[[round(s, 3), round(e, 3)] for s, e in T], duration=round(dur, 3)),
          open(os.path.join(clip, "timings.json"), "w"), indent=0)
print("tempos:", "edge-tts" if EDGE else "pocketsphinx (ingles)")
print("raw %.1fs  tidy %.1fs  speed %.3f  final %.1fs  words %d  unaligned %d" % (
    len(read(raw, SR)) / SR, d0, speed, dur, len(toks), miss))
