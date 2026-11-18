<!-- en -->
# Nube Clip

A free soft clipper for [REAPER](https://www.reaper.fm), written as a JSFX (macOS / Windows / Linux), part of the
[Nube plugins](https://github.com/KevinMeneses/nube-plugins). It goes right before the limiter.

![Nube Clip](docs/captura.png)

Ceiling, knee (from hard clip to tanh saturation), drive and output, internal 4x oversampling (the part of the
signal that is not clipped passes untouched: exact null below the knee), a **bass-only mode** (clips kick / 808 below
a crossover while everything above passes untouched; Linkwitz-Riley crossover that sums flat), optional **phase
rotation** (two all-pass filters, to even out the asymmetric peaks of a vocal before clipping), a clip meter (now /
max / % of the time), transfer curve, gain-matched listening and delta listen. 21 presets for trap, drill, reggaeton
and dancehall. ~5.5 % CPU in the worst case.

It reproduces the clipping stage of the final master of "Nube baja" (phase rotation 300 Hz + 1 kHz, +15.8 dB drive,
soft clip with 0 dB ceiling and 3 dB knee at 4x): same LUFS and true peak, residual −58.7 dB on the whole master.

**Install** — with [ReaPack](https://reapack.com): *Extensions → ReaPack → Import repositories*, paste
`https://github.com/KevinMeneses/nube-plugins/raw/main/index.xml`, then install **Nube Clip**. Or copy `nube_clip.jsfx`
into `REAPER/Effects/Nube Clip/` (on macOS `./install.sh` links it). It shows up as **JS: Nube Clip**. The interface is in Spanish.

**How it was made** — designed and built with [Claude Code](https://claude.com/claude-code). Since an AI can't
listen, every feature is verified by rendering test cases inside REAPER and comparing them with the original JSFX,
with a numpy model of the same algorithm and with theory (`tests/run.sh`), plus mouse-driven UI tests (`tests/ui_test.py`).

**License** — GPL-3.0-or-later (see `LICENSE`).

---

## Español
Clipper (recorte suave) para REAPER (JSFX, macOS/Windows/Linux), hermano de [Nube Limit](https://github.com/KevinMeneses/nube-limit)
y los demás Nube. Va justo antes del limitador: se come los picos cortos (kick, 808, consonantes) para que el
limitador no tenga que bajar todo en cada golpe.

Une tres JSFX que usé en "Nube baja": `claude_softclip` (recorte), `claude_lowclip` (recorte solo de graves) y
`claude_allpass` (rotación de fase + empuje). Con el oversampling apagado da **exactamente** lo mismo que ellos
(archivos idénticos); con el preset "Nube baja" reproduce la etapa del master X1v/X20.

- **Recorte**: lineal hasta la rodilla y luego tanh hasta el techo (la fórmula de `claude_softclip`). Techo −40 a
  0 dB, rodilla 0–12 dB (0 = recorte duro), empuje −12 a +24 dB, salida ±12 dB.
- **Oversampling 4x** propio (sinc con ventana de Kaiser, 97 coeficientes: plano hasta 20 kHz, −64 dB desde 28 kHz).
  Solo lo que el recorte quita pasa por los filtros; el resto sale intacto, así que bajo la rodilla el nulo es exacto.
  Baja el aliasing 30 dB (7 kHz recortado duro: −14.7 → −45.0 dB). Latencia 24 muestras (REAPER la compensa).
- **Solo graves**: cruce Linkwitz-Riley de 4º orden (40–300 Hz, el de `claude_lowclip`); recorta solo lo de abajo
  (kick, 808) y lo de arriba pasa intacto. La suma es plana. En este modo empuje y salida son solo de los graves.
- **Rotación de fase** opcional: dos pasa-todo RBJ (frecuencias 20 Hz–5 kHz, Q 0.3–2). No cambian el tono; emparejan los
  picos antes de recortar. El empuje va después, como en `claude_allpass`.
- **Medidor de recorte**: dB que se quitan ahora (barra CLIP y número arriba), máximo y % del tiempo recortando (mientras
  suena; se reinician al dar play o con clic). También como parámetros 15 y 16 (para leerlos desde scripts).
- **Curva de transferencia** con el punto del nivel actual, gráfica de entrada/salida/lo que se quita, techo y rodilla
  arrastrables.
- **Igual volumen** y **escuchar cambios** (solo lo que se quita).
- CPU: ~5.5 % de un núcleo por instancia en el peor caso (recortando todo el tiempo con 4x); cuando nada llega a la
  rodilla el 4x no calcula nada.

## Instalar

```sh
./install.sh
```

Crea un enlace en `~/Library/Application Support/REAPER/Effects/Nube Clip/`. En REAPER aparece como **JS: Nube Clip**.

## Cómo se usa

Ponlo antes del limitador. Sube el **Empuje** hasta que el medidor marque 1–3 dB de recorte en los golpes, y deja que el
limitador haga el resto. Con **Escuchar cambios** oyes solo lo que se quita: si se oye música entera y no "clics", te
estás pasando.

| Acción | Cómo |
|---|---|
| Empuje | Perilla o **arrastra arriba/abajo en la gráfica** |
| Techo | Perilla o **arrastra la línea punteada**; doble clic = −1 dB |
| Perillas | Arrastra arriba/abajo o usa la rueda; **Shift** = fino; **doble clic** = valor por defecto |
| Presets | Botón *Presets* o clic derecho en la gráfica |
| Reiniciar máximo y % | Clic en la curva (o dar play) |

## Presets

| Preset | Qué hace |
|---|---|
| Nube baja (master X1v) | Rotación 300 Hz + 1 kHz, empuje +15.8, techo 0, rodilla 3, 4x: la etapa del master final |
| Master trap (antes del limitador) | Rotación, +6, techo −0.5, rodilla 3 |
| Master drill / rage (muy fuerte) | Rotación, +10, techo −0.3, rodilla 2 |
| Master reggaeton / dembow | Rotación, +5, techo −0.8, rodilla 4 |
| Master reggaeton lento (suave) | Rotación, +3, techo −0.5, rodilla 6 |
| Master dancehall (graves al frente) | Solo graves < 100 Hz, +4, techo −8, rodilla 4 |
| Master lo-fi / chill (suave) | +3, techo −1, rodilla 9 (más saturación que recorte) |
| Solo graves - kick y 808 (master) | < 120 Hz, techo −12, rodilla 4 (los ajustes de `claude_lowclip`) |
| Solo graves - drill (808 muy fuerte) | < 150 Hz, +3, techo −15, rodilla 3 |
| Bus de bajos (kick + 808) | < 120 Hz, +3, techo −6, rodilla 3 |
| Kick - recorte del golpe | +4, techo −3, rodilla 1 |
| 808 - saturar (Nube baja) | Techo −4, rodilla 6 (como el 808 de Nube baja) |
| 808 - solo el sub (deja el armonico) | Solo graves < 90 Hz, +6, techo −6: recorta el sub y deja limpio el armónico que se oye en el celular |
| Snare - pegada (Nube baja) | Techo −3, rodilla 6 (como el snare de Nube baja) |
| Clap - recorte (Nube baja) | Techo −10, rodilla 6 (como el clap de Nube baja) |
| Bus de bateria (punch) | +4, techo −2, rodilla 4 |
| Percusion / bongos | +3, techo −4, rodilla 5 |
| Voz rap - picos sueltos | Techo −8, rodilla 6 |
| Clipper duro (trap) | +6, techo −0.3, rodilla 0 |
| Seguridad (solo overs) | Techo −0.1, rodilla 1 |
| Por defecto | Techo −1, rodilla 6, 4x (lo mismo que `claude_softclip` por defecto) |

## Pruebas

`tests/run.sh` (REAPER + Python con numpy, scipy y soundfile; `NUBE_MASTER=1` agrega el master completo):

- **Igual a los JSFX originales** (sin oversampling, muestra a muestra): `claude_softclip` y `claude_lowclip` dan
  archivos idénticos; `claude_allpass` + `claude_softclip` con los ajustes de X1v, −235 dB (redondeo).
- **Contra un modelo en numpy** del mismo algoritmo (`tests/proto.py`): 33 renders (todos los presets incluidos),
  peor diferencia −145 dB.
- **Etapa X1v con 4x** (preset "Nube baja" contra `claude_allpass` + `claude_softclip` con el oversampling 4x de REAPER,
  sobre 20 s de Nube baja después del EQ y el glue del master): sin desfase, residuo −57.7 dB (−92 / −95 / −88 dB en
  20 Hz–4 kHz / 4–12 kHz / 12–20 kHz: la diferencia está casi toda arriba de 20 kHz), LUFS y pico real iguales (±0.02).
- **Master completo de Nube baja** (X20, 134 s): cambiando los dos JSFX por Nube Clip sale −9.18 LUFS y −0.31 dBTP,
  igual que el original; residuo −58.7 dB (−66 dB en 20 Hz–4 kHz). El re-render del original coincide con el archivo
  X20 a −138.5 dB.
- Teoría: nulo exacto bajo la rodilla con 4x (−299 dB), recorte duro = techo (−6.00), aliasing −30 dB con 4x, solo
  graves deja 1 kHz intacto (−12.00) y recorta 50 Hz, respuesta al impulso plana en solo graves y en la rotación
  (±0.000 dB), igual volumen, escuchar cambios = entrada − salida (−150 dB), latencia compensada (muestra 48000 exacta),
  medidor de recorte (±0.01 dB) y % del tiempo, picos de los 21 presets.
- `tests/ui_test.py`: 21 pruebas de la interfaz con el mouse (perillas, arrastrar en la gráfica y el techo, doble clic,
  rueda, botones, menú de presets). Cada una pasa, pero en REAPER 7.86 una corrida completa suele tener 2–4 fallas
  sueltas: a veces REAPER no le pasa a la gráfica un "soltar" del mouse inyectado (medido: `mouse_cap` queda en 1 con
  el botón suelto) y el clic siguiente no cuenta. La prueba de Nube Limit falla igual en el mismo REAPER. Con el mouse
  real no pasa (probado a mano: doble clic + clic, doble clic + arrastre y dos clics seguidos, ~30 veces, sin fallas).
  `tests/perf.lua`: CPU.

Los casos con música usan grabaciones propias que no están en el repo (`tests/signals/`, las crea `tests/make_signals.py`
desde el premaster de Nube baja); sin ellas esos casos no se pueden correr.

## Detalles técnicos

- Cadena: rotación (2 pasa-todo) → [solo graves: cruce LR4, sigue solo la banda de abajo] → empuje → recorte
  (directo o a 4x) → salida (+ la banda de arriba sin tocar).
- 4x: d = u − recorte(u) con u = la señal subida a 4x (fase 0 = la muestra misma; fases 1–3 con 24 coeficientes);
  d se filtra y se baja (73 coeficientes no nulos, simétricos) y la salida es la señal retrasada 24 muestras menos d.
  Si en la ventana del filtro nada puede pasar la rodilla (cota: suma de |coeficientes| × pico), no se calcula nada.
- La gráfica corre en otro hilo: el audio usa sus propias funciones (`a2db_s`, `db2a_s`, `clip`) y la gráfica las
  suyas (`clip_ui`), porque en EEL2 los parámetros y `local()` de una función se comparten entre hilos.
- Con 4x la salida puede pasar el techo un poco (el filtro "rebota" en material con mucho agudo; en la batería de prueba,
  hasta +1.6 dB), igual que con el oversampling de REAPER. El limitador que sigue lo agarra.
