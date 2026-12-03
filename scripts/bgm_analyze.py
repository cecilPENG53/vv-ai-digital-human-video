# 配乐分析：节拍、段落点、每秒能量与亮度 → 给章节卡卡点和 stretch_bgm.py 用。
#
#   python -X utf8 bgm_analyze.py <配乐.wav> <输出.json> [--sections 8]
# 输出 {"dur", "tempo", "beats": [...秒], "sections": [{"start","end","rms_db","centroid"}...], "curve": [{"t","rms_db","centroid"}...]}
# 读法：rms_db 高 = 响/满；centroid 高 = 亮。找"一下回落""抬起""最满""渐弱"这几种点，章节卡落在抬起、回落、最满处。
import argparse, json
import numpy as np
import librosa

ap = argparse.ArgumentParser()
ap.add_argument("src"); ap.add_argument("out")
ap.add_argument("--sections", type=int, default=8, help="结构分段数（librosa agglomerative）")
args = ap.parse_args()

y, sr = librosa.load(args.src, sr=22050, mono=True)
dur = len(y) / sr
tempo, beat_f = librosa.beat.beat_track(y=y, sr=sr)
beats = librosa.frames_to_time(beat_f, sr=sr)
hop = 512
rms = librosa.feature.rms(y=y, hop_length=hop)[0]
cen = librosa.feature.spectral_centroid(y=y, sr=sr, hop_length=hop)[0]
t = librosa.frames_to_time(np.arange(len(rms)), sr=sr, hop_length=hop)
db = lambda v: float(20 * np.log10(max(v, 1e-6)))

chroma = librosa.feature.chroma_cqt(y=y, sr=sr, hop_length=hop)
mfcc = librosa.feature.mfcc(y=y, sr=sr, hop_length=hop, n_mfcc=13)
feat = np.vstack([librosa.util.normalize(chroma, axis=1), librosa.util.normalize(mfcc, axis=1)])
bounds = librosa.segment.agglomerative(feat, args.sections)
bt = list(librosa.frames_to_time(bounds, sr=sr, hop_length=hop)) + [dur]
bt = [float(beats[np.argmin(np.abs(beats - b))]) if 0 < b < dur else float(b) for b in bt]   # 吸到最近的拍上
sections = []
for a, b in zip(bt, bt[1:]):
    m = (t >= a) & (t < b)
    if m.any(): sections.append({"start": round(a, 3), "end": round(b, 3), "rms_db": round(db(rms[m].mean()), 1), "centroid": int(cen[m].mean())})
curve = [{"t": s, "rms_db": round(db(rms[(t >= s) & (t < s + 1)].mean()), 1), "centroid": int(cen[(t >= s) & (t < s + 1)].mean())}
         for s in range(int(dur)) if ((t >= s) & (t < s + 1)).any()]
res = {"dur": dur, "tempo": float(np.atleast_1d(tempo)[0]), "beats": [round(float(b), 3) for b in beats], "sections": sections, "curve": curve}
json.dump(res, open(args.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"dur {dur:.1f}s  tempo {res['tempo']:.1f} BPM  beats {len(beats)}  (1 小节 ≈ {4 * 60 / res['tempo']:.2f}s)")
for s in sections: print(f"  {s['start']:7.2f}-{s['end']:7.2f}  {s['rms_db']:6.1f} dB  centroid {s['centroid']}")
