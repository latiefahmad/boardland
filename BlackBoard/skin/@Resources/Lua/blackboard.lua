-- blackboard.lua - logika papan Black Board
--
-- Papan ini menggambar di kanvas 1920x1080 yang sudah disediakan
-- wallpaper.jpg. Skrip mengurus data pengguna, target, catatan,
-- kalender, timer, jadwal salat, pemutar musik, dan InputText.
--
-- Data pengguna: %APPDATA%\Rainmeter\BlackBoard.data.lua
-- Jangan menyimpan data di folder skin karena akan tertimpa saat
-- skin diperbarui.

local P
local layar

local D
local today
local selectedDate
local viewYear, viewMonth
local calCells = {}
local calRows = 5
local calGap = 40

local timerMode, timerLeft, timerEnd, timerRun
local lastTimerText = ''
local lastClockText = ''
local lastMinute = -1
local lastFocusTick, lastFocusSave, focusDirty = 0, 0, false
local lastPrayer = ''
local lastPrayerIndex = -1

local inputMeasure
local inputMode, inputRef = nil, nil

local notePage = 1
local NOTES_PER_PAGE = 3
local MAX_NOTES = 12
local notesKey = ''

local mediaKey = ''
local statusUntil = 0

-- HUD volume dan tombol speaker.
local volumeHudUntil = 0
local volumeHudShown = false
local lastVolume = -1
local lastColon = nil
local VOLUME_HUD_METERS = {
  'MeterVolumeHudShadow', 'MeterVolumeHudBg', 'MeterVolumeHudIkon',
  'MeterVolumeHudLabel', 'MeterVolumeHudValue', 'MeterVolumeHudBarBg',
  'MeterVolumeHudFill', 'MeterVolumeHudHit',
}

-- Foto galeri pilihan pengguna.
local fotoBusy, fotoBusyUntil = false, 0
local FOTO_METERS = { 'MeterFoto1', 'MeterFoto2', 'MeterFoto3' }
local FOTO_DIR, FOTO_IMAGES = '', ''

-- Jadwal salat Kemenag.
local SHALAT_DIR = ''
local shalatConfig, shalatSchedule = nil, nil
local shalatScheduleMonth = ''
local shalatBusy, shalatBusyUntil, shalatRetryAt = false, 0, 0
local shalatSource = 'lokal'

local appliedMonitor = 0
local monitorSignature = ''
local lastMonitorCheck = 0

local MAX_TASKS = 3
local TASK_Y = { 724, 776, 828 }
local TASK_RH = 52

local MODE = {
  fokus = { m = 25, label = 'Fokus' },
  rehat = { m = 5, label = 'Rehat' },
  panjang = { m = 15, label = 'Panjang' },
}

local MODE_ORDER = { 'fokus', 'rehat', 'panjang' }

local STICKY = {
  '249,218,185,255',
  '246,227,160,255',
  '198,235,200,255',
  '247,196,214,255',
}

local HARI = { 'Minggu', 'Senin', 'Selasa', 'Rabu', 'Kamis', 'Jumat', 'Sabtu' }
local BULAN = { 'Januari', 'Februari', 'Maret', 'April', 'Mei', 'Juni',
                'Juli', 'Agustus', 'September', 'Oktober', 'November', 'Desember' }
local BLN = { 'Jan', 'Feb', 'Mar', 'Apr', 'Mei', 'Jun',
              'Jul', 'Agu', 'Sep', 'Okt', 'Nov', 'Des' }
local HIJRI = { 'Muharram', 'Safar', 'Rabiulawal', 'Rabiulakhir', 'Jumadilawal',
                'Jumadilakhir', 'Rajab', "Sya'ban", 'Ramadan', 'Syawal',
                'Zulkaidah', 'Zulhijah' }

-- Awal 1440-01-01 (11 September 2018) dan panjang tiap bulan Umm al-Qura.
-- Bit 0 = 29 hari, bit 1 = 30 hari. Rentang tabel 1440-01 sampai 1467-12.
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

----------------------------------------------------------------------
-- utilitas
----------------------------------------------------------------------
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

local function setShape(meter, body)
  SKIN:Bang('!SetOption', meter, 'Shape', body)
  SKIN:Bang('!UpdateMeter', meter)
end

local function status(msg, seconds)
  statusUntil = os.time() + (seconds or 3)
  setText('MeterToastText', msg)
  show('MeterToastBg', true)
  show('MeterToastText', true)
  redraw()
end

local function hideStatus()
  statusUntil = 0
  show('MeterToastBg', false)
  show('MeterToastText', false)
  redraw()
end

local function pada(now)
  return now.hour * 60 + now.min
end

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

-- "KOTA JAKARTA" -> "Jakarta", "KAB. BANDUNG" -> "Bandung".
local function shortCity(name)
  local s = tostring(name or ''):gsub('^%s+', ''):gsub('%s+$', '')
  s = s:gsub('^KAB%.%s*', ''):gsub('^KABUPATEN%s+', ''):gsub('^KOTA%s+', '')
  s = s:lower():gsub('(%a)([%a%-]*)', function(a, b)
    return a:upper() .. b
  end)
  return s
end

-- Tanggal acuan disimpan sebagai YYYY-MM-DD agar mudah dibandingkan.
local function keyOf(d)
  return string.format('%04d-%02d-%02d', d.year, d.month, d.day)
end

