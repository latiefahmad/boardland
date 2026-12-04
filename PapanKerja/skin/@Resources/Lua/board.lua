-- board.lua - logika papan utama Papan Kerja
local P
local layar

local D
local selectedDate
local viewYear, viewMonth
local calCells = {}
local calRows = 5
local agendaShown = {}
local agendaY = 313.2
local agendaRowH = 42.92

local timerMode, timerLeft, timerEnd, timerRun
local lastFocusTick, lastFocusSave, focusDirty = 0, 0, false
local lastClockText = ''
local lastMinute = -1
local today
local statusUntil = 0
local lastGreeting = ''

local appliedMonitor = 0
local monitorSignature = ''
local lastMonitorCheck = 0

local inputMeasure
local inputMode, inputRef, inputAllowEmpty = nil, nil, false
local mottoHover = false
local fotoBusy, fotoBusyUntil = false, 0

local FOTO_METERS = { 'MeterFoto1', 'MeterFoto2', 'MeterFoto3' }

local MAX_TASKS = 8

local SKY_FILES = {
  pagi = '#@#Images\\langit_pagi.png',
  siang = '#@#Images\\langit_siang.png',
  sore = '#@#Images\\langit_sore.png',
  malam = '#@#Images\\langit_malam.png',
}
local skyPeriod, lastSkyCheck = nil, 0

-- Lebar teks nama bulan pada panggung 1920x1080 (Chewy 27 pt).
local MONTH_W = {
  112.59, 128.74, 92.31, 74.91, 53.70, 61.14,
  53.59, 115.52, 156.99, 120.51, 152.06, 143.19,
}

local MOTTOS = {
  { 'sedikit-sedikit,', 'lama-lama menjadi bukit' },
  { 'di mana ada kemauan,', 'di situ ada jalan' },
  { 'berakit-rakit ke hulu,', 'berenang-renang ke tepian' },
  { 'belakang parang,', 'kalau diasah pun tajam' },
  { 'satu langkah kecil,', 'tetap sebuah kemajuan' },
  { 'istirahat bila lelah,', 'bukan berhenti' },
  { 'lakukan yang terbaik,', 'sisanya serahkan pada Allah' },
  { 'hari ini lelah,', 'besok bangga' },
}

local MODE = {
  fokus = { m = 25, label = 'FOKUS' },
  istirahat = { m = 5, label = 'ISTIRAHAT' },
  panjang = { m = 15, label = 'ISTIRAHAT PANJANG' },
}

-- Tata letak dari probe 1920x1080.
local CAL_X0, CAL_Y0 = 1146.0, 145.2
local CAL_DX, CAL_DY = 53.31, 32.4
local CAL_W, CAL_H = 52.11, 31.2
local AG_HEAD_X = 1148.4
local AG_TOP5, AG_TOP6 = 313.2, 345.6
local AG_ROWTOP_OFF, AG_BOTTOM, AG_TAG_H = 49.4, 577.2, 26.4
local TASK_Y0, TASK_RH = 446.4, 44.0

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

local function skyForHour(hour)
  if hour >= 5 and hour < 11 then return 'pagi' end
  if hour >= 11 and hour < 16 then return 'siang' end
  if hour >= 16 and hour < 18 then return 'sore' end
  return 'malam'
end

local function updateSky(force)
  local hour = tonumber(os.date('%H')) or 12
  local period = skyForHour(hour)
  if force or period ~= skyPeriod then
    skyPeriod = period
    setOpt('MeterSky', 'ImageName', SKY_FILES[period])
    redraw()
  end
end

local function status(msg, seconds, errorColor)
  statusUntil = os.time() + (seconds or 3)
  setText('MeterTopStatus', msg)
  setOpt('MeterTopStatus', 'FontColor', errorColor and '183,46,39,255' or '42,29,20,255')
  redraw()
end

local function refreshGreeting()
  local text = P.greeting(D)
  if text ~= lastGreeting then
    lastGreeting = text
    setText('MeterTopStatus', text)
    setOpt('MeterTopStatus', 'FontColor', '42,29,20,255')
    redraw()
  end
end

local function resetStatus()
  statusUntil = 0
  refreshGreeting()
end

function GreetingChanged()
  local fresh = P.load()
  D.greet = P.greetOf(fresh)
  lastGreeting = ''
  if statusUntil == 0 then resetStatus() end
end

local function taskTop(i)
  return TASK_Y0 + (tonumber(i) - 1) * TASK_RH
end

-----------------------------------------------------------------------
-- simpan: gabungkan bagian milik papan dengan perubahan dari skin lain
-----------------------------------------------------------------------
local function persistBoard(silent)
  D.timer = {
    mode = timerMode,
    left = math.max(0, math.floor(timerLeft)),
    run = timerRun and true or false,
    endAt = timerEnd or 0,
  }
  local fresh = P.load()
  fresh.todos = D.todos
  fresh.agenda = D.agenda
  fresh.pomo = D.pomo
  fresh.fsec = D.fsec
  fresh.tdone = D.tdone
  fresh.motto = D.motto
  fresh.mottoI = D.mottoI
  fresh.tv = nil
  fresh.tvI = nil
  fresh.selectedDate = D.selectedDate
  fresh.timer = D.timer
  D = fresh
  P.save(D)
  if not silent then
    status('tersimpan', 2)
  end
