-- kucing.lua - animasi hewan peliharaan di atas rak BluePastel
local layar
local MAX_X = 162
local WALK_STEP = 2
local RUN_STEP = 4
local IDLE_TICKS = 12       -- 12 x 167 ms = 2 detik berhenti
local RUN_TICKS = 9         -- 9 x 167 ms = 1,5 detik berlari kecil
local IDLE_FRAME_TICKS = 3  -- 3 x 167 ms per pose idle
local PETS = {
  kucing = true, rubah = true, bebek = true, capybara = true,
  ayam = true, hamster = true, domba = true,
}

local pet = 'kucing'
local catX, catDir, catState, catFrame, stateTicks = 0, 1, 'walk', 1, 0
local lastZoom = -1
local lastBX, lastBY = -1, -1
local fitTicks = 0
local monitor = 0
local lastSignature = ''

local function selectedPet()
  local ok, P = pcall(dofile, SKIN:GetVariable('@') .. 'Lua\\papan.lua')
  if not ok or type(P) ~= 'table' or type(P.load) ~= 'function' then
    return 'kucing'
  end
  local loaded, D = pcall(P.load)
  local chosen = loaded and type(D) == 'table' and D.pet or 'kucing'
  if not PETS[chosen] then chosen = 'kucing' end
  return chosen
end

local function setSprite()
  local side = catDir > 0 and 'kanan' or 'kiri'
  SKIN:Bang('!SetVariable', 'Sprite',
    pet .. '-' .. catState .. '-' .. catFrame .. '-' .. side)
end

function Initialize()
  pet = selectedPet()
  catX, catDir, catState, catFrame, stateTicks = 0, 1, 'walk', 1, 0
  SKIN:Bang('!SetVariable', 'Pet', pet)
  SKIN:Bang('!SetVariable', 'CatX', '0')
  setSprite()
  layar = dofile(SKIN:GetVariable('@') .. 'Lua\\layar.lua')
  monitor = layar.savedMonitor() or 0
  lastSignature = layar.signature()
  local m = layar.applyCurrent(180, 315, monitor)
  lastZoom, lastBX, lastBY = m.zoom, m.boardX, m.boardY
  fitTicks = 0
end

function Update()
  if catState == 'walk' then
    -- 2 px per 167 ms = 12 px/detik; pose berganti 6 fps.
    catX = catX + catDir * WALK_STEP
    catFrame = (catFrame % 4) + 1
    if catX >= MAX_X then
      catX = MAX_X
      catState, catFrame, stateTicks = 'idle', 1, 0
    elseif catX <= 0 then
      catX = 0
      catState, catFrame, stateTicks = 'idle', 1, 0
    end
  elseif catState == 'idle' then
    stateTicks = stateTicks + 1
    if stateTicks % IDLE_FRAME_TICKS == 0 then
      catFrame = (catFrame % 4) + 1
    end
    if stateTicks >= IDLE_TICKS then
      catDir = -catDir
      catState, catFrame, stateTicks = 'run', 1, 0
    end
  else
    -- Lari kecil 4 px per tick, lalu kembali berjalan.
    catX = catX + catDir * RUN_STEP
    catFrame = (catFrame % 4) + 1
    stateTicks = stateTicks + 1
    if catX >= MAX_X or catX <= 0 or stateTicks >= RUN_TICKS then
      if catX > MAX_X then catX = MAX_X end
      if catX < 0 then catX = 0 end
      catState, catFrame, stateTicks = 'walk', 1, 0
    end
  end

  SKIN:Bang('!SetVariable', 'CatX', tostring(math.floor(catX + 0.5)))
  setSprite()

  -- Kalau papan di-refresh atau resolusi berubah, pita hewan ikut
  -- menyesuaikan tanpa perlu dimuat ulang manual.
  fitTicks = fitTicks + 1
  if fitTicks >= 12 then
    fitTicks = 0
    local mon = layar.savedMonitor()
    local sig = layar.signature()
    local m = layar.metrics(mon or monitor)
    if (mon and mon ~= monitor) or sig ~= lastSignature
      or math.abs(m.zoom - lastZoom) > 0.001
      or math.abs(m.boardX - lastBX) > 0.5
      or math.abs(m.boardY - lastBY) > 0.5 then
      if mon then monitor = mon end
      m = layar.metrics(monitor)
      layar.applyCurrent(180, 315, monitor)
      lastZoom, lastBX, lastBY = m.zoom, m.boardX, m.boardY
    end
    lastSignature = sig
  end
end
