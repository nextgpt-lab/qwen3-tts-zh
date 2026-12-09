// 重置：删掉已安装的虚拟环境与生成的音频，回到安装前状态
// 注意：只删 app/env（虚拟环境）与 app/outputs（生成的音频）。
// app/ 里的脚本不删；下载的模型在 Hugging Face 缓存里（~/.cache/huggingface），
// 想连模型一起清掉，按 README 里的命令手动删。
// 安装中途失败后，直接点“安装”可能因环境已存在而报错；先点“重置”再重新安装。
module.exports = {
  run: [
    {
      method: "shell.run",
      params: {
        message: "rm -rf app/env app/outputs"
      }
    },
    {
      method: "shell.run",
      params: {
        message: "echo ✅ 重置完成：虚拟环境与生成的音频已删。模型仍在 Hugging Face 缓存里（~/.cache/huggingface），想删按 README 操作；之后点「安装」可重新安装。"
      }
    }
  ]
}
