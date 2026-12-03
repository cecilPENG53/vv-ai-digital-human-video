---
name: vv-ai-digital-human-video
description: 照「AI的自述」第 1 期真实跑通的流程，调用一次做完一条约 3 分钟的写实 AI 数字人访谈视频：写稿（按 30 秒分段，附表演节拍和镜头草案）→ 写 Seedance 2.5 提示词（固定块 + 镜头节奏 + 景别×前景×焦点 + 插入镜头）→ RunningHub 打样第 1 段、自检、修法先在下一段验证 → 其余段并行、拼接样片 → 原片不剪地剪成片（配乐卡点、回忆段、空镜穿插、预告/标题卡/章节卡/字幕）。人物阿言、夜间书房、风格、声线、生成和剪辑参数是默认预设；换人物/风格才走拆参考、出资产的一次性准备。用户说"做一条数字人视频""AI的自述下一期""一键成片""AI 自述""数字人访谈片""AI 博主口播""把数字人样片剪成片""拆一下这个口播/访谈参考"时使用。不用于多人剧情戏、武戏或纯视觉奇观。
---

# AI 数字人视频：照第 1 期跑通的流程做成片

本 skill 只写**真实跑通过的步骤**。第 1 期每一步"我做了什么 / 本人改了什么 / 我接着怎么优化"：项目 `<系列目录>\docs\11-实际流程还原.md`；问题与规则汇总：[RETRO.md](RETRO.md)。

## 运行方式

**默认自主**：能自己判断的（选图、镜头、改提示词、重跑、空镜、卡点、混音）直接做，事后报告做了什么、花了多少，**不问"你来定"**。
**停下来等本人的点**（第 1 期本人实际介入的地方）：

| 停顿 | 给本人看什么 | 第 1 期本人在这里做了什么 |
|---|---|---|
| **A 稿件定稿** | 全文（按 30 秒段）+ 每段表演节拍与镜头草案 + 预计花费 | "就用这版"；扩 3 分钟时补 4 段后确认 |
| **B 样片** | 拼接好的无包装样片 + 自检表 | 给方向性反馈："镜头切换更丰富""SEG-2 不用重跑" |
| **C 成片** | 剪辑版 + 手机预览 + 剪辑方案 | "不要硬剪原视频""标题改成…"→ 改版直到通过 |

本人说"直接做完"时，B 不停（样片和自检写进 C 的报告）。

## 每一期：5 步

| # | 步骤 | 读 | 怎么做（第 1 期实际做法） | 产出 |
|---|---|---|---|---|
| ① | 写稿 | [script-writing.md](references/script-writing.md) | 约 3 分钟三幕（一个人 / 很多人 / 你），每段 67–95 字；每段附**表演节拍 + 镜头草案**表（这就是我们用的分镜，不另做分镜步骤）；首尾呼应、全片 2 次直视镜头 | `docs/04-稿件.md` → **停顿 A** |
| ② | 写提示词 | [prompt-contract.md](references/prompt-contract.md)、[shot-library.md](references/shot-library.md)、[style-night-study-interview.md](references/style-night-study-interview.md)、示例 `references/examples/` | 手写：风格固定块原样复制 + 【镜头节奏】+ 时间轴（每镜：景别×前景×焦点 / 画面与表演 / 声音；插入镜头写画外音）；每段配一张镜头表写进提示词说明文档 | `assets/prompts/SEG-00N_video_fw2.txt`、`docs/05-视频提示词.md` |
| ③ | 打样 | [assets-and-runninghub.md](references/assets-and-runninghub.md)、[qa.md](references/qa.md) | 跑第 1 段 480p → 自检（抽帧、`motion.py` 测晃动、转写核台词、查朝向和痣）→ 有问题：**修法先用在下一段验证，生效再回填重跑** | `outputs/SEG-001/`、自检表 |
| ④ | 其余段并行 | 同上 | 其余段同时建节点同时跑 → 逐段自检 → ffmpeg 拼一版无包装样片 | `outputs/preview/…样片.mp4` → **停顿 B** |
| ⑤ | 剪辑成片 | [editing.md](references/editing.md) | 配乐分析 → 生成无人空镜 → 台词逐字对时 → 回忆段 → 序幕 cinematic-talk-vlog 模板做预告/标题卡/章节卡/字幕 → **原片一帧不剪**，按小节延长配乐对齐章节卡 → 混音 → 本人反馈后局部重渲 | `outputs/edit/…剪辑版.mp4` → **停顿 C** |

开工：`python -X utf8 scripts/new_episode.py <项目目录> <标题>` 建目录、复制已调好的剪辑模板（可选，手动建同样的目录也行）。

## 生成规则（③④）

