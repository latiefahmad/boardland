-- jurnal.lua - jurnal harian Papan Kerja
local P
local layar
local D
local jd
local today
local inputMeasure
local calCells
local editMode
local editIndex
local dirty = {}
local lastKey, lastAt = nil, 0
local lastMonitor = 0
local lastSignature = ''

local INK = '42,29,20,255'
local MUTE = '122,106,92,255'
local OUT = '196,184,172,255'
local WHITE = '255,255,255,255'

local FACE_TOP = 372.0
local FACE_SIZE = 50.4
local FACE_PITCH = 64.8
local FACE_CX0 = 451.4
local MOOD_CY = FACE_TOP + FACE_SIZE / 2

local GRAT_LINES = { 526.5, 567.5, 608.5 }
local GRAT_X = 456.0
local GRAT_W = 460.0

local STORY_X = 991.0
local STORY_Y = 292.0
local STORY_W = 505.0

local function setOpt(meter, opt, value)
  SKIN:Bang('!SetOption', meter, opt, tostring(value))
  dirty[meter] = true
end

local function flush()
  for m in pairs(dirty) do
    SKIN:Bang('!UpdateMeter', m)
  end
  dirty = {}
  SKIN:Bang('!Redraw')
end

local function weekday(k)
  local d = P.parse(k)
  if not d then return 0 end
  local t = os.time({ year = d.year, month = d.month, day = d.day, hour = 12 })
  return tonumber(os.date('%w', t))
end

local function dayEntry(k)
  local e = D.journal[k]
  if type(e) ~= 'table' then
    return { mood = -1, g = { '', '', '' }, t = '' }
  end
  e.mood = tonumber(e.mood) or -1
  e.t = tostring(e.t or '')
  e.g = e.g or { '', '', '' }
  for i = 1, 3 do
    e.g[i] = tostring(e.g[i] or '')
  end
  return e
end

local function hasContent(e)
  if not e or type(e) ~= 'table' then return false end
  if (tonumber(e.mood) or -1) >= 0 then return true end
  if P.trim(tostring(e.t or '')) ~= '' then return true end
  local g = e.g or {}
  for i = 1, 3 do
    if P.trim(tostring(g[i] or '')) ~= '' then return true end
  end
  return false
end

local function hasEntry(k)
  return hasContent(D.journal[k])
end

local function commitEntry(e)
  if hasContent(e) then
    D.journal[jd] = e
  else
    D.journal[jd] = nil
  end
  P.save(D)
end

local function drawDate()
  local d = P.parse(jd)
  if not d then return end
  setOpt('MeterJDate', 'Text', P.safe(d.day .. ' ' .. P.BULAN[d.month]))
  local wk = P.HARI[weekday(jd) + 1] .. ' - ' .. d.year
  if jd == today then
    wk = wk .. ' - hari ini'
  end
  setOpt('MeterJWeek', 'Text', P.safe(wk))
  setOpt('MeterJMH', 'Text', P.safe(P.BULAN[d.month] .. ' ' .. d.year))
end

local function drawMood()
  local e = dayEntry(jd)
  local selected = tonumber(e.mood) or -1
  for i = 1, 5 do
    local cx = FACE_CX0 + (i - 1) * FACE_PITCH
    local isSel = (selected == i - 1)
    local size = isSel and FACE_SIZE * 1.15 or FACE_SIZE
    local y = FACE_TOP - (size - FACE_SIZE) / 2
    setOpt('MeterJMood' .. i, 'X', cx - size / 2)
    setOpt('MeterJMood' .. i, 'Y', y)
    setOpt('MeterJMood' .. i, 'W', size)
    setOpt('MeterJMood' .. i, 'H', size)
    setOpt('MeterJMood' .. i, 'ImageAlpha', isSel and 255 or 140)
    setOpt('MeterJMoodLabel' .. i, 'FontColor', isSel and INK or MUTE)
  end
  if selected >= 0 then
    local cx = FACE_CX0 + selected * FACE_PITCH
    setOpt('MeterJMoodRing', 'X', cx - 29.5)
    setOpt('MeterJMoodRing', 'Y', MOOD_CY - 29.5)
    setOpt('MeterJMoodRing', 'Hidden', 0)
  else
    setOpt('MeterJMoodRing', 'Hidden', 1)
  end
end

local function drawGrat()
  local e = dayEntry(jd)
  for i = 1, 3 do
    setOpt('MeterJGrat' .. i, 'Text', P.safe(e.g[i]))
  end
end

local function drawStory()
  local e = dayEntry(jd)
  local text = tostring(e.t or '')
  setOpt('MeterJStory', 'Text', P.safe(text))
  setOpt('MeterJStoryHint', 'Hidden', text ~= '' and 1 or 0)

  local n = 0
  for _ in text:gmatch('%S+') do n = n + 1 end
  setOpt('MeterJWordCount', 'Text', n > 0 and (n .. ' kata') or '')
end

