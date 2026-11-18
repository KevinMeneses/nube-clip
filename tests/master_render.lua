-- Renderiza las dos copias del master de Nube baja que deja tests/master_prep.py (cada una en una pestaña nueva).
local OUT = debug.getinfo(1, "S").source:match("^@(.*)/[^/]*$") .. "/out"
local logf = io.open(OUT .. "/master_log.txt", "w")
for _, n in ipairs({"ref", "clip"}) do
  reaper.Main_OnCommand(40859, 0)
  reaper.Main_openProject("noprompt:" .. OUT .. "/_tmp_master_" .. n .. ".rpp")
  os.remove(OUT .. "/master_" .. n .. ".wav")
  reaper.GetSetProjectInfo(0, "RENDER_SETTINGS", 0, true)
  reaper.GetSetProjectInfo(0, "RENDER_BOUNDSFLAG", 1, true)
  reaper.GetSetProjectInfo_String(0, "RENDER_FILE", OUT, true)
  reaper.GetSetProjectInfo_String(0, "RENDER_PATTERN", "master_" .. n, true)
  local mt = reaper.GetMasterTrack(0); local names = {}
  for k = 0, reaper.TrackFX_GetCount(mt) - 1 do local _, s = reaper.TrackFX_GetFXName(mt, k, ""); names[#names + 1] = s end
  logf:write(n, ": ", table.concat(names, " > "), "\n"); logf:flush()
  reaper.Main_OnCommand(42230, 0)
  reaper.Main_SaveProjectEx(0, OUT .. "/_tmp_master_" .. n .. ".rpp", 0)
  reaper.Main_openProject("noprompt:" .. OUT .. "/_tmp_master_" .. n .. ".rpp")
  reaper.Main_OnCommand(40860, 0)
end
logf:write("done\n"); logf:close()
