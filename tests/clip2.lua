-- Renders de Nube Clip 1.0 contra Nube Clip 2 (con Nube Fase antes cuando la 1.0 rota). Lo corre tests/clip2.sh.
local ROOT = debug.getinfo(1, "S").source:match("^@(.*)/[^/]*$"); local OUT = ROOT .. "/out"
local logf = io.open(OUT .. "/clip2_log.txt", "w"); local function log(...) logf:write(table.concat({...}, " "), "\n"); logf:flush() end
local C1, C2, FASE = "JS:Nube Clip/nube_clip.jsfx", "JS:Nube Clip/nube_clip_2.jsfx", "JS:Nube Fase/nube_fase.jsfx"
local N = {"Empuje (dB)", "Techo (dB)", "Rodilla (dB bajo el techo)", "Salida (dB)", "Modo", "Corte de graves (Hz)", "Rotacion de fase", "Rotacion: frecuencia 1 (Hz)",
  "Rotacion: frecuencia 2 (Hz)", "Rotacion: Q", "Oversampling", "Igual volumen", "Escuchar cambios", "Cargar preset", "Lectura: recorte maximo (dB)", "Lectura: tiempo recortando (%)"}
local tr
local function par(fx, n) for i = 0, reaper.TrackFX_GetNumParams(tr, fx) - 1 do local _, s = reaper.TrackFX_GetParamName(tr, fx, i, ""); if s == n then return i end end log("ERROR falta", n) end
local LOG = {["Frecuencia (Hz)"] = {20, 20000, 1000}, ["Q"] = {0.1, 10, 1}}
local function set(fx, n, v)
  local s = LOG[n:match("^P%d (.*)$") or ""]
  if s then local r = ((s[2] - s[1]) / (s[3] - s[1]) - 1) ^ 2; reaper.TrackFX_SetParamNormalized(tr, fx, par(fx, n), math.log((v - s[1]) / (s[2] - s[1]) * (r - 1) + 1) / math.log(r))
  else reaper.TrackFX_SetParam(tr, fx, par(fx, n), v) end
end
local function add(name) local k = reaper.TrackFX_AddByName(tr, name, false, -1); if k < 0 then log("ERROR no cargo", name) end; return k end
local function pista(sig)
  while reaper.CountTracks(0) > 0 do reaper.DeleteTrack(reaper.GetTrack(0, 0)) end
  reaper.InsertTrackAtIndex(0, false); tr = reaper.GetTrack(0, 0)
  local it = reaper.AddMediaItemToTrack(tr); local tk = reaper.AddTakeToMediaItem(it)
  local src = reaper.PCM_Source_CreateFromFile(ROOT .. "/signals/" .. sig); reaper.SetMediaItemTake_Source(tk, src)
  reaper.SetMediaItemInfo_Value(it, "D_LENGTH", math.min(reaper.GetMediaSourceLength(src), 8))
  reaper.SetMediaItemInfo_Value(it, "D_FADEINLEN", 0); reaper.SetMediaItemInfo_Value(it, "D_FADEOUTLEN", 0)
end
local function render(n, fx)
  os.remove(OUT .. "/" .. n .. ".wav")
  for k, v in pairs({RENDER_SETTINGS = 0, RENDER_BOUNDSFLAG = 1, RENDER_SRATE = 48000, RENDER_CHANNELS = 2, RENDER_TAILFLAG = 0}) do reaper.GetSetProjectInfo(0, k, v, true) end
  reaper.GetSetProjectInfo_String(0, "RENDER_FILE", OUT, true); reaper.GetSetProjectInfo_String(0, "RENDER_PATTERN", n, true)
  reaper.GetSetProjectInfo_String(0, "RENDER_FORMAT", "ZXZhdyAAAQ==", true); reaper.Main_OnCommand(42230, 0)
  log("caso", n, string.format("CLIPMAX=%.4f PCT=%.4f", reaper.TrackFX_GetParam(tr, fx, par(fx, N[15])), reaper.TrackFX_GetParam(tr, fx, par(fx, N[16]))))
end
local function poner(fx, p, rot)
  if p[14] then set(fx, N[14], p[14]) end
  for i = 1, 13 do if p[i] ~= nil and (rot or i < 7 or i > 10) then set(fx, N[i], p[i]) end end
