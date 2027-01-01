-- Prueba la interfaz de Nube Clip 2 con un mouse simulado (la copia de prueba lo lee de gmem). Lo corre tests/clip2_ui.sh.
local ROOT = debug.getinfo(1, "S").source:match("^@(.*)/[^/]*$"); local OUT = ROOT .. "/out"
local logf = io.open(OUT .. "/clip2_ui.txt", "w"); local function log(...) logf:write(table.concat({...}, " "), "\n"); logf:flush() end
reaper.gmem_attach("NubeClip2Prueba"); local tr, fx; local mal = 0
local function esp(s) local t = reaper.time_precise(); while reaper.time_precise() - t < s do coroutine.yield() end end
local function P(n) return (reaper.TrackFX_GetParam(tr, fx, n)) end
local function idx(n) for i = 0, reaper.TrackFX_GetNumParams(tr, fx) - 1 do local _, s = reaper.TrackFX_GetParamName(tr, fx, i, ""); if s:find(n, 1, true) == 1 then return i end end log("MAL falta el parametro", n) end
local function V(n) return P(idx(n)) end
local function ok(n, c, ...) log(c and "OK " or "MAL", n, ...); if not c then mal = mal + 1 end end
local function m(x, y, cap) reaper.gmem_write(1, x); reaper.gmem_write(2, y); reaper.gmem_write(3, cap or 0); esp(0.09) end
-- centro del ultimo control dibujado con ese id
local function donde(id, fx_, fy)
  local r; for i = 0, reaper.gmem_read(10) - 1 do local b = 100 + i * 5; if reaper.gmem_read(b + 4) == id then r = {reaper.gmem_read(b) + reaper.gmem_read(b + 2) * (fx_ or .5), reaper.gmem_read(b + 1) + reaper.gmem_read(b + 3) * (fy or .5)} end end
  if not r then ok("control " .. id .. " en pantalla", false); return 1, 1 end; return r[1], r[2]
end
local function clic(id, a, b) local x, y = donde(id, a, b); m(x, y); m(x, y, 1); m(x, y); esp(0.4) end
local function doble(id, a, b) local x, y = donde(id, a, b); m(x, y); m(x, y, 1); m(x, y); m(x, y, 1); m(x, y); esp(0.4) end
local function arrastra(id, dy, a, b, cap) local x, y = donde(id, a, b); m(x, y, cap); m(x, y, 1 + (cap or 0)); m(x, y + dy / 2, 1 + (cap or 0)); m(x, y + dy, 1 + (cap or 0)); m(x, y + dy); esp(0.4) end
local function rueda(id, n) local x, y = donde(id); m(x, y); reaper.gmem_write(4, n * 120); esp(0.2) end
local function foto(n) m(-10, -10); esp(1.2); local f = io.open(OUT .. "/foto_pide", "w"); f:write(n); f:close(); for _ = 1, 40 do esp(0.2); if not io.open(OUT .. "/foto_pide") then return end end end
local function run()
  esp(1.5); reaper.Main_OnCommand(40859, 0); reaper.SetMediaTrackInfo_Value(reaper.GetMasterTrack(0), "B_MUTE", 1)
  reaper.InsertTrackAtIndex(0, false); tr = reaper.GetTrack(0, 0); local s = reaper.PCM_Source_CreateFromFile(ROOT .. "/signals/clip2_a.wav"); local it = reaper.AddMediaItemToTrack(tr)
  reaper.SetMediaItemTake_Source(reaper.AddTakeToMediaItem(it), s); reaper.SetMediaItemInfo_Value(it, "D_LENGTH", 8)
  fx = reaper.TrackFX_AddByName(tr, "JS:Nube Clip 2 Dev/prueba.jsfx", false, -1); if fx < 0 then log("MAL no cargo") mal = 1 return end
  reaper.TrackFX_Show(tr, fx, 3); esp(2); ok("la ventana dibuja", reaper.gmem_read(11) > 10, reaper.gmem_read(11) .. " cuadros")
  local ids = {}; for i = 0, reaper.gmem_read(10) - 1 do ids[math.floor(reaper.gmem_read(100 + i * 5 + 4))] = true end
  ok("no quedan las perillas de la rotacion", not ids[6] and not ids[7] and not ids[8]); ok("esta el aviso de Nube Fase", ids[23])
  for id, c in pairs({[1] = {"Empuje", 0}, [2] = {"Techo", -1}, [3] = {"Rodilla", 6}, [4] = {"Salida", 0}, [5] = {"Corte de graves", 120}}) do
    local a = V(c[1]); arrastra(id, 30); local b = V(c[1]); arrastra(id, -50); local d = V(c[1]); rueda(id, -3); local e = V(c[1]); doble(id)
    ok("perilla " .. c[1] .. ": arrastrar, rueda y doble clic", b < a and d > b and e < d and math.abs(V(c[1]) - c[2]) < 1e-6, a, b, d, e, V(c[1]))
  end
  for id, n in pairs({[20] = "Oversampling", [21] = "Igual volumen", [22] = "Escuchar cambios"}) do local a = V(n); clic(id); local b = V(n); clic(id); ok("boton " .. n, a ~= b and V(n) == a) end
  clic(41); ok("Solo graves", V("Modo") == 1); reaper.SetEditCurPos(0, false, false); reaper.OnPlayButton(); esp(1.5)
  reaper.TrackFX_SetParam(tr, fx, idx("Cargar preset"), 9); esp(2); foto("graves"); clic(40); ok("Todo", V("Modo") == 0)
  local a = V("Empuje"); arrastra(100, -60, .5, .8); ok("arrastrar en la grafica sube el Empuje", V("Empuje") > a + 1, a, V("Empuje"))
  a = V("Techo"); arrastra(101, 40); ok("arrastrar la linea del techo", V("Techo") < a - 1, a, V("Techo")); doble(101); ok("doble clic en el techo = -1", V("Techo") == -1)
  reaper.gmem_write(12, 0); local antes = {}; for i = 0, 11 do antes[i] = P(i) end; clic(23); local igual = true; for i = 0, 9 do igual = igual and antes[i] == P(i) end; ok("clic en el aviso no cambia nada", igual)
  reaper.TrackFX_SetParam(tr, fx, idx("Cargar preset"), 1); esp(0.5); ok("preset 1", math.abs(V("Empuje") - 15.8) < 1e-6 and V("Rodilla") == 3 and V("Techo") == 0)
  reaper.SetEditCurPos(0, false, true); reaper.OnPlayButton(); esp(4); ok("medidor de recorte", V("Lectura: recorte") > 1, V("Lectura: recorte")); foto("todo"); reaper.OnStopButton()
end
local co = coroutine.create(run)
local function go()
  local b, e = coroutine.resume(co); if not b then log("MAL ERROR", tostring(e)); mal = mal + 1 end
  if coroutine.status(co) == "dead" then log("FALLAS:", mal); reaper.Main_SaveProjectEx(0, OUT .. "/t.rpp", 0); log("done") else reaper.defer(go) end
end
reaper.defer(go)
