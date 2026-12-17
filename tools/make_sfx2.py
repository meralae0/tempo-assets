# Subtle, "expert" UI sound set (48 kHz stereo, synthesized, no samples): swish, cut, tap, click, type, tick, chime
import numpy as np, wave, os
SR = 48000; D = os.path.dirname(os.path.abspath(__file__)) + '/sfx2'; rng = np.random.default_rng(7)
def save(n, x, pan=0.0):
    x = x / (np.abs(x).max() + 1e-9) * 0.9; l = x * (1 - max(0, pan)); r = x * (1 + min(0, pan))
    a = (np.stack([l, r], 1) * 32767).astype(np.int16)
    with wave.open(f'{D}/{n}.wav', 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(a.tobytes())
def env(n, att, rel):
    t = np.arange(n) / SR; e = np.minimum(1, t / att) * np.exp(-np.maximum(0, t - att) / rel); return e
def bp(x, f0, f1, q=6):
    """time-varying band-pass via a simple state-variable filter (f sweeps f0→f1)"""
    y = np.zeros_like(x); lo = bd = 0.0; fs = np.geomspace(f0, f1, len(x))
    for i, v in enumerate(x):
        f = 2 * np.sin(np.pi * fs[i] / SR); hi = v - lo - bd / q; bd += f * hi; lo += f * bd; y[i] = bd
    return y
def swish(dur, f0, f1):
    n = int(SR * dur); t = np.linspace(0, 1, n); e = np.sin(np.pi * t) ** 1.6
    return bp(rng.standard_normal(n), f0, f1, 1.4) * e
save('swish', swish(0.55, 500, 2600))            # camera move / zoom
save('cut', swish(0.22, 1800, 5200))             # shot change (very short air)
save('wipe', swish(0.9, 300, 1800))              # before/after reveal
n = int(SR * 0.09); t = np.arange(n) / SR
save('tap', (np.sin(2 * np.pi * (1500 - 3000 * t) * t) + 0.3 * np.sin(2 * np.pi * 3100 * t)) * env(n, 0.002, 0.018))   # label appears
n = int(SR * 0.05); t = np.arange(n) / SR
save('click', (bp(rng.standard_normal(n), 3500, 2500, 3) * env(n, 0.0005, 0.004) + 0.6 * np.sin(2 * np.pi * 180 * t) * env(n, 0.001, 0.012)))  # real mouse click
n = int(SR * 0.03); save('type', bp(rng.standard_normal(n), 4200, 3600, 4) * env(n, 0.0004, 0.005))             # key press
n = int(SR * 0.025); save('tick', bp(rng.standard_normal(n), 6000, 5500, 8) * env(n, 0.0003, 0.003))           # clock tick
n = int(SR * 1.2); t = np.arange(n) / SR
save('chime', (np.sin(2 * np.pi * 880 * t) * env(n, 0.004, 0.35) + 0.7 * np.sin(2 * np.pi * 1318.5 * t) * np.concatenate([np.zeros(int(SR * .07)), env(n - int(SR * .07), 0.004, 0.45)])))  # result ready
print(sorted(os.listdir(D)))