local function parseKey(k)
  local y, m, d = tostring(k or ''):match('^(%d%d%d%d)%-(%d%d)%-(%d%d)$')
  if not y then return nil end
  return { year = tonumber(y), month = tonumber(m), day = tonumber(d) }
end

local function addDays(k, n)
  local d = parseKey(k)
  if not d then return k end
  local t = os.time({ year = d.year, month = d.month, day = d.day + n, hour = 12 })
  return keyOf(os.date('*t', t))
end

local function longDate(k)
  local d = parseKey(k)
  if not d then return '' end
  local t = os.time({ year = d.year, month = d.month, day = d.day, hour = 12 })
  return HARI[tonumber(os.date('%w', t)) + 1] .. ', ' .. d.day .. ' ' .. BLN[d.month]
end

local function daysBetween(a, b)
  local ta = os.time({ year = a.year, month = a.month, day = a.day, hour = 12 })
  local tb = os.time({ year = b.year, month = b.month, day = b.day, hour = 12 })
  return math.floor((tb - ta) / 86400 + 0.5)
end

----------------------------------------------------------------------
-- data pengguna
----------------------------------------------------------------------
P = {}
P.HARI = HARI
P.BULAN = BULAN
P.BLN = BLN
P.dataPath = ''

function P.safe(v)
  local s = tostring(v or '')
  s = s:gsub('[\r\n]+', ' ')
  s = s:gsub('"', "'")
  s = s:gsub('%[', '('):gsub('%]', ')')
  s = s:gsub('#', '')
  return s
end

function P.trim(s)
  return (tostring(s or ''):gsub('^%s+', ''):gsub('%s+$', ''))
end

function P.today()
  return keyOf(os.date('*t'))
end

function P.parse(k)
  return parseKey(k)
end

function P.addDays(k, n)
  return addDays(k, n)
end

function P.longDate(k)
  return longDate(k)
end

function P.uid()
  return tostring(os.time()) .. '-' .. tostring(math.random(100000, 999999))
end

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
    local pad = string.rep('  ', indent or 0)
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
      out[#out + 1] = pad .. '  ' .. key .. ' = ' .. serialize(val, (indent or 0) + 1) .. ','
    end
    out[#out + 1] = pad .. '}'
    return table.concat(out, '\n')
  end
  return 'nil'
end

function P.save(data)
  data = data or {}
  data.rev = (tonumber(data.rev) or 0) + 1
  local body = '-- Black Board: data pengguna. Jangan diedit saat Rainmeter berjalan.\nreturn '
    .. serialize(data, 0) .. '\n'
  local f = io.open(P.dataPath, 'w')
  if not f then return false end
  f:write(body)
  f:close()
  return true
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
      { id = P.uid(), t = 'SHALAT, SEBELUM DI SHALATKAN', c = 0 },
      { id = P.uid(), t = 'REBUS - REBUSAN SUBUH JANGAN LUPA', c = 1 },
    },
    agenda = {},
    pomo = {},
    selectedDate = t,
    timer = { mode = 'fokus', left = 1500, run = false, endAt = 0 },
    monitor = 0,
    ui = {},
  }
end

local function normalize(d)
  d = d or {}
  d.todos = d.todos or {}
  d.notes = d.notes or {}
  d.agenda = d.agenda or {}
  d.pomo = d.pomo or {}
  d.timer = d.timer or { mode = 'fokus', left = 1500, run = false, endAt = 0 }
  d.monitor = math.floor(tonumber(d.monitor) or 0)
  if d.monitor < 0 then d.monitor = 0 end
  d.selectedDate = d.selectedDate or P.today()
  if not parseKey(d.selectedDate) then d.selectedDate = P.today() end
  d.ui = d.ui or {}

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
-- jadwal salat
----------------------------------------------------------------------
local function dayOfYear(d)
  local t = os.time({ year = d.year, month = d.month, day = d.day, hour = 12 })
  return tonumber(os.date('%j', t))
end

local function solarTimes(d)
  local lat = tonumber(SKIN:GetVariable('ShalatLat', '-6.2088')) or -6.2088
  local lon = tonumber(SKIN:GetVariable('ShalatLon', '106.8456')) or 106.8456
  local tz = tonumber(SKIN:GetVariable('ShalatTz', '7')) or 7
  local n = dayOfYear(d)
  if not n then return nil end

  local b = math.rad(360 * (n - 81) / 364)
  local decl = 23.45 * math.sin(math.rad(360 / 365 * (284 + n)))
  local eot = 9.87 * math.sin(2 * b) - 7.53 * math.cos(b) - 1.5 * math.sin(b)
  local dz = 12 + tz - lon / 15 - eot / 60
  local sinLat = math.sin(math.rad(lat))
  local cosLat = math.cos(math.rad(lat))
  local sinDecl = math.sin(math.rad(decl))
  local cosDecl = math.cos(math.rad(decl))

  local function jam(alt)
    local c = (math.sin(math.rad(alt)) - sinLat * sinDecl) / (cosLat * cosDecl)
    if c > 1 then c = 1 elseif c < -1 then c = -1 end
    local ha = math.deg(math.acos(c)) / 15
    return dz - ha, dz + ha
  end

  local asharAlt = math.deg(math.atan(1 / (1 + math.tan(math.rad(math.abs(lat - decl))))))
  local subuh = jam(-20)
  local ashar = select(2, jam(asharAlt))
  local maghrib = select(2, jam(-0.833))
  local isya = select(2, jam(-18))

  local raw = {
    { name = 'Subuh', h = subuh },
    { name = 'Dzuhur', h = dz },
    { name = 'Ashar', h = ashar },
    { name = 'Maghrib', h = maghrib },
    { name = 'Isya', h = isya },
  }
  local out = {}
  for _, v in ipairs(raw) do
    local h = v.h
    while h < 0 do h = h + 24 end
    while h >= 24 do h = h - 24 end
    local minutes = math.floor(h * 60 + 0.5)
    out[#out + 1] = {
      name = v.name,
      h = math.floor(minutes / 60),
      m = minutes % 60,
    }
  end
  return out
