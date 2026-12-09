-- classicboard.lua - logika papan Classic Board
--
-- Kanvas 1920x1050 digambar oleh wallpaper.png. Skrip ini mengurus data
-- pengguna, jam, sapaan, cuaca Open-Meteo, kalender iCal/ICS, to-do
-- bertanggal, Pomodoro, target menit, produktivitas, musik, jurnal,
-- kutipan, dan seluruh teks yang bisa diedit.
--
-- Data pengguna: %APPDATA%\Rainmeter\ClassicBoard.data.lua
-- Cache kalender: %APPDATA%\Rainmeter\ClassicBoard.kalender.ics
-- Cache cuaca: %APPDATA%\Rainmeter\ClassicBoard.cuaca.txt
-- Berkas ini hanya memakai ASCII. Derajat ditulis sebagai [\x00B0]
-- (karakter Rainmeter) supaya tidak bergantung encoding berkas Lua.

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
local sorotUntil = 0
local appliedMonitor, monitorSignature, lastMonitorCheck = 0, '', 0
local syncCheckAt = 0
local weatherCheckAt = 0
local syncing = false
local syncingWeather = false
local redrawPending = false

local weatherData = nil
local weatherError = false
local lastWeatherIcon = ''

local lastMusicSig = ''
local lastMusicStatus = -1
local lastVolumeText = ''

local MAX_TASKS = 24
local VISIBLE_TASKS = 8
local MAX_EVENTS = 500
local VERSION = '1.0.0'

local RES = ''
local DEG = '[\\x00B0]'
local POMO_MAX = 180
local REHAT_MAX = 90

-- Ukuran Fredoka Bold 72 pt di kartu jam. Titik dua duduk di tengah
-- celah dua spasi setelah angka jam.
local JAM_X = 76
local DIGIT_W = { [0] = 54, 36, 54, 54, 53, 48, 50, 51, 51, 49 }
local SPACE_W = 23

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

local TAB_LABEL = {
  today = 'tabToday', tomorrow = 'tabTomorrow', week = 'tabWeek',
}

local DEFAULT_TEXT = {
  brand = 'PurrlyPulse',
  chipSuffix = '!',
  greeting = 'Selamat {waktu}, {kucing}!',
  heroSub = 'Waktunya tetap fokus dan produktif!',
  heroSummary = '{tugas} tugas selesai - {sesi} sesi fokus',
  btnFocus = 'Mulai Fokus',
  btnTarget = 'Atur Target',
  navDashboard = 'Dashboard',
  navTasks = 'Task Manager',
  navHabits = 'Habit Tracker',
  navStats = 'Productivity',
  navSettings = 'Settings',
  shortcutTitle = 'Pintasan',
  shortNotes = 'Catatan',
  shortStudy = 'Belajar',
  shortProject = 'Proyek',
  shortSchedule = 'Jadwal',
  shortStats = 'Statistik',
  shortMore = 'Lainnya',
  weatherTitle = 'Cuaca',
  wxTemp = '{suhu}' .. DEG .. 'C',
  wxDetail = 'Terasa {terasa}' .. DEG .. 'C - Lembap {lemba}%',
  wxHighLow = 'Tinggi {tinggi}' .. DEG .. ' - Rendah {rendah}' .. DEG,
  wxSunrise = 'Terbit',
  wxSunset = 'Terbenam',
  wxRain = 'Hujan',
  wxUpdated = 'Diperbarui {jam}',
  wxLoading = 'Memuat cuaca...',
  wxUnavailable = 'Cuaca belum tersedia',
  calendarTitle = 'Kalender',
  calendarAdd = '+ Acara',
  calendarAgenda = 'Agenda',
  calendarEmpty = 'Belum ada acara. Klik + Acara untuk menambah.',
  calendarAllDay = 'Hari',
  calendarSync = 'Sinkron',
  weekdays = 'Sen|Sel|Rab|Kam|Jum|Sab|Min',
  todoTitle = 'To-Do List',
  todoDate = '{tab} - {date}',
  todoAdd = 'Tambah tugas...',
  todoEmpty = 'Belum ada tugas di daftar ini. Tambah satu hal kecil.',
  todoFooter = 'Keep going!',
  todoProgress = 'Hari ini: {done}/{total} selesai',
  tabToday = 'Hari Ini',
  tabTomorrow = 'Besok',
  tabWeek = 'Minggu Ini',
  pomodoroTitle = 'Pomodoro',
  pomodoroFocus = 'Fokus',
  pomodoroBreak = 'Istirahat',
  pomodoroHint = '{focus} menit fokus, {break} menit rehat.',
  pomodoroSession = '{n} sesi - {menit} mnt fokus',
  pomodoroSessionLabel = 'Sesi hari ini',
  preset25 = '25',
  preset5 = '5',
  preset15 = '15',
  presetCustom = 'Atur',
  productivityTitle = 'Produktivitas',
  productivitySub = 'Hari Ini',
  prodCenter = 'produktif',
  prodLabel1 = 'Tugas',
  prodLabel2 = 'Fokus',
  prodLabel3 = 'Belajar',
  prodLabel4 = 'Olahraga',
  musicTitle = 'Sedang Diputar',
  musicEmpty = 'Belum ada musik diputar',
  musicEmptyHint = 'Buka pemutar yang didukung NowPlaying.',
  musicNoArtist = 'Artis tidak tersedia',
  musicSource = 'NowPlaying',
  musicInfo = 'Info',
  targetTitle = 'Target Harian',
  targetHint = 'Klik kartu untuk mengubah menit.',
  targetGoal = 'dari {goal} mnt',
  targetFoot = 'Klik untuk ubah',
  unitMinutes = 'mnt',
  journalTitle = 'Jurnal',
  journalPrompt = 'Apa satu hal baik hari ini?',
  journalEmpty = 'Belum ada catatan. Klik buku untuk mulai.',
  journalSaved = 'Tersimpan otomatis',
  quoteTitle = 'Kutipan Hari Ini',
  quote = 'Fokus sekarang, rayakan nanti.',
  quoteNote = 'satu langkah kecil dulu',
  quoteNext = 'Ganti',
  versionText = 'Classic Board ' .. VERSION .. ' - BoardLand',
}

local QUOTES = {
  'Fokus sekarang, rayakan nanti.',
  'Satu langkah kecil tetap kemajuan.',
  'Kerjakan yang penting, bukan yang ramai.',
  'Istirahat bukan berhenti, tapi mengisi tenaga.',
  'Hari ini cukup dikerjakan dengan tenang.',
  'Kucing tidur pun tahu kapan harus rehat.',
  'Mulai dari satu hal, lalu lanjutkan.',
  'Pelan-pelan asal tidak berhenti.',
}

local INK = '62,44,36,255'
local INK_SOFT = '118,92,77,255'
local MUTED = '158,134,118,255'
local ACCENT = '242,166,92,255'
local ACCENT_DARK = '214,129,55,255'
local CREAM = '255,251,245,255'
local GREEN = '150,176,124,255'
local RED = '224,130,116,255'
local PURPLE = '178,156,196,255'
local TODO_BG = '252,231,209,255'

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

-- Escape teks pengguna untuk String meter. Derajat dan baris baru
-- dimasukkan setelah escape supaya karakter Rainmeter tetap hidup.
local function safeText(s, multiline)
  s = tostring(s or '')
  s = s:gsub('"', "'")
  s = s:gsub('%[\\x00B0%]', '\1')
  s = s:gsub('\194\176', '\1')
  s = s:gsub('%[', '[\\x5B]'):gsub('%]', '[\\x5D]')
  s = s:gsub('#', '[\\x23]')
  if multiline then
    s = s:gsub('\r\n', '\n'):gsub('\r', '\n')
    s = s:gsub('\n', '#CRLF#')
  else
    s = s:gsub('[\r\n]+', ' ')
  end
  s = s:gsub('\1', DEG)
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
  SKIN:Bang('!SetOption', meter, 'Text', safeText(text, false))
  SKIN:Bang('!UpdateMeter', meter)
end

local function setTextMulti(meter, text)
  SKIN:Bang('!SetOption', meter, 'Text', safeText(text, true))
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

local function setImage(meter, name)
  setOpt(meter, 'ImageName', name)
end

local function show(meter, on)
  SKIN:Bang(on and '!ShowMeter' or '!HideMeter', meter)
  if on then SKIN:Bang('!UpdateMeter', meter) end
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

-- Sorot kartu tujuan navigasi. Ini bukan halaman terpisah; hanya
-- penanda lokasi singkat agar item nav tidak terasa seperti tautan mati.
local SOROT_METERS = {
  tasks = 'MeterSorotTodo',
  habits = 'MeterSorotTarget',
  stats = 'MeterSorotProd',
}

local function hideSorot()
  for _, meter in pairs(SOROT_METERS) do
    show(meter, false)
  end
  sorotUntil = 0
end

local function sorot(nama, secs)
  hideSorot()
  local meter = SOROT_METERS[nama]
  if not meter then return end
  show(meter, true)
  sorotUntil = os.time() + (tonumber(secs) or 3)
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

local function clamp(n, lo, hi)
  n = tonumber(n) or lo
  if n < lo then return lo end
  if n > hi then return hi end
  return n
end

local function percentText(n)
  return math.floor((tonumber(n) or 0) * 100 + 0.5) .. '%'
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

function C.save(data)
  data = data or {}
  data.rev = (tonumber(data.rev) or 0) + 1
  local body = '-- Classic Board: data pengguna. ' ..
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
    if type(s) ~= 'string' then
      d.text[k] = v
    else
      d.text[k] = s
      if #d.text[k] > 500 then d.text[k] = d.text[k]:sub(1, 500) end
    end
  end
end

local function journalHasContent(e)
  if type(e) ~= 'table' then return false end
  if (tonumber(e.mood) or -1) >= 0 then return true end
  if C.trim(e.t or '') ~= '' then return true end
  local g = e.g or {}
  for i = 1, 3 do
    if C.trim(g[i] or '') ~= '' then return true end
  end
  return false
end

local function normalizeJournal(v)
  if type(v) == 'string' then v = { t = v } end
  if type(v) ~= 'table' then return nil end
  local mood = math.floor(tonumber(v.mood) or -1)
  if mood < 0 or mood > 4 then mood = -1 end
  local e = { mood = mood, g = {}, t = tostring(v.t or '') }
  if #e.t > 4000 then e.t = e.t:sub(1, 4000) end
  for i = 1, 3 do
    local s = tostring((v.g and v.g[i]) or '')
    if #s > 200 then s = s:sub(1, 200) end
    e.g[i] = s
  end
  if not journalHasContent(e) then return nil end
  return e
end

