-- catboard.lua - logika papan Cat Board
--
-- Kanvas 1920x1050 digambar oleh wallpaper.png. Skrip ini mengurus data
-- pengguna, jam, sapaan, to-do, target, kalender iCal/ICS, timer fokus,
-- dan seluruh teks yang bisa diedit.
--
-- Data pengguna: %APPDATA%\Rainmeter\CatBoard.data.lua
-- Cache kalender: %APPDATA%\Rainmeter\CatBoard.kalender.ics
-- Berkas ini hanya memakai ASCII.

local C = {}
local layar

local D
local today
local selectedDate
local viewYear, viewMonth
local calCells = {}

local icsEvents = {}
local icsDates = {}
local manualEvents = {}

local activeTarget = 1
local visibleTasks = {}

local timerMode, timerLeft, timerEnd, timerRun
local lastTimerText = ''
local lastTimerMode = ''
local lastTimerRun = nil
local lastMinute = -1
local lastSecond = -1

local inputMeasure
local inputMode, inputRef = nil, nil

local statusUntil = 0
local appliedMonitor, monitorSignature, lastMonitorCheck = 0, '', 0
local syncCheckAt = 0
local syncing = false
local redrawPending = false

local MAX_TASKS = 5
local MAX_STEPS = 6
local MAX_TARGETS = 8

-- Pusat kartu jam dan lebar digit Fredoka Bold 76 pt. Dipakai supaya
-- titik dua duduk tepat di tengah celah "17  39", bukan menempel ke menit.
local JAM_CX = 319
local LEBAR_DIGIT = { [0] = 56, 38, 57, 56, 55, 50, 52, 54, 54, 52 }

local BULAN = {
  'Januari', 'Februari', 'Maret', 'April', 'Mei', 'Juni',
  'Juli', 'Agustus', 'September', 'Oktober', 'November', 'Desember',
}
local BULAN_PENDEK = {
  'Jan', 'Feb', 'Mar', 'Apr', 'Mei', 'Jun',
  'Jul', 'Agu', 'Sep', 'Okt', 'Nov', 'Des',
}
local HARI = {
  'Minggu', 'Senin', 'Selasa', 'Rabu', 'Kamis', 'Jumat', 'Sabtu',
}
local HARI_SINGKAT = {'Min', 'Sen', 'Sel', 'Rab', 'Kam', 'Jum', 'Sab'}

local MODE = {
  fokus = { label = 'Fokus' },
  rehat = { label = 'Istirahat' },
}

local DEFAULT_TEXT = {
  signTitle = 'Progres Target Hari Ini',
  signDone = 'Sedikit lagi, kamu bisa!',
  calendarTitle = 'Kalender',
  calendarEmpty = 'Belum ada acara. Klik + untuk menambah.',
  calendarAllDay = 'Hari',
  weekdays = 'Sen|Sel|Rab|Kam|Jum|Sab|Min',
  todoTitle = 'To-Do List',
  todoAdd = 'Tambah tugas...',
  todoEmpty = 'Belum ada tugas. Tambah satu hal kecil.',
  todoFooter = 'Keep going!',
  todoProgress = '{done}/{total} selesai',
  todoDate = 'Hari Ini - {date}',
  quote = 'Fokus sekarang, rayakan nanti.',
  quoteNote = 'satu langkah kecil dulu',
  targetTitle = 'Target Hari Ini',
  targetName = 'Nama target...',
  targetDate = 'Tanggal',
  targetStepLabel = 'Langkah',
  targetHint = 'Klik untuk centang. Klik kanan untuk ubah.',
  targetEmpty = 'Belum ada langkah. Tambah satu.',
  targetMilestoneAdd = 'Tambah langkah, lalu Enter...',
  targetDelete = 'Hapus',
  targetDone = 'Selesai',
  targetCount = 'Target {i}/{n}',
  targetProgress = '{done} dari {total} langkah',
  pomodoroTitle = 'Pomodoro',
  pomodoroFocus = 'Fokus',
  pomodoroBreak = 'Istirahat',
  pomodoroHint = '{focus} menit fokus, {break} menit rehat.',
  pomodoroSession = 'Sesi hari ini: {n} - {focus}/{break} mnt',
  pomodoroReset = 'Reset',
  pomodoroStart = 'Mulai',
  pomodoroPause = 'Jeda',
  pomodoroResume = 'Lanjut',
  catBubble = 'Kamu sudah hebat hari ini!',
  catBubbleHint = 'Tetap pelan-pelan, ya.',
  greeting = 'Selamat sore!',
  versionText = 'Cat Board 1.0.1 - BoardLand',
}

local DEFAULT_CATEGORIES = { 'Belajar', 'Proyek', 'Sehat', 'Personal' }

local INK = '75,51,40,255'
local INK_SOFT = '112,84,66,255'
local MUTED = '154,126,104,255'
local BROWN = '107,74,54,255'
local ORANGE_DARK = '201,128,39,255'
local CREAM = '255,249,238,255'
local GREEN = '126,158,106,255'
local RED = '217,119,107,255'

-- ------------------------------------------------------------------
-- utilitas
-- ------------------------------------------------------------------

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

function C.today()
  return keyOf(os.date('*t'))
end

local function addDays(k, n)
  local d = parseKey(k)
  if not d then return k end
  local t = os.time({ year = d.year, month = d.month, day = d.day,
    hour = 12 }) + (tonumber(n) or 0) * 86400
  return keyOf(os.date('*t', t))
end

local function compareKey(a, b)
  return tostring(a) < tostring(b)
end

local function weekdayOf(k)
  local d = parseKey(k)
  if not d then return 1 end
  local t = os.time({ year = d.year, month = d.month, day = d.day,
    hour = 12 })
  return (tonumber(os.date('%w', t)) or 0) + 1
end

local function longDate(k)
  local d = parseKey(k)
  if not d then return '-' end
  return HARI[weekdayOf(k)] .. ', ' .. d.day .. ' ' ..
    BULAN[d.month] .. ' ' .. d.year
end

local function shortDate(k)
  local d = parseKey(k)
  if not d then return '-' end
  return HARI_SINGKAT[weekdayOf(k)] .. ', ' .. d.day .. ' ' ..
    BULAN_PENDEK[d.month]
end

local function shortMonthDate(k)
  local d = parseKey(k)
  if not d then return '-' end
  return string.format('%02d %s %04d', d.day, BULAN_PENDEK[d.month],
    d.year)
end

local function daysInMonth(y, m)
  local t = os.time({ year = y, month = m + 1, day = 0, hour = 12 })
  return tonumber(os.date('%d', t)) or 31
end

function C.trim(s)
  return (tostring(s or ''):gsub('^%s+', ''):gsub('%s+$', ''))
end

function C.safe(v)
  local s = tostring(v or '')
  s = s:gsub('[\r\n]+', ' ')
  s = s:gsub('"', "'")
  s = s:gsub('#', '')
  s = s:gsub('%[', '[*'):gsub('%]', '*]')
  return s
end

function C.inputSafe(v)
  local s = tostring(v or '')
  s = s:gsub('[\r\n]+', ' ')
  s = s:gsub('"', "'")
  return s
end

local function uid()
  return tostring(os.time()) .. '-' .. tostring(math.random(100000, 999999))
end

local function setText(meter, text)
  SKIN:Bang('!SetOption', meter, 'Text', C.safe(text))
  SKIN:Bang('!UpdateMeter', meter)
end

local function setOpt(meter, opt, value)
  local v = tostring(value):gsub('"', ''):gsub('[\r\n]+', ' ')
  SKIN:Bang('!SetOption', meter, opt, v)
  if meter:match('^Meter') then
    SKIN:Bang('!UpdateMeter', meter)
  end
end

local function setShape(meter, shape)
  setOpt(meter, 'Shape', shape)
end

local function show(meter, on)
  SKIN:Bang(on and '!ShowMeter' or '!HideMeter', meter)
end

local function redraw()
  SKIN:Bang('!Redraw')
end

local function hideToast()
  show('MeterToastBg', false)
  show('MeterToastTeks', false)
  statusUntil = 0
end

local function status(msg, secs)
  msg = C.trim(msg or '')
  if msg == '' then return end
  if #msg > 150 then msg = msg:sub(1, 147) .. '...' end
  setText('MeterToastTeks', msg)
  show('MeterToastBg', true)
  show('MeterToastTeks', true)
  statusUntil = os.time() + (tonumber(secs) or 3)
  redraw()
end

local function fmt(template, values)
  local s = tostring(template or '')
  for k, v in pairs(values or {}) do
    s = s:gsub('{' .. k .. '}', function() return tostring(v) end)
  end
  return s
