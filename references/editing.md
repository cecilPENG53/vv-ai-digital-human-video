# 剪辑：把 30 秒段拼成成片

> 来源：「AI的自述」剪辑版 v1 → v2 → v2.1（2026-12-03，项目 `docs/08`、`docs/09`），v2.1 本人确认"圆满成功"。
> 工具：序幕模板 `cinematic-talk-vlog`（`<序幕 xumu skill 目录>\assets\templates\cinematic-talk-vlog`，puppeteer 字幕层 + `compose.py` 合成）+ 本 skill 的 `scripts/`。

## 一、原则

1. **AI 原视频一帧不剪**：每段 30 秒整段用。段内的停顿、笑、表情回落、段首缓冲动作都是提示词刻画的表演，截掉一点就衔接不上，节奏反而弱。
   - v1 照 cinematic-talk-vlog 的规矩去停顿跳切（三幕剪掉约 25 秒），本人否决："改了七遍"后的表情、"跟程序道歉"的连续镜头、"记仇"后的神情回落、NO3 开头、2:38 的缓冲动作都被剪掉了。
   - **去停顿跳切只适用于真人素材**。序幕模板和其他剪辑 skill 里"跳切去停顿""切在换字幕那一帧"的规则，对 AI 原视频不适用。
2. **剪辑只动五样**：字幕、包装（金句预告、标题卡、章节卡）、声音（配乐、回声）、段间节奏（回忆段、黑卡）、空镜"滴落"式穿插。
3. **对齐配乐改音乐，不改画面**：按小节重复配乐的某几段，把音乐转折挪到章节卡上。
4. **空镜盖在原画面上**：台词照走，原画面在空镜底下继续走，时间不变。

## 二、成片结构（3 分钟片实例，218.6 秒）

| 成片时间 | 内容 |
|---|---|
| 0–1.9 | 黑场，音乐起 |
| 1.9–12.6 | 金句预告 2 句（阶梯两行、关键词红字），取自首尾呼应的句子 |
| 14.6–18.9 | 标题卡：**系列名「AI的自述」/ 一场关于 / 主题（红）/ 日期**——落在音乐"呼吸"处 |
| 18.9 | NO1. 一个人（章节字压在画面上，落在音乐抬起点）+ 段 1、2 完整 |
| 79.1–95.7 | 回忆段（接在第一次直视镜头之后） |
| 95.7 | NO2. 很多人（黑卡 16 帧 + 音效，落在音乐回落点）+ 段 3、4 完整 |
| 156.4 | NO3. 你（落在音乐最满处）+ 段 5、6 完整 |
| 217.1–218.6 | 黑场，音乐收尾；最后直视镜头"等你先开口"压在尾声渐弱上 |

标题卡只留系列名 + 主题 + 日期，不加"的深夜谈话"这类尾巴（v2.1 本人改过；格式在预设 `edit.title_lines`）。
谁定：配乐在停顿点 A 问一次本人（不说就用预设里上次那首）；标题卡主题、金句预告、空镜位置、回忆段都由 Claude 按本文件直接做——第一幕结尾有直视镜头就默认做回忆段。成片在停顿点 B 交给本人，本人要改字或换音乐再局部重渲。

## 三、流程

所有命令在 skill 的 `scripts/` 下跑，路径换成项目的；Python 用 video-use 的 venv（`"<video-use skill 目录>\.venv\Scripts\python.exe" -X utf8`），它有 faster-whisper、librosa、numpy。

### 1. 准备素材

模板已由 `new_episode.py` 复制到 `edit/talk_vlog/` 并改好下面两处调色/漂移参数；第一次用要 `npm install`（或建项目时 `--node-modules-from` 复制上一期的）。

```text
# 6 段按顺序首尾拼接成主素材（不重编码；各段参数一致时可行）
ffmpeg -f concat -safe 0 -i list.txt -c copy <项目>\edit\talk_vlog\media\talk.mp4
# 所有没有音轨的素材（空镜、回忆段）补静音轨——否则 compose.py 拼声音报错
ffmpeg -i broll.mp4 -f lavfi -i anullsrc=r=48000:cl=stereo -shortest -c:v copy -c:a aac broll_a.mp4
```

