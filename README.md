# Qwen3-TTS 中文配音 · Pinokio 一键安装包

> 一句话：不用配 Python、不用下模型，点一下“安装”，中文 AI 配音 + 声音克隆就在自己电脑上跑起来了。
>
> **验证状态（2026-11-25，M1 真机实测，详见 `test-record.md`）：三条验收里，① wav 正常产出 ✅、③ RTF 与稳定性 ✅；② 中文可懂已由语音识别回听客观验证 ✅，但“克隆音色与参考音是不是同一人”工具判不了，待人耳听——本包不谎称音色已验证通过。**

## 这是什么

Qwen3-TTS 是阿里开源的多语言语音合成（TTS）+ 声音克隆工具，中文效果好，3 秒参考音即可克隆。
但它原版安装很折腾：配 Python 环境、装依赖、再下几个 GB 的模型权重，普通创作者装不上。

这个包把上面全过程写成 Pinokio 一键安装脚本：点“安装”后自动预检、建环境、装依赖、下载权重；点“启动”在终端菜单里选“快速试音”或“声音克隆”，生成 wav。

**与第一个包（Fish Speech）的关键区别**：Qwen3-TTS 的代码与权重同为 Apache 2.0，许可干净；Fish Speech 的 S1-mini 权重是 CC-BY-NC-SA-4.0（仅限非商业），卖被堵住。详见“许可证”。

## 怎么安装（给用户）

