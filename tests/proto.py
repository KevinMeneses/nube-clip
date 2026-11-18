"""Prototipo en numpy del oversampling 4x de Nube Clip (mismo algoritmo que el JSFX) para elegir el filtro antes de
tocar REAPER. Compara contra master_sim.softclip (resample_poly de scipy) en música: lo que queda debe ser la diferencia
entre dos filtros buenos, no un error del algoritmo.
Uso: python tests/proto.py [premaster.wav]"""
import sys, pathlib, numpy as np, soundfile as sf
from scipy import signal
sys.path.insert(0, str(pathlib.Path.home() / "Music/ClaudeBeats/herramientas"))

SR = 48000; L = 97; NP = 25  # 97 coeficientes a 4x (25 por fase): latencia 96/4 = 24 muestras


def i0(x):
    s = 1.0; t = 1.0; k = 1
    while t > 1e-12 * s:
        t *= (x / (2 * k)) ** 2; s += t; k += 1
    return s


def design(beta=6.2):
    n = np.arange(L) - (L - 1) / 2
    h = np.sinc(n / 4) / 4 * np.array([i0(beta * np.sqrt(max(0.0, 1 - (2 * k / (L - 1)) ** 2))) for k in n]) / i0(beta)
    h[(np.abs(n) % 4 == 0) & (n != 0)] = 0   # ceros del sinc: exactos, como en el JSFX
    h /= h.sum()
    up = np.zeros((4, NP))
    for p in range(4):
        taps = h[p::4]; up[p, :len(taps)] = taps / taps.sum()   # cada fase con ganancia 1 en continua
    return h, up


def clip_curve(v, C, knee):
    a = C * 10 ** (-knee / 20); r = C - a; m = np.abs(v); o = m > a
    if r <= 1e-9: mm = np.minimum(m, C)
    else: mm = m.copy(); t = np.exp(-2 * (m[o] - a) / r); mm[o] = a + r * (1 - t) / (1 + t)
    return np.sign(v) * mm


def os_clip(v, ceil_db, knee, beta=6.2):
    """Igual que el JSFX: y = v retrasado 24 − down(u − clip(u)), u = up(v). Devuelve la salida ya realineada."""
    h, up = design(beta); C = 10 ** (ceil_db / 20)
    n0 = len(v); v = np.concatenate([v, np.zeros((24,) + v.shape[1:])]); n = len(v); u = np.zeros((n, 4) + v.shape[1:])
    xp = np.concatenate([np.zeros((NP - 1,) + v.shape[1:]), v])
    for p in range(4):
        for j in range(NP): u[:, p] += up[p, j] * xp[NP - 1 - j:NP - 1 - j + n]
    u = u.reshape((n * 4,) + v.shape[1:])
    d = u - clip_curve(u, C, knee)
    dd = signal.lfilter(h, [1.0], d, axis=0)[::4]                 # y[n] = Σ h[k] d[4n − k]
    out = np.concatenate([np.zeros((24,) + v.shape[1:]), v])[:n] - dd
    return out[24:24 + n0]


# ------------------------------------------------------------------ modelo (mismos filtros y fórmulas que el JSFX)
def _lp(f):
    w = 2 * np.pi * f / SR; c = np.cos(w); al = np.sin(w) / (2 * 0.7071067811865476)
    return [(1 - c) / 2, 1 - c, (1 - c) / 2], [1 + al, -2 * c, 1 - al]
def _hp(f):
    w = 2 * np.pi * f / SR; c = np.cos(w); al = np.sin(w) / (2 * 0.7071067811865476)
    return [(1 + c) / 2, -(1 + c), (1 + c) / 2], [1 + al, -2 * c, 1 - al]
def _ap(f, q):
    w = 2 * np.pi * f / SR; c = np.cos(w); al = np.sin(w) / (2 * q)
    return [1 - al, -2 * c, 1 + al], [1 + al, -2 * c, 1 - al]
