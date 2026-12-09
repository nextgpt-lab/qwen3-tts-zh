// 启动 Qwen3-TTS 交互配音（终端菜单，不是网页版）
// 本包没有网页界面：点「启动」后在终端里按提示操作——
// 1 快速试音（预置音色 Vivian，不需参考音），2 声音克隆（用 app/refs/ 里的参考音）。
// 每次生成都是独立进程，跑完即退出、模型随之卸载，不做常驻服务。
// 内存提醒（2026-11-25 M1 实测）：单次克隆峰值 5.32GB，swap 会被撑到约 7GB，
// 生成时不要再开大内存应用。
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
        message: "python voice.py"
      }
    }
  ]
}
