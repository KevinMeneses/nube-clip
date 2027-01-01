#!/bin/zsh
# Instala Nube Clip 1.0 y Nube Clip 2 en REAPER (macOS) como enlace: los cambios del repo se ven al volver a insertar el FX.
set -e
DST="$HOME/Library/Application Support/REAPER/Effects/Nube Clip"
cd "$(dirname "$0")"
mkdir -p "$DST"
ln -sf "$PWD/nube_clip.jsfx" "$DST/nube_clip.jsfx"
ln -sf "$PWD/nube_clip_2.jsfx" "$DST/nube_clip_2.jsfx"
echo "Listo: en REAPER busca \"Nube Clip\" en el navegador de FX (JS: Nube Clip y JS: Nube Clip 2)."
