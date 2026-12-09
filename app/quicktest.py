#!/usr/bin/env python3
"""Qwen3-TTS 快验（CustomVoice 预置音色，只验出声，不带克隆）

用法：
    python quicktest.py --text "你好，世界！" --voice Vivian \
        --out-dir outputs --prefix quicktest

这是 2026-11-25 M1 实测跑通的命令（RTF 0.30，1.92 秒音频）：
    mlx_audio.tts.generate --model mlx-community/Qwen3-TTS-12Hz-0.6B-CustomVoice-8bit \
        --text '你好，世界！' --voice Vivian --lang_code Chinese \
        --output_path . --file_prefix quicktest --verbose

坑：CLI 的 --save 必须配 --stream，否则直接报错退出
（mlx_audio.tts.generate: error: --save requires --stream）。
本脚本不传 --save，只给 --output_path + --file_prefix 即可落盘。
每次生成都是独立进程，跑完即退出、模型随之卸载，不做常驻服务。
"""
import argparse
import json
import pathlib
import subprocess
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
MODEL = "mlx-community/Qwen3-TTS-12Hz-0.6B-CustomVoice-8bit"
# 预置音色共 9 个（见验证单 §2）；实测只验证过 Vivian，其余名字以 mlx-audio 为准，不要猜。


def fail(msg):
    print(f"❌ {msg}", file=sys.stderr)
    sys.exit(1)


def main():
    ap = argparse.ArgumentParser(description="Qwen3-TTS 快验（CustomVoice 预置音色）")
    ap.add_argument("--text", default="你好，世界！", help="要合成的中文文本")
    ap.add_argument("--voice", default="Vivian",
                    help="预置音色（默认 Vivian，已实测；共 9 个，换其他音色前先确认名字）")
    ap.add_argument("--out-dir", default=str(HERE / "outputs"))
    ap.add_argument("--prefix", default="quicktest")
    args = ap.parse_args()

    out_dir = pathlib.Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    cmd = [
        sys.executable, "-m", "mlx_audio.tts.generate",
        "--model", MODEL,
        "--text", args.text,
        "--voice", args.voice,
        "--lang_code", "Chinese",
        "--output_path", str(out_dir),
        "--file_prefix", args.prefix,
        "--verbose",
    ]
    print(f"[info] 模型 = {MODEL}")
    print(f"[info] 音色 = {args.voice}，合成文本 = {args.text}", flush=True)

    t0 = time.time()
    r = subprocess.run(cmd)
    wall = time.time() - t0
    if r.returncode != 0:
        fail(
            f"快验失败（退出码 {r.returncode}）。请看上面的报错原文。\n"
            "常见原因：模型还没下载完（先跑完安装）、网络问题、内存不足。\n"
            "下一步：确认安装已完成，或看 README「常见问题」。"
        )

    wavs = sorted(out_dir.glob(f"{args.prefix}_*.wav"))
    if not wavs:
        fail("命令结束了，但输出目录里没有找到 wav 文件。请看上面的报错原文，再按 README 排障。")
    out = wavs[-1]
    import soundfile as sf

    audio_dur = sf.info(str(out)).duration
    rtf = wall / audio_dur if audio_dur else float("inf")
    print(f"[result] 输出 = {out}（{audio_dur:.2f} 秒）")
    print(f"[result] 生成耗时 {wall:.2f} 秒，RTF {rtf:.2f}")
    print("[result] 模型已随进程退出而卸载（本包默认用完即卸载，不做常驻服务）。")
    print(json.dumps(
        {"output": str(out), "audio_sec": round(audio_dur, 2),
         "wall_sec": round(wall, 2), "rtf": round(rtf, 2)},
        ensure_ascii=False,
    ))


if __name__ == "__main__":
    main()