end

-- Jadwal dari API MyQuran (data jadwal Kemenag per kota). Kalau berkas
-- belum ada atau jaringan gagal, papan memakai hitungan matahari lokal.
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
      id = '1301',
      lokasi = 'KOTA JAKARTA',
      daerah = 'DKI JAKARTA',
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
  SKIN:Bang('!CommandMeasure', 'MeasureShalat', 'Run')
  status(mode == 'pilih' and 'Mencari kota dan jadwal Kemenag...' or
    'Memuat jadwal Kemenag...', 6)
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

local prayerDay, prayerCache = nil, nil
local drawPrayer

local function checkShalat()
  if not shalatBusy then return end
  local kv = readKV(SHALAT_DIR .. 'hasil.txt')
  if not kv or (kv.ok ~= '1' and kv.ok ~= '0') then
    -- Berkas bisa tertangkap saat masih ditulis; tunggu sampai lengkap.
    if os.time() > shalatBusyUntil then
      shalatBusy = false
      shalatRetryAt = os.time() + 3600
      status('Kemenag tidak terjangkau, memakai hitungan lokal', 5)
    end
    return
  end
  os.remove(SHALAT_DIR .. 'hasil.txt')
  shalatBusy = false
  if kv.ok == '1' then
    loadShalatConfig()
    shalatScheduleMonth = ''
    local month = tostring(today or ''):sub(1, 7)
    loadShalatSchedule(month)
    prayerDay = nil
    lastPrayer = ''
    drawPrayer(true)
    status('Jadwal Kemenag: ' .. shortCity(shalatConfig.lokasi), 4)
  else
    -- Jangan menembak API lagi setiap setengah detik saat kota gagal.
    shalatRetryAt = os.time() + 300
    status(kv.err and kv.err ~= '' and kv.err or 'Kota tidak ditemukan', 5)
  end
end

local function timesForToday()
  if prayerDay ~= today then
    prayerDay = today
    prayerCache = kemenagTimes(today)
    shalatSource = prayerCache and 'kemenag' or 'lokal'
    if not prayerCache then
      prayerCache = solarTimes(parseKey(today) or os.date('*t'))
    end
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

drawPrayer = function(force)
  local city = shortCity(shalatConfig and shalatConfig.lokasi or 'KOTA JAKARTA')
  local times = timesForToday()
  local source = shalatSource == 'kemenag' and 'Kemenag' or 'Hitung lokal'
  setText('MeterPrayerSource', source .. ' - ' .. city)
  if not times then
    setText('MeterPrayerTitle', 'Jadwal salat tidak tersedia')
    setText('MeterPrayerCountdown', '--:--:--')
    lastPrayerIndex = -1
    return
  end
  local now = os.date('*t')
  local idx, remain = nextPrayer(times, now)
  local sig = tostring(idx) .. '|' .. tostring(remain) .. '|' .. source .. '|' .. city
  if not force and sig == lastPrayer then return end
  lastPrayer = sig

  if force or idx ~= lastPrayerIndex then
    lastPrayerIndex = idx
    for i, t in ipairs(times) do
      setText('MeterPrayerName' .. i, t.name)
      setText('MeterPrayerTime' .. i, pad(t.h) .. ':' .. pad(t.m))
      show('MeterPrayerActive' .. i, i == idx)
      setOpt('MeterPrayerName' .. i, 'FontColor', i == idx and '72,54,96,255' or '160,154,173,255')
      setOpt('MeterPrayerTime' .. i, 'FontColor', i == idx and '42,33,64,255' or '245,241,255,255')
    end
    setText('MeterPrayerTitle', 'Menuju ' .. times[idx].name)
  end
  setText('MeterPrayerCountdown', fmtCountdown(remain))
  redraw()
end

----------------------------------------------------------------------
-- target hari ini
----------------------------------------------------------------------
local function taskShape(i, done, empty)
  local body
  if done then
    body = 'Rectangle 0,0,34,34,9 | Fill Color 182,156,255,255 | StrokeWidth 0'
  elseif empty then
    body = 'Rectangle 0,0,34,34,9 | Fill Color 30,31,36,255 | StrokeWidth 1.2 | Stroke Color 44,45,52,255'
  else
    body = 'Rectangle 0,0,34,34,9 | Fill Color 38,39,45,255 | StrokeWidth 1.5 | Stroke Color 61,62,71,255'
  end
  setShape('MeterTaskCheck' .. i, body)
end

