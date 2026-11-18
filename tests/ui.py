"""Ayudante para probar la interfaz con cliclick (ventana del FX en su posición/tamaño por defecto)."""
import subprocess, time, pathlib, re
WX, WY = 32, 65 + 53            # esquina del área gráfica del FX (puntos), bajo la cabecera de REAPER
ROOT = pathlib.Path(__file__).resolve().parent.parent
def pt(x, y): return f"{round(WX + x)},{round(WY + y)}"
def front():
    """trae REAPER al frente: si otra app tiene el foco, macOS usa el primer clic solo para activar la ventana"""
    subprocess.run(["osascript", "-e", 'tell application "REAPER" to activate'], check=True)
def cc(*args):
    if args[0][:2] in ("c:", "dc", "dd"): front()
    subprocess.run(["cliclick", "-w", "60", *args], check=True); time.sleep(0.4)
def wheel(n): subprocess.run(["swift", str(ROOT / "tests/scroll.swift"), str(n)], check=True); time.sleep(0.4)
def shot(path): subprocess.run(["screencapture", "-x", "-R32,65,1000,693", path], check=True); return path
def dump():
    p = ROOT / "tests/out/dump.txt"; p.unlink(missing_ok=True)
    subprocess.Popen(["/Applications/REAPER.app/Contents/MacOS/REAPER", "-nonewinst", str(ROOT / "tests/ui_dump.lua")],
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(40):
        if p.exists() and "done" in p.read_text(): return p.read_text().replace("done\n", "")
        time.sleep(0.25)
    return "(sin respuesta)"
def param(n):
    """valor formateado del slider n"""
    m = re.search(rf"^{n} (.*)$", dump(), re.M); return m.group(1).rsplit(" = ", 1)[1] if m else None
def num(s): return float(s.split()[0]) if s else float("nan")
def click(x, y):
    """mover, apretar y soltar con 60 ms entre cada uno: un clic instantaneo puede caer entre dos cuadros (60 Hz)"""
    p = pt(x, y); cc(f"m:{p}", f"dd:{p}", f"du:{p}")
def drag(x0, y0, x1, y1, steps=8):
    cc(f"dd:{pt(x0, y0)}")
    for k in range(1, steps + 1): cc(f"m:{pt(x0 + (x1 - x0) * k / steps, y0 + (y1 - y0) * k / steps)}")
    cc(f"du:{pt(x1, y1)}")
# layout (ventana 1000x640): dy = 54, dh = 400, py = 464; curva en x 756..986, medidores 648..744
PY = 464
MODE = lambda k: (62 + k * 124 + 60, PY + 20)
ROT = (586, PY + 20)
KNOB = lambda i: (58 + i * 88, PY + 92)
PRESETS, OS, UNITY, DELTA = (188, 22), (320, 22), (452, 22), (588, 22)
h2y = lambda d: 54 + 400 * (18 - d) / 48
GRAPH = (300, 300)
CURVE = (870, 200)