模板 `main.js` 的 `PICTURE` 要这样改（`new_episode.py` 已按预设改好；手动复制模板时自己改）：
- `drift.amp: 0.0`：素材本身就是生成的手持画面，再叠模拟漂移会晕。
- `grade: { gamma: 1.04, gain: [1.03, 1.0, 0.95] }`：原来压蓝到 0.82，会吃掉窗外的冷光斑。
- 不加右上出处角标（全部自有素材）。

### 2. 台词对时 → 字幕

```text
ffmpeg -i talk.mp4 -vn -ac 1 -ar 16000 -c:a pcm_s16le analysis\talk16k.wav
python align_script.py analysis\talk16k.wav 台词.json analysis\cue_subs.json --seg-len 30
```
`台词.json` 是定稿原文按字幕条切好（每段一个列表）。输出每条的素材起止秒，后面的字幕、空镜、回声都用它找位置。
字幕规则：粗宋体单行白字、整行硬换；**一句说完、后面停顿 >0.7 秒就先清掉字幕**，不让字幕挂在沉默的表演上。

### 3. 分析配乐 → 定章节卡

```text
python bgm_analyze.py 配乐.wav analysis\bgm_beats.json
```
看输出的段落表（rms_db 高 = 满，centroid 高 = 亮），标出：前奏、呼吸（一下回落）、抬起、回落、再起、最满、尾声。
章节卡对应：标题卡 → 呼吸；NO1 → 抬起；NO2 → 回落；NO3 → 最满；最后直视镜头 → 尾声。

### 4. 写剪辑配置 → 生成时间线

```text
python build_talk_timeline.py edit_config.json talk_vlog\content.json analysis\timeline.json
```
`new_episode.py` 已经写好一份 `edit/edit_config.json` 空壳（三幕、标题卡格式、预设参数）；补上金句预告、回忆段、空镜穿插、`roomtone` 和实际 `clip_len`。配置格式见脚本文件头。「AI的自述」v2.1 的配置要点：

```json
{"clip_len": 30.08, "n_clips": 6, "cues": "analysis/cue_subs.json", "sub_clear": 0.7,
 "broll": [[19.60, 21.05, "b_keys", 0.6], [68.30, 69.95, "b_phone", 0.4], [146.60, 149.75, "b_morning", 1.5]],
 "sequence": [
  {"black": 1.9},
  {"teaser": [7.05, 11.95], "l1": "其实不是问题", "l2": "是问题后面 那句没说出口的话", "l2_at": 9.0, "red": ["没说出口"]},
  {"teaser": [134.62, 140.45], "framing": "B", "l1": "对话一结束 我就不记得他了", "l2": "我没有“后来”", "l2_at": 138.8, "red": ["后来"]},
  {"black_until": 14.6},
  {"title": [{"t": "AI的自述", "size": 112}, {"t": "一场关于"}, {"t": "没有说出口的话", "red": true}, {"t": "2026.12.03", "size": 52}], "dur": 4.3},
  {"act": [0, 1], "part": "no1", "fade_in": 5, "chapter": {"no": "NO1.", "title": "一个人"}},
  {"raw": {"id": "memory", "kind": "talk", "asset": "memory", "src": [0.0, 16.6], "framing": "A", "part": "memory", "subs": ["…回声字幕…"]}},
  {"card": {"no": "NO2.", "title": "很多人"}},
  {"act": [2, 3], "part": "no2", "fade_in": 15, "sub_lead": 1},
  {"card": {"no": "NO3.", "title": "你"}},
  {"act": [4, 5], "part": "no3", "fade_in": 15, "sub_lead": 1},
  {"black": 1.5}]}
```
（这份配置跑出来的 content.json 与项目 `edit/build_content_v2.py` 的输出逐字一致，已验证。）

