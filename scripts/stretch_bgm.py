# 配乐按小节延长：在指定的段落点之前，把前 n 小节原样再放一遍（节拍点上切、40 ms 交叉淡化），
# 让音乐的转折点往后挪，对上"原视频不剪"的时间线上的章节卡。改音乐，不改画面。
#
#   python -X utf8 stretch_bgm.py <原配乐.wav> <beats.json> <输出.wav> --insert 86.9:4 --insert 134.2:6 --insert 160:6 [--beats-per-bar 4]
#     beats.json：bgm_analyze.py 的输出（只用其中的 "beats"）
#     --insert 原曲秒数:小节数：在原曲这个点（吸到最近的拍）之前重复 n 小节；可写多个，按时间顺序
# 每插一次，后面所有点后移 n 小节的时长。先算好：目标章节卡时间 − 原曲转折点 = 需要后移的秒数 ≈ 小节数 × (4×60/BPM)。
# 只支持 16-bit PCM wav；mp3 先 ffmpeg -i in.mp3 -c:a pcm_s16le in.wav。
import argparse, json, wave
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("src"); ap.add_argument("beats"); ap.add_argument("out")
ap.add_argument("--insert", action="append", required=True, help="原曲秒数:小节数")
ap.add_argument("--beats-per-bar", type=int, default=4)
ap.add_argument("--xfade", type=float, default=0.04)
args = ap.parse_args()

beats = np.array(json.load(open(args.beats, encoding="utf-8"))["beats"])
w = wave.open(args.src); sr = w.getframerate(); ch = w.getnchannels()
assert w.getsampwidth() == 2, "只支持 16-bit PCM wav"
x = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, ch).astype(np.float32)

inserts = sorted((float(a), int(b)) for a, b in (s.split(":") for s in args.insert))
XF = int(args.xfade * sr)
pieces, cur, shift = [], 0, 0.0
for t_end, bars in inserts:
    j = int(np.argmin(np.abs(beats - t_end))); i = j - args.beats_per_bar * bars
    assert i >= 0, f"{t_end}s 之前不够 {bars} 小节"
    a, b = int(beats[i] * sr), int(beats[j] * sr)
    assert b >= cur, "插入点要按时间顺序且不重叠"
    pieces.append(x[cur:b]); pieces.append(x[a:b]); cur = b
    shift += (b - a) / sr
    print(f"原曲 {beats[j]:7.3f}s 前重复 {beats[i]:.3f}–{beats[j]:.3f}（{bars} 小节）→ 这个点移到 {beats[j] + shift:7.3f}s")
pieces.append(x[cur:])
out = pieces[0]
for p in pieces[1:]:
    fade = np.linspace(0, 1, XF)[:, None]
    out = np.concatenate([out[:-XF], out[-XF:] * (1 - fade) + p[:XF] * fade, p[XF:]])
with wave.open(args.out, "wb") as o:
    o.setnchannels(ch); o.setsampwidth(2); o.setframerate(sr)
    o.writeframes(np.clip(out, -32768, 32767).astype(np.int16).tobytes())
print(f"输出 {len(out) / sr:.2f}s（原曲 {len(x) / sr:.2f}s，延长 {shift:.2f}s）→ {args.out}")
