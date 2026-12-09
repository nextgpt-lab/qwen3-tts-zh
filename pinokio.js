// Qwen3-TTS 中文配音 · Pinokio 一键安装包
// 上游代码：https://github.com/QwenLM/Qwen3-TTS（Apache 2.0）
// 权重：mlx-community/Qwen3-TTS-12Hz-0.6B-Base-8bit（克隆用）与
//       mlx-community/Qwen3-TTS-12Hz-0.6B-CustomVoice-8bit（快验用），均为 Apache 2.0
// 本包只做本地一键安装：权重在安装时由用户本机从 Hugging Face 现下，不随本包分发；不做云端托管。
// Mac（Apple 芯片）走 MLX 路线；Windows 走官方 qwen-tts（CUDA），该路线未经真机验证。
// M1 实测：克隆 RTF 0.48、快验 RTF 0.30；音色相似度待人耳听，见 README。
module.exports = {
  version: "3.7",
  title: "Qwen3-TTS 中文配音",
  description: "中文 AI 配音 + 声音克隆（Qwen3-TTS），一键装到本机。Mac 走 MLX 实测 RTF 0.48；音色相似度待人耳听。代码与权重均为 Apache 2.0。",
  icon: "icon.png",
  menu: async (kernel, info) => {
    let installed = info.exists("app/env")
    let running = {
      install: info.running("install.js"),
      start: info.running("start.js"),
      update: info.running("update.js"),
      reset: info.running("reset.js")
    }
    if (running.install) {
      return [{
        default: true,
        icon: "fa-solid fa-plug",
        text: "正在安装…",
        href: "install.js"
      }]
    } else if (installed) {
      if (running.start) {
        return [{
          default: true,
          icon: "fa-solid fa-terminal",
          text: "正在配音（终端）",
          href: "start.js"
        }]
      } else if (running.update) {
        return [{
          default: true,
          icon: "fa-solid fa-terminal",
          text: "正在更新…",
          href: "update.js"
        }]
      } else if (running.reset) {
        return [{
          default: true,
          icon: "fa-solid fa-terminal",
          text: "正在重置…",
          href: "reset.js"
        }]
      } else {
        return [{
          default: true,
          icon: "fa-solid fa-power-off",
          text: "启动（配音）",
          href: "start.js"
        }, {
          icon: "fa-solid fa-plug",
          text: "更新",
          href: "update.js"
        }, {
          icon: "fa-solid fa-plug",
          text: "重新安装",
          href: "install.js"
        }, {
          icon: "fa-regular fa-circle-xmark",
          text: "重置（删掉已装的环境与生成文件）",
          href: "reset.js",
          confirm: "确定要重置吗？会删除虚拟环境和已生成的音频；下载的模型保留在 Hugging Face 缓存里（可按 README 手动删除），之后要重新安装。"
        }]
      }
    } else {
      return [{
        default: true,
        icon: "fa-solid fa-plug",
        text: "安装",
        href: "install.js"
      }]
    }
  }
}
