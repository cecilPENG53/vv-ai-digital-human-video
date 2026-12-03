# 新建一期的项目骨架：目录、剪辑模板（已按预设改好调色和漂移）、docs/00 变更记录、episode.json、分镜和剪辑配置的空壳。
# 已存在的文件一律不覆盖。
#
#   python -X utf8 new_episode.py <项目目录> <标题> [--preset aiyan-night-study] [--segments 6] [--node-modules-from <上一期 edit/talk_vlog>]
#   例：python -X utf8 new_episode.py "<系列目录>\EP02-xxx" "xxx"
import argparse, datetime, json, os, re, shutil

HERE = os.path.dirname(os.path.abspath(__file__)); SKILL = os.path.dirname(HERE)
ap = argparse.ArgumentParser()
ap.add_argument("project"); ap.add_argument("title")
ap.add_argument("--preset", default="aiyan-night-study"); ap.add_argument("--segments", type=int, default=6)
ap.add_argument("--node-modules-from", help="复制上一期 talk_vlog/node_modules，省掉 npm install")
a = ap.parse_args()
P = json.load(open(os.path.join(SKILL, "presets", a.preset + ".json"), encoding="utf-8"))
root = os.path.abspath(a.project); today = datetime.date.today().isoformat()

def mk(*p):
    d = os.path.join(root, *p); os.makedirs(d, exist_ok=True); return d
def write(rel, text):
    p = os.path.join(root, rel)
    if os.path.exists(p): print("已存在，跳过", rel); return
    os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w", encoding="utf-8").write(text); print("写入", rel)

for d in ["docs", "assets/prompts", "outputs/broll", "outputs/preview", "outputs/edit", "edit/analysis", "work"]: mk(*d.split("/"))
for i in range(1, a.segments + 1): mk("outputs", f"SEG-{i:03d}")

# 剪辑模板
tv = os.path.join(root, "edit", "talk_vlog")
if not os.path.exists(tv):
    shutil.copytree(P["edit"]["template"], tv, ignore=shutil.ignore_patterns("node_modules", "out"))
    mj = os.path.join(tv, "main.js"); js = open(mj, encoding="utf-8").read()
    ov = P["edit"]["picture_overrides"]
    js, n1 = re.subn(r"grade:\s*\{[^}]*\}", f"grade: {ov['grade']}", js, count=1)
    js, n2 = re.subn(r"(drift:\s*\{\s*amp:\s*)[0-9.]+", rf"\g<1>{ov['drift_amp']}", js, count=1)
    open(mj, "w", encoding="utf-8").write(js)
    print(f"模板已复制；main.js 调色 {'已改' if n1 else '⚠️ 没找到'}，漂移 {'已关' if n2 else '⚠️ 没找到'}")
    mk("edit", "talk_vlog", "media")
    if a.node_modules_from:
        shutil.copytree(os.path.join(a.node_modules_from, "node_modules"), os.path.join(tv, "node_modules")); print("node_modules 已复制")
    else:
        print("下一步：cd edit/talk_vlog && npm install（或加 --node-modules-from 复制上一期的）")

rh = P["runninghub"]
write("episode.json", json.dumps({"title": a.title, "series": P["series"], "preset": a.preset, "created": today,
                                  "segments": a.segments, "runninghub": rh, "spent_usd": 0}, ensure_ascii=False, indent=1) + "\n")
write("docs/00-变更记录.md", f"""# {P['series']} · {a.title}

> 预设：`{a.preset}`（skill `vv-ai-digital-human-video/presets/{a.preset}.json`）——人物 {P['character']['name']}、{P['scene']['name']}、风格 `{P['style_file']}`。
> RunningHub 画布 `{rh['canvas']}`；人物图节点 `{rh['character_node']}`；场景图节点 `{rh['scene_node']}`（预设记录 {rh['verified']} 有效，生成前再查一次）。
> 主线：① 写稿（含表演节拍与镜头草案）→〔A 稿件定稿〕→ ② 写提示词 → ③ 打样第 1 段 → ④ 其余段并行 + 拼接样片 →〔B 样片〕→ ⑤ 剪辑成片（原片不剪）→〔C 成片〕

| 日期 | 版本 | 内容 | 花费 |
|---|---|---|---|
| {today} | v0.1 | 建项目骨架 | — |
""")
E = P["edit"]
title_lines = json.loads(json.dumps(E["title_lines"]).replace("{series}", P["series"]).replace("{theme}", "<主题>").replace("{date}", today.replace("-", ".")))
write("edit/edit_config.json", json.dumps({
    "name": f"{a.title}_剪辑版", "fps": 30, "size": [1920, 1080], "source_size": E["source_size"],
    "clip_len": E["clip_len"], "n_clips": a.segments, "cues": "analysis/cue_subs.json", "sub_clear": E["sub_clear"],
    "framings": E["framings"], "roomtone": [0, 0],
    "assets": {"talk": "media/talk.mp4", "memory": "media/memory.mp4"}, "broll": [],
    "sequence": [{"black": 1.9}, {"black_until": 14.6}, {"title": title_lines, "dur": 4.3},
                 {"act": [0, 1], "part": "no1", "fade_in": 5, "chapter": {"no": "NO1.", "title": "<第一幕>"}},
                 {"card": {"no": "NO2.", "title": "<第二幕>"}}, {"act": [2, 3], "part": "no2", "fade_in": 15, "sub_lead": 1},
                 {"card": {"no": "NO3.", "title": "<第三幕>"}}, {"act": [4, 5], "part": "no3", "fade_in": 15, "sub_lead": 1},
                 {"black": 1.5}],
    "_todo": "补金句预告、回忆段、空镜穿插、roomtone（主素材里一段安静的秒数）；clip_len 用实际样片时长。见 references/editing.md"},
    ensure_ascii=False, indent=1) + "\n")
print("完成：", root)
