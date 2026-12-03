# 分镜表 → 提示词（机械生成）：读分镜 JSON + 预设 + 风格文件，按 30 秒提示词合同 v2 拼出每段 Seedance 提示词和空镜提示词，
# 同时检查 30 秒镜头配方，并可输出给本人过目的分镜表 Markdown。
#
#   python -X utf8 build_prompts.py <storyboard.json> --out <项目>/assets/prompts [--table <项目>/docs/02-分镜.md] [--preset aiyan-night-study] [--strict]
#
# 固定块、环境词汇、避免项从预设的 style_file 读（按"## 固定块 N"标题下的 ```text 块、环境词汇表的代号行、"## 避免项"读）；
# 各景别的镜头句（可见朝向结果、拉焦写法、手持状态）从预设 JSON 的 shot_templates 读。分镜格式见 references/storyboard.md。
import argparse, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__)); SKILL = os.path.dirname(HERE)
ap = argparse.ArgumentParser()
ap.add_argument("storyboard"); ap.add_argument("--out", required=True); ap.add_argument("--table")
ap.add_argument("--preset"); ap.add_argument("--strict", action="store_true")
args = ap.parse_args()

SB = json.load(open(args.storyboard, encoding="utf-8"))
pid = args.preset or SB.get("preset", "aiyan-night-study")
P = json.load(open(os.path.join(SKILL, "presets", pid + ".json"), encoding="utf-8"))
T = P["shot_templates"]; V = P["vars"]; NAME = P["character"]["name"]
style = open(os.path.join(SKILL, P["style_file"]), encoding="utf-8").read()

def sub_vars(s):
    for k, v in V.items(): s = s.replace("{" + k + "}", v)
    return s
def block(title_re):
    m = re.search(r"^##\s*" + title_re + r".*?\n```text\n(.*?)\n```", style, re.S | re.M)
    if not m: sys.exit(f"风格文件里找不到：{title_re}")
    return sub_vars(m.group(1).strip())
FIX = {k: block(r) for k, r in [("scene", "固定块 1"), ("light", "固定块 2："), ("camera", "固定块 2b"), ("anchor", "固定块 3"),
                                 ("voice", "固定块 4"), ("decl", "固定块 5"), ("avoid", "避免项")]}
VOCAB = {m.group(1): m.group(2).strip() for m in re.finditer(r"^\|\s*((?:INS|ECU|FG)-\S+?)\s*\|\s*(.+?)\s*\|", style, re.M)}

FACE = {"MCU", "CU", "PRO", "M", "W", "D", "ECU-眼"}
SIZE_CN = {"MCU": "3/4中近景", "CU": "3/4近景", "PRO": "近侧面", "M": "中景", "W": "全景", "D": "直视镜头近景",
           "ECU-眼": "眼部特写", "ECU-手": "手部特写", "INS": "插入"}
num = lambda x: (f"{x:.1f}".rstrip("0").rstrip(".") if isinstance(x, float) else str(x))
han = lambda s: len(re.findall(r"[一-鿿0-9]", s))

def say(sh):
    if sh.get("say"): return sh["say"]
    return f"“{sh['line']}”" if sh.get("line") else ""

def fg_text(sh):
    fg = sh.get("fg")
    if not fg: return T["no_fg"]
    return VOCAB.get(fg, fg)

