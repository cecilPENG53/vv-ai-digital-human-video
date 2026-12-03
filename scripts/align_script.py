# 定稿台词逐条对时：把每段的字幕条（定稿原文）对到拼好的主素材音轨上，输出每条的起止秒数（给字幕、空镜穿插、回声取句用）。
# 做法：faster-whisper 词级时间戳 → 拆成逐字时间 → 用 difflib 把定稿原文和识别结果按汉字对齐 → 没对上的条用前后插值。
# 转写认错字没关系，定稿原文是准的，只借它的时间。
#
#   python -X utf8 align_script.py <主素材16k.wav> <台词.json> <输出cue.json> [--seg-len 30] [--model small]
#     主素材16k.wav：ffmpeg -i talk.mp4 -vn -ac 1 -ar 16000 -c:a pcm_s16le talk16k.wav
#     台词.json：[["第1段第1条", "第1段第2条", ...], ["第2段第1条", ...], ...]，每段一个列表，按字幕条切好
#     --seg-len：每段在主素材里占多长（6 段 30 秒首尾相接就是 30；实际素材 30.08 秒可填 30.08）
#
# 本机环境（2026-12 实测）：faster-whisper 直接读文件会 segfault / PyAV 报 metadata_errors，
# 所以这里用 wave + numpy 自己读音频、把数组传给 transcribe()。用 video-use 的 venv 跑：
#   "<video-use skill 目录>\.venv\Scripts\python.exe" -X utf8 align_script.py ...
import argparse, difflib, json, re, wave
import numpy as np
from faster_whisper import WhisperModel

ap = argparse.ArgumentParser()
ap.add_argument("wav"); ap.add_argument("script"); ap.add_argument("out")
ap.add_argument("--seg-len", type=float, default=30.0)
ap.add_argument("--model", default="small")
args = ap.parse_args()

SEGS = json.load(open(args.script, encoding="utf-8"))
han = lambda s: re.sub(r"[^一-鿿]", "", s)

w = wave.open(args.wav); sr = w.getframerate()
assert w.getnchannels() == 1 and w.getsampwidth() == 2, "要 16-bit 单声道 wav（见文件头的 ffmpeg 命令）"
audio = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
m = WhisperModel(args.model, device="cpu", compute_type="int8")
L = args.seg_len
out = []
for si, chunks in enumerate(SEGS):
    off = si * L
    a = audio[int(off * sr):int((off + L) * sr)]
    segs, _ = m.transcribe(a, language="zh", word_timestamps=True, initial_prompt="以下是普通话的句子。", condition_on_previous_text=False)
    rc, rt = [], []
    for s in segs:
        for wd in s.words:
            cs = han(wd.word)
            if not cs or wd.start > L: continue
            d = (wd.end - wd.start) / len(cs)
            for i, ch in enumerate(cs):
                rc.append(ch); rt.append((off + wd.start + i * d, off + wd.start + (i + 1) * d))
    script = "".join(han(c) for c in chunks)
    sm = difflib.SequenceMatcher(None, script, "".join(rc), autojunk=False)
    mp = {}
    for blk in sm.get_matching_blocks():
        for k in range(blk.size): mp[blk.a + k] = blk.b + k
    pos = 0
    for c in chunks:
        n = len(han(c)); idx = [mp[j] for j in range(pos, pos + n) if j in mp]
        st = rt[idx[0]][0] if idx else None; en = rt[idx[-1]][1] if idx else None
        out.append({"seg": si + 1, "text": c, "start": st, "end": en, "matched": f"{len(idx)}/{n}"})
        pos += n
for i, o in enumerate(out):                              # 没对上的条：前后插值
    if o["start"] is None:
        prev = next((out[j]["end"] for j in range(i - 1, -1, -1) if out[j]["end"]), (o["seg"] - 1) * L)
        nxt = next((out[j]["start"] for j in range(i + 1, len(out)) if out[j]["start"]), o["seg"] * L)
        o["start"], o["end"], o["matched"] = prev + 0.1, nxt - 0.1, o["matched"] + " (插值)"
json.dump(out, open(args.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for o in out: print(f'{o["seg"]} {o["start"]:7.2f}-{o["end"]:7.2f} {o["matched"]:>12} {o["text"]}')
