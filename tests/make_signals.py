"""Señales de prueba (48 kHz, float32)."""
import numpy as np, soundfile as sf, pathlib, sys
D = pathlib.Path(__file__).parent / "signals"; D.mkdir(exist_ok=True)
SR = 48000
def a(db): return 10 ** (db / 20)
def save(name, *ch): sf.write(D / name, np.stack(ch, 1).astype(np.float32), SR, subtype="FLOAT")
n = SR * 2; t = np.arange(n) / SR
s = lambda f, db, tt=t, ph=0: a(db) * np.sin(2 * np.pi * f * tt + ph)
save("s1k_m20.wav", s(1000, -20), s(1000, -20))
save("s100_m6.wav", s(100, -6), s(100, -6))
save("s7k_m6.wav", s(7000, -6), s(7000, -6))
# graves + medios: 50 Hz a -3 y 1 kHz a -12 (para "solo graves")
mix = s(50, -3) + s(1000, -12); save("low_mix.wav", mix, mix)
# ruido blanco -30 dBFS (respuesta en frecuencia)
rng = np.random.default_rng(7); nz = a(-30) * rng.standard_normal((SR * 4, 2)) / 1.0
save("noise.wav", nz[:, 0], nz[:, 1])
# ráfaga desde 1.0 s empezando en el pico (latencia)
b = np.zeros(n); i0 = SR; b[i0:] = a(-6) * np.cos(2 * np.pi * 1000 * (t[i0:] - 1.0)); save("burst.wav", b, b)
# batería sintética: kick (55 Hz con click) y snare (ruido), 4 s
t4 = np.arange(SR * 4) / SR; dr = np.zeros(len(t4))
for k in range(16):
    i = int(k * 0.25 * SR); m = len(t4) - i; tt = np.arange(m) / SR; g = a(-rng.uniform(0, 8))
    if k % 2 == 0: dr[i:] += g * np.sin(2 * np.pi * (55 + 150 * np.exp(-tt * 40)) * tt) * np.exp(-tt * 8)
    else: dr[i:] += g * 0.8 * rng.standard_normal(m) * np.exp(-tt * 25)
dr *= a(-3) / np.abs(dr).max(); save("drums.wav", dr, np.roll(dr, 7) * 0.9)
# música real: 20 s del premaster de Nube baja, y lo mismo después del EQ y el glue del master (lo que recibe la
# etapa X1v). El glue necesita numba (master_sim): correr una vez con ClaudeBeats/.venv-ai/bin/python.
mp = pathlib.Path.home() / "Music/ClaudeBeats/Mezcla/nube_baja_mezcla_premaster_X20.wav"
if mp.exists():
    x, sr = sf.read(mp, start=int(40 * SR), frames=20 * SR)
    if sr == SR:
        sf.write(D / "music.wav", x.astype(np.float32), SR, subtype="FLOAT")
        try:
            sys.path.insert(0, str(pathlib.Path.home() / "Music/ClaudeBeats/herramientas")); import master_sim as ms
            sf.write(D / "x1v_post.wav", ms.glue(ms.eq_master(x)).astype(np.float32), SR, subtype="FLOAT")
        except ImportError as e:
            print("sin x1v_post.wav:", e)
print("ok", sorted(p.name for p in D.iterdir()))
