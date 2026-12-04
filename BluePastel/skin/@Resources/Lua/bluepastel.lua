-- bluepastel.lua - logika papan utama BluePastel
local P
local layar

local D
local today
local selectedDate
local viewYear, viewMonth
local calCells = {}
local agendaPage = 0

local timerMode, timerLeft, timerEnd, timerRun
local lastTimerTick, lastTimerSave = 0, 0
local lastClockText = ''
local lastPlayIcon = ''
local lastGreeting = ''
local statusUntil = 0
local tick = 0

local appliedMonitor = 0
local monitorSignature = ''
local inputMeasure
local inputMode, inputRef = nil, nil

local pendingAgendaTime, pendingAgendaText = '', ''
local timePickerOpen = false
local pickHour, pickMinute = 12, 30

local MAX_TASKS = 7
local MAX_NOTES = 8
local HABITS

-- Tata letak kanvas 1920x1080, mengikuti panel pada wallpaper.
local TASK_X_CHECK = 769
local TASK_X_TEXT = 808
local TASK_X_DEL = 1082
local TASK_Y0 = 423
local TASK_RH = 47
local TASK_BAR_W = 340

local CAL_X0, CAL_Y0 = 1510.0, 135.0
local CAL_DX, CAL_DY = 47.0, 26.5

local AG_TOP, AG_RH = 330, 20
local AG_ROWS = 2

local NOTE_X = { 72, 202, 332, 462, 72, 202, 332, 462 }
local NOTE_Y = { 718, 718, 718, 718, 833, 833, 833, 833 }
local NOTE_W, NOTE_H = 120, 95

local MODE = {
  fokus = { label = 'fokus' },
  istirahat = { label = 'rehat' },
  panjang = { label = 'rehat lama' },
}

local INK = '58,42,92,255'
local MUTE = '150,132,180,255'
local PURPLE = '124,92,224,255'
local LAV = '196,178,240,255'
local WHITE = '255,253,250,255'
local RED = '214,90,106,255'
local BLUE = '150,205,245,220'
local PALE = '232,223,255,255'
local FOCUS_ON = '73,35,162,255'

-----------------------------------------------------------------------
-- utilitas tampilan
-----------------------------------------------------------------------
local function setText(meter, text)
  SKIN:Bang('!SetOption', meter, 'Text', P.safe(text))
  SKIN:Bang('!UpdateMeter', meter)
end

local function setOpt(meter, opt, value)
  local v = tostring(value):gsub('"', '')
  SKIN:Bang('!SetOption', meter, opt, v)
  if meter ~= 'MeasureInput' then
    SKIN:Bang('!UpdateMeter', meter)
  end
end

local function show(meter, on)
  setOpt(meter, 'Hidden', on and '0' or '1')
end

local function redraw()
  SKIN:Bang('!Redraw')
end

local function status(msg, seconds, errorColor)
  statusUntil = os.time() + (seconds or 3)
  setText('MeterStatus', msg)
  setOpt('MeterStatus', 'FontColor', errorColor and RED or MUTE)
  redraw()
end

