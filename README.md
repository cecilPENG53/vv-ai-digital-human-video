# vv-ai-digital-human-video · v1.0 免费版

用 Claude Code 一次做完一条约 3 分钟的**写实 AI 数字人访谈视频**：写稿 → 写 Seedance 2.5 提示词 → RunningHub 打样 → 其余段并行 → 原片不剪地剪成片。
这是「AI的自述」第 1 期《凌晨两点的辞职信》真实跑通流程的原版整理，只写跑通过的步骤。

## 安装

把 `vv-ai-digital-human-video/` 整个文件夹放进 `~/.claude/skills/`，对 Claude 说"做一条数字人视频"即可调用。
调用时**不要带参数**（见下方已知问题 1）。

## 用之前要准备

| 依赖 | 用在哪 | 说明 |
|---|---|---|
| RunningHub 画布 MCP | ③④ 生成视频 | 模型 Seedance 2.5 Global 全模态；480p / 30 秒约 3.86 美元一段 |
| 一个出图服务 | 一次性准备：人物图、场景图 | 原版用的是造物社的 Seedream 5.5，可换成任意文生图 |
| 序幕 `cinematic-talk-vlog` 剪辑模板 | ⑤ 剪辑 | 原版依赖作者本地的序幕 skill；没有的话按 `references/editing.md` 的思路换成自己的剪辑工程 |
| video-use 的 Python 环境（faster-whisper、librosa） | 自检转写、配乐分析 | 任意装了这两个库的 Python 都行 |
| ffmpeg、Node.js | 拼接、剪辑渲染 | — |
| 配套 skill（可选） | 表演写法、人物设定图 | `vv-higacting-zh`、`digital-human-vlog-compiler`、`character-asset-prompt-builder`；没有也能跑，参考文件里已写清做法 |

## 第一次用：换成你自己的人物

`presets/aiyan-night-study.json` 是原作者的默认人物"阿言"和夜间书房。路径和 RunningHub 节点都换成了占位符 `<...>`：

1. 走 SKILL.md 的"一次性准备"：拆参考 → 定风格 → 人物采访 + 出图 → 场景图 + 上传 RunningHub。
2. 把占位符（`<系列目录>`、`<你的 RunningHub 画布 id>`、`<人物图节点 id>`、`<场景图节点 id>`、`<序幕 xumu skill 目录>`、`<video-use skill 目录>`）换成你自己的。
3. 然后每一期从"写稿"开始。

## 已知问题（v1.0 原版，作者在第 2 期试跑中发现）

1. SKILL.md 里写着 `$3.86` 这样的金额，带参数调用 skill 时 `$3` 会被替换掉，所以调用时不要带参数。
2. 用 `canvas_node_create` 建视频节点时，不要传 `realPersonMode`、`conversionSlots`、`omniReferenceTaskType`、`imageUrls`：它们是服务端填的只读字段，传了会报 `SERVER_OWNED_FIELD`。
3. 预设里的中景镜头句（`shot_templates.M`）有"稍远一点能看到……书架"半句，实测容易被拍成正面全景加固定机位；建议删掉这半句，句首写"不是正面，不是全景"。
4. 生成被限流时，用**同一个** runRequestId 重试（这样不会重复扣费），不是换新 id。
5. `scripts/stretch_bgm.py` 在同一个点多次 `--insert` 会报错，要分几遍跑。
6. 字数区间只作参考，以每段估时不超过 30 秒为准。

## 授权

MIT 许可证（见 [LICENSE](LICENSE)）：免费公开，可自由使用、修改和再分发，保留版权声明即可。示例提示词和流程来自作者的真实项目。
