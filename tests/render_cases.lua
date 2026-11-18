-- Carga Nube Clip (o la cadena de JSFX originales) en una pestaña nueva, renderiza cada caso y cierra la pestaña.
-- Uso: REAPER -nonewinst tests/render_cases.lua   (escribe tests/out/*.wav y tests/out/log.txt)
local ROOT = debug.getinfo(1, "S").source:match("^@(.*)/[^/]*$")
local OUT = ROOT .. "/out"
local FX = "JS:Nube Clip/nube_clip.jsfx"
local PRESET = 14
os.execute('mkdir -p "' .. OUT .. '"')
local logf = io.open(OUT .. "/log.txt", "w")
local function log(...) local t = {} for _, v in ipairs({...}) do t[#t+1] = tostring(v) end logf:write(table.concat(t, " "), "\n") logf:flush() end

local function with(a, b) local r = {} for k, v in pairs(a) do r[k] = v end for k, v in pairs(b or {}) do r[k] = v end return r end
-- JSFX originales (los que se usaron en Nube baja)
local SOFT, LOW, AP = "JS:Claude/claude_softclip.jsfx", "JS:Claude/claude_lowclip.jsfx", "JS:Claude/claude_allpass.jsfx"
local X1V = {[1] = 15.8, [2] = 0, [3] = 3, [7] = 1, [8] = 300, [9] = 1000, [10] = 0.7}

-- {nombre, señal, parámetros de Nube Clip}  o  {nombre, señal, nil, cadena = {{fx, {valores}, os}, ...}}
local CASES = {
  {"eq_soft_ref", "music.wav", nil, chain = {{SOFT, {6, -1, 6, 0}}}},
  {"eq_soft",     "music.wav", {[1] = 6, [2] = -1, [3] = 6, [11] = 0}},
  {"eq_x1v_ref",  "x1v_post.wav", nil, chain = {{AP, {300, 1000, 0.7, 15.8}}, {SOFT, {0, 0, 3, 0}}}},
  {"eq_x1v",      "x1v_post.wav", with(X1V, {[11] = 0})},
  {"eq_low_ref",  "music.wav", nil, chain = {{LOW, {120, 6, -12, 4, -2}}}},
  {"eq_low",      "music.wav", {[5] = 1, [6] = 120, [1] = 6, [2] = -12, [3] = 4, [4] = -2, [11] = 0}},
  -- la etapa X1v tal como estaba en el master: recorte con oversampling 4x de REAPER
  {"x1v_os_ref",  "x1v_post.wav", nil, chain = {{AP, {300, 1000, 0.7, 15.8}}, {SOFT, {0, 0, 3, 0}, 2}}},
  {"x1v_os",      "x1v_post.wav", {[PRESET] = 1}},
  {"null_os",     "s1k_m20.wav", {}},
  {"curve_k3",    "s100_m6.wav", {[1] = 6, [2] = -1, [3] = 3, [11] = 0}},
  {"hard",        "s100_m6.wav", {[2] = -6, [3] = 0, [11] = 0}},
  {"hard_os",     "s100_m6.wav", {[2] = -6, [3] = 0, [11] = 1}},
  {"alias_off",   "s7k_m6.wav", {[1] = 12, [2] = -6, [3] = 0, [11] = 0}},
  {"alias_os",    "s7k_m6.wav", {[1] = 12, [2] = -6, [3] = 0, [11] = 1}},
  {"low_mix",     "low_mix.wav", {[5] = 1, [6] = 120, [1] = 6, [2] = -12, [3] = 4}},
  {"flat_low",    "noise.wav", {[5] = 1, [2] = 0}},
  {"flat_rot",    "noise.wav", {[7] = 1, [2] = 0}},
  {"unity",       "s1k_m20.wav", {[1] = 10, [2] = 0, [12] = 1}},
  {"delta_below", "s1k_m20.wav", {[13] = 1}},
  {"delta_norm",  "music.wav", {[1] = 8, [2] = -1, [3] = 3}},
  {"delta",       "music.wav", {[1] = 8, [2] = -1, [3] = 3, [13] = 1}},
  {"latency",     "burst.wav", {[2] = 0, [3] = 3}},
  {"latency_off", "burst.wav", {[2] = 0, [3] = 3, [11] = 0}},
  {"drums_os",    "drums.wav", {[1] = 6, [2] = -1, [3] = 3}},
}
for p = 1, 21 do CASES[#CASES + 1] = {"preset" .. p, "music.wav", {[PRESET] = p}} end

reaper.Main_OnCommand(40859, 0) -- nueva pestaña
reaper.GetSetProjectInfo(0, "PROJECT_SRATE", 48000, true)
reaper.GetSetProjectInfo(0, "PROJECT_SRATE_USE", 1, true)
reaper.InsertTrackAtIndex(0, false); local tr = reaper.GetTrack(0, 0)
local item = reaper.AddMediaItemToTrack(tr)
local take = reaper.AddTakeToMediaItem(item)
reaper.SetMediaItemInfo_Value(item, "D_POSITION", 0)
-- solo algunos casos: tests/out/only.txt con patrones separados por comas (REAPER no ve las variables de la terminal)
local of = io.open(OUT .. "/only.txt"); local only = of and of:read("l") or nil; if of then of:close() end

for _, c in ipairs(CASES) do
  local name, src, params = c[1], c[2], c[3]
  local sel = not only
  if only then for pat in only:gmatch("[^,]+") do if name:find(pat) then sel = true end end end
  if sel then
    local s = reaper.PCM_Source_CreateFromFile(ROOT .. "/signals/" .. src)
    reaper.SetMediaItemTake_Source(take, s)
    reaper.SetMediaItemInfo_Value(item, "D_LENGTH", math.min(reaper.GetMediaSourceLength(s), 30))
    reaper.SetMediaItemInfo_Value(item, "D_FADEINLEN", 0); reaper.SetMediaItemInfo_Value(item, "D_FADEOUTLEN", 0)
    reaper.UpdateItemInProject(item)
    while reaper.TrackFX_GetCount(tr) > 0 do reaper.TrackFX_Delete(tr, 0) end
    local fx, info = -1, ""
    if c.chain then
      for _, f in ipairs(c.chain) do
        local k = reaper.TrackFX_AddByName(tr, f[1], false, -1)
        if k < 0 then log("ERROR no cargó", f[1]) break end
        for i, v in ipairs(f[2]) do reaper.TrackFX_SetParam(tr, k, i - 1, v) end
        if f[3] then
          reaper.TrackFX_SetNamedConfigParm(tr, k, "instance_oversample_shift", tostring(f[3]))
          local _, os_ = reaper.TrackFX_GetNamedConfigParm(tr, k, "instance_oversample_shift")
          info = info .. " OS=" .. tostring(os_)
        end
      end
    else
      fx = reaper.TrackFX_AddByName(tr, FX, false, -1)
      if fx < 0 then log("ERROR no cargó el FX") break end
      if params[PRESET] then reaper.TrackFX_SetParam(tr, fx, PRESET - 1, params[PRESET]) end
      for s_, v in pairs(params) do
        if s_ ~= PRESET then reaper.TrackFX_SetParam(tr, fx, s_ - 1, v) end
      end
    end
    local file = OUT .. "/" .. name .. ".wav"
    os.remove(file)
    reaper.GetSetProjectInfo(0, "RENDER_SETTINGS", 0, true)
    reaper.GetSetProjectInfo(0, "RENDER_BOUNDSFLAG", 1, true)
    reaper.GetSetProjectInfo(0, "RENDER_SRATE", 48000, true)
    reaper.GetSetProjectInfo(0, "RENDER_CHANNELS", 2, true)
    reaper.GetSetProjectInfo(0, "RENDER_TAILFLAG", 0, true)
    reaper.GetSetProjectInfo_String(0, "RENDER_FORMAT", "ZXZhdyAAAQ==", true)   -- wav float 32 (sin recorte en 0 dBFS)
    reaper.GetSetProjectInfo_String(0, "RENDER_FILE", OUT, true)
    reaper.GetSetProjectInfo_String(0, "RENDER_PATTERN", name, true)
    reaper.Main_OnCommand(42230, 0)
    if fx >= 0 then
      local vals = {}
      for k = 1, 13 do local _, v = reaper.TrackFX_GetFormattedParamValue(tr, fx, k - 1, ""); vals[#vals + 1] = v end
      info = table.concat(vals, " | ") .. string.format(" CLIPMAX=%.4f PCT=%.4f", reaper.TrackFX_GetParam(tr, fx, 14), reaper.TrackFX_GetParam(tr, fx, 15))
    end
    log("caso", name, info)
  end
end
reaper.Main_SaveProjectEx(0, OUT .. "/_tmp_test.rpp", 0)
reaper.Main_openProject("noprompt:" .. OUT .. "/_tmp_test.rpp")
reaper.Main_OnCommand(40860, 0) -- cerrar pestaña
log("done")
logf:close()