local function refreshGreeting()
  local g = P.greetOf(D)
  local text = P.greeting(D)
  if g.name ~= '' then
    -- Sapaan tetap huruf kecil mengikuti gaya papan, tetapi nama
    -- orang dipertahankan kapitalisasinya.
    local base = text:sub(1, #text - #g.name - 2)
    text = base:lower() .. ', ' .. g.name
  else
    text = text:lower()
  end
  if text ~= lastGreeting then
    lastGreeting = text
    setText('MeterGreeting', text)
    redraw()
  end
end

local function updateClock()
  local clock = os.date('%H:%M')
  if clock ~= lastClockText then
    lastClockText = clock
    setText('MeterClock', clock)
  end
  setText('MeterDate', P.fullDate(today))
  refreshGreeting()
  redraw()
end

local function clamp(n, lo, hi)
  n = tonumber(n) or lo
  if n < lo then return lo end
  if n > hi then return hi end
  return n
end

local function taskTop(i)
  return TASK_Y0 + (tonumber(i) - 1) * TASK_RH
end

local function noteBySlot(slot)
  for _, n in ipairs(D.notes) do
    if tonumber(n.slot) == tonumber(slot) then return n end
  end
  return nil
end

local function hasAgenda(k)
  for _, a in ipairs(D.agenda) do
    if a.d == k then return true end
  end
  return false
end

local function agendaFor(k)
  local out = {}
  for _, a in ipairs(D.agenda) do
    if a.d == k then out[#out + 1] = a end
  end
  table.sort(out, function(a, b)
    local ta = tostring(a.tm or '')
    local tb = tostring(b.tm or '')
    if ta == '' and tb ~= '' then return false end
    if tb == '' and ta ~= '' then return true end
    if ta ~= tb then return ta < tb end
    return tostring(a.t) < tostring(b.t)
  end)
  return out
end

-----------------------------------------------------------------------
-- simpan
-----------------------------------------------------------------------
local function saveBoard(silent)
  local fresh = P.load()
  fresh.todos = D.todos
  fresh.agenda = D.agenda
  fresh.notes = D.notes
  fresh.verse = D.verse
  fresh.water = D.water
  fresh.habits = D.habits
  fresh.habitNames = D.habitNames
  fresh.pomo = D.pomo
  fresh.fsec = D.fsec
  fresh.selectedDate = selectedDate
  fresh.timer = {
    mode = timerMode,
    left = math.max(0, math.floor(timerLeft)),
    run = timerRun and true or false,
    endAt = timerEnd or 0,
  }
  D = fresh
  P.save(D)
  if not silent then status('tersimpan', 2) end
end

local function saveSettingsFromBoard()
  local fresh = P.load()
  fresh.greet = D.greet
  fresh.pet = D.pet
  fresh.monitor = D.monitor
  fresh.focusMin = D.focusMin
  fresh.waterGoal = D.waterGoal
  fresh.ui = D.ui
  P.save(fresh)
  D = fresh
end

-----------------------------------------------------------------------
-- input
-----------------------------------------------------------------------
local function openInput(mode, ref, x, y, w, h, font, size, value)
  inputMode, inputRef = mode, ref
  setOpt('MeasureInput', 'X', x)
  setOpt('MeasureInput', 'Y', y)
  setOpt('MeasureInput', 'W', w)
  setOpt('MeasureInput', 'H', h)
  setOpt('MeasureInput', 'FontFace', font)
  setOpt('MeasureInput', 'FontSize', size)
  setOpt('MeasureInput', 'DefaultValue', P.safe(value or ''))
  SKIN:Bang('!CommandMeasure', 'MeasureInput', 'ExecuteBatch 1-2')
end

function CancelInput()
  inputMode, inputRef = nil, nil
  status('dibatalkan', 2)
end

function CommitInput()
  if not inputMeasure then return end
  local raw = inputMeasure:GetStringValue()
  local v = P.trim(raw)
  local mode, ref = inputMode, inputRef
  inputMode, inputRef = nil, nil

  if mode == 'task_add' then
    if v == '' then return end
    if #D.todos >= MAX_TASKS then status('daftar tugas penuh', 3, true) return end
    D.todos[#D.todos + 1] = { id = P.uid(), t = v, done = false, dd = '' }
    saveBoard(true)
    drawTasks()
    status('tugas ditambahkan', 2)
  elseif mode == 'task_edit' then
    local t = D.todos[tonumber(ref) or 0]
    if not t then return end
    if v == '' then
      status('tugas tidak boleh kosong', 3, true)
      return
    end
    t.t = v
    saveBoard(true)
    drawTasks()
    status('tugas disimpan', 2)
  elseif mode == 'verse_text' then
    local oldText = D.verse.text or ''
    local oldRef = D.verse.ref or ''
    if v ~= '' and oldText ~= '' and v ~= oldText then
      table.insert(D.verse.history, 1, { text = oldText, ref = oldRef, when = os.time() })
      while #D.verse.history > 20 do table.remove(D.verse.history) end
    end
    D.verse.text = v
    if v == '' then D.verse.ref = '' end
    saveBoard(true)
    drawVerse()
    status('kata-kata disimpan', 2)
  elseif mode == 'verse_ref' then
    D.verse.ref = v
    saveBoard(true)
    drawVerse()
    status('sumber disimpan', 2)
  elseif mode == 'note_edit' then
    local n = noteBySlot(ref)
    if not n then return end
    n.t = v
    saveBoard(true)
    drawNotes()
    status('catatan disimpan', 2)
  elseif mode == 'habit_name' then
    local i = tonumber(ref) or 0
    if not HABITS[i] then return end
    if v == '' then
      status('nama kebiasaan tidak boleh kosong', 3, true)
      return
    end
    D.habitNames[i] = P.titleCase(v)
    saveBoard(true)
    drawHabits()
    status('nama kebiasaan disimpan', 2)
  elseif mode == 'agenda_text' then
    pendingAgendaText = v
    drawAgenda()
    status('judul agenda disiapkan', 2)
  elseif mode == 'agenda_edit' then
    local found
    for _, a in ipairs(D.agenda) do
      if a.id == ref then found = a break end
    end
    if not found then return end
    if v == '' then
      status('judul agenda tidak boleh kosong', 3, true)
      return
    end
    found.t = v
    saveBoard(true)
    drawAgenda()
    status('agenda disimpan', 2)
  end
end

-----------------------------------------------------------------------
-- kata-kata
-----------------------------------------------------------------------
function drawVerse()
  local text = D.verse.text or ''
  if text == '' then
    setText('MeterVerseText', 'tulis kata-kata hari ini')
    setOpt('MeterVerseText', 'FontColor', LAV)
  else
    setText('MeterVerseText', text)
    setOpt('MeterVerseText', 'FontColor', INK)
  end
  local ref = D.verse.ref or ''
  if ref == '' then
    setText('MeterVerseRef', 'klik untuk menulis sumber')
    setOpt('MeterVerseRef', 'FontColor', LAV)
  else
    setText('MeterVerseRef', ref)
    setOpt('MeterVerseRef', 'FontColor', MUTE)
  end
  redraw()
end

function EditVerseText()
  openInput('verse_text', nil, 770, 120, 332, 96, 'Fredoka', 11.5, D.verse.text or '')
  status('ketik kata-kata, lalu tekan Enter', 4)
end

function EditVerseRef()
  openInput('verse_ref', nil, 760, 220, 250, 24, 'Fredoka', 10, D.verse.ref or '')
  status('ketik sumber, lalu tekan Enter', 4)
end

function HistoryVerse()
  local h = D.verse.history or {}
  if #h == 0 then
    status('belum ada riwayat kata-kata', 3)
    return
  end
  local cur = { text = D.verse.text or '', ref = D.verse.ref or '', when = os.time() }
  local prev = table.remove(h, 1)
  table.insert(h, cur)
  D.verse.text = prev.text or ''
  D.verse.ref = prev.ref or ''
  D.verse.history = h
  saveBoard(true)
  drawVerse()
  status('menampilkan riwayat kata-kata', 2)
end

-----------------------------------------------------------------------
-- tugas
-----------------------------------------------------------------------
function drawTasks()
  local total = #D.todos
  local done = 0
  for i = 1, math.min(total, MAX_TASKS) do
    if D.todos[i].done then done = done + 1 end
  end
  if total == 0 then
    setText('MeterTaskCount', 'belum ada tugas')
  else
    setText('MeterTaskCount', done .. ' dari ' .. math.min(total, MAX_TASKS) .. ' selesai')
  end

  local pct = total > 0 and (done / math.min(total, MAX_TASKS)) or 0
  if done > 0 then
    local w = math.max(14, math.floor(TASK_BAR_W * pct + 0.5))
    show('MeterTaskBarFill', true)
    setOpt('MeterTaskBarFill', 'Shape',
      'Rectangle 0,0,' .. w .. ',10,5 | Fill Color ' .. PURPLE .. ' | StrokeWidth 0')
  else
    show('MeterTaskBarFill', false)
  end

  for i = 1, MAX_TASKS do
    local t = D.todos[i]
    local has = t ~= nil
    show('MeterTaskCheckBg' .. i, has)
    show('MeterTaskCheck' .. i, has and t.done)
    show('MeterTaskText' .. i, has)
    show('MeterTaskDel' .. i, has)
    show('MeterTaskDelHit' .. i, has)
    show('MeterTaskHit' .. i, has)
    if i < MAX_TASKS then show('MeterTaskLine' .. i, has and i < total) end
    if has then
      local fill = t.done and PURPLE or WHITE
      setOpt('MeterTaskCheckBg' .. i, 'Shape',
        'Rectangle 0,0,30,28,7 | Fill Color ' .. fill ..
        ' | StrokeWidth 2 | Stroke Color ' .. LAV)
      setText('MeterTaskText' .. i, t.t)
      setOpt('MeterTaskText' .. i, 'FontColor', t.done and MUTE or INK)
      setOpt('MeterTaskText' .. i, 'FontStrikeout', t.done and '1' or '0')
    end
  end
  redraw()
end

function ToggleTask(i)
  i = tonumber(i) or 0
  local t = D.todos[i]
  if not t then return end
  t.done = not t.done
  t.dd = t.done and today or ''
  saveBoard(true)
  drawTasks()
  drawStats()
  status(t.done and 'tugas selesai' or 'tugas dibuka lagi', 2)
end

function EditTask(i)
  i = tonumber(i) or 0
  local t = D.todos[i]
  if not t then return end
  openInput('task_edit', i, TASK_X_TEXT - 2, taskTop(i) + 3, 264, 40, 'Fredoka', 10.5, t.t)
  status('ubah tugas, lalu tekan Enter', 4)
end

function DeleteTask(i)
  i = tonumber(i) or 0
  if not D.todos[i] then return end
  table.remove(D.todos, i)
  saveBoard(true)
  drawTasks()
  drawStats()
  status('tugas dihapus', 2)
end

function AddTask()
  if #D.todos >= MAX_TASKS then
    status('daftar tugas penuh', 3, true)
    return
  end
  openInput('task_add', nil, 778, 924, 272, 30, 'Fredoka', 10.5, '')
  status('ketik tugas baru, lalu tekan Enter', 4)
end

-----------------------------------------------------------------------
-- air & self-care
-----------------------------------------------------------------------
local function waterCount()
  return clamp(D.water[today] or 0, 0, 8)
end

function drawWater()
  local n = waterCount()
  setText('MeterWaterCount', n .. ' dari 8 gelas air')
  for i = 1, 8 do
    show('MeterWaterFill' .. i, i <= n)
  end
  redraw()
end

function ToggleWater(i)
  i = clamp(tonumber(i) or 0, 0, 8)
  local cur = waterCount()
  local want = (i == cur) and (i - 1) or i
  D.water[today] = clamp(want, 0, 8)
  saveBoard(true)
  drawWater()
  drawBottle()
  status(D.water[today] .. ' gelas air hari ini', 2)
end

HABITS = {
  { key = 'h1' },
  { key = 'h2' },
  { key = 'h3' },
  { key = 'h4' },
}

local function habitTable()
  D.habits[today] = D.habits[today] or {}
  return D.habits[today]
end

function drawHabits()
  local h = habitTable()
  for i, item in ipairs(HABITS) do
    local on = h[item.key] and true or false
    setOpt('MeterHabitBg' .. i, 'Shape',
      'Rectangle 0,0,26,25,6 | Fill Color ' .. (on and PURPLE or WHITE) ..
      ' | StrokeWidth 2 | Stroke Color ' .. LAV)
    show('MeterHabitCheck' .. i, on)
    setText('MeterHabitText' .. i, D.habitNames[i] or ('Kebiasaan ' .. i))
    setOpt('MeterHabitText' .. i, 'FontColor', on and MUTE or INK)
  end
  redraw()
end

function ToggleHabit(i)
  i = tonumber(i) or 0
  local item = HABITS[i]
  if not item then return end
  local h = habitTable()
  h[item.key] = not h[item.key]
  saveBoard(true)
  drawHabits()
  local label = D.habitNames[i] or ('Kebiasaan ' .. i)
  status(label .. (h[item.key] and ' selesai' or ' dibuka lagi'), 2)
end

function EditHabit(i)
  i = tonumber(i) or 0
  if not HABITS[i] then return end
  local y = 540 + (i - 1) * 39
  openInput('habit_name', i, 1200, y - 4, 200, 28, 'Fredoka', 10.5,
    D.habitNames[i] or '')
  status('ubah nama kebiasaan, lalu tekan Enter', 4)
end

-----------------------------------------------------------------------
-- kalender & agenda
-----------------------------------------------------------------------
function drawCalendar()
  setText('MeterCalTitle', P.BULAN[viewMonth] .. ' ' .. viewYear)
  calCells = P.monthCells(viewYear, viewMonth)
  local selIndex = nil
  for i = 1, 42 do
    local c = calCells[i]
    local day = c and c.n or ''
    setText('MeterCalDay' .. i, day)
    if c then
      local color = INK
      if c.out then color = LAV end
      if c.wd == 0 or c.wd == 6 then color = RED end
      if c.k == today then color = PURPLE end
      if c.k == selectedDate then color = WHITE end
      setOpt('MeterCalDay' .. i, 'FontColor', color)
      show('MeterCalDay' .. i, true)
      show('MeterCalHit' .. i, true)
      if hasAgenda(c.k) then
        show('MeterCalDot' .. i, true)
        setOpt('MeterCalDot' .. i, 'Shape',
          'Ellipse 2.5,2.5,2.5 | Fill Color ' ..
          (c.k == selectedDate and WHITE or PURPLE) .. ' | StrokeWidth 0')
      else
        show('MeterCalDot' .. i, false)
      end
      if c.k == selectedDate then selIndex = i end
    else
      show('MeterCalDay' .. i, false)
      show('MeterCalDot' .. i, false)
      show('MeterCalHit' .. i, false)
    end
  end
  if selIndex then
    local c = calCells[selIndex]
    local col = (selIndex - 1) % 7
    local row = math.floor((selIndex - 1) / 7)
    local cx = CAL_X0 + col * CAL_DX
    local cy = CAL_Y0 + row * CAL_DY
    setOpt('MeterCalSel', 'X', math.floor(cx - 14 + 0.5))
    setOpt('MeterCalSel', 'Y', math.floor(cy - 14 + 0.5))
    show('MeterCalSel', true)
  else
    show('MeterCalSel', false)
  end
  redraw()
end

function drawAgenda()
  local list = agendaFor(selectedDate)
  local pages = math.max(1, math.ceil(#list / AG_ROWS))
  if agendaPage >= pages then agendaPage = pages - 1 end
  if agendaPage < 0 then agendaPage = 0 end
  for i = 1, AG_ROWS do
    local a = list[agendaPage * AG_ROWS + i]
    if a then
      local tm = a.tm ~= '' and (a.tm .. '  ') or ''
      setText('MeterAgendaText' .. i, tm .. a.t)
      show('MeterAgendaText' .. i, true)
      show('MeterAgendaDel' .. i, true)
      show('MeterAgendaDelHit' .. i, true)
      show('MeterAgendaHit' .. i, true)
    else
      show('MeterAgendaText' .. i, false)
      show('MeterAgendaDel' .. i, false)
      show('MeterAgendaDelHit' .. i, false)
      show('MeterAgendaHit' .. i, false)
    end
  end
  show('MeterAgendaEmpty', #list == 0)
  if pages > 1 then
    setText('MeterAgendaPage', (agendaPage + 1) .. '/' .. pages .. ' >')
  else
    setText('MeterAgendaPage', '')
  end
  if pendingAgendaTime == '' then
    setText('MeterAgendaTimeText', 'pilih jam')
    setOpt('MeterAgendaTimeText', 'FontColor', LAV)
  else
    setText('MeterAgendaTimeText', pendingAgendaTime)
    setOpt('MeterAgendaTimeText', 'FontColor', INK)
  end
  if pendingAgendaText == '' then
    setText('MeterAgendaTextInput', 'tambah agenda...')
    setOpt('MeterAgendaTextInput', 'FontColor', LAV)
  else
    setText('MeterAgendaTextInput', pendingAgendaText)
    setOpt('MeterAgendaTextInput', 'FontColor', INK)
  end
  redraw()
end

function SelectDay(i)
  i = tonumber(i) or 0
  local c = calCells[i]
  if not c then return end
  selectedDate = c.k
  agendaPage = 0
  local d = P.parse(selectedDate)
  if d then
    viewYear, viewMonth = d.year, d.month
  end
  saveBoard(true)
  drawCalendar()
  drawAgenda()
  status('tanggal dipilih: ' .. P.longDate(selectedDate), 2)
end

function PrevMonth()
  viewMonth = viewMonth - 1
  if viewMonth < 1 then viewMonth = 12; viewYear = viewYear - 1 end
  drawCalendar()
  drawAgenda()
end

function NextMonth()
  viewMonth = viewMonth + 1
  if viewMonth > 12 then viewMonth = 1; viewYear = viewYear + 1 end
  drawCalendar()
  drawAgenda()
end

local function drawTimePicker()
  setText('MeterTimePreview', string.format('%02d:%02d', pickHour, pickMinute))
  for h = 0, 23 do
    local on = (h == pickHour)
    setOpt('MeterTimeHourBg' .. h, 'Shape',
      'Rectangle 0,0,37,28,7 | Fill Color ' .. (on and PALE or WHITE) ..
      ' | StrokeWidth 0')
    setOpt('MeterTimeHourText' .. h, 'FontColor', on and PURPLE or INK)
  end
  for i = 0, 11 do
    local m = i * 5
    local on = (m == pickMinute)
    setOpt('MeterTimeMinBg' .. i, 'Shape',
      'Rectangle 0,0,37,28,7 | Fill Color ' .. (on and PALE or WHITE) ..
      ' | StrokeWidth 0')
    setOpt('MeterTimeMinText' .. i, 'FontColor', on and PURPLE or INK)
  end
  redraw()
end

local function setTimePicker(on)
  timePickerOpen = on and true or false
  SKIN:Bang(on and '!ShowMeterGroup' or '!HideMeterGroup', 'TimePicker')
  SKIN:Bang('!UpdateMeterGroup', 'TimePicker')
  redraw()
end

function OpenTimePicker()
  local hh, mm = tostring(pendingAgendaTime or ''):match('^(%d%d):(%d%d)$')
  local h, m = tonumber(hh), tonumber(mm)
  if not h or h > 23 or not m or m > 59 then h, m = 12, 30 end
  pickHour = h
  pickMinute = math.floor(m / 5 + 0.5) * 5
  if pickMinute > 55 then pickMinute = 55 end
  drawTimePicker()
  setTimePicker(true)
  status('pilih jam lalu menit', 3)
end

function PickHour(h)
  h = tonumber(h) or -1
  if h < 0 or h > 23 then return end
  pickHour = h
  drawTimePicker()
end

function PickMinute(m)
  m = tonumber(m) or -1
  if m < 0 or m > 55 then return end
  pickMinute = m - (m % 5)
  drawTimePicker()
end

function ConfirmTime()
  pendingAgendaTime = string.format('%02d:%02d', pickHour, pickMinute)
  setTimePicker(false)
  drawAgenda()
  status('jam agenda: ' .. pendingAgendaTime, 2)
end

function CloseTimePicker()
  if not timePickerOpen then return end
  setTimePicker(false)
  status('jam tidak diubah', 2)
end

function EditAgendaTime()
  OpenTimePicker()
end

function EditAgendaText()
  if timePickerOpen then setTimePicker(false) end
  openInput('agenda_text', nil, 1598, 382, 190, 27, 'Fredoka', 10, pendingAgendaText)
  status('ketik judul agenda, lalu tekan Enter', 4)
end

function NextAgendaPage()
  local list = agendaFor(selectedDate)
  local pages = math.max(1, math.ceil(#list / AG_ROWS))
  agendaPage = (agendaPage + 1) % pages
  drawAgenda()
end

function AddAgenda()
  if timePickerOpen then setTimePicker(false) end
  if selectedDate < today then
    status('tanggal sudah lewat', 3, true)
    return
  end
  if P.trim(pendingAgendaText) == '' then
    status('tulis judul agenda dulu', 3, true)
    return
  end
  local baru = {
    id = P.uid(),
    d = selectedDate,
    tm = pendingAgendaTime,
    t = pendingAgendaText,
  }
  table.insert(D.agenda, baru)
  pendingAgendaTime, pendingAgendaText = '', ''
  for idx, a in ipairs(agendaFor(selectedDate)) do
    if a.id == baru.id then
      agendaPage = math.floor((idx - 1) / AG_ROWS)
      break
    end
  end
  saveBoard(true)
  drawCalendar()
  drawAgenda()
  status('agenda ditambahkan', 2)
end

function EditAgenda(i)
  i = tonumber(i) or 0
  local list = agendaFor(selectedDate)
  local a = list[agendaPage * AG_ROWS + i]
  if not a then return end
  openInput('agenda_edit', a.id, 1500, AG_TOP + (i - 1) * AG_RH - 2, 286, 19,
    'Fredoka', 9.2, a.t)
  status('ubah agenda, lalu tekan Enter', 4)
end

function DeleteAgenda(i)
  i = tonumber(i) or 0
  local list = agendaFor(selectedDate)
  local a = list[agendaPage * AG_ROWS + i]
  if not a then return end
  for k, item in ipairs(D.agenda) do
    if item.id == a.id then table.remove(D.agenda, k) break end
  end
  saveBoard(true)
  drawCalendar()
  drawAgenda()
  status('agenda dihapus', 2)
end

-----------------------------------------------------------------------
-- timer fokus
-----------------------------------------------------------------------
local function duration(mode)
  if mode == 'fokus' then return clamp(D.focusMin, 5, 180) * 60 end
  if mode == 'panjang' then return 15 * 60 end
  return 5 * 60
end

local function fmtTime(sec)
  sec = math.max(0, math.floor(sec))
  return string.format('%02d:%02d', math.floor(sec / 60), sec % 60)
end

function drawTimer()
  setText('MeterFocusTime', fmtTime(timerLeft))
  local labels = {
    'fokus ' .. clamp(D.focusMin, 5, 180) .. 'm',
    'rehat 5m',
    'rehat lama 15m',
  }
  local keys = { 'fokus', 'istirahat', 'panjang' }
  local widths = { 106, 105, 106 }
  for i = 1, 3 do
    local on = (timerMode == keys[i])
    setOpt('MeterModeBg' .. i, 'Shape',
      'Rectangle 0,0,' .. widths[i] .. ',40,10 | Fill Color ' ..
      (on and FOCUS_ON or WHITE) .. ' | StrokeWidth 0')
    setText('MeterModeText' .. i, labels[i])
    setOpt('MeterModeText' .. i, 'FontColor', on and WHITE or INK)
  end
  local icon = timerRun and 'pause' or 'play'
  if icon ~= lastPlayIcon then
    lastPlayIcon = icon
    setOpt('MeterFocusPlayIcon', 'ImageName', '#@#Images\\Focus\\' .. icon .. '.png')
  end
  local sessions = D.pomo[today] or 0
  setText('MeterFocusSessionLabel', 'sesi hari ini: ' .. sessions)
  redraw()
end

local function finishTimer()
  timerRun = false
  timerEnd = 0
  if timerMode == 'fokus' then
    D.pomo[today] = (D.pomo[today] or 0) + 1
    status('sesi fokus selesai! istirahat dulu', 5)
    timerMode = 'istirahat'
    timerLeft = duration('istirahat')
  else
    status('istirahat selesai! siap fokus lagi?', 5)
    timerMode = 'fokus'
    timerLeft = duration('fokus')
  end
  saveBoard(true)
  drawTimer()
  drawStats()
end

function StartTimer()
  if timerRun then
    timerLeft = math.max(0, timerEnd - os.time())
    timerRun = false
    timerEnd = 0
    status('timer dijeda', 2)
  else
    if timerLeft <= 0 then timerLeft = duration(timerMode) end
    timerRun = true
    timerEnd = os.time() + timerLeft
    lastTimerTick = os.time()
    status('timer berjalan', 2)
  end
  saveBoard(true)
  drawTimer()
end

function ResetTimer()
  timerRun = false
  timerEnd = 0
  timerLeft = duration(timerMode)
  saveBoard(true)
  drawTimer()
  status('timer diulang', 2)
end

function SkipTimer()
  if timerMode == 'fokus' then
    timerMode = 'istirahat'
  elseif timerMode == 'istirahat' then
    timerMode = 'panjang'
  else
    timerMode = 'fokus'
  end
  timerRun = false
  timerEnd = 0
  timerLeft = duration(timerMode)
  saveBoard(true)
  drawTimer()
  status('mode: ' .. MODE[timerMode].label, 2)
end

function SetMode(mode)
  if not MODE[mode] then return end
  timerMode = mode
  timerRun = false
  timerEnd = 0
  timerLeft = duration(mode)
  saveBoard(true)
  drawTimer()
  status('mode: ' .. MODE[mode].label, 2)
end

-----------------------------------------------------------------------
-- statistik & toples
-----------------------------------------------------------------------
local function doneToday()
  local n = 0
  for _, t in ipairs(D.todos) do
    if t.done and t.dd == today then n = n + 1 end
  end
  return n
end

function drawStats()
  local sessions = D.pomo[today] or 0
  local mins = math.floor((D.fsec[today] or 0) / 60)
  setText('MeterStatNum1', sessions)
  setText('MeterStatNum2', mins)
  setText('MeterStatNum3', doneToday())
  drawBottle()
  redraw()
end

function drawBottle()
  local n = waterCount()
  local pct = clamp(n / 8, 0, 1)
  if pct <= 0 then
    show('MeterBottleFill', false)
    return
  end
  local h = math.max(6, math.floor(76 * pct + 0.5))
  local rad = math.min(8, math.floor(h / 2))
  setOpt('MeterBottleFill', 'Y', 936 - h)
  setOpt('MeterBottleFill', 'Shape',
    'Rectangle 0,0,96,' .. h .. ',' .. rad .. ' | Fill Color ' .. BLUE ..
    ' | StrokeWidth 0')
  show('MeterBottleFill', true)
end

-----------------------------------------------------------------------
-- catatan
-----------------------------------------------------------------------
function drawNotes()
  for slot = 1, MAX_NOTES do
    local n = noteBySlot(slot)
    local has = n ~= nil
    show('MeterNoteBg' .. slot, has)
    show('MeterNoteText' .. slot, has)
    show('MeterNoteBook' .. slot, has and n.type == 'buku')
    show('MeterNoteDel' .. slot, has)
    show('MeterNoteDelHit' .. slot, has)
    show('MeterNoteHit' .. slot, has)
    if has then
      local c = P.NOTE_COLORS[(tonumber(n.c) or 0) % #P.NOTE_COLORS + 1]
      local fill = n.type == 'buku' and '255,253,250,255'
        or (c[1] .. ',' .. c[2] .. ',' .. c[3] .. ',255')
      setOpt('MeterNoteBg' .. slot, 'Shape',
        'Rectangle 0,0,' .. NOTE_W .. ',' .. NOTE_H .. ',8 | Fill Color ' .. fill ..
        ' | StrokeWidth 2 | Stroke Color 190,175,225,255')
      if n.t == '' then
        setText('MeterNoteText' .. slot, 'klik untuk menulis')
        setOpt('MeterNoteText' .. slot, 'FontColor', LAV)
      else
        setText('MeterNoteText' .. slot, n.t)
        setOpt('MeterNoteText' .. slot, 'FontColor', INK)
      end
    end
  end
  redraw()
end

function EditNote(slot)
  slot = tonumber(slot) or 0
  local n = noteBySlot(slot)
  if not n then return end
  local x = NOTE_X[slot] or NOTE_X[1]
  local y = NOTE_Y[slot] or NOTE_Y[1]
  openInput('note_edit', slot, x + 8, y + 8, NOTE_W - 16, NOTE_H - 16,
    'Fredoka', 9.5, n.t)
  status('ketik catatan, lalu tekan Enter', 4)
end

function CycleNoteColor(slot)
  slot = tonumber(slot) or 0
  local n = noteBySlot(slot)
  if not n then return end
  n.c = ((tonumber(n.c) or 0) + 1) % #P.NOTE_COLORS
  saveBoard(true)
  drawNotes()
  status('warna catatan diganti', 2)
end

function DeleteNote(slot)
  slot = tonumber(slot) or 0
  for i, n in ipairs(D.notes) do
    if tonumber(n.slot) == slot then
      table.remove(D.notes, i)
      break
    end
  end
  saveBoard(true)
  drawNotes()
  status('catatan dihapus', 2)
end

local function freeSlot()
  local used = {}
  for _, n in ipairs(D.notes) do used[tonumber(n.slot) or 0] = true end
  for i = 1, MAX_NOTES do
    if not used[i] then return i end
  end
  return nil
end

local function addNote(kind)
  local slot = freeSlot()
  if not slot then
    status('slot catatan penuh', 3, true)
    return
  end
  table.insert(D.notes, {
    id = P.uid(), slot = slot, t = '', c = (slot - 1) % #P.NOTE_COLORS,
    type = kind == 'buku' and 'buku' or 'sticky',
  })
  saveBoard(true)
  drawNotes()
  EditNote(slot)
  status(kind == 'buku' and 'buku baru ditambahkan' or 'catatan baru ditambahkan', 3)
end

function AddSticky() addNote('sticky') end
function AddBook() addNote('buku') end

-----------------------------------------------------------------------
-- monitor & pengaturan
-----------------------------------------------------------------------
function PindahMonitor()
  local sekarang, daftar = layar.resolve(D.monitor)
  if #daftar < 2 then
    layar.applyCurrent(0, 0, sekarang.index)
    status('hanya satu monitor terdeteksi', 3)
    return
  end
  local tujuan = layar.nextIndex(sekarang.index)
  P.saveMonitor(tujuan)
  D.monitor = tujuan
  appliedMonitor = tujuan
  local m = layar.applyCurrent(0, 0, tujuan)
  monitorSignature = layar.signature()
  status('pindah ke monitor ' .. tujuan .. ' (zoom ' ..
    math.floor(m.zoom * 100 + 0.5) .. '%)', 3)
end

function TerapkanMonitor()
  local mon = layar.savedMonitor()
  if mon then D.monitor = mon end
  local m = layar.applyCurrent(0, 0, D.monitor)
  appliedMonitor = D.monitor
  monitorSignature = layar.signature()
  return m
end

function OpenSettings()
  SKIN:Bang('!ActivateConfig', 'BluePastel\\Pengaturan', 'Pengaturan.ini')
end

function GreetingChanged()
  local fresh = P.load()
  D.greet = fresh.greet
  lastGreeting = ''
  refreshGreeting()
end

function FocusChanged()
  local fresh = P.load()
  D.focusMin = fresh.focusMin
  if timerMode == 'fokus' and not timerRun then
    timerLeft = duration('fokus')
  end
  drawTimer()
end

-----------------------------------------------------------------------
-- siklus hidup
-----------------------------------------------------------------------
local function checkMonitor()
  local mon = layar.savedMonitor()
  local sig = layar.signature()
  if (mon and mon ~= appliedMonitor) or sig ~= monitorSignature then
    if mon then
      D.monitor = mon
      appliedMonitor = mon
    end
    monitorSignature = sig
    layar.applyCurrent(0, 0, appliedMonitor)
  end
end

local function refreshSettings()
  local fresh = P.load()
  local greetingChanged = fresh.greet.name ~= D.greet.name
    or fresh.greet.mode ~= D.greet.mode
    or fresh.greet.custom ~= D.greet.custom
  local oldHabitNames = table.concat(D.habitNames or {}, '|')
  D.greet = fresh.greet
  D.pet = fresh.pet
  D.ui = fresh.ui
  D.monitor = fresh.monitor
  D.habitNames = fresh.habitNames
  if table.concat(D.habitNames or {}, '|') ~= oldHabitNames then
    drawHabits()
  end
  if fresh.focusMin ~= D.focusMin then
    D.focusMin = fresh.focusMin
    if timerMode == 'fokus' and not timerRun then
      timerLeft = duration('fokus')
    end
    drawTimer()
  end
  if fresh.waterGoal ~= D.waterGoal then
    D.waterGoal = fresh.waterGoal
    drawBottle()
  end
  if greetingChanged then
    lastGreeting = ''
    refreshGreeting()
  end
end

function Initialize()
  layar = dofile(SKIN:GetVariable('@') .. 'Lua\\layar.lua')
  P = dofile(SKIN:GetVariable('@') .. 'Lua\\papan.lua')
  D = P.load()
  today = P.today()
  selectedDate = D.selectedDate or today
  if not P.parse(selectedDate) then selectedDate = today end
  D.selectedDate = selectedDate
  local sd = P.parse(selectedDate)
  viewYear, viewMonth = sd.year, sd.month

  timerMode = D.timer.mode
  timerLeft = D.timer.left
  timerRun = D.timer.run
  timerEnd = D.timer.endAt
  if timerLeft <= 0 then timerLeft = duration(timerMode) end
  if timerRun then
    local left = timerEnd - os.time()
    if left <= 0 then
      timerRun = false
      timerLeft = 0
    else
      timerLeft = left
    end
  end
  lastTimerTick = os.time()
  lastTimerSave = os.time()

  inputMeasure = SKIN:GetMeasure('MeasureInput')
  appliedMonitor = D.monitor
  monitorSignature = layar.signature()
  layar.applyCurrent(0, 0, appliedMonitor)

  updateClock()
  drawVerse()
  drawTasks()
  drawWater()
  drawHabits()
  drawCalendar()
  drawAgenda()
  drawTimer()
  drawStats()
  drawNotes()
  SKIN:Bang('!ActivateConfig', 'BluePastel\\Hewan', 'Hewan.ini')
  status('selamat datang di BluePastel', 4)
end

function Update()
  tick = tick + 1
  local now = os.time()

  if os.date('%H:%M') ~= lastClockText then
    updateClock()
  end
  local t = P.today()
  if t ~= today then
    today = t
    drawWater()
    drawHabits()
    drawStats()
    updateClock()
  end

  if timerRun then
    local left = timerEnd - now
    if left <= 0 then
      finishTimer()
    else
      if timerMode == 'fokus' then
        local dt = now - lastTimerTick
        if dt > 0 and dt < 10 then
          D.fsec[today] = (D.fsec[today] or 0) + dt
        end
      end
      timerLeft = left
      drawTimer()
      if timerMode == 'fokus' and now - lastTimerSave >= 30 then
        lastTimerSave = now
        saveBoard(true)
        drawStats()
      end
    end
  end
  lastTimerTick = now

  if statusUntil > 0 and now > statusUntil then
    statusUntil = 0
    setText('MeterStatus', '')
    redraw()
  end

  if tick % 5 == 0 then
    refreshSettings()
    checkMonitor()
  end
end
