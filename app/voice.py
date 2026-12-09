#!/usr/bin/env python3
"""Qwen3-TTS 中文配音 · 交互菜单（在 Pinokio 终端里运行）

每次生成都以独立子进程跑 clone.py / quicktest.py，跑完即退出、模型随之卸载，
本包默认用完即卸载，不做常驻服务。

内存提醒（2026-11-25 M1 实测）：单次克隆峰值 5.32GB，系统 swap 会被撑到约 7GB。
16GB 的 M1 单跑可行，绝不能跟别的重活并行；生成时不要再开大内存应用。
"""
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
REF_AUDIO = HERE / "refs" / "reference.wav"
REF_TXT = HERE / "refs" / "reference.txt"


def run(cmd):
    r = subprocess.run(cmd)
    if r.returncode != 0:
        print(f"\n❌ 这一步退出了（退出码 {r.returncode}），请看上面的报错原文，再按 README 排障。")
    return r.returncode


def ask(prompt, default=""):
    try:
        s = input(prompt).strip()
    except (EOFError, KeyboardInterrupt):
        print()
        return None
    return s or default


def quick_test():
    print("\n—— 快速试音（CustomVoice 预置音色，不需参考音）——")
    text = ask("要合成的中文（直接回车用默认）：", "你好，世界！")
    if text is None:
        return
    voice = ask("音色（直接回车用 Vivian，已实测）：", "Vivian")
    if voice is None:
        return
    print("正在生成…（首次要加载模型，约几秒）")
    run([sys.executable, str(HERE / "quicktest.py"),
         "--text", text, "--voice", voice])


def clone():
    print("\n—— 声音克隆（用你自己的参考音）——")
    if not REF_AUDIO.exists() or not REF_TXT.exists():
        print(
            "❌ 还没放参考音。\n"
            "下一步：\n"
            "  1. 录一段 5–15 秒的干净中文（无背景音乐、开头即句首），存为 refs/reference.wav；\n"
            "  2. 把与录音逐字一致的 transcript 存为 refs/reference.txt；\n"
            "  3. 回到这里再选「声音克隆」。\n"
            "注意：transcript 必须与录音逐字一致，对不上会出垃圾音频。"
        )
        return
    text = ask("要合成的中文：", "")
    if text is None:
        return
    if not text:
        print("❌ 没输入要合成的文本，回到菜单。")
        return
    print("正在生成…（首次要加载模型，约几秒；生成时不要再开大内存应用）")
    run([sys.executable, str(HERE / "clone.py"), "--text", text])


def main():
    print("=" * 56)
    print("Qwen3-TTS 中文配音（本地运行，音频不出本机）")
    print("输出保存在 app/outputs/，每次生成完模型即卸载。")
    print("=" * 56)
    while True:
        print("\n选一项（输入数字回车）：")
        print("  1. 快速试音（预置音色 Vivian，不需参考音）")
        print("  2. 声音克隆（用 refs/reference.wav + reference.txt）")
        print("  3. 退出")
        try:
            choice = input("输入 1 / 2 / 3：").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n退出。")
            return
        if choice == "1":
            quick_test()
        elif choice == "2":
            clone()
        elif choice == "3":
            print("退出。")
            return
        else:
            print("❌ 请输入 1、2 或 3。")


if __name__ == "__main__":
    main()
