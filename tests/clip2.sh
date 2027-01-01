#!/bin/zsh
# Nube Clip 2 contra Nube Clip 1.0 en un REAPER propio (62 renders de 8 s). Necesita Nube Fase instalado. Uso: tests/clip2.sh
cd "$(dirname "$0")/.."; PY=${NUBE_PY:-python3}; mkdir -p tests/out tests/signals; ./install.sh >/dev/null
[ -f tests/signals/clip2_a.wav ] || $PY - <<'P'
import numpy as np, soundfile as sf, pathlib
S=48000; n=8*S; t=np.arange(n)/S; r=np.random.default_rng(3)
# musica propia si esta; si no, bateria + bajo + sierras asimetricas con ruido
m=pathlib.Path.home()/"Music/ClaudeBeats/Mezcla/nube_baja_mezcla_premaster_X20.wav"
if m.exists(): x,_=sf.read(m,start=40*S,frames=n)
else:
    g=np.exp(-(t%0.5)*9); x=.5*np.sin(2*np.pi*55*t)*g+.2*(((t*220)%1)**3-.25)+.1*r.normal(size=n)*np.exp(-((t+.25)%0.5)*25); x=np.stack([x,.9*np.roll(x,9)],1)
sf.write("tests/signals/clip2_a.wav",x*.5/np.abs(x).max(),S,"FLOAT")
P
tests/reaper_propio.sh "$PWD/tests/clip2.lua" "$PWD/tests/out/clip2_log.txt" | grep -v '^caso'; $PY tests/clip2.py