DEF = {1: 0, 2: -1, 3: 6, 4: 0, 5: 0, 6: 120, 7: 0, 8: 300, 9: 1000, 10: 0.7, 11: 1, 12: 0, 13: 0}
PRESETS = {  # (modo, empuje, techo, rodilla, corte, rotación) — igual que load_preset()
    1: (0, 15.8, 0, 3, 120, 1), 2: (0, 6, -0.5, 3, 120, 1), 3: (0, 10, -0.3, 2, 120, 1), 4: (0, 5, -0.8, 4, 120, 1),
    5: (0, 3, -0.5, 6, 120, 1), 6: (1, 4, -8, 4, 100, 0), 7: (0, 3, -1, 9, 120, 0), 8: (1, 0, -12, 4, 120, 0),
    9: (1, 3, -15, 3, 150, 0), 10: (1, 3, -6, 3, 120, 0), 11: (0, 4, -3, 1, 120, 0), 12: (0, 0, -4, 6, 120, 0),
    13: (1, 6, -6, 4, 90, 0), 14: (0, 0, -3, 6, 120, 0), 15: (0, 0, -10, 6, 120, 0), 16: (0, 4, -2, 4, 120, 0),
    17: (0, 3, -4, 5, 120, 0), 18: (0, 0, -8, 6, 120, 0), 19: (0, 6, -0.3, 0, 120, 0), 20: (0, 0, -0.1, 1, 120, 0),
    21: (0, 0, -1, 6, 120, 0)}
def preset(n):
    m, e, c, k, f, r = PRESETS[n]; return {5: m, 1: e, 2: c, 3: k, 6: f, 7: r}
def model(x, p):
    P = dict(DEF); P.update(p)
    if P[7]:
        for f in (P[8], P[9]): b, a_ = _ap(f, P[10]); x = signal.lfilter(b, a_, x, axis=0)
    gin = 10 ** (P[1] / 20)
    if P[5]:
        lo = x; hi = x
        for _ in range(2):
            b, a_ = _lp(P[6]); lo = signal.lfilter(b, a_, lo, axis=0); b, a_ = _hp(P[6]); hi = signal.lfilter(b, a_, hi, axis=0)
        v = lo * gin
    else: v = x * gin; hi = 0
    y = os_clip(v, P[2], P[3]) if P[11] else clip_curve(v, 10 ** (P[2] / 20), P[3])
    go = 10 ** (P[4] / 20) / gin if P[12] else 10 ** (P[4] / 20)
    return (v - y) * go if P[13] else y * go + hi


if __name__ == "__main__":
    import master_sim as ms
    f = sys.argv[1] if len(sys.argv) > 1 else str(pathlib.Path.home() / "Music/ClaudeBeats/Mezcla/nube_baja_mezcla_premaster_X20.wav")
    x, sr = sf.read(f, start=40 * SR, frames=20 * SR); assert sr == SR
    post = ms.glue(ms.eq_master(x))
    v = ms.rotar(post) * 10 ** (15.8 / 20)
    ref = ms.softclip(v, 0, 3)                        # master_sim (resample_poly)
    m = slice(SR, -SR); lp = signal.butter(8, 16000, fs=SR, output='sos')
    def rel(e, r): return 20 * np.log10(np.sqrt((e ** 2).mean() / (r ** 2).mean()))
    for beta in (5.0, 6.2, 7.5):
        h, _ = design(beta); w, H = signal.freqz(h, worN=16384, fs=4 * SR)
        y = os_clip(v, 0, 3, beta)
        e = (y - ref)[m]
        print(f"beta {beta}: 20 kHz {20*np.log10(abs(H[np.searchsorted(w, 20000)])):+.2f} dB, rechazo >28k "
              f"{20*np.log10(abs(H[w >= 28000]).max()):.0f} dB | residuo vs resample_poly {rel(e, ref[m]):.1f} dB "
              f"(<16k {rel(signal.sosfilt(lp, e, axis=0), ref[m]):.1f}) | pico {20*np.log10(np.abs(y).max()):.2f} / "
              f"{20*np.log10(np.abs(ref).max()):.2f} dBFS")
    y0 = clip_curve(v, 1.0, 3)
    print(f"sin oversampling contra 4x (resample_poly): {rel((y0 - ref)[m], ref[m]):.1f} dB")
    q = post * 0.1; print("nulo bajo la rodilla:", np.abs(os_clip(q, 0, 3) - q).max())
