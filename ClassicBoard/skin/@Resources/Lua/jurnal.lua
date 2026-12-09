-- jurnal.lua - jurnal harian Classic Board
--
-- Overlay 1920x1050. Data disimpan di berkas yang sama dengan papan
-- (ClassicBoard.data.lua) supaya catatan lama tetap terbaca. Berkas ini
-- hanya memakai ASCII.

local layar
local D
local today
local jd
local inputMeasure
local dataPath
local calCells = {}

local editMode, editIndex
local lastKey, lastAt = nil, 0
local dirty = {}

local INK = '62,44,36,255'
local MUTE = '158,134,118,255'
local OUT = '196,184,172,255'
local WHITE = '255,255,255,255'

local FACE_TOP = 338
local FACE_SIZE = 54
local FACE_CENTERS = { 454, 564, 674, 784, 894 }
local FACE_LABEL_Y = 398
local GRAT_LINES = { 474, 516, 558 }
local GRAT_X = 452
local GRAT_W = 484
local STORY_X = 980
local STORY_Y = 254
local STORY_W = 516

local BULAN = {
  'Januari', 'Februari', 'Maret', 'April', 'Mei', 'Juni',
  'Juli', 'Agustus', 'September', 'Oktober', 'November', 'Desember',
}
local HARI = {
  'Minggu', 'Senin', 'Selasa', 'Rabu', 'Kamis', 'Jumat', 'Sabtu',
}
local BLN = {
  'Jan', 'Feb', 'Mar', 'Apr', 'Mei', 'Jun',
  'Jul', 'Agu', 'Sep', 'Okt', 'Nov', 'Des',
}

local RESERVED = {}
for word in ('and break do else elseif end false for function goto if in ' ..
  'local nil not or repeat return then true until while'):gmatch('%S+') do
  RESERVED[word] = true
end

local function quoteValue(v)
  return string.format('%q', v)
end