local function drawTasks()
  local total = #D.todos
  local done = 0
  for i = 1, math.min(total, MAX_TASKS) do
    if D.todos[i].done then done = done + 1 end
  end
  if total == 0 then
    setText('MeterTaskCount', 'Belum ada target')
  else
    setText('MeterTaskCount', done .. ' dari ' .. total .. ' selesai')
  end

  if total > 0 and done > 0 then
    local w = math.floor(326 * done / total + 0.5)
    if w < 1 then w = 1 end
    setShape('MeterTaskBarFill', 'Rectangle 0,0,' .. w .. ',8,4 | Fill Color 182,156,255,255 | StrokeWidth 0')
    show('MeterTaskBarFill', true)
  else
    show('MeterTaskBarFill', false)
  end

  for i = 1, MAX_TASKS do
    local t = D.todos[i]
    local has = t ~= nil
    taskShape(i, has and t.done or false, not has)
    if has then
      setText('MeterTaskText' .. i, t.t)
      show('MeterTaskText' .. i, true)
      setOpt('MeterTaskText' .. i, 'FontColor', t.done and '116,110,128,255' or '245,241,255,255')
      show('MeterTaskMark' .. i, t.done)
      show('MeterTaskDel' .. i, true)
      show('MeterTaskDelHit' .. i, true)
      show('MeterTaskTextHit' .. i, true)
    else
      setText('MeterTaskText' .. i, '')
      show('MeterTaskText' .. i, true)
      show('MeterTaskMark' .. i, false)
      show('MeterTaskDel' .. i, false)
      show('MeterTaskDelHit' .. i, false)
      show('MeterTaskTextHit' .. i, false)
    end
  end
  redraw()
end

function ToggleTask(i)
  local t = D.todos[tonumber(i) or 0]
  if not t then return end
  t.done = not t.done
  if t.done then
    t.dd = today
  else
    t.dd = ''
  end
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

local function openInput(mode, ref, x, y, w, h, face, size, value)
  inputMode, inputRef = mode, ref
  setOpt('MeasureInput', 'X', x)
  setOpt('MeasureInput', 'Y', y)
  setOpt('MeasureInput', 'W', w)
  setOpt('MeasureInput', 'H', h)
  setOpt('MeasureInput', 'FontFace', face)
  setOpt('MeasureInput', 'FontSize', size)
  setOpt('MeasureInput', 'DefaultValue', P.safe(value or ''))
  SKIN:Bang('!CommandMeasure', 'MeasureInput', 'ExecuteBatch 1-2')
end

function GantiDaerah()
  local current = shalatConfig and shortCity(shalatConfig.lokasi) or ''
  openInput('shalat_kota', nil, 1300, 860, 470, 30, 'Fredoka', 12.5, current)
end

function AddTask()
  if #D.todos >= MAX_TASKS then
    status('Daftar target penuh (3)', 3)
    return
  end
  openInput('task_add', nil, 142, 876, 331, 42, 'Fredoka', 11.6, '')
end

function EditTask(i)
  i = tonumber(i) or 0
  local t = D.todos[i]
  if not t then return end
  openInput('task_edit', i, 182, TASK_Y[i] - 18, 252, 36, 'Fredoka', 12.5, t.t)
end