end

local function copy(key)
  return D.text[key] or DEFAULT_TEXT[key] or ''
end

local function category(i)
  i = math.max(1, math.min(4, tonumber(i) or 1))
  return D.text.categories[i] or DEFAULT_CATEGORIES[i]
end

-- ------------------------------------------------------------------
-- penyimpanan data
-- ------------------------------------------------------------------

local function quoteValue(v)
  return string.format('%q', v)
end

local RESERVED = {}
for word in ('and break do else elseif end false for function goto if in ' ..
  'local nil not or repeat return then true until while'):gmatch('%S+') do
  RESERVED[word] = true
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
    for k, val in pairs(v) do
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

function C.save(data)
  data = data or {}
  data.rev = (tonumber(data.rev) or 0) + 1
  local body = '-- Cat Board: data pengguna. ' ..
    'Jangan diedit saat Rainmeter berjalan.\nreturn ' ..
    serialize(data, 0) .. '\n'
  local f = io.open(C.dataPath, 'w')
  if not f then return false end
  f:write(body)
  f:close()
  return true
end

local function normalizeText(d)
  d.text = type(d.text) == 'table' and d.text or {}
  for k, v in pairs(DEFAULT_TEXT) do
    local s = d.text[k]
    if type(s) ~= 'string' or C.trim(s) == '' then
      d.text[k] = v
    else
      d.text[k] = tostring(s)
      if #d.text[k] > 300 then d.text[k] = d.text[k]:sub(1, 300) end
    end
  end
  d.text.categories = type(d.text.categories) == 'table' and
    d.text.categories or {}
  for i = 1, 4 do
    local s = d.text.categories[i]
    if type(s) ~= 'string' or C.trim(s) == '' then
      s = DEFAULT_CATEGORIES[i]
    end
    if #s > 18 then s = s:sub(1, 18) end
    d.text.categories[i] = s
  end
  while #d.text.categories > 4 do table.remove(d.text.categories) end
end

local function normalize(d)
  d = d or {}
  d.text = type(d.text) == 'table' and d.text or {}
  normalizeText(d)

  d.tasks = type(d.tasks) == 'table' and d.tasks or {}
  d.events = type(d.events) == 'table' and d.events or {}
  d.targets = type(d.targets) == 'table' and d.targets or {}
  d.pomo = type(d.pomo) == 'table' and d.pomo or {}
  d.timer = type(d.timer) == 'table' and d.timer or {}
  d.calendar = type(d.calendar) == 'table' and d.calendar or {}
  d.pomoSettings = type(d.pomoSettings) == 'table' and
    d.pomoSettings or {}
  d.ui = type(d.ui) == 'table' and d.ui or {}

  d.monitor = math.floor(tonumber(d.monitor) or 0)
  if d.monitor < 0 then d.monitor = 0 end

  d.selectedDate = tostring(d.selectedDate or C.today())
  if not parseKey(d.selectedDate) then d.selectedDate = C.today() end

  while #d.tasks > MAX_TASKS do table.remove(d.tasks) end
  for _, t in ipairs(d.tasks) do
    t.id = t.id or uid()
    t.t = tostring(t.t or '')
    if #t.t > 120 then t.t = t.t:sub(1, 120) end
    t.done = t.done and true or false
  end

  while #d.events > 500 do table.remove(d.events) end
  for _, e in ipairs(d.events) do
    e.id = e.id or uid()
    e.d = tostring(e.d or d.selectedDate)
    if not parseKey(e.d) then e.d = C.today() end
    e.tm = tostring(e.tm or '')
    e.t = tostring(e.t or '')
    if #e.t > 160 then e.t = e.t:sub(1, 160) end
  end

  d.pomoSettings.focus = math.floor(tonumber(d.pomoSettings.focus) or 25)
  d.pomoSettings['break'] = math.floor(
    tonumber(d.pomoSettings['break']) or 5)
  if d.pomoSettings.focus < 1 or d.pomoSettings.focus > 180 then
    d.pomoSettings.focus = 25
  end
  if d.pomoSettings['break'] < 1 or d.pomoSettings['break'] > 90 then
    d.pomoSettings['break'] = 5
  end

  d.calendar.source = tostring(d.calendar.source or '')
  if #d.calendar.source > 700 then
    d.calendar.source = d.calendar.source:sub(1, 700)
  end
  d.calendar.refresh = math.floor(tonumber(d.calendar.refresh) or 6)
  if d.calendar.refresh < 1 then d.calendar.refresh = 1 end
  if d.calendar.refresh > 168 then d.calendar.refresh = 168 end
  d.calendar.lastSync = tonumber(d.calendar.lastSync) or 0
  d.calendar.lastTry = tonumber(d.calendar.lastTry) or 0

  while #d.targets > MAX_TARGETS do table.remove(d.targets) end
  for _, target in ipairs(d.targets) do
    target.id = target.id or uid()
    target.name = tostring(target.name or '')
    if #target.name > 80 then target.name = target.name:sub(1, 80) end
    target.date = tostring(target.date or '')
    if target.date ~= '' and not parseKey(target.date) then
      target.date = ''
    end
    target.cat = math.floor(tonumber(target.cat) or 1)
    if target.cat < 1 or target.cat > 4 then target.cat = 1 end
    target.steps = type(target.steps) == 'table' and target.steps or {}
    while #target.steps > MAX_STEPS do table.remove(target.steps) end
    for _, step in ipairs(target.steps) do
      step.id = step.id or uid()
      step.t = tostring(step.t or '')
      if #step.t > 100 then step.t = step.t:sub(1, 100) end
      step.done = step.done and true or false
    end
  end
  if #d.targets == 0 then
    d.targets[1] = {
      id = uid(), name = 'Rapikan meja belajar', date = C.today(),
      cat = 2, steps = {
        { id = uid(), t = 'Kumpulkan buku dan catatan', done = false },
        { id = uid(), t = 'Susun di rak, rapikan kabel', done = false },
        { id = uid(), t = 'Pasang tanaman kecil di meja', done = false },
        { id = uid(), t = 'Ganti air minum kucing', done = false },
        { id = uid(), t = 'Foto meja yang sudah rapi', done = false },
      },
    }
  end
  d.activeTarget = math.floor(tonumber(d.activeTarget) or 1)
  if d.activeTarget < 1 then d.activeTarget = 1 end
  if d.activeTarget > #d.targets then d.activeTarget = 1 end

  if not MODE[d.timer.mode] then d.timer.mode = 'fokus' end
  local total = d.pomoSettings[d.timer.mode == 'fokus' and 'focus' or 'break'] * 60
  d.timer.left = math.max(0, tonumber(d.timer.left) or total)
  d.timer.run = d.timer.run and true or false
  d.timer.endAt = tonumber(d.timer.endAt) or 0

  d.ui.extraTargetUsed = d.ui.extraTargetUsed and true or false
  return d
end

local function seed()
  local t = C.today()
  local focus = 25
  local rehat = 5
  return {
    rev = 1,
    text = {},
    tasks = {
      { id = uid(), t = 'Beri makan kucing', done = true },
      { id = uid(), t = 'Rapikan meja dan buka jendela', done = false },
      { id = uid(), t = 'Tulis tiga hal yang harus selesai', done = false },
      { id = uid(), t = 'Matikan notifikasi selama fokus', done = false },
      { id = uid(), t = 'Siapkan berkas untuk besok', done = false },
    },
    events = {
      { id = uid(), d = t, tm = '09:00', t = 'Beri makan kucing' },
      { id = uid(), d = t, tm = '14:00', t = 'Waktu belajar tenang' },
      { id = uid(), d = addDays(t, 1), tm = '', t = 'Beli tanaman kecil' },
    },
    targets = {
      {
        id = uid(), name = 'Rapikan meja belajar', date = t, cat = 2,
        steps = {
          { id = uid(), t = 'Kumpulkan buku dan catatan', done = false },
          { id = uid(), t = 'Susun di rak, rapikan kabel', done = false },
          { id = uid(), t = 'Pasang tanaman kecil di meja', done = false },
          { id = uid(), t = 'Ganti air minum kucing', done = false },
          { id = uid(), t = 'Foto meja yang sudah rapi', done = false },
        },
      },
    },
    activeTarget = 1,
    pomo = {},
    pomoSettings = { focus = focus, ['break'] = rehat },
    timer = { mode = 'fokus', left = focus * 60, run = false, endAt = 0 },
    calendar = { source = '', refresh = 6, lastSync = 0, lastTry = 0 },
    selectedDate = t,
    monitor = 0,
    ui = {},
  }