end
-- {nombre, senal, ajustes (numeros de slider de la 1.0), rotar: f1, f2, Q}
local CASOS = {}
for i = 1, 21 do CASOS[#CASOS + 1] = {"p" .. i, "clip2_a.wav", {[14] = i}, i <= 5 and {300, 1000, 0.7} or nil} end
CASOS[#CASOS + 1] = {"otra_rot", "clip2_a.wav", {[1] = 9, [2] = -2, [3] = 4, [7] = 1, [8] = 90, [9] = 4200, [10] = 1.6}, {90, 4200, 1.6}}
CASOS[#CASOS + 1] = {"rot_graves", "clip2_a.wav", {[1] = 6, [2] = -10, [3] = 4, [5] = 1, [6] = 150, [7] = 1, [8] = 60, [9] = 700, [10] = 0.4}, {60, 700, 0.4}}
CASOS[#CASOS + 1] = {"rot_sin4x", "clip2_a.wav", {[1] = 8, [2] = -1, [3] = 3, [7] = 1, [11] = 0}, {300, 1000, 0.7}}
CASOS[#CASOS + 1] = {"sin4x", "clip2_a.wav", {[1] = 6, [11] = 0}}
CASOS[#CASOS + 1] = {"igualvol", "clip2_a.wav", {[1] = 10, [12] = 1}}
CASOS[#CASOS + 1] = {"cambios", "clip2_a.wav", {[1] = 8, [3] = 3, [4] = -3, [13] = 1}}
CASOS[#CASOS + 1] = {"graves", "clip2_a.wav", {[1] = 6, [2] = -12, [3] = 4, [4] = -2, [5] = 1, [6] = 90}}
local function run()
  reaper.Main_OnCommand(40859, 0); reaper.GetSetProjectInfo(0, "PROJECT_SRATE", 48000, true); reaper.GetSetProjectInfo(0, "PROJECT_SRATE_USE", 1, true)
  for _, c in ipairs(CASOS) do
    pista(c[2]); local a = add(C1); poner(a, c[3], true); render("c1_" .. c[1], a)
    pista(c[2]); local b
    if c[4] then b = add(C2); poner(b, c[3], false); render("c2_sola_" .. c[1], b); pista(c[2]) end   -- sin Nube Fase: cuanto cambia
    if c[4] then
      local f = add(FASE); set(f, "Cargar preset", 2)
      if c[4][1] ~= 300 or c[4][2] ~= 1000 or c[4][3] ~= 0.7 then set(f, "P1 Frecuencia (Hz)", c[4][1]); set(f, "P2 Frecuencia (Hz)", c[4][2]); set(f, "P1 Q", c[4][3]); set(f, "P2 Q", c[4][3]) end
    end
    b = add(C2); poner(b, c[3], false); render("c2_" .. c[1], b)
  end
  -- un proyecto con la 1.0 al que solo se le cambia el nombre del archivo: los ajustes deben quedar iguales
  pista("clip2_a.wav"); local a = add(C1)
  local v = {3.3, -4.4, 5.5, -1.5, 1, 77, 0, 300, 1000, 0.7, 0, 1, 0}
  for i, x in ipairs(v) do set(a, N[i], x) end
  local _, ch = reaper.GetTrackStateChunk(tr, "", false); local n; ch, n = ch:gsub("nube_clip%.jsfx", "nube_clip_2.jsfx"); reaper.SetTrackStateChunk(tr, ch, false)
  local mal = n == 0 and 1 or 0
  for i, x in ipairs(v) do if i < 7 or i > 10 then local y = reaper.TrackFX_GetParam(tr, 0, par(0, N[i])); if math.abs(x - y) > 1e-6 then mal = mal + 1; log("distinto", N[i], tostring(y)) end end end
  local _, nm = reaper.TrackFX_GetFXName(tr, 0, ""); log("chunk", nm, "MAL=" .. mal)
  reaper.Main_SaveProjectEx(0, OUT .. "/t.rpp", 0); log("done")
end
local ok, e = xpcall(run, debug.traceback); if not ok then log("ERROR", e, "done") end
