#!/usr/bin/env python3
"""Qwen3-TTS 声音克隆（Mac / MLX / 8-bit Base）

用法：
    python clone.py --text "要合成的中文" \
        --ref-audio refs/reference.wav --ref-text refs/reference.txt \
        --out-dir outputs --prefix clone

关键规则（来自 2026-11-25 M1 实测，写错必出垃圾音频）：
1. ref_text 必须从参考音的 transcript 文件逐字读，绝不能把示例句子写死在代码里。
   验证单初版就是把示例句子写进 ref_text，但参考音实际念的是另一段，导致不对齐。
2. 参考音要求：5–15 秒干净中文、无背景音乐、开头即句首；transcript 须与录音逐字一致。
3. 每次生成都是独立进程，跑完即退出、模型随之卸载，不做常驻服务。
"""
import argparse
import json
import pathlib
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
MODEL = "mlx-community/Qwen3-TTS-12Hz-0.6B-Base-8bit"


def fail(msg):
    print(f"❌ {msg}", file=sys.stderr)
    sys.exit(1)


def read_transcript(path):
    """从 transcript 文件提取正文：跳过说明行与来源行，取第一行较长的正文。"""
    if not path.exists():
        fail(
            f"找不到 transcript 文件：{path}\n"
            "下一步：准备一个与参考音逐字一致的 transcript 文本文件，\n"
            "把它与参考音放在一起（例如 refs/reference.txt），再重新运行。"
        )
    raw = path.read_text(encoding="utf-8").strip().splitlines()
    for line in raw:
        s = line.strip()
        if not s:
            continue
        if s.startswith(("参考音", "来源", "说明", "注意", "transcript")):
            continue
        if len(s) > 20:
            return s
    fail(
        f"无法从 {path} 提取 transcript：文件里没有找到正文行。\n"
        "下一步：检查文件内容，确保它包含与录音逐字一致的中文正文（不要只写说明文字）。"
    )


def check_ref_audio(path):
    """参考音检查：存在、时长 5–15 秒。"""
    if not path.exists():
        fail(
            f"找不到参考音：{path}\n"
            "下一步：把一段 5–15 秒的干净中文录音（无背景音乐、开头即句首）\n"
            "存为 refs/reference.wav，再重新运行。"
        )
    try:
        import soundfile as sf

        info = sf.info(str(path))
        dur = info.duration
    except Exception as e:  # noqa: BLE001 - 给用户看的报错，原文要保留
        fail(f"读不到参考音 {path}：{e}\n下一步：确认它是 wav 格式、没有损坏，再重新运行。")
    if dur < 5 or dur > 15:
        fail(
            f"参考音时长 {dur:.1f} 秒，不在 5–15 秒要求内。\n"
            "下一步：把录音剪到 5–15 秒（开头即句首），再重新运行。"
        )
    return dur


def main():
    ap = argparse.ArgumentParser(description="Qwen3-TTS 声音克隆（MLX）")
    ap.add_argument("--text", required=True, help="要合成的中文文本")
    ap.add_argument("--ref-audio", default=str(HERE / "refs" / "reference.wav"))
    ap.add_argument("--ref-text", default=str(HERE / "refs" / "reference.txt"))
    ap.add_argument("--out-dir", default=str(HERE / "outputs"))
    ap.add_argument("--prefix", default="clone")
    args = ap.parse_args()

    ref_audio = pathlib.Path(args.ref_audio)
    ref_txt = pathlib.Path(args.ref_text)
    out_dir = pathlib.Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    dur = check_ref_audio(ref_audio)
    para = read_transcript(ref_txt)

    print(f"[info] 参考音 = {ref_audio}（{dur:.1f} 秒）")
    print(f"[info] ref_text = {para[:40]}…（{len(para)} 字）")
    print(f"[info] 合成文本 = {args.text}")
    print(f"[info] 模型 = {MODEL}", flush=True)

    from mlx_audio.tts.generate import generate_audio

    t0 = time.time()
    ok = generate_audio(
        text=args.text,
        model=MODEL,
        ref_audio=str(ref_audio),
        ref_text=para,
        lang_code="zh",
        output_path=str(out_dir),
        file_prefix=args.prefix,
        verbose=True,
    )
    wall = time.time() - t0

    wavs = sorted(out_dir.glob(f"{args.prefix}_*.wav"))
    if not wavs:
        fail("生成结束了，但输出目录里没有找到 wav 文件。请看上面的报错原文，再按 README 排障。")
    out = wavs[-1]
    import soundfile as sf

    audio_dur = sf.info(str(out)).duration
    rtf = wall / audio_dur if audio_dur else float("inf")
    print(f"[result] 输出 = {out}（{audio_dur:.2f} 秒）")
    print(f"[result] 生成耗时 {wall:.2f} 秒，RTF {rtf:.2f}")
    print("[result] 模型已随进程退出而卸载（本包默认用完即卸载，不做常驻服务）。")
    print(json.dumps(
        {"ok": ok, "output": str(out), "audio_sec": round(audio_dur, 2),
         "wall_sec": round(wall, 2), "rtf": round(rtf, 2)},
        ensure_ascii=False,
    ))


if __name__ == "__main__":
    main()