def shot_text(i, sh):
    a, b = sh["t"]; kind = sh["size"]; head = f"{num(a)}–{num(b)}秒｜镜头{i}｜" + ("" if i == 1 else "硬切到")
    hand = sh.get("hand", T["hand"].get("INS" if kind == "INS" else kind, "手持，轻微漂浮"))
    extra = ("，" + sh["move"]) if sh.get("move") else ""
    out = []
    if kind == "INS":
        out.append(f"{head}插入镜头，画面里没有人：{VOCAB.get(sh['ins'], sh['ins'])}；{hand}{extra}。")
        out.append(f"画外音：他的声音继续，{sh.get('vo', '不停顿')}：{say(sh)}")
    elif kind == "ECU-手":
        out.append(f"{head}{T['ECU-手'].replace('{action}', sh.get('action', '一动不动'))}；{hand}{extra}。")
        out.append(f"画外音：他的声音继续，{sh.get('vo', '不停顿')}：{say(sh)}" if sh.get("line") or sh.get("say") else "")
    else:
        rack = isinstance(sh.get("focus"), dict) and "reveal" in sh["focus"]
        body = T[kind].replace("{fg}", fg_text(sh)) if "{fg}" in T[kind] else T[kind]
        if kind not in ("D",) and not rack and T["focus_lock"] not in body: body += "，" + T["focus_lock"]
        line1 = f"{head}{body}；{hand}{extra}。"
        if kind not in ("D", "ECU-眼"): line1 += T["light"]
        out.append(line1)
        if rack: out.append("焦点：" + T["focus_reveal"].replace("{obj}", sh["focus"]["reveal"]))
        elif sh.get("focus") == "follow": out.append("焦点：" + T["focus_follow"])
        gz = sh.get("gaze", "camera" if kind == "D" else ("" if kind == "ECU-眼" else "interviewer"))
        gz = T["gaze"].get(gz, gz)
        act = sh.get("act", "")
        s = say(sh)
        perf = f"画面与表演：{gz}{act}" + (("，说：" + s) if s else "")
        if kind == "D" and sh.get("hold"): perf += f"说完不移开视线，安静{num(sh['hold'])}秒，不笑。"
        out.append(perf)
    if sh.get("sound"): out.append("声音：" + sh["sound"])
    return "\n".join(x for x in out if x)

def first_clause(text, strip=""):
    c = re.split(r"[，,；;]", text)[0]
    return re.sub(strip, "", c) if strip else c

def brief(sh):
    k = sh["size"]
    if k == "INS": return f"{first_clause(VOCAB.get(sh['ins'], sh['ins']))}的插入镜头"
    s = SIZE_CN[k]
    if sh.get("fg"): s = f"前景{first_clause(fg_text(sh), r'^前景是(虚化的)?')}的{s}"
    if isinstance(sh.get("focus"), dict): s += f"（焦点从{sh['focus']['reveal']}到他）"
    return s

def check(seg):
    shots, dur, probs = seg["shots"], seg.get("dur", 30), []
    t = 0
    for sh in shots:
        if abs(sh["t"][0] - t) > 1e-6: probs.append(f"时间不连续：{sh['t']}")
        t = sh["t"][1]
    if abs(t - dur) > 1e-6: probs.append(f"总长 {t} ≠ {dur}")
    n = len(shots); face = [s for s in shots if s["size"] in FACE]
    ft = sum(s["t"][1] - s["t"][0] for s in face)
    if not 5 <= n <= 7: probs.append(f"镜头数 {n}（应 5–7）")
    if ft / dur < 0.7: probs.append(f"人脸时长 {ft:.1f}s = {ft / dur:.0%}（应 ≥70%）")
    for s in face:
        if s["size"] != "ECU-眼" and s["t"][1] - s["t"][0] < 4: probs.append(f"人脸镜头 {s['t']} 短于 4 秒")
    ins = [i for i, s in enumerate(shots) if s["size"] == "INS"]
    if len(ins) > 2: probs.append("插入镜头超过 2 个")
    if any(b - a == 1 for a, b in zip(ins, ins[1:])): probs.append("两个插入镜头相邻")
    for i in ins:
        d = shots[i]["t"][1] - shots[i]["t"][0]
        if not 1.5 <= d <= 3: probs.append(f"插入镜头 {shots[i]['t']} 时长 {d}（应 1.5–3）")
    if not any(s.get("fg") for s in shots): probs.append("没有前景镜头")
    if not any(s["size"] in ("INS", "ECU-手", "ECU-眼") for s in shots): probs.append("没有插入或特写")
    if sum(isinstance(s.get("focus"), dict) for s in shots) > 2: probs.append("拉焦超过 2 次")
    if len({s["size"] for s in shots}) < 3: probs.append("景别少于 3 种")
    chars = sum(han(s.get("line", "") + s.get("say", "")) for s in shots)
    if not 60 <= chars <= 95: probs.append(f"台词 {chars} 字（30 秒应 67–95）")
    return probs, chars, ft / dur