local function drawCal()
  local d = P.parse(jd)
  if not d then return end
  calCells = P.monthCells(d.year, d.month)
  local rows = 5
  for i = 36, 42 do
    local c = calCells[i]
    if c and not c.out then rows = 6 end
  end

  for i = 1, 42 do
    local c = calCells[i]
    local show = c and i <= rows * 7
    if not show then
      setOpt('MeterJCalBg' .. i, 'Hidden', 1)
      setOpt('MeterJCalDay' .. i, 'Text', '')
      setOpt('MeterJCalDot' .. i, 'Hidden', 1)
      setOpt('MeterJCalHit' .. i, 'Hidden', 1)
    else
      local sel = (c.k == jd)
      setOpt('MeterJCalBg' .. i, 'Hidden', sel and 0 or 1)
      setOpt('MeterJCalDay' .. i, 'Text', tostring(c.n))
      local color = OUT
      if sel then
        color = WHITE
      elseif not c.out and c.k <= today then
        color = INK
      end
      setOpt('MeterJCalDay' .. i, 'FontColor', color)
      setOpt('MeterJCalDot' .. i, 'Hidden', (hasEntry(c.k) and not sel) and 0 or 1)
      setOpt('MeterJCalHit' .. i, 'Hidden', 0)
    end
  end
end

local function drawNext()
  setOpt('MeterJNextOff', 'Hidden', jd >= today and 0 or 1)
end

local function drawAll()
  drawDate()
  drawMood()
  drawGrat()
  drawStory()
  drawCal()
  drawNext()
  flush()
end

function Initialize()
  layar = dofile(SKIN:GetVariable('@') .. 'Lua\\layar.lua')
  P = dofile(SKIN:GetVariable('@') .. 'Lua\\papan.lua')
  inputMeasure = SKIN:GetMeasure('MeasureInput')
  D = P.load()
  lastMonitor = D.monitor or 0
  lastSignature = layar.signature()
  layar.applyCurrent(0, 0, lastMonitor)
  today = P.today()
  jd = today
  drawAll()
end

function Update()
  local mon = layar.savedMonitor()
  local sig = layar.signature()
  if (mon and mon ~= lastMonitor) or sig ~= lastSignature then
    if mon then
      D.monitor = mon
      lastMonitor = mon
    end
    lastSignature = sig
    layar.applyCurrent(0, 0, lastMonitor)
  end
  if not jd then return end
  local t = P.today()
  if t ~= today then
    today = t
    drawDate()
    drawCal()
    drawNext()
    flush()
  end
end

function PrevDay()
  jd = P.addDays(jd, -1)
  drawAll()
end

function NextDay()
  if jd < today then
    jd = P.addDays(jd, 1)
    if jd > today then jd = today end
    drawAll()
  end
end

function SelectJCal(i)
  local c = calCells and calCells[tonumber(i) or 0]
  if not c then return end
  if c.k > today then return end
  jd = c.k
  drawAll()
end

function SetMood(i)
  i = tonumber(i) or -1
  D = P.load()
  local e = dayEntry(jd)
  local current = tonumber(e.mood) or -1
  e.mood = (current == i) and -1 or i
  commitEntry(e)
  drawMood()
  drawCal()
  flush()
end

local function openInput(x, y, w, h, fontSize, defaultValue)
  SKIN:Bang('!SetOption', 'MeasureInput', 'X', tostring(x))
  SKIN:Bang('!SetOption', 'MeasureInput', 'Y', tostring(y))
  SKIN:Bang('!SetOption', 'MeasureInput', 'W', tostring(w))
  SKIN:Bang('!SetOption', 'MeasureInput', 'H', tostring(h))
  SKIN:Bang('!SetOption', 'MeasureInput', 'FontSize', tostring(fontSize))
  SKIN:Bang('!SetOption', 'MeasureInput', 'DefaultValue', P.safe(defaultValue))
  SKIN:Bang('!CommandMeasure', 'MeasureInput', 'ExecuteBatch 1-2')
end

function OpenStory()
  D = P.load()
  local e = dayEntry(jd)
  editMode = 'story'
  editIndex = nil
  openInput(STORY_X, STORY_Y, STORY_W, 40, 16.3, e.t or '')
end

function OpenGrat(i)
  i = tonumber(i) or 0
  if i < 0 or i > 2 then return end
  D = P.load()
  local e = dayEntry(jd)
  editMode = 'grat'
  editIndex = i + 1
  openInput(GRAT_X, GRAT_LINES[i + 1] - 34, GRAT_W, 30, 13.5, e.g[i + 1] or '')
end

function CommitInput()
  if not inputMeasure then return end
  local value = P.trim(inputMeasure:GetStringValue())
  local key = tostring(editMode) .. ':' .. tostring(editIndex) .. ':' .. value
  local now = os.time()
  if key == lastKey and now - lastAt <= 2 then return end
  lastKey, lastAt = key, now

  D = P.load()
  local e = dayEntry(jd)
  if editMode == 'story' then
    e.t = value
  elseif editMode == 'grat' then
    e.g[editIndex or 1] = value
  else
    return
  end
  commitEntry(e)
  editMode = nil
  editIndex = nil
  drawGrat()
  drawStory()
  drawCal()
  flush()
end

function CancelInput()
  editMode = nil
  editIndex = nil
end

function CloseJournal()
  SKIN:Bang('!DeactivateConfig', SKIN:GetVariable('CURRENTCONFIG'))
end
