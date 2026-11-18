"""Prepara dos copias del master de Nube baja (X20) en tests/out: la original y otra con Nube Clip (preset "Nube baja")
en lugar de claude_allpass + claude_softclip (con oversampling 4x de REAPER). No toca el proyecto original."""
import pathlib, re, sys, uuid
SRC = pathlib.Path.home() / "Music/ClaudeBeats/Master/nube_baja_8lufs_master.rpp"
OUT = pathlib.Path(__file__).parent / "out"; OUT.mkdir(exist_ok=True)
t = SRC.read_text()
(OUT / "_tmp_master_ref.rpp").write_text(t)
# del <JS claude_allpass ...> hasta el WAK que cierra el claude_softclip (incluye el NEXT_FX_OVERSAMPLE y BYPASS del medio)
pat = re.compile(r"( *)<JS Claude/claude_allpass\.jsfx.*?<JS Claude/claude_softclip\.jsfx.*?\n *WAK [^\n]*\n", re.S)
m = pat.search(t)
if not m: sys.exit("no encontré allpass + softclip en el master")
vals = "15.8 0 3 0 0 120 1 300 1000 0.7 1 0 0 0 0 0 " + " ".join(["-"] * 48)
sp = m.group(1)
blk = (f'{sp}<JS "Nube Clip/nube_clip.jsfx" "Master · Nube Clip (Nube baja)"\n{sp}  {vals}\n{sp}>\n{sp}MULTIFXLINK 0\n'
       f'{sp}FLOATPOS 0 0 0 0\n{sp}FXID {{{str(uuid.uuid4()).upper()}}}\n{sp}WAK 0 0\n')
(OUT / "_tmp_master_clip.rpp").write_text(t[:m.start()] + blk + t[m.end():])
print("listo:", [l.strip()[:60] for l in blk.splitlines()[:2]])