1. 先 `canvas_node_get` 确认预设里的人物图、书房图节点还在；不在就按 [presets.md](references/presets.md) 重传，不重新出图。
2. 建节点 → `canvas_node_estimate` → `canvas_node_run` → `canvas_task_get` 查完成 → `canvas_node_outputs` 拿链接下载。
3. 限流 / 超时：换一个新的 runRequestId 重试同一个节点；不新建节点重跑。
4. 第 1 段约 $3.86 直接跑；并行跑其余段、空镜前在报告里写总价。每次运行在 docs 运行记录里记节点 id、taskId、花费。

## 硬规则（每条都来自第 1 期本人的纠正或实测）

1. **风格先进提示词才跑**：风格没沉淀成固定块之前不调用付费生成（本人叫停过）。
2. **固定块原样复用**：【场景】【光影】【运镜】【声线】【人物锚点】每段一字不改，只改【镜头节奏】【时间轴】。
3. **写可见结果，不写镜头操作**：人脸镜头句首写"左脸占大部分、右耳被挡住、眼睛朝画面左侧"；拉焦写"开头只有前景灯罩清楚，他是一团模糊人影，然后慢慢变清楚"（"焦点从A移到B"实测不执行）；手部特写写"桌上没有任何东西"。
4. **30 秒一段，480p 打样**；高画质由本人重新抽卡，不用升清。
5. **音频只作音色参考**（默认不用）；不用真人的克隆音色。
6. **不生成后期元素**：字幕、章节卡、配乐、花字都在剪辑里做。
7. **AI 原视频一帧不剪**：停顿、笑、表情回落、缓冲动作都是表演；对齐配乐改音乐不改画面；去停顿跳切只用于真人素材。
8. **运镜分析要实测运动**，不能只看静态抽帧（拆参考时漏过手持感）。

## 一次性准备（第 1 期做过，结果已在预设里）

换人物、场景或风格时才重走，走完更新 [presets.md](references/presets.md)：

| 步 | 读 | 第 1 期做法 / 本人拍板 |
|---|---|---|
| 立项 | — | 工具链实测；本人定：写实真人、Seedance 2.5 Global、造物社出图、不升清 |
| 拆参考 | [breakdown-framework.md](references/breakdown-framework.md) | 10 项拆解 + 运镜实测；形态（访谈 / 口播 / 混合） |
| 定风格 | 照 [style-night-study-interview.md](references/style-night-study-interview.md) 建 `style-<名字>.md` | 固定块 + 机位预设 + 环境/表演词汇 |
| 人物采访 + 出图 | [assets-and-runninghub.md](references/assets-and-runninghub.md) | 两轮选择题采访；Seedream 5.5 出 2 张，挑痣位置、发色最准的 |
| 场景图 + 上传 | 同上 | Seedream 5.5 出 2 张挑 1；Chrome 文件上传到 RunningHub |

## 与其他 skill 的分工

- 表演层按 `vv-higacting-zh`：写他在做什么事，不写脸摆什么表情。
- 30 秒分段、声线、台词—动作—声音绑定沿用 `digital-human-vlog-compiler` 合同A。
- 人物设定图按 `character-asset-prompt-builder` 三栏模板，全身栏带头。
- 剪辑模板用序幕 `cinematic-talk-vlog`，按 editing.md 关掉跳切和漂移。

## 项目档案（照第 1 期）

`docs/00` 变更记录（每次交付一行）、`04` 稿件、`05` 提示词说明 + 运行记录、`07` 样片自检、`08/09` 剪辑方案；`assets/images|prompts/`；`outputs/SEG-00N|broll|preview|edit/`；`edit/`（剪辑工程）。

## 脚本

| 脚本 | 步骤 | 用途 |
|---|---|---|
| `scripts/new_episode.py` | 开工 | 建目录、复制调好的剪辑模板（可选） |
| `scripts/motion.py` | ③、准备 | 测镜头晃动（样片加 `--min-len 3`） |
| `scripts/align_script.py` | ⑤ | 定稿台词逐条对时 |
| `scripts/bgm_analyze.py` | ⑤ | 配乐节拍、段落点 |
| `scripts/memory_sequence.py` | ⑤ | 回忆段 |
| `scripts/build_talk_timeline.py` | ⑤ | 剪辑配置 → 模板 content.json（原片不剪） |
| `scripts/stretch_bgm.py` | ⑤ | 配乐按小节延长对齐章节卡 |
| `scripts/post_mix.py` | ⑤ | 原声 + 回声 + 配乐闪避 + −14 LUFS |

Python 一律加 `-X utf8`；faster-whisper / librosa 用 video-use 的 venv（见 editing.md）。
