-- gitboard.lua - logika papan Git Board
--
-- Kanvas 1920x1050 digambar oleh wallpaper.jpg. Skrip ini mengurus data
-- pengguna, kalender, agenda, target, timer fokus, catatan tempel,
-- kebiasaan, cuaca Open-Meteo, jadwal salat Kemenag, dan akuarium.
--
-- Data pengguna: %APPDATA%\Rainmeter\GitBoard.data.lua
-- Jangan menyimpan data di folder skin karena akan tertimpa saat
-- skin diperbarui.

local P = {}
local layar

-- Fungsi yang dipakai sebelum didefinisikan di bawah.
local openInput
local drawPrayer
local drawWeather
local drawReadme

local D
local today
local selectedDate
local viewYear, viewMonth
local calCells = {}

local timerMode, timerLeft, timerEnd, timerRun
local lastTimerText = ''
local lastTimerMode = ''
local lastTimerRun = nil
local lastFocusTick, lastFocusSave, focusDirty = 0, 0, false
local lastReadmeUpdate = 0
local lastReadmeText = ''
local lastReadmeQuote = ''

local lastPrayer = ''
local lastPrayerIndex = -1

local inputMeasure
local batteryMeasure, batteryStatusMeasure
local inputMode, inputRef = nil, nil

local notePage = 1
local NOTES_PER_PAGE = 2
local MAX_NOTES = 8
local notesKey = ''

local statusUntil = 0

local SHALAT_DIR = ''
local shalatConfig, shalatSchedule = nil, nil
local shalatScheduleMonth = ''
local shalatBusy, shalatBusyUntil, shalatRetryAt = false, 0, 0
local shalatMode = 'muat'
local shalatErr = ''

local WEATHER_DIR = ''
local W = { suhu = '--', kode = '', is_day = '1', waktu = '', kota = 'Kota Makassar', daerah = 'Sulawesi Selatan' }
local weatherBusy, weatherBusyUntil = false, 0
local weatherMode = 'muat'
local weatherErr = ''
local weatherLastFetch = 0
local weatherSyncAt = 0
local lastWeatherSig = ''

local appliedMonitor = 0
local monitorSignature = ''
local lastMonitorCheck = 0
local lastShalatEnsure = 0

local MAX_TASKS = 5
local TASK_TOP = 124
local TASK_STEP = 52

local MODE = {
  fokus = { m = 25, label = 'Fokus', color = '94,234,212' },
  rehat = { m = 5, label = 'Rehat', color = '74,222,128' },
  panjang = { m = 15, label = 'Panjang', color = '167,139,250' },
}
local MODE_ORDER = { 'fokus', 'rehat', 'panjang' }

local STICKY = {
  '246,227,160,255',
  '247,196,214,255',
  '198,235,220,255',
  '215,206,247,255',
}

local HARI = { 'Minggu', 'Senin', 'Selasa', 'Rabu', 'Kamis', 'Jumat', 'Sabtu' }
local BULAN = { 'Januari', 'Februari', 'Maret', 'April', 'Mei', 'Juni',
                'Juli', 'Agustus', 'September', 'Oktober', 'November', 'Desember' }
local BLN = { 'Jan', 'Feb', 'Mar', 'Apr', 'Mei', 'Jun',
              'Jul', 'Agu', 'Sep', 'Okt', 'Nov', 'Des' }
local HIJRI = { 'Muharram', 'Safar', 'Rabiulawal', 'Rabiulakhir', 'Jumadilawal',
                'Jumadilakhir', 'Rajab', "Sya'ban", 'Ramadan', 'Syawal',
                'Zulkaidah', 'Zulhijah' }

local HIJRI_START = os.time({ year = 2018, month = 9, day = 11, hour = 12 })
local HIJRI_BITS =
    '01011101010010101101101001010101101010101010101101011001' ..
    '01010111010010010111011001001011101010100101101101010010' ..
    '10110110101001010110110100101010111010010101011100101010' ..
    '01110101010100110101101010010101110101001001101110100100' ..
    '11011101001001101101010100110101101010101010101011010100' ..
    '10110110101001010111010100100111101010010101101101001010'
local HIJRI_DAYS = 0
for i = 1, #HIJRI_BITS do
  HIJRI_DAYS = HIJRI_DAYS + (HIJRI_BITS:sub(i, i) == '1' and 30 or 29)
end

local HABITS = { 'Minum air', 'Olahraga', 'Baca buku', 'Tidur awal' }

-- Pintasan apps.lnk. Ikon bawaan bisa diganti dengan nama berkas PNG di
-- folder @Resources\Images, misalnya "app_terminal.png".
local APP_ICONS = {
  browser = 'app_browser.png',
  explorer = 'app_explorer.png',
  notepad = 'app_notepad.png',
  calculator = 'app_calculator.png',
  settings = 'app_settings.png',
  recycle = 'app_recycle.png',
  terminal = 'app_terminal.png',
  code = 'app_code.png',
  folder = 'app_folder.png',
  music = 'app_music.png',
  chat = 'app_chat.png',
  camera = 'app_camera.png',
  game = 'app_game.png',
  mail = 'app_mail.png',
  generic = 'app_generic.png',
}

local DEFAULT_APPS = {
  { label = 'Browser', target = 'https://github.com', icon = 'browser' },
  { label = 'Explorer', target = 'explorer.exe', icon = 'explorer' },
  { label = 'Notepad', target = 'notepad.exe', icon = 'notepad' },
  { label = 'Kalkulator', target = 'calc.exe', icon = 'calculator' },
  { label = 'Setelan', target = 'ms-settings:', icon = 'settings' },
  { label = 'Sampah', target = 'shell:RecycleBinFolder', icon = 'recycle' },
  { label = 'Chat', target = 'https://web.whatsapp.com', icon = 'chat' },
  { label = 'Musik', target = 'https://open.spotify.com', icon = 'music' },
  { label = 'Kamera', target = 'microsoft.windows.camera:', icon = 'camera' },
}

----------------------------------------------------------------------
-- utilitas
----------------------------------------------------------------------
local function pad(n)
  return string.format('%02d', tonumber(n) or 0)
end

local function fileExists(path)
  local f = io.open(path, 'rb')
  if not f then return false end
  f:close()
  return true
end

local function ensureDir(path)
  local clean = tostring(path or ''):gsub('\\+$', '')
  if clean == '' then return end
  os.execute('if not exist "' .. clean .. '" mkdir "' .. clean .. '" >nul 2>nul')
end

local function readKV(path)
  local f = io.open(path, 'r')
  if not f then return nil end
  local out = {}
  for line in f:lines() do
    local k, v = line:match('^([^=]+)=(.*)$')
    if k then out[k] = v end
  end
  f:close()
  return out
end

local function writeKV(path, pairsList)
  local f = io.open(path, 'w')
  if not f then return false end
  for _, item in ipairs(pairsList) do
    f:write(item[1] .. '=' .. tostring(item[2]) .. '\n')
  end
  f:close()
  return true
end

