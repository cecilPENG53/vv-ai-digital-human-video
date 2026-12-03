# 从一份剪辑配置生成序幕 cinematic-talk-vlog 模板的 content.json + 时间线 timeline.json。
# 原则：AI 原视频按段整段放进去，一帧不剪；只加字幕、金句预告、标题卡、章节卡、回忆段、空镜"滴落"穿插。
#
#   python -X utf8 build_talk_timeline.py <edit_config.json> <输出content.json> <输出timeline.json>
#
# 配置（路径相对配置文件所在目录；示例见 references/editing.md）：
# {
#   "name": "成片名", "fps": 30, "size": [1920,1080], "source_size": [854,480],
#   "clip_len": 30.08,                         # 每段原视频实际时长；主素材 talk.mp4 = 各段首尾相接
#   "n_clips": 6,
#   "cues": "analysis/cue_subs.json",          # align_script.py 的输出（素材秒）
#   "sub_clear": 0.7,                          # 一句说完、后面停顿超过这个秒数就先清字幕，不压在沉默的表演上
#   "framings": {"A": {...}, "B": {...}},       # 模板取景（A=全画面，B=轻裁切）
#   "roomtone": [60.25, 61.7],                 # 主素材里一段安静的房间底噪，垫在字卡下
#   "assets": {"talk": "media/talk.mp4", "memory": "media/memory.mp4", "b_keys": "media/broll_keys.mp4"},
#   "broll": [[19.60, 21.05, "b_keys", 0.6]],  # [素材起, 素材止, 资产名, 空镜入点]：盖在原画面上，台词照走，时间不变
#   "sequence": [ ...见下... ]
# }
# sequence 每项一种：
#   {"black": 秒}                               黑场
#   {"black_until": 秒}                         补黑场直到成片这个时间（标题卡卡音乐点用）
#   {"teaser": [起,止], "framing": "A", "l1": "上行", "l2": "下行", "l2_at": 秒, "red": ["红字"]}   金句预告（阶梯两行）
#   {"title": [{"t": "AI的自述", "size": 112}, {"t": "一场关于"}, {"t": "主题", "red": true}, {"t": "日期", "size": 52}], "dur": 4.3}
#   {"act": [0,1], "part": "no1", "chapter": {"no": "NO1.", "title": "一个人"}, "fade_in": 5}   整段原视频（clip 序号从 0 起）；
#        第一幕的章节字压在画面上（chapter），后面几幕前面放 card
#   {"card": {"no": "NO2.", "title": "很多人"}}  黑卡 + 音效 + 章节字，接在下一个 act 开头
#   {"raw": {...模板 segment 原样...}}          回忆段等特殊段直接写模板格式
# 任何一项都可以加 "id" 覆盖默认 id。
import json, os, sys

cfg_path, out_content, out_tl = sys.argv[1:4]
C = json.load(open(cfg_path, encoding="utf-8"))
BASE = os.path.dirname(os.path.abspath(cfg_path))
FPS = C.get("fps", 30); fr = lambda s: round(s * FPS)
CLIP = C["clip_len"]; B = [round(i * CLIP, 3) for i in range(C["n_clips"] + 1)]
cue = json.load(open(os.path.join(BASE, C["cues"]), encoding="utf-8"))
SUB_CLEAR = C.get("sub_clear", 0.7); CARD = C.get("card_frames", 16)
BROLL = C.get("broll", [])

def subs_for(a, b):
    cs = [c for c in cue if a <= c["start"] < b]; out = []
    for i, c in enumerate(cs):
        out.append({"at": round(c["start"] - 0.05, 3), "text": c["text"]})
        nxt = cs[i + 1]["start"] if i + 1 < len(cs) else b
        if nxt - c["end"] > SUB_CLEAR: out.append({"at": round(c["end"] + 0.45, 3), "text": ""})
    return out

segs, t, n = [], 0.0, {"black": 0, "teaser": 0}
def dur_of(s): return (s["src"][1] - s["src"][0]) if s["kind"] == "talk" else s["frames"] / FPS
def add(s):
    global t; segs.append(s); t += fr(dur_of(s)) / FPS if s["kind"] == "talk" else s["frames"] / FPS

for it in C["sequence"]:
    sid = it.get("id")
    if "black" in it or "black_until" in it:
        d = it["black"] if "black" in it else it["black_until"] - t
        n["black"] += 1; add({"id": sid or f"black{n['black']}", "kind": "black", "frames": fr(d)})
    elif "teaser" in it:
        a, b = it["teaser"]; n["teaser"] += 1
        add({"id": sid or f"t{n['teaser']}", "kind": "talk", "src": [a, b], "framing": it.get("framing", "A"), "part": "teaser",
             "fade_in": it.get("fade_in", 6), "fade_out": it.get("fade_out", 9),
             "subs": [{"at": it.get("at", a), "mode": "stair", "l1": it["l1"], "l2": it["l2"], "l2_at": it["l2_at"], "red": it.get("red", [])}]})
    elif "title" in it:
        f = fr(it.get("dur", 4.3))
        add({"id": sid or "title", "kind": "title", "frames": f, "hold": f - 22, "text_fade": 11, "silence_tail_frames": 11, "lines": it["title"]})
    elif "act" in it:
        ids = it["act"]; a, b = B[ids[0]], B[ids[-1] + 1]; part = it.get("part", f"act{ids[0]}")
        s = {"id": sid or part, "kind": "talk", "src": [a, b], "framing": it.get("framing", "A"), "part": part, "subs": subs_for(a, b)}
        bl = [{"from": x, "to": y, "asset": k, "asset_in": ai} for x, y, k, ai in BROLL if a <= x and y <= b]
        if bl: s["broll"] = bl
        for k in ("fade_in", "sub_lead"):
            if k in it: s[k] = it[k]
        if "chapter" in it: s["chapter"] = {**it["chapter"], "frames": it["chapter"].get("frames", 69)}
        add(s)
    elif "card" in it:
        add({"id": sid or f"card_{it['card']['no'].strip('.').lower()}", "kind": "black", "frames": it.get("frames", CARD), "sfx": "card",
             "chapter_start": {**it["card"], "frames": it["card"].get("frames", 70)}})
    elif "raw" in it:
        add(dict(it["raw"]))
    else:
        raise ValueError(f"不认识的 sequence 项：{it}")

content = {"name": C["name"], "fps": FPS, "size": C.get("size", [1920, 1080]), "edition": "full",
           "source_size": C["source_size"], "talk_asset": "talk", "mirror": False, "logo_mask": None,
           "framings": C["framings"], "segments": segs,
           "roomtone": {"asset": "talk", "src": C["roomtone"]},
           "assets": {k: {"file": v, "kind": "real_footage", "badge": ""} for k, v in C["assets"].items()}}
json.dump(content, open(out_content, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
t, tl = 0.0, []
for s in segs:
    k = fr(s["src"][1] - s["src"][0]) if s["kind"] == "talk" else s["frames"]
    tl.append({"id": s["id"], "start": round(t, 3), "dur": round(k / FPS, 3)}); t += k / FPS
json.dump(tl, open(out_tl, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for x in tl: print(f"{x['start']:8.2f}  {x['dur']:6.2f}  {x['id']}")
print(f"total {t:.2f}s")
