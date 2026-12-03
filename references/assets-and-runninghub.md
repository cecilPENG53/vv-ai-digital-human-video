# 资产与 RunningHub 操作手册

> 主线只用第二、三、四节（重传节点、Seedance 参数、空镜）；人物和场景已在默认预设里（[presets.md](presets.md)）。第〇、一节是**支线**：换新人物 / 新场景时才走。

## 〇、顺序与谁拍板（支线）

1. **人物采访**（本人拍板）：形态、性别年龄、气质、记忆点、穿搭、场景、画幅、音色。
2. Claude 按采访写人物三栏设定图提示词（`character-asset-prompt-builder` 三栏模板：左背面全身、中正面全身、右头肩特写；**全身栏带头**；中性深灰影棚、柔光、16:9；英文、无品牌无文字）。
3. 出图 2 张 → **Claude 直接挑 1 张**，说明理由，本人不满意再换。
4. 场景图同样出 2 张挑 1 张。
5. 上传 RunningHub → 进入写稿/提示词阶段。

规则：
- 记忆点建议 2–3 个，其中一个用**不对称的面部小特征**（如左眼下的痣）：它同时是镜像检测器，痣换边 = 画面被翻转或换脸。
- 人物是 AI 生成的虚构人物，不参照任何真实公众人物长相。
- 资产图存项目 `assets/images/`，提示词原文存 `assets/prompts/`。

## 一、出图：造物社 API（支线；序幕里已接好）

脚本：`<序幕 xumu skill 目录>\scripts\image_cloud.py`（从 `<序幕 xumu skill 目录>` 目录运行，加 `-X utf8`）。密钥在环境变量 `VVAI_API_KEY`，不读不打印；`python -X utf8 scripts/key_setup.py --status` 只看在不在。

```text
# 免费报价
python -X utf8 scripts/image_cloud.py estimate --prompt "$(cat <提示词文件>)" --aspect 16:9 --count 2 --model <模型>
# 生成（几毛钱的出图直接跑，事后报花费）
python -X utf8 scripts/image_cloud.py generate --prompt-file <提示词文件> --aspect 16:9 --count 2 --model <模型> --edit <项目>/assets --name <资产名> --confirmed --max-cost <上限>
```

输出在 `<项目>/assets/images/<资产名>_A.png …`。余额与渠道：`python -X utf8 scripts/audio_cloud.py doctor`（免费）。

### 模型选择（2026-12-02 实测，同一份三栏设定图提示词）

| 模型 ID | 价格（2张） | 结论 |
|---|---|---|
| `doubao-seedream-5-5` | ≈ ¥0.28 | **首选**（人物和场景都用它）。长结构化提示词执行最好；发色、痣位置最准；2848×1600 |
| `gt-image-2.6-flare`（默认） | ≈ ¥0.04 | 便宜，4K；发色偏深，痣有一半概率放反 |
| `mj_imagine` | ≈ ¥1.04（出 8 张） | **不适合设定图**：不理解三栏版式、丢服装和痣、1456×816。只适合短提示词探索脸 |

其他可用：`doubao-seedream-5-0`、`doubao-seedream-5-0-pro`、`doubao-seedream-4-5`。完整列表：造物社 `GET /v1/skills/models`。

### 音色样本（可选）

`audio_cloud.py` 的 speech-2.8 用平台音色生成 8–15 秒样本，约 ¥0.11/次。**不要用声纹库里的 `vv`**（本人的克隆音色）。
用不用音色参考由本人定。「AI的自述」没用：6 段只靠【声线】文字描述，听感也像同一个人（中位基频 113–120 Hz）。

## 二、上传到 RunningHub（靠 Chrome 文件上传）

RunningHub MCP 没有直传接口，`canvas_media_upload` 只给一个网页链接：

1. `canvas_media_upload`（canvasId、name、type、position）→ 返回 rhTV 网页链接，**约 15 分钟有效**，过期重新要。
2. 用 Claude in Chrome 打开链接 → `read_page` / `find` 找到 `type="file"` 的输入框 → `file_upload` 传本地文件 → 点「上传文件」。
   - 单次 ≤10 MB；Seedream 出的大 PNG 先转高质量 JPG（`ffmpeg -i in.png -q:v 2 out.jpg`）。
3. `canvas_media_status` 查到完成，图就作为节点出现在画布上。

## 三、Seedance 2.5 Global 参数

模型：`multimodal-video-seedance-2.5-global-token`（全模态参考）

| 参数 | 打样 | 说明 |
|---|---|---|
| `resolution` | `480p` | 定稿由本人用高画质重新抽卡，不用升清 |
| `duration` | `30` | 最后一段按实际时长；空镜 6–8 秒 |
| `ratio` | `16:9` | |
| `generateAudio` | `true` | 台词由模型生成；空镜可关 |
| `imageUrls` | 人物设定图 + 场景图 | 最多 30 张；空镜不连人物图 |
| `audioUrls` | 音色样本（可选） | 单段 2–30 秒，总长 ≤30 秒；只作音色参考 |
| `draft` | 可选 | 样片模式，自动 480p |
| `realPersonMode` | 平台默认 true | 写实 AI 人脸设定图实测能通过 |

价格（2026-12 实测）：30 秒 480p ≈ **$3.86**/段（≈ $0.13/秒）；8 秒空镜 ≈ $1。

流程：画布上建视频节点 → 连上图片（/音频）节点 → `canvas_node_estimate` 报价 → `canvas_node_run` → `canvas_operation_get` 查状态 → `canvas_node_outputs` / `canvas_media_download` 取结果，存 `outputs/SEG-00N/SEG-00N_480p_<版本>.mp4`。
- 参数、参考图节点都照预设；节点先用 `canvas_node_get` 确认还在（[presets.md](presets.md)）。
- 第 1 段直接跑；过了自检，其余段和空镜并行跑。预算在停顿点 A 报过，超出上限才再问。
- **限流 / 超时**：查状态、建节点、跑节点遇到限流或超时，**等几秒再重试同一个调用**，不要当成失败去新建节点重跑（会重复扣费）。重试前先 `canvas_operation_get` 确认任务是不是其实已经提交。
- 每次运行在项目 docs 的运行记录里记：节点 id、taskId、参数、报价、输出文件。

## 四、空镜（剪辑阶段用）

剪辑需要的无人空镜（窗外、键盘、手机、清晨书房等）也用 Seedance 生成：480p、6–8 秒、无声；**不连人物图**，同一间书房的空镜（如清晨书房）连场景图，书房外的空镜不连参考图；提示词写"画面里没有人、屏幕内容看不清"。存 `outputs/broll/BROLL-0N_<内容>.mp4`。
生成的空镜可能**没有音轨**，进剪辑模板前要补静音轨（见 [editing.md](editing.md)）。