local function readLines(path)
  local f = io.open(path, 'r')
  if not f then return nil end
  local out = {}
  for line in f:lines() do
    if line ~= '' then out[#out + 1] = line end
  end
  f:close()
  return out
end

local function shortCity(name)
  local s = tostring(name or ''):gsub('^%s+', ''):gsub('%s+$', '')
  s = s:gsub('^Kota%s+', ''):gsub('^KOTA%s+', '')
  s = s:gsub('^Kab%.%s*', ''):gsub('^Kabupaten%s+', ''):gsub('^KAB%.%s*', ''):gsub('^KABUPATEN%s+', '')
  s = s:lower():gsub('(%a)([%a%-]*)', function(a, b)
    return a:upper() .. b
  end)
  return s
end

local function keyOf(d)
  return string.format('%04d-%02d-%02d', tonumber(d.year) or 1970,
    tonumber(d.month) or 1, tonumber(d.day) or 1)
end

local function parseKey(k)
  local y, m, d = tostring(k or ''):match('^(%d%d%d%d)%-(%d%d)%-(%d%d)$')
  if not y then return nil end
  y, m, d = tonumber(y), tonumber(m), tonumber(d)
  if m < 1 or m > 12 or d < 1 or d > 31 then return nil end
  return { year = y, month = m, day = d }
end

local function addDays(k, n)
  local d = parseKey(k)
  if not d then return k end
  local t = os.time({ year = d.year, month = d.month, day = d.day, hour = 12 })
  t = t + (tonumber(n) or 0) * 86400
  return keyOf(os.date('*t', t))
end

local function weekdayOf(k)
  local d = parseKey(k)
  if not d then return 0 end
  return tonumber(os.date('%w', os.time({
    year = d.year, month = d.month, day = d.day, hour = 12,
  }))) or 0
end

local function longDate(k)
  local d = parseKey(k)
  if not d then return '-' end
  return HARI[weekdayOf(k) + 1] .. ', ' .. d.day .. ' ' .. BULAN[d.month] .. ' ' .. d.year
end

function P.safe(v)
  local s = tostring(v or '')
  s = s:gsub('[\r\n]+', ' ')
  s = s:gsub('"', "'")
  s = s:gsub('#', '')
  -- Kurung siku di-escape agar ditampilkan apa adanya, bukan sebagai
  -- section variable Rainmeter.
  s = s:gsub('%[', '[*'):gsub('%]', '*]')
  return s
end

function P.inputSafe(v)
  local s = tostring(v or '')
  s = s:gsub('[\r\n]+', ' ')
  s = s:gsub('"', "'")
  return s
end

function P.trim(s)
  return (tostring(s or ''):gsub('^%s+', ''):gsub('%s+$', ''))
end

function P.today()
  return keyOf(os.date('*t'))
end

function P.uid()
  return tostring(os.time()) .. '-' .. tostring(math.random(100000, 999999))
end

local function setText(meter, text)
  SKIN:Bang('!SetOption', meter, 'Text', P.safe(text))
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

local function hideStatus()
  show('MeterStatus', false)
  show('MeterStatusBg', false)
  statusUntil = 0
end

local function status(msg, secs)
  msg = P.trim(msg or '')
  if msg == '' then return end
  setText('MeterStatus', msg)
  show('MeterStatus', true)
  show('MeterStatusBg', true)
  statusUntil = os.time() + (tonumber(secs) or 3)
  redraw()
end

----------------------------------------------------------------------
-- kalender Hijriah (Umm al-Qura)
----------------------------------------------------------------------
local function hijriOf(d)
  if not d then return nil end
  local t = os.time({ year = d.year, month = d.month, day = d.day, hour = 12 })
  local diff = math.floor((t - HIJRI_START) / 86400 + 0.5)
  if diff < 0 or diff >= HIJRI_DAYS then return nil end
  local idx = 0
  while idx < #HIJRI_BITS do
    local len = (HIJRI_BITS:sub(idx + 1, idx + 1) == '1') and 30 or 29
    if diff < len then
      return 1440 + math.floor(idx / 12), (idx % 12) + 1, diff + 1
    end
    diff = diff - len
    idx = idx + 1
  end
  return nil
end

local function hijriText(k)
  local d = parseKey(k)
  local y, m, day = hijriOf(d)
  if not y then return '-' end
  return day .. ' ' .. HIJRI[m] .. ' ' .. y .. ' H'
end

----------------------------------------------------------------------
-- penyimpanan data
----------------------------------------------------------------------
local function quote(v)
  return string.format('%q', v)
end

local function serialize(v, indent)
  local t = type(v)
  if t == 'nil' then
    return 'nil'
  elseif t == 'boolean' or t == 'number' then
    return tostring(v)
  elseif t == 'string' then
    return quote(v)
  elseif t == 'table' then
    local padText = string.rep('  ', indent or 0)
    local out = { '{' }
    local n = 0
    for _ in pairs(v) do n = n + 1 end
    if n == 0 then return '{}' end
    for k, val in pairs(v) do
      local key
      if type(k) == 'string' and k:match('^[%a_][%w_]*$') then
        key = k
      else
        key = '[' .. serialize(k, 0) .. ']'
      end
      out[#out + 1] = padText .. '  ' .. key .. ' = ' .. serialize(val, (indent or 0) + 1) .. ','
    end
    out[#out + 1] = padText .. '}'
    return table.concat(out, '\n')
  end
  return 'nil'
end

function P.save(data)
  data = data or {}
  data.rev = (tonumber(data.rev) or 0) + 1
  local body = '-- Git Board: data pengguna. Jangan diedit saat Rainmeter berjalan.\nreturn '
    .. serialize(data, 0) .. '\n'
  local f = io.open(P.dataPath, 'w')
  if not f then return false end
  f:write(body)
  f:close()
  return true
end

local function normalize(d)
  d = d or {}
  d.todos = d.todos or {}
  d.notes = d.notes or {}
  d.agenda = d.agenda or {}
  d.habits = d.habits or {}
  d.pomo = d.pomo or {}
  d.fsec = d.fsec or {}
  d.timer = d.timer or { mode = 'fokus', left = 1500, run = false, endAt = 0 }
  d.monitor = math.floor(tonumber(d.monitor) or 0)
  if d.monitor < 0 then d.monitor = 0 end
  d.selectedDate = d.selectedDate or P.today()
  if not parseKey(d.selectedDate) then d.selectedDate = P.today() end
  d.readmeQuote = tostring(d.readmeQuote or 'Konsisten lebih penting daripada sempurna.')
  if #d.readmeQuote > 72 then d.readmeQuote = d.readmeQuote:sub(1, 72) end
  d.ui = d.ui or {}

  d.apps = type(d.apps) == 'table' and d.apps or {}
  for i, bawaan in ipairs(DEFAULT_APPS) do
    local app = d.apps[i]
    if type(app) ~= 'table' then app = {} end
    app.label = P.trim(app.label or bawaan.label)
    app.target = P.trim(app.target or bawaan.target)
    app.icon = P.trim(app.icon or bawaan.icon)
    if app.label == '' then app.label = bawaan.label end
    if #app.label > 18 then app.label = app.label:sub(1, 18) end
    app.target = app.target:gsub('[\r\n]+', ' '):gsub('"', '')
    if app.target == '' then app.target = bawaan.target end
    if not APP_ICONS[app.icon] and not app.icon:match('%.%a%a%a%a?$') then
      app.icon = bawaan.icon
    end
    d.apps[i] = app
  end
  while #d.apps > #DEFAULT_APPS do table.remove(d.apps) end

  while #d.todos > MAX_TASKS do table.remove(d.todos) end
  for _, t in ipairs(d.todos) do
    t.id = t.id or P.uid()
    t.t = tostring(t.t or '')
    t.done = t.done and true or false
    t.dd = tostring(t.dd or '')
  end

  if #d.notes > MAX_NOTES then
    for i = #d.notes, MAX_NOTES + 1, -1 do table.remove(d.notes, i) end
  end
  for _, n in ipairs(d.notes) do
    n.id = n.id or P.uid()
    n.t = tostring(n.t or '')
    n.c = tonumber(n.c) or 0
    if n.c < 0 or n.c > 3 then n.c = 0 end
  end

  for _, a in ipairs(d.agenda) do
    a.id = a.id or P.uid()
    a.d = tostring(a.d or '')
    a.t = tostring(a.t or '')
    a.tm = tostring(a.tm or '')
  end

  if not MODE[d.timer.mode] then d.timer.mode = 'fokus' end
  d.timer.left = math.max(0, tonumber(d.timer.left) or MODE[d.timer.mode].m * 60)
  d.timer.run = d.timer.run and true or false
  d.timer.endAt = tonumber(d.timer.endAt) or 0
  return d
end

local function seed()
  local t = P.today()
  return {
    rev = 1,
    todos = {
      { id = P.uid(), t = 'Rapikan meja dan buka jendela', done = true, dd = t },
      { id = P.uid(), t = 'Tulis tiga hal yang harus selesai', done = false, dd = '' },
      { id = P.uid(), t = 'Matikan notifikasi selama fokus', done = false, dd = '' },
    },
    notes = {
      { id = P.uid(), t = 'Shalat dulu, baru commit. Fokus 25 menit, lalu rehat.', c = 0 },
      { id = P.uid(), t = 'Push kecil tiap hari. Rapikan meja sebelum pulang.', c = 1 },
    },
    agenda = {
      { id = P.uid(), d = t, tm = '09:00', t = 'Review pull request' },
      { id = P.uid(), d = t, tm = '14:30', t = 'Rapat tim' },
    },
    habits = {},
    pomo = {},
    fsec = {},
    apps = {
      { label = 'Browser', target = 'https://github.com', icon = 'browser' },
      { label = 'Explorer', target = 'explorer.exe', icon = 'explorer' },
      { label = 'Notepad', target = 'notepad.exe', icon = 'notepad' },
      { label = 'Kalkulator', target = 'calc.exe', icon = 'calculator' },
      { label = 'Setelan', target = 'ms-settings:', icon = 'settings' },
      { label = 'Sampah', target = 'shell:RecycleBinFolder', icon = 'recycle' },
    },
    selectedDate = t,
    readmeQuote = 'Konsisten lebih penting daripada sempurna.',
    timer = { mode = 'fokus', left = 1500, run = false, endAt = 0 },
    monitor = 0,
    ui = {},
  }
end

function P.load()
  local ok, data = false, nil
  local f = io.open(P.dataPath, 'r')
  if f then
    f:close()
    ok, data = pcall(dofile, P.dataPath)
  end
  if ok and type(data) == 'table' then
    return normalize(data)
  end
  local d = seed()
  P.save(d)
  return d
end

----------------------------------------------------------------------
-- jadwal salat Kemenag
----------------------------------------------------------------------
local function loadShalatConfig()
  local kv = readKV(SHALAT_DIR .. 'daerah.txt')
  if kv and kv.id and kv.lokasi then
    shalatConfig = {
      id = kv.id,
      lokasi = kv.lokasi,
      daerah = kv.daerah or '',
    }
  else
    shalatConfig = {
      id = '2622',
      lokasi = 'KOTA MAKASSAR',
      daerah = 'SULAWESI SELATAN',
    }
  end
  return shalatConfig
end

local function loadShalatSchedule(month)
  local lines = readLines(SHALAT_DIR .. 'jadwal-' .. month .. '.txt')
  if not lines then return false end
  local out = {}
  for _, line in ipairs(lines) do
    local d, subuh, dzuhur, ashar, maghrib, isya =
      line:match('^(%d%d%d%d%-%d%d%-%d%d)|(%d%d:%d%d)|(%d%d:%d%d)|(%d%d:%d%d)|(%d%d:%d%d)|(%d%d:%d%d)$')
    if d then
      out[d] = {
        subuh = subuh, dzuhur = dzuhur, ashar = ashar,
        maghrib = maghrib, isya = isya,
      }
    end
  end
  shalatSchedule = out
  shalatScheduleMonth = month
  return true
end

local function parseClock(value)
  local h, m = tostring(value or ''):match('^(%d%d):(%d%d)$')
  if not h then return nil end
  return tonumber(h), tonumber(m)
end

local function kemenagTimes(k)
  local row = shalatSchedule and shalatSchedule[k]
  if not row then return nil end
  local keys = {
    { 'Subuh', 'subuh' }, { 'Dzuhur', 'dzuhur' }, { 'Ashar', 'ashar' },
    { 'Maghrib', 'maghrib' }, { 'Isya', 'isya' },
  }
  local out = {}
  for _, item in ipairs(keys) do
    local h, m = parseClock(row[item[2]])
    if not h then return nil end
    out[#out + 1] = { name = item[1], h = h, m = m }
  end
  return out
end

local function fetchShalat(mode, kota)
  if shalatBusy then return false end
  ensureDir(SHALAT_DIR)
  os.remove(SHALAT_DIR .. 'hasil.txt')
  local pairsList = { { 'mode', mode or 'muat' } }
  if kota and kota ~= '' then
    pairsList[#pairsList + 1] = { 'kota', kota }
  end
  if not writeKV(SHALAT_DIR .. 'perintah.txt', pairsList) then
    shalatRetryAt = os.time() + 300
    status('Folder jadwal salat belum siap', 4)
    return false
  end
  shalatBusy = true
  shalatBusyUntil = os.time() + 45
  shalatMode = mode or 'muat'
  if shalatMode == 'pilih' then
    status('Mencari kota dan jadwal Kemenag...', 8)
  else
    status('Memuat jadwal Kemenag...', 4)
  end
  SKIN:Bang('!CommandMeasure', 'MeasureShalat', 'Run')
  return true
end

local function ensureShalatMonth()
  local month = tostring(today or ''):sub(1, 7)
  if month == '' then return end
  if shalatScheduleMonth == month and shalatSchedule then return end
  if loadShalatSchedule(month) then return end
  if not shalatBusy and os.time() >= shalatRetryAt then
    fetchShalat('muat')
  end
end

local function checkShalat()
  if not shalatBusy then return end
  local kv = readKV(SHALAT_DIR .. 'hasil.txt')
  if not kv or (kv.ok ~= '1' and kv.ok ~= '0') then
    if os.time() > shalatBusyUntil then
      shalatBusy = false
      shalatRetryAt = os.time() + 600
      shalatErr = 'Kemenag tidak merespons. Coba lagi nanti.'
      status(shalatErr, 5)
      drawPrayer(true)
    end
    return
  end
  os.remove(SHALAT_DIR .. 'hasil.txt')
  shalatBusy = false
  if kv.ok == '1' then
    shalatErr = ''
    loadShalatConfig()
    shalatScheduleMonth = ''
    loadShalatSchedule(tostring(today):sub(1, 7))
    lastPrayer = ''
    weatherSyncAt = 0
    drawPrayer(true)
    drawWeather(true)
    if shalatMode == 'pilih' then
      status('Kota: ' .. shortCity(shalatConfig.lokasi) .. ' (cuaca & salat)', 4)
    end
  else
    shalatErr = kv.err and kv.err ~= '' and kv.err or 'Kota tidak ditemukan'
    shalatRetryAt = os.time() + 300
    status(shalatErr, 5)
    drawPrayer(true)
  end
end

local prayerDay, prayerCache = nil, nil

local function timesForToday()
  if prayerDay ~= today then
    prayerDay = today
    prayerCache = kemenagTimes(today)
  end
  return prayerCache
end

local function nextPrayer(times, now)
  if not times then return 1, 0 end
  local nowSec = now.hour * 3600 + now.min * 60 + now.sec
  for i, t in ipairs(times) do
    local sec = t.h * 3600 + t.m * 60
    if sec > nowSec then
      return i, sec - nowSec
    end
  end
  local first = times[1]
  return 1, 86400 - nowSec + first.h * 3600 + first.m * 60
end

local function fmtCountdown(sec)
  sec = math.max(0, math.floor(sec))
  return pad(math.floor(sec / 3600)) .. ':' ..
    pad(math.floor((sec % 3600) / 60)) .. ':' .. pad(sec % 60)
end

function drawPrayer(force)
  local city = shortCity(shalatConfig and shalatConfig.lokasi or 'KOTA MAKASSAR')
  setText('MeterSholatKota', city)
  local times = timesForToday()
  if not times then
    if shalatBusy then
      setText('MeterSholatBerikut', 'Memuat jadwal Kemenag...')
      setText('MeterSholatSumber', 'Sumber: Kemenag | myquran.com')
    else
      setText('MeterSholatBerikut', shalatErr ~= '' and ('Kemenag: ' .. shalatErr) or 'Jadwal bulan ini belum tersedia')
      setText('MeterSholatSumber', shalatErr ~= '' and shalatErr or 'Sumber: Kemenag | myquran.com')
    end
    setText('MeterSholatHitung', '--:--:--')
    for i = 1, 5 do
      setText('MeterSholatWaktu' .. i, '--:--')
      setOpt('MeterSholatWaktu' .. i, 'FontColor', '100,101,112,255')
      show('MeterSholatAktif' .. i, false)
    end
    lastPrayer = ''
    return
  end

  local now = os.date('*t')
  local idx, remain = nextPrayer(times, now)
  local sig = tostring(idx) .. '|' .. tostring(remain) .. '|' .. city
  if not force and sig == lastPrayer then return end
  lastPrayer = sig
  lastPrayerIndex = idx

  setText('MeterSholatBerikut', 'Berikutnya | ' .. times[idx].name)
  setText('MeterSholatHitung', fmtCountdown(remain))
  setText('MeterSholatSumber', 'Sumber: Kemenag | myquran.com')
  for i, t in ipairs(times) do
    setText('MeterSholatWaktu' .. i, pad(t.h) .. ':' .. pad(t.m))
    setOpt('MeterSholatWaktu' .. i, 'FontColor',
      i == idx and '94,234,212,255' or '138,139,150,255')
    show('MeterSholatAktif' .. i, i == idx)
  end
  redraw()
end

function GantiKotaSholat()
  local current = shalatConfig and shortCity(shalatConfig.lokasi) or ''
  openInput('shalat_kota', nil, 1494, 667, 320, 30, 'JetBrains Mono', 10, current)
end

----------------------------------------------------------------------
-- cuaca Open-Meteo
----------------------------------------------------------------------
local function loadWeatherCache()
  local kv = readKV(WEATHER_DIR .. 'cuaca.txt')
  if kv then
    W.suhu = kv.suhu or '--'
    W.kode = kv.kode or ''
    W.is_day = kv.is_day or '1'
    W.waktu = kv.waktu or ''
    W.kota = kv.kota or 'Kota Makassar'
    W.daerah = kv.daerah or 'Sulawesi Selatan'
  end
end

local function weatherDesc(code, isDay)
  code = tonumber(code) or -1
  if code == 0 then return isDay == '0' and 'Cerah (malam)' or 'Cerah' end
  if code == 1 then return 'Cerah berawan' end
  if code == 2 then return 'Berawan' end
  if code == 3 then return 'Mendung' end
  if code == 45 or code == 48 then return 'Kabut' end
  if code == 51 or code == 53 or code == 55 then return 'Gerimis' end
  if code == 56 or code == 57 then return 'Gerimis beku' end
  if code == 61 or code == 63 or code == 65 then return 'Hujan' end
  if code == 66 or code == 67 then return 'Hujan beku' end
  if code == 71 or code == 73 or code == 75 or code == 77 then return 'Salju' end
  if code == 80 or code == 81 then return 'Hujan lokal' end
  if code == 82 then return 'Hujan lebat' end
  if code == 85 or code == 86 then return 'Hujan salju' end
  if code == 95 then return 'Badai' end
  if code == 96 or code == 99 then return 'Badai es' end
  return 'Berawan'
end

local function weatherIcon(code, isDay)
  code = tonumber(code) or -1
  if code == 0 then return isDay == '0' and 'cuaca_malam' or 'cuaca_cerah' end
  if code == 1 or code == 2 then return isDay == '0' and 'cuaca_malam_berawan' or 'cuaca_cerah_berawan' end
  if code == 3 then return 'cuaca_berawan' end
  if code == 45 or code == 48 then return 'cuaca_kabut' end
  if code == 51 or code == 53 or code == 55 or code == 56 or code == 57 then return 'cuaca_gerimis' end
  if code == 61 or code == 63 or code == 65 or code == 66 or code == 67 or
     code == 80 or code == 81 or code == 82 then return 'cuaca_hujan' end
  if code == 71 or code == 73 or code == 75 or code == 77 or code == 85 or code == 86 then return 'cuaca_salju' end
  if code == 95 or code == 96 or code == 99 then return 'cuaca_badai' end
  return 'cuaca_berawan'
end

-- Kota cuaca mengikuti kota jadwal salat supaya pengguna hanya mengisi sekali.
local function weatherCity()
  if shalatConfig and shalatConfig.lokasi and shalatConfig.lokasi ~= '' then
    return shortCity(shalatConfig.lokasi)
  end
  return shortCity(W.kota)
end

drawWeather = function(force)
  local city = weatherCity()
  local sig = tostring(W.suhu) .. '|' .. tostring(W.kode) .. '|' ..
    tostring(W.is_day) .. '|' .. tostring(city)
  if not force and sig == lastWeatherSig then return end
  lastWeatherSig = sig

  local suhu = tostring(W.suhu or '--')
  SKIN:Bang('!SetVariable', 'CuacaSuhu', suhu)
  SKIN:Bang('!UpdateMeter', 'MeterCuacaSuhu')
  setText('MeterCuacaKota', city .. ' | ' .. weatherDesc(W.kode, W.is_day))
  setOpt('MeterCuacaIkon', 'ImageName', '#@#Images\\' .. weatherIcon(W.kode, W.is_day) .. '.png')
  redraw()
end

local function fetchCuaca(mode, kota)
  if weatherBusy then return false end
  ensureDir(WEATHER_DIR)
  os.remove(WEATHER_DIR .. 'hasil.txt')
  local pairsList = { { 'mode', mode or 'muat' } }
  if kota and kota ~= '' then
    pairsList[#pairsList + 1] = { 'kota', kota }
  end
  if not writeKV(WEATHER_DIR .. 'perintah.txt', pairsList) then
    status('Folder cuaca belum siap', 4)
    return false
  end
  weatherBusy = true
  weatherBusyUntil = os.time() + 45
  weatherMode = mode or 'muat'
  weatherLastFetch = os.time()
  if weatherMode == 'pilih' then
    status('Mencari kota cuaca...', 8)
  end
  SKIN:Bang('!CommandMeasure', 'MeasureCuaca', 'Run')
  return true
end

local function checkCuaca()
  if not weatherBusy then return end
  local kv = readKV(WEATHER_DIR .. 'hasil.txt')
  if not kv or (kv.ok ~= '1' and kv.ok ~= '0') then
    if os.time() > weatherBusyUntil then
      weatherBusy = false
      weatherErr = 'Open-Meteo tidak merespons. Coba lagi nanti.'
      status(weatherErr, 5)
    end
    return
  end
  os.remove(WEATHER_DIR .. 'hasil.txt')
  weatherBusy = false
  if kv.ok == '1' then
    weatherErr = ''
    loadWeatherCache()
    drawWeather(true)
    if weatherMode == 'pilih' then
      status('Cuaca: ' .. shortCity(W.kota), 4)
    end
  else
    weatherErr = kv.err and kv.err ~= '' and kv.err or 'Kota cuaca tidak ditemukan'
    status(weatherErr, 5)
  end
end

local function ensureCuaca()
  if weatherBusy then return end
  local target = weatherCity()
  if target ~= '' and shortCity(W.kota) ~= target then
    -- Cuaca lama masih dari kota lain; cari kota yang sama dengan jadwal salat.
    if os.time() >= weatherSyncAt then
      weatherSyncAt = os.time() + 300
      fetchCuaca('pilih', target)
    end
    return
  end
  if os.time() - weatherLastFetch >= 900 then
    fetchCuaca('muat')
  end
end

-- Klik kartu cuaca memakai input kota yang sama dengan jadwal salat.
function GantiKotaCuaca()
  GantiKotaSholat()
end

----------------------------------------------------------------------
-- kalender dan agenda
----------------------------------------------------------------------
local function monthCells(year, month)
  local first = os.time({ year = year, month = month, day = 1, hour = 12 })
  local wd = tonumber(os.date('%w', first))
  local off = (wd + 6) % 7
  local cells = {}
  for i = 0, 41 do
    local t = os.time({ year = year, month = month, day = 1 - off + i, hour = 12 })
    local dt = os.date('*t', t)
    cells[#cells + 1] = {
      k = keyOf(dt),
      n = dt.day,
      out = (dt.month ~= month),
      wd = tonumber(os.date('%w', t)),
    }
  end
  return cells
end

local function eventDates()
  local set = {}
  for _, a in ipairs(D.agenda) do set[a.d] = true end
  return set
end

local function agendasOn(k)
  local out = {}
  for _, a in ipairs(D.agenda) do
    if a.d == k then out[#out + 1] = a end
  end
  table.sort(out, function(a, b)
    return (a.tm or '') < (b.tm or '')
  end)
  return out
end

local function cellBox(i)
  local idx = (tonumber(i) or 1) - 1
  local row, col = math.floor(idx / 7), idx % 7
  return 966 + col * 64 + 12, 154 + row * 38, col, row
end

local function drawCalendar()
  setText('MeterKalBulan', BULAN[viewMonth])
  setText('MeterKalTahun', tostring(viewYear))
  setText('MeterKalHijri', hijriText(selectedDate))

  calCells = monthCells(viewYear, viewMonth)
  local ev = eventDates()
  local selectedCell, todayCell

  for i = 1, 42 do
    local c = calCells[i]
    setText('MeterKalHari' .. i, tostring(c.n))
    local color = '230,228,238,255'
    if c.out then color = '100,101,112,255' end
    if c.k == today then color = '123,231,224,255' end
    if c.k == selectedDate then color = '17,24,28,255' end
    setOpt('MeterKalHari' .. i, 'FontColor', color)
    show('MeterKalHari' .. i, true)
    show('MeterKalHit' .. i, true)
    if ev[c.k] then
      show('MeterKalTitik' .. i, true)
    else
      show('MeterKalTitik' .. i, false)
    end
    if c.k == selectedDate then selectedCell = i end
    if c.k == today then todayCell = i end
  end

  if selectedCell then
    local x, y = cellBox(selectedCell)
    setOpt('MeterKalPilih', 'X', x)
    setOpt('MeterKalPilih', 'Y', y)
    show('MeterKalPilih', true)
  else
    show('MeterKalPilih', false)
  end

  if todayCell and today ~= selectedDate then
    local x, y = cellBox(todayCell)
    setOpt('MeterKalHariIni', 'X', x)
    setOpt('MeterKalHariIni', 'Y', y)
    show('MeterKalHariIni', true)
  else
    show('MeterKalHariIni', false)
  end

  local list = agendasOn(selectedDate)
  local summary = '// ' .. longDate(selectedDate) .. ' - '
  if #list == 0 then
    summary = summary .. 'belum ada agenda'
  elseif #list > 4 then
    summary = summary .. #list .. ' agenda (' .. #list - 4 .. ' tersembunyi)'
  else
    summary = summary .. #list .. ' agenda'
  end
  setText('MeterAgendaRingkas', summary)

  for slot = 1, 4 do
    local a = list[slot]
    if a then
      local hasTime = a.tm ~= ''
      local bw = hasTime and 50 or 68
      setShape('MeterAgendaJamBg' .. slot,
        'Rectangle 0,0,' .. bw .. ',20,5 | Fill Color 30,31,36,255' ..
        ' | StrokeWidth 1 | Stroke Color 244,114,182,255')
      setText('MeterAgendaJam' .. slot, hasTime and a.tm or 'SEHARIAN')
      setOpt('MeterAgendaJam' .. slot, 'FontColor', '244,114,182,255')
      setOpt('MeterAgendaJam' .. slot, 'X', 966 + math.floor(bw / 2))
      setOpt('MeterAgendaTeks' .. slot, 'X', hasTime and 1028 or 1044)
      setOpt('MeterAgendaTeks' .. slot, 'W', hasTime and 330 or 314)
      setText('MeterAgendaTeks' .. slot, a.t)
      show('MeterAgendaJamBg' .. slot, true)
      show('MeterAgendaJam' .. slot, true)
      show('MeterAgendaTeks' .. slot, true)
      show('MeterAgendaHapus' .. slot, true)
      show('MeterAgendaHapusHit' .. slot, true)
    else
      show('MeterAgendaJamBg' .. slot, false)
      show('MeterAgendaJam' .. slot, false)
      show('MeterAgendaTeks' .. slot, false)
      show('MeterAgendaHapus' .. slot, false)
      show('MeterAgendaHapusHit' .. slot, false)
    end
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
  if idx < 1 or idx > 42 then return end
  if not calCells[idx] then return end
  selectedDate = calCells[idx].k
  D.selectedDate = selectedDate
  P.save(D)
  drawCalendar()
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

function AddAgenda()
  openInput('agenda_add', nil, 1014, 404, 250, 30, 'JetBrains Mono', 10.5, '')
end

function DeleteAgendaSlot(slot)
  slot = tonumber(slot) or 0
  local list = agendasOn(selectedDate)
  local a = list[slot]
  if not a then return end
  for i, item in ipairs(D.agenda) do
    if item.id == a.id then
      table.remove(D.agenda, i)
      break
    end
  end
  P.save(D)
  drawCalendar()
  status('Agenda dihapus', 2)
end

----------------------------------------------------------------------
-- target
----------------------------------------------------------------------
local function drawTasks()
  local total = #D.todos
  local done = 0
  for i = 1, math.min(total, MAX_TASKS) do
    if D.todos[i].done then done = done + 1 end
  end
  setText('MeterTaskCount', '> ' .. done .. ' dari ' .. total .. ' selesai')

  for i = 1, MAX_TASKS do
    local t = D.todos[i]
    if t then
      setText('MeterTaskCek' .. i, t.done and '[x]' or '[ ]')
      setOpt('MeterTaskCek' .. i, 'FontColor',
        t.done and '74,222,128,255' or '100,101,112,255')
      setText('MeterTaskText' .. i, t.t)
      setOpt('MeterTaskText' .. i, 'FontColor',
        t.done and '116,118,128,255' or '232,230,240,255')
      show('MeterTaskNum' .. i, true)
      show('MeterTaskCek' .. i, true)
      show('MeterTaskText' .. i, true)
      show('MeterTaskDel' .. i, true)
      show('MeterTaskCekHit' .. i, true)
      show('MeterTaskTextHit' .. i, true)
      show('MeterTaskDelHit' .. i, true)
    else
      show('MeterTaskNum' .. i, false)
      show('MeterTaskCek' .. i, false)
      show('MeterTaskText' .. i, false)
      show('MeterTaskDel' .. i, false)
      show('MeterTaskCekHit' .. i, false)
      show('MeterTaskTextHit' .. i, false)
      show('MeterTaskDelHit' .. i, false)
    end
  end
  redraw()
end

function ToggleTask(i)
  local t = D.todos[tonumber(i) or 0]
  if not t then return end
  t.done = not t.done
  t.dd = t.done and today or ''
  P.save(D)
  drawTasks()
  status(t.done and 'Target selesai' or 'Target dibuka', 2)
end

function DeleteTask(i)
  i = tonumber(i) or 0
  if not D.todos[i] then return end
  table.remove(D.todos, i)
  P.save(D)
  drawTasks()
  status('Target dihapus', 2)
end

function ClearDone()
  local keep, removed = {}, 0
  for _, t in ipairs(D.todos) do
    if t.done then
      removed = removed + 1
    else
      keep[#keep + 1] = t
    end
  end
  if removed == 0 then
    status('Belum ada target yang selesai', 2)
    return
  end
  D.todos = keep
  P.save(D)
  drawTasks()
  status(removed .. ' target selesai dihapus', 2)
end

function AddTask()
  if #D.todos >= MAX_TASKS then
    status('Daftar target penuh (5)', 3)
    return
  end
  openInput('task_add', nil, 1498, 542, 308, 36, 'JetBrains Mono', 10.5, '')
end

function EditTask(i)
  i = tonumber(i) or 0
  local t = D.todos[i]
  if not t then return end
  local y = TASK_TOP + (i - 1) * TASK_STEP + 4
  openInput('task_edit', i, 1560, y, 278, 36, 'JetBrains Mono', 11, t.t)
end

----------------------------------------------------------------------
-- timer fokus
----------------------------------------------------------------------
local function persistTimer()
  D.timer = {
    mode = timerMode,
    left = math.max(0, math.floor(timerLeft)),
    run = timerRun and true or false,
    endAt = timerEnd or 0,
  }
  P.save(D)
end

local function drawRing(progress)
  if progress <= 0.002 then
    show('MeterTimerRing', false)
    return
  end
  local color = MODE[timerMode].color
  local shape
  if progress >= 0.998 then
    shape = 'Ellipse 75,75,66 | Fill Color 0,0,0,0 | StrokeWidth 9 | Stroke Color '
      .. color .. ',255'
  else
    local a = -math.pi / 2 + 2 * math.pi * progress
    local ex = 75 + 66 * math.cos(a)
    local ey = 75 + 66 * math.sin(a)
    local large = (progress > 0.5) and 1 or 0
    shape = string.format(
      'Arc 75,9,%.2f,%.2f,66,66,0,0,%d,0 | Fill Color 0,0,0,0 | StrokeWidth 9 | Stroke Color %s,255',
      ex, ey, large, color)
  end
  setShape('MeterTimerRing', shape)
  SKIN:Bang('!UpdateMeter', 'MeterTimerRing')
  show('MeterTimerRing', true)
end

local function drawTimer(force)
  local s = math.max(0, math.ceil(timerLeft))
  local txt = pad(math.floor(s / 60)) .. ':' .. pad(s % 60)
  local total = MODE[timerMode].m * 60
  local progress = 0
  if total > 0 then
    progress = (total - math.max(0, timerLeft)) / total
  end
  if progress < 0 then progress = 0 elseif progress > 1 then progress = 1 end

  if force or txt ~= lastTimerText or timerMode ~= lastTimerMode or timerRun ~= lastTimerRun then
    lastTimerText = txt
    lastTimerMode = timerMode
    lastTimerRun = timerRun
    setText('MeterTimerClock', txt)
    drawRing(progress)
    for _, mode in ipairs(MODE_ORDER) do
      local label = mode:sub(1, 1):upper() .. mode:sub(2)
      local active = (mode == timerMode)
      show('MeterTimerTabBg' .. label, active)
      setOpt('MeterTimerTab' .. label, 'FontColor',
        active and '17,22,26,255' or '154,155,166,255')
    end
    show('MeterTimerIkonPlay', not timerRun)
    show('MeterTimerIkonPause', timerRun)
    redraw()
  end
end

local function finishTimer()
  timerRun = false
  timerLeft = 0
  timerEnd = 0
  lastFocusTick = 0
  local finished = timerMode
  if finished == 'fokus' then
    D.pomo[today] = (tonumber(D.pomo[today]) or 0) + 1
    timerMode = ((D.pomo[today] or 0) % 4 == 0) and 'panjang' or 'rehat'
  else
    timerMode = 'fokus'
  end
  timerLeft = MODE[timerMode].m * 60
  persistTimer()
  drawTimer(true)
  status('Sesi ' .. MODE[finished].label:lower() .. ' selesai. Waktunya ' ..
    MODE[timerMode].label:lower() .. '.', 4)
end

local function tickTimer()
  if not timerRun then return end
  local left = timerEnd - os.time()
  if left <= 0 then
    finishTimer()
    return
  end
  timerLeft = left
  local s = math.ceil(left)
  local txt = pad(math.floor(s / 60)) .. ':' .. pad(s % 60)
  if txt ~= lastTimerText then
    drawTimer(false)
  end
end

function ToggleTimer()
  if timerRun then
    timerLeft = math.max(0, timerEnd - os.time())
    timerRun = false
    timerEnd = 0
    lastFocusTick = 0
    persistTimer()
    drawTimer(true)
    status('Timer dijeda', 2)
  else
    if timerLeft <= 0 then timerLeft = MODE[timerMode].m * 60 end
    timerRun = true
    timerEnd = os.time() + math.ceil(timerLeft)
    lastFocusTick = os.time()
    persistTimer()
    drawTimer(true)
    status(MODE[timerMode].label .. ' dimulai', 2)
  end
end

function ResetTimer()
  timerRun = false
  timerEnd = 0
  timerLeft = MODE[timerMode].m * 60
  lastFocusTick = 0
  persistTimer()
  drawTimer(true)
  status('Timer diatur ulang', 2)
end

function SetTimerMode(mode)
  if not MODE[mode] then return end
  timerMode = mode
  timerRun = false
  timerEnd = 0
  timerLeft = MODE[mode].m * 60
  lastFocusTick = 0
  persistTimer()
  drawTimer(true)
  status('Mode ' .. MODE[mode].label:lower() .. ' siap', 2)
end

function SkipTimer()
  local idx = 1
  for i, m in ipairs(MODE_ORDER) do
    if m == timerMode then idx = i end
  end
  local nextMode = MODE_ORDER[(idx % #MODE_ORDER) + 1]
  timerMode = nextMode
  timerRun = false
  timerEnd = 0
  timerLeft = MODE[nextMode].m * 60
  lastFocusTick = 0
  persistTimer()
  drawTimer(true)
  status('Mode ' .. MODE[nextMode].label:lower() .. ' siap', 2)
end

----------------------------------------------------------------------
-- catatan tempel
----------------------------------------------------------------------
local function pageCount()
  return math.max(1, math.ceil(#D.notes / NOTES_PER_PAGE))
end

local function drawNotes(force)
  local pages = pageCount()
  if notePage > pages then notePage = pages end
  if notePage < 1 then notePage = 1 end

  local sig = { tostring(notePage), tostring(#D.notes) }
  for slot = 1, NOTES_PER_PAGE do
    local n = D.notes[(notePage - 1) * NOTES_PER_PAGE + slot]
    sig[#sig + 1] = n and (tostring(n.c) .. tostring(n.t)) or '-'
  end
  local key = table.concat(sig, '|')
  if not force and key == notesKey then return end
  notesKey = key

  for slot = 1, NOTES_PER_PAGE do
    local idx = (notePage - 1) * NOTES_PER_PAGE + slot
    local n = D.notes[idx]
    if n then
      local color = STICKY[(tonumber(n.c) or 0) + 1] or STICKY[1]
      setShape('MeterCatatanBg' .. slot,
        'Rectangle 0,0,224,200,6 | Fill Color ' .. color .. ' | StrokeWidth 0')
      setText('MeterCatatanTeks' .. slot, n.t)
      setText('MeterCatatanNomor' .. slot, 'note_' .. string.format('%02d', idx))
      show('MeterCatatanBayang' .. slot, true)
      show('MeterCatatanBg' .. slot, true)
      show('MeterCatatanTeks' .. slot, true)
      show('MeterCatatanNomor' .. slot, true)
      show('MeterCatatanHit' .. slot, true)
    else
      show('MeterCatatanBayang' .. slot, false)
      show('MeterCatatanBg' .. slot, false)
      show('MeterCatatanTeks' .. slot, false)
      show('MeterCatatanNomor' .. slot, false)
      show('MeterCatatanHit' .. slot, false)
    end
  end
  setText('MeterCatatanHalaman', notePage .. ' / ' .. pages)
  redraw()
end

function PageNotes(delta)
  local pages = pageCount()
  local nextPage = notePage + (tonumber(delta) or 1)
  if nextPage < 1 then nextPage = 1 end
  if nextPage > pages then nextPage = pages end
  if nextPage == notePage then return end
  notePage = nextPage
  drawNotes(true)
end

function AddNote()
  if #D.notes >= MAX_NOTES then
    status('Catatan penuh (8)', 3)
    return
  end
  local nextIndex = #D.notes + 1
  local targetPage = math.ceil(nextIndex / NOTES_PER_PAGE)
  local slot = ((nextIndex - 1) % NOTES_PER_PAGE) + 1
  if notePage ~= targetPage then
    notePage = targetPage
    drawNotes(true)
  end
  local x = 450 + (slot - 1) * 236
  openInput('note_add', nil, x + 14, 340, 196, 34, 'JetBrains Mono', 11, '')
end

function EditNoteSlot(slot)
  local idx = (notePage - 1) * NOTES_PER_PAGE + (tonumber(slot) or 1)
  local n = D.notes[idx]
  if not n then return end
  local slotInPage = ((idx - 1) % NOTES_PER_PAGE) + 1
  local x = 450 + (slotInPage - 1) * 236
  openInput('note_edit', idx, x + 14, 340, 196, 34, 'JetBrains Mono', 11, n.t)
end

function DeleteNoteSlot(slot)
  local idx = (notePage - 1) * NOTES_PER_PAGE + (tonumber(slot) or 1)
  if not D.notes[idx] then return end
  table.remove(D.notes, idx)
  P.save(D)
  drawNotes(true)
  status('Catatan dihapus', 2)
end

----------------------------------------------------------------------
-- pintasan aplikasi
----------------------------------------------------------------------
local function appIconPath(icon)
  icon = tostring(icon or '')
  if APP_ICONS[icon] then return '#@#Images\\' .. APP_ICONS[icon] end
  if icon:match('^%a:[/\\]') or icon:match('^\\\\') then return icon end
  return '#@#Images\\' .. icon
end

local function drawApps()
  for i = 1, #DEFAULT_APPS do
    local app = D.apps[i] or DEFAULT_APPS[i]
    setText('MeterAppsLabel' .. i, app.label)
    setOpt('MeterAppsIkon' .. i, 'ImageName', appIconPath(app.icon))
    setOpt('MeterAppsHit' .. i, 'ToolTipText',
      'Buka ' .. app.label .. ' - klik kanan untuk ubah')
  end
  redraw()
end

function OpenApp(i)
  local app = D.apps[tonumber(i) or 0]
  if not app then return end
  local target = P.trim(app.target)
  if target == '' then
    status('Pintasan belum diatur', 3)
    return
  end
  SKIN:Bang('!Execute', '"' .. target .. '"')
end

function EditApp(i)
  local idx = tonumber(i) or 0
  local app = D.apps[idx]
  if not app then return end
  openInput('app_edit', idx, 56, 700, 332, 32, 'JetBrains Mono', 9,
    app.label .. ' | ' .. app.target .. ' | ' .. app.icon)
end

----------------------------------------------------------------------
-- kebiasaan
----------------------------------------------------------------------
local function habitWeek()
  local monday = addDays(today, -( (weekdayOf(today) + 6) % 7 ))
  local out = {}
  for c = 1, 7 do out[c] = addDays(monday, c - 1) end
  return out
end

local function habitDone(key, row)
  local day = D.habits and D.habits[key]
  return day and day[row] == true
end

local habitKey = ''

local function drawHabits(force)
  local week = habitWeek()
  local todayDone = 0
  local activeDays = 0
  local totalDone = 0

  for c = 1, 7 do
    local any = false
    for r = 1, 4 do
      if habitDone(week[c], r) then
        any = true
        totalDone = totalDone + 1
        if c == (weekdayOf(today) + 6) % 7 + 1 then
          todayDone = todayDone + 1
        end
      end
    end
    if any and week[c] <= today then activeDays = activeDays + 1 end
  end

  local sig = week[1] .. '|' .. today
  if not force and sig == habitKey then return end
  habitKey = sig

  setText('MeterHabitRingkas', todayDone .. ' dari 4 kebiasaan hari ini')
  setText('MeterHabitAktif', activeDays .. ' hari aktif minggu ini')
  setText('MeterHabitTotal', totalDone .. '/28 kotak')

  local todayCol = (weekdayOf(today) + 6) % 7 + 1
  for c = 1, 7 do
    local color = '100,101,112,255'
    if c == todayCol then color = '94,234,212,255'
    elseif week[c] < today then color = '154,155,166,255' end
    setOpt('MeterHabitHari' .. c, 'FontColor', color)
  end

  for r = 1, 4 do
    for c = 1, 7 do
      local key = week[c]
      local done = habitDone(key, r)
      local future = key > today
      local fill, stroke
      if done then
        fill = '34,197,94,255'
        stroke = (c == todayCol) and '94,234,212,255' or '134,239,172,255'
      elseif future then
        fill = '33,34,40,255'
        stroke = '45,46,53,255'
      else
        fill = '39,40,47,255'
        stroke = (c == todayCol) and '94,234,212,200' or '61,62,71,255'
      end
      setShape('MeterHabitSel' .. r .. '_' .. c,
        'Rectangle 0,0,34,30,7 | Fill Color ' .. fill ..
        ' | StrokeWidth 1 | Stroke Color ' .. stroke)
    end
  end

  if #D.habits > 0 then
    -- tidak ada yang perlu dilakukan; tabel dibersihkan saat minggu berganti
  end
  redraw()
end

function ToggleHabit(row, col)
  row, col = tonumber(row) or 0, tonumber(col) or 0
  if row < 1 or row > 4 or col < 1 or col > 7 then return end
  local week = habitWeek()
  local key = week[col]
  if not key then return end
  if key > today then
    status('Belum bisa menandai hari yang belum datang', 3)
    return
  end
  D.habits[key] = D.habits[key] or {}
  if D.habits[key][row] then
    D.habits[key][row] = nil
  else
    D.habits[key][row] = true
  end
  P.save(D)
  drawHabits(true)
  status(habitDone(key, row) and 'Kebiasaan ditandai' or 'Tanda kebiasaan dihapus', 2)
end

----------------------------------------------------------------------
-- akuarium
----------------------------------------------------------------------
local AQUA = {
  left = 470, right = 800,
  top = 700, bottom = 890,
}
-- Gelembung hanya boleh lahir dan naik di dalam kaca, di atas kerikil.
local BUBBLE = {
  left = 500, right = 840,
  top = 705, bottom = 955,
}
local fish = {}
local bubbles = {}
local pellets = {}
local MAX_PELLETS = 10

local function swimmerImage(f)
  if f.kind == 'turtle' then
    return '#@#Images\\penyu_' .. f.image .. '.png'
  end
  return '#@#Images\\ikan_mas_' .. f.color .. '_' .. f.image .. '.png'
end

local function initAquarium()
  fish = {
    { meter = 'MeterIkan1', kind = 'fish', color = 'orange', x = 500, y = 730, vx = 24, vy = 4, dir = 1, image = 'kanan', cw = 42, ch = 31 },
    { meter = 'MeterIkan2', kind = 'fish', color = 'gold', x = 690, y = 780, vx = -20, vy = -5, dir = -1, image = 'kiri', cw = 42, ch = 31 },
    { meter = 'MeterIkan3', kind = 'fish', color = 'amber', x = 555, y = 850, vx = 19, vy = 6, dir = 1, image = 'kanan', cw = 42, ch = 31 },
    { meter = 'MeterPenyu', kind = 'turtle', x = 750, y = 835, vx = -16, vy = -4, dir = -1, image = 'kiri', cw = 48, ch = 30, maxSpeed = 26, maxX = 790, maxY = 880 },
  }
  bubbles = {}
  for i = 1, 6 do
    local x = BUBBLE.left + (i - 1) * 68
    bubbles[i] = {
      baseX = x,
      x = x,
      y = BUBBLE.bottom - (i - 1) * 38,
      speed = 12 + i * 2,
      phase = i * 1.7,
    }
  end
  pellets = {}
  for i = 1, MAX_PELLETS do show('MeterPelet' .. i, false) end
  for _, f in ipairs(fish) do
    setOpt(f.meter, 'ImageName', swimmerImage(f))
    setOpt(f.meter, 'X', math.floor(f.x))
    setOpt(f.meter, 'Y', math.floor(f.y))
  end
  for i, b in ipairs(bubbles) do
    setOpt('MeterGelembung' .. i, 'X', math.floor(b.x))
    setOpt('MeterGelembung' .. i, 'Y', math.floor(b.y))
  end
end

local function addPellet()
  local slot
  for i = 1, MAX_PELLETS do
    local used = false
    for _, p in ipairs(pellets) do
      if p.slot == i then used = true break end
    end
    if not used then slot = i break end
  end
  if not slot then
    local old = table.remove(pellets, 1)
    slot = old.slot
  end
  local p = {
    slot = slot,
    x = math.random(490, 800),
    y = 690,
    vy = 26 + math.random(0, 12),
  }
  pellets[#pellets + 1] = p
  setOpt('MeterPelet' .. slot, 'X', p.x)
  setOpt('MeterPelet' .. slot, 'Y', p.y)
  show('MeterPelet' .. slot, true)
end

local function tickAquarium(now)
  local dt = 0.06
  local clock = os.clock()

  -- Ikan mencari pelet terdekat; pelet yang termakan langsung hilang.
  for i, f in ipairs(fish) do
    local cx, cy = f.x + f.cw, f.y + f.ch
    for pi = #pellets, 1, -1 do
      local p = pellets[pi]
      local dx = p.x - cx
      local dy = p.y - cy
      local dist = math.sqrt(dx * dx + dy * dy)
      if dist < 32 then
        show('MeterPelet' .. p.slot, false)
        table.remove(pellets, pi)
        status((f.kind == 'turtle' and 'Penyu' or 'Ikan') ..
          ' kenyang. Pelet habis.', 2)
        f.vx = (f.vx < 0) and -18 or 18
        f.vy = 4
        break
      end
    end

    -- Jaga jarak antar ikan agar tidak menumpuk di satu titik.
    for j, other in ipairs(fish) do
      if j ~= i then
        local ox = f.x - other.x
        local oy = f.y - other.y
        local d2 = ox * ox + oy * oy
        local minDist = (f.kind == 'turtle' or other.kind == 'turtle') and 92 or 80
        if d2 > 1 and d2 < minDist * minDist then
          local d = math.sqrt(d2)
          f.vx = f.vx + (ox / d) * 16 * dt
          f.vy = f.vy + (oy / d) * 16 * dt
        end
      end
    end

    local speed = math.sqrt(f.vx * f.vx + f.vy * f.vy)
    local maxSpeed = f.maxSpeed or 34
    if speed > maxSpeed then
      f.vx = f.vx / speed * maxSpeed
      f.vy = f.vy / speed * maxSpeed
    end

    f.x = f.x + f.vx * dt
    f.y = f.y + f.vy * dt

    local maxX = f.maxX or AQUA.right
    local maxY = f.maxY or AQUA.bottom
    if f.x < AQUA.left then
      f.x = AQUA.left
      f.vx = math.abs(f.vx)
      f.vy = math.random(-10, 10)
    elseif f.x > maxX then
      f.x = maxX
      f.vx = -math.abs(f.vx)
      f.vy = math.random(-10, 10)
    end
    if f.y < AQUA.top then
      f.y = AQUA.top
      f.vy = math.abs(f.vy)
    elseif f.y > maxY then
      f.y = maxY
      f.vy = -math.abs(f.vy)
    end

    if math.random() < 0.008 then
      f.vy = math.random(-12, 12)
    end

    local dir = (f.vx >= 0) and 1 or -1
    if dir ~= f.dir then
      f.dir = dir
      f.image = dir > 0 and 'kanan' or 'kiri'
      setOpt(f.meter, 'ImageName', swimmerImage(f))
    end
    setOpt(f.meter, 'X', math.floor(f.x))
    setOpt(f.meter, 'Y', math.floor(f.y))
    SKIN:Bang('!UpdateMeter', f.meter)
  end

  for i, b in ipairs(bubbles) do
    b.y = b.y - b.speed * dt
    if b.y < BUBBLE.top then
      b.y = BUBBLE.bottom
      b.baseX = math.random(BUBBLE.left, BUBBLE.right)
    end
    b.x = b.baseX + math.sin(clock * 1.7 + b.phase) * 4
    setOpt('MeterGelembung' .. i, 'X', math.floor(b.x))
    setOpt('MeterGelembung' .. i, 'Y', math.floor(b.y))
    SKIN:Bang('!UpdateMeter', 'MeterGelembung' .. i)
  end

  for pi = #pellets, 1, -1 do
    local p = pellets[pi]
    p.y = p.y + p.vy * dt
    if p.y > 966 then
      show('MeterPelet' .. p.slot, false)
      table.remove(pellets, pi)
    else
      setOpt('MeterPelet' .. p.slot, 'X', math.floor(p.x))
      setOpt('MeterPelet' .. p.slot, 'Y', math.floor(p.y))
      SKIN:Bang('!UpdateMeter', 'MeterPelet' .. p.slot)
    end
  end

  redraw()
end

function BeriMakan()
  addPellet()
  status('Pelet diberikan. Ikan dan penyu sedang makan...', 2)
  redraw()
end

----------------------------------------------------------------------
-- input
----------------------------------------------------------------------
function openInput(mode, ref, x, y, w, h, face, size, value)
  inputMode, inputRef = mode, ref
  setOpt('MeasureInput', 'X', x)
  setOpt('MeasureInput', 'Y', y)
  setOpt('MeasureInput', 'W', w)
  setOpt('MeasureInput', 'H', h)
  setOpt('MeasureInput', 'FontFace', face)
  setOpt('MeasureInput', 'FontSize', size)
  setOpt('MeasureInput', 'DefaultValue', P.inputSafe(value or ''))
  setShape('MeterInputFrame',
    'Rectangle 0,0,' .. w .. ',' .. h ..
    ',6 | Fill Color 22,23,28,255 | StrokeWidth 1 | Stroke Color 123,231,224,255')
  setOpt('MeterInputFrame', 'X', x)
  setOpt('MeterInputFrame', 'Y', y)
  show('MeterInputFrame', true)
  redraw()
  SKIN:Bang('!CommandMeasure', 'MeasureInput', 'ExecuteBatch 1-2')
end

function CancelInput()
  inputMode, inputRef = nil, nil
  show('MeterInputFrame', false)
  show('MeterReadmeKutipan', true)
  redraw()
end

function EditReadmeQuote()
  -- Sembunyikan teks lama supaya kotak input tidak menutupi sebagian
  -- kutipan dan menyisakan potongan teks di bawahnya.
  show('MeterReadmeKutipan', false)
  redraw()
  openInput('readme_quote', nil, 1486, 868, 270, 44, 'JetBrains Mono', 11,
    D.readmeQuote or '')
end

function CommitInput()
  if not inputMeasure then return end
  local v = P.trim(inputMeasure:GetStringValue())
  local mode, ref = inputMode, inputRef
  inputMode, inputRef = nil, nil
  show('MeterInputFrame', false)
  show('MeterReadmeKutipan', true)
  redraw()
  if not mode then return end

  if mode == 'task_add' then
    if v == '' then return end
    if #D.todos >= MAX_TASKS then
      status('Daftar target penuh (5)', 3)
      return
    end
    D.todos[#D.todos + 1] = { id = P.uid(), t = v, done = false, dd = '' }
    P.save(D)
    drawTasks()
    status('Target ditambahkan', 2)
  elseif mode == 'task_edit' then
    if v == '' then return end
    local t = D.todos[ref or 0]
    if not t then return end
    t.t = v
    P.save(D)
    drawTasks()
    status('Target diubah', 2)
  elseif mode == 'agenda_add' then
    if v == '' then return end
    local tm, text = parseAgenda(v)
    if not text or text == '' then return end
    D.agenda[#D.agenda + 1] = {
      id = P.uid(), d = selectedDate, t = text, tm = tm or '',
    }
    P.save(D)
    drawCalendar()
    status('Agenda ditambahkan', 2)
  elseif mode == 'note_add' then
    if v == '' then return end
    if #D.notes >= MAX_NOTES then
      status('Catatan penuh (8)', 3)
      return
    end
    D.notes[#D.notes + 1] = { id = P.uid(), t = v, c = #D.notes % 4 }
    notePage = math.ceil(#D.notes / NOTES_PER_PAGE)
    P.save(D)
    drawNotes(true)
    status('Catatan ditambahkan', 2)
  elseif mode == 'note_edit' then
    if v == '' then return end
    local n = D.notes[ref or 0]
    if not n then return end
    n.t = v
    P.save(D)
    drawNotes(true)
    status('Catatan diubah', 2)
  elseif mode == 'app_edit' then
    local app = D.apps[ref or 0]
    if not app then return end
    local label, target, icon = v:match('^(.-)%s*|%s*(.-)%s*|%s*(.-)$')
    if not label then label, target = v:match('^(.-)%s*|%s*(.+)$') end
    if not target then target = v end
    label, target, icon = P.trim(label or ''), P.trim(target or ''), P.trim(icon or '')
    target = target:gsub('"', '')
    if target == '' then
      status('Target pintasan tidak boleh kosong', 3)
      return
    end
    if label ~= '' then app.label = label:sub(1, 18) end
    app.target = target
    if icon ~= '' then
      if APP_ICONS[icon] or icon:match('%.%a%a%a%a?$') then
        app.icon = icon
      else
        app.icon = 'generic'
      end
    end
    P.save(D)
    drawApps()
    status('Pintasan diubah', 2)
  elseif mode == 'shalat_kota' then
    if v == '' then return end
    fetchShalat('pilih', v)
  elseif mode == 'readme_quote' then
    if v == '' then return end
    D.readmeQuote = v:sub(1, 72)
    P.save(D)
    drawReadme(true)
    status('Kutipan README diubah', 2)
  end
end

----------------------------------------------------------------------
-- jam, fokus, dan monitor
----------------------------------------------------------------------
local lastMinute = -1
local lastDateText = ''
local blinkSecond = -1
local blinkTick = 0
local colonHidden = false
local lastBatteryPct = -1

local function updateColon()
  local sec = os.time()
  if sec ~= blinkSecond then
    blinkSecond = sec
    blinkTick = 0
  end
  blinkTick = blinkTick + 1
  -- Sekitar setengah detik terlihat, setengah detik tersembunyi.
  local hidden = math.floor(blinkTick / 8) % 2 == 1
  if hidden ~= colonHidden then
    colonHidden = hidden
    show('MeterJamTitik', hidden)
    redraw()
  end
end

local function updateBattery(force)
  if not batteryMeasure then return end
  local status = batteryStatusMeasure and batteryStatusMeasure:GetValue() or 1
  local pct
  if status == 0 then
    -- Desktop tanpa baterai: tampilkan 100% terus.
    pct = 100
  else
    pct = tonumber(batteryMeasure:GetValue())
    if not pct or pct < 0 then pct = 100 end
    pct = math.max(0, math.min(100, math.floor(pct + 0.5)))
  end
  if not force and pct == lastBatteryPct then return end
  lastBatteryPct = pct
  setText('MeterBateraiPersen', pct .. '%')
  local w = math.floor(16 * pct / 100 + 0.5)
  if w <= 0 then
    show('MeterBateraiIsi', false)
  else
    show('MeterBateraiIsi', true)
    setShape('MeterBateraiIsi',
      'Rectangle 0,0,' .. w .. ',6,1 | Fill Color 37,197,80,220 | StrokeWidth 0')
  end
  redraw()
end

local function updateClock(force)
  local n = os.date('*t')
  local minute = n.hour * 60 + n.min
  if force or minute ~= lastMinute then
    lastMinute = minute
    setText('MeterJam', pad(n.hour) .. ':' .. pad(n.min))
    local dateText = HARI[(tonumber(os.date('%w')) or 0) + 1] .. ', ' ..
      n.day .. ' ' .. BULAN[n.month] .. ' ' .. n.year
    if force or dateText ~= lastDateText then
      lastDateText = dateText
      setText('MeterTanggal', '~/ ' .. dateText)
    end
    redraw()
  end
end

drawReadme = function(force)
  local quote = D.readmeQuote or ''
  if force or quote ~= lastReadmeQuote then
    lastReadmeQuote = quote
    setText('MeterReadmeKutipan', '> ' .. quote)
  end
end

local function updateReadme(force)
  local secs = tonumber(D.fsec[today]) or 0
  local text
  if secs < 60 then
    text = secs .. ' dtk'
  elseif secs < 3600 then
    text = math.floor(secs / 60) .. 'm'
  else
    text = math.floor(secs / 3600) .. 'j ' .. math.floor((secs % 3600) / 60) .. 'm'
  end
  if force or text ~= lastReadmeText then
    lastReadmeText = text
    setText('MeterReadmeFokus', 'fokus hari ini | ' .. text)
  end
end

local function updateFocus(now)
  if timerRun and timerMode == 'fokus' then
    if lastFocusTick == 0 then lastFocusTick = now end
    local delta = now - lastFocusTick
    if delta > 0 then
      D.fsec[today] = (tonumber(D.fsec[today]) or 0) + delta
      lastFocusTick = now
      focusDirty = true
    end
  else
    lastFocusTick = 0
  end
  if focusDirty and now - lastFocusSave >= 30 then
    P.save(D)
    focusDirty = false
    lastFocusSave = now
  end
  if now - lastReadmeUpdate >= 30 then
    lastReadmeUpdate = now
    updateReadme(false)
  end
end

function PindahMonitor()
  D.monitor = layar.nextIndex(D.monitor or 0)
  appliedMonitor = D.monitor
  P.save(D)
  layar.applyCurrent(0, 0, appliedMonitor)
  monitorSignature = layar.signature()
  lastMonitorCheck = os.time()
  status('Pindah ke monitor ' .. tostring(D.monitor), 2)
end

----------------------------------------------------------------------
-- siklus hidup
----------------------------------------------------------------------
function Initialize()
  layar = dofile(SKIN:GetVariable('@') .. 'Lua\\layar.lua')
  local settings = SKIN:GetVariable('SETTINGSPATH', '')
  if settings == '' then
    settings = (os.getenv('APPDATA') or '') .. '\\Rainmeter\\'
  end
  P.dataPath = settings .. 'GitBoard.data.lua'
  SHALAT_DIR = settings .. 'GitBoard.shalat\\'
  WEATHER_DIR = settings .. 'GitBoard.cuaca\\'
  ensureDir(SHALAT_DIR)
  ensureDir(WEATHER_DIR)

  D = P.load()
  inputMeasure = SKIN:GetMeasure('MeasureInput')
  batteryMeasure = SKIN:GetMeasure('MeasureBaterai')
  batteryStatusMeasure = SKIN:GetMeasure('MeasureBateraiStatus')
  math.randomseed(os.time() + math.floor((os.clock() % 1) * 100000))

  today = P.today()
  selectedDate = D.selectedDate or today
  if not parseKey(selectedDate) then selectedDate = today end
  D.selectedDate = selectedDate
  local sd = parseKey(selectedDate)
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

  appliedMonitor = D.monitor or 0
  layar.applyCurrent(0, 0, appliedMonitor)
  monitorSignature = layar.signature()
  lastMonitorCheck = os.time()

  loadShalatConfig()
  local month = tostring(today):sub(1, 7)
  loadShalatSchedule(month)
  loadWeatherCache()
  initAquarium()

  updateClock(true)
  updateBattery(true)
  drawTasks()
  drawCalendar()
  drawTimer(true)
  drawNotes(true)
  drawApps()
  drawHabits(true)
  drawPrayer(true)
  drawWeather(true)
  drawReadme(true)
  updateReadme(true)
  hideStatus()
  show('MeterInputFrame', false)

  ensureShalatMonth()
  fetchCuaca('muat')
end

function Update()
  local now = os.time()
  local d = P.today()
  if d ~= today then
    local old = today
    today = d
    lastPrayer = ''
    prayerDay = nil
    if selectedDate == old then
      selectedDate = d
      D.selectedDate = d
      local sd = parseKey(d)
      viewYear, viewMonth = sd.year, sd.month
      P.save(D)
    end
    drawCalendar()
    drawTimer(true)
    drawHabits(true)
    drawPrayer(true)
    updateClock(true)
    updateReadme(true)
  end

  updateClock(false)
  updateColon()
  updateBattery(false)
  tickTimer()
  drawPrayer(false)
  checkCuaca()
  checkShalat()
  ensureCuaca()
  if now - lastShalatEnsure >= 5 then
    lastShalatEnsure = now
    ensureShalatMonth()
  end
  tickAquarium(now)
  updateFocus(now)

  if statusUntil > 0 and now >= statusUntil then
    hideStatus()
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
end
