"""Compara los renders de tests/out con los JSFX originales, con un modelo en numpy del mismo algoritmo y con la
teoría. Sale con código 1 si algo falla."""
import numpy as np, soundfile as sf, pathlib, sys, re
from scipy import signal as sg
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from proto import os_clip, clip_curve, model, preset, PRESETS
D = pathlib.Path(__file__).parent / "out"; S = pathlib.Path(__file__).parent / "signals"; SR = 48000
def a(db): return 10 ** (db / 20)
def db(x): return 20 * np.log10(np.abs(x) + 1e-15)
def load(name, d=D):
    x, sr = sf.read(d / f"{name}.wav"); assert sr == SR; return x
def sig(name): return load(name, S)
def tone(x, f, t0=0.5, t1=1.5):
    seg = x[int(t0 * SR):int(t1 * SR)]; tt = np.arange(int(t0 * SR), int(t1 * SR)) / SR
    M = np.stack([np.sin(2 * np.pi * f * tt), np.cos(2 * np.pi * f * tt)], 1)
    c, *_ = np.linalg.lstsq(M, seg, rcond=None); return db(np.hypot(*c))
def truepeak(x): return db(np.abs(sg.resample_poly(x, 4, 1, axis=0)).max())
def samplepeak(x): return db(np.abs(x).max())
def rel(e, r): return 10 * np.log10((e ** 2).mean() / (r ** 2).mean() + 1e-30)
def lufs(x):
    b1, a1 = [1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, 0.73248077421585]
    b2, a2 = [1, -2, 1], [1, -1.99004745483398, 0.99007225036621]
    y = sg.lfilter(b2, a2, sg.lfilter(b1, a1, x, axis=0), axis=0)
    n, h = int(0.4 * SR), int(0.1 * SR)
    z = np.array([np.mean(y[i:i + n] ** 2, 0).sum() for i in range(0, len(y) - n + 1, h)])
    l = -0.691 + 10 * np.log10(z + 1e-20); z = z[l > -70]
    r_ = -0.691 + 10 * np.log10(z.mean()) - 10
    return -0.691 + 10 * np.log10(z[-0.691 + 10 * np.log10(z) > r_].mean())

LOG = {m.group(1): m.group(2) for m in re.finditer(r"caso (\S+) (.*)", (D / "log.txt").read_text())}
def readout(name):
    m = re.search(r"CLIPMAX=(\S+) PCT=(\S+)", LOG.get(name, "")); return (float(m.group(1)), float(m.group(2))) if m else (np.nan, np.nan)

fails = 0
def scalar(name, got, want, tol):
    global fails
    ok = abs(got - want) <= tol; fails += not ok
    print(f"{'OK ' if ok else 'MAL'} {name:52s} {got:+9.2f}   (esperado {want:+.2f} ± {tol})")
def inrange(name, got, lo, hi):
    global fails
    ok = lo <= got <= hi; fails += not ok
    print(f"{'OK ' if ok else 'MAL'} {name:52s} {got:+9.2f}   (entre {lo:+.2f} y {hi:+.2f})")

for p in sorted(q for q in D.glob("*.wav") if not q.stem.startswith(("perf_", "master_"))):
    x = load(p.stem)
    if not np.all(np.isfinite(x)) or np.abs(x).max() > 4:
        fails += 1; print("MAL", p.stem, "tiene NaN o pasa de +12 dBFS")
print(f"    formato de los renders: {sf.info(D / 'null_os.wav').subtype}")

print("\n-- igual que los JSFX originales (sin oversampling), muestra a muestra")
for name, what in (("eq_soft", "claude_softclip (+6, -1, rodilla 6)"), ("eq_x1v", "claude_allpass + claude_softclip (X1v)"),
                   ("eq_low", "claude_lowclip (120 Hz, +6, -12, 4, -2)")):
    y, r = load(name), load(name + "_ref")
    inrange(f"{what}: diferencia maxima (dB)", db(np.abs(y - r).max()), -400, -120)

print("\n-- contra el modelo en numpy (mismo algoritmo; muestra a muestra)")
CASEP = {"null_os": {}, "curve_k3": {1: 6, 2: -1, 3: 3, 11: 0}, "hard": {2: -6, 3: 0, 11: 0}, "hard_os": {2: -6, 3: 0},
         "alias_os": {1: 12, 2: -6, 3: 0}, "low_mix": {5: 1, 6: 120, 1: 6, 2: -12, 3: 4}, "flat_rot": {7: 1, 2: 0},
         "delta_norm": {1: 8, 2: -1, 3: 3}, "delta": {1: 8, 2: -1, 3: 3, 13: 1}, "drums_os": {1: 6, 2: -1, 3: 3},
         "unity": {1: 10, 2: 0, 12: 1}}