end

function C.load()
  local ok, data = false, nil
  local f = io.open(C.dataPath, 'r')
  if f then
    f:close()
    ok, data = pcall(dofile, C.dataPath)
  end
  if ok and type(data) == 'table' then
    return normalize(data)
  end
  local d = normalize(seed())
  C.save(d)
  return d
end

-- ------------------------------------------------------------------
-- kalender iCal/ICS
-- ------------------------------------------------------------------

local function icsUnescape(s)
  s = tostring(s or '')
  s = s:gsub('\\[nN]', ' ')
  s = s:gsub('\\,', ',')
  s = s:gsub('\\;', ';')
  s = s:gsub('\\\\', '\\')
  return s
end

local function icsStamp(y, mo, d, h, mi)
  return string.format('%04d%02d%02dT%02d%02d', y, mo, d, h or 0, mi or 0)
end

local function icsDateKey(y, mo, d)
  return string.format('%04d-%02d-%02d', y, mo, d)
end

-- Zona waktu lokal dipakai untuk mengubah waktu UTC dari feed.
local function localOffset()
  return os.difftime(os.time(os.date('*t')), os.time(os.date('!*t')))
end

local function parseIcsDate(value)
  value = C.trim(value)
  local y, mo, d, h, mi, sec, z =
    value:match('^(%d%d%d%d)(%d%d)(%d%d)T(%d%d)(%d%d)(%d%d?)(Z?)$')
  if not y then
    y, mo, d = value:match('^(%d%d%d%d)(%d%d)(%d%d)$')
    h, mi, sec, z = 0, 0, 0, ''
  end
  y, mo, d = tonumber(y), tonumber(mo), tonumber(d)
  h, mi = tonumber(h) or 0, tonumber(mi) or 0
  if not y or not mo or not d then return nil end
  if mo < 1 or mo > 12 or d < 1 or d > 31 or h > 23 or mi > 59 then
    return nil
  end
  if z == 'Z' then
    local t = os.time({ year = y, month = mo, day = d, hour = h,
      min = mi, sec = 0 }) + localOffset()
    local dt = os.date('*t', t)
    y, mo, d = dt.year, dt.month, dt.day
    h, mi = dt.hour, dt.min
  end
  return {
    y = y, mo = mo, d = d, h = h, mi = mi,
    date = icsDateKey(y, mo, d),
    time = (h == 0 and mi == 0) and '' or string.format('%02d:%02d', h, mi),
    allDay = (value:match('^%d%d%d%d%d%d%d%d$') ~= nil),
    stamp = icsStamp(y, mo, d, h, mi),
  }
end

