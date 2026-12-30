"""Adiciona a marca d'agua @TwoRuleTown e a tela final "siga" a um video pronto.

    python marca/finalizar.py bounce/clips/<nome>/out.mp4   ->  out_tworuletown.mp4
"""
import os
import subprocess
import sys
import tempfile
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FONT = os.path.join(ROOT, "assets", "fonts")
SECONDS = 3.5


def font(size):
    name = sorted(f for f in os.listdir(FONT) if f.lower().endswith(".ttf") and "montserrat" in f.lower())[0]
    f = ImageFont.truetype(os.path.join(FONT, name), size)
    try:
        f.set_variation_by_name("ExtraBold")
    except Exception:
        pass
    return f


def probe(path, entries, stream):
    return subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", stream, "-show_entries", entries,
                                    "-of", "csv=p=0", path], text=True).strip()


def watermark(w, h, path):
    im = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(im)
    # 80% da altura: continua visivel acima da legenda e dos botoes do TikTok e do Shorts
    d.text((w / 2, h * 0.80), "@TwoRuleTown", font=font(int(w * 0.045)), anchor="mm",
           fill=(255, 255, 255, 120), stroke_width=max(1, w // 540), stroke_fill=(0, 0, 0, 70))
    im.save(path)


def end_card(w, h, path):
    im = Image.new("RGB", (w, h), (33, 24, 122))
    d = ImageDraw.Draw(im)
    side = int(w * 0.62)
    pic = Image.open(os.path.join(HERE, "perfil.png")).convert("RGB").resize((side, side), Image.LANCZOS)
    mask = Image.new("L", (side * 3, side * 3), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, side * 3 - 1, side * 3 - 1), fill=255)
    x, y = (w - side) // 2, int(h * 0.22)
    pad = w // 60
    d.ellipse((x - pad, y - pad, x + side + pad, y + side + pad), fill="white")
    im.paste(pic, (x, y), mask.resize((side, side), Image.LANCZOS))
    d.text((w / 2, h * 0.64), "FOLLOW US", font=font(int(w * 0.13)), anchor="mm", fill=(255, 196, 46))
    d.text((w / 2, h * 0.71), "for a new story every day", font=font(int(w * 0.052)), anchor="mm", fill="white")
    d.text((w / 2, h * 0.80), "@TwoRuleTown", font=font(int(w * 0.06)), anchor="mm", fill="white")
    im.save(path)


def main(src):
    w, h = map(int, probe(src, "stream=width,height", "v:0").split(",")[:2])
    fps = probe(src, "stream=r_frame_rate", "v:0").split(",")[0]   # o ffprobe pode deixar uma virgula no fim
    has_audio = bool(probe(src, "stream=index", "a:0"))
    out = os.path.splitext(src)[0] + "_tworuletown.mp4"
    with tempfile.TemporaryDirectory() as t:
        wm, card = os.path.join(t, "wm.png"), os.path.join(t, "card.png")
        watermark(w, h, wm)
        end_card(w, h, card)
        cmd = ["ffmpeg", "-v", "error", "-y", "-i", src, "-i", wm,
               "-loop", "1", "-framerate", fps, "-t", str(SECONDS), "-i", card,
               "-f", "lavfi", "-t", str(SECONDS), "-i", "anullsrc=r=48000:cl=stereo"]
        main_a = "[0:a]aresample=48000,aformat=channel_layouts=stereo[a0]"
        if not has_audio:
            dur = probe(src, "stream=duration", "v:0")
            main_a = "anullsrc=r=48000:cl=stereo,atrim=duration=%s[a0]" % dur
        graph = ("[0:v][1:v]overlay,setsar=1,format=yuv420p[v0];[2:v]setsar=1,format=yuv420p[v1];" + main_a +
                 ";[v0][a0][v1][3:a]concat=n=2:v=1:a=1[v][a]")
        cmd += ["-filter_complex", graph, "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "20",
                "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out]
        subprocess.run(cmd, check=True)
    print(out)


if __name__ == "__main__":
    main(sys.argv[1])
