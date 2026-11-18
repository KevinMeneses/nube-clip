"""Pruebas de la interfaz con el mouse. Requiere la demo abierta (tests/reopen.sh) y la ventana del FX al frente."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from ui import *
fails = 0
def check(name, got, want):
    global fails
    ok = (want(got) if callable(want) else got == want); fails += not ok
    print(f"{'OK ' if ok else 'MAL'} {name:46s} {got!r}")

subprocess.run(["osascript", "-e", 'tell application "REAPER" to activate']); time.sleep(0.6)
cc(f"c:{pt(500, 5)}")
check("arranca con el preset Nube baja (empuje 15.8)", num(param(1)), 15.8)
check("rotacion encendida", param(7), "Encendida")
cc(f"c:{pt(*MODE(1))}"); check("clic en Solo graves", param(5), "Solo graves")
cc(f"c:{pt(*MODE(0))}"); check("clic en Todo", param(5), "Todo")
g0 = num(param(1)); x, y = KNOB(0); drag(x, y, x, y - 40)
check("arrastrar Empuje hacia arriba sube", num(param(1)), lambda v: v > g0 + 1)
cc(f"dc:{pt(x, y)}"); check("doble clic en Empuje = 0", num(param(1)), 0.0)
drag(*GRAPH, GRAPH[0], GRAPH[1] - 60)
check("arrastrar en la grafica sube el empuje", num(param(1)), lambda v: 2.5 < v < 5)
yc = h2y(num(param(2))); drag(500, yc, 500, yc + 40)
check("arrastrar el techo hacia abajo", num(param(2)), lambda v: v < -3)
yc = h2y(num(param(2))); cc(f"dc:{pt(500, yc)}"); check("doble clic en el techo = -1", num(param(2)), -1.0)
x, y = KNOB(2); cc(f"dc:{pt(x, y)}"); check("doble clic en Rodilla = 6", num(param(3)), 6.0)
x, y = KNOB(4); cc(f"m:{pt(x, y)}"); f0 = num(param(6)); wheel(5)
check("rueda sobre Corte cambia", num(param(6)), lambda v: v != f0)
x, y = KNOB(5); cc(f"m:{pt(x, y)}"); f0 = num(param(8)); wheel(-5)
check("rueda sobre Frecuencia 1 cambia", num(param(8)), lambda v: v != f0)
cc(f"c:{pt(*ROT)}"); check("rotacion apagada", param(7), "Apagada")
cc(f"c:{pt(*ROT)}"); check("rotacion encendida otra vez", param(7), "Encendida")
cc(f"c:{pt(*OS)}"); check("oversampling apagado", param(11), "Apagado")
cc(f"c:{pt(*OS)}"); check("oversampling 4x", param(11), "4x")
cc(f"c:{pt(*UNITY)}"); check("igual volumen", param(12), "Encendido")
cc(f"c:{pt(*UNITY)}"); check("igual volumen apagado", param(12), "Apagado")
cc(f"c:{pt(*DELTA)}"); check("escuchar cambios", param(13), lambda v: v.startswith("Solo"))
cc(f"c:{pt(*DELTA)}"); check("escuchar cambios apagado", param(13), "Normal")
cc(f"c:{pt(*PRESETS)}"); time.sleep(0.6); cc("kp:arrow-down", "kp:return")
check("menu Presets -> Nube baja (empuje 15.8)", (num(param(1)), param(7)), (15.8, "Encendida"))
print("FALLAS:", fails)
sys.exit(1 if fails else 0)