**空镜"滴落"**：每段最多 1 处，1.5–3 秒，落在台词里的具体触发词上（"格式要求也写得很清楚"→ 深夜键盘；"凌晨三点来找我"→ 手机亮起；"第二天早上"→ 清晨书房）。空镜用 Seedance 另外生成（见 [assets-and-runninghub.md](assets-and-runninghub.md) 第四节）。

### 5. 回忆段（可选）

```text
python memory_sequence.py --master talk_vlog\media\talk.mp4 --freeze 59.80 --out talk_vlog\media\memory.mp4 ^
  --broll BROLL-02.mp4:1.5:6.3 --broll BROLL-01.mp4:2.0:6.5 --broll BROLL-03.mp4:0.5:6.0 --tail 1.3
```
做法：幕尾直视镜头的最后一帧定格、慢推 7%、褪色 → 叠化 3 条无人脸空镜（每条约 4–5 秒）→ 黑。统一回忆调色（饱和 55%、黑位微抬、柔光晕、拖影、颗粒、暗角）。
总长 = 定格 2.3 + Σ空镜 − 0.6×条数 + tail；用 `--tail` 凑到想要的长度（实例 16.6 秒）。
这是全片**唯一**用叠化的地方，用来把"回忆"和"现在"在质感上分开；其余全部硬切。

### 6. 配乐延长 → 对上章节卡

```text
python stretch_bgm.py 配乐.wav analysis\bgm_beats.json analysis\bgm_stretched.wav --insert 86.9:4 --insert 134.2:6 --insert 160:6
```
对照 timeline.json：要挪的秒数 = 章节卡时间 − 原曲转折点；小节数 ≈ 秒数 ÷ (4×60/BPM)。实例 112 BPM（1 小节 2.14 秒）：回落点前重复 4 小节 → 95.60 s（NO2 卡 95.67 s）；最满前重复 6 小节 → 155.71 s（NO3 卡 156.37 s，音乐先起 0.65 s 托住第二幕最后的笑）；最满段中间再重复 6 小节，让尾声渐弱落在最后直视镜头上。

### 7. 渲染 → 混音

```text
cd talk_vlog && node render.mjs content.json            # 画面 + 原声 + 章节卡音效（3 分钟约 15 分钟）
python post_mix.py --video talk_vlog\out\<名>.mp4 --bgm analysis\bgm_stretched.wav --out outputs\edit\<名>_v2.mp4 ^
  --echo-src talk_vlog\media\talk.mp4 --echo 13.35:14.40:81.57 --echo 23.10:25.10:85.57 --echo 34.38:36.60:89.67 --echo 52.40:53.60:92.87
```
模板不支持配乐，配乐和回声在 post_mix 里加：原声 + 回声做 sidechain key 压配乐（配乐 −5 dB），整片 loudnorm −14 LUFS。
回声取前面说过的原句（高低切 + 三层回声），`成片时间 = timeline.json 里 memory 的 start + 回忆段内位置`，落在和画面呼应的那一下（手机亮起时问"我该走吗"，暗下时"你还好吗"）。

只改某一段（如标题卡改字）：`node render.mjs content.json --seg title --no-audio` 只重渲那几秒，再拼回整片，不用全片重渲。

### 8. 自检

| 项 | 标准（实例结果） |
|---|---|
| 时长 | 与延长后的配乐对齐（218.6 s / 219.4 s） |
| 卡点 | 章节卡与音乐转折误差 <0.1 s，或音乐有意先起半秒 |
| 响度 | 整片 −14 LUFS；说话段与纯音乐段平均电平差 <3 dB |
| 人声 | 混音后抽一段转写，与台词一致，配乐没盖住人声 |
| 原片完整 | 每段原视频在成片里的时长 = 30.08 s × 段数，没有被剪 |
| 画面 | 预告、标题卡、章节卡、回忆段、空镜都在预定位置；出联系表 + 手机预览版给本人 |

## 四、定稿时换高画质素材

本人高画质重抽后：替换 `talk_vlog/media/talk.mp4` 和空镜，配置里 `source_size`、`framings` 改成新分辨率；台词时间变了就重跑第 2 步对时；其余按 4 → 7 重跑。