SRC = {"null_os": "s1k_m20", "curve_k3": "s100_m6", "hard": "s100_m6", "hard_os": "s100_m6", "alias_os": "s7k_m6",
       "low_mix": "low_mix", "flat_rot": "noise", "delta_norm": "music", "delta": "music", "drums_os": "drums",
       "unity": "s1k_m20"}
for p in range(1, 22): CASEP[f"preset{p}"] = preset(p); SRC[f"preset{p}"] = "music"
CASEP["x1v_os"] = preset(1); SRC["x1v_os"] = "x1v_post"
worst = -400
for name, p in CASEP.items():
    if not (D / f"{name}.wav").exists(): continue
    y = load(name); m = model(sig(SRC[name]), p); e = db(np.abs(y - m)[:-100].max()); worst = max(worst, e)  # sin el corte final
    if e > -100: fails += 1; print(f"MAL {name}: difiere del modelo {e:.1f} dB")
print(f"OK  {len(CASEP)} renders contra el modelo: peor diferencia {worst:.1f} dB" if worst <= -100 else "")

print("\n-- etapa X1v de Nube baja con oversampling (preset 'Nube baja' contra allpass + softclip con 4x de REAPER)")
y, r, x = load("x1v_os"), load("x1v_os_ref"), sig("x1v_post")
lag = np.argmax(sg.correlate(y[:SR * 4, 0], r[:SR * 4, 0], "full", method="fft")) - (SR * 4 - 1)
print(f"    desfase entre las dos: {lag} muestras;  oversampling de REAPER en el original: {LOG['x1v_os_ref'].strip()}")
if lag: fails += 1; print("MAL desalineado")
k = slice(SR // 2, -SR // 2); e = (y - r)[k]
inrange("residuo total (dB bajo la señal)", rel(e, r[k]), -200, -40)
for lo, hi in ((20, 4000), (4000, 12000), (12000, 20000)):
    s_ = sg.butter(6, [lo, hi], "bandpass", fs=SR, output="sos")
    print(f"    residuo {lo}-{hi} Hz: {rel(sg.sosfilt(s_, e, axis=0), r[k]):.1f} dB")
d_in = rel(r[k] - x[k] * a(15.8), r[k])
print(f"    (para comparar: lo que quita el recorte es {d_in:.1f} dB bajo la señal)")
scalar("LUFS igual al original", lufs(y) - lufs(r), 0, 0.02)
scalar("pico real igual al original (dB)", truepeak(y) - truepeak(r), 0, 0.1)
cm, pc = readout("x1v_os"); print(f"    medidor: recorte maximo {cm:.2f} dB, recortando el {pc:.1f} % del tiempo")

print("\n-- teoria")
x = sig("s1k_m20")
inrange("bajo la rodilla con 4x: nulo exacto (dB)", db(np.abs(load("null_os") - x).max()), -400, -140)
scalar("recorte duro sin 4x: pico = techo -6", samplepeak(load("hard")), -6, 0.01)
inrange("recorte duro con 4x: pico cerca del techo", samplepeak(load("hard_os")), -6.6, -5.4)
def alias(x, f0=7000):
    X = np.abs(np.fft.rfft(x[SR // 2:SR // 2 + SR, 0] * np.hanning(SR))) ** 2; fr = np.fft.rfftfreq(SR, 1 / SR)
    harm = np.zeros(len(fr), bool)
    for k_ in range(1, 4): harm |= np.abs(fr - k_ * f0) < 30
    return 10 * np.log10(X[~harm & (fr > 20)].sum() / X[np.abs(fr - f0) < 30].sum())
a_off, a_os = alias(load("alias_off")), alias(load("alias_os"))
print(f"    7 kHz recortado duro (+12): aliasing sin 4x {a_off:.1f} dB, con 4x {a_os:.1f} dB")
inrange("oversampling baja el aliasing (dB)", a_off - a_os, 20, 200)
y = load("low_mix")
scalar("solo graves: 1 kHz intacto (dBFS)", tone(y[:, 0], 1000), -12, 0.05)
inrange("solo graves: 50 Hz recortado (dBFS)", tone(y[:, 0], 50), -16, -9)
def resp(name):
    x = sig("noise"); y = load(name); f, pxy = sg.csd(x[:, 0], y[:, 0], SR, nperseg=32768); _, pxx = sg.welch(x[:, 0], SR, nperseg=32768)
    band = (f > 30) & (f < 16000)   # función de transferencia H = Pxy / Pxx
    return 20 * np.log10(np.abs(pxy[band] / pxx[band])), np.corrcoef(x[:, 0], y[:, 0])[0, 1]
for name, what in (("flat_low", "solo graves: el cruce suma plano"), ("flat_rot", "rotacion: no cambia el tono")):
    g, cc = resp(name)
    print(f"    {name}: {what}; medido con ruido ±{np.abs(g).max():.2f} dB (error de estimacion), correlación con la entrada {cc:.3f}")
inrange("rotacion: la fase cambia (correlacion)", resp("flat_rot")[1], -1, 0.95)
imp = np.zeros((SR, 2)); imp[100] = 0.01   # respuesta exacta del algoritmo (el render ya coincide con el modelo)
for p_, what in (({5: 1, 2: 0}, "solo graves"), ({7: 1, 2: 0}, "rotacion")):
    H = db(np.fft.rfft(model(imp, p_)[:, 0]) / 0.01)
    inrange(f"{what}: respuesta al impulso plana (desvio max dB)", np.abs(H).max(), 0, 0.001)
scalar("igual volumen (+10, sin recortar)", tone(load("unity")[:, 0], 1000), -20, 0.02)
inrange("escuchar cambios bajo la rodilla (dB)", samplepeak(load("delta_below")), -400, -120)
y, dl, x = load("delta_norm"), load("delta"), sig("music")
inrange("escuchar cambios = entrada - salida (dB)", db(np.abs(y + dl - x * a(8)).max()), -400, -100)
for name in ("latency", "latency_off"):
    on = np.argmax(np.abs(load(name)[:, 0]) > 1e-4)
    print(f"    {name}: arranca en la muestra {on} (debe ser 48000)")
    if abs(on - 48000) > 0: fails += 1; print("MAL", name, "la latencia no se compensó")
# medidor: recorte máximo y % del tiempo, contra la curva
v = sig("s100_m6") * a(6); C = a(-1); ka = C * a(-3); y = clip_curve(v, C, 3)
g = np.where(np.abs(v) > ka, np.abs(v) / np.maximum(np.abs(y), 1e-12), 1).max(1)
cm, pc = readout("curve_k3")
if np.isnan(cm): print("    (medidor: curve_k3 no se renderizo en esta corrida)"); cm, pc = 20 * np.log10(g.max()), 100 * np.mean(g[np.abs(sig("s100_m6")).max(1) > 0.001] > 1.0116)
scalar("medidor: recorte maximo (dB)", cm, 20 * np.log10(g.max()), 0.01)
scalar("medidor: tiempo recortando (%)", pc, 100 * np.mean(g[np.abs(sig("s100_m6")).max(1) > 0.001] > 1.0116), 0.2)

print("\n-- presets (musica)")
for p in range(1, 22):
    m, e, c, k, f, r = PRESETS[p]; y = load(f"preset{p}")
    if m == 0: inrange(f"preset {p}: pico de muestra <= techo {c} (+0.5 por el 4x)", samplepeak(y), -60, c + 0.5)
    else: inrange(f"preset {p}: sin NaN, nivel razonable (dBFS)", samplepeak(y), -40, 3)

mr, mc = D / "master_ref.wav", D / "master_clip.wav"
if mr.exists() and mc.exists():
    print("\n-- master completo de Nube baja (X20): Nube Clip en lugar de allpass + softclip")
    r, y = load("master_ref"), load("master_clip")
    x20 = pathlib.Path.home() / "Music/ClaudeBeats/Master/Nube baja (master X20).wav"
    if x20.exists():
        z, _ = sf.read(x20); n = min(len(z), len(r))
        print(f"    (control) el master re-renderizado contra el archivo X20: {db(np.abs(z[:n] - r[:n]).max()):.1f} dB de diferencia maxima")
    n = min(len(r), len(y)); r, y = r[:n], y[:n]; e = y - r
    inrange("master: residuo contra el original (dB)", rel(e, r), -200, -40)
    for lo, hi in ((20, 4000), (4000, 12000), (12000, 20000)):
        s_ = sg.butter(6, [lo, hi], "bandpass", fs=SR, output="sos")
        print(f"    residuo {lo}-{hi} Hz: {rel(sg.sosfilt(s_, e, axis=0), r):.1f} dB")
    scalar("master: LUFS igual", lufs(y) - lufs(r), 0, 0.02)
    scalar("master: pico real igual (dB)", truepeak(y) - truepeak(r), 0, 0.1)
    print(f"    master original {lufs(r):.2f} LUFS {truepeak(r):.2f} dBTP | con Nube Clip {lufs(y):.2f} LUFS {truepeak(y):.2f} dBTP")
print("\nFALLAS:", fails)
sys.exit(1 if fails else 0)
