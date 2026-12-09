// Qwen3-TTS 中文配音 · 一键安装
// 步骤：预检（Python 3.12 + 磁盘 ≥12GB）→ 建虚拟环境 → 装依赖 → 下载两个模型 → 冒烟检查
// Mac（Apple 芯片）走 MLX：pip 装 mlx-audio，下 mlx-community 的 Base-8bit（克隆）与
// CustomVoice-8bit（快验）两个模型，各约 3.7GB，整套约 8.9GB。
// Windows 走官方 qwen-tts（CUDA）：该路线未经真机验证，见 README。
// 全程只在用户本机操作；权重现下现用，不随本包分发；不做云端托管。
// 任何一步失败都会停下并显示中文报错，不要忽略报错直接重试——先看报错，再按 README 排障。
module.exports = {
  requires: {
    bundle: "ai"
  },
  run: [
    {
      // 预检 1：必须用 Python 3.12。系统默认 python3 是 3.14，MLX 生态对 3.14 支持不全，
      // 实测（2026-11-25，M1）明确不用 3.14。找不到 3.12 就停下，给中文指引。
      // 预检 2：磁盘剩余空间少于 12GB 就停下（两个模型各 3.7GB + 环境约 1.5GB）。
      method: "shell.run",
      params: {
        message: "{{platform === 'win32' ? 'py -3.12 --version 2>$null; if ($LASTEXITCODE -ne 0) { Write-Host \"❌ 未找到 Python 3.12。请先安装 Python 3.12（https://www.python.org/downloads/ ，安装时勾选 Add to PATH）。注意不要用 Python 3.14，MLX 生态对 3.14 支持不全。\"; exit 1 }; $free = [math]::Floor((Get-PSDrive $env:SystemDrive.Substring(0,1)).Free / 1GB); if ($free -lt 12) { Write-Host \"❌ 磁盘剩余空间不足：当前可用 ${free}GB，安装需要至少 12GB 空闲（两个模型各 3.7GB + 环境约 1.5GB）。请清理磁盘后再安装。\"; exit 1 }; Write-Host \"✅ 预检通过：已找到 Python 3.12，磁盘可用 ${free}GB\"' : 'command -v python3.12 >/dev/null 2>&1 || { echo \"❌ 未找到 python3.12。请先安装 Python 3.12（https://www.python.org/downloads/ 或 brew install python@3.12）。注意：不要用系统默认的 python3（3.14），MLX 生态对 3.14 支持不全。\"; exit 1; }; avail=$(df -g . | awk \\'NR==2 {print $4}\\'); if [ \"$avail\" -lt 12 ]; then echo \"❌ 磁盘剩余空间不足：当前可用 ${avail}GB，安装需要至少 12GB 空闲（两个模型各 3.7GB + 环境约 1.5GB）。请清理磁盘后再安装。\"; exit 1; fi; echo \"✅ 预检通过：已找到 python3.12，磁盘可用 ${avail}GB\"'}}"
      }
    },
    {
      // 显式用 python3.12 建虚拟环境（不要让 Pinokio 用默认 python 自动建，否则会用到 3.14）
      method: "shell.run",
      params: {
        path: "app",
        message: "{{platform === 'win32' ? 'py -3.12 -m venv env' : 'python3.12 -m venv env'}}"
      }
    },
    {
      // 装运行时依赖。Mac 实测 60 秒装完（mlx-audio 0.6.8、mlx 0.32.5）。
      // 不要用官方 qwen-tts 包：它在 Apple 芯片 MPS 上跑不动（RTF ≈ 9），见 README。
      method: "shell.run",
      params: {
        venv: "env",
        path: "app",
        message: "{{platform === 'win32' ? 'pip install -U qwen-tts soundfile' : 'pip install -U mlx-audio soundfile'}}"
      }
    },
    {
      // 下载克隆模型 Base-8bit（约 3.7GB，M1 实测 6 分 17 秒）。下到 Hugging Face 默认缓存，
      // 首次生成时直接命中，不用重复下载；进度条由 huggingface-cli 显示。
      // Windows 跳过：qwen-tts 首次启动时会自动下载官方模型。
      method: "shell.run",
      params: {
        venv: "env",
        path: "app",
        message: "{{platform === 'win32' ? 'echo Windows 路线：模型首次启动时由 qwen-tts 自动下载，本步跳过。' : 'echo 正在下载克隆模型 Base-8bit（约 3.7GB，M1 实测约 6 分钟，请耐心等，不要关掉 Pinokio）… && huggingface-cli download mlx-community/Qwen3-TTS-12Hz-0.6B-Base-8bit'}}"
      }
    },
    {
      // 下载快验模型 CustomVoice-8bit（约 3.7GB，M1 实测 9 分 36 秒），9 个预置音色，不需参考音。
      method: "shell.run",
      params: {
        venv: "env",
        path: "app",
        message: "{{platform === 'win32' ? 'echo Windows 路线：模型首次启动时由 qwen-tts 自动下载，本步跳过。' : 'echo 正在下载快验模型 CustomVoice-8bit（约 3.7GB，M1 实测约 10 分钟，请耐心等，不要关掉 Pinokio）… && huggingface-cli download mlx-community/Qwen3-TTS-12Hz-0.6B-CustomVoice-8bit'}}"
      }
    },
    {
      // 冒烟检查：Mac 验证 mlx-audio 能导入；Windows 确认 qwen-tts 已装上。
      method: "shell.run",
      params: {
        venv: "env",
        path: "app",
        message: "{{platform === 'win32' ? 'pip show qwen-tts' : 'python -c \"import mlx_audio.tts.generate\"'}}"
      }
    },
    {
      method: "shell.run",
      params: {
        message: "echo ✅ 安装完成。下一步点「启动（配音）」，按终端提示操作。想克隆自己的声音：把参考音放进 app/refs/（reference.wav + 与录音逐字一致的 reference.txt），再选「声音克隆」。"
      }
    }
  ]
}