local function serialize(v, indent)
  local t = type(v)
  if t == 'nil' then
    return 'nil'
  elseif t == 'boolean' or t == 'number' then
    return tostring(v)
  elseif t == 'string' then
    return quoteValue(v)
  elseif t == 'table' then
    local padText = string.rep('  ', indent or 0)
    local out = { '{' }
    local n = 0
    for _ in pairs(v) do n = n + 1 end
    if n == 0 then return '{}' end
    local keys = {}
    for k in pairs(v) do keys[#keys + 1] = k end
    table.sort(keys, function(a, b)
      if type(a) ~= type(b) then return type(a) == 'number' end
      if type(a) == 'number' then return a < b end
      return tostring(a) < tostring(b)
    end)
    for _, k in ipairs(keys) do
      local val = v[k]
      local key
      if type(k) == 'string' and k:match('^[%a_][%w_]*$') and
         not RESERVED[k] then
        key = k
      else
        key = '[' .. serialize(k, 0) .. ']'
      end
      out[#out + 1] = padText .. '  ' .. key .. ' = ' ..
        serialize(val, (indent or 0) + 1) .. ','
    end
    out[#out + 1] = padText .. '}'
    return table.concat(out, '\n')
  end
  return 'nil'
end

local function settingsPath()
  local s = SKIN:GetVariable('SETTINGSPATH', '')
  if s == '' then
    s = (os.getenv('APPDATA') or '') .. '\\Rainmeter\\'
  end
  return s
end

local function loadData()
  local ok, data = false, nil
  local f = io.open(dataPath, 'r')
  if f then
    f:close()
    ok, data = pcall(dofile, dataPath)
  end
  if ok and type(data) == 'table' then return data end
  return { journal = {}, text = {}, monitor = 0 }
end

local function saveData(data)
  data = data or {}
  data.rev = (tonumber(data.rev) or 0) + 1
  local body = '-- Classic Board: data pengguna. ' ..
    'Jangan diedit saat Rainmeter berjalan.\nreturn ' ..
    serialize(data, 0) .. '\n'
  local f = io.open(dataPath, 'w')
  if not f then return false end
  f:write(body)
  f:close()
  return true
end

local function trim(s)
  return (tostring(s or ''):gsub('^%s+', ''):gsub('%s+$', ''))
end

local function safeText(s)
  s = tostring(s or '')
  s = s:gsub('"', "'")
  s = s:gsub('[\r\n]+', ' ')
  s = s:gsub('%[', '[\\x5B]'):gsub('%]', '[\\x5D]')
  s = s:gsub('#', '[\\x23]')
  return s
end

local function pad(n)
  return string.format('%02d', tonumber(n) or 0)
end

local function keyOf(d)
  return string.format('%04d-%02d-%02d', tonumber(d.year) or 1970,
    tonumber(d.month) or 1, tonumber(d.day) or 1)
end

local function parseKey(k)
  local y, m, d = tostring(k or ''):match('^(%d%d%d%d)%-(%d%d)%-(%d%d)$')
  y, m, d = tonumber(y), tonumber(m), tonumber(d)
  if not y or not m or not d then return nil end
  if m < 1 or m > 12 or d < 1 or d > 31 then return nil end
  local t = os.time({ year = y, month = m, day = d, hour = 12 })
  local dt = os.date('*t', t)
  if dt.year ~= y or dt.month ~= m or dt.day ~= d then return nil end
  return { year = y, month = m, day = d }
end

local function addDays(k, n)
  local d = parseKey(k)
  if not d then return k end
  local t = os.time({ year = d.year, month = d.month, day = d.day,
    hour = 12 }) + (tonumber(n) or 0) * 86400
  return keyOf(os.date('*t', t))
end

local function weekday(k)
  local d = parseKey(k)
  if not d then return 0 end
  local t = os.time({ year = d.year, month = d.month, day = d.day, hour = 12 })
  return tonumber(os.date('%w', t)) or 0
end

local function monthCells(year, month)
  local first = os.time({ year = year, month = month, day = 1, hour = 12 })
  local wd = tonumber(os.date('%w', first)) or 0
  local off = (wd + 6) % 7
  local cells = {}
  for i = 0, 41 do
    local t = os.time({ year = year, month = month, day = 1 - off + i,
      hour = 12 })
    local dt = os.date('*t', t)
    cells[#cells + 1] = {
      k = keyOf(dt),
      n = dt.day,
      out = (dt.month ~= month),
      wd = tonumber(os.date('%w', t)) or 0,
    }
  end
  return cells
end

local function normalizeEntry(v)
  if type(v) == 'string' then v = { t = v } end
  if type(v) ~= 'table' then
    return { mood = -1, g = { '', '', '' }, t = '' }
  end
  local mood = math.floor(tonumber(v.mood) or -1)
  if mood < 0 or mood > 4 then mood = -1 end
  local e = { mood = mood, g = {}, t = tostring(v.t or '') }
  if #e.t > 4000 then e.t = e.t:sub(1, 4000) end
  for i = 1, 3 do
    local s = tostring((v.g and v.g[i]) or '')
    if #s > 200 then s = s:sub(1, 200) end
    e.g[i] = s
  end
  return e
end

local function hasContent(e)
  if type(e) ~= 'table' then return false end
  if (tonumber(e.mood) or -1) >= 0 then return true end
  if trim(e.t or '') ~= '' then return true end
  for i = 1, 3 do
    if trim(e.g and e.g[i] or '') ~= '' then return true end
  end
  return false
end

local function dayEntry(k)
  return normalizeEntry(D.journal[k])
end

local function ensureEntry(k)
  local e = normalizeEntry(D.journal[k])
  D.journal[k] = e
  return e
end

local function setOpt(meter, opt, value)
  SKIN:Bang('!SetOption', meter, opt, tostring(value))
  dirty[meter] = true
end

local function setText(meter, text)
  SKIN:Bang('!SetOption', meter, 'Text', safeText(text))
  dirty[meter] = true
end

local function flush()
  for m in pairs(dirty) do
    SKIN:Bang('!UpdateMeter', m)
  end
  dirty = {}
  SKIN:Bang('!Redraw')
end

local function notifyBoard()
  SKIN:Bang('!CommandMeasure', 'Script', 'ReloadJournal()', 'ClassicBoard')
end

local function commitEntry(e)
  if hasContent(e) then
    D.journal[jd] = e
  else
    D.journal[jd] = nil
  end
  saveData(D)
  notifyBoard()
end

local function drawDate()
  local d = parseKey(jd)
  if not d then return end
  setText('MeterJDate', d.day .. ' ' .. BULAN[d.month])
  local wk = HARI[weekday(jd) + 1] .. ' - ' .. d.year
  if jd == today then
    wk = wk .. ' - hari ini'
  end
  setText('MeterJWeek', wk)
  setText('MeterJMH', BULAN[d.month] .. ' ' .. d.year)
end

local function drawMood()
  local e = dayEntry(jd)
  local selected = tonumber(e.mood) or -1
  for i = 1, 5 do
    local cx = FACE_CENTERS[i]
    local isSel = (selected == i - 1)
    local size = isSel and FACE_SIZE * 1.15 or FACE_SIZE
    setOpt('MeterJMood' .. i, 'X', cx - size / 2)
    setOpt('MeterJMood' .. i, 'Y', FACE_TOP - (size - FACE_SIZE) / 2)
    setOpt('MeterJMood' .. i, 'W', size)
    setOpt('MeterJMood' .. i, 'H', size)
    setOpt('MeterJMood' .. i, 'ImageAlpha', isSel and 255 or 150)
    setOpt('MeterJMoodLabel' .. i, 'FontColor', isSel and INK or MUTE)
  end
  if selected >= 0 and selected <= 4 then
    local cx = FACE_CENTERS[selected + 1]
    setOpt('MeterJMoodRing', 'X', cx - 31)
    setOpt('MeterJMoodRing', 'Y', FACE_TOP + FACE_SIZE / 2 - 31)
    setOpt('MeterJMoodRing', 'Hidden', 0)
  else
    setOpt('MeterJMoodRing', 'Hidden', 1)
  end
end

local function drawGrat()
  local e = dayEntry(jd)
  for i = 1, 3 do
    setText('MeterJGrat' .. i, e.g[i] or '')
  end
end

local function drawStory()
  local e = dayEntry(jd)
  local text = tostring(e.t or '')
  setText('MeterJStory', text)
  setOpt('MeterJStoryHint', 'Hidden', text ~= '' and 1 or 0)
  local n = 0
  for _ in text:gmatch('%S+') do n = n + 1 end
  setText('MeterJWordCount', n > 0 and (n .. ' kata') or '')
end

local function drawCal()
  local d = parseKey(jd)
  if not d then return end
  calCells = monthCells(d.year, d.month)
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
      setText('MeterJCalDay' .. i, '')
      setOpt('MeterJCalDot' .. i, 'Hidden', 1)
      setOpt('MeterJCalHit' .. i, 'Hidden', 1)
    else
      local sel = (c.k == jd)
      setOpt('MeterJCalBg' .. i, 'Hidden', sel and 0 or 1)
      setText('MeterJCalDay' .. i, tostring(c.n))
      local color = OUT
      if sel then
        color = WHITE
      elseif c.k == today then
        color = '224,91,75,255'
      elseif not c.out and c.k <= today then
        color = INK
      end
      setOpt('MeterJCalDay' .. i, 'FontColor', color)
      setOpt('MeterJCalDot' .. i, 'Hidden',
        (hasContent(D.journal[c.k]) and not sel) and 0 or 1)
      setOpt('MeterJCalHit' .. i, 'Hidden', c.k <= today and 0 or 1)
    end
  end
end

local function drawNext()
  local disabled = jd >= today
  setOpt('MeterJNextHit', 'Hidden', disabled and 1 or 0)
  setOpt('MeterJNextLabel', 'FontColor', disabled and MUTE or INK)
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
  dataPath = settingsPath() .. 'ClassicBoard.data.lua'
  D = loadData()
  inputMeasure = SKIN:GetMeasure('MeasureInput')
  today = keyOf(os.date('*t'))
  jd = today
  layar.applyCurrent(0, 0, tonumber(D.monitor) or 0)
  drawAll()
end

function Update()
  if not today then return end
  local t = keyOf(os.date('*t'))
  if t ~= today then
    if jd == today then jd = t end
    today = t
    drawAll()
  end
end

function PrevDay()
  jd = addDays(jd, -1)
  drawAll()
end

function NextDay()
  if jd < today then
    jd = addDays(jd, 1)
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
  if i < 0 or i > 4 then return end
  D = loadData()
  local e = ensureEntry(jd)
  local current = tonumber(e.mood) or -1
  e.mood = (current == i) and -1 or i
  commitEntry(e)
  drawMood()
  drawCal()
  drawNext()
  flush()
end

local function openInput(x, y, w, h, fontSize, defaultValue)
  SKIN:Bang('!SetOption', 'MeasureInput', 'X', tostring(x))
  SKIN:Bang('!SetOption', 'MeasureInput', 'Y', tostring(y))
  SKIN:Bang('!SetOption', 'MeasureInput', 'W', tostring(w))
  SKIN:Bang('!SetOption', 'MeasureInput', 'H', tostring(h))
  SKIN:Bang('!SetOption', 'MeasureInput', 'FontSize', tostring(fontSize))
  SKIN:Bang('!SetOption', 'MeasureInput', 'DefaultValue', safeText(defaultValue))
  SKIN:Bang('!CommandMeasure', 'MeasureInput', 'ExecuteBatch 1-2')
end

function OpenStory()
  D = loadData()
  local e = dayEntry(jd)
  editMode = 'story'
  editIndex = nil
  openInput(STORY_X, STORY_Y, STORY_W, 42, 14, e.t or '')
end

function OpenGrat(i)
  i = tonumber(i) or 0
  if i < 1 or i > 3 then return end
  D = loadData()
  local e = dayEntry(jd)
  editMode = 'grat'
  editIndex = i
  openInput(GRAT_X, GRAT_LINES[i] - 4, GRAT_W, 30, 13.5, e.g[i] or '')
end

function CommitInput()
  if not inputMeasure then return end
  local value = trim(inputMeasure:GetStringValue())
  local key = tostring(editMode) .. ':' .. tostring(editIndex) .. ':' .. value
  local now = os.time()
  if key == lastKey and now - lastAt <= 2 then return end
  lastKey, lastAt = key, now

  D = loadData()
  local e = ensureEntry(jd)
  if editMode == 'story' then
    e.t = value:sub(1, 4000)
  elseif editMode == 'grat' and editIndex then
    e.g[editIndex] = value:sub(1, 200)
  else
    return
  end
  commitEntry(e)
  editMode = nil
  editIndex = nil
  drawGrat()
  drawStory()
  drawCal()
  drawNext()
  flush()
end

function CancelInput()
  editMode = nil
  editIndex = nil
end

function CloseJournal()
  notifyBoard()
  SKIN:Bang('!DeactivateConfig', SKIN:GetVariable('CURRENTCONFIG'))
end
