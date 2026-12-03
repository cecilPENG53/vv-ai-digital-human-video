# 后期混音：剪辑模板出的片子（画面 + 原声 + 章节卡音效）+ 回忆段回声 + 配乐（原声和回声做 sidechain 闪避）→ loudnorm → 成片。
# 画面直接 copy，不重编码。
#
#   python -X utf8 post_mix.py --video 模板输出.mp4 --bgm 配乐_延长.wav --out 成片.mp4 \
#       [--echo-src talk.mp4 --echo 13.35:14.40:81.6 --echo 23.10:25.10:85.6 ...] [--bgm-db -5] [--lufs -14] [--fade-out 2.5]
#     --echo 素材起:素材止:成片时间：从 --echo-src（主素材）里取一句原话，加高低切 + 三层回声，放到成片的这个时间
#       成片时间 = 回忆段在时间线里的起点（build_talk_timeline.py 输出的 timeline.json）+ 回忆段内的位置
# 实测参数（「AI的自述」）：配乐 −5 dB、闪避 threshold 0.02 / ratio 10 / release 700 ms，整片 −14 LUFS，说话段与纯音乐段电平差 <3 dB。
import argparse, json, subprocess

ap = argparse.ArgumentParser()
ap.add_argument("--video", required=True); ap.add_argument("--bgm", required=True); ap.add_argument("--out", required=True)
ap.add_argument("--echo-src"); ap.add_argument("--echo", action="append", default=[])
ap.add_argument("--bgm-db", type=float, default=-5.0); ap.add_argument("--lufs", type=float, default=-14.0)
ap.add_argument("--fade-out", type=float, default=2.5)
a = ap.parse_args()
assert not a.echo or a.echo_src, "--echo 需要 --echo-src"

END = float(json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", a.video],
                                      capture_output=True, text=True).stdout)["format"]["duration"])
ECHO = [tuple(map(float, e.split(":"))) for e in a.echo]
inputs = ["-i", a.video, "-i", a.bgm] + sum([["-i", a.echo_src] for _ in ECHO], [])
parts = []
for i, (s, e, at) in enumerate(ECHO):
    d = e - s; ms = int(at * 1000)
    parts.append(f"[{i + 2}:a]atrim={s}:{e},asetpts=PTS-STARTPTS,aresample=48000,highpass=f=220,lowpass=f=4200,"
                 f"apad=pad_dur=2.5,aecho=0.8:0.55:260|520|780:0.42|0.28|0.16,afade=t=in:d=0.08,afade=t=out:st={d + 1.2}:d=1.3,"
                 f"volume=-4dB,adelay={ms}|{ms}[e{i}]")
fc = []
if ECHO:
    fc += parts
    fc.append("".join(f"[e{i}]" for i in range(len(ECHO))) + f"amix=inputs={len(ECHO)}:normalize=0[echo]")
    fc += ["[0:a]aresample=48000,asplit=2[voice][vkey]", "[echo]asplit=2[echo1][ekey]", "[vkey][ekey]amix=inputs=2:normalize=0[key]"]
else:
    fc += ["[0:a]aresample=48000,asplit=2[voice][key]"]
fc.append(f"[1:a]aresample=48000,volume={a.bgm_db}dB,afade=t=out:st={END - a.fade_out}:d={a.fade_out}[bgm]")
fc.append("[bgm][key]sidechaincompress=threshold=0.02:ratio=10:attack=40:release=700:makeup=1[bgmd]")
mix = "[voice][echo1][bgmd]amix=inputs=3" if ECHO else "[voice][bgmd]amix=inputs=2"
fc.append(f"{mix}:normalize=0,loudnorm=I={a.lufs}:TP=-1.5:LRA=11[a]")
cmd = (["ffmpeg", "-y", "-loglevel", "error"] + inputs + ["-filter_complex", ";".join(fc), "-map", "0:v", "-map", "[a]",
       "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", a.out])
subprocess.run(cmd, check=True)
print("mix ok", a.out)
