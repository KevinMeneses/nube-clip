#!/bin/zsh
# Interfaz de Nube Clip 2 con un mouse simulado, en un REAPER propio y en silencio (no mueve el mouse). Capturas en tests/out/ui_*.png
cd "$(dirname "$0")/.."; mkdir -p tests/out; rm -f tests/out/foto_pide
[ -f tests/signals/clip2_a.wav ] || { echo "corre antes tests/clip2.sh"; exit 1; }
[ -x tests/out/winid ] || swiftc tests/winid.swift -o tests/out/winid
DEV="$HOME/Library/Application Support/REAPER/Effects/Nube Clip 2 Dev"; mkdir -p "$DEV"; trap 'rm -f "$DEV/prueba.jsfx"; rmdir "$DEV"' EXIT
python3 - <<'P' || exit 1
s = open("nube_clip_2.jsfx").read()
def r(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a); s = s.replace(a, b)
r("options:gfx_hz=60 no_meter", "options:gfx_hz=60 no_meter gmem=NubeClip2Prueba"); r("desc:Nube Clip 2", "desc:PRUEBA Nube Clip 2")
r("mx = mouse_x; my = mouse_y;\nlb = mouse_cap & 1; rb = mouse_cap & 2; shift = mouse_cap & 8;", "mx = gmem[1]; my = gmem[2]; _mc = gmem[3]; mouse_wheel = gmem[4]; gmem[4] = 0;\nlb = _mc & 1; rb = _mc & 2; shift = _mc & 8;")
s += "\n_i = 0; loop(hit_n * 5, gmem[100 + _i] = hitmem[_i]; _i += 1; ); gmem[10] = hit_n; gmem[11] += 1;\n"
open("tests/out/prueba.jsfx", "w").write(s)
P
ln -sf "$PWD/tests/out/prueba.jsfx" "$DEV/prueba.jsfx"
tests/reaper_propio.sh "$PWD/tests/clip2_ui.lua" "$PWD/tests/out/clip2_ui.txt" & J=$!
while kill -0 $J 2>/dev/null; do
  [ -f tests/out/foto_pide ] && { n=$(<tests/out/foto_pide); p=$(pgrep -f "REAPER -newinst -nosplash $PWD/tests/clip2_ui.lua"); screencapture -x -o -l$(tests/out/winid $p) "tests/out/ui_$n.png"; rm -f tests/out/foto_pide; }
  sleep 0.2
done
grep -q "FALLAS: 0" tests/out/clip2_ui.txt
