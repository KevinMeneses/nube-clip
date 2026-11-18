#!/bin/zsh
# Renderiza los casos en REAPER (pestaña temporal) y verifica la respuesta. NUBE_MASTER=1 agrega el master completo
# de Nube baja (2 renders de 134 s).
cd "$(dirname "$0")/.."
PY=${NUBE_PY:-python3}   # necesita numpy, scipy y soundfile
[ -f tests/signals/s1k_m20.wav ] || $PY tests/make_signals.py
mkdir -p tests/out; rm -f tests/out/log.txt tests/out/only.txt
[ -n "$NUBE_CASE" ] && echo "$NUBE_CASE" > tests/out/only.txt
/Applications/REAPER.app/Contents/MacOS/REAPER -nonewinst "$PWD/tests/render_cases.lua" >/dev/null 2>&1 &
for i in $(seq 1 300); do grep -q done tests/out/log.txt 2>/dev/null && break; sleep 1; done
grep -q done tests/out/log.txt || { echo "REAPER no terminó (¿diálogo abierto?)"; exit 1; }
if [ -n "$NUBE_MASTER" ]; then
  $PY tests/master_prep.py || exit 1
  rm -f tests/out/master_log.txt
  /Applications/REAPER.app/Contents/MacOS/REAPER -nonewinst "$PWD/tests/master_render.lua" >/dev/null 2>&1 &
  for i in $(seq 1 900); do grep -q done tests/out/master_log.txt 2>/dev/null && break; sleep 1; done
  grep -q done tests/out/master_log.txt || { echo "REAPER no terminó el master"; exit 1; }
fi
grep -i error tests/out/log.txt
$PY tests/check.py
