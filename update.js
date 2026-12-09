// 更新运行时依赖（不重新下载权重）
// Mac 更新 mlx-audio；Windows 更新 qwen-tts。模型保留在 Hugging Face 缓存里，不动。
module.exports = {
  requires: {
    bundle: "ai"
  },
  run: [
    {
      method: "shell.run",
      params: {
        venv: "env",
        path: "app",
        message: "{{platform === 'win32' ? 'pip install -U qwen-tts soundfile' : 'pip install -U mlx-audio soundfile'}}"
      }
    },
    {
      method: "shell.run",
      params: {
        message: "echo ✅ 更新完成。模型没有重新下载（仍在 Hugging Face 缓存里）；想换模型版本，删掉缓存后重新安装。"
      }
    }
  ]
}