----------------------------------------------------------------------
-- catatan
----------------------------------------------------------------------
local function pageCount()
  return math.max(1, math.ceil(#D.notes / NOTES_PER_PAGE))
end

local function drawNotes()
  local pages = pageCount()
  if notePage > pages then notePage = pages end
  if notePage < 1 then notePage = 1 end

  local sig = { tostring(notePage), tostring(#D.notes) }
  for slot = 1, NOTES_PER_PAGE do
    local n = D.notes[(notePage - 1) * NOTES_PER_PAGE + slot]
    sig[#sig + 1] = n and (tostring(n.c) .. tostring(n.t)) or '-'
  end
  local key = table.concat(sig, '|')
  if key == notesKey then return end
  notesKey = key

  for slot = 1, NOTES_PER_PAGE do
    local idx = (notePage - 1) * NOTES_PER_PAGE + slot
    local n = D.notes[idx]
    if n then
      local color = STICKY[(tonumber(n.c) or 0) + 1] or STICKY[1]
      setShape('MeterNoteBg' .. slot,
        'Rectangle 0,0,193,122,14 | Fill Color ' .. color .. ' | StrokeWidth 0')
      setText('MeterNoteText' .. slot, n.t)
      show('MeterNoteBg' .. slot, true)
      show('MeterNoteText' .. slot, true)
      show('MeterNoteHit' .. slot, true)
    else
      show('MeterNoteBg' .. slot, false)
      show('MeterNoteText' .. slot, false)
      show('MeterNoteHit' .. slot, false)
    end
  end

  if #D.notes > NOTES_PER_PAGE then
    local h = math.max(24, math.floor(122 * NOTES_PER_PAGE / #D.notes + 0.5))
    local travel = 122 - h
    local y = 836 + math.floor(travel * (notePage - 1) / math.max(1, pages - 1) + 0.5)
    setShape('MeterNoteThumb', 'Rectangle 0,0,8,' .. h .. ',4 | Fill Color 182,156,255,255 | StrokeWidth 0')
    setOpt('MeterNoteThumb', 'Y', y)
    show('MeterNoteThumb', true)
  else
    show('MeterNoteThumb', false)
  end
  redraw()
end

function PageNotes(delta)
  local pages = pageCount()
  local nextPage = notePage + (tonumber(delta) or 1)
  if nextPage < 1 then nextPage = 1 end
  if nextPage > pages then nextPage = pages end
  if nextPage == notePage then return end
  notePage = nextPage
  drawNotes()
end

function AddNote()
  if #D.notes >= MAX_NOTES then
    status('Catatan penuh (12)', 3)
    return
  end
  -- Slot berikutnya selalu mengisi urutan 1, 2, 3, lalu pindah halaman.
  local nextIndex = #D.notes + 1
  local targetPage = math.ceil(nextIndex / NOTES_PER_PAGE)
  local slot = ((nextIndex - 1) % NOTES_PER_PAGE) + 1
  if notePage ~= targetPage then
    notePage = targetPage
    drawNotes()
  end
  local x = 586 + (slot - 1) * 208
  openInput('note_add', nil, x, 842, 173, 34, 'Fredoka', 11.5, '')
end

function EditNoteSlot(slot)
  local idx = (notePage - 1) * NOTES_PER_PAGE + (tonumber(slot) or 1)
  local n = D.notes[idx]
  if not n then return end
  local slotInPage = ((idx - 1) % NOTES_PER_PAGE) + 1
  local x = 586 + (slotInPage - 1) * 208
  openInput('note_edit', idx, x, 842, 173, 34, 'Fredoka', 11.5, n.t)
end

function DeleteNoteSlot(slot)
  local idx = (notePage - 1) * NOTES_PER_PAGE + (tonumber(slot) or 1)
  if not D.notes[idx] then return end
  table.remove(D.notes, idx)
  P.save(D)
  drawNotes()
  status('Catatan dihapus', 2)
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

local function rowsFor()
  for i = 36, 42 do
    local c = calCells[i]
    if c and not c.out then return 6 end
  end
  return 5
end

local function cellPos(i)
  local r = math.floor((i - 1) / 7)
  local c = (i - 1) % 7
  return 1347 + c * 67.2, 518 + r * calGap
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

local function agendaSummary(k)
  local base = longDate(k)
  local list = agendasOn(k)
  if #list == 0 then
    return base .. ' - belum ada agenda'
  elseif #list == 1 then
    local a = list[1]
    return base .. ' - ' .. (a.tm ~= '' and (a.tm .. ' ') or '') .. a.t
  end
  return base .. ' - ' .. #list .. ' agenda'
end

local function drawCalendar()
  setText('MeterCalMonth', BULAN[viewMonth] .. ' ' .. viewYear)
  local anchor = selectedDate
  local sd = parseKey(anchor)
  if not sd or sd.year ~= viewYear or sd.month ~= viewMonth then
    anchor = string.format('%04d-%02d-01', viewYear, viewMonth)
  end
  setText('MeterCalHijri', hijriText(anchor))

  calCells = monthCells(viewYear, viewMonth)
  calRows = rowsFor()
  calGap = (calRows == 6) and 31 or 40
  local ev = eventDates()
  local selectedCell, todayCell

  for i = 1, 42 do
    local c = calCells[i]
    local visible = i <= calRows * 7
    if visible then
      local cx, cy = cellPos(i)
      setText('MeterCalDay' .. i, tostring(c.n))
      setOpt('MeterCalDay' .. i, 'X', string.format('%.2f', cx))
      setOpt('MeterCalDay' .. i, 'Y', string.format('%.2f', cy))
      local color = '245,241,255,255'
      if c.out then color = '110,104,124,255' end
      if c.k == today then color = '245,241,255,255' end
      if c.k == selectedDate then color = '42,33,64,255' end
      setOpt('MeterCalDay' .. i, 'FontColor', color)
      show('MeterCalDay' .. i, true)
      setOpt('MeterCalHit' .. i, 'X', string.format('%.2f', cx - 31))
      setOpt('MeterCalHit' .. i, 'Y', string.format('%.2f', cy - 16))
      show('MeterCalHit' .. i, true)
      if ev[c.k] then
        setOpt('MeterCalDot' .. i, 'X', string.format('%.2f', cx - 3))
        setOpt('MeterCalDot' .. i, 'Y', string.format('%.2f', cy + 12))
        show('MeterCalDot' .. i, true)
      else
        show('MeterCalDot' .. i, false)
      end
      if c.k == selectedDate then selectedCell = i end
      if c.k == today then todayCell = i end
    else
      show('MeterCalDay' .. i, false)
      show('MeterCalHit' .. i, false)
      show('MeterCalDot' .. i, false)
    end
  end

  if selectedCell then
    local cx, cy = cellPos(selectedCell)
    setOpt('MeterCalSelected', 'X', string.format('%.2f', cx - 31))
    setOpt('MeterCalSelected', 'Y', string.format('%.2f', cy - 16))
    show('MeterCalSelected', true)
  else
    show('MeterCalSelected', false)
  end

  if todayCell and today ~= selectedDate then
    local cx, cy = cellPos(todayCell)
    setOpt('MeterCalToday', 'X', string.format('%.2f', cx - 31))
    setOpt('MeterCalToday', 'Y', string.format('%.2f', cy - 16))
    show('MeterCalToday', true)
  else
    show('MeterCalToday', false)
  end

  setText('MeterAgendaSummary', agendaSummary(selectedDate))
  local hasAgenda = #agendasOn(selectedDate) > 0
  show('MeterAgendaDel', hasAgenda)
  show('MeterAgendaDelHit', hasAgenda)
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
  openInput('agenda_add', nil, 1307, 741, 474, 32, 'Fredoka', 11.5, '')
end

function DeleteAgenda()
  local keep, removed = {}, 0
  for _, a in ipairs(D.agenda) do
    if a.d == selectedDate then
      removed = removed + 1
    else
      keep[#keep + 1] = a
    end
  end
  if removed == 0 then return end
  D.agenda = keep
  P.save(D)
  drawCalendar()
  status('Agenda tanggal ini dihapus', 2)
end

----------------------------------------------------------------------
-- timer
----------------------------------------------------------------------
local function sessionCount()
  return tonumber(D.pomo[today]) or 0
end

local function drawTimer()
  local s = math.max(0, math.ceil(timerLeft))
  local txt = pad(math.floor(s / 60)) .. ':' .. pad(s % 60)
  if txt ~= lastTimerText then
    lastTimerText = txt
    setText('MeterTimerClock', txt)
  end

  for _, mode in ipairs(MODE_ORDER) do
    local name = mode:sub(1, 1):upper() .. mode:sub(2)
    local active = (mode == timerMode)
    show('MeterTabActive' .. name, active)
    setOpt('MeterTab' .. name, 'FontColor', active and '42,33,64,255' or '160,154,173,255')
  end

  show('MeterTimerPlay', not timerRun)
  show('MeterTimerPause', timerRun)

  local n = sessionCount()
  local active = 0
  if n > 0 then
    active = n % 4
    if active == 0 then active = 4 end
  end
  for i = 1, 4 do
    local color = (i <= active) and '182,156,255,255' or '64,58,88,255'
    setShape('MeterTimerDot' .. i,
      'Ellipse 4,4,4 | Fill Color ' .. color .. ' | StrokeWidth 0')
  end
  setText('MeterTimerSessions', n .. ' hari ini')
  redraw()
end

local function persistTimer()
  D.timer = {
    mode = timerMode,
    left = math.max(0, math.floor(timerLeft)),
    run = timerRun and true or false,
    endAt = timerEnd or 0,
  }
  P.save(D)
end

local function finishTimer()
  timerRun = false
  timerLeft = 0
  timerEnd = 0
  lastFocusTick = 0
  local finished = timerMode
  if finished == 'fokus' then
    D.pomo[today] = (D.pomo[today] or 0) + 1
    timerMode = (D.pomo[today] % 4 == 0) and 'panjang' or 'rehat'
  else
    timerMode = 'fokus'
  end
  timerLeft = MODE[timerMode].m * 60
  persistTimer()
  drawTimer()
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
  local s = math.ceil(timerLeft)
  local txt = pad(math.floor(s / 60)) .. ':' .. pad(s % 60)
  if txt ~= lastTimerText then
    lastTimerText = txt
    setText('MeterTimerClock', txt)
    redraw()
  end
end

function ToggleTimer()
  if timerRun then
    timerLeft = math.max(0, timerEnd - os.time())
    timerRun = false
    timerEnd = 0
    lastFocusTick = 0
    persistTimer()
    drawTimer()
    status('Timer dijeda', 2)
  else
    if timerLeft <= 0 then timerLeft = MODE[timerMode].m * 60 end
    timerRun = true
    timerEnd = os.time() + math.ceil(timerLeft)
    lastFocusTick = os.time()
    persistTimer()
    drawTimer()
    status(MODE[timerMode].label .. ' dimulai', 2)
  end
end

function ResetTimer()
  timerRun = false
  timerEnd = 0
  timerLeft = MODE[timerMode].m * 60
  lastFocusTick = 0
  persistTimer()
  drawTimer()
  status('Timer diatur ulang', 2)
end

function SkipTimer()
  local idx = 1
  for i, m in ipairs(MODE_ORDER) do
    if m == timerMode then idx = i; break end
  end
  timerMode = MODE_ORDER[(idx % #MODE_ORDER) + 1]
  timerRun = false
  timerEnd = 0
  timerLeft = MODE[timerMode].m * 60
  lastFocusTick = 0
  persistTimer()
  drawTimer()
  status('Mode ' .. MODE[timerMode].label:lower(), 2)
end

function SetMode(mode)
  if not MODE[mode] then return end
  timerMode = mode
  timerRun = false
  timerEnd = 0
  timerLeft = MODE[mode].m * 60
  lastFocusTick = 0
  persistTimer()
  drawTimer()
  status('Mode ' .. MODE[mode].label:lower(), 2)
end

----------------------------------------------------------------------
-- volume dan HUD speaker
----------------------------------------------------------------------
local function volumeValue()
  local m = SKIN:GetMeasure('MeasureVolume')
  if not m then return nil end
  local ok, value = pcall(function() return m:GetValue() end)
  if not ok then return nil end
  return tonumber(value)
end

local function updateVolumeHud(force)
  local value = volumeValue()
  if value then
    value = math.floor(value + 0.5)
    if value < 0 then value = 0 elseif value > 100 then value = 100 end
    if force or value ~= lastVolume then
      lastVolume = value
      setText('MeterVolumeHudValue', value .. '%')
    end
  end
  if volumeHudShown and os.time() > volumeHudUntil then
    volumeHudShown = false
    for _, meter in ipairs(VOLUME_HUD_METERS) do show(meter, false) end
    redraw()
  end
end

local function showVolumeHud(on)
  volumeHudShown = on and true or false
  for _, meter in ipairs(VOLUME_HUD_METERS) do show(meter, volumeHudShown) end
  if volumeHudShown then
    volumeHudUntil = os.time() + 3
    updateVolumeHud(true)
  end
  redraw()
end

function ToggleVolumeHud()
  showVolumeHud(not volumeHudShown)
end

function HideVolumeHud()
  showVolumeHud(false)
end

function ChangeVolume(delta)
  delta = tonumber(delta) or 5
  if not volumeHudShown then showVolumeHud(true) end
  volumeHudUntil = os.time() + 3
  SKIN:Bang('!CommandMeasure', 'MeasureVolume', 'ChangeVolume ' .. tostring(delta))
  if lastVolume and lastVolume >= 0 then
    local value = math.max(0, math.min(100, lastVolume + delta))
    lastVolume = value
    setText('MeterVolumeHudValue', value .. '%')
  end
end

function ToggleMute()
  if not volumeHudShown then showVolumeHud(true) end
  volumeHudUntil = os.time() + 3
  SKIN:Bang('!CommandMeasure', 'MeasureVolume', 'ToggleMute')
end

----------------------------------------------------------------------
-- foto galeri pilihan pengguna
----------------------------------------------------------------------
local function fotoImage(slot)
  local name = FOTO_IMAGES .. 'galeri' .. tostring(slot) .. '.png'
  if fileExists(name) then
    return '#@#Images\\Foto\\galeri' .. tostring(slot) .. '.png'
  end
  return '#@#Images\\foto' .. tostring(slot) .. '.png'
end

function RefreshFotos()
  for index, meter in ipairs(FOTO_METERS) do
    SKIN:Bang('!SetOption', meter, 'ImageName', fotoImage(index))
    SKIN:Bang('!UpdateMeter', meter)
  end
  redraw()
end

function PickPhoto(slot)
  slot = tonumber(slot) or 1
  if fotoBusy then
    status('Jendela pilih foto masih terbuka', 3)
    return
  end
  ensureDir(FOTO_DIR)
  os.remove(FOTO_DIR .. 'hasil.txt')
  writeKV(FOTO_DIR .. 'perintah.txt', {
    { 'mode', 'pilih' },
    { 'slot', slot },
  })
  fotoBusy = true
  fotoBusyUntil = os.time() + 300
  SKIN:Bang('!CommandMeasure', 'MeasureFoto', 'Run')
  status('Pilih foto untuk galeri ' .. tostring(slot) .. '...', 8)
end

function ResetPhoto(slot)
  slot = tonumber(slot) or 1
  os.remove(FOTO_IMAGES .. 'galeri' .. tostring(slot) .. '.png')
  os.remove(FOTO_DIR .. 'foto' .. tostring(slot) .. '.txt')
  RefreshFotos()
  status('Foto galeri ' .. tostring(slot) .. ' dikembalikan ke ilustrasi awal', 3)
end

local function checkFoto()
  if not fotoBusy then return end
  local kv = readKV(FOTO_DIR .. 'hasil.txt')
  if not kv or (kv.ok ~= '1' and kv.ok ~= '0') then
    if os.time() > fotoBusyUntil then
      fotoBusy = false
      status('Pilihan foto ditutup', 3)
    end
    return
  end
  os.remove(FOTO_DIR .. 'hasil.txt')
  fotoBusy = false
  if kv.ok == '1' then
    RefreshFotos()
    status('Foto galeri ' .. tostring(kv.slot or '') .. ' dipasang', 3)
  else
    status(kv.err and kv.err ~= '' and kv.err or 'Tidak ada foto yang dipilih', 4)
  end
end

----------------------------------------------------------------------
-- pemutar musik
----------------------------------------------------------------------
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

local function drawMedia(force)
  local state = mediaNum('MeasureMediaState')
  local statusValue = mediaNum('MeasureMediaStatus')
  local title = mediaStr('MeasureMedia')
  local artist = mediaStr('MeasureMediaArtist')
  local cover = mediaStr('MeasureMediaCover')

  local key = table.concat({ tostring(statusValue), tostring(state), title, artist, cover }, '\1')
  if not force and key == mediaKey then return end
  mediaKey = key

  local hasMedia = statusValue == 1
  local playing = hasMedia and state == 1
  local paused = hasMedia and state == 2

  if not hasMedia then
    setText('MeterMediaTitle', 'Belum ada musik')
    setText('MeterMediaArtist', 'Buka Spotify untuk mulai')
    show('MeterMediaCover', false)
    show('MeterMediaCoverNote', true)
    show('MeterMediaPlayIcon', true)
    show('MeterMediaPauseIcon', false)
    setOpt('MeterMediaPlayHit', 'ToolTipText', 'Buka Spotify')
  else
    local label = playing and 'Sedang diputar' or (paused and 'Dijeda' or 'Berhenti')
    setText('MeterMediaTitle', title ~= '' and title or 'Tanpa judul')
    setText('MeterMediaArtist', artist ~= '' and artist or label)
    show('MeterMediaCover', cover ~= '')
    show('MeterMediaCoverNote', cover == '')
    show('MeterMediaPlayIcon', not playing)
    show('MeterMediaPauseIcon', playing)
    setOpt('MeterMediaPlayHit', 'ToolTipText', 'Putar / jeda')
  end
  redraw()
end

local function mediaCommand(cmd)
  if mediaNum('MeasureMediaStatus') == 0 then return false end
  SKIN:Bang('!CommandMeasure', 'MeasureMedia', cmd)
  return true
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
  status(exe and 'Membuka Spotify' or 'Membuka Spotify Web', 2)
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

----------------------------------------------------------------------
-- jam
----------------------------------------------------------------------
local function updateClock(force)
  local n = os.date('*t')
  local minute = n.hour * 60 + n.min
  if force or minute ~= lastMinute then
    lastMinute = minute
    local txt = pad(n.hour) .. ':' .. pad(n.min)
    if txt ~= lastClockText then
      lastClockText = txt
      setText('MeterClockHour', pad(n.hour))
      setText('MeterClockMinute', pad(n.min))
      redraw()
    end
  end
  -- Titik dua berkedip tiap detik. Meter terpisah supaya teks tidak bergeser.
  local colon = (tonumber(n.sec) or 0) % 2 == 0
  if force or colon ~= lastColon then
    lastColon = colon
    show('MeterClockColon', colon)
    redraw()
  end
end

----------------------------------------------------------------------
-- input
----------------------------------------------------------------------
function CancelInput()
  inputMode, inputRef = nil, nil
end

function CommitInput()
  if not inputMeasure then return end
  local v = P.trim(inputMeasure:GetStringValue())
  local mode, ref = inputMode, inputRef
  inputMode, inputRef = nil, nil
  if not mode then return end

  if mode == 'task_add' then
    if v == '' then return end
    if #D.todos >= MAX_TASKS then
      status('Daftar target penuh (3)', 3)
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
      status('Catatan penuh (12)', 3)
      return
    end
    D.notes[#D.notes + 1] = {
      id = P.uid(), t = v, c = (#D.notes) % 4,
    }
    notePage = pageCount()
    P.save(D)
    drawNotes()
    status('Catatan ditambahkan', 2)
  elseif mode == 'note_edit' then
    if v == '' then return end
    local n = D.notes[ref or 0]
    if not n then return end
    n.t = v
    P.save(D)
    drawNotes()
    status('Catatan disimpan', 2)
  elseif mode == 'shalat_kota' then
    if v == '' then return end
    fetchShalat('pilih', v)
  end
  redraw()
end

----------------------------------------------------------------------
-- monitor
----------------------------------------------------------------------
function PindahMonitor()
  local sekarang, daftar = layar.resolve(D.monitor)
  if #daftar < 2 then
    layar.applyCurrent(0, 0, sekarang.index)
    monitorSignature = layar.signature()
    status('Hanya satu monitor terdeteksi', 3)
    return
  end
  local tujuan = layar.nextIndex(sekarang.index)
  D.monitor = tujuan
  P.save(D)
  appliedMonitor = tujuan
  local m = layar.applyCurrent(0, 0, tujuan)
  monitorSignature = layar.signature()
  lastMonitorCheck = os.time()
  status('Pindah ke monitor ' .. tostring(tujuan) .. ' (zoom ' ..
    tostring(math.floor(m.zoom * 100 + 0.5)) .. '%)', 4)
end

----------------------------------------------------------------------
-- siklus hidup
----------------------------------------------------------------------
function Initialize()
  layar = dofile(SKIN:GetVariable('@') .. 'Lua\\layar.lua')
  local settings = SKIN:GetVariable('SETTINGSPATH', '')
  if settings == '' then
    -- Saat skin dimuat sangat awal, variabel bawaan bisa belum terisi.
    -- Jangan pernah menyimpan data pengguna di folder skin.
    settings = (os.getenv('APPDATA') or '') .. '\\Rainmeter\\'
  end
  P.dataPath = settings .. 'BlackBoard.data.lua'
  FOTO_DIR = settings .. 'BlackBoard.foto\\'
  SHALAT_DIR = settings .. 'BlackBoard.shalat\\'
  FOTO_IMAGES = SKIN:GetVariable('@') .. 'Images\\Foto\\'
  ensureDir(FOTO_DIR)
  ensureDir(SHALAT_DIR)
  ensureDir(FOTO_IMAGES)
  D = P.load()
  inputMeasure = SKIN:GetMeasure('MeasureInput')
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

  updateClock(true)
  drawTasks()
  drawCalendar()
  drawTimer()
  drawPrayer(true)
  drawMedia(true)
  drawNotes()
  RefreshFotos()
  showVolumeHud(false)
  hideStatus()
  ensureShalatMonth()
end

function Update()
  local now = os.time()
  local d = P.today()
  if d ~= today then
    local old = today
    today = d
    lastPrayer = ''
    if selectedDate == old then
      selectedDate = d
      D.selectedDate = d
      local sd = parseKey(d)
      viewYear, viewMonth = sd.year, sd.month
      P.save(D)
    end
    drawCalendar()
    drawTimer()
    drawPrayer(true)
    updateClock(true)
  end

  updateClock(false)
  tickTimer()
  drawPrayer(false)
  drawMedia(false)
  drawNotes()
  updateVolumeHud(false)
  checkFoto()
  checkShalat()
  ensureShalatMonth()

  if timerRun and timerMode == 'fokus' then
    if lastFocusTick == 0 then lastFocusTick = now end
    local delta = now - lastFocusTick
    if delta > 0 then
      D.fsec = D.fsec or {}
      D.fsec[today] = (D.fsec[today] or 0) + delta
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
