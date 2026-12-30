"""Narracao do canal: kokoro am_adam, 1 semitom acima. Uso: python ci/narrar.py <clip>  (le script.txt)"""
import os, subprocess, sys
sys.path.insert(0, "audio_tools")
import make_voice as mv

d = f"bounce/clips/{sys.argv[1]}/audio"
os.makedirs(d, exist_ok=True)
text = open(f"bounce/clips/{sys.argv[1]}/script.txt", encoding="utf8").read().strip()
wav = mv.kokoro(text, "am_adam", 1.0, d)
t = 2 ** (1 / 12)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(wav), "-af",
                f"asetrate={round(24000 * t)},aresample=24000,atempo={1 / t:.6f}",
                "-codec:a", "libmp3lame", "-b:a", "192k", f"{d}/vo_raw.mp3"], check=True)
os.remove(wav)
print(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                               "-of", "csv=p=0", f"{d}/vo_raw.mp3"], text=True).strip(), "s")