end

-----------------------------------------------------------------------
-- tugas
-----------------------------------------------------------------------
local function drawTasks()
  local shown = math.min(#D.todos, MAX_TASKS)
  local done = 0
  for i = 1, shown do
    if D.todos[i].done then done = done + 1 end
  end
  if #D.todos == 0 then
    setText('MeterTaskCount', 'Belum ada tugas')
  elseif #D.todos > MAX_TASKS then
    setText('MeterTaskCount', done .. ' dari ' .. shown .. ' selesai - ' .. #D.todos .. ' tugas')
  else
    setText('MeterTaskCount', done .. ' dari ' .. #D.todos .. ' selesai')
  end

  for i = 1, MAX_TASKS do
    local t = D.todos[i]
    local has = t ~= nil
    show('MeterTaskCheckBg' .. i, has)
    show('MeterTaskCheck' .. i, has and t.done)
    show('MeterTaskText' .. i, has)
    show('MeterTaskDel' .. i, has)
    show('MeterTaskDelHit' .. i, has)
    if i < MAX_TASKS then show('MeterTaskLine' .. i, has) end
    if has then
      local fill = t.done and '42,29,20,255' or '255,250,240,255'
      setOpt('MeterTaskCheckBg' .. i, 'Shape',
        'Rectangle 0,0,24,24,6 | Fill Color ' .. fill ..
        ' | StrokeWidth 3 | Stroke Color 42,29,20,255')
      setText('MeterTaskText' .. i, t.t)
      local wrapped = #tostring(t.t or '') > 27
      setOpt('MeterTaskText' .. i, 'Y', taskTop(i) + (wrapped and 0 or 10))
      setOpt('MeterTaskText' .. i, 'FontColor', t.done and '122,106,92,255' or '42,29,20,255')
    end
  end
  redraw()
end

local function drawProgress()
  local n = D.pomo[today] or 0
  local mins = math.floor((D.fsec[today] or 0) / 60)
  local td = D.tdone[today] or 0
  local live = 0
  for _, t in ipairs(D.todos) do
    if t.done and t.dd == today then live = live + 1 end
  end
  if live > td then td = live end
  setText('MeterProg1', n .. ' sesi fokus')
  setText('MeterProg2', mins .. ' menit fokus')
  setText('MeterProg3', td .. ' tugas selesai')
  setText('MeterSessions', n .. ' sesi hari ini')
  for i = 1, 4 do
    local on = (i <= (n % 4)) or (n > 0 and n % 4 == 0)
    local dot = on and '255,216,74,255' or '183,46,39,255'
    setOpt('MeterSessionDot' .. i, 'Shape',
      'Ellipse 7.8,7.8,7.8 | Fill Color ' .. dot ..
      ' | StrokeWidth 2.4 | Stroke Color 42,29,20,255')
  end
  redraw()
end

function ToggleTask(i)
  local t = D.todos[tonumber(i) or 0]
  if not t then return end
  t.done = not t.done
  if t.done then
    t.dd = today
    D.tdone[today] = (D.tdone[today] or 0) + 1
  else
    if t.dd == today then
      D.tdone[today] = math.max(0, (D.tdone[today] or 0) - 1)
    end
    t.dd = ''
  end
  persistBoard(true)
  drawTasks()
  drawProgress()
  status(t.done and 'tugas selesai' or 'tugas dibuka', 2)
end

function DeleteTask(i)
  i = tonumber(i) or 0
  if not D.todos[i] then return end
  table.remove(D.todos, i)
  persistBoard(true)
  drawTasks()
  drawProgress()
  status('tugas dihapus', 2)
end

function AddTask()
  if #D.todos >= MAX_TASKS then
    status('daftar tugas penuh (8)', 3, true)
    return
  end
  inputMode, inputRef, inputAllowEmpty = 'task_add', nil, false
  setOpt('MeasureInput', 'X', 110)
  setOpt('MeasureInput', 'Y', 821)
  setOpt('MeasureInput', 'W', 247)
  setOpt('MeasureInput', 'H', 46)
  setOpt('MeasureInput', 'FontFace', 'Fredoka')
  setOpt('MeasureInput', 'FontSize', 12.6)
  setOpt('MeasureInput', 'DefaultValue', '')
  SKIN:Bang('!CommandMeasure', 'MeasureInput', 'ExecuteBatch 1-2')
end

function EditTask(i)
  i = tonumber(i) or 0
  local t = D.todos[i]
  if not t then return end
  inputMode, inputRef, inputAllowEmpty = 'task_edit', i, false
  setOpt('MeasureInput', 'X', 149)
  setOpt('MeasureInput', 'Y', math.floor(taskTop(i) + 2))
  setOpt('MeasureInput', 'W', 216)
  setOpt('MeasureInput', 'H', 40)
  setOpt('MeasureInput', 'FontFace', 'Fredoka')
  setOpt('MeasureInput', 'FontSize', 11.2)
  setOpt('MeasureInput', 'DefaultValue', P.safe(t.t))
  SKIN:Bang('!CommandMeasure', 'MeasureInput', 'ExecuteBatch 1-2')
end

-----------------------------------------------------------------------
-- kalender
-----------------------------------------------------------------------
local function eventDates()
  local set = {}
  for _, a in ipairs(D.agenda) do set[a.d] = true end
  return set
end

local function calendarRows()
  for i = 36, 42 do
    local c = calCells[i]
    if c and not c.out then return 6 end
  end
  return 5
end

local function cellPos(i)
  local r = math.floor((i - 1) / 7)
  local c = (i - 1) % 7
  return CAL_X0 + CAL_W / 2 + CAL_DX * c,
         CAL_Y0 + CAL_H / 2 + CAL_DY * r
end

local drawAgenda

local function drawCalendar()
  local monthName = P.BULAN[viewMonth]
  local mw = MONTH_W[viewMonth] or 152.06
  local monthX = 1240.9275 - mw / 4
  local yearX = 1315.21 + mw / 2
  setText('MeterMonth', monthName)
  setText('MeterMonthShadow', monthName)
  setOpt('MeterMonth', 'X', string.format('%.2f', monthX + mw / 2))
  setOpt('MeterMonthShadow', 'X', string.format('%.2f', monthX + mw / 2 + 2.4))
  setOpt('MeterYear', 'X', string.format('%.2f', yearX))
  setText('MeterYear', tostring(viewYear))

  calCells = P.monthCells(viewYear, viewMonth)
  calRows = calendarRows()
  local ev = eventDates()
  local todayCell, selCell
  for i = 1, 42 do
    local c = calCells[i]
    local visible = i <= calRows * 7
    if visible then
      setText('MeterCalDay' .. i, tostring(c.n))
      local col = '42,29,20,255'
      if c.out then col = '196,184,172,255' end
      if c.k == today then col = '255,250,240,255' end
      setOpt('MeterCalDay' .. i, 'FontColor', col)
      show('MeterCalDay' .. i, true)
      show('MeterCalHit' .. i, true)
      show('MeterCalDot' .. i, ev[c.k] == true)
      if ev[c.k] then
        local dot = c.k == today and '255,250,240,255' or '224,67,58,255'
        setOpt('MeterCalDot' .. i, 'Shape',
          'Ellipse 2.4,2.4,2.4 | Fill Color ' .. dot .. ' | StrokeWidth 0')
      end
      if c.k == today then todayCell = i end
      if c.k == selectedDate then selCell = i end
    else
      show('MeterCalDay' .. i, false)
      show('MeterCalHit' .. i, false)
      show('MeterCalDot' .. i, false)
    end
  end

  if todayCell then
    local x, y = cellPos(todayCell)
    setOpt('MeterTodayCircle', 'X', string.format('%.2f', x - CAL_W / 2))
    setOpt('MeterTodayCircle', 'Y', string.format('%.2f', y - CAL_H / 2))
    show('MeterTodayCircle', true)
  else
    show('MeterTodayCircle', false)
  end

  if selCell and selectedDate ~= today then
    local x, y = cellPos(selCell)
    setOpt('MeterSelectedCircle', 'X', string.format('%.2f', x - CAL_W / 2))
    setOpt('MeterSelectedCircle', 'Y', string.format('%.2f', y - CAL_H / 2))
    show('MeterSelectedCircle', true)
  else
    show('MeterSelectedCircle', false)
  end

  agendaY = (calRows == 6) and AG_TOP6 or AG_TOP5
  agendaRowH = (AG_BOTTOM - (agendaY + AG_ROWTOP_OFF)) / 5
  setOpt('MeterAgendaLine', 'Y', agendaY)
  setOpt('MeterAgendaHeading', 'Y', agendaY + 28.3)
  setOpt('MeterAgendaEmpty', 'Y', agendaY + AG_ROWTOP_OFF + agendaRowH / 2)
  drawAgenda()
  redraw()
end

drawAgenda = function()
  local up = {}
  for _, a in ipairs(D.agenda) do
    if a.d and a.d >= today then up[#up + 1] = a end
  end
  table.sort(up, function(a, b)
    return (a.d .. (a.tm or '')) < (b.d .. (b.tm or ''))
  end)
  agendaShown = {}
  local tomorrow = P.addDays(today, 1)
  for i = 1, 5 do
    local rowTop = agendaY + AG_ROWTOP_OFF + (i - 1) * agendaRowH
    local cy = rowTop + agendaRowH / 2
    setOpt('MeterAgTag' .. i, 'Y', rowTop + (agendaRowH - AG_TAG_H) / 2)
    setOpt('MeterAgTagText' .. i, 'Y', cy)
    setOpt('MeterAgText' .. i, 'Y', cy)
    setOpt('MeterAgDel' .. i, 'Y', cy)
    setOpt('MeterAgDelHit' .. i, 'Y', rowTop + 2)
    local a = up[i]
    if a then
      agendaShown[i] = a.id
      local tag
      if a.d == today then
        tag = 'HARI INI'
      elseif a.d == tomorrow then
        tag = 'BESOK'
      else
        local d = P.parse(a.d)
        tag = d and (d.day .. ' ' .. string.upper(P.BLN[d.month])) or ''
      end
      local body = (a.tm ~= '' and (a.tm .. '  ') or '') .. a.t
      local tagW = 16.8 + 8.448 * #tag
      setOpt('MeterAgTag' .. i, 'Shape',
        'Rectangle 0,0,' .. string.format('%.1f', tagW) ..
        ',26.4,4.8 | Fill Color 42,29,20,255 | StrokeWidth 0')
      setOpt('MeterAgTagText' .. i, 'X', AG_HEAD_X + tagW / 2)
      setOpt('MeterAgTagText' .. i, 'Text', tag)
      local bx = AG_HEAD_X + tagW + 9.6
      setOpt('MeterAgText' .. i, 'X', bx)
      setOpt('MeterAgText' .. i, 'W', math.max(50, 1484 - bx))
      setText('MeterAgText' .. i, body)
      show('MeterAgTag' .. i, true)
      show('MeterAgTagText' .. i, true)
      show('MeterAgText' .. i, true)
      show('MeterAgDel' .. i, true)
      show('MeterAgDelHit' .. i, true)
    else
      show('MeterAgTag' .. i, false)
      show('MeterAgTagText' .. i, false)
      show('MeterAgText' .. i, false)
      show('MeterAgDel' .. i, false)
      show('MeterAgDelHit' .. i, false)
    end
  end
  show('MeterAgendaEmpty', #up == 0)
  local d = P.parse(selectedDate) or P.parse(today)
  if d then
    setText('MeterAgDate', d.day .. ' ' .. P.BLN[d.month] .. ' ' .. d.year)
  end
  redraw()
end

function PrevMonth()
  viewMonth = viewMonth - 1
  if viewMonth < 1 then viewMonth = 12; viewYear = viewYear - 1 end
  drawCalendar()
end

function NextMonth()
  viewMonth = viewMonth + 1
  if viewMonth > 12 then viewMonth = 1; viewYear = viewYear + 1 end
  drawCalendar()
end

function SelectCell(i)
  local idx = tonumber(i) or 0
  if idx < 1 or idx > calRows * 7 then return end
  local c = calCells[idx]
  if not c then return end
  selectedDate = c.k
  D.selectedDate = selectedDate
  persistBoard(true)
  drawCalendar()
  status('tanggal dipilih', 1.5)
end

function PickDate()
  status('klik tanggal di kalender', 2)
end

function AddAgenda()
  if selectedDate < today then
    status('tanggal sudah lewat', 2, true)
    return
  end
  inputMode, inputRef, inputAllowEmpty = 'agenda_add', nil, false
  setOpt('MeasureInput', 'X', 1307)
  setOpt('MeasureInput', 'Y', 587)
  setOpt('MeasureInput', 'W', 163)
  setOpt('MeasureInput', 'H', 41)
  setOpt('MeasureInput', 'FontFace', 'Fredoka')
  setOpt('MeasureInput', 'FontSize', 11.7)
  setOpt('MeasureInput', 'DefaultValue', '')
  SKIN:Bang('!CommandMeasure', 'MeasureInput', 'ExecuteBatch 1-2')
end

function DeleteAgenda(i)
  local id = agendaShown[tonumber(i) or 0]
  if not id then return end
  for k, a in ipairs(D.agenda) do
    if a.id == id then
      table.remove(D.agenda, k)
      break
    end
  end
  persistBoard(true)
  drawCalendar()
  status('acara dihapus', 2)
end

-- Dipanggil dari panel pengaturan setelah impor kalender.
function ReloadAgenda()
  D = P.load()
  if not P.parse(selectedDate) then selectedDate = today end
  drawCalendar()
  status('agenda diperbarui', 2)
end

local function parseAgenda(v)
  v = P.trim(v)
  if v == '' then return nil end
  local h, m, rest = v:match('^(%d%d?)[:%.](%d%d)%s+(.+)$')
  if h then
    local hh, mm = tonumber(h), tonumber(m)
    if hh < 24 and mm < 60 then
      return string.format('%02d:%02d', hh, mm), P.trim(rest)
    end
  end
  return '', v
end

-----------------------------------------------------------------------
-- radio fokus / pomodoro
-----------------------------------------------------------------------
local function drawTimer()
  local s = math.max(0, math.ceil(timerLeft))
  local txt = P.pad(math.floor(s / 60)) .. ':' .. P.pad(s % 60)
  lastClockText = txt
  setText('MeterFocusClock', txt)
  setText('MeterModeLabel', MODE[timerMode].label)
  show('MeterPlayIcon', not timerRun)
  show('MeterPauseIcon', timerRun)

  local names = { fokus = 'Fokus', istirahat = 'Istirahat', panjang = 'IstirahatPlus' }
  for key, name in pairs(names) do
    local active = key == timerMode
    show('MeterModeActive' .. name, active)
    setOpt('MeterModeText' .. name, 'FontColor', active and '42,29,20,255' or '255,250,240,255')
    setOpt('MeterModeText' .. name, 'Y', active and 325.43 or 323.03)
  end
  drawProgress()
  redraw()
end

local function finishTimer()
  timerRun = false
  timerLeft = 0
  if timerMode == 'fokus' then
    D.pomo[today] = (D.pomo[today] or 0) + 1
    timerMode = (D.pomo[today] % 4 == 0) and 'panjang' or 'istirahat'
    status('sesi selesai - istirahat', 4)
  else
    timerMode = 'fokus'
    status('istirahat selesai - fokus', 4)
  end
  timerLeft = MODE[timerMode].m * 60
  timerEnd = 0
  lastFocusTick = 0
  persistBoard(true)
  drawTimer()
end

local function tickTimer()
  if not timerRun then return end
  local now = os.time()
  local left = timerEnd - now
  if left <= 0 then
    finishTimer()
    return
  end
  timerLeft = left
  local s = math.ceil(timerLeft)
  local txt = P.pad(math.floor(s / 60)) .. ':' .. P.pad(s % 60)
  if txt ~= lastClockText then
    lastClockText = txt
    setText('MeterFocusClock', txt)
    redraw()
  end
end

function ToggleTimer()
  if timerRun then
    timerLeft = math.max(0, timerEnd - os.time())
    timerRun = false
    timerEnd = 0
    lastFocusTick = 0
    status('dijeda', 2)
  else
    if timerLeft <= 0 then timerLeft = MODE[timerMode].m * 60 end
    timerRun = true
    timerEnd = os.time() + math.ceil(timerLeft)
    lastFocusTick = os.time()
    status('fokus dimulai', 2)
  end
  persistBoard(true)
  drawTimer()
end

function ResetTimer()
  timerRun = false
  timerEnd = 0
  timerLeft = MODE[timerMode].m * 60
  lastFocusTick = 0
  persistBoard(true)
  drawTimer()
  status('timer diatur ulang', 2)
end

function SkipTimer()
  timerMode = (timerMode == 'fokus') and 'istirahat' or 'fokus'
  timerRun = false
  timerEnd = 0
  timerLeft = MODE[timerMode].m * 60
  lastFocusTick = 0
  persistBoard(true)
  drawTimer()
  status('mode ' .. MODE[timerMode].label:lower(), 2)
end

function SetMode(mode)
  if not MODE[mode] then return end
  timerMode = mode
  timerRun = false
  timerEnd = 0
  timerLeft = MODE[mode].m * 60
  lastFocusTick = 0
  persistBoard(true)
  drawTimer()
  status('mode ' .. MODE[mode].label:lower(), 2)
end

-----------------------------------------------------------------------
-- kata semangat
-----------------------------------------------------------------------
local function drawMotto()
  if not D.motto or not D.motto.a then
    D.motto = { a = MOTTOS[1][1], b = MOTTOS[1][2] }
  end
  setText('MeterMottoA', D.motto.a ~= '' and D.motto.a or ' ')
  setText('MeterMottoB', D.motto.b or '')
  redraw()
end

local function showMottoButtons(on)
  SKIN:Bang('!SetOptionGroup', 'MottoBtn', 'Hidden', on and '0' or '1')
  SKIN:Bang('!UpdateMeterGroup', 'MottoBtn')
  redraw()
end

function HoverMotto(on)
  on = on == true or tostring(on) == 'true' or tostring(on) == '1'
  if on == mottoHover then return end
  mottoHover = on
  showMottoButtons(on)
end

-- Klik dihitung relatif terhadap meter hover (824,14 x 699,54).
function MottoClick(mx, my)
  local x, y = tonumber(mx), tonumber(my)
  if not x or not y then return end
  local function near(cx, cy, r)
    local dx, dy = x - cx, y - cy
    return dx * dx + dy * dy <= r * r
  end
  if near(148.48, 29.89, 19) then
    NextMotto()
    return
  end
  if near(186.86, 28.55, 19) then
    EditMotto('a')
    return
  end
  if x >= 18 and x <= 204 then
    if y >= 112 and y < 151 then
      EditMotto('a')
    elseif y >= 151 and y <= 214 then
      EditMotto('b')
    end
  end
end

function NextMotto()
  local i = ((tonumber(D.mottoI) or 0) + 1) % #MOTTOS + 1
  D.mottoI = i
  D.motto = { a = MOTTOS[i][1], b = MOTTOS[i][2] }
  persistBoard(true)
  drawMotto()
  status('kata-kata diganti', 2)
end

function EditMotto(field)
  local isA = field == 'a'
  inputMode, inputRef, inputAllowEmpty = isA and 'motto_a' or 'motto_b', nil, true
  setOpt('MeasureInput', 'X', 846)
  setOpt('MeasureInput', 'Y', isA and 824 or 856)
  setOpt('MeasureInput', 'W', 178)
  setOpt('MeasureInput', 'H', isA and 32 or 52)
  setOpt('MeasureInput', 'FontFace', 'Chewy')
  setOpt('MeasureInput', 'FontSize', isA and 20.7 or 13.5)
  setOpt('MeasureInput', 'DefaultValue', P.safe(isA and D.motto.a or D.motto.b))
  SKIN:Bang('!CommandMeasure', 'MeasureInput', 'ExecuteBatch 1-2')
end

-----------------------------------------------------------------------
-- panel musik (Windows media session)
-----------------------------------------------------------------------
local mediaKey = ''

local function mediaNum(name)
  local m = SKIN:GetMeasure(name)
  if not m then return 0 end
  return tonumber(m:GetValue()) or 0
end

local function mediaStr(name)
  local m = SKIN:GetMeasure(name)
  if not m then return '' end
  return m:GetStringValue() or ''
end

local function drawMedia()
  local status = mediaNum('MeasureMediaStatus')
  local state = mediaNum('MeasureMediaState')
  local title = mediaStr('MeasureMedia')
  local artist = mediaStr('MeasureMediaArtist')
  local album = mediaStr('MeasureMediaAlbum')
  local cover = mediaStr('MeasureMediaCover')
  local shuffle = mediaNum('MeasureMediaShuffle')
  local repeatMode = mediaNum('MeasureMediaRepeat')
  local key = table.concat({ status, state, title, artist, album, cover, shuffle, repeatMode }, '\1')
  if key == mediaKey then return end
  mediaKey = key

  local playing = status == 1 and state == 1
  local paused = status == 1 and state == 2
  local hasMedia = status == 1

  if not hasMedia then
    setText('MeterMediaLabel', 'PANEL MUSIK')
    setOpt('MeterMediaLabel', 'FontColor', '150,150,150,255')
    setText('MeterMediaTitle', 'Belum ada musik')
    setText('MeterMediaArtist', 'Buka Spotify untuk mulai')
    setText('MeterMediaAlbum', '')
  else
    local label = playing and 'SEDANG DIPUTAR' or (paused and 'DIJEDA' or 'BERHENTI')
    local color = playing and '29,185,84,255' or (paused and '255,216,74,255' or '179,179,179,255')
    setText('MeterMediaLabel', label)
    setOpt('MeterMediaLabel', 'FontColor', color)
    setText('MeterMediaTitle', title ~= '' and title or 'Tanpa judul')
    setText('MeterMediaArtist', artist ~= '' and artist or 'Artis tidak diketahui')
    setText('MeterMediaAlbum', album)
  end

  show('MeterMediaAlbum', hasMedia and album ~= '')
  show('MeterMediaBarBg', hasMedia)
  show('MeterMediaBar', hasMedia)
  show('MeterMediaTimeNow', hasMedia)
  show('MeterMediaTimeTotal', hasMedia)
  show('MeterMediaShuffle', hasMedia)
  show('MeterMediaPrev', hasMedia)
  show('MeterMediaNext', hasMedia)
  show('MeterMediaRepeat', hasMedia)
  show('MeterMediaPlayCircle', true)
  show('MeterMediaPlayIcon', not playing)
  show('MeterMediaPauseIcon', playing)
  show('MeterMediaCover', hasMedia and cover ~= '')
  show('MeterMediaArtNote', not hasMedia or cover == '')

  setOpt('MeterMediaShuffle', 'FontColor', shuffle == 1 and '29,185,84,255' or '179,179,179,255')
  setOpt('MeterMediaRepeat', 'FontColor', repeatMode == 1 and '29,185,84,255' or '179,179,179,255')
  setOpt('MeterMediaPlayHit', 'ToolTipText', hasMedia and 'Putar / jeda' or 'Buka Spotify')
  redraw()
end

local function mediaCommand(cmd)
  if mediaNum('MeasureMediaStatus') == 0 then return false end
  SKIN:Bang('!CommandMeasure', 'MeasureMedia', cmd)
  return true
end

function MediaPlayPause()
  if not mediaCommand('PlayPause') then OpenSpotify() end
end

function MediaNext()
  mediaCommand('Next')
end

function MediaPrevious()
  mediaCommand('Previous')
end

function MediaShuffle()
  mediaCommand('SetShuffle -1')
end

function MediaRepeat()
  mediaCommand('SetRepeat -1')
end

local function spotifyExe()
  local candidates = {
    (os.getenv('APPDATA') or '') .. '\\Spotify\\Spotify.exe',
    (os.getenv('LOCALAPPDATA') or '') .. '\\Microsoft\\WindowsApps\\Spotify.exe',
    'C:\\Program Files\\Spotify\\Spotify.exe',
    'C:\\Program Files (x86)\\Spotify\\Spotify.exe',
  }
  for _, path in ipairs(candidates) do
    local f = io.open(path, 'rb')
    if f then
      f:close()
      return path
    end
  end
  return nil
end

function OpenSpotify()
  local exe = spotifyExe()
  if exe then
    SKIN:Bang('!SetOption', 'RunOpen', 'Program', '"' .. exe .. '"')
    SKIN:Bang('!SetOption', 'RunOpen', 'Parameter', '')
  else
    SKIN:Bang('!SetOption', 'RunOpen', 'Program', 'rundll32.exe')
    SKIN:Bang('!SetOption', 'RunOpen', 'Parameter',
      'url.dll,FileProtocolHandler "https://open.spotify.com"')
  end
  SKIN:Bang('!UpdateMeasure', 'RunOpen')
  SKIN:Bang('!CommandMeasure', 'RunOpen', 'Run')
  status(exe and 'membuka Spotify' or 'membuka Spotify Web', 2)
end

-----------------------------------------------------------------------
-- catatan
-----------------------------------------------------------------------
function AddNote()
  D = P.load()
  local used = {}
  for _, n in ipairs(D.notes) do used[tonumber(n.slot) or 0] = true end
  local slot
  for i = 1, 5 do
    if not used[i] then slot = i; break end
  end
  if not slot then
    status('catatan penuh (5)', 3, true)
    return
  end
  local note = {
    id = P.uid(),
    slot = slot,
    t = '',
    c = (slot - 1) % 5,
    x = 480 + (slot - 1) * 54,
    y = 500 + (slot - 1) * 36,
    sx = true,
  }
  D.notes[#D.notes + 1] = note
  P.save(D)
  SKIN:Bang('!ActivateConfig', 'PapanKerja\\Catatan\\Catatan' .. slot, 'Catatan' .. slot .. '.ini')
  status('catatan ditambahkan', 2)
end

-----------------------------------------------------------------------
-- input
-----------------------------------------------------------------------
function CancelInput()
  inputMode, inputRef = nil, nil
end

function CommitInput()
  if not inputMeasure then return end
  local raw = inputMeasure:GetStringValue()
  local v = P.trim(raw)
  local mode, ref = inputMode, inputRef
  inputMode, inputRef = nil, nil

  if mode == 'task_add' then
    if v == '' then return end
    if #D.todos >= MAX_TASKS then
      status('daftar tugas penuh (8)', 3, true)
      return
    end
    D.todos[#D.todos + 1] = { id = P.uid(), t = v, done = false, dd = '' }
    persistBoard(true)
    drawTasks()
    status('tugas ditambahkan', 2)
  elseif mode == 'task_edit' then
    if v == '' then return end
    local t = D.todos[ref or 0]
    if not t then return end
    t.t = v
    persistBoard(true)
    drawTasks()
    status('tugas diubah', 2)
  elseif mode == 'agenda_add' then
    if v == '' then return end
    local tm, text = parseAgenda(v)
    if not text or text == '' then return end
    D.agenda[#D.agenda + 1] = {
      id = P.uid(), d = selectedDate, t = text, tm = tm or '',
    }
    persistBoard(true)
    drawCalendar()
    status('acara ditambahkan', 2)
  elseif mode == 'motto_a' or mode == 'motto_b' then
    if not inputAllowEmpty and v == '' then return end
    if mode == 'motto_a' then
      D.motto.a = (v ~= '') and v or ' '
    else
      D.motto.b = v
    end
    persistBoard(true)
    drawMotto()
    status('kata-kata disimpan', 2)
  end
  redraw()
end

-----------------------------------------------------------------------
-- jam, tanggal, kucing
-----------------------------------------------------------------------
local function updateClock(force)
  local n = os.date('*t')
  local minute = n.hour * 60 + n.min
  if force or minute ~= lastMinute then
    lastMinute = minute
    setText('MeterTopClock', P.pad(n.hour) .. ':' .. P.pad(n.min))
    setText('MeterTopDate', P.longDate(P.today()))
  end
end

-----------------------------------------------------------------------
-- foto polaroid
-----------------------------------------------------------------------
local function applyPhoto(slot)
  local meter = FOTO_METERS[slot]
  if not meter then return end
  local name = P.photoPath(slot)
  if name then
    SKIN:Bang('!SetOption', meter, 'ImageName', name)
    SKIN:Bang('!SetOption', meter, 'Hidden', '0')
  else
    SKIN:Bang('!SetOption', meter, 'ImageName', 'kosong.png')
    SKIN:Bang('!SetOption', meter, 'Hidden', '1')
  end
  SKIN:Bang('!UpdateMeter', meter)
end

function RefreshFotos()
  for i = 1, 3 do applyPhoto(i) end
  SKIN:Bang('!Redraw')
end

function PickPhoto(slot)
  slot = tonumber(slot) or 1
  if fotoBusy then
    status('Pilihan foto sedang terbuka.', 2)
    return
  end
  if not P.photoCommand(slot, 'pilih') then
    status('Folder foto belum siap.', 3, true)
    return
  end
  fotoBusy = true
  fotoBusyUntil = os.time() + 600
  SKIN:Bang('!CommandMeasure', 'MeasureFoto', 'Run')
  status('Pilih foto di jendela yang terbuka...', 8)
end

function OpenPhotoPanel(slot)
  slot = tonumber(slot) or 1
  P.setPhotoPanel(slot)
  SKIN:Bang('!ActivateConfig', 'PapanKerja\\AturFoto', 'AturFoto.ini')
end

function FotoSelesai()
  fotoBusy = false
  local res = P.photoResult()
  if not res then
    status('Tidak ada foto yang dipilih.', 3)
    return
  end
  if res.ok ~= '1' then
    status(res.err and res.err ~= '' and res.err or 'Tidak ada foto yang dipilih.', 4,
      res.err and res.err ~= '' or false)
    return
  end
  RefreshFotos()
  if res.action == 'hapus' then
    status('Foto polaroid dikembalikan ke ilustrasi awal.', 3)
  else
    status('Foto dipasang. Klik kanan.', 4)
  end
end

-----------------------------------------------------------------------
-- monitor
-----------------------------------------------------------------------
function PindahMonitor()
  local sekarang, daftar = layar.resolve(D.monitor)
  if #daftar < 2 then
    appliedMonitor = D.monitor
    layar.applyCurrent(0, 0, appliedMonitor)
    monitorSignature = layar.signature()
    lastMonitorCheck = os.time()
    status('Hanya satu monitor terdeteksi.', 3)
    return
  end
  local tujuan = layar.nextIndex(sekarang.index)
  P.saveMonitor(tujuan)
  D.monitor = tujuan
  appliedMonitor = tujuan
  local m = layar.applyCurrent(0, 0, tujuan)
  monitorSignature = layar.signature()
  lastMonitorCheck = os.time()
  status('Pindah ke monitor ' .. tostring(tujuan) .. ' (zoom ' ..
    tostring(math.floor(m.zoom * 100 + 0.5)) .. '%).', 4)
end

-- Dipanggil panel pengaturan setelah pilihan monitor disimpan.
function TerapkanMonitor()
  local mon = layar.savedMonitor()
  if mon then
    D.monitor = mon
    appliedMonitor = mon
  end
  layar.applyCurrent(0, 0, appliedMonitor)
  monitorSignature = layar.signature()
  lastMonitorCheck = os.time()
end

-----------------------------------------------------------------------
-- siklus hidup
-----------------------------------------------------------------------
function Initialize()
  layar = dofile(SKIN:GetVariable('@') .. 'Lua\\layar.lua')
  P = dofile(SKIN:GetVariable('@') .. 'Lua\\papan.lua')
  D = P.load()
  appliedMonitor = D.monitor or 0
  layar.applyCurrent(0, 0, appliedMonitor)
  monitorSignature = layar.signature()
  lastMonitorCheck = os.time()
  SKIN:Bang('!CommandMeasure', 'MeasureFotoDir', 'Run')
  math.randomseed(os.time() + math.floor((os.clock() % 1) * 100000))
  inputMeasure = SKIN:GetMeasure('MeasureInput')
  today = P.today()
  selectedDate = D.selectedDate or today
  if not P.parse(selectedDate) then selectedDate = today end
  D.selectedDate = selectedDate
  local sd = P.parse(selectedDate)
  viewYear, viewMonth = sd.year, sd.month

  local tm = D.timer or {}
  timerMode = MODE[tm.mode] and tm.mode or 'fokus'
  timerLeft = tonumber(tm.left) or MODE[timerMode].m * 60
  timerRun = tm.run and true or false
  timerEnd = tonumber(tm.endAt) or 0
  if timerRun and timerEnd <= os.time() then
    timerLeft = 0
    finishTimer()
  elseif timerRun then
    timerLeft = math.max(0, timerEnd - os.time())
    lastFocusTick = os.time()
  end
  lastFocusSave = os.time()

  updateClock(true)
  updateSky(true)
  lastSkyCheck = os.time()
  drawTasks()
  drawCalendar()
  drawTimer()
  drawMotto()
  drawMedia()
  drawProgress()
  RefreshFotos()
  showMottoButtons(false)
  resetStatus()

  local seen = {}
  for _, n in ipairs(D.notes) do
    local slot = tonumber(n.slot) or 0
    if slot >= 1 and slot <= 5 and not seen[slot] then
      seen[slot] = true
      SKIN:Bang('!ActivateConfig', 'PapanKerja\\Catatan\\Catatan' .. slot, 'Catatan' .. slot .. '.ini')
    end
  end
end

function Update()
  local now = os.time()
  local d = P.today()
  if d ~= today then
    local old = today
    today = d
    if selectedDate == old then
      selectedDate = d
      D.selectedDate = d
      local sd = P.parse(d)
      viewYear, viewMonth = sd.year, sd.month
      persistBoard(true)
    end
    drawCalendar()
    drawProgress()
    updateClock(true)
  end
  updateClock(false)
  if now - lastSkyCheck >= 60 then
    lastSkyCheck = now
    updateSky(false)
  end
  tickTimer()

  if timerRun and timerMode == 'fokus' then
    if lastFocusTick == 0 then lastFocusTick = now end
    local delta = now - lastFocusTick
    if delta > 0 then
      D.fsec[today] = (D.fsec[today] or 0) + delta
      lastFocusTick = now
      focusDirty = true
    end
  else
    lastFocusTick = 0
  end
  if focusDirty and now - lastFocusSave >= 30 then
    persistBoard(true)
    focusDirty = false
    lastFocusSave = now
  end

  if statusUntil > 0 and now >= statusUntil then
    resetStatus()
  end
  if statusUntil == 0 then
    refreshGreeting()
  end

  if fotoBusy and now > fotoBusyUntil then
    fotoBusy = false
  end

  if now - lastMonitorCheck >= 2 then
    lastMonitorCheck = now
    local mon = layar.savedMonitor()
    local sig = layar.signature()
    if (mon and mon ~= appliedMonitor) or sig ~= monitorSignature then
      if mon then
        D.monitor = mon
        appliedMonitor = mon
      end
      layar.applyCurrent(0, 0, appliedMonitor)
      monitorSignature = sig
    end
  end

  drawMedia()
end