os.makedirs(args.out, exist_ok=True)
N = len(SB["segments"]); bad = False; table = [f"# 分镜：{SB.get('title', '')}\n"]
for seg in SB["segments"]:
    i = seg["seg"]; dur = seg.get("dur", 30); last = i == N
    probs, chars, fr = check(seg)
    print(f"SEG-{i:03d}  {len(seg['shots'])} 镜  台词 {chars} 字  人脸 {fr:.0%}  " + ("✅" if not probs else "⚠️ " + "；".join(probs)))
    bad |= bool(probs)
    goal = (f"真人实拍访谈纪录片质感；固定30秒分段；第{i}/{N}单元；本单元时长{num(dur)}秒；{'最后单元' if last else '非最后单元'}；16:9；"
            f"单人坐在书桌前接受画外采访者访谈，采访者始终在镜头左侧画外，不入画。" + (f"接上一段：{seg['prev']}" if seg.get("prev") else "") + seg.get("note", ""))
    rhythm = (f"{num(dur)}秒共{len(seg['shots'])}个镜头：" + " → ".join(brief(s) for s in seg["shots"]) +
              "。全部硬切，切点在句尾或换气处；插入镜头和特写期间他的声音以画外音继续，不停顿。")
    avoid = FIX["avoid"].rstrip("。") + ("、" + "、".join(seg["avoid_extra"]) if seg.get("avoid_extra") else "") + "。"
    txt = "\n\n".join([
        "【生成目标】\n" + goal,
        f"【参考与角色锁定】\n参考图1：{NAME}的三栏人物设定图（锁定脸、发型发色、痣的位置、衣服）。\n"
        f"参考图2：书房场景图（锁定房间布局、书桌、台灯、书架、龟背竹和窗户的位置）。\n" + FIX["anchor"],
        "【场景】\n" + FIX["scene"], "【光影】\n" + FIX["light"], "【镜头节奏】\n" + rhythm, "【运镜】\n" + FIX["camera"],
        "【角色声线】\n" + FIX["voice"],
        "【时间轴】\n" + "\n\n".join(shot_text(k, s) for k, s in enumerate(seg["shots"], 1)),
        "【生成声明】\n" + FIX["decl"], avoid])
    open(os.path.join(args.out, f"SEG-{i:03d}_video.txt"), "w", encoding="utf-8").write(txt + "\n")
    table.append(f"\n## SEG-{i}（{num((i - 1) * 30)}–{num((i - 1) * 30 + dur)} 秒）｜他对采访者做的事：{seg.get('verb', '')}\n")
    table.append("| # | 时间 | 景别 | 前景 | 焦点 | 台词 | 表演 / 画面 | 插入对应 |\n|---|---|---|---|---|---|---|---|")
    for k, s in enumerate(seg["shots"], 1):
        foc = f"拉焦：{s['focus']['reveal']}→他" if isinstance(s.get("focus"), dict) else ("跟焦" if s.get("focus") == "follow" else "")
        perf = s.get("act") or s.get("action") or VOCAB.get(s.get("ins", ""), "")
        table.append(f"| {k} | {num(s['t'][0])}–{num(s['t'][1])} | {SIZE_CN[s['size']]} | {s.get('fg', '')} | {foc} | {s.get('line', s.get('say', ''))} | {perf} | {s.get('relation', '')} |")
for b in SB.get("broll", []):
    ref = "参考图1：书房场景图（同一个房间）。\n\n" if b.get("scene_ref") else ""
    txt = (f"【生成目标】\n真实纪录片质感空镜；{b.get('dur', P['broll']['duration'])}秒；16:9；画面里没有人，不出现人脸。\n\n{ref}"
           f"【画面】\n{b['desc']}\n\n【运镜】\n手持纪录片摄影，极轻的漂浮，不是三脚架的静止画面，也不是剧烈抖动。\n\n"
           f"【生成声明】\n真人实拍纪录片质感，16:9。无人物、无人脸、无字幕、无可读文字（屏幕和纸面内容看不清）、无水印、无Logo、无背景音乐。")
    open(os.path.join(args.out, f"{b['id']}_{b['name']}.txt"), "w", encoding="utf-8").write(txt + "\n")
    print(f"{b['id']} {b['name']}（{b.get('use', '')}）")
if SB.get("broll"):
    table.append("\n## 空镜（剪辑用）\n\n| 编号 | 内容 | 时长 | 用在 |\n|---|---|---|---|")
    table += [f"| {b['id']} | {b['desc']} | {b.get('dur', 8)}s | {b.get('use', '')} |" for b in SB["broll"]]
if args.table: open(args.table, "w", encoding="utf-8").write("\n".join(table) + "\n"); print("分镜表 →", args.table)
print("提示词 →", args.out)
if bad and args.strict: sys.exit(1)
