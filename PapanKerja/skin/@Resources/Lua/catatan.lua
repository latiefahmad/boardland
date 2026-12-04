-- catatan.lua - catatan tempel Papan Kerja
local P
local layar
local D
local note
local slot
local inputMeasure
local settleUntil = 0
local lastW, lastH, lastZoom = -1, -1, -1
local lastMonitor = 0
local lastSignature = ''

-- Warna catatan, sama dengan NC di desktop-peg.html.
local NC = {
  '255,226,122,255', -- #ffe27a
  '251,184,204,255', -- #fbb8cc
  '191,227,245,255', -- #bfe3f5
  '201,236,196,255', -- #c9ecc4
  '255,208,166,255', -- #ffd0a6
}

local INK = '42,29,20,255'
local MUTE = '122,106,92,255'

local function findNote()
  for _, n in ipairs(D.notes or {}) do
    if tonumber(n.slot) == slot then return n end
  end
  return nil
end

local function colorAt(i)
  i = tonumber(i) or 0
  return NC[(i % #NC) + 1]
end

local function setOpt(meter, opt, value)
  SKIN:Bang('!SetOption', meter, opt, tostring(value))
end

local function draw()
  if not note then return end
  local fill = colorAt(note.c)
  setOpt('MeterCard', 'Shape',
    'Rectangle 0,0,204,192,3.6 | Fill Color ' .. fill ..
    ' | StrokeWidth 3.6 | Stroke Color ' .. INK)
  setOpt('MeterSwatch', 'Shape',
    'Ellipse 10.8,10.8,10.8 | Fill Color ' .. colorAt((tonumber(note.c) or 0) + 1) ..
    ' | StrokeWidth 2.4 | Stroke Color ' .. INK)

  local text = tostring(note.t or '')
  if text == '' then
    setOpt('MeterText', 'Text', 'Tulis sesuatu.')
    setOpt('MeterText', 'FontColor', MUTE)
  else
    setOpt('MeterText', 'Text', P.safe(text))
    setOpt('MeterText', 'FontColor', INK)
  end
end

function Initialize()
  layar = dofile(SKIN:GetVariable('@') .. 'Lua\\layar.lua')
  P = dofile(SKIN:GetVariable('@') .. 'Lua\\papan.lua')
  inputMeasure = SKIN:GetMeasure('MeasureInput')
  slot = tonumber(SKIN:GetVariable('Slot')) or 1
  D = P.load()
  note = findNote()
  if not note then
    SKIN:Bang('!DeactivateConfig', SKIN:GetVariable('CURRENTCONFIG'))
    return
  end
  lastMonitor = D.monitor or 0
  lastSignature = layar.signature()
  local x = tonumber(note.x) or 0
  local y = tonumber(note.y) or 0
  local m = layar.applyCurrent(x, y - 14.4, lastMonitor)
  lastW, lastH, lastZoom = m.w, m.h, m.zoom
  settleUntil = os.time() + 2
  draw()
end

function Update()
  if not note then return end
  local mon = layar.savedMonitor()
  local sig = layar.signature()
  if (mon and mon ~= lastMonitor) or sig ~= lastSignature then
    if mon then
      D.monitor = mon
      lastMonitor = mon
    end
    lastSignature = sig
    local m = layar.applyCurrent(tonumber(note.x) or 0,
      (tonumber(note.y) or 14.4) - 14.4, lastMonitor)
    lastW, lastH, lastZoom = m.w, m.h, m.zoom
    settleUntil = os.time() + 2
    return
  end
  -- Kalau layar berubah, pindahkan catatan ke posisi papan yang baru.
  local m = layar.metrics(lastMonitor)
  if m.w ~= lastW or m.h ~= lastH or math.abs(m.zoom - lastZoom) > 0.001 then
    lastW, lastH, lastZoom = m.w, m.h, m.zoom
    layar.applyCurrent(tonumber(note.x) or 0, (tonumber(note.y) or 14.4) - 14.4, lastMonitor)
    settleUntil = os.time() + 2
    return
  end
  -- Beri waktu !Move selesai sebelum membaca posisi jendela.
  if os.time() < settleUntil then return end
  local wx, wy = SKIN:GetX(), SKIN:GetY()
  local bx, by = layar.toBoard(wx, wy, lastMonitor)
  local nx = math.max(0, math.min(1716, bx))
  local ny = math.max(14.4, math.min(880, by + 14.4))
  local ox = tonumber(note.x) or 0
  local oy = tonumber(note.y) or 0
  if math.abs(nx - ox) < 0.6 and math.abs(ny - oy) < 0.6 then
    return
  end
  D = P.load()
  note = findNote()
  if not note then return end
  note.x = nx
  note.y = ny
  note.sx = true
  P.save(D)
end

function EditNote()
  if not note then return end
  setOpt('MeasureInput', 'X', '12')
  setOpt('MeasureInput', 'Y', '54')
  setOpt('MeasureInput', 'W', '180')
  setOpt('MeasureInput', 'H', '98')
  setOpt('MeasureInput', 'FontSize', '13.5')
  setOpt('MeasureInput', 'DefaultValue', P.safe(note.t or ''))
  SKIN:Bang('!CommandMeasure', 'MeasureInput', 'ExecuteBatch 1-2')
end

function CommitInput()
  if not inputMeasure then return end
  local value = P.trim(inputMeasure:GetStringValue())
  D = P.load()
  note = findNote()
  if not note then return end
  note.t = value
  P.save(D)
  draw()
end

function CancelInput()
end

function CycleColor()
  D = P.load()
  note = findNote()
  if not note then return end
  note.c = ((tonumber(note.c) or 0) + 1) % #NC
  note.sx = true
  P.save(D)
  draw()
end

function DeleteNote()
  D = P.load()
  local kept = {}
  local removed = false
  for _, n in ipairs(D.notes or {}) do
    if not removed and tonumber(n.slot) == slot then
      removed = true
    else
      kept[#kept + 1] = n
    end
  end
  if removed then
    D.notes = kept
    P.save(D)
  end
  SKIN:Bang('!DeactivateConfig', SKIN:GetVariable('CURRENTCONFIG'))
end

function HoverClose(on)
  setOpt('MeterCloseX', 'FontColor', on and INK or MUTE)
  setOpt('MeterCloseCircle', 'Shape',
    'Ellipse 28,186.4,11.2 | Fill Color ' ..
    (on and '255,216,74,255' or '255,250,240,235') ..
    ' | StrokeWidth 2.4 | Stroke Color ' .. INK)
  SKIN:Bang('!UpdateMeter', 'MeterCloseX')
  SKIN:Bang('!UpdateMeter', 'MeterCloseCircle')
  SKIN:Bang('!Redraw')
end