local function normalize(d)
  d = d or {}
  d.text = type(d.text) == 'table' and d.text or {}
  normalizeText(d)

  if type(d.brand) ~= 'string' then d.brand = DEFAULT_TEXT.brand end
  if #d.brand > 40 then d.brand = d.brand:sub(1, 40) end
  if type(d.chipSuffix) ~= 'string' then
    d.chipSuffix = DEFAULT_TEXT.chipSuffix
  end
  if #d.chipSuffix > 12 then d.chipSuffix = d.chipSuffix:sub(1, 12) end
  d.catName = tostring(d.catName or 'Purrly')
  if C.trim(d.catName) == '' then d.catName = 'Purrly' end
  if #d.catName > 24 then d.catName = d.catName:sub(1, 24) end

  local tasks = {}
  if type(d.tasks) == 'table' then
    for _, t in ipairs(d.tasks) do
      if type(t) == 'table' and #tasks < MAX_TASKS then
        local item = {
          id = tostring(t.id or uid()),
          t = tostring(t.t or ''),
          d = tostring(t.d or today or C.today()),
          done = t.done and true or false,
          prio = t.prio and true or false,
        }
        if not parseKey(item.d) then item.d = today or C.today() end
        if #item.t > 120 then item.t = item.t:sub(1, 120) end
        if #item.id > 40 then item.id = item.id:sub(1, 40) end
        if C.trim(item.t) ~= '' then tasks[#tasks + 1] = item end
      end
    end
  end
  d.tasks = tasks

  local events = {}
  if type(d.events) == 'table' then
    for _, e in ipairs(d.events) do
      if type(e) == 'table' and #events < MAX_EVENTS then
        local item = {
          id = tostring(e.id or uid()),
          d = tostring(e.d or today or C.today()),
          tm = C.trim(e.tm or ''),
          t = tostring(e.t or ''),
        }
        if not parseKey(item.d) then item.d = today or C.today() end
        if #item.t > 160 then item.t = item.t:sub(1, 160) end
        if #item.id > 40 then item.id = item.id:sub(1, 40) end
        if C.trim(item.t) ~= '' then events[#events + 1] = item end
      end
    end
  end
  d.events = events

  d.targets = type(d.targets) == 'table' and d.targets or {}
  local targetDefaults = {
    { label = 'Belajar', goal = 60 },
    { label = 'Olahraga', goal = 30 },
  }
  local targets = {}
  for i = 1, 2 do
    local src = type(d.targets[i]) == 'table' and d.targets[i] or {}
    local label = tostring(src.label or targetDefaults[i].label)
    if C.trim(label) == '' or #label > 20 then
      label = targetDefaults[i].label
    end
    local goal = math.floor(clamp(src.goal, 1, 1440))
    local minutes = math.floor(clamp(src.minutes, 0, 1440))
    local date = tostring(src.date or today or C.today())
    if not parseKey(date) then date = today or C.today() end
    targets[#targets + 1] = {
      label = label, goal = goal, minutes = minutes, date = date,
    }
  end
  d.targets = targets

  d.pomo = type(d.pomo) == 'table' and d.pomo or {}
  d.pomoMinutes = type(d.pomoMinutes) == 'table' and d.pomoMinutes or {}
  d.journal = type(d.journal) == 'table' and d.journal or {}

  local oldest = addDays(today or C.today(), -540)
  local function cleanDates(src, maxValue)
    local out = {}
    for k, v in pairs(src) do
      if parseKey(k) and tostring(k) >= oldest then
        local n = math.floor(tonumber(v) or 0)
        if n >= 0 and n <= maxValue then out[k] = n end
      end
    end
    return out
  end
  d.pomo = cleanDates(d.pomo, 1000)
  d.pomoMinutes = cleanDates(d.pomoMinutes, 1440)

  local journal = {}
  local journalCount = 0
  for k, v in pairs(d.journal) do
    if parseKey(k) and tostring(k) >= oldest and journalCount < 540 then
      local e = normalizeJournal(v)
      if e then
        journal[k] = e
        journalCount = journalCount + 1
      end
    end
  end
  d.journal = journal

  d.calendar = type(d.calendar) == 'table' and d.calendar or {}
  d.calendar.source = tostring(d.calendar.source or '')
  if #d.calendar.source > 700 then
    d.calendar.source = d.calendar.source:sub(1, 700)
  end
  d.calendar.refresh = math.floor(clamp(d.calendar.refresh, 1, 168))
  d.calendar.lastSync = tonumber(d.calendar.lastSync) or 0
  d.calendar.lastTry = tonumber(d.calendar.lastTry) or 0

  d.weather = type(d.weather) == 'table' and d.weather or {}
  d.weather.city = tostring(d.weather.city or 'Malang, Jawa Timur')
  if C.trim(d.weather.city) == '' then d.weather.city = 'Malang, Jawa Timur' end
  if #d.weather.city > 80 then d.weather.city = d.weather.city:sub(1, 80) end
  d.weather.refresh = math.floor(clamp(d.weather.refresh, 5, 360))
  d.weather.lastSync = tonumber(d.weather.lastSync) or 0
  d.weather.lastTry = tonumber(d.weather.lastTry) or 0

  d.pomoSettings = type(d.pomoSettings) == 'table' and d.pomoSettings or {}
  d.pomoSettings.focus = math.floor(clamp(d.pomoSettings.focus, 1, POMO_MAX))
  d.pomoSettings['break'] = math.floor(
    clamp(d.pomoSettings['break'], 1, REHAT_MAX))

  d.timer = type(d.timer) == 'table' and d.timer or {}
  d.timer.mode = MODE[d.timer.mode] and d.timer.mode or 'fokus'
  local total = d.pomoSettings[d.timer.mode == 'fokus' and 'focus' or 'break'] * 60
  d.timer.left = math.max(0, tonumber(d.timer.left) or total)
  d.timer.run = d.timer.run and true or false
  d.timer.endAt = tonumber(d.timer.endAt) or 0

  d.selectedDate = tostring(d.selectedDate or today or C.today())
  if not parseKey(d.selectedDate) then
    d.selectedDate = today or C.today()
  end

  d.monitor = math.floor(tonumber(d.monitor) or 0)
  if d.monitor < 0 then d.monitor = 0 end

  d.focusGoal = math.floor(clamp(d.focusGoal or 120, 5, 1440))
  d.quoteIndex = math.floor(clamp(d.quoteIndex or 1, 1, #QUOTES))

  d.ui = type(d.ui) == 'table' and d.ui or {}
  if not TAB_LABEL[d.ui.tab] then d.ui.tab = 'today' end
  d.ui.page = math.max(1, math.floor(tonumber(d.ui.page) or 1))
  return d
end

local function seed()
  local t = C.today()
  return {
    rev = 1,
    text = {},
    catName = 'Purrly',
    brand = 'PurrlyPulse',
    chipSuffix = '!',
    tasks = {
      { id = uid(), t = 'Rapikan meja belajar', d = t, done = true,
        prio = false },
      { id = uid(), t = 'Tulis tiga hal yang harus selesai', d = t,
        done = false, prio = true },
      { id = uid(), t = 'Matikan notifikasi selama fokus', d = t,
        done = true, prio = false },
      { id = uid(), t = 'Siapkan berkas untuk besok', d = t,
        done = false, prio = false },
      { id = uid(), t = 'Beli makanan kucing', d = addDays(t, 1),
        done = false, prio = false },
      { id = uid(), t = 'Olahraga pagi 20 menit', d = addDays(t, 2),
        done = false, prio = false },
    },
    events = {
      { id = uid(), d = t, tm = '09:00', t = 'Waktu belajar tenang' },
      { id = uid(), d = t, tm = '16:30', t = 'Beri makan kucing' },
      { id = uid(), d = addDays(t, 1), tm = '', t = 'Beli tanaman kecil' },
    },
    targets = {
      { label = 'Belajar', goal = 60, minutes = 35, date = t },
      { label = 'Olahraga', goal = 30, minutes = 15, date = t },
    },
    pomo = { [t] = 1 },
    pomoMinutes = { [t] = 25 },
    journal = {},
    calSettings = {},
    calendar = { source = '', refresh = 6, lastSync = 0, lastTry = 0 },
    weather = {
      city = 'Malang, Jawa Timur', refresh = 30, lastSync = 0, lastTry = 0,
    },
    pomoSettings = { focus = 25, ['break'] = 5 },
    timer = { mode = 'fokus', left = 25 * 60, run = false, endAt = 0 },
    focusGoal = 120,
    quoteIndex = 1,
    selectedDate = t,
    monitor = 0,
    ui = { tab = 'today', page = 1 },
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
-- berkas bantuan dan kalender iCal/ICS
-- ------------------------------------------------------------------

local function readFile(path)
  local f = io.open(path, 'r')
  if not f then return nil end
  local body = f:read('*a')
  f:close()
  return body
end

local function writeFile(path, body)
  local f = io.open(path, 'w')
  if not f then return false end
  f:write(tostring(body or ''))
  f:close()
  return true
end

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
      if endKey == startKey then
        emit(startKey, startKey:gsub('%-', '') .. 'T0000')
      end
    else
      emit(startKey, start.stamp)
      if untilEnd and untilEnd.date ~= start.date and
         inside(untilEnd.date) then
        emit(untilEnd.date, untilEnd.stamp)
      end
    end
    return
  end

  local freq = rule.freq
  local interval = rule.interval
  local made = 0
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
    local weekStart = addDays(startKey, -((weekdayOf(startKey) + 5) % 7))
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
    end
  elseif freq == 'MONTHLY' then
    for i = 0, 600 do
      if rule.count > 0 and made >= rule.count then break end
      local y, mo, d = addMonths(start.y, start.mo, start.d, i * interval)
      if rule.bymonthday > 0 then d = rule.bymonthday end
      local dim = daysInMonth(y, mo)
      if d <= dim then
        local k = icsDateKey(y, mo, d)
        if k > windowEnd then break end
        if not addOne(y, mo, d, start.h, start.mi) then break end
      end
    end
  elseif freq == 'YEARLY' then
    for i = 0, 120 do
      if rule.count > 0 and made >= rule.count then break end
      local y = start.y + i * interval
      local k = icsDateKey(y, start.mo, start.d)
      if k > windowEnd then break end
      if not addOne(y, start.mo, start.d, start.h, start.mi) then break end
    end
  end
end

local function parseIcs(body)
  local lines = parseIcsLines(body)
  local windowStart = addDays(C.today(), -540)
  local windowEnd = addDays(C.today(), 540)
  local seen = {}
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
  return events, windowStart, windowEnd, seen
end

local function loadIcsCache()
  icsEvents = {}
  icsDates = {}
  local body = readFile(C.icsPath)
  if not body or not body:find('BEGIN:VCALENDAR') then return 0 end
  local events, windowStart, windowEnd, seen = parseIcs(body)
  for _, ev in ipairs(events) do
    expandIcsEvent(ev, windowStart, windowEnd, seen, 4000)
  end
  for _, e in ipairs(icsEvents) do
    icsDates[e.date] = true
  end
  return #icsEvents
end

local function writeCalendarSource()
  return writeFile(C.sourcePath, C.trim(D.calendar.source))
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

local function monthCells(year, month)
  local first = os.time({ year = year, month = month, day = 1, hour = 12 })
  local wd = tonumber(os.date('%w', first)) or 0
  local off = (wd + 6) % 7
  local nextMonth = os.time({ year = year, month = month + 1, day = 0,
    hour = 12 })
  local days = tonumber(os.date('%d', nextMonth)) or 31
  local rows = math.max(5, math.ceil((off + days) / 7))
  local cells = {}
  for i = 0, rows * 7 - 1 do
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
  return DIGIT_W[math.floor(n / 10) % 10] + DIGIT_W[n % 10]
end

local function waktuSalam(hour)
  if hour >= 4 and hour <= 10 then return 'pagi' end
  if hour >= 11 and hour <= 14 then return 'siang' end
  if hour >= 15 and hour <= 18 then return 'sore' end
  return 'malam'
end

-- ------------------------------------------------------------------
-- cuaca
-- ------------------------------------------------------------------

local function parseKeyValue(body)
  local t = {}
  if not body then return t end
  body = body:gsub('\r\n', '\n'):gsub('\r', '\n')
  if body:sub(1, 3) == '\239\187\191' then body = body:sub(4) end
  for line in body:gmatch('[^\n]+') do
    local k, v = line:match('^%s*([%w_]+)%s*=%s*(.-)%s*$')
    if k then t[k] = v end
  end
  return t
end

local function loadWeatherCache()
  local body = readFile(C.weatherDataPath)
  if not body then return nil end
  local w = parseKeyValue(body)
  if w.STATUS ~= 'OK' then return nil end
  return w
end

local function weatherIcon(name)
  name = tostring(name or '')
  if not name:match('^[%w%-]+$') then name = 'cuaca-berawan' end
  return '#@#Images\\Ikon\\' .. name .. '.png'
end

-- ------------------------------------------------------------------
-- teks statis dan jam
-- ------------------------------------------------------------------

local SHORTCUTS = {
  { key = 'shortNotes', meter = 'MeterShortcutNotes' },
  { key = 'shortStudy', meter = 'MeterShortcutStudy' },
  { key = 'shortProject', meter = 'MeterShortcutProject' },
  { key = 'shortSchedule', meter = 'MeterShortcutSchedule' },
  { key = 'shortStats', meter = 'MeterShortcutStats' },
  { key = 'shortMore', meter = 'MeterShortcutMore' },
}

local NAVS = {
  { key = 'navDashboard', meter = 'MeterNavDashboard' },
  { key = 'navTasks', meter = 'MeterNavTasks' },
  { key = 'navHabits', meter = 'MeterNavHabits' },
  { key = 'navStats', meter = 'MeterNavStats' },
  { key = 'navSettings', meter = 'MeterNavSettings' },
}

local function drawStatic()
  setText('MeterMerek', D.brand)
  setText('MeterChip', D.catName .. D.chipSuffix)
  for _, item in ipairs(NAVS) do
    setText(item.meter, copy(item.key))
  end
  setText('MeterHeroSub', copy('heroSub'))
  setText('MeterTombolFokus', copy('btnFocus'))
  setText('MeterTombolTarget', copy('btnTarget'))
  setText('MeterShortcutJudul', copy('shortcutTitle'))
  for _, item in ipairs(SHORTCUTS) do
    setText(item.meter, copy(item.key))
  end
  setText('MeterCuacaJudul', copy('weatherTitle'))
  setText('MeterCuacaLabel1', copy('wxSunrise'))
  setText('MeterCuacaLabel2', copy('wxSunset'))
  setText('MeterCuacaLabel3', copy('wxRain'))
  setText('MeterKalJudul', copy('calendarTitle'))
  setText('MeterKalTambah', copy('calendarAdd'))
  setText('MeterKalAgenda', copy('calendarAgenda'))
  setText('MeterKalSinkron', copy('calendarSync'))
  setText('MeterKalKosong', copy('calendarEmpty'))
  setText('MeterTodoJudul', copy('todoTitle'))
  setText('MeterTodoTabToday', copy('tabToday'))
  setText('MeterTodoTabTomorrow', copy('tabTomorrow'))
  setText('MeterTodoTabWeek', copy('tabWeek'))
  setText('MeterTodoInput', copy('todoAdd'))
  setText('MeterTodoFooter', copy('todoFooter'))
  setText('MeterTodoKosong', copy('todoEmpty'))
  setText('MeterPomoJudul', copy('pomodoroTitle'))
  setText('MeterPomoTab1', copy('pomodoroFocus'))
  setText('MeterPomoTab2', copy('pomodoroBreak'))
  setText('MeterPomoSesiLabel', copy('pomodoroSessionLabel'))
  local presets = { 'preset25', 'preset5', 'preset15', 'presetCustom' }
  for i, key in ipairs(presets) do
    setText('MeterPomoPreset' .. i, copy(key))
  end
  setText('MeterProdJudul', copy('productivityTitle'))
  setText('MeterProdSub', copy('productivitySub'))
  setText('MeterProdCenter', copy('prodCenter'))
  for i = 1, 4 do
    setText('MeterProdLabel' .. i, copy('prodLabel' .. i))
  end
  setText('MeterMusikJudulKartu', copy('musicTitle'))
  setText('MeterMusikSumber', copy('musicSource'))
  setText('MeterMusikInfo', copy('musicInfo'))
  setText('MeterTargetJudul', copy('targetTitle'))
  setText('MeterTargetHint', copy('targetHint'))
  setText('MeterTargetUnit1', copy('unitMinutes'))
  setText('MeterTargetUnit2', copy('unitMinutes'))
  setText('MeterTargetFootnote1', copy('targetFoot'))
  setText('MeterTargetFootnote2', copy('targetFoot'))
  setText('MeterJurnalJudul', copy('journalTitle'))
  setText('MeterJurnalPrompt', copy('journalPrompt'))
  setText('MeterJurnalSimpan', copy('journalSaved'))
  setText('MeterQuoteJudul', copy('quoteTitle'))
  setText('MeterQuoteNote', copy('quoteNote'))
  setText('MeterQuoteGanti', copy('quoteNext'))
  setText('MeterVersi', copy('versionText'))
end

local function drawClock(force)
  local n = os.date('*t')
  local minute = n.hour * 60 + n.min
  local second = n.sec or 0
  if force or minute ~= lastMinute then
    lastMinute = minute
    setText('MeterJam', pad(n.hour) .. '  ' .. pad(n.min))
    setOpt('MeterJamTitik', 'X',
      math.floor(JAM_X + lebarAngka(n.hour) + SPACE_W + 0.5))
    setText('MeterTanggalHero', longDate(today))
    setText('MeterSalam', fmt(copy('greeting'), {
      waktu = waktuSalam(n.hour), kucing = D.catName, nama = D.catName,
    }))
  end
  if force or second ~= lastSecond then
    lastSecond = second
    show('MeterJamTitik', second % 2 == 0)
  end
end

local function drawHeroSummary()
  local done, total = 0, 0
  for _, t in ipairs(D.tasks) do
    if t.d == today then
      total = total + 1
      if t.done then done = done + 1 end
    end
  end
  local sessions = tonumber(D.pomo[today]) or 0
  local minutes = tonumber(D.pomoMinutes[today]) or 0
  setText('MeterHeroRingkas', fmt(copy('heroSummary'), {
    tugas = done, total = total, sesi = sessions, menit = minutes,
  }))
end

local function drawWeather()
  local w = weatherData
  if not w then
    setText('MeterCuacaKota', D.weather.city ~= '' and D.weather.city or
      'Malang, Jawa Timur')
    setText('MeterCuacaSuhu', '--')
    setText('MeterCuacaKondisi', weatherError and copy('wxUnavailable') or
      copy('wxLoading'))
    setText('MeterCuacaDetail', '')
    setText('MeterCuacaHighLow', '')
    setText('MeterCuacaNilai1', '-')
    setText('MeterCuacaNilai2', '-')
    setText('MeterCuacaNilai3', '-')
    setText('MeterCuacaUpdate', '-')
    if lastWeatherIcon ~= 'cuaca-berawan' then
      setImage('MeterCuacaIkon', weatherIcon('cuaca-berawan'))
      lastWeatherIcon = 'cuaca-berawan'
    end
    return
  end

  local kota = C.trim(w.KOTA or '')
  if kota == '' then
    kota = D.weather.city ~= '' and D.weather.city or 'Malang, Jawa Timur'
  end
  setText('MeterCuacaKota', kota)
  setText('MeterCuacaSuhu', fmt(copy('wxTemp'), { suhu = w.SUHU or '--' }))
  setText('MeterCuacaKondisi', w.KONDISI or copy('wxUnavailable'))
  setText('MeterCuacaDetail', fmt(copy('wxDetail'), {
    terasa = w.TERASA or '-', lemba = w.LEMBAP or '-',
    suhu = w.SUHU or '-', kota = kota,
  }))
  setText('MeterCuacaHighLow', fmt(copy('wxHighLow'), {
    tinggi = w.TINGGI or '-', rendah = w.RENDAH or '-',
    suhu = w.SUHU or '-', kota = kota,
  }))
  setText('MeterCuacaNilai1', w.TERBIT or '-')
  setText('MeterCuacaNilai2', w.TERBENAM or '-')
  setText('MeterCuacaNilai3', (w.HUJAN or '-') .. '%')
  local updated = w.DIPERBARUI or ''
  local updatedTime = updated:match('(%d%d:%d%d)') or updated
  setText('MeterCuacaUpdate', fmt(copy('wxUpdated'), {
    jam = updatedTime ~= '' and updatedTime or '-', kota = kota,
  }))
  local icon = w.IKON or 'cuaca-berawan'
  if icon ~= lastWeatherIcon then
    setImage('MeterCuacaIkon', weatherIcon(icon))
    lastWeatherIcon = icon
  end
  setOpt('MeterCuacaIkon', 'ToolTipText',
    'Klik untuk menyegarkan cuaca ' .. kota .. '.')
end

-- ------------------------------------------------------------------
-- kalender
-- ------------------------------------------------------------------

local function drawCalendar()
  setText('MeterKalBulan', BULAN[viewMonth] .. ' ' .. viewYear)
  local dayNames = {}
  for part in (copy('weekdays') .. '|'):gmatch('([^|]*)|') do
    dayNames[#dayNames + 1] = C.trim(part)
  end
  for i = 1, 7 do
    local fallback = HARI_SINGKAT[i == 7 and 1 or i + 1]
    setText('MeterKalNama' .. i,
      dayNames[i] ~= nil and dayNames[i] ~= '' and dayNames[i] or fallback)
  end

  calCells = monthCells(viewYear, viewMonth)
  local ev = eventDates()
  local selectedCell, todayCell

  for i = 1, 42 do
    local c = calCells[i]
    if c then
      setText('MeterKalHari' .. i, tostring(c.n))
      local color = INK
      if c.out then color = '183,161,140,255' end
      if c.k == today and c.k ~= selectedDate then color = ACCENT_DARK end
      if c.k == selectedDate then color = INK end
      setOpt('MeterKalHari' .. i, 'FontColor', color)
      show('MeterKalHari' .. i, true)
      show('MeterKalHit' .. i, true)
      show('MeterKalTitik' .. i, ev[c.k] == true)
      if c.k == selectedDate then selectedCell = i end
      if c.k == today then todayCell = i end
    else
      setText('MeterKalHari' .. i, '')
      show('MeterKalHari' .. i, false)
      show('MeterKalHit' .. i, false)
      show('MeterKalTitik' .. i, false)
    end
  end

  local cw = 423 / 7
  local function calCx(i)
    return 1241 + cw * (((i - 1) % 7) + 0.5)
  end
  local function calCy(i)
    return 196 + 27 * (math.floor((i - 1) / 7) + 0.5)
  end

  if selectedCell then
    setOpt('MeterKalPilih', 'X', math.floor(calCx(selectedCell) - 22 + 0.5))
    setOpt('MeterKalPilih', 'Y', math.floor(calCy(selectedCell) - 12 + 0.5))
    show('MeterKalPilih', true)
  else
    show('MeterKalPilih', false)
  end
  if todayCell and today ~= selectedDate then
    setOpt('MeterKalHariIni', 'X',
      math.floor(calCx(todayCell) - 22 + 0.5))
    setOpt('MeterKalHariIni', 'Y',
      math.floor(calCy(todayCell) - 12 + 0.5))
    show('MeterKalHariIni', true)
  else
    show('MeterKalHariIni', false)
  end

  local list = agendasOn(selectedDate)
  for i = 1, 3 do
    local e = list[i]
    if e then
      local timeText = e.time ~= '' and e.time or
        (copy('calendarAllDay') ~= '' and copy('calendarAllDay') or 'Hari')
      setText('MeterKalAcara' .. i, timeText)
      local text = e.text
      if i == 3 and #list > 3 then
        text = text .. ' (+' .. (#list - 3) .. ')'
      end
      setText('MeterKalTeks' .. i, text)
      setOpt('MeterKalAcara' .. i, 'FontColor',
        e.source == 'ics' and '142,169,193,255' or ACCENT_DARK)
      show('MeterKalAcaraBg' .. i, true)
      show('MeterKalAcaraHit' .. i, true)
      show('MeterKalTitikAcara' .. i, true)
      show('MeterKalAcara' .. i, true)
      show('MeterKalTeks' .. i, true)
    else
      show('MeterKalAcaraBg' .. i, false)
      show('MeterKalAcaraHit' .. i, false)
      show('MeterKalTitikAcara' .. i, false)
      show('MeterKalAcara' .. i, false)
      show('MeterKalTeks' .. i, false)
    end
  end
  show('MeterKalKosong', #list == 0)

  if #list > 0 then
    setOpt('MeterKalTambahHit', 'ToolTipText',
      'Tambah acara pada ' .. longDate(selectedDate) .. ' (' .. #list ..
      ' acara). Klik kanan untuk ubah label.')
  else
    setOpt('MeterKalTambahHit', 'ToolTipText',
      'Tambah acara pada ' .. longDate(selectedDate) ..
      '. Klik kanan untuk ubah label.')
  end
  if tonumber(D.calendar.lastSync) and D.calendar.lastSync > 0 then
    setOpt('MeterKalSinkron', 'ToolTipText',
      'Terakhir sinkron ' .. os.date('%d/%m %H:%M', D.calendar.lastSync))
  elseif C.trim(D.calendar.source) ~= '' then
    setOpt('MeterKalSinkron', 'ToolTipText', 'Sumber siap disinkronkan.')
  else
    setOpt('MeterKalSinkron', 'ToolTipText',
      'Klik untuk sinkron. Klik kanan untuk ubah label.')
  end
end

-- ------------------------------------------------------------------
-- to-do
-- ------------------------------------------------------------------

local TAB_COORDS = {
  today = { 52, 452, 96, 34 },
  tomorrow = { 154, 452, 80, 34 },
  week = { 240, 452, 104, 34 },
}

local function taskList()
  local tab = D.ui.tab or 'today'
  local out = {}
  -- Tab Hari Ini juga memuat tugas lewat agar tetap bisa dibereskan.
  local from = tab == 'today' and '' or today
  local to = today
  if tab == 'tomorrow' then
    from = addDays(today, 1)
    to = from
  elseif tab == 'week' then
    to = addDays(today, 6)
  end
  for i, t in ipairs(D.tasks) do
    if t.d >= from and t.d <= to then
      out[#out + 1] = { index = i, task = t }
    end
  end
  if tab == 'today' then
    table.sort(out, function(a, b)
      if a.task.d ~= b.task.d then return a.task.d > b.task.d end
      return a.index < b.index
    end)
  elseif tab == 'week' then
    table.sort(out, function(a, b)
      if a.task.d ~= b.task.d then return a.task.d < b.task.d end
      return a.index < b.index
    end)
  end
  return out
end

local function drawTodos()
  local tab = D.ui.tab or 'today'
  local list = taskList()
  local pages = math.max(1, math.ceil(#list / VISIBLE_TASKS))
  D.ui.page = math.max(1, math.min(pages, tonumber(D.ui.page) or 1))

  -- Progres bawah menghitung tugas hari ini saja; tugas lewat tetap
  -- tampil di daftar tetapi tidak mengubah capaian hari ini.
  local done, total = 0, 0
  for _, t in ipairs(D.tasks) do
    if t.d == today then
      total = total + 1
      if t.done then done = done + 1 end
    end
  end
  setText('MeterTodoProgres', fmt(copy('todoProgress'), {
    done = done, total = total, active = total - done,
  }))
  setText('MeterTodoFooter', copy('todoFooter'))
  setText('MeterTodoKosong', copy('todoEmpty'))

  local tabLabel = copy(TAB_LABEL[tab])
  local dateText
  if tab == 'week' then
    dateText = shortDate(today) .. ' - ' .. shortDate(addDays(today, 6))
  else
    dateText = longDate(tab == 'tomorrow' and addDays(today, 1) or today)
  end
  setText('MeterTodoTanggal', fmt(copy('todoDate'), {
    tab = tabLabel, date = dateText, mulai = shortDate(today),
    selesai = shortDate(addDays(today, 6)),
  }))

  for id, coord in pairs(TAB_COORDS) do
    local active = id == tab
    -- Nama meter memakai Title(), bukan id mentah.
    if id == 'today' then
      setOpt('MeterTodoTabToday', 'FontColor', active and ACCENT_DARK or MUTED)
    elseif id == 'tomorrow' then
      setOpt('MeterTodoTabTomorrow', 'FontColor',
        active and ACCENT_DARK or MUTED)
    elseif id == 'week' then
      setOpt('MeterTodoTabWeek', 'FontColor', active and ACCENT_DARK or MUTED)
    end
  end

  local bg = TAB_COORDS[tab]
  setOpt('MeterTodoTabBg', 'X', bg[1])
  setOpt('MeterTodoTabBg', 'Y', bg[2])
  setShape('MeterTodoTabBg', 'Rectangle 0,0,' .. bg[3] .. ',' .. bg[4] ..
    ',10 | Fill Color ' .. TODO_BG .. ' | StrokeWidth 1 | ' ..
    'Stroke Color 242,210,180,255')
  show('MeterTodoTabBg', true)

  local start = (D.ui.page - 1) * VISIBLE_TASKS
  visibleTasks = {}
  for slot = 1, VISIBLE_TASKS do
    local entry = list[start + slot]
    if entry then
      visibleTasks[slot] = entry
      local t = entry.task
      local text = t.t
      if tab == 'week' or (tab == 'today' and t.d < today) then
        text = shortDate(t.d) .. ' - ' .. t.t
      end
      setText('MeterTodoTeks' .. slot, text)
      setOpt('MeterTodoTeks' .. slot, 'FontColor',
        t.done and MUTED or INK)
      setText('MeterTodoCek' .. slot, t.done and 'v' or '')
      setImage('MeterTodoBintang' .. slot,
        t.prio and '#@#Images\\Ikon\\bintang-on.png'
          or '#@#Images\\Ikon\\bintang-off.png')
      show('MeterTodoBaris' .. slot, true)
      show('MeterTodoKotak' .. slot, true)
      show('MeterTodoCek' .. slot, true)
      show('MeterTodoTeks' .. slot, true)
      show('MeterTodoBintang' .. slot, true)
      show('MeterTodoHapus' .. slot, true)
      show('MeterTodoCekHit' .. slot, true)
      show('MeterTodoBintangHit' .. slot, true)
      show('MeterTodoHapusHit' .. slot, true)
    else
      visibleTasks[slot] = nil
      show('MeterTodoBaris' .. slot, false)
      show('MeterTodoKotak' .. slot, false)
      show('MeterTodoCek' .. slot, false)
      show('MeterTodoTeks' .. slot, false)
      show('MeterTodoBintang' .. slot, false)
      show('MeterTodoHapus' .. slot, false)
      show('MeterTodoCekHit' .. slot, false)
      show('MeterTodoBintangHit' .. slot, false)
      show('MeterTodoHapusHit' .. slot, false)
    end
  end
  show('MeterTodoKosong', #list == 0)
  setText('MeterTodoPage', D.ui.page .. '/' .. pages)
  setOpt('MeterTodoPrev', 'FontColor',
    D.ui.page > 1 and ACCENT_DARK or MUTED)
  setOpt('MeterTodoNext', 'FontColor',
    D.ui.page < pages and ACCENT_DARK or MUTED)
  setOpt('MeterTodoPage', 'ToolTipText',
    'Halaman ' .. D.ui.page .. ' dari ' .. pages ..
    '. Gulir daftar atau klik panah.')
end

-- ------------------------------------------------------------------
-- target harian
-- ------------------------------------------------------------------

local function targetRatio(t)
  if not t or t.goal <= 0 then return 0 end
  return math.max(0, math.min(1, (tonumber(t.minutes) or 0) / t.goal))
end

-- Menit target adalah capaian harian. Saat tanggal berganti, capaian
-- dikosongkan lagi tetapi label dan tujuannya tetap disimpan.
local function ensureTargetsToday()
  local k = today or C.today()
  local changed = false
  for _, t in ipairs(D.targets) do
    if t.date ~= k then
      t.date = k
      t.minutes = 0
      changed = true
    end
  end
  if changed then C.save(D) end
end

local function drawTargets()
  ensureTargetsToday()
  for i = 1, 2 do
    local t = D.targets[i]
    local ratio = targetRatio(t)
    local pct = math.floor(ratio * 100 + 0.5)
    local minuteText = tostring(math.floor(t.minutes))
    setText('MeterTargetLabel' .. i, t.label)
    setText('MeterTargetNilai' .. i, minuteText)
    -- Satuan mengikuti lebar angka agar tidak menabrak nilai 3-4 digit.
    local labelMeter = SKIN:GetMeter('MeterTargetLabel' .. i)
    local labelX = labelMeter and labelMeter:GetX() or 0
    if labelX > 0 then
      -- Fredoka Bold 32 pt: lebar digit rata-rata 23 px, cukup untuk
      -- nilai 0-1440 tanpa menempel pada angka.
      local unitX = labelX + #minuteText * 23 + 8
      SKIN:Bang('!SetOption', 'MeterTargetUnit' .. i, 'X', unitX)
      SKIN:Bang('!SetOption', 'MeterTargetUnitHit' .. i, 'X', unitX)
    end
    setText('MeterTargetGoal' .. i, fmt(copy('targetGoal'), {
      goal = t.goal, label = t.label, menit = t.minutes,
      persen = pct,
    }))
    setText('MeterTargetPersen' .. i, pct .. '%')
    local w = math.floor(152 * ratio + 0.5)
    if ratio > 0 and w > 0 then
      local tint = i == 1 and '226,178,82,255' or '226,138,132,255'
      setShape('MeterTargetBar' .. i, 'Rectangle 0,0,' .. w ..
        ',8,4 | Fill Color ' .. tint .. ' | StrokeWidth 0')
      show('MeterTargetBar' .. i, true)
    else
      show('MeterTargetBar' .. i, false)
    end
  end
end

-- ------------------------------------------------------------------
-- jurnal dan kutipan
-- ------------------------------------------------------------------

local function journalPreview(e)
  if type(e) == 'string' then return e end
  if type(e) ~= 'table' then return '' end
  if C.trim(e.t or '') ~= '' then return e.t end
  local g = e.g or {}
  for i = 1, 3 do
    if C.trim(g[i] or '') ~= '' then return g[i] end
  end
  return ''
end

local function drawJournal()
  local d = parseKey(today)
  setText('MeterJurnalTanggal', d and (d.day .. ' ' .. BULAN_PENDEK[d.month])
    or '-')
  local text = journalPreview(D.journal[today])
  if C.trim(text) == '' then
    setOpt('MeterJurnalIsi', 'FontColor', MUTED)
    setOpt('MeterJurnalIsi', 'RightMouseUpAction',
      "[!CommandMeasure Script EditCopy('journalEmpty')]")
    setOpt('MeterJurnalIsi', 'ToolTipText',
      'Klik kanan untuk mengubah teks cadangan.')
    setTextMulti('MeterJurnalIsi', copy('journalEmpty'))
  else
    setOpt('MeterJurnalIsi', 'FontColor', INK_SOFT)
    setOpt('MeterJurnalIsi', 'RightMouseUpAction', '')
    setOpt('MeterJurnalIsi', 'ToolTipText', '')
    setTextMulti('MeterJurnalIsi', text)
  end
end

local function drawQuote()
  setTextMulti('MeterQuoteTeks', copy('quote'))
end

-- ------------------------------------------------------------------
-- produktivitas
-- ------------------------------------------------------------------

local function todayTaskStats()
  local done, total = 0, 0
  for _, t in ipairs(D.tasks) do
    if t.d == today then
      total = total + 1
      if t.done then done = done + 1 end
    end
  end
  return done, total
end

local function setFormula(name, value)
  local v = tonumber(value) or 0
  if v < 0 then v = 0 elseif v > 1 then v = 1 end
  local text = string.format('%.6f', v):gsub(',', '.')
  SKIN:Bang('!SetOption', name, 'Formula', text)
  SKIN:Bang('!UpdateMeasure', name)
end

local function drawProductivity()
  local done, total = todayTaskStats()
  local taskRatio = total > 0 and done / total or 0
  local focusMin = math.floor(tonumber(D.pomoMinutes[today]) or 0)
  local focusGoal = math.max(1, math.floor(tonumber(D.focusGoal) or 1))
  local focusRatio = math.min(1, focusMin / focusGoal)
  local study = D.targets[1]
  local exercise = D.targets[2]
  local studyRatio = targetRatio(study)
  local exerciseRatio = targetRatio(exercise)
  local studyMin = math.floor(tonumber(study and study.minutes) or 0)
  local studyGoal = math.floor(tonumber(study and study.goal) or 0)
  local exerciseMin = math.floor(tonumber(exercise and exercise.minutes) or 0)
  local exerciseGoal = math.floor(tonumber(exercise and exercise.goal) or 0)
  local ratios = { taskRatio, focusRatio, studyRatio, exerciseRatio }
  local overall = (taskRatio + focusRatio + studyRatio + exerciseRatio) / 4
  local names = { 'MeasureProdTugas', 'MeasureProdFokus',
    'MeasureProdBelajar', 'MeasureProdOlahraga' }
  for i, name in ipairs(names) do
    setFormula(name, ratios[i])
  end
  setFormula('MeasureProdTotal', overall)
  setText('MeterProdPersen', percentText(overall))
  setText('MeterProdNilai1', done .. '/' .. total)
  setText('MeterProdNilai2', focusMin .. '/' .. focusGoal .. ' mnt')
  setText('MeterProdNilai3', studyMin .. '/' .. studyGoal .. ' mnt')
  setText('MeterProdNilai4', exerciseMin .. '/' .. exerciseGoal .. ' mnt')
  for i, ratio in ipairs(ratios) do
    local w = math.floor(126 * ratio + 0.5)
    if ratio > 0 and w > 0 then
      local tint = ({ '150,176,124,255', '242,166,92,255',
        '178,156,196,255', '224,130,116,255' })[i]
      setShape('MeterProdBar' .. i, 'Rectangle 0,0,' .. w ..
        ',6,3 | Fill Color ' .. tint .. ' | StrokeWidth 0')
      show('MeterProdBar' .. i, true)
    else
      show('MeterProdBar' .. i, false)
    end
  end
end

-- ------------------------------------------------------------------
-- Pomodoro
-- ------------------------------------------------------------------

local function timerTotal()
  local minutes = timerMode == 'fokus' and D.pomoSettings.focus or
    D.pomoSettings['break']
  return math.max(1, math.floor(tonumber(minutes) or 1)) * 60
end

local function persistTimer()
  D.timer = {
    mode = timerMode,
    left = math.max(0, math.floor(timerLeft + 0.5)),
    run = timerRun and true or false,
    endAt = timerEnd,
  }
end

local function drawTimer(force)
  local total = timerTotal()
  local s = math.max(0, math.ceil(timerLeft))
  local txt = pad(math.floor(s / 60)) .. ':' .. pad(s % 60)
  local progress = 0
  if total > 0 then
    progress = (total - math.max(0, timerLeft)) / total
  end
  if progress < 0 then progress = 0 elseif progress > 1 then progress = 1 end

  local focus = D.pomoSettings.focus
  local rehat = D.pomoSettings['break']
  setText('MeterPomoHint', fmt(copy('pomodoroHint'), {
    focus = focus, ['break'] = rehat,
  }))

  if not force and txt == lastTimerText and timerMode == lastTimerMode and
     timerRun == lastTimerRun then
    return
  end
  lastTimerText = txt
  lastTimerMode = timerMode
  lastTimerRun = timerRun

  setText('MeterPomoJam', txt)
  setText('MeterPomoMode', string.upper(copy(timerMode == 'fokus' and
    'pomodoroFocus' or 'pomodoroBreak')))
  setText('MeterPomoSesi', fmt(copy('pomodoroSession'), {
    n = tonumber(D.pomo[today]) or 0, focus = focus, ['break'] = rehat,
    menit = tonumber(D.pomoMinutes[today]) or 0,
  }))
  setFormula('MeasurePomoProgres', progress)
  setImage('MeterPomoIkon', timerRun and '#@#Images\\Ikon\\jeda.png'
    or '#@#Images\\Ikon\\putar.png')

  if timerMode == 'fokus' then
    show('MeterPomoTabBg1', true)
    show('MeterPomoTabBg2', false)
    setOpt('MeterPomoTab1', 'FontColor', CREAM)
    setOpt('MeterPomoTab2', 'FontColor', INK_SOFT)
  else
    show('MeterPomoTabBg1', false)
    show('MeterPomoTabBg2', true)
    setOpt('MeterPomoTab1', 'FontColor', INK_SOFT)
    setOpt('MeterPomoTab2', 'FontColor', CREAM)
  end
end

local function finishTimer()
  local finished = timerMode
  timerRun = false
  timerLeft = 0
  timerEnd = 0
  if finished == 'fokus' then
    D.pomo[today] = (tonumber(D.pomo[today]) or 0) + 1
    D.pomoMinutes[today] = (tonumber(D.pomoMinutes[today]) or 0) +
      D.pomoSettings.focus
    timerMode = 'rehat'
  else
    timerMode = 'fokus'
  end
  timerLeft = timerTotal()
  persistTimer()
  C.save(D)
  drawTimer(true)
  drawProductivity()
  drawHeroSummary()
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
    C.save(D)
    drawTimer(true)
    status('Timer dijeda.', 2)
  else
    if timerLeft <= 0 then timerLeft = timerTotal() end
    timerRun = true
    timerEnd = os.time() + math.ceil(timerLeft)
    persistTimer()
    C.save(D)
    drawTimer(true)
    status(MODE[timerMode].label .. ' dimulai.', 2)
  end
end

function ResetTimer()
  timerRun = false
  timerEnd = 0
  timerLeft = timerTotal()
  persistTimer()
  C.save(D)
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
  C.save(D)
  drawTimer(true)
  status('Mode ' .. MODE[mode].label:lower() .. ' siap.', 2)
end

local function presetDuration(i, fallback)
  local key = i == 1 and 'preset25' or i == 2 and 'preset5' or 'preset15'
  local n = tonumber(tostring(copy(key)):match('%d+'))
  if not n then return fallback end
  return math.floor(clamp(n, 1, i == 2 and REHAT_MAX or POMO_MAX))
end

function SetPreset(i)
  i = tonumber(i) or 0
  if i == 4 then
    openInput('timer_durations', nil, 826, 574, 250, 38, 9.5,
      D.pomoSettings.focus .. ' | ' .. D.pomoSettings['break'])
    return
  end
  if i ~= 1 and i ~= 2 and i ~= 3 then return end
  local focus = i ~= 2
  local value = presetDuration(i, i == 1 and 25 or i == 2 and 5 or 15)
  timerRun = false
  timerEnd = 0
  if focus then
    D.pomoSettings.focus = value
    timerMode = 'fokus'
  else
    D.pomoSettings['break'] = value
    timerMode = 'rehat'
  end
  timerLeft = timerTotal()
  persistTimer()
  C.save(D)
  drawTimer(true)
  status((focus and 'Fokus ' or 'Rehat ') .. value .. ' menit siap.', 3)
end

function SkipTimer()
  local skipped = timerMode
  timerRun = false
  timerEnd = 0
  if skipped == 'fokus' then timerMode = 'rehat' else timerMode = 'fokus' end
  timerLeft = timerTotal()
  persistTimer()
  C.save(D)
  drawTimer(true)
  status('Sesi ' .. MODE[skipped].label:lower() .. ' dilewati.', 3)
end

-- ------------------------------------------------------------------
-- musik
-- ------------------------------------------------------------------

local mMusicStatus, mMusicState, mMusicTitle, mMusicArtist
local mMusicAlbum, mMusicCover, mMusicPosition, mMusicDuration
local mMusicShuffle, mMusicRepeat, mVolume

local function measureNumber(m)
  if not m then return 0 end
  local v = tonumber(m:GetValue())
  if v == nil then v = tonumber(m:GetStringValue()) end
  return v or 0
end

local function measureText(m)
  if not m then return '' end
  return C.trim(m:GetStringValue() or '')
end

local function wrapTip(text, width)
  local out, line = {}, ''
  for word in tostring(text or ''):gmatch('%S+') do
    if line == '' then
      line = word
    elseif #line + 1 + #word <= width then
      line = line .. ' ' .. word
    else
      out[#out + 1] = line
      line = word
    end
  end
  if line ~= '' then out[#out + 1] = line end
  return table.concat(out, '\n')
end

local function drawMusic(force)
  if not mMusicStatus then
    mMusicStatus = SKIN:GetMeasure('MeasureMusikStatus')
    mMusicState = SKIN:GetMeasure('MeasureMusikState')
    mMusicTitle = SKIN:GetMeasure('MeasureMusikJudul')
    mMusicArtist = SKIN:GetMeasure('MeasureMusikArtis')
    mMusicAlbum = SKIN:GetMeasure('MeasureMusikAlbum')
    mMusicCover = SKIN:GetMeasure('MeasureMusikCover')
    mMusicPosition = SKIN:GetMeasure('MeasureMusikPosisi')
    mMusicDuration = SKIN:GetMeasure('MeasureMusikDurasi')
    mMusicShuffle = SKIN:GetMeasure('MeasureMusikAcak')
    mMusicRepeat = SKIN:GetMeasure('MeasureMusikUlang')
    mVolume = SKIN:GetMeasure('MeasureVolume')
  end

  local status = math.floor(measureNumber(mMusicStatus))
  local state = math.floor(measureNumber(mMusicState))
  local title = measureText(mMusicTitle)
  local artist = measureText(mMusicArtist)
  local album = measureText(mMusicAlbum)
  local cover = measureText(mMusicCover)
  local position = measureText(mMusicPosition)
  local duration = measureText(mMusicDuration)
  local shuffle = math.floor(measureNumber(mMusicShuffle))
  local repeatMode = math.floor(measureNumber(mMusicRepeat))
  local volume = math.floor(clamp(measureNumber(mVolume), 0, 100))
  local active = status == 1 and title ~= ''

  local sig = table.concat({ status, state, title, artist, album, cover,
    position, duration, shuffle, repeatMode, volume }, '|')
  if not force and sig == lastMusicSig then return end
  lastMusicSig = sig
  lastMusicStatus = status

  local titleHint =
    'Klik untuk memutar atau menjeda. Klik kanan untuk mengubah teks cadangan.'
  if active then
    local hasArtist = artist ~= ''
    local hasAlbum = album ~= ''
    local hasCover = cover ~= ''
    setText('MeterMusikJudul', title)
    setOpt('MeterMusikJudul', 'FontColor', INK)
    setOpt('MeterMusikJudul', 'ToolTipText',
      safeText(wrapTip(title, 72), true) .. '#CRLF#' .. titleHint)
    setText('MeterMusikArtis', hasArtist and artist or copy('musicNoArtist'))
    setOpt('MeterMusikArtis', 'FontColor', hasArtist and INK_SOFT or MUTED)
    if hasArtist then
      setOpt('MeterMusikArtis', 'RightMouseUpAction', '')
      setOpt('MeterMusikArtis', 'ToolTipText', '')
    else
      setOpt('MeterMusikArtis', 'RightMouseUpAction',
        "[!CommandMeasure Script EditCopy('musicNoArtist')]")
      setOpt('MeterMusikArtis', 'ToolTipText',
        'Sumber ini tidak mengirim nama artis. Klik kanan untuk ubah teks cadangan.')
    end
    setText('MeterMusikAlbum', album)
    show('MeterMusikAlbum', hasAlbum)
    setText('MeterMusikPosisi', position ~= '' and position or '0:00')
    setText('MeterMusikDurasi', duration ~= '' and duration or '0:00')
    show('MeterMusikCoverBack', true)
    show('MeterMusikCoverArt', not hasCover)
    show('MeterMusikCover', hasCover)
    show('MeterMusikAcak', true)
    show('MeterMusikAcakHit', true)
    show('MeterMusikUlang', true)
    show('MeterMusikUlangHit', true)
    setImage('MeterMusikAcak', shuffle == 1 and
      '#@#Images\\Ikon\\acak-on.png' or '#@#Images\\Ikon\\acak.png')
    setImage('MeterMusikUlang', repeatMode == 1 and
      '#@#Images\\Ikon\\ulang-on.png' or '#@#Images\\Ikon\\ulang.png')
  else
    setText('MeterMusikJudul', copy('musicEmpty'))
    setOpt('MeterMusikJudul', 'FontColor', INK_SOFT)
    setOpt('MeterMusikJudul', 'ToolTipText', titleHint)
    setText('MeterMusikArtis', copy('musicEmptyHint'))
    setOpt('MeterMusikArtis', 'FontColor', MUTED)
    setOpt('MeterMusikArtis', 'RightMouseUpAction',
      "[!CommandMeasure Script EditCopy('musicEmptyHint')]")
    setOpt('MeterMusikArtis', 'ToolTipText', 'Klik kanan untuk mengubah teks cadangan.')
    setText('MeterMusikAlbum', '')
    show('MeterMusikAlbum', false)
    setText('MeterMusikPosisi', '0:00')
    setText('MeterMusikDurasi', '0:00')
    show('MeterMusikCoverBack', false)
    show('MeterMusikCoverArt', false)
    show('MeterMusikCover', false)
    show('MeterMusikAcak', false)
    show('MeterMusikAcakHit', false)
    show('MeterMusikUlang', false)
    show('MeterMusikUlangHit', false)
  end
  setImage('MeterMusikIkon', active and state == 1 and
    '#@#Images\\Ikon\\jeda.png' or '#@#Images\\Ikon\\putar.png')

  local volText = volume .. '%'
  show('MeterMusikVolumeMute', volume == 0)
  if volText ~= lastVolumeText then
    lastVolumeText = volText
    setText('MeterMusikVolumeTeks', volText)
  end
end

-- ------------------------------------------------------------------
-- gambar semua
-- ------------------------------------------------------------------

local function drawAll()
  drawStatic()
  drawClock(true)
  drawWeather()
  drawCalendar()
  drawTodos()
  drawTargets()
  drawJournal()
  drawQuote()
  drawTimer(true)
  drawProductivity()
  drawMusic(true)
  drawHeroSummary()
end

-- ------------------------------------------------------------------
-- input teks
-- ------------------------------------------------------------------

function openInput(mode, ref, x, y, w, h, size, value, limit, multiline, title)
  inputMode, inputRef = mode, ref
  setOpt('MeasureInput', 'X', x)
  setOpt('MeasureInput', 'Y', y)
  setOpt('MeasureInput', 'W', w)
  setOpt('MeasureInput', 'H', h)
  setOpt('MeasureInput', 'FontFace', 'Fredoka')
  setOpt('MeasureInput', 'FontSize', size)
  setOpt('MeasureInput', 'InputLimit', limit or 220)
  local dv = tostring(value or ''):gsub('"', "'")
  if multiline then
    dv = dv:gsub('\r\n', '\n'):gsub('\r', '\n'):gsub('\n', '#CRLF#')
  else
    dv = dv:gsub('[\r\n]+', ' ')
  end
  SKIN:Bang('!SetOption', 'MeasureInput', 'DefaultValue', dv)
  local fx, fy = x - 3, y - 3
  local fw, fh = w + 6, h + 6
  setShape('MeterInputShadow',
    'Rectangle 0,0,' .. fw .. ',' .. fh ..
    ',13 | Fill Color 80,50,30,44 | StrokeWidth 0')
  setOpt('MeterInputShadow', 'X', fx + 2)
  setOpt('MeterInputShadow', 'Y', fy + 6)
  setShape('MeterInputFrame',
    'Rectangle 0,0,' .. fw .. ',' .. fh ..
    ',10 | Fill Color 255,251,245,255 | StrokeWidth 1.6 | ' ..
    'Stroke Color 242,166,92,255')
  setOpt('MeterInputFrame', 'X', fx)
  setOpt('MeterInputFrame', 'Y', fy)
  local label = tostring(title or '')
  if label ~= '' then
    setOpt('MeterInputLabel', 'X', x)
    setOpt('MeterInputLabel', 'Y', y - 14)
    setOpt('MeterInputLabel', 'W', w)
    setText('MeterInputLabel', label)
  end
  show('MeterInputLabel', label ~= '')
  show('MeterInputDim', true)
  show('MeterInputShadow', true)
  show('MeterInputFrame', true)
  redraw()
  SKIN:Bang('!CommandMeasure', 'MeasureInput', 'ExecuteBatch 1-2')
end

function CancelInput()
  inputMode, inputRef = nil, nil
  show('MeterInputDim', false)
  show('MeterInputShadow', false)
  show('MeterInputFrame', false)
  show('MeterInputLabel', false)
  redraw()
end

function EditCopy(key)
  key = tostring(key or '')
  local value
  if key == 'brand' then
    value = D.brand
  elseif key == 'chipSuffix' then
    value = D.chipSuffix
  else
    value = copy(key)
  end
  openInput('copy', key, 660, 500, 600, 38, 10.5, value, 500)
end

function EditCatName()
  openInput('cat_name', nil, 760, 104, 340, 36, 11, D.catName, 24)
end

function BukaJurnal()
  SKIN:Bang('!ActivateConfig', 'ClassicBoard\\Jurnal', 'Jurnal.ini')
end

function ReloadJournal()
  local fresh = C.load()
  if fresh and type(fresh.journal) == 'table' then
    D.journal = fresh.journal
    drawJournal()
    redraw()
  end
end

function EditQuote()
  openInput('quote', nil, 1400, 830, 460, 70, 10.5,
    copy('quote'), 300, true)
end

function NextQuote()
  D.quoteIndex = ((tonumber(D.quoteIndex) or 1) % #QUOTES) + 1
  D.text.quote = QUOTES[D.quoteIndex]
  C.save(D)
  drawQuote()
  status('Kutipan diganti.', 2)
end

function EditTargetMinutes(i)
  i = tonumber(i) or 0
  local t = D.targets[i]
  if not t then return end
  openInput('target_minutes', i, 640, 898, 340, 36, 10.5,
    tostring(t.minutes), 5)
end

function EditTargetMeta(i)
  i = tonumber(i) or 0
  local t = D.targets[i]
  if not t then return end
  openInput('target_meta', i, 622, 898, 380, 36, 9.8,
    t.label .. ' | ' .. t.goal, 60)
end

function AturFokusGoal()
  openInput('focus_goal', nil, 780, 500, 360, 36, 10.5,
    tostring(D.focusGoal), 4)
end

-- ------------------------------------------------------------------
-- aksi to-do
-- ------------------------------------------------------------------

local function taskBaseDate()
  return D.ui.tab == 'tomorrow' and addDays(today, 1) or today
end

local function taskDatePrefix(v)
  local d, m, rest = v:match('^(%d%d?)[%-%s]+(%d%d?)%s+(.+)$')
  if not d or not rest then return v, nil end
  local year = (parseKey(today) or { year = 2026 }).year
  local key = icsDateKey(year, tonumber(m), tonumber(d))
  if not parseKey(key) then return v, nil end
  return C.trim(rest), key
end

function AddTask()
  if #D.tasks >= MAX_TASKS then
    status('Daftar tugas penuh (' .. MAX_TASKS .. ').', 3)
    return
  end
  openInput('task_add', nil, 52, 908, 512, 38, 9.6, '', 120)
end

function EditVisibleTask(slot)
  slot = tonumber(slot) or 0
  local entry = visibleTasks[slot]
  if not entry then return end
  openInput('task_edit', entry.index, 52,
    506 + (slot - 1) * 48, 512, 38, 9.6, entry.task.t, 120)
end

function ToggleVisibleTask(slot)
  slot = tonumber(slot) or 0
  local entry = visibleTasks[slot]
  if not entry then return end
  entry.task.done = not entry.task.done
  C.save(D)
  drawTodos()
  drawProductivity()
  drawHeroSummary()
  status(entry.task.done and 'Tugas selesai.' or 'Tugas dibuka lagi.', 2)
end

function TogglePrio(slot)
  slot = tonumber(slot) or 0
  local entry = visibleTasks[slot]
  if not entry then return end
  entry.task.prio = not entry.task.prio
  C.save(D)
  drawTodos()
  status(entry.task.prio and 'Tugas ditandai penting.' or
    'Tanda penting dilepas.', 2)
end

function DeleteVisibleTask(slot)
  slot = tonumber(slot) or 0
  local entry = visibleTasks[slot]
  if not entry then return end
  table.remove(D.tasks, entry.index)
  C.save(D)
  drawTodos()
  drawProductivity()
  drawHeroSummary()
  status('Tugas dihapus.', 2)
end

function TodoPage(delta)
  local list = taskList()
  local pages = math.max(1, math.ceil(#list / VISIBLE_TASKS))
  D.ui.page = math.max(1, math.min(pages,
    (tonumber(D.ui.page) or 1) + (tonumber(delta) or 0)))
  C.save(D)
  drawTodos()
  status('Halaman ' .. D.ui.page .. ' dari ' .. pages .. '.', 2)
end

function SetTodoTab(tab)
  if not TAB_LABEL[tab] then return end
  D.ui.tab = tab
  D.ui.page = 1
  C.save(D)
  drawTodos()
  status('Daftar ' .. copy(TAB_LABEL[tab]) .. ' dibuka.', 2)
end

-- ------------------------------------------------------------------
-- commit input
-- ------------------------------------------------------------------

function CommitInput()
  if not inputMeasure then return end
  local v = C.trim(inputMeasure:GetStringValue())
  local mode, ref = inputMode, inputRef
  inputMode, inputRef = nil, nil
  show('MeterInputDim', false)
  show('MeterInputShadow', false)
  show('MeterInputFrame', false)
  show('MeterInputLabel', false)
  redraw()

  if mode == 'copy' then
    if ref == 'brand' then
      D.brand = v:sub(1, 40)
    elseif ref == 'chipSuffix' then
      D.chipSuffix = v:sub(1, 12)
    elseif ref ~= '' then
      D.text[ref] = v
      if #D.text[ref] > 500 then D.text[ref] = D.text[ref]:sub(1, 500) end
    end
    C.save(D)
    drawAll()
    status('Tulisan diperbarui.', 2)
    return
  end

  if mode == 'cat_name' then
    D.catName = v ~= '' and v:sub(1, 24) or 'Purrly'
    C.save(D)
    drawAll()
    status('Nama kucing diperbarui.', 2)
    return
  end

  if mode == 'task_add' then
    if v == '' then return end
    if #D.tasks >= MAX_TASKS then
      status('Daftar tugas penuh (' .. MAX_TASKS .. ').', 3)
      return
    end
    local text, date = v, nil
    if D.ui.tab == 'week' then text, date = taskDatePrefix(v) end
    if date == nil then date = taskBaseDate() end
    if C.trim(text) == '' then return end
    D.tasks[#D.tasks + 1] = {
      id = uid(), t = text:sub(1, 120), d = date, done = false,
      prio = false,
    }
    C.save(D)
    drawTodos()
    drawProductivity()
    drawHeroSummary()
    status('Tugas ditambahkan.', 2)
    return
  end

  if mode == 'task_edit' then
    local t = D.tasks[ref or 0]
    if not t or v == '' then return end
    local text, date = v, nil
    if D.ui.tab == 'week' then text, date = taskDatePrefix(v) end
    t.t = text:sub(1, 120)
    if date then t.d = date end
    C.save(D)
    drawTodos()
    drawProductivity()
    drawHeroSummary()
    status('Tugas diubah.', 2)
    return
  end

  if mode == 'target_minutes' then
    local t = D.targets[ref or 0]
    local n = tonumber(v)
    if not t or not n or n < 0 or n > 1440 then
      status('Menit harus 0-1440.', 4)
      return
    end
    t.minutes = math.floor(n)
    t.date = today
    C.save(D)
    drawTargets()
    drawProductivity()
    status('Target ' .. t.label .. ' diperbarui.', 2)
    return
  end

  if mode == 'target_meta' then
    local t = D.targets[ref or 0]
    local label, goal = v:match('^(.-)%s*|%s*(.+)$')
    label, goal = C.trim(label or ''), tonumber(goal)
    if not t or label == '' or not goal or goal < 1 or goal > 1440 then
      status('Format: label | target menit (1-1440).', 5)
      return
    end
    t.label = label:sub(1, 20)
    t.goal = math.floor(goal)
    C.save(D)
    drawTargets()
    drawProductivity()
    status('Label dan target diperbarui.', 2)
    return
  end

  if mode == 'focus_goal' then
    local n = tonumber(v)
    if not n or n < 5 or n > 1440 then
      status('Target fokus harus 5-1440 menit.', 4)
      return
    end
    D.focusGoal = math.floor(n)
    C.save(D)
    drawProductivity()
    status('Target fokus: ' .. D.focusGoal .. ' menit.', 2)
    return
  end

  if mode == 'quote' then
    D.text.quote = v:sub(1, 300)
    C.save(D)
    drawQuote()
    status('Kutipan disimpan.', 2)
    return
  end

  if mode == 'weather_city' then
    D.weather.city = v ~= '' and v:sub(1, 80) or 'Malang, Jawa Timur'
    D.weather.lastSync = 0
    D.weather.lastTry = 0
    C.save(D)
    writeFile(C.weatherCityPath, D.weather.city)
    drawWeather()
    SinkronCuaca()
    return
  end

  if mode == 'weather_refresh' then
    local n = tonumber(v)
    if not n or n < 5 or n > 360 then
      status('Interval cuaca harus 5-360 menit.', 4)
      return
    end
    D.weather.refresh = math.floor(n)
    C.save(D)
    status('Interval cuaca: ' .. D.weather.refresh .. ' menit.', 2)
    return
  end

  if mode == 'calendar_source' then
    D.calendar.source = v:sub(1, 700)
    writeCalendarSource()
    D.calendar.lastSync = 0
    D.calendar.lastTry = 0
    C.save(D)
    status('Sumber kalender disimpan.', 2)
    if C.trim(D.calendar.source) ~= '' then SinkronKalender() end
    return
  end

  if mode == 'calendar_refresh' then
    local n = tonumber(v)
    if not n or n < 1 or n > 168 then
      status('Interval kalender harus 1-168 jam.', 4)
      return
    end
    D.calendar.refresh = math.floor(n)
    C.save(D)
    status('Interval kalender: ' .. D.calendar.refresh .. ' jam.', 2)
    return
  end

  if mode == 'agenda_add' or mode == 'agenda_edit' then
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
      found.tm, found.t = tm, text:sub(1, 160)
      selectedDate = found.d
    else
      if not parseKey(selectedDate) then selectedDate = today end
      D.events[#D.events + 1] = {
        id = uid(), d = selectedDate, tm = tm, t = text:sub(1, 160),
      }
    end
    D.selectedDate = selectedDate
    C.save(D)
    drawCalendar()
    status(mode == 'agenda_edit' and 'Acara diubah.' or
      'Acara ditambahkan.', 2)
    return
  end

  if mode == 'timer_durations' then
    local a, b = v:match('^(.-)%s*|%s*(.-)$')
    local f, r = tonumber(C.trim(a or '')), tonumber(C.trim(b or ''))
    if not f or not r or f < 1 or f > POMO_MAX or r < 1 or r > REHAT_MAX then
      status('Format: fokus | rehat (1-180 / 1-90).', 5)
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
    return
  end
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
    D.calendar.lastTry = 0
    C.save(D)
    drawCalendar()
    status('Kalender tersinkron: ' .. count .. ' acara.', 4)
  elseif kind == 'KOSONG' then
    D.calendar.lastTry = os.time()
    C.save(D)
    status('Sumber kalender belum diisi.', 4)
  elseif kind == 'GAGAL' then
    D.calendar.lastTry = os.time()
    C.save(D)
    drawCalendar()
    status('Sinkron gagal: ' .. tostring(message or ''), 6)
  else
    status('Sinkron kalender selesai tanpa hasil.', 4)
  end
  redraw()
end

function PrevMonth()
  viewMonth = viewMonth - 1
  if viewMonth < 1 then
    viewMonth = 12
    viewYear = viewYear - 1
  end
  drawCalendar()
end

function NextMonth()
  viewMonth = viewMonth + 1
  if viewMonth > 12 then
    viewMonth = 1
    viewYear = viewYear + 1
  end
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
  local n = #agendasOn(selectedDate)
  status(shortDate(selectedDate) ..
    (n > 0 and (' - ' .. n .. ' acara.') or ' dipilih.'), 2)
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
  drawTargets()
  drawTimer(true)
  drawJournal()
  drawProductivity()
  drawHeroSummary()
  status('Kembali ke hari ini.', 2)
end

function TambahAcara()
  if not parseKey(selectedDate) then selectedDate = today end
  openInput('agenda_add', nil, 1600, 160, 270, 36, 9.4, '', nil, nil,
    copy('calendarAdd') .. ' - ' .. longDate(selectedDate))
end

function KlikAcara(slot)
  local e = agendasOn(selectedDate)[tonumber(slot) or 0]
  if not e then return end
  if e.source == 'ics' then
    status(shortDate(selectedDate) .. ': ' .. agendaValue(e) ..
      ' (dari iCal/ICS)', 5)
    return
  end
  openInput('agenda_edit', e.id, 1600, 160, 270, 36, 9.4, agendaValue(e),
    nil, nil, copy('calendarAdd') .. ' - ' .. longDate(selectedDate))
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

function KalenderSumber()
  openInput('calendar_source', nil, 650, 500, 620, 36, 9.0,
    D.calendar.source or '')
end

function KalenderInterval()
  openInput('calendar_refresh', nil, 780, 500, 360, 36, 9.6,
    tostring(D.calendar.refresh))
end

-- ------------------------------------------------------------------
-- aksi cuaca
-- ------------------------------------------------------------------

function AturKota()
  openInput('weather_city', nil, 700, 500, 520, 36, 10.0,
    D.weather.city or '')
end

function CuacaInterval()
  openInput('weather_refresh', nil, 780, 500, 360, 36, 9.6,
    tostring(D.weather.refresh))
end

function SinkronCuaca()
  if syncingWeather then
    status('Pengambilan cuaca masih berjalan.', 3)
    return
  end
  writeFile(C.weatherCityPath, D.weather.city or '')
  D.weather.lastTry = os.time()
  C.save(D)
  syncingWeather = true
  SKIN:Bang('!CommandMeasure', 'MeasureCuaca', 'Run')
  status('Mengambil cuaca dari Open-Meteo...', 3)
end

function CuacaSelesai()
  syncingWeather = false
  local result = C.trim(readFile(C.weatherStatusPath) or '')
  local kind, message = result:match('^(%u+)|(.*)$')
  if kind == 'OK' then
    weatherData = loadWeatherCache()
    weatherError = false
    D.weather.lastSync = os.time()
    D.weather.lastTry = 0
    C.save(D)
    drawWeather()
    local kota = weatherData and weatherData.KOTA or
      (D.weather.city ~= '' and D.weather.city or 'Malang')
    status('Cuaca diperbarui: ' .. tostring(kota) .. '.', 4)
  elseif kind == 'GAGAL' then
    weatherError = true
    D.weather.lastTry = os.time()
    C.save(D)
    drawWeather()
    status('Cuaca gagal: ' .. tostring(message or ''), 6)
  else
    weatherError = true
    drawWeather()
    status('Cuaca selesai tanpa hasil. Coba lagi.', 4)
  end
  redraw()
end

-- ------------------------------------------------------------------
-- navigasi dan info
-- ------------------------------------------------------------------

function NavDashboard()
  GoToday()
end

function NavTasks()
  D.ui.tab = 'today'
  D.ui.page = 1
  C.save(D)
  drawTodos()
  sorot('tasks', 5)
  status('Task Manager: tab Hari Ini aktif di kartu To-Do List.', 4)
end

function NavHabits()
  local study, exercise = D.targets[1], D.targets[2]
  sorot('habits', 6)
  status('Target Harian: ' .. study.label .. ' ' ..
    percentText(targetRatio(study)) .. ', ' .. exercise.label .. ' ' ..
    percentText(targetRatio(exercise)) ..
    '. Klik kartu untuk ubah menit.', 6)
end

function NavStats()
  sorot('stats', 6)
  ProdInfo()
end

function ProdInfo()
  local done, total = todayTaskStats()
  local focusMin = tonumber(D.pomoMinutes[today]) or 0
  local study = D.targets[1]
  local exercise = D.targets[2]
  local overall = ((total > 0 and done / total or 0) +
    math.min(1, focusMin / math.max(1, D.focusGoal)) +
    targetRatio(study) + targetRatio(exercise)) / 4
  status(percentText(overall) .. ' produktif: ' .. done .. '/' .. total ..
    ' tugas, ' .. math.floor(focusMin) .. '/' .. D.focusGoal ..
    ' mnt fokus, ' .. math.floor(study.minutes) .. '/' .. study.goal ..
    ' mnt belajar, ' .. math.floor(exercise.minutes) .. '/' ..
    exercise.goal .. ' mnt olahraga.', 7)
end

function NotifInfo()
  local n = #agendasOn(today)
  local done, total = todayTaskStats()
  local sessions = tonumber(D.pomo[today]) or 0
  status('Hari ini: ' .. n .. ' acara, ' .. done .. '/' .. total ..
    ' tugas selesai, ' .. sessions .. ' sesi Pomodoro.', 6)
end

function MusikInfo()
  status('Musik lewat NowPlaying Windows. Klik judul untuk buka ' ..
    'pemutar, tombol tengah untuk putar/jeda.', 7)
end

function SetVolumeAt(x)
  local px = tonumber(x) or 0
  local pct = math.floor(clamp((px - 6) / 110 * 100, 0, 100) + 0.5)
  SKIN:Bang('!CommandMeasure', 'MeasureVolume', 'SetVolume ' .. pct)
end

function BukaMusik()
  if not mMusicStatus then
    mMusicStatus = SKIN:GetMeasure('MeasureMusikStatus')
  end
  local statusValue = measureNumber(mMusicStatus)
  if statusValue == 0 then
    SKIN:Bang('!CommandMeasure', 'MeasureMusik', 'OpenPlayer')
    status('Membuka pemutar musik...', 3)
  else
    SKIN:Bang('!CommandMeasure', 'MeasureMediaKey', 'PlayPause')
  end
end

function BukaMenu()
  SKIN:Bang('!SkinMenu')
end

function NavSettings()
  SKIN:Bang('!SkinMenu')
end

function Tentang()
  status('Classic Board ' .. VERSION .. ' - BoardLand. Papan hangat untuk ' ..
    'fokus, target, kalender, dan jurnal. Data tersimpan di folder Rainmeter.',
    8)
end

-- ------------------------------------------------------------------
-- monitor dan siklus hidup
-- ------------------------------------------------------------------

function PindahMonitor()
  local sekarang, daftar = layar.resolve(D.monitor or 0)
  if #daftar < 2 then
    layar.applyCurrent(0, 0, sekarang.index)
    D.monitor = sekarang.index
    appliedMonitor = sekarang.index
    monitorSignature = layar.signature()
    lastMonitorCheck = os.time()
    status('Hanya satu monitor terdeteksi.', 3)
    return
  end
  D.monitor = layar.nextIndex(sekarang.index)
  appliedMonitor = D.monitor
  C.save(D)
  layar.applyCurrent(0, 0, appliedMonitor)
  redrawPending = true
  monitorSignature = layar.signature()
  lastMonitorCheck = os.time()
  status('Pindah ke monitor ' .. tostring(D.monitor) .. '.', 2)
end

function Initialize()
  layar = dofile(SKIN:GetVariable('@') .. 'Lua\\layar.lua')
  local settings = SKIN:GetVariable('SETTINGSPATH', '')
  if settings == '' then
    settings = (os.getenv('APPDATA') or '') .. '\\Rainmeter\\'
  end
  C.dataPath = settings .. 'ClassicBoard.data.lua'
  C.icsPath = settings .. 'ClassicBoard.kalender.ics'
  C.statusPath = settings .. 'ClassicBoard.kalender.status'
  C.sourcePath = settings .. 'ClassicBoard.kalender.txt'
  C.weatherDataPath = settings .. 'ClassicBoard.cuaca.txt'
  C.weatherStatusPath = settings .. 'ClassicBoard.cuaca.status'
  C.weatherCityPath = settings .. 'ClassicBoard.cuaca.kota.txt'

  math.randomseed(os.time() + math.floor((os.clock() % 1) * 100000))
  D = C.load()
  inputMeasure = SKIN:GetMeasure('MeasureInput')

  today = C.today()
  selectedDate = D.selectedDate or today
  if not parseKey(selectedDate) then selectedDate = today end
  D.selectedDate = selectedDate
  local sd = parseKey(selectedDate)
  viewYear, viewMonth = sd.year, sd.month

  loadIcsCache()
  weatherData = loadWeatherCache()
  weatherError = false
  writeFile(C.weatherCityPath, D.weather.city or '')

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
  weatherCheckAt = os.time() + 8
  lastMinute = -1
  lastSecond = -1
  lastMusicSig = ''
  lastVolumeText = ''

  drawAll()
  hideToast()
  show('MeterInputDim', false)
  show('MeterInputShadow', false)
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
    drawTargets()
    drawTimer(true)
    drawJournal()
    drawProductivity()
    drawHeroSummary()
  end

  drawClock(false)
  tickTimer()
  drawMusic(false)

  if statusUntil > 0 and now >= statusUntil then
    hideToast()
    redraw()
  end

  if sorotUntil > 0 and now >= sorotUntil then
    hideSorot()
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

  if not syncing and now >= syncCheckAt then
    syncCheckAt = now + 60
    if C.trim(D.calendar.source) ~= '' then
      local due = D.calendar.refresh * 3600
      if D.calendar.lastSync <= 0 or
         now - math.max(D.calendar.lastSync, D.calendar.lastTry) >= due then
        SinkronKalender()
      end
    end
  end

  if not syncingWeather and now >= weatherCheckAt then
    weatherCheckAt = now + 60
    local due = D.weather.refresh * 60
    if D.weather.lastSync <= 0 or
       now - math.max(D.weather.lastSync, D.weather.lastTry) >= due then
      SinkronCuaca()
    end
  end
end