1. 装好 [Pinokio](https://pinokio.computer)（Mac / Windows 都有）。
2. 在 Pinokio 里点 Discover → Download from URL，粘贴本仓库地址，点 Install。
3. 等安装跑完，点“启动（配音）”，在终端菜单里操作：
   - `1` 快速试音：用预置音色 Vivian，不需参考音，输入中文就出配音；
   - `2` 声音克隆：先把参考音放进 `app/refs/`（`reference.wav` + 与录音逐字一致的 `reference.txt`），再输入要合成的中文；
   - `3` 退出。
4. 生成的音频在 `app/outputs/` 里。
5. 不想用终端菜单，也可以直接在命令行跑（进包目录的 `app/`，用已装的虚拟环境）：
   - 快验：`python quicktest.py --text "你好，世界！" --voice Vivian`
   - 克隆：`python clone.py --text "要合成的中文" --ref-audio refs/reference.wav --ref-text refs/reference.txt`

## 系统要求

- **Mac（Apple 芯片）**：已实测（M1 Mac mini 16GB，见 `test-record.md`）。
- **Windows（NVIDIA 显卡）**：走官方 `qwen-tts`（CUDA），**该路线未经真机验证**，README 里所有 Windows 相关表述都只是按官方文档写的，未经实测。Colab 实测（2026-11-25，Tesla T4）补充了硬门槛：**必须 Ampere 及更新架构的显卡（RTX 30 系及更新）+ Python 3.12 + flash-attn**——T4（sm75）跑不了 FlashAttention 2，不装 flash-attn 时 RTF 4–8、达不到 ≤2 的线；Python 3.13 下 flash-attn 没有预编译 wheel，不要在 3.13 上尝试编译。
- **Python 必须是 3.12**：系统默认的 python3 是 3.14，MLX 生态对 3.14 支持不全，安装脚本会显式找 python3.12，找不到就停下并提示，不会悄悄用 3.14。先装 Python 3.12（[python.org](https://www.python.org/downloads/) 或 `brew install python@3.12`）。**3.13 也不能用**：Colab 实测（2026-11-25，Python 3.13 运行时）两种装法都装不上 flash-attn，3.13 是 flash-attn 的死胡同；安装脚本只认 python3.12，3.13/3.14 都会被预检拦下。
- **磁盘：至少 12GB 空闲**。两个模型各约 3.7GB（实测值，不是估算），加环境约 1.5GB，整套约 8.9GB。安装脚本先检查剩余空间，少于 12GB 就停下提示。
- **首次安装耗时**：装依赖实测 60 秒；下载两个模型各需约 6–10 分钟（Base 实测 6 分 17 秒，CustomVoice 实测 9 分 36 秒），请保持网络畅通，不要中途关掉 Pinokio。
- **Windows 冷/热机差异（实测）**：首次生成（冷机）RTF 约 7–8，同一会话第二次起约 3.3，这是预期行为，不是安装失败；不要承诺实时。

## 实测性能（M1 Mac mini 16GB，2026-11-25）

| 项 | 实测值 |
|---|---|
| 快验（CustomVoice，不带克隆） | 生成 6.45 秒 / 音频 1.92 秒，**RTF 0.30**，峰值内存 3.52GB |
| 声音克隆（Base，24 字） | 生成 9.03 秒 / 音频 4.32 秒，**RTF 0.48**，峰值内存 5.32GB |
| 中文可懂性 | 语音识别回听转写与输入逐字一致（`whisper-large-v3-turbo`） |
| 音色相似度 | **待人耳听**（工具判不了；产物 `test_000.wav` 与 `reference.wav` 在实测目录里） |

### 内存警告（必读）

单次克隆峰值内存 5.32GB，系统 swap 总量会被从 1GB 撑到约 7GB、已用近 5.6GB——已经进入 2026-11-23 那次 M1 事故（WindowServer 看门狗超时，峰值约 6GB）的同一量级。**16GB 的 M1 单跑可行，绝不能跟别的重活并行**；生成时不要再开大内存应用。本包默认每次生成完即卸载模型，**不做常驻服务**（常驻必须限并发、用完卸模型，本包不提供常驻入口）。

## 参考音要求（克隆成败关键）

- 5–15 秒干净中文录音，无背景音乐，**开头即为句子开头**；
- 准备与录音**逐字一致**的 transcript，存为 `reference.txt`，与 `reference.wav` 放一起；
- **transcript 必须从文件读，绝不能把示例句子写死**：验证单初版就是把示例句子写进 `ref_text`，但参考音实际念的是另一段，对不上会出垃圾音频。`clone.py` 会从你的 `reference.txt` 里读原文，并把读到的前 40 字打印出来给你核对。

## 文件说明

| 文件 | 作用 |
|---|---|
| `pinokio.js` | 启动器菜单（中文） |
| `install.js` | 一键安装：预检（Python 3.12 + 磁盘 ≥12GB）→ 建虚拟环境 → 装依赖 → 下载两个官方模型 → 冒烟检查；Mac/Windows 按平台分叉 |
| `start.js` | 启动终端交互菜单（快速试音 / 声音克隆） |
| `update.js` | 更新运行时依赖（不重新下载权重） |
| `reset.js` | 重置：删虚拟环境与生成的音频（模型在 Hugging Face 缓存里，需按 README 手动删） |
| `app/clone.py` | 声音克隆：transcript 从文件读，参考音 5–15 秒校验，打印 RTF |
| `app/quicktest.py` | 快验：CustomVoice 预置音色，不需参考音 |
| `app/voice.py` | 终端交互菜单（每次生成以独立进程跑，跑完即卸载模型） |
| `app/refs/` | 放你的参考音（`reference.wav` + `reference.txt`），本包不自带参考音 |
| `app/outputs/` | 生成的 wav 保存在这里 |
| `test-record.md` | M1 实测记录全文（执行人、时间、机器、每项数字、踩坑原文） |
| `build-note.md` | 本包的编写记录：写了什么、每条实测事实的来源、哪些还没验证 |
| `icon.png` | 图标 |
| `LICENSE` | Apache 2.0 |

## 许可证与合规（必读）

- **本包脚本**（Pinokio 脚本 + 三个 Python 助手）：Apache 2.0，见 `LICENSE`。
- **上游代码**（Qwen3-TTS，`QwenLM/Qwen3-TTS`）：Apache 2.0。
- **模型权重**：上游 `Qwen/Qwen3-TTS-12Hz-0.6B-Base` 与 mlx-community 8-bit 转换版（`mlx-community/Qwen3-TTS-12Hz-0.6B-Base-8bit`，本包克隆用）均为 Apache 2.0。**已核查：2026-11-25 直接读 Hugging Face API，mlx-community 8-bit 版 `cardData.license = apache-2.0`，原版同为 `apache-2.0`。** 卖之前如权重版本有变，请再核一次模型卡的 license 字段，不要只信二手登记。
- **不要用官方 `qwen-tts` 包跑 Mac**：它以 CUDA 为主，Apple 芯片 MPS 上基本跑不动（MPS + bf16 崩、CPU 7 分钟零输出、MPS + fp32 的 RTF ≈ 9）。本包 Mac 路线走 `mlx-audio` + mlx-community 权重，是 M1 实测跑通的路线。
- **声音克隆**：只能克隆自己的声音或已获得本人同意的声音；不得冒充他人、不得用于诈骗与骚扰；未成年人声音须监护人同意。

## 常见问题

- **安装时报“未找到 python3.12”**：先装 Python 3.12（见“系统要求”），再点安装。不要用系统默认的 3.14。
- **安装时报“磁盘剩余空间不足”**：清出至少 12GB 空闲再安装。已下载一半的模型在 Hugging Face 缓存里（`~/.cache/huggingface`），清理磁盘时别误删它，否则要重新下载。
- **安装中途失败**：先看终端里的报错原文。直接再点“安装”可能因环境已存在而报错——先点“重置”，再点“安装”。
- **权重下载很慢**：两个模型各约 3.7GB，从 Hugging Face 下载；国内网络可能较慢，耐心等它跑完，不要中途关掉 Pinokio。
- **启动后终端没反应**：等它打印出菜单再输入数字；首次生成要加载模型，会慢几秒。
- **克隆出来的声音不对 / 没有声音**：先确认 `reference.txt` 与录音逐字一致（`clone.py` 会打印它读到的 transcript 前 40 字，核对一下）；再确认参考音是 5–15 秒干净中文、无背景音乐、开头即句首。
- **生成时电脑变卡**：正常现象，见“内存警告”——生成时不要再开大内存应用；生成完模型即卸载，内存会回来。
- **重置后模型还在吗**：在。重置只删虚拟环境和生成的音频，模型在 Hugging Face 缓存里。想连模型一起清掉，手动删 `~/.cache/huggingface/hub/` 下的 `models--mlx-community--Qwen3-TTS-12Hz-0.6B-Base-8bit` 与 `models--mlx-community--Qwen3-TTS-12Hz-0.6B-CustomVoice-8bit` 两个目录。
- **Windows 能用吗**：安装脚本里有 Windows 分支（官方 `qwen-tts` + CUDA），但**未经真机验证**，装完请先跑一次快验，确认能出声再用。

## 上游链接

- Qwen3-TTS：https://github.com/QwenLM/Qwen3-TTS
- Base 权重（上游）：https://huggingface.co/Qwen/Qwen3-TTS-12Hz-0.6B-Base
- Base-8bit（MLX，本包克隆用）：https://huggingface.co/mlx-community/Qwen3-TTS-12Hz-0.6B-Base-8bit
- CustomVoice-8bit（MLX，本包快验用）：https://huggingface.co/mlx-community/Qwen3-TTS-12Hz-0.6B-CustomVoice-8bit
- mlx-audio：https://github.com/Blaizzy/mlx-audio
- Pinokio：https://github.com/pinokiocomputer/pinokio（MIT）
