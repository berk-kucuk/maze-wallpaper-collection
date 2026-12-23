#!/usr/bin/env python3
"""render/<name>/NNNN.png -> live/Maze-<Name>.mp4 (same H.264 profile as the shipped live set), then check the loop.

    python3 encode_live.py [name ...]             encode + check
    python3 encode_live.py --install [name ...]   copy the encoded loops into maze-wallpaper-collection/usr/share/wallpapers
"""
import json, os, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
NAMES = {"monolit": "Monolith", "halka": "Rings", "kivrim": "Meander", "piksel": "Pixel"}; N = 480
def rgb(args, k): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", *args, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], check=True, capture_output=True).stdout, np.uint8).reshape(k, 1080, 1920, 3).astype(np.int16)
def one(k):
    src = f"render/{k}"; miss = [i for i in range(N) if not os.path.exists(f"{src}/{i:04d}.png")]
    if miss: return f"{k}: {len(miss)} kare eksik, ilk {miss[0]}"
    out = f"live/Maze-{NAMES[k]}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "30", "-i", f"{src}/%04d.png", "-vf", "scale=out_color_matrix=bt709:out_range=tv:sws_dither=bayer,format=yuv420p",
        "-c:v", "libx264", "-preset", "medium", "-threads", "4", "-crf", "15" if k != "piksel" else "18", "-profile:v", "high", "-level", "4.1", "-x264-params", "aq-mode=3:aq-strength=1.1:ipratio=1.05:pbratio=1.05:scenecut=0:deblock=-1,-1", "-maxrate", "12M", "-bufsize", "24M", "-g", "480",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-an", "-movflags", "+faststart", out], check=True)
    head = rgb(["-i", out, "-frames:v", "2"], 2); tail = rgb(["-ss", f"{(N - 2) / 30 - .005:.3f}", "-i", out, "-frames:v", "2"], 2); d = lambda a, b: float(np.abs(a - b).mean())
    info = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=codec_name,width,height,nb_frames,duration", "-of", "csv=p=0", out], capture_output=True, text=True).stdout.strip()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out, "-frames:v", "1", out[:-3] + "png"], check=True)
    return f"{k}: {info} {os.path.getsize(out) / 1e6:.1f} MB | son->ilk {d(tail[1], head[0]):.3f}, normal adim {d(head[0], head[1]):.3f} / {d(tail[0], tail[1]):.3f} | ortalama parlaklik {head[0].mean() / 255:.3f}"
def install(k):
    pid = f"Maze-{NAMES[k]}"; d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../maze-wallpaper-collection/usr/share/wallpapers", pid); os.makedirs(f"{d}/contents/images", exist_ok=True)
    shutil.copyfile(f"live/{pid}.mp4", f"{d}/contents/images/1920x1080.mp4"); shutil.copyfile(f"live/{pid}.png", f"{d}/contents/screenshot.png")
    meta = {"KPlugin": {"Authors": [{"Name": "Maze Linux"}], "Id": pid, "License": "CC-BY-SA-4.0", "Name": f"Maze {NAMES[k]} (live)"}}
    open(f"{d}/metadata.json", "w").write(json.dumps(meta, indent=4) + "\n"); return f"{pid} installed"

if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__))); args = sys.argv[1:]
    if args[:1] == ["--install"]: print(*map(install, args[1:] or NAMES), sep="\n"); sys.exit()
    os.makedirs("live", exist_ok=True)
    with ThreadPoolExecutor(3) as p:
        for r in p.map(one, sys.argv[1:] or NAMES): print(r, flush=True)
