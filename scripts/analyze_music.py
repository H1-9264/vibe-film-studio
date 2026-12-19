# -*- coding: utf-8 -*-
"""analyze_music.py -- 把一首配乐「吃透」: 音频结构 / 能量弧线 / 重音踩点 / 明暗 / BPM.

用法:
  python analyze_music.py <音乐.mp3|wav> [--seg 5] [--top 20]

输出（直接抄进 plan.md 的表）:
  1) 基础信息: 时长 / 采样率 / 峰值 / 平均响度
  2) 每 N 秒能量表 (RMS dB)  → 划「七段结构」用
  3) 重音/能量突增点 (踩点锚点) → 画面切换/强调落点
  4) 频谱质心表 (明暗/情绪亮度)
  5) BPM 自相关 (判断是「节拍型」还是「呼吸型」)
  6) 自动建议的能量分段边界

依赖: numpy (+ ffmpeg 在 PATH, 用来把 mp3 转临时 wav)
"""
import argparse, subprocess, sys, tempfile, wave, os
import numpy as np


def load_audio(path):
    if path.lower().endswith(".wav"):
        w = wave.open(path, "rb"); sr = w.getframerate(); n = w.getnframes(); ch = w.getnchannels()
        x = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32) / 32768.0
        w.close()
        if ch > 1:
            x = x.reshape(-1, ch).mean(1)
        return x, sr
    tmp = tempfile.NamedTemporaryFile(suffix=".wav", delete=False).name
    try:
        subprocess.run(["ffmpeg", "-y", "-i", path, "-ac", "1", "-ar", "44100", "-c:a", "pcm_s16le", tmp],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return load_audio(tmp)
    finally:
        try:
            os.unlink(tmp)
        except OSError:
            pass


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("--seg", type=float, default=5.0, help="能量表步长秒 (默认5)")
    ap.add_argument("--top", type=int, default=16, help="最多打印多少个重音点")
    a = ap.parse_args()

    x, sr = load_audio(a.path)
    n = len(x)
    dur = n / sr
    peak = float(np.max(np.abs(x)) + 1e-9)
    rms_all = float(np.sqrt(np.mean(x ** 2)) + 1e-9)
    print(f"=== 基础 ===\n时长 {dur:.2f}s | 采样率 {sr} | 峰值 {20*np.log10(peak):.1f} dBFS | 平均 {20*np.log10(rms_all):.1f} dBFS")

    frame, hop = 2048, 512
    rms_l, cent_l, t_l = [], [], []
    for i in range(0, n - frame, hop):
        seg = x[i:i + frame]
        rms_l.append(float(np.sqrt(np.mean(seg ** 2))))
        spec = np.abs(np.fft.rfft(seg * np.hanning(frame)))
        frq = np.fft.rfftfreq(frame, 1 / sr)
        cent_l.append(float(np.sum(frq * spec) / (np.sum(spec) + 1e-9)))
        t_l.append(i / sr)
    rms = np.array(rms_l); cent = np.array(cent_l); t = np.array(t_l)
    db = 20 * np.log10(rms + 1e-9)
    step = hop / sr
    seg_n = max(1, int(a.seg / step))

    print(f"\n=== 每 {a.seg:g}s 能量 (RMS dB) ===")
    for k in range(0, len(db), seg_n):
        s = db[k:k + seg_n]
        t0 = k * step; t1 = min(t0 + a.seg, dur)
        bar = "#" * max(0, int((np.mean(s) + 60) / 2))
        print(f"{t0:6.1f}-{t1:6.1f}s  均值 {np.mean(s):6.1f}  峰值 {np.max(s):6.1f} dB  {bar}")

    print("\n=== 重音 / 能量突增点（踩点候选）===")
    hits = []
    for i in range(1, len(db)):
        base = np.percentile(db[max(0, i - 40):i], 30)
        delta = db[i] - db[i - 1]
        if db[i] > base + 6.0 and delta > 3.0:
            hits.append((float(t[i]), float(db[i]), float(delta)))
    merged = []
    for tt, d, de in hits:
        if merged and tt - merged[-1][0] < 0.4:
            continue
        merged.append((tt, d, de))
    if not merged:
        print("  (无明显鼓点型重音 → 呼吸型配乐, 按能量渐强/乐句切)")
    for tt, d, de in merged[: a.top]:
        print(f"  {tt:6.2f}s  {d:5.1f} dB  (+{de:.1f})")

    print("\n=== 频谱质心（情绪亮度, Hz）===")
    for k in range(0, len(cent), seg_n):
        s = cent[k:k + seg_n]; t0 = k * step; t1 = min(t0 + a.seg, dur)
        print(f"{t0:6.1f}-{t1:6.1f}s  {np.mean(s):6.0f} Hz")

    print("\n=== BPM 估计（能量包络自相关）===")
    env = rms - np.mean(rms)
    ac = np.correlate(env, env, "full")[len(env) - 1:]
    ac = ac / (ac[0] + 1e-9)
    min_lag = int(60 / 180 / step); max_lag = int(60 / 40 / step)
    cand = ac[min_lag:max_lag]
    peaks = []
    for i in range(1, len(cand) - 1):
        if cand[i] > cand[i - 1] and cand[i] > cand[i + 1] and cand[i] > 0.05:
            peaks.append((i + min_lag, float(cand[i])))
    peaks.sort(key=lambda z: -z[1])
    if peaks and peaks[0][1] > 0.25:
        for lag, val in peaks[:3]:
            print(f"  BPM {60/(lag*step):6.1f}  强度 {val:.2f}")
        print("  → 节拍型: 可按 BPM 卡点")
    else:
        print(f"  最强自相关 {peaks[0][1] if peaks else 0:.2f} (<0.25) → 呼吸型: 不要硬卡鼓点, 顺乐句与能量")

    # 建议分段：对线性功率平滑后再取 dB，相对 p10→p90 归一成 4 档，迭代合并短段
    peak_db = float(np.max(db))
    win = max(1, int(3.0 / step))
    sm = np.convolve(rms, np.ones(win) / win, mode="same")
    smdb = 20 * np.log10(sm + 1e-9)
    print(f"\n=== 自动分段建议 (峰值 {peak_db:.1f} dB, 3s 平滑, 相对能量 p10→p90) ===")
    names = ["静/引子", "铺陈", "渐强", "高潮/满"]
    lo, hi = float(np.quantile(smdb, 0.10)), float(np.quantile(smdb, 0.90))
    rng = max(1e-6, hi - lo)
    edges = [lo + 0.18 * rng, lo + 0.48 * rng, lo + 0.80 * rng]

    def band(v):
        if v < edges[0]: return 0
        if v < edges[1]: return 1
        if v < edges[2]: return 2
        return 3

    segs = []
    cur_l = band(smdb[0]); t0 = 0.0
    for i in range(1, len(smdb)):
        l = band(smdb[i])
        if l != cur_l:
            segs.append([t0, float(t[i]), cur_l]); cur_l = l; t0 = float(t[i])
    segs.append([t0, dur, cur_l])
    # 迭代合并: 最短的短段并入时间上更长的邻段
    MIN = 4.0
    while len(segs) > 1:
        idx = [k for k, g in enumerate(segs) if g[1] - g[0] < MIN]
        if not idx:
            break
        k = min(idx, key=lambda z: segs[z][1] - segs[z][0])
        if k == 0:
            segs[1][0] = segs[0][0]; segs.pop(0)
        elif k == len(segs) - 1:
            segs[k - 1][1] = segs[k][1]; segs.pop(k)
        else:
            prev_len = segs[k - 1][1] - segs[k - 1][0]
            next_len = segs[k + 1][1] - segs[k + 1][0]
            if prev_len >= next_len:
                segs[k - 1][1] = segs[k][1]
            else:
                segs[k + 1][0] = segs[k][0]
            segs.pop(k)
    coal = []
    for s0, s1, l in segs:
        if coal and coal[-1][2] == l:
            coal[-1][1] = s1
        else:
            coal.append([s0, s1, l])
    for s0, s1, l in coal:
        print(f"  {s0:6.1f} - {s1:6.1f}s   {names[l]}  ({s1 - s0:.1f}s)")
    print("\n→ 下一步: 把「高潮/满」那段的起点作为全片反转/高潮落点; 把重音点写进 plan.md 当踩点表。")


if __name__ == "__main__":
    main()
