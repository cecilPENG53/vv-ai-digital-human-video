# 测镜头运动：相位相关法逐帧算画面位移 → 晃动幅度（去掉 1 秒慢漂移后的 RMS）、主频、构图漂移、平均速度。数值换算到 1920 宽画面。
# 用于：拆参考（看是不是手持、晃多大）和样片自检（手持有没有生效、是不是退化成三脚架）。只看静态抽帧看不出运动。
#
#   python -X utf8 motion.py <视频> [切点文件] [--min-len 14] [--max-win 12] [--max-shots 8]
#     切点文件：每行一个切点秒数（场景检测结果）；不给就把整条当一个镜头。末尾自动补视频总长。
#     拆长参考片：用默认 --min-len 14（只测 >14 秒的长镜头，避开人物动作干扰）。
#     自检 30 秒样片：用 --min-len 3（样片每镜 3–8 秒）。
# 参考量级（「AI的自述」）：参考片晃动 RMS 3–36 px、0.5–1.4 Hz；样片主机位 3–8 px、近景 10–16 px；<1 px ≈ 三脚架静止。
import argparse, json, subprocess
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("src"); ap.add_argument("cuts", nargs="?")
ap.add_argument("--min-len", type=float, default=14.0, help="只测长于这个秒数的镜头")
ap.add_argument("--max-win", type=float, default=12.0, help="每个镜头最多测多少秒")
ap.add_argument("--max-shots", type=int, default=8)
args = ap.parse_args()

W, H, FPS = 320, 180, 30
dur = float(json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", args.src],
                                      capture_output=True, text=True).stdout)["format"]["duration"])
cuts = [0.0] + ([float(x) for x in open(args.cuts) if x.strip()] if args.cuts else [])
if cuts[-1] < dur - 0.5: cuts.append(dur)
trim = 1.0 if args.min_len >= 8 else 0.3          # 切点两边各让开一点，避开切镜那一帧
wins = [(a + trim, b - trim) for a, b in zip(cuts, cuts[1:]) if b - a > args.min_len][:args.max_shots]
han = np.outer(np.hanning(H), np.hanning(W))

def shift(a, b):
    F = np.fft.fft2(a * han) * np.conj(np.fft.fft2(b * han)); R = F / (np.abs(F) + 1e-9)
    r = np.fft.ifft2(R).real; y, x = np.unravel_index(np.argmax(r), r.shape)
    def sp(c, n, arr):                               # 抛物线亚像素
        l, m, h = arr[(c - 1) % n], arr[c], arr[(c + 1) % n]; return c + (l - h) / (2 * (l - 2 * m + h) + 1e-9)
    xs = sp(x, W, r[y, :]); ys = sp(y, H, r[:, x])
    if xs > W / 2: xs -= W
    if ys > H / 2: ys -= H
    return xs, ys

if not wins: print(f"没有长于 {args.min_len}s 的镜头；样片自检请加 --min-len 3")
for a, b in wins:
    d_ = min(b - a, args.max_win)
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", str(a), "-t", str(d_), "-i", args.src, "-vf", f"scale={W}:{H},format=gray",
                          "-r", str(FPS), "-f", "rawvideo", "-"], capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.float32)
    d = np.array([shift(fr[i + 1], fr[i]) for i in range(len(fr) - 1)]) * 6   # 320 → 1920
    path = np.cumsum(d, axis=0)
    k = min(FPS, max(3, len(path) // 4))              # 慢漂移平滑窗：长镜头 1 秒，短镜头自动缩短
    sm = np.array([np.convolve(path[:, j], np.ones(k) / k, mode="same") for j in range(2)]).T
    jit = (path - sm)[k:-k] if len(path) > 3 * k else (path - sm)
    spec = np.abs(np.fft.rfft(jit[:, 0] - jit[:, 0].mean())); fq = np.fft.rfftfreq(len(jit), 1 / FPS)
    print(f"win {a:7.1f}-{a + d_:6.1f}s  drift x {np.ptp(path[:, 0]):5.1f}px y {np.ptp(path[:, 1]):5.1f}px | "
          f"jitter rms x {jit[:, 0].std():4.1f} y {jit[:, 1].std():4.1f}px | peak freq {fq[1 + np.argmax(spec[1:])]:.2f}Hz | "
          f"mean speed {np.abs(d).mean() * FPS:5.1f}px/s")