local function parseIcsLines(body)
  body = tostring(body or '')
  body = body:gsub('\r\n', '\n'):gsub('\r', '\n')
  body = body:gsub('\n[ \t]', '')
  if body:sub(1, 3) == '\239\187\191' then body = body:sub(4) end
  local lines = {}
  for line in body:gmatch('[^\n]+') do
    lines[#lines + 1] = line
  end
  return lines
end

local function parseRule(text)
  local rule = { freq = '', interval = 1, count = 0, untilStamp = '',
    byday = {}, bymonthday = 0 }
  for part in tostring(text or ''):gmatch('[^;]+') do
    local k, v = part:match('^([%u]+)=(.*)$')
    if k then
      k = k:upper()
      if k == 'FREQ' then
        rule.freq = v:upper()
      elseif k == 'INTERVAL' then
        rule.interval = math.max(1, tonumber(v) or 1)
      elseif k == 'COUNT' then
        rule.count = math.max(0, tonumber(v) or 0)
      elseif k == 'UNTIL' then
        local u = parseIcsDate(v)
        if u then rule.untilStamp = u.stamp end
      elseif k == 'BYDAY' then
        for day in v:gmatch('[^,]+') do
          local clean = day:match('([A-Z][A-Z])$')
          if clean then rule.byday[#rule.byday + 1] = clean end
        end
      elseif k == 'BYMONTHDAY' then
        rule.bymonthday = tonumber(v) or 0
      end
    end
  end
  return rule
end

local WEEKDAY = { SU = 1, MO = 2, TU = 3, WE = 4, TH = 5, FR = 6,
  SA = 7 }

local function addMonths(y, mo, d, n)
  local total = y * 12 + (mo - 1) + n
  local ny = math.floor(total / 12)
  local nm = total % 12 + 1
  local dim = daysInMonth(ny, nm)
  if d > dim then d = dim end
  return ny, nm, d
end

local function readIcsEvent(lines)
  local ev = { summary = '', dtstart = nil, dtend = nil, rrule = '',
    exdates = {}, uid = '', status = '' }
  for _, line in ipairs(lines) do
    local name, params, value = line:match('^([^:;]+)([^:]*):(.*)$')
    if name then
      name = name:upper()
      params = tostring(params or ''):upper()
      if name == 'SUMMARY' then
        ev.summary = icsUnescape(value)
      elseif name == 'UID' then
        ev.uid = icsUnescape(value)
      elseif name == 'STATUS' then
        ev.status = C.trim(value):upper()
      elseif name == 'DTSTART' then
        local isDate = params:find('VALUE=DATE', 1, true)
        ev.dtstart = parseIcsDate(value)
        if ev.dtstart then ev.dtstart.allDay = isDate ~= nil end
      elseif name == 'DTEND' then
        ev.dtend = parseIcsDate(value)
        if ev.dtend then ev.dtend.allDay = true end
      elseif name == 'RRULE' then
        ev.rrule = value
      elseif name == 'EXDATE' then
        for part in tostring(value):gmatch('[^,]+') do
          local d = parseIcsDate(part)
          if d then
            ev.exdates[d.date] = true
            ev.exdates[d.stamp] = true
          end
        end
      end
    end
  end
  return ev
end

local function pushIcsEvent(ev, date, time, seen, limit)
  if #icsEvents >= limit then return end
  local s = ev.summary ~= '' and ev.summary or '(Tanpa judul)'
  if #s > 120 then s = s:sub(1, 120) end
  local key = ev.uid .. '|' .. date .. '|' .. time
  if seen[key] then return end
  seen[key] = true
  icsEvents[#icsEvents + 1] = {
    date = date, time = time or '', text = s, source = 'ics',
    uid = ev.uid,
  }
end

local function expandIcsEvent(ev, windowStart, windowEnd, seen, limit)
  if not ev.dtstart or ev.status == 'CANCELLED' then return end
  local start = ev.dtstart
  local startKey = start.date
  local untilEnd = ev.dtend
  local rule = ev.rrule ~= '' and parseRule(ev.rrule) or nil
  local allDay = start.allDay == true

  local function inside(k)
    return k >= windowStart and k <= windowEnd
  end

  local function blocked(date, stamp)
    return ev.exdates[date] == true or ev.exdates[stamp] == true
  end

  local function emit(k, stamp)
    if k < windowStart or k > windowEnd then return end
    if blocked(k, stamp or '') then return end
    pushIcsEvent(ev, k, start.time, seen, limit)
  end

  if not rule then
    if allDay then
      local endKey = untilEnd and untilEnd.date or startKey
      local k = startKey
      local guard = 0
      while k < endKey and guard < 370 do
        emit(k, k:gsub('%-', '') .. 'T0000')
        k = addDays(k, 1)
        guard = guard + 1
      end
      if endKey == startKey then emit(startKey, startKey:gsub('%-', '') .. 'T0000') end
    else
      emit(startKey, start.stamp)
      if untilEnd and untilEnd.date ~= start.date and inside(untilEnd.date) then
        emit(untilEnd.date, untilEnd.stamp)
      end
    end
    return
  end

  local freq = rule.freq
  local interval = rule.interval
  local made = 0
  local guard = 0
  local function addOne(y, mo, d, h, mi)
    if rule.count > 0 and made >= rule.count then return false end
    made = made + 1
    local k = icsDateKey(y, mo, d)
    local stamp = icsStamp(y, mo, d, h, mi)
    if rule.untilStamp ~= '' and stamp > rule.untilStamp then
      return false
    end
    emit(k, stamp)
    return true
  end

  if freq == 'DAILY' then
    local y, mo, d = start.y, start.mo, start.d
    for i = 0, 5000 do
      guard = i
      if rule.count > 0 and made >= rule.count then break end
      local k = icsDateKey(y, mo, d)
      if k > windowEnd then break end
      if not addOne(y, mo, d, start.h, start.mi) then break end
      local t = os.time({ year = y, month = mo, day = d, hour = 12 }) +
        interval * 86400
      local dt = os.date('*t', t)
      y, mo, d = dt.year, dt.month, dt.day
    end
  elseif freq == 'WEEKLY' then
    local base = parseKey(startKey)
    local weekStart = addDays(startKey, -((weekdayOf(startKey) + 5) % 7))
    local ws = parseKey(weekStart)
    local daySet = {}
    if #rule.byday > 0 then
      for _, name in ipairs(rule.byday) do
        local idx = WEEKDAY[name]
        if idx then daySet[(idx + 5) % 7] = true end
      end
    else
      daySet[(weekdayOf(startKey) + 5) % 7] = true
    end
    for w = 0, 1200 do
      guard = w
      local first = addDays(weekStart, w * 7 * interval)
      if first > windowEnd then break end
      for offset = 0, 6 do
        if daySet[offset] then
          local k = addDays(first, offset)
          if k >= startKey and k <= windowEnd then
            local yy, mm, dd = k:match('^(%d%d%d%d)%-(%d%d)%-(%d%d)$')
            if not addOne(tonumber(yy), tonumber(mm), tonumber(dd),
              start.h, start.mi) then
              break
            end
          elseif k > windowEnd then
            break
          end
        end
      end
      if rule.count > 0 and made >= rule.count then break end
      if w > 1200 then break end
    end
    if base and ws then end
  elseif freq == 'MONTHLY' then
    for i = 0, 600 do
      guard = i
      if rule.count > 0 and made >= rule.count then break end
      local y, mo, d = addMonths(start.y, start.mo, start.d, i * interval)
      if rule.bymonthday > 0 then d = rule.bymonthday end
      local dim = daysInMonth(y, mo)
      if d > dim then
        -- Bulan tanpa tanggal 31 dilewati, mengikuti perilaku kalender.
      else
        local k = icsDateKey(y, mo, d)
        if k > windowEnd then break end
        if not addOne(y, mo, d, start.h, start.mi) then break end
      end
    end
  elseif freq == 'YEARLY' then
    for i = 0, 120 do
      guard = i
      if rule.count > 0 and made >= rule.count then break end
      local y = start.y + i * interval
      local k = icsDateKey(y, start.mo, start.d)
      if k > windowEnd then break end
      if not addOne(y, start.mo, start.d, start.h, start.mi) then break end
    end
  end
end

local function parseIcs(body, countOnly)
  local lines = parseIcsLines(body)
  local windowStart = addDays(C.today(), -540)
  local windowEnd = addDays(C.today(), 540)
  local seen = {}
  local limit = countOnly and 0 or 4000
  local events = {}
  local current = nil

  local function finish()
    if not current then return end
    if #current > 0 then
      local ev = readIcsEvent(current)
      if ev.dtstart and ev.status ~= 'CANCELLED' then
        events[#events + 1] = ev
      end
    end
    current = nil
  end

  for _, line in ipairs(lines) do
    local upper = line:upper()
    if upper == 'BEGIN:VEVENT' then
      current = {}
    elseif upper == 'END:VEVENT' then
      finish()
    elseif current then
      current[#current + 1] = line
    end
  end
  finish()
  return events, windowStart, windowEnd, seen, limit
end

local function loadIcsCache()
  icsEvents = {}
  icsDates = {}
  local f = io.open(C.icsPath, 'r')
  if not f then return 0 end
  local body = f:read('*a')
  f:close()
  if not body or not body:find('BEGIN:VCALENDAR') then return 0 end
  local events, windowStart, windowEnd, seen, limit = parseIcs(body, false)
  for _, ev in ipairs(events) do
    expandIcsEvent(ev, windowStart, windowEnd, seen, limit)
  end
  for _, e in ipairs(icsEvents) do
    icsDates[e.date] = true
  end
  return #icsEvents
end

local function writeCalendarSource()
  local f = io.open(C.sourcePath, 'w')
  if not f then return false end
  f:write(C.trim(D.calendar.source))
  f:close()
  return true
end

local function readFile(path)
  local f = io.open(path, 'r')
  if not f then return nil end
  local body = f:read('*a')
  f:close()
  return body
end

-- ------------------------------------------------------------------
-- agenda
-- ------------------------------------------------------------------

local function agendasOn(k)
  local out = {}
  for _, e in ipairs(D.events) do
    if e.d == k then
      out[#out + 1] = { id = e.id, time = e.tm or '', text = e.t or '',
        source = 'manual', date = e.d }
    end
  end
  for _, e in ipairs(icsEvents) do
    if e.date == k then out[#out + 1] = e end
  end
  table.sort(out, function(a, b)
    local at, bt = a.time or '', b.time or ''
    if at ~= bt then return at < bt end
    return tostring(a.text) < tostring(b.text)
  end)
  return out
end

local function eventDates()
  local set = {}
  for _, e in ipairs(D.events) do set[e.d] = true end
  for _, e in ipairs(icsEvents) do set[e.date] = true end
  return set
end

local function agendaValue(e)
  local tm = e.time ~= '' and (e.time .. ' ') or ''
  return tm .. e.text
end

-- Menerima "09:00 Nama acara" atau hanya "Nama acara".
local function parseAgendaInput(v)
  v = C.trim(v or '')
  if v == '' then return nil end
  local h, m, rest = v:match('^(%d%d?)[:%.](%d%d)%s+(.+)$')
  if h then
    local hh, mm = tonumber(h), tonumber(m)
    if hh < 24 and mm < 60 then
      return string.format('%02d:%02d', hh, mm), C.trim(rest)
    end
  end
  return '', v
end

local function parseDateInput(v)
  local s = C.trim(v or '')
  if s == '' then return '' end
  local y, m, d
  if s:match('^%d%d%d%d%-%d%d%-%d%d$') then
    y, m, d = s:match('^(%d%d%d%d)%-(%d%d)%-(%d%d)$')
  else
    s = s:gsub('[/.]', '-')
    d, m, y = s:match('^(%d%d?)%-?(%d%d?)%-?(%d%d%d%d)$')
  end
  if not y then return nil end
  local key = icsDateKey(tonumber(y), tonumber(m), tonumber(d))
  if not parseKey(key) then return nil end
  return key
end

-- ------------------------------------------------------------------
-- ukuran dan gambar
-- ------------------------------------------------------------------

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
      k = keyOf(dt), n = dt.day, out = (dt.month ~= month),
    }
  end
  return cells
end

local function lebarAngka(n)
  return LEBAR_DIGIT[math.floor(n / 10) % 10] + LEBAR_DIGIT[n % 10]
end

local function drawClock(force)
  local n = os.date('*t')
  local minute = n.hour * 60 + n.min
  local second = n.sec or 0
  if force or minute ~= lastMinute then
    lastMinute = minute
    setText('MeterJam', pad(n.hour) .. '  ' .. pad(n.min))
    -- Teks jam rata tengah, jadi pusat celah ikut bergeser sesuai lebar
    -- angka jam dan menit.
    setOpt('MeterJamTitik', 'X',
      JAM_CX + (lebarAngka(n.hour) - lebarAngka(n.min)) / 2)
    setText('MeterTanggal', HARI[(tonumber(os.date('%w')) or 0) + 1] ..
      ', ' .. n.day .. ' ' .. BULAN[n.month] .. ' ' .. n.year)
    setText('MeterSalam', copy('greeting'))
  end
  if force or second ~= lastSecond then
    lastSecond = second
    -- Titik dua berkedip tiap detik, seperti jam digital.
    show('MeterJamTitik', second % 2 == 0)
  end
end

local function targetInfo()
  local target = D.targets[activeTarget]
  local total, done = 0, 0
  if target then
    total = #target.steps
    for _, s in ipairs(target.steps) do
      if s.done then done = done + 1 end
    end
  end
  local pct = 0
  if total > 0 then
    pct = math.floor(done * 100 / total + 0.5)
  end
  return target, total, done, pct
end

local function drawCalendar()
  setText('MeterKalJudul', copy('calendarTitle'))
  setText('MeterKalBulan', BULAN[viewMonth] .. ' ' .. viewYear)
  setText('MeterKalKosong', copy('calendarEmpty'))
  local dayNames = {}
  for part in (copy('weekdays') .. '|'):gmatch('([^|]*)|') do
    dayNames[#dayNames + 1] = C.trim(part)
  end
  for i = 1, 7 do
    setText('MeterKalNama' .. i,
      dayNames[i] ~= '' and dayNames[i] or HARI_SINGKAT[i == 7 and 1 or i + 1])
  end
  calCells = monthCells(viewYear, viewMonth)
  local ev = eventDates()
  local selectedCell, todayCell

  for i = 1, 42 do
    local c = calCells[i]
    setText('MeterKalHari' .. i, tostring(c.n))
    local color = INK
    if c.out then color = '183,161,140,255' end
    if c.k == today and c.k ~= selectedDate then color = '201,128,39,255' end
    if c.k == selectedDate then color = BROWN end
    setOpt('MeterKalHari' .. i, 'FontColor', color)
    show('MeterKalHari' .. i, true)
    show('MeterKalHit' .. i, true)
    show('MeterKalTitik' .. i, ev[c.k] == true)
    if c.k == selectedDate then selectedCell = i end
    if c.k == today then todayCell = i end
  end

  local function calCx(i)
    local col = (i - 1) % 7
    return 80 + 22 + ((480 - 44) / 7) * (col + 0.5)
  end
  local function calCy(i)
    local row = math.floor((i - 1) / 7)
    return 252 + 82 + 32 * (row + 0.5)
  end

  if selectedCell then
    setOpt('MeterKalPilih', 'X', math.floor(calCx(selectedCell) - 21 + 0.5))
    setOpt('MeterKalPilih', 'Y', math.floor(calCy(selectedCell) - 14 + 0.5))
    show('MeterKalPilih', true)
  else
    show('MeterKalPilih', false)
  end
  if todayCell and today ~= selectedDate then
    setOpt('MeterKalHariIni', 'X', math.floor(calCx(todayCell) - 21 + 0.5))
    setOpt('MeterKalHariIni', 'Y', math.floor(calCy(todayCell) - 14 + 0.5))
    show('MeterKalHariIni', true)
  else
    show('MeterKalHariIni', false)
  end

  local list = agendasOn(selectedDate)
  for i = 1, 3 do
    local e = list[i]
    if e then
      setText('MeterKalAcara' .. i,
        e.time ~= '' and e.time or copy('calendarAllDay'))
      local text = e.text
      if i == 3 and #list > 3 then
        text = text .. ' (+' .. (#list - 3) .. ')'
      end
      setText('MeterKalTeks' .. i, text)
      setOpt('MeterKalAcara' .. i, 'FontColor',
        e.source == 'ics' and '126,157,184,255' or ORANGE_DARK)
      show('MeterKalAcaraHit' .. i, true)
      show('MeterKalTitikAcara' .. i, true)
      show('MeterKalAcara' .. i, true)
      show('MeterKalTeks' .. i, true)
    else
      show('MeterKalAcaraHit' .. i, false)
      show('MeterKalTitikAcara' .. i, false)
      show('MeterKalAcara' .. i, false)
      show('MeterKalTeks' .. i, false)
    end
  end
  show('MeterKalKosong', #list == 0)
  drawAgendaStatus(list)
end

-- Status kalender dipakai juga oleh toast singkat saat memilih tanggal.
function drawAgendaStatus(list)
  if list and #list > 0 then
    setOpt('MeterKalTambahHit', 'ToolTipText',
      #list .. ' acara pada ' .. longDate(selectedDate))
  else
    setOpt('MeterKalTambahHit', 'ToolTipText',
      'Tambah acara pada ' .. longDate(selectedDate))
  end
end

local function drawTodos()
  setText('MeterTodoJudul', copy('todoTitle'))
  setText('MeterTodoTanggal', fmt(copy('todoDate'), {
    date = shortDate(today), long = longDate(today),
  }))
  setText('MeterTodoInput', copy('todoAdd'))
  setText('MeterTodoFooter', copy('todoFooter'))
  setText('MeterTodoKosong', copy('todoEmpty'))

  local total, done = #D.tasks, 0
  for _, t in ipairs(D.tasks) do
    if t.done then done = done + 1 end
  end
  setText('MeterTodoProgres', fmt(copy('todoProgress'), {
    done = done, total = total, active = total - done,
  }))
  setText('MeterBadgeTeks', done .. '/' .. total)

  visibleTasks = {}
  for index, t in ipairs(D.tasks) do
    visibleTasks[#visibleTasks + 1] = { index = index, task = t }
  end

  for slot = 1, MAX_TASKS do
    local entry = visibleTasks[slot]
    if entry then
      local t = entry.task
      setText('MeterTodoTeks' .. slot, t.t)
      setOpt('MeterTodoTeks' .. slot, 'FontColor',
        t.done and MUTED or INK)
      setText('MeterTodoCek' .. slot, t.done and 'v' or '')
      show('MeterTodoBaris' .. slot, true)
      show('MeterTodoKotak' .. slot, true)
      show('MeterTodoCek' .. slot, true)
      show('MeterTodoTeks' .. slot, true)
      show('MeterTodoHapus' .. slot, true)
      show('MeterTodoCekHit' .. slot, true)
      show('MeterTodoHapusHit' .. slot, true)
    else
      show('MeterTodoBaris' .. slot, false)
      show('MeterTodoKotak' .. slot, false)
      show('MeterTodoCek' .. slot, false)
      show('MeterTodoTeks' .. slot, false)
      show('MeterTodoHapus' .. slot, false)
      show('MeterTodoCekHit' .. slot, false)
      show('MeterTodoHapusHit' .. slot, false)
    end
  end
  show('MeterTodoKosong', #visibleTasks == 0)
end

local function drawTarget()
  local target, total, done, pct = targetInfo()
  setText('MeterTargetJudul', copy('targetTitle'))
  setText('MeterTargetCount', fmt(copy('targetCount'), {
    i = activeTarget, n = #D.targets,
  }))
  setText('MeterTargetHapus', copy('targetDelete'))
  setText('MeterTargetSelesai', copy('targetDone'))
  setText('MeterTargetLangkahLabel', copy('targetStepLabel'))
  setText('MeterTargetHint', copy('targetHint'))
  setText('MeterTargetTambah', copy('targetMilestoneAdd'))
  setText('MeterTargetKosong', copy('targetEmpty'))
  setText('MeterTargetPersen', pct .. '%')
  setText('MeterTargetProgresTeks', fmt(copy('targetProgress'), {
    done = done, total = total, pct = pct,
  }))

  if target then
    if C.trim(target.name) ~= '' then
      setText('MeterTargetNama', target.name)
      setOpt('MeterTargetNama', 'FontColor', INK)
    else
      setText('MeterTargetNama', copy('targetName'))
      setOpt('MeterTargetNama', 'FontColor', MUTED)
    end
    if target.date ~= '' then
      setText('MeterTargetTanggal', shortMonthDate(target.date))
      setOpt('MeterTargetTanggal', 'FontColor', INK_SOFT)
    else
      setText('MeterTargetTanggal', copy('targetDate'))
      setOpt('MeterTargetTanggal', 'FontColor', MUTED)
    end
    setOpt('MeterTargetChipPilih', 'X', 590 + 22 + (target.cat - 1) * 118)
    setOpt('MeterTargetChipPilih', 'Y', 442 + 102)
    show('MeterTargetChipPilih', true)
  else
    show('MeterTargetChipPilih', false)
  end

  for i = 1, 4 do
    setText('MeterTargetKategori' .. i, category(i))
  end

  local maxBar = 616
  if pct > 0 then
    setShape('MeterTargetBar',
      'Rectangle 0,0,' .. math.floor(maxBar * pct / 100 + 0.5) ..
      ',10,5 | Fill Color 232,163,61,255 | StrokeWidth 0')
    setOpt('MeterTargetBar', 'X', 590 + 22)
    setOpt('MeterTargetBar', 'Y', 442 + 460)
    show('MeterTargetBar', true)
  else
    show('MeterTargetBar', false)
  end

  local steps = target and target.steps or {}
  for i = 1, MAX_STEPS do
    local step = steps[i]
    if step then
      setText('MeterTargetStepTeks' .. i, step.t)
      setOpt('MeterTargetStepTeks' .. i, 'FontColor',
        step.done and MUTED or INK)
      setText('MeterTargetStepCek' .. i, step.done and 'v' or '')
      show('MeterTargetStepBaris' .. i, true)
      show('MeterTargetStepKotak' .. i, true)
      show('MeterTargetStepCek' .. i, true)
      show('MeterTargetStepTeks' .. i, true)
      show('MeterTargetStepHapus' .. i, true)
      show('MeterTargetStepCekHit' .. i, true)
      show('MeterTargetStepHapusHit' .. i, true)
    else
      show('MeterTargetStepBaris' .. i, false)
      show('MeterTargetStepKotak' .. i, false)
      show('MeterTargetStepCek' .. i, false)
      show('MeterTargetStepTeks' .. i, false)
      show('MeterTargetStepHapus' .. i, false)
      show('MeterTargetStepCekHit' .. i, false)
      show('MeterTargetStepHapusHit' .. i, false)
    end
  end
  show('MeterTargetKosong', total == 0)

  -- Plakat target di rak atas mengikuti target yang sama.
  setText('MeterSignJudul', copy('signTitle'))
  setText('MeterSignJumlah', done .. '/' .. total)
  setText('MeterSignPersen', pct .. '%')
  setText('MeterSignFooter', copy('signDone'))
  if pct > 0 then
    setShape('MeterSignBar',
      'Rectangle 0,0,' .. math.floor(188 * pct / 100 + 0.5) ..
      ',8,4 | Fill Color 232,163,61,255 | StrokeWidth 0')
    setOpt('MeterSignBar', 'X', 566 + 24)
    setOpt('MeterSignBar', 'Y', 46 + 114)
    show('MeterSignBar', true)
  else
    show('MeterSignBar', false)
  end
end

local function drawQuote()
  setText('MeterQuoteTeks', copy('quote'))
  setText('MeterQuoteKecil', copy('quoteNote'))
end

local function drawCat()
  setText('MeterCatBubble', copy('catBubble'))
  setText('MeterCatHint', copy('catBubbleHint'))
end

local function drawTimer(force)
  local focus = D.pomoSettings.focus
  local rehat = D.pomoSettings['break']
  local totalMinutes = timerMode == 'fokus' and focus or rehat
  local total = totalMinutes * 60
  local s = math.max(0, math.ceil(timerLeft))
  local txt = pad(math.floor(s / 60)) .. ':' .. pad(s % 60)
  local progress = 0
  if total > 0 then
    progress = (total - math.max(0, timerLeft)) / total
  end
  if progress < 0 then progress = 0 elseif progress > 1 then progress = 1 end

  if force or txt ~= lastTimerText or timerMode ~= lastTimerMode or
     timerRun ~= lastTimerRun then
    lastTimerText = txt
    lastTimerMode = timerMode
    lastTimerRun = timerRun
    setText('MeterPomoJam', txt)
    setText('MeterPomoJudul', copy('pomodoroTitle'))
    setText('MeterPomoFokus', copy('pomodoroFocus'))
    setText('MeterPomoIstirahat', copy('pomodoroBreak'))
    setText('MeterPomoReset', copy('pomodoroReset'))
    setText('MeterPomoHint', fmt(copy('pomodoroHint'), {
      focus = focus, ['break'] = rehat,
    }))
    setText('MeterPomoSesi', fmt(copy('pomodoroSession'), {
      n = tonumber(D.pomo[today]) or 0, focus = focus, ['break'] = rehat,
    }))

    local label = copy('pomodoroStart')
    if timerRun then
      label = copy('pomodoroPause')
    elseif timerLeft < total then
      label = copy('pomodoroResume')
    end
    setText('MeterPomoMulai', label)

    if timerMode == 'fokus' then
      show('MeterPomoTabFokusBg', true)
      show('MeterPomoTabIstirahatBg', false)
      setOpt('MeterPomoFokus', 'FontColor', CREAM)
      setOpt('MeterPomoIstirahat', 'FontColor', INK_SOFT)
    else
      show('MeterPomoTabFokusBg', false)
      show('MeterPomoTabIstirahatBg', true)
      setOpt('MeterPomoFokus', 'FontColor', INK_SOFT)
      setOpt('MeterPomoIstirahat', 'FontColor', CREAM)
    end

    local w = math.floor(512 * progress + 0.5)
    if w > 0 then
      setShape('MeterPomoBar',
        'Rectangle 0,0,' .. w ..
        ',8,4 | Fill Color 232,163,61,255 | StrokeWidth 0')
      setOpt('MeterPomoBar', 'X', 1280 + 24)
      setOpt('MeterPomoBar', 'Y', 252 + 326)
      show('MeterPomoBar', true)
    else
      show('MeterPomoBar', false)
    end
    redraw()
  end
end

local function drawStatic()
  setText('MeterTargetNama', '')
  setText('MeterVersi', copy('versionText'))
  drawQuote()
  drawCat()
end

local function drawAll()
  drawStatic()
  drawClock(true)
  drawCalendar()
  drawTodos()
  drawTarget()
  drawTimer(true)
end

-- ------------------------------------------------------------------
-- timer
-- ------------------------------------------------------------------

local function timerTotal()
  return (timerMode == 'fokus' and D.pomoSettings.focus or
    D.pomoSettings['break']) * 60
end

local function persistTimer()
  D.timer = {
    mode = timerMode,
    left = math.max(0, math.floor(timerLeft + 0.5)),
    run = timerRun and true or false,
    endAt = timerEnd,
  }
  C.save(D)
end

local function finishTimer()
  local finished = timerMode
  timerRun = false
  timerLeft = 0
  timerEnd = 0
  if finished == 'fokus' then
    D.pomo[today] = (tonumber(D.pomo[today]) or 0) + 1
    timerMode = 'rehat'
  else
    timerMode = 'fokus'
  end
  timerLeft = timerTotal()
  persistTimer()
  drawTimer(true)
  status('Sesi ' .. MODE[finished].label:lower() ..
    ' selesai. Waktunya ' .. MODE[timerMode].label:lower() .. '.', 5)
end

local function tickTimer()
  if not timerRun then return end
  local left = timerEnd - os.time()
  if left <= 0 then
    finishTimer()
    return
  end
  timerLeft = left
  drawTimer(false)
end

function ToggleTimer()
  if timerRun then
    timerLeft = math.max(0, timerEnd - os.time())
    timerRun = false
    timerEnd = 0
    persistTimer()
    drawTimer(true)
    status('Timer dijeda.', 2)
  else
    if timerLeft <= 0 then timerLeft = timerTotal() end
    timerRun = true
    timerEnd = os.time() + math.ceil(timerLeft)
    persistTimer()
    drawTimer(true)
    status(MODE[timerMode].label .. ' dimulai.', 2)
  end
end

function ResetTimer()
  timerRun = false
  timerEnd = 0
  timerLeft = timerTotal()
  persistTimer()
  drawTimer(true)
  status('Timer diatur ulang.', 2)
end

function SetTimerMode(mode)
  if not MODE[mode] then return end
  timerMode = mode
  timerRun = false
  timerEnd = 0
  timerLeft = timerTotal()
  persistTimer()
  drawTimer(true)
  status('Mode ' .. MODE[mode].label:lower() .. ' siap.', 2)
end

-- ------------------------------------------------------------------
-- input teks
-- ------------------------------------------------------------------

function openInput(mode, ref, x, y, w, h, size, value)
  inputMode, inputRef = mode, ref
  setOpt('MeasureInput', 'X', x)
  setOpt('MeasureInput', 'Y', y)
  setOpt('MeasureInput', 'W', w)
  setOpt('MeasureInput', 'H', h)
  setOpt('MeasureInput', 'FontFace', 'Fredoka')
  setOpt('MeasureInput', 'FontSize', size)
  setOpt('MeasureInput', 'DefaultValue', C.inputSafe(value or ''))
  setShape('MeterInputFrame',
    'Rectangle 0,0,' .. w .. ',' .. h ..
    ',8 | Fill Color 255,250,241,255 | StrokeWidth 1.6 | ' ..
    'Stroke Color 232,163,61,255')
  setOpt('MeterInputFrame', 'X', x)
  setOpt('MeterInputFrame', 'Y', y)
  show('MeterInputFrame', true)
  redraw()
  SKIN:Bang('!CommandMeasure', 'MeasureInput', 'ExecuteBatch 1-2')
end

function CancelInput()
  inputMode, inputRef = nil, nil
  show('MeterInputFrame', false)
  redraw()
end

local function openCopyInput(key)
  local value = copy(key)
  if key:match('^category%d$') then
    value = category(tonumber(key:match('%d')))
  end
  openInput('copy', key, 700, 360, 440, 36, 10.5, value)
end

function EditCopy(key)
  openCopyInput(tostring(key or ''))
end

function EditGreeting()
  openCopyInput('greeting')
end

function EditTimerLabel()
  openInput('timer_labels', nil, 1300, 430, 460, 36, 9.5,
    copy('pomodoroStart') .. ' | ' .. copy('pomodoroPause') .. ' | ' ..
    copy('pomodoroResume'))
end

function AturDurasiPomodoro()
  openInput('timer_durations', nil, 1300, 430, 460, 36, 9.5,
    D.pomoSettings.focus .. ' | ' .. D.pomoSettings['break'])
end

function KalenderSumber()
  openInput('calendar_source', nil, 100, 330, 440, 36, 9.5,
    D.calendar.source or '')
end

function KalenderInterval()
  openInput('calendar_refresh', nil, 100, 330, 440, 36, 9.5,
    tostring(D.calendar.refresh))
end

-- ------------------------------------------------------------------
-- aksi kalender
-- ------------------------------------------------------------------

function SinkronKalender()
  local source = C.trim(D.calendar.source)
  if source == '' then
    status('Isi sumber iCal/ICS terlebih dahulu.', 4)
    KalenderSumber()
    return
  end
  if syncing then
    status('Sinkron kalender masih berjalan.', 3)
    return
  end
  writeCalendarSource()
  D.calendar.lastTry = os.time()
  C.save(D)
  syncing = true
  SKIN:Bang('!CommandMeasure', 'MeasureKalender', 'Run')
  status('Menyinkronkan kalender...', 3)
end

function SinkronSelesai()
  syncing = false
  local result = C.trim(readFile(C.statusPath) or '')
  local kind, message = result:match('^(%u+)|(.*)$')
  if kind == 'OK' then
    local count = loadIcsCache()
    D.calendar.lastSync = os.time()
    C.save(D)
    drawCalendar()
    status('Kalender tersinkron: ' .. count .. ' acara.', 4)
  elseif kind == 'KOSONG' then
    status('Sumber kalender belum diisi.', 4)
  elseif kind == 'GAGAL' then
    D.calendar.lastSync = os.time()
    C.save(D)
    status('Sinkron gagal: ' .. tostring(message or ''), 6)
  else
    status('Sinkron kalender selesai tanpa hasil.', 4)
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
  if idx < 1 or idx > 42 or not calCells[idx] then return end
  selectedDate = calCells[idx].k
  D.selectedDate = selectedDate
  local d = parseKey(selectedDate)
  viewYear, viewMonth = d.year, d.month
  C.save(D)
  drawCalendar()
  status(shortDate(selectedDate) .. ' dipilih.', 2)
end

function GoToday()
  today = C.today()
  selectedDate = today
  D.selectedDate = today
  local d = parseKey(today)
  viewYear, viewMonth = d.year, d.month
  C.save(D)
  drawClock(true)
  drawTodos()
  drawCalendar()
  drawTimer(true)
  status('Kembali ke hari ini.', 2)
end

function TambahAcara()
  openInput('agenda_add', nil, 110, 540, 340, 34, 9.5, '')
end

function KlikAcara(slot)
  local e = agendasOn(selectedDate)[tonumber(slot) or 0]
  if not e then return end
  if e.source == 'ics' then
    status(shortDate(selectedDate) .. ': ' .. agendaValue(e) ..
      ' (dari iCal/ICS)', 5)
    return
  end
  openInput('agenda_edit', e.id, 110, 540, 380, 36, 9.5, agendaValue(e))
end

function HapusAcara(slot)
  local e = agendasOn(selectedDate)[tonumber(slot) or 0]
  if not e then return end
  if e.source == 'ics' then
    status('Acara iCal/ICS hanya bisa diubah di sumber kalender.', 4)
    return
  end
  for i, item in ipairs(D.events) do
    if item.id == e.id then
      table.remove(D.events, i)
      break
    end
  end
  C.save(D)
  drawCalendar()
  status('Acara dihapus.', 2)
end

-- ------------------------------------------------------------------
-- aksi to-do
-- ------------------------------------------------------------------

function AddTask()
  if #D.tasks >= MAX_TASKS then
    status('Daftar tugas penuh (5).', 3)
    return
  end
  openInput('task_add', nil, 100, 906, 360, 36, 10, '')
end

function EditVisibleTask(slot)
  local entry = visibleTasks[tonumber(slot) or 0]
  if not entry then return end
  openInput('task_edit', entry.index, 100,
    700 + (tonumber(slot) - 1) * 40, 360, 36, 10, entry.task.t)
end

function ToggleVisibleTask(slot)
  local entry = visibleTasks[tonumber(slot) or 0]
  if not entry then return end
  entry.task.done = not entry.task.done
  C.save(D)
  drawTodos()
  drawTarget()
  status(entry.task.done and 'Tugas selesai.' or 'Tugas dibuka lagi.', 2)
end

function DeleteVisibleTask(slot)
  local entry = visibleTasks[tonumber(slot) or 0]
  if not entry then return end
  table.remove(D.tasks, entry.index)
  C.save(D)
  drawTodos()
  status('Tugas dihapus.', 2)
end

-- ------------------------------------------------------------------
-- aksi target
-- ------------------------------------------------------------------

function PrevTarget()
  if #D.targets <= 1 then
    status('Baru ada satu target. Klik kanan angka target untuk menambah.', 4)
    return
  end
  activeTarget = activeTarget - 1
  if activeTarget < 1 then activeTarget = #D.targets end
  D.activeTarget = activeTarget
  C.save(D)
  drawTarget()
  status('Target ' .. activeTarget .. ' dari ' .. #D.targets .. '.', 2)
end

function NewTarget()
  if #D.targets >= MAX_TARGETS then
    status('Target penuh (8). Hapus satu dahulu.', 3)
    return
  end
  D.targets[#D.targets + 1] = {
    id = uid(), name = '', date = '', cat = 1,
    steps = {},
  }
  activeTarget = #D.targets
  D.activeTarget = activeTarget
  C.save(D)
  drawTarget()
  status('Target baru ditambahkan. Klik nama untuk mengubahnya.', 4)
end

function HapusTarget()
  if #D.targets <= 1 then
    status('Target terakhir tidak dihapus. Gunakan tombol Selesai.', 4)
    return
  end
  table.remove(D.targets, activeTarget)
  if activeTarget > #D.targets then activeTarget = #D.targets end
  D.activeTarget = activeTarget
  C.save(D)
  drawTarget()
  status('Target dihapus.', 2)
end

function SelesaiTarget()
  local target = D.targets[activeTarget]
  if not target then return end
  if #target.steps == 0 then
    status('Target ini belum punya langkah.', 3)
    return
  end
  for _, step in ipairs(target.steps) do step.done = true end
  C.save(D)
  drawTarget()
  status('Semua langkah target dicentang.', 3)
end

function EditTargetName()
  local target = D.targets[activeTarget]
  if not target then return end
  openInput('target_name', nil, 610, 500, 380, 36, 10.5, target.name)
end

function EditTargetDate()
  local target = D.targets[activeTarget]
  if not target then return end
  openInput('target_date', nil, 1002, 496, 232, 36, 9.5,
    target.date ~= '' and shortMonthDate(target.date) or '')
end

function PilihKategori(i)
  local target = D.targets[activeTarget]
  i = tonumber(i) or 0
  if not target or i < 1 or i > 4 then return end
  target.cat = i
  C.save(D)
  drawTarget()
  status('Kategori target: ' .. category(i) .. '.', 2)
end

function EditKategori(i)
  i = tonumber(i) or 0
  if i < 1 or i > 4 then return end
  openCopyInput('category' .. i)
end

function TambahStep()
  local target = D.targets[activeTarget]
  if not target then return end
  if #target.steps >= MAX_STEPS then
    status('Langkah penuh (6). Hapus satu dahulu.', 3)
    return
  end
  openInput('step_add', nil, 610, 840, 500, 34, 9.5, '')
end

function EditStep(i)
  local target = D.targets[activeTarget]
  i = tonumber(i) or 0
  if not target or not target.steps[i] then return end
  openInput('step_edit', i, 610,
    604 + (i - 1) * 38, 500, 32, 9.5, target.steps[i].t)
end

function ToggleStep(i)
  local target = D.targets[activeTarget]
  i = tonumber(i) or 0
  if not target or not target.steps[i] then return end
  target.steps[i].done = not target.steps[i].done
  C.save(D)
  drawTarget()
  status(target.steps[i].done and 'Langkah selesai.' or
    'Langkah dibuka lagi.', 2)
end

function HapusStep(i)
  local target = D.targets[activeTarget]
  i = tonumber(i) or 0
  if not target or not target.steps[i] then return end
  table.remove(target.steps, i)
  C.save(D)
  drawTarget()
  status('Langkah dihapus.', 2)
end

-- ------------------------------------------------------------------
-- commit input
-- ------------------------------------------------------------------

function CommitInput()
  if not inputMeasure then return end
  local v = C.trim(inputMeasure:GetStringValue())
  local mode, ref = inputMode, inputRef
  inputMode, inputRef = nil, nil
  show('MeterInputFrame', false)
  redraw()

  if mode == 'copy' then
    if v == '' then return end
    if ref:match('^category%d$') then
      local i = tonumber(ref:match('%d'))
      D.text.categories[i] = v:sub(1, 18)
    else
      D.text[ref] = v:sub(1, 160)
    end
    C.save(D)
    drawAll()
    status('Tulisan diperbarui.', 2)
    return
  end

  if not mode or v == '' then
    if mode == 'target_date' or mode == 'calendar_source' then
      -- Tanggal dan sumber kalender boleh dikosongkan.
    else
      return
    end
  end

  if mode == 'calendar_source' then
    D.calendar.source = v:sub(1, 700)
    writeCalendarSource()
    D.calendar.lastSync = 0
    D.calendar.lastTry = 0
    C.save(D)
    status('Sumber kalender disimpan.', 2)
    if D.calendar.source ~= '' then SinkronKalender() end
  elseif mode == 'calendar_refresh' then
    local n = tonumber(v)
    if not n or n < 1 or n > 168 then
      status('Interval harus 1-168 jam.', 4)
      return
    end
    D.calendar.refresh = math.floor(n)
    C.save(D)
    status('Interval sinkron: ' .. D.calendar.refresh .. ' jam.', 2)
  elseif mode == 'timer_labels' then
    local a, b, c = v:match('^(.-)%s*|%s*(.-)%s*|%s*(.+)$')
    a, b, c = C.trim(a or ''), C.trim(b or ''), C.trim(c or '')
    if a == '' or b == '' or c == '' then
      status('Format: Mulai | Jeda | Lanjut', 4)
      return
    end
    D.text.pomodoroStart = a:sub(1, 24)
    D.text.pomodoroPause = b:sub(1, 24)
    D.text.pomodoroResume = c:sub(1, 24)
    C.save(D)
    drawTimer(true)
    status('Label tombol timer diperbarui.', 2)
  elseif mode == 'timer_durations' then
    local a, b = v:match('^(.-)%s*|%s*(.-)$')
    local f, r = tonumber(C.trim(a or '')), tonumber(C.trim(b or ''))
    if not f or not r or f < 1 or f > 180 or r < 1 or r > 90 then
      status('Format: menit fokus | menit rehat (1-180 / 1-90).', 5)
      return
    end
    D.pomoSettings.focus = math.floor(f)
    D.pomoSettings['break'] = math.floor(r)
    timerRun = false
    timerEnd = 0
    timerLeft = timerTotal()
    persistTimer()
    C.save(D)
    drawTimer(true)
    status('Durasi timer diperbarui.', 2)
  elseif mode == 'task_add' then
    if #D.tasks >= MAX_TASKS then
      status('Daftar tugas penuh (5).', 3)
      return
    end
    D.tasks[#D.tasks + 1] = { id = uid(), t = v, done = false }
    C.save(D)
    drawTodos()
    status('Tugas ditambahkan.', 2)
  elseif mode == 'task_edit' then
    local t = D.tasks[ref or 0]
    if not t then return end
    t.t = v
    C.save(D)
    drawTodos()
    status('Tugas diubah.', 2)
  elseif mode == 'agenda_add' or mode == 'agenda_edit' then
    local tm, text = parseAgendaInput(v)
    if not text or text == '' then
      status('Format acara: 09:00 Nama acara.', 4)
      return
    end
    if mode == 'agenda_edit' then
      local found = nil
      for _, e in ipairs(D.events) do
        if e.id == ref then found = e; break end
      end
      if not found then return end
      found.tm, found.t = tm, text
      selectedDate = found.d
    else
      D.events[#D.events + 1] = {
        id = uid(), d = selectedDate, tm = tm, t = text,
      }
    end
    D.selectedDate = selectedDate
    C.save(D)
    drawCalendar()
    status(mode == 'agenda_edit' and 'Acara diubah.' or
      'Acara ditambahkan.', 2)
  elseif mode == 'target_name' then
    local target = D.targets[activeTarget]
    if not target then return end
    target.name = v:sub(1, 80)
    C.save(D)
    drawTarget()
    status('Nama target diubah.', 2)
  elseif mode == 'target_date' then
    local target = D.targets[activeTarget]
    if not target then return end
    local key = parseDateInput(v)
    if key == nil then
      status('Format tanggal: dd-mm-yyyy. Kosongkan untuk menghapus.', 5)
      return
    end
    target.date = key
    C.save(D)
    drawTarget()
    status('Tanggal target diubah.', 2)
  elseif mode == 'step_add' then
    local target = D.targets[activeTarget]
    if not target then return end
    if #target.steps >= MAX_STEPS then
      status('Langkah penuh (6).', 3)
      return
    end
    target.steps[#target.steps + 1] = {
      id = uid(), t = v, done = false,
    }
    C.save(D)
    drawTarget()
    status('Langkah ditambahkan.', 2)
  elseif mode == 'step_edit' then
    local target = D.targets[activeTarget]
    local step = target and target.steps[ref or 0]
    if not step then return end
    step.t = v
    C.save(D)
    drawTarget()
    status('Langkah diubah.', 2)
  end
end

-- ------------------------------------------------------------------
-- monitor dan siklus hidup
-- ------------------------------------------------------------------

function PindahMonitor()
  D.monitor = layar.nextIndex(D.monitor or 0)
  appliedMonitor = D.monitor
  C.save(D)
  layar.applyCurrent(0, 0, appliedMonitor)
  redrawPending = true
  monitorSignature = layar.signature()
  lastMonitorCheck = os.time()
  status('Pindah ke monitor ' .. tostring(D.monitor), 2)
end

function Initialize()
  layar = dofile(SKIN:GetVariable('@') .. 'Lua\\layar.lua')
  local settings = SKIN:GetVariable('SETTINGSPATH', '')
  if settings == '' then
    settings = (os.getenv('APPDATA') or '') .. '\\Rainmeter\\'
  end
  C.dataPath = settings .. 'CatBoard.data.lua'
  C.icsPath = settings .. 'CatBoard.kalender.ics'
  C.statusPath = settings .. 'CatBoard.kalender.status'
  C.sourcePath = settings .. 'CatBoard.kalender.txt'

  D = C.load()
  inputMeasure = SKIN:GetMeasure('MeasureInput')
  math.randomseed(os.time() + math.floor((os.clock() % 1) * 100000))

  today = C.today()
  selectedDate = D.selectedDate or today
  if not parseKey(selectedDate) then selectedDate = today end
  D.selectedDate = selectedDate
  local sd = parseKey(selectedDate)
  viewYear, viewMonth = sd.year, sd.month

  activeTarget = D.activeTarget or 1
  if activeTarget < 1 or activeTarget > #D.targets then activeTarget = 1 end

  loadIcsCache()

  local tm = D.timer or {}
  timerMode = MODE[tm.mode] and tm.mode or 'fokus'
  timerLeft = tonumber(tm.left) or timerTotal()
  timerRun = tm.run and true or false
  timerEnd = tonumber(tm.endAt) or 0
  if timerRun and timerEnd <= os.time() then
    timerLeft = 0
    finishTimer()
  elseif timerRun then
    timerLeft = math.max(0, timerEnd - os.time())
  end

  appliedMonitor = D.monitor or 0
  layar.applyCurrent(0, 0, appliedMonitor)
  monitorSignature = layar.signature()
  lastMonitorCheck = os.time()
  syncCheckAt = os.time() + 8

  drawAll()
  if D.calendar.source ~= '' then
    setOpt('MeterKalTambahHit', 'ToolTipText',
      'Tambah acara. Sumber iCal: ' .. D.calendar.source)
  end
  hideToast()
  show('MeterInputFrame', false)
  redraw()
end

function Update()
  local now = os.time()
  if redrawPending then
    -- Skala baru dari !SetZoomFactor baru siap pada siklus berikutnya.
    redrawPending = false
    SKIN:Bang('!Redraw')
  end
  local d = C.today()
  if d ~= today then
    local old = today
    today = d
    if selectedDate == old then
      selectedDate = d
      D.selectedDate = d
      local sd = parseKey(d)
      viewYear, viewMonth = sd.year, sd.month
    end
    C.save(D)
    drawClock(true)
    drawTodos()
    drawCalendar()
    drawTimer(true)
  end

  drawClock(false)
  tickTimer()

  if statusUntil > 0 and now >= statusUntil then
    hideToast()
    redraw()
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
      redrawPending = true
      monitorSignature = sig
    end
  end

  if not syncing and D.calendar.source ~= '' and now >= syncCheckAt then
    local due = D.calendar.refresh * 3600
    if D.calendar.lastSync <= 0 or
       now - math.max(D.calendar.lastSync, D.calendar.lastTry) >= due then
      syncCheckAt = now + 60
      SinkronKalender()
    end
  end
end
