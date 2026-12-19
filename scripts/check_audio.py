# -*- coding: utf-8 -*-
"""check_audio.py -- 逐秒量一个音/视频文件的响度, 用来验收成片 (配乐是否在某秒真的停了、片尾是否静音、有没有削波).

用法:
  python check_audio.py <final.mp4|score.wav|bgm.mp3> [--step 1] [--from 120] [--to 139] [--thresh -50]

注意: 量 mp4 的某一段时不要把 -ss 写在 -i 前面 (那样量错窗口); 这个脚本内部先解出整条音频再切, 不会踩坑.
"""
import argparse, os, subprocess, sys, tempfile, wave
import numpy as np


def decode(path):
    tmp = tempfile.NamedTemporaryFile(suffix=".wav", delete=False).name
    subprocess.run(["ffmpeg", "-y", "-i", path, "-vn", "-ac", "1", "-ar", "48000", "-c:a", "pcm_s16le", tmp],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    w = wave.open(tmp, "rb"); sr = w.getframerate(); n = w.getnframes()
    x = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32) / 32768.0
    w.close(); os.unlink(tmp)
    return x, sr


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("--step", type=float, default=1.0)
    ap.add_argument("--from", dest="t0", type=float, default=0.0)
    ap.add_argument("--to", dest="t1", type=float, default=1e9)
    ap.add_argument("--thresh", type=float, default=-50.0, help="低于多少 dB 算静音")
    a = ap.parse_args()

    x, sr = decode(a.path)
    dur = len(x) / sr
    print(f"时长 {dur:.2f}s | 峰值 {20*np.log10(np.max(np.abs(x))+1e-9):.1f} dBFS | 整体 {20*np.log10(np.sqrt(np.mean(x**2))+1e-9):.1f} dBFS")
    t = a.t0
    silent_runs = []
    while t < min(dur, a.t1):
        seg = x[int(t * sr): int(min(t + a.step, dur) * sr)]
        db = 20 * np.log10(np.sqrt(np.mean(seg ** 2)) + 1e-9) if len(seg) else -120
        bar = "#" * max(0, int((db + 60) / 2.5))
        print(f"  {t:6.1f}s  {db:7.1f} dB  {bar}")
        if db < a.thresh:
            if silent_runs and abs(silent_runs[-1][1] - t) < 0.05:
                silent_runs[-1][1] = t + a.step
            else:
                silent_runs.append([t, t + a.step])
        t += a.step
    if silent_runs:
        print("静音段: " + ", ".join(f"{s0:.1f}-{s1:.1f}s" for s0, s1 in silent_runs))
    else:
        print(f"没有低于 {a.thresh} dB 的整段静音")


if __name__ == "__main__":
    main()
