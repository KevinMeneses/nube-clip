"""Nube Clip 2 contra la 1.0: sin rotacion deben dar lo mismo, y con ella lo mismo que Nube Fase + Nube Clip 2."""
import numpy as np, soundfile as sf, pathlib, re, sys
D = pathlib.Path(__file__).parent / "out"; T = (D / "clip2_log.txt").read_text()
db = lambda x: 20 * np.log10(np.abs(x).max() + 1e-20)
fallas = len(re.findall("ERROR", T)); print("\n".join(re.findall(".*ERROR.*", T)))
L = {n: (float(a), float(b)) for n, a, b in re.findall(r"caso (\S+) CLIPMAX=(\S+) PCT=(\S+)", T)}
nombres = [n[3:] for n in L if n.startswith("c1_")]
for n in nombres:
    a, b = (sf.read(D / f"{k}_{n}.wav")[0] for k in ("c1", "c2"))
    d = db(a - b) if len(a) == len(b) else 999; m = max(abs(x - y) for x, y in zip(L["c1_" + n], L["c2_" + n]))
    rota = f"c2_sola_{n}" in L; ok = db(a) > -60 and d < (-110 if rota else -140) and m < 0.02; fallas += not ok
    extra = ""
    if rota:
        s = sf.read(D / f"c2_sola_{n}.wav")[0]; extra = f"   sin Nube Fase: recorte maximo {L['c1_' + n][0]:.2f} -> {L['c2_sola_' + n][0]:.2f} dB, tiempo {L['c1_' + n][1]:.1f} -> {L['c2_sola_' + n][1]:.1f} %"
        ok2 = db(a - s) > -60; fallas += not ok2; extra += "" if ok2 else "  MAL: la rotacion no cambio nada"
    print(f"{'OK ' if ok else 'MAL'} {n:11s} {'Fase + Clip 2' if rota else 'Clip 2':14s} diferencia {d:7.1f} dB  medidor {m:.4f}{extra}")
c = re.search(r"chunk (.*) MAL=(\d+)", T); ok = c and c[2] == "0" and "2" in c[1]; fallas += not ok
print("OK " if ok else "MAL", "cambiar solo el nombre del archivo en el proyecto conserva los ajustes:", c and c[1])
print(len(nombres), "casos. FALLAS:", fallas); sys.exit(fallas > 0 or len(nombres) < 28)
