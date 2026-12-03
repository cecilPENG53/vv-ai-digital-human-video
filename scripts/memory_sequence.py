# 回忆段：他最后一帧定格、慢慢推近、褪色 → 依次叠化进几条无人空镜 → 黑场；整体套一层"回忆调色"
# （降饱和、黑位微抬、柔光晕、轻微拖影、颗粒、暗角）。输出带静音轨（剪辑模板拼声音需要音轨）。回声在 post_mix.py 里加。
#
#   python -X utf8 memory_sequence.py --master talk.mp4 --freeze 59.80 --out memory.mp4 \
#       --broll BROLL-02.mp4:1.5:6.3 --broll BROLL-01.mp4:2.0:6.5 --broll BROLL-03.mp4:0.5:6.0 \
#       [--size 854x480] [--fps 30] [--freeze-dur 2.3] [--zoom 0.07] [--xfade 0.6] [--tail 1.4] [--sat 0.55]
#     --freeze：主素材里定格的那一帧（秒），一般是幕尾直视镜头最后一帧
#     --broll 文件:入点:出点：按顺序叠化，每条 4–5 秒为宜
# 打印每条空镜在回忆段里的起点——回声要落在和画面呼应的那一下（如手机亮起时问"我该走吗"）。
import argparse, subprocess

ap = argparse.ArgumentParser()
ap.add_argument("--master", required=True); ap.add_argument("--freeze", type=float, required=True)
ap.add_argument("--broll", action="append", required=True); ap.add_argument("--out", required=True)
ap.add_argument("--size", default="854x480"); ap.add_argument("--fps", type=int, default=30)
ap.add_argument("--freeze-dur", type=float, default=2.3); ap.add_argument("--zoom", type=float, default=0.07)
ap.add_argument("--xfade", type=float, default=0.6); ap.add_argument("--tail", type=float, default=1.4)
ap.add_argument("--sat", type=float, default=0.55)
a = ap.parse_args()
W, H = map(int, a.size.split("x")); FPS = a.fps; XF = a.xfade; F = a.freeze_dur
look = (f"hue=s={a.sat},curves=all='0/0.04 0.5/0.5 1/0.95',"
        "split[a][b];[b]gblur=sigma=14[g];[a][g]blend=all_mode=screen:all_opacity=0.28,"
        "tmix=frames=3:weights='1 2 1',noise=alls=10:allf=t,vignette=PI/4.2")
norm = f"fps={FPS},scale={W}:{H}:flags=lanczos,setsar=1,format=yuv420p"
nz = round(F * FPS)
fc = (f"[0:v]trim={a.freeze}:{a.freeze + 0.08},setpts=PTS-STARTPTS,{norm},tpad=stop_mode=clone:stop_duration={F + 0.1},trim=0:{F},"
      f"zoompan=z='1+{a.zoom}*on/{nz}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS},"
      f"hue=s='1-0.5*t/{F}'[m0];")
inputs = ["-i", a.master]
prev, end = "m0", F
for k, spec in enumerate(a.broll, 1):
    path, tin, tout = spec.rsplit(":", 2); tin, tout = float(tin), float(tout)
    inputs += ["-i", path]
    fc += f"[{k}:v]trim={tin}:{tout},setpts=PTS-STARTPTS,{norm}[m{k}];"
    off = end - XF
    fc += f"[{prev}][m{k}]xfade=transition=fade:duration={XF}:offset={off:.3f}[x{k}];"
    print(f"空镜 {k}（{path}）在回忆段 {off:.2f}s 开始叠入")
    prev, end = f"x{k}", off + (tout - tin)
total = end + a.tail
fc += f"[{prev}]{look},fade=t=out:st={end - XF:.3f}:d={XF},tpad=stop_mode=add:stop_duration={a.tail}:color=black,trim=0:{total:.3f},format=yuv420p[v]"
n = len(a.broll) + 1
cmd = (["ffmpeg", "-y", "-loglevel", "error"] + inputs + ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
       "-filter_complex", fc, "-map", "[v]", "-map", f"{n}:a", "-shortest", "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-c:a", "aac", a.out])
subprocess.run(cmd, check=True)
print(f"回忆段 {total:.2f}s → {a.out}")
