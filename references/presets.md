# 默认预设：每期不重做的东西

> 数字人"全部默认好、合并好"：人物、场景、风格、声线、生成参数、剪辑参数都在预设里，新一期直接从选题开始。
> 机器读：`presets/aiyan-night-study.json`（`new_episode.py` 用它；`shot_templates` 是写提示词时复制用的常用镜头句）。人读：本文件。

## 当前默认：`aiyan-night-study`（「AI的自述」）

| 项 | 默认值 | 来源 |
|---|---|---|
| 系列名 | AI的自述（标题卡第一行） | 第一期 v2.1 |
| 人物 | **阿言**：约 24 岁男性，冷调灰棕微卷中短发，左眼下小痣，浅灰圆领针织，领夹麦 | 三栏设定图 `<系列目录>\assets\images\CHR-001_三栏设定图_v1_seedream55_A.png` |
| 场景 | 夜间书房：深色木书桌、书架、龟背竹、蘑菇台灯、窗外城市夜景 | `<系列目录>\assets\images\SCN-001_书房_v1_A.png` |
| RunningHub | 画布 `<你的 RunningHub 画布 id>`；人物图节点 `<人物图节点 id>`；书房图节点 `<场景图节点 id>` | 2026-12-03 |
| 风格 | 夜间书房手持访谈：[style-night-study-interview.md](style-night-study-interview.md)（固定块 1–5、环境词汇、表演词汇、避免项） | 第一期拆解 |
| 轴线与光 | 采访者在镜头左侧画外；他永远朝画面左侧看；主光从画面左侧来（短光位） | — |
| 形态 | 混合：主体访谈（看采访者），全片 2 次直视镜头 | 第一期 |
| 声线 | 风格文件固定块 4 的文字描述；**不用音色参考**（6 段只靠文字也像同一个人） | 第一期 |
| 生成 | Seedance 2.5 Global 全模态，480p、30 秒、16:9、生成音频；参考图 = 人物 + 书房；约 $3.86/段 | 第一期 |
| 空镜 | 480p、8 秒、无声；不连人物图；同房间的空镜连书房图 | 第一期 |
| 镜头句 | 各景别的"可见朝向结果"写法、拉焦写法、各景别手持状态（预设 JSON 的 `shot_templates`） | 第一期实测 |
| 剪辑 | 序幕 cinematic-talk-vlog；关模板漂移（`drift.amp 0`）；调色 `gamma 1.04 / gain [1.03, 1.0, 0.95]`；字幕停顿 >0.7 秒清屏；标题卡 = 系列名 / 一场关于 / 主题（红）/ 日期；配乐 −5 dB 闪避，整片 −14 LUFS | 剪辑版 v2.1 |
| 配乐 | 停顿点 A 问一次本人这期用哪首；没说就用上次的 `<系列目录>\背景音乐参考\1.wav` | 第一期 |

预设不改的前提下，每期只变：选题、稿件（含表演节拍与镜头草案）、提示词时间轴、配乐（可选）、空镜内容。

## 生成前确认节点还在

每期第 ④ 步建视频节点之前：
1. `canvas_node_get` 查人物、书房两个图片节点（画布 `<你的 RunningHub 画布 id>`）。
2. 都在 → 新视频节点直接连这两个节点。
3. 节点不见了、图片链接过期、或要换画布 → 按 [assets-and-runninghub.md](assets-and-runninghub.md) 第二节重新上传：`canvas_media_upload` 要上传链接 → Claude in Chrome 打开 → `file_upload` 传上表的本地图片（>10 MB 先转高质量 JPG）→ `canvas_media_status` 等完成。
4. 把新的画布 id / 节点 id 写回 `presets/aiyan-night-study.json` 的 `runninghub`，`verified` 改成当天日期，并在这期 `docs/00` 记一行。

本地图片是唯一的源头，节点丢了重传即可，**不重新出图**（重出会换脸）。

## 新人物 / 新风格（支线）

只有本人明确要换人物、换场景或换风格时才走支线，走完生成一份新预设，主线照常：

1. 拆参考 → [breakdown-framework.md](breakdown-framework.md)
2. 定风格 → 新建 `references/style-<名字>.md`（格式照 night-study-interview，固定块的标题和 ```text 块格式保持一致，方便每段原样复制）
3. 出资产 → [assets-and-runninghub.md](assets-and-runninghub.md)
4. 复制 `presets/aiyan-night-study.json` 为 `presets/<新 id>.json`，改人物、场景、节点、`style_file`、`vars`、`shot_templates`（轴线或人物朝向变了，镜头句要跟着改）
5. 用新预设跑一段打样，验证镜头句和固定块，再进主线
