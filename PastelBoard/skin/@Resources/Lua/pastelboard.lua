-- pastelboard.lua - logika papan Pastel Board
--
-- Kanvas 1920x1050 digambar oleh wallpaper.png. Skrip ini mengurus data
-- pengguna, jam, task, prioritas, kalender, agenda, timer fokus,
-- pengeluaran harian, jadwal mingguan, catatan, dan dock aplikasi.
--
-- Data pengguna: %APPDATA%\Rainmeter\PastelBoard.data.lua
-- Jangan menyimpan data di folder skin karena akan tertimpa saat
-- skin diperbarui. Berkas ini hanya memakai ASCII.

local P = {}
local layar

local D
local today
local selectedDate
local viewYear, viewMonth
local calCells = {}

local timerMode, timerLeft, timerEnd, timerRun
local lastTimerText = ''
local lastTimerMode = ''
local lastTimerRun = nil
local lastMinute = -1

local inputMeasure
local inputMode, inputRef = nil, nil
local pickKind, pickIndex, pickFolder = nil, nil, false

local visibleTodos = {}
local notePage = 1
local expensePage = 1
local weekOffset = 0
local categoryHidden = {}

local statusUntil = 0
local appliedMonitor, monitorSignature, lastMonitorCheck = 0, '', 0

local MAX_TASKS = 5
local MAX_NOTES = 8
local NOTES_PER_PAGE = 2
local EXPENSES_PER_PAGE = 3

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
local HARI_KAL = {'Sen', 'Sel', 'Rab', 'Kam', 'Jum', 'Sab', 'Min'}

local MODE = {
  fokus = { m = 25, label = 'Fokus' },
  rehat = { m = 5, label = 'Rehat' },
  panjang = { m = 15, label = 'Panjang' },
}
local MODE_ORDER = { 'fokus', 'rehat', 'panjang' }

local CAT_NAMES = { 'kerja', 'pribadi', 'belajar', 'lain' }
local CAT_LABEL = { 'Kerja', 'Pribadi', 'Belajar', 'Lain' }
local CAT_COLORS = {
  '92,69,130,255', '187,123,48,255', '187,91,62,255', '45,124,111,255',
}
local NOTE_COLORS = {
  '198,101,122,255', '216,164,53,255', '111,160,119,255', '112,86,157,255',
}

local DEFAULT_LINKS = {
  { label = 'Arsip', target = 'shell:Personal', icon = 'icon_arsip.png' },
  { label = 'Unduhan', target = 'shell:Downloads', icon = 'icon_unduhan.png' },
  { label = 'Invoice', target = 'shell:Personal', icon = 'icon_invoice.png' },
  { label = 'Penawaran', target = 'shell:Personal', icon = 'icon_penawaran.png' },
}

local DEFAULT_APPS = {
  { label = 'Arsip', target = 'shell:Personal', icon = 'icon_arsip.png' },
  { label = 'Unduhan', target = 'shell:Downloads', icon = 'icon_unduhan.png' },
  { label = 'Invoice', target = 'shell:Personal', icon = 'icon_invoice.png' },
  { label = 'PO', target = 'shell:Personal', icon = 'icon_po.png' },
  { label = 'Admin', target = 'shell:Personal', icon = 'icon_admin.png' },
  { label = 'Penawaran', target = 'shell:Personal', icon = 'icon_penawaran.png' },
  { label = 'Spesifikasi', target = 'shell:Personal', icon = 'icon_spesifikasi.png' },
  { label = 'This PC', target = 'shell:MyComputerFolder', icon = 'icon_thispc.png' },
  { label = 'Sampah', target = 'shell:RecycleBinFolder', icon = 'icon_recycle.png' },
}

local DEFAULT_PRIO = {
  'Selesaikan draft penawaran vendor',
  'Cek invoice yang masuk bulan ini',
  'Rapikan arsip PO minggu lalu',
}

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
  return { year = y, month = m, day = d }
end

function P.today()
  return keyOf(os.date('*t'))
end

local function addDays(k, n)
  local d = parseKey(k)
  if not d then return k end
  local t = os.time({ year = d.year, month = d.month, day = d.day,
    hour = 12, min = 0, sec = 0 }) + (tonumber(n) or 0) * 86400
  return keyOf(os.date('*t', t))
end

local function weekdayOf(k)
  local d = parseKey(k)
  if not d then return 1 end
  local t = os.time({ year = d.year, month = d.month, day = d.day,
    hour = 12, min = 0, sec = 0 })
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

local function startOfWeek(k)
  local d = parseKey(k)
  if not d then return k end
  local wd = weekdayOf(k)
  local offset = (wd + 5) % 7
  return addDays(k, -offset)
end

local function weekDates(offset)
  local base = addDays(startOfWeek(today), (tonumber(offset) or 0) * 7)
  local out = {}
  for i = 0, 6 do out[#out + 1] = addDays(base, i) end
  return out
end

local function dateRange(a, b)
  local da, db = parseKey(a), parseKey(b)
  if not da or not db then return '-' end
  if da.month == db.month then
    return da.day .. '-' .. db.day .. ' ' .. BULAN_PENDEK[da.month]
  end
  return da.day .. ' ' .. BULAN_PENDEK[da.month] .. ' - ' ..
    db.day .. ' ' .. BULAN_PENDEK[db.month]
end

function P.trim(s)
  return (tostring(s or ''):gsub('^%s+', ''):gsub('%s+$', ''))
end

function P.safe(v)
  local s = tostring(v or '')
  s = s:gsub('[\r\n]+', ' ')
  s = s:gsub('"', "'")
  s = s:gsub('#', '')
  s = s:gsub('%[', '[*'):gsub('%]', '*]')
  return s
end

function P.inputSafe(v)
  local s = tostring(v or '')
  s = s:gsub('[\r\n]+', ' ')
  s = s:gsub('"', "'")
  return s
end

local function uid()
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

local function hideToast()
  show('MeterToastBg', false)
  show('MeterToastTeks', false)
  statusUntil = 0
end

local function status(msg, secs)
  msg = P.trim(msg or '')
  if msg == '' then return end
  setText('MeterToastTeks', msg)
  show('MeterToastBg', true)
  show('MeterToastTeks', true)
  statusUntil = os.time() + (tonumber(secs) or 3)
  redraw()
end

local function formatRupiah(n)
  n = math.floor(tonumber(n) or 0)
  local out = tostring(n):reverse():gsub('(%d%d%d)', '%1.'):reverse()
  out = out:gsub('^%.', ''):gsub('%.$', '')
  return 'Rp. ' .. out
end

local function parsePrice(v)
  local digits = tostring(v or ''):gsub('[^%d]', '')
  return tonumber(digits) or 0
end

local function displayDate(k)
  local d = parseKey(k)
  if not d then return '-' end
  return string.format('%02d-%02d-%04d', d.day, d.month, d.year)
end

-- Menerima dd-mm-yyyy, dd/mm/yyyy, dd.mm.yyyy, atau ddmmyyyy.
-- Tanggal kosong berarti hari ini.
local function parseExpenseDate(v)
  local s = P.trim(v or '')
  if s == '' then return P.today() end

  local y, m, d
  if s:match('^%d%d%d%d%-%d%d%-%d%d$') then
    y, m, d = s:match('^(%d%d%d%d)%-(%d%d)%-(%d%d)$')
  else
    s = s:gsub('[/.]', '-')
    d, m, y = s:match('^(%d%d?)%-?(%d%d?)%-?(%d%d%d%d)$')
  end
  y, m, d = tonumber(y), tonumber(m), tonumber(d)
  if not y or not m or not d then return nil end
  if y < 1900 or y > 2100 or m < 1 or m > 12 or d < 1 or d > 31 then
    return nil
  end

  local t = os.time({ year = y, month = m, day = d, hour = 12 })
  local dt = os.date('*t', t)
  if dt.year ~= y or dt.month ~= m or dt.day ~= d then return nil end
  return keyOf({ year = y, month = m, day = d })
end

local function expenseStamp(e)
  return tonumber(tostring((e or {}).id or ''):match('^(%d+)')) or 0
end

local function sortExpenses(list)
  list = list or {}
  table.sort(list, function(a, b)
    if a.date ~= b.date then return a.date > b.date end
    return expenseStamp(a) > expenseStamp(b)
  end)
end

local function iconPath(icon, fallback)
  icon = P.trim(icon or '')
  if icon == '' then icon = fallback or '' end
  if icon == '' then return '' end
  if icon:match('^%a:') or icon:match('^\\\\') then return icon end
  return '#@#Images\\' .. icon
end

local function runTarget(target)
  target = P.trim(target or ''):gsub('"', '')
  if target == '' then return false end
  SKIN:Bang('!Execute', '"' .. target .. '"')
  return true
end

-- ------------------------------------------------------------------
-- penyimpanan data
-- ------------------------------------------------------------------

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
      out[#out + 1] = padText .. '  ' .. key .. ' = ' ..
        serialize(val, (indent or 0) + 1) .. ','
    end
    out[#out + 1] = padText .. '}'
    return table.concat(out, '\n')
  end
  return 'nil'
end

function P.save(data)
  data = data or {}
  data.rev = (tonumber(data.rev) or 0) + 1
  local body = '-- Pastel Board: data pengguna. Jangan diedit saat Rainmeter berjalan.\nreturn '
    .. serialize(data, 0) .. '\n'
  local f = io.open(P.dataPath, 'w')
  if not f then return false end
  f:write(body)
  f:close()
  return true
end

local function normalize(d)
  d = d or {}
  d.todos = type(d.todos) == 'table' and d.todos or {}
  d.notes = type(d.notes) == 'table' and d.notes or {}
  d.agenda = type(d.agenda) == 'table' and d.agenda or {}
  d.priorities = type(d.priorities) == 'table' and d.priorities or {}
  d.expenses = type(d.expenses) == 'table' and d.expenses or {}
  local oldPurchases = type(d.purchases) == 'table' and d.purchases or {}
  d.links = type(d.links) == 'table' and d.links or {}
  d.apps = type(d.apps) == 'table' and d.apps or {}
  d.pomo = type(d.pomo) == 'table' and d.pomo or {}
  d.timer = type(d.timer) == 'table' and d.timer or {}
  d.ui = type(d.ui) == 'table' and d.ui or {}

  d.monitor = math.floor(tonumber(d.monitor) or 0)
  if d.monitor < 0 then d.monitor = 0 end

  d.userName = P.trim(d.userName or 'Latief')
  if d.userName == '' then d.userName = 'Latief' end
  if #d.userName > 22 then d.userName = d.userName:sub(1, 22) end

  d.selectedDate = tostring(d.selectedDate or P.today())
  if not parseKey(d.selectedDate) then d.selectedDate = P.today() end
  d.prioritiesDate = tostring(d.prioritiesDate or P.today())
  if not parseKey(d.prioritiesDate) then d.prioritiesDate = P.today() end

  d.ui.filter = tostring(d.ui.filter or 'semua')
  if d.ui.filter ~= 'semua' and d.ui.filter ~= 'aktif' and
     d.ui.filter ~= 'selesai' then
    d.ui.filter = 'semua'
  end
  d.ui.weekOffset = math.floor(tonumber(d.ui.weekOffset) or 0)
  if d.ui.weekOffset < -260 then d.ui.weekOffset = -260 end
  if d.ui.weekOffset > 260 then d.ui.weekOffset = 260 end
  d.ui.notePage = math.floor(tonumber(d.ui.notePage) or 1)
  d.ui.expensePage = math.floor(tonumber(d.ui.expensePage) or 1)
  if d.ui.expensePage < 1 then d.ui.expensePage = 1 end
  d.ui.hideCats = type(d.ui.hideCats) == 'table' and d.ui.hideCats or {}
  for i = 1, 4 do d.ui.hideCats[i] = d.ui.hideCats[i] and true or nil end

  for i, b in ipairs(DEFAULT_LINKS) do
    local l = d.links[i]
    if type(l) ~= 'table' then l = {} end
    l.label = P.trim(l.label or b.label)
    l.target = P.trim(l.target or b.target):gsub('"', '')
    l.icon = P.trim(l.icon or b.icon)
    if l.label == '' then l.label = b.label end
    if #l.label > 24 then l.label = l.label:sub(1, 24) end
    if l.target == '' then l.target = b.target end
    if l.icon == '' then l.icon = b.icon end
    d.links[i] = l
  end
  while #d.links > #DEFAULT_LINKS do table.remove(d.links) end

  for i, b in ipairs(DEFAULT_APPS) do
    local app = d.apps[i]
    if type(app) ~= 'table' then app = {} end
    app.label = P.trim(app.label or b.label)
    app.target = P.trim(app.target or b.target):gsub('"', '')
    app.icon = P.trim(app.icon or b.icon)
    if app.label == '' then app.label = b.label end
    if #app.label > 20 then app.label = app.label:sub(1, 20) end
    if app.target == '' then app.target = b.target end
    if app.icon == '' then app.icon = b.icon end
    d.apps[i] = app
  end
  while #d.apps > #DEFAULT_APPS do table.remove(d.apps) end

  while #d.priorities > 3 do table.remove(d.priorities) end
  for i = 1, 3 do
    local p = d.priorities[i]
    if type(p) ~= 'table' then p = {} end
    p.id = p.id or uid()
    p.t = tostring(p.t or DEFAULT_PRIO[i])
    if P.trim(p.t) == '' then p.t = DEFAULT_PRIO[i] end
    p.done = p.done and true or false
    d.priorities[i] = p
  end

  while #d.todos > MAX_TASKS do table.remove(d.todos) end
  for _, t in ipairs(d.todos) do
    t.id = t.id or uid()
    t.t = tostring(t.t or '')
    t.done = t.done and true or false
    t.dd = tostring(t.dd or '')
  end

  if #d.notes > MAX_NOTES then
    for i = #d.notes, MAX_NOTES + 1, -1 do table.remove(d.notes, i) end
  end
  for _, n in ipairs(d.notes) do
    n.id = n.id or uid()
    n.t = tostring(n.t or '')
    n.c = math.floor(tonumber(n.c) or 0)
    if n.c < 0 or n.c > 3 then n.c = 0 end
  end

  if #d.expenses == 0 and #oldPurchases > 0 then
    for _, p in ipairs(oldPurchases) do
      d.expenses[#d.expenses + 1] = {
        id = p.id or uid(),
        date = P.today(),
        text = tostring(p.item or ''),
        amount = math.max(0, tonumber(p.price) or 0),
      }
    end
  end
  d.purchases = nil
  for _, e in ipairs(d.expenses) do
    e.id = e.id or uid()
    e.date = tostring(e.date or '')
    if not parseKey(e.date) then e.date = P.today() end
    e.text = tostring(e.text or '')
    if #e.text > 80 then e.text = e.text:sub(1, 80) end
    e.amount = math.max(0, tonumber(e.amount) or 0)
  end
  sortExpenses(d.expenses)

  if #d.agenda > 400 then
    for i = #d.agenda, 401, -1 do table.remove(d.agenda, i) end
  end
  for _, a in ipairs(d.agenda) do
    a.id = a.id or uid()
    a.d = tostring(a.d or d.selectedDate)
    if not parseKey(a.d) then a.d = P.today() end
    a.t = tostring(a.t or '')
    a.tm = tostring(a.tm or '')
    a.c = math.floor(tonumber(a.c) or 0)
    if a.c < 0 or a.c > 3 then a.c = 0 end
  end

  if not MODE[d.timer.mode] then d.timer.mode = 'fokus' end
  d.timer.left = math.max(0, tonumber(d.timer.left) or MODE[d.timer.mode].m * 60)
  d.timer.run = d.timer.run and true or false
  d.timer.endAt = tonumber(d.timer.endAt) or 0
  d.timer.intent = tostring(d.timer.intent or 'Menulis penawaran')
  if #d.timer.intent > 48 then d.timer.intent = d.timer.intent:sub(1, 48) end
  d.ui.notePage = math.max(1, d.ui.notePage)
  return d
end

local function seed()
  local t = P.today()
  local t1 = addDays(t, 1)
  local t2 = addDays(t, 2)
  local t3 = addDays(t, 3)
  return {
    rev = 1,
    todos = {
      { id = uid(), t = 'Rapikan meja dan buka jendela', done = true, dd = t },
      { id = uid(), t = 'Tulis tiga hal yang harus selesai', done = false, dd = '' },
      { id = uid(), t = 'Balas email vendor kertas', done = false, dd = '' },
      { id = uid(), t = 'Matikan notifikasi selama fokus', done = false, dd = '' },
      { id = uid(), t = 'Siapkan berkas untuk besok', done = false, dd = '' },
    },
    priorities = {
      { id = uid(), t = DEFAULT_PRIO[1], done = false },
      { id = uid(), t = DEFAULT_PRIO[2], done = false },
      { id = uid(), t = DEFAULT_PRIO[3], done = false },
    },
    notes = {
      { id = uid(), t = 'Shalat dulu, baru mulai. Fokus 25 menit, lalu rehat.', c = 0 },
      { id = uid(), t = 'Bandingkan dua vendor sebelum memilih harga.', c = 2 },
    },
    agenda = {
      { id = uid(), d = t, tm = '09:00', t = 'Meeting vendor kertas', c = 0 },
      { id = uid(), d = t, tm = '14:30', t = 'Review PO bulanan', c = 2 },
      { id = uid(), d = t1, tm = '10:00', t = 'Kirim invoice ke admin', c = 1 },
      { id = uid(), d = t2, tm = '13:00', t = 'Cek stok gudang', c = 3 },
      { id = uid(), d = t3, tm = '09:30', t = 'Rapat tim mingguan', c = 0 },
    },
    expenses = {
      { id = uid(), date = t, text = 'Kertas A4 80gsm', amount = 62000 },
      { id = uid(), date = t, text = 'Tinta printer', amount = 185000 },
      { id = uid(), date = t, text = 'Map arsip', amount = 45000 },
    },
    pomo = {},
    timer = { mode = 'fokus', left = 1500, run = false, endAt = 0,
      intent = 'Menulis penawaran' },
    userName = 'Latief',
    selectedDate = t,
    prioritiesDate = t,
    monitor = 0,
    ui = { filter = 'semua', weekOffset = 0, notePage = 1,
      expensePage = 1, hideCats = {} },
    links = DEFAULT_LINKS,
    apps = DEFAULT_APPS,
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
    local hadPurchases = type(data.purchases) == 'table' and
      #data.purchases > 0
    local normalized = normalize(data)
    if hadPurchases then P.save(normalized) end
    return normalized
  end
  local d = normalize(seed())
  P.save(d)
  return d
end

-- ------------------------------------------------------------------
-- kalender, agenda, dan jadwal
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
      k = keyOf(dt),
      n = dt.day,
      out = (dt.month ~= month),
      wd = tonumber(os.date('%w', t)) or 0,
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

local function agendaValue(a)
  local tm = a.tm ~= '' and (a.tm .. ' ') or ''
  return tm .. a.t .. ' | ' .. CAT_NAMES[(a.c or 0) + 1]
end

local function parseAgenda(v)
  v = P.trim(v)
  if v == '' then return nil end
  local cat = 0
  local body, tail = v:match('^(.-)%s*|%s*(.+)$')
  if body then
    local c = P.trim(tail):lower()
    for i, name in ipairs(CAT_NAMES) do
      if c == name then cat = i - 1 end
    end
    v = P.trim(body)
  end
  if v == '' then return nil end
  local h, m, rest = v:match('^(%d%d?)[:%.](%d%d)%s+(.+)$')
  if h then
    local hh, mm = tonumber(h), tonumber(m)
    if hh < 24 and mm < 60 then
      return string.format('%02d:%02d', hh, mm), P.trim(rest), cat
    end
  end
  return '', v, cat
end

local function calCx(i)
  local col = (i - 1) % 7
  return 1446 + ((466 - 48) / 7) * (col + 0.5)
end

local function calCy(i)
  local row = math.floor((i - 1) / 7)
  return 126 + 45 * (row + 0.5)
end

local function drawRingkas()
  local active = 0
  for _, t in ipairs(D.todos) do
    if not t.done then active = active + 1 end
  end
  setText('MeterClockRingkas', active .. ' task - ' ..
    #agendasOn(today) .. ' agenda')
end

local function drawCalendar()
  setText('MeterKalBulan', BULAN[viewMonth] .. ' ' .. viewYear)
  calCells = monthCells(viewYear, viewMonth)
  local ev = eventDates()
  local selectedCell, todayCell

  for i = 1, 42 do
    local c = calCells[i]
    setText('MeterKalHari' .. i, tostring(c.n))
    local color = '61,44,43,255'
    if c.out then color = '183,196,208,255' end
    if c.k == today and c.k ~= selectedDate then color = '198,101,122,255' end
    if c.k == selectedDate then color = '36,82,128,255' end
    setOpt('MeterKalHari' .. i, 'FontColor', color)
    show('MeterKalHari' .. i, true)
    show('MeterKalHit' .. i, true)
    show('MeterKalTitik' .. i, ev[c.k] == true)
    if c.k == selectedDate then selectedCell = i end
    if c.k == today then todayCell = i end
  end

  if selectedCell then
    local x, y = calCx(selectedCell), calCy(selectedCell)
    setOpt('MeterKalPilih', 'X', math.floor(x - 19 + 0.5))
    setOpt('MeterKalPilih', 'Y', math.floor(y - 15 + 0.5))
    show('MeterKalPilih', true)
  else
    show('MeterKalPilih', false)
  end

  if todayCell and today ~= selectedDate then
    local x, y = calCx(todayCell), calCy(todayCell)
    setOpt('MeterKalHariIni', 'X', math.floor(x - 19 + 0.5))
    setOpt('MeterKalHariIni', 'Y', math.floor(y - 15 + 0.5))
    show('MeterKalHariIni', true)
  else
    show('MeterKalHariIni', false)
  end

  local list = agendasOn(selectedDate)
  setText('MeterKalTerpilih', longDate(selectedDate))
  if #list == 0 then
    setText('MeterKalJumlah', 'Tidak ada agenda')
  else
    setText('MeterKalJumlah', #list .. ' agenda')
  end
  drawRingkas()
end

local function drawAgenda()
  local list = agendasOn(selectedDate)
  setText('MeterAgendaTanggal', shortDate(selectedDate))

  for slot = 1, 2 do
    local a = list[slot]
    if a then
      local color = CAT_COLORS[(a.c or 0) + 1]
      setShape('MeterAgendaJamBg' .. slot,
        'Rectangle 0,0,50,24,7 | Fill Color 255,253,248,240 | ' ..
        'StrokeWidth 1 | Stroke Color ' .. color)
      setText('MeterAgendaJam' .. slot, a.tm ~= '' and a.tm or 'Hari')
      setOpt('MeterAgendaJam' .. slot, 'FontColor', color)
      setText('MeterAgendaTeks' .. slot, a.t)
      show('MeterAgendaJamBg' .. slot, true)
      show('MeterAgendaJam' .. slot, true)
      show('MeterAgendaTeks' .. slot, true)
      show('MeterAgendaHapus' .. slot, true)
      show('MeterAgendaSlotHit' .. slot, false)
    else
      show('MeterAgendaJamBg' .. slot, false)
      show('MeterAgendaJam' .. slot, false)
      show('MeterAgendaTeks' .. slot, false)
      show('MeterAgendaHapus' .. slot, false)
      show('MeterAgendaSlotHit' .. slot, true)
    end
  end

  show('MeterAgendaKosong', #list == 0)
  if #list > 2 then
    setText('MeterAgendaLagi', (#list - 2) .. ' agenda lainnya di ' ..
      shortDate(selectedDate))
    show('MeterAgendaLagi', true)
  else
    show('MeterAgendaLagi', false)
  end
  drawRingkas()
end

local function drawWeekly()
  local dates = weekDates(weekOffset)
  local label = dateRange(dates[1], dates[7])
  if weekOffset == 0 then
    label = label .. ' - minggu ini'
  elseif weekOffset > 0 then
    label = label .. ' - +' .. weekOffset .. ' minggu'
  else
    label = label .. ' - ' .. weekOffset .. ' minggu'
  end
  setText('MeterWeeklyRentang', label)

  for i = 1, 4 do
    setOpt('MeterWeeklyChip' .. i, 'FontColor',
      categoryHidden[i] and '198,198,198,255' or CAT_COLORS[i])
  end

  local todayIndex = nil
  for d = 1, 7 do
    local k = dates[d]
    local dt = parseKey(k)
    setText('MeterWeeklyHari' .. d,
      HARI_KAL[d] .. ' ' .. (dt and dt.day or ''))
    setOpt('MeterWeeklyHari' .. d, 'FontColor',
      k == today and '198,101,122,255' or '104,84,78,255')
    if k == today then todayIndex = d end

    local list = {}
    for _, a in ipairs(agendasOn(k)) do
      if not categoryHidden[(a.c or 0) + 1] then
        list[#list + 1] = a
      end
    end

    for s = 1, 3 do
      local a = list[s]
      if a then
        local prefix = a.tm ~= '' and (a.tm .. ' ') or ''
        setText('MeterWeeklyEv' .. d .. '_' .. s, prefix .. a.t)
        setOpt('MeterWeeklyEv' .. d .. '_' .. s, 'FontColor',
          CAT_COLORS[(a.c or 0) + 1])
        show('MeterWeeklyEv' .. d .. '_' .. s, true)
      else
        show('MeterWeeklyEv' .. d .. '_' .. s, false)
      end
    end

    if #list > 3 then
      setText('MeterWeeklyLagi' .. d, '+' .. (#list - 3) .. ' lagi')
      show('MeterWeeklyLagi' .. d, true)
    else
      show('MeterWeeklyLagi' .. d, false)
    end
  end

  if todayIndex and weekOffset == 0 then
    local x = 472 + 20 + 127.0 * (todayIndex - 1) + 2
    setOpt('MeterWeeklyHariIni', 'X', math.floor(x + 0.5))
    setOpt('MeterWeeklyHariIni', 'Y', 784)
    show('MeterWeeklyHariIni', true)
  else
    show('MeterWeeklyHariIni', false)
  end
end

-- ------------------------------------------------------------------
-- daftar isi papan
-- ------------------------------------------------------------------

local function drawPriorities()
  for i = 1, 3 do
    local p = D.priorities[i]
    if p then
      setText('MeterTop3Nomor' .. i, p.done and 'v' or tostring(i))
      setOpt('MeterTop3Nomor' .. i, 'FontColor',
        p.done and '111,160,119,255' or '74,122,84,255')
      setText('MeterTop3Teks' .. i, p.t)
      setOpt('MeterTop3Teks' .. i, 'FontColor',
        p.done and '158,144,136,255' or '61,44,43,255')
    end
  end
end

local function drawTodos()
  local total, done = #D.todos, 0
  for _, t in ipairs(D.todos) do
    if t.done then done = done + 1 end
  end
  setText('MeterTodayRingkas', done .. ' dari ' .. total ..
    ' selesai - ' .. (total - done) .. ' aktif')

  local filter = D.ui.filter or 'semua'
  local filterIndex = 1
  if filter == 'aktif' then filterIndex = 2 end
  if filter == 'selesai' then filterIndex = 3 end
  setOpt('MeterTodayChipAktif', 'X', 954 + 24 + (filterIndex - 1) * 136)
  setOpt('MeterTodayChipAktif', 'Y', 52 + 56)
  show('MeterTodayChipAktif', true)

  for i = 1, 3 do
    local active = (i == filterIndex)
    setOpt('MeterTodayChip' .. i, 'FontColor',
      active and '201,138,75,255' or '145,124,118,255')
  end

  visibleTodos = {}
  for index, t in ipairs(D.todos) do
    if filter == 'semua' or
       (filter == 'aktif' and not t.done) or
       (filter == 'selesai' and t.done) then
      visibleTodos[#visibleTodos + 1] = { index = index, task = t }
    end
  end

  for slot = 1, MAX_TASKS do
    local entry = visibleTodos[slot]
    if entry then
      local t = entry.task
      setText('MeterTaskTeks' .. slot, t.t)
      setOpt('MeterTaskTeks' .. slot, 'FontColor',
        t.done and '166,150,140,255' or '61,44,43,255')
      setText('MeterTaskCek' .. slot, t.done and 'v' or '')
      show('MeterTaskCek' .. slot, t.done)
      show('MeterTaskTeks' .. slot, true)
      show('MeterTaskHapus' .. slot, true)
      show('MeterTaskHapusHit' .. slot, true)
      show('MeterTaskCekHit' .. slot, true)
    else
      show('MeterTaskCek' .. slot, false)
      show('MeterTaskTeks' .. slot, false)
      show('MeterTaskHapus' .. slot, false)
      show('MeterTaskHapusHit' .. slot, false)
      show('MeterTaskCekHit' .. slot, false)
    end
  end

  if #visibleTodos == 0 then
    if total == 0 then
      setText('MeterTodayKosong',
        'Belum ada task.\nTambahkan lewat kolom di bawah.')
    else
      setText('MeterTodayKosong', 'Tidak ada task di filter ini.')
    end
    show('MeterTodayKosong', true)
  else
    show('MeterTodayKosong', false)
  end
  drawRingkas()
end

local function drawLinks()
  for i = 1, #DEFAULT_LINKS do
    local l = D.links[i]
    if l then
      setText('MeterQuickLabel' .. i, l.label)
      setOpt('MeterQuickIkon' .. i, 'ImageName',
        iconPath(l.icon, DEFAULT_LINKS[i].icon))
      local tip = 'Buka ' .. l.label ..
        '. Klik kanan untuk memilih aplikasi, folder, atau target manual.'
      setOpt('MeterQuickLabel' .. i, 'ToolTipText', tip)
      setOpt('MeterQuickHit' .. i, 'ToolTipText', tip)
    end
  end
end

local function drawApps()
  for i = 1, #DEFAULT_APPS do
    local app = D.apps[i]
    if app then
      setOpt('MeterDockIkon' .. i, 'ImageName',
        iconPath(app.icon, DEFAULT_APPS[i].icon))
      setText('MeterDockLabel' .. i, app.label)
      local tip = 'Buka ' .. app.label ..
        '. Klik kanan untuk memilih aplikasi, folder, atau target manual.'
      setOpt('MeterDockLabel' .. i, 'ToolTipText', tip)
      setOpt('MeterDockHit' .. i, 'ToolTipText', tip)
    end
  end
end

local function expensePageCount()
  return math.max(1, math.ceil(#D.expenses / EXPENSES_PER_PAGE))
end

local function expensePageOf(id)
  for i, e in ipairs(D.expenses) do
    if e.id == id then
      return math.ceil(i / EXPENSES_PER_PAGE)
    end
  end
  return 1
end

local function drawExpenses()
  expensePage = math.max(1, math.min(expensePage, expensePageCount()))
  D.ui.expensePage = expensePage

  local totalToday = 0
  for _, e in ipairs(D.expenses) do
    if e.date == today then
      totalToday = totalToday + (tonumber(e.amount) or 0)
    end
  end
  setText('MeterExpenseTotal', formatRupiah(totalToday))
  setText('MeterExpensePage', expensePage .. '/' .. expensePageCount())

  local multi = expensePageCount() > 1
  show('MeterExpensePage', multi)
  show('MeterExpensePrev', multi)
  show('MeterExpensePrevHit', multi)
  show('MeterExpenseNext', multi)
  show('MeterExpenseNextHit', multi)

  for slot = 1, EXPENSES_PER_PAGE do
    local idx = (expensePage - 1) * EXPENSES_PER_PAGE + slot
    local e = D.expenses[idx]
    if e then
      setText('MeterExpenseTanggal' .. slot, displayDate(e.date))
      setText('MeterExpenseTeks' .. slot, e.text)
      setText('MeterExpenseJumlah' .. slot, formatRupiah(e.amount))
      show('MeterExpenseTanggal' .. slot, true)
      show('MeterExpenseTeks' .. slot, true)
      show('MeterExpenseJumlah' .. slot, true)
      show('MeterExpenseHapus' .. slot, true)
    else
      show('MeterExpenseTanggal' .. slot, false)
      show('MeterExpenseTeks' .. slot, false)
      show('MeterExpenseJumlah' .. slot, false)
      show('MeterExpenseHapus' .. slot, false)
    end
  end
  show('MeterExpenseKosong', #D.expenses == 0)
end

local function notePageCount()
  return math.max(1, math.ceil(#D.notes / NOTES_PER_PAGE))
end

local function drawNotes()
  notePage = math.max(1, math.min(notePage, notePageCount()))
  D.ui.notePage = notePage
  setText('MeterNotesJumlah', #D.notes .. ' catatan')
  setText('MeterNotesHalaman', notePage .. '/' .. notePageCount())

  for slot = 1, NOTES_PER_PAGE do
    local index = (notePage - 1) * NOTES_PER_PAGE + slot
    local n = D.notes[index]
    if n then
      setText('MeterNotesTeks' .. slot, n.t)
      setShape('MeterNotesDot' .. slot,
        'Ellipse 4,4,4 | Fill Color ' ..
        NOTE_COLORS[(n.c or 0) + 1] .. ' | StrokeWidth 0')
      show('MeterNotesDot' .. slot, true)
      show('MeterNotesTeks' .. slot, true)
    else
      show('MeterNotesDot' .. slot, false)
      show('MeterNotesTeks' .. slot, false)
    end
  end
  show('MeterNotesKosong', #D.notes == 0)
end

local function greeting(hour)
  if hour >= 5 and hour < 11 then return 'Selamat pagi' end
  if hour >= 11 and hour < 15 then return 'Selamat siang' end
  if hour >= 15 and hour < 18 then return 'Selamat sore' end
  return 'Selamat malam'
end

local function drawClock(force)
  local n = os.date('*t')
  local minute = n.hour * 60 + n.min
  if not force and minute == lastMinute then return end
  lastMinute = minute
  setText('MeterClockJam', pad(n.hour) .. ':' .. pad(n.min))
  setText('MeterClockSalam',
    greeting(n.hour) .. ', ' .. (D.userName or 'Latief'))
  setText('MeterClockTanggal',
    HARI[(tonumber(os.date('%w')) or 0) + 1] .. ', ' .. n.day .. ' ' ..
    BULAN[n.month] .. ' ' .. n.year)
  drawRingkas()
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

  if force or txt ~= lastTimerText or timerMode ~= lastTimerMode or
     timerRun ~= lastTimerRun then
    lastTimerText = txt
    lastTimerMode = timerMode
    lastTimerRun = timerRun
    setText('MeterTimerJam', txt)
    setText('MeterTimerStatus', 'SESI ' .. MODE[timerMode].label:upper())
    setText('MeterFocusSub', MODE[timerMode].m .. ' menit')
    setText('MeterTimerNiat', 'Niat: ' .. (D.timer.intent or ''))
    setText('MeterTimerSesi', 'Fokus hari ini - ' ..
      (tonumber(D.pomo[today]) or 0) .. ' sesi')

    local running = timerRun
    local label = 'Mulai'
    if running then
      label = 'Jeda'
    elseif timerLeft < total then
      label = 'Lanjut'
    end
    setText('MeterTimerMulaiTeks', label)

    local w = math.floor(214 * progress + 0.5)
    if w > 0 then
      setShape('MeterTimerBar',
        'Rectangle 0,0,' .. w .. ',8,4 | Fill Color 198,101,122,240 | StrokeWidth 0')
      setOpt('MeterTimerBar', 'X', 498)
      setOpt('MeterTimerBar', 'Y', 534)
      show('MeterTimerBar', true)
    else
      show('MeterTimerBar', false)
    end

    local activeY = { 421, 461, 501 }
    local activeColor = {
      '255,240,238,230', '198,101,122,255', '255,255,255,230',
    }
    local idx = 1
    for i, mode in ipairs(MODE_ORDER) do
      if mode == timerMode then idx = i end
    end
    setShape('MeterTimerAktif',
      'Rectangle 0,0,4,18,2 | Fill Color ' .. activeColor[idx] ..
      ' | StrokeWidth 0')
    setOpt('MeterTimerAktif', 'X', 740)
    setOpt('MeterTimerAktif', 'Y', activeY[idx])
    show('MeterTimerAktif', true)

    setOpt('MeterTimerAktifTeks', 'FontColor',
      timerMode == 'fokus' and '255,240,238,255' or '255,240,238,150')
    setOpt('MeterTimerRehatTeks', 'FontColor',
      timerMode == 'rehat' and '61,44,43,255' or '104,84,78,130')
    setOpt('MeterTimerPanjangTeks', 'FontColor',
      timerMode == 'panjang' and '74,52,112,255' or '74,52,112,130')
    redraw()
  end
end

local function persistTimer()
  D.timer = {
    mode = timerMode,
    left = math.max(0, math.floor(timerLeft + 0.5)),
    run = timerRun,
    endAt = timerEnd,
    intent = D.timer.intent or '',
  }
  P.save(D)
end

local function finishTimer()
  local finished = timerMode
  timerRun = false
  timerLeft = 0
  timerEnd = 0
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
    MODE[timerMode].label:lower() .. '.', 5)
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
    if timerLeft <= 0 then timerLeft = MODE[timerMode].m * 60 end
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
  timerLeft = MODE[timerMode].m * 60
  persistTimer()
  drawTimer(true)
  status('Timer diatur ulang.', 2)
end

function SetTimerMode(mode)
  if not MODE[mode] then return end
  timerMode = mode
  timerRun = false
  timerEnd = 0
  timerLeft = MODE[mode].m * 60
  persistTimer()
  drawTimer(true)
  status('Mode ' .. MODE[mode].label:lower() .. ' siap.', 2)
end

function EditIntent()
  openInput('timer_intent', nil, 734, 548, 174, 32, 8.5,
    D.timer.intent or '')
end

-- ------------------------------------------------------------------
-- aksi kartu
-- ------------------------------------------------------------------

function OpenLink(i)
  local l = D.links[tonumber(i) or 0]
  if not l then return end
  if not runTarget(l.target) then
    status('Target pintasan masih kosong.', 3)
  end
end

function EditLink(i)
  i = tonumber(i) or 0
  local l = D.links[i]
  if not l then return end
  openInput('link_edit', i, 56, 110 + (i - 1) * 48, 372, 40, 10,
    l.label .. ' | ' .. l.target)
end

function EditName()
  openInput('name_edit', nil, 552, 108, 302, 36, 13,
    D.userName or 'Latief')
end

function TogglePriority(i)
  local p = D.priorities[tonumber(i) or 0]
  if not p then return end
  p.done = not p.done
  P.save(D)
  drawPriorities()
  status(p.done and 'Prioritas selesai.' or 'Prioritas dibuka lagi.', 2)
end

function EditPriority(i)
  i = tonumber(i) or 0
  local p = D.priorities[i]
  if not p then return end
  openInput('prio_edit', i, 88, 438 + (i - 1) * 82, 340, 36, 10, p.t)
end

function SetTodoFilter(filter)
  if filter ~= 'semua' and filter ~= 'aktif' and filter ~= 'selesai' then
    return
  end
  D.ui.filter = filter
  P.save(D)
  drawTodos()
end

function ToggleVisibleTask(slot)
  local entry = visibleTodos[tonumber(slot) or 0]
  if not entry then return end
  local t = entry.task
  t.done = not t.done
  t.dd = t.done and today or ''
  P.save(D)
  drawTodos()
  status(t.done and 'Task selesai.' or 'Task dibuka lagi.', 2)
end

function EditVisibleTask(slot)
  slot = tonumber(slot) or 0
  local entry = visibleTodos[slot]
  if not entry then return end
  openInput('task_edit', entry.index, 1016,
    187 + (slot - 1) * 80, 360, 50, 10, entry.task.t)
end

function DeleteVisibleTask(slot)
  slot = tonumber(slot) or 0
  local entry = visibleTodos[slot]
  if not entry then return end
  table.remove(D.todos, entry.index)
  P.save(D)
  drawTodos()
  status('Task dihapus.', 2)
end

function AddTask()
  if #D.todos >= MAX_TASKS then
    status('Daftar task penuh (5).', 3)
    return
  end
  openInput('task_add', nil, 978, 656, 340, 38, 10, '')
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
  P.save(D)
  drawCalendar()
  drawAgenda()
  drawWeekly()
end

function GoToday()
  today = P.today()
  selectedDate = today
  D.selectedDate = today
  D.ui.weekOffset = 0
  weekOffset = 0
  local d = parseKey(today)
  viewYear, viewMonth = d.year, d.month
  P.save(D)
  drawClock(true)
  drawCalendar()
  drawAgenda()
  drawWeekly()
  status('Kembali ke hari ini.', 2)
end

function AddAgenda()
  openInput('agenda_add', nil, 1444, 564, 344, 32, 9.5, '')
end

function EditAgendaSlot(slot)
  slot = tonumber(slot) or 0
  local a = agendasOn(selectedDate)[slot]
  if not a then return end
  openInput('agenda_edit', a.id, 1444, 606 + (slot - 1) * 48, 420, 42, 9.5,
    agendaValue(a))
end

function DeleteAgendaSlot(slot)
  slot = tonumber(slot) or 0
  local a = agendasOn(selectedDate)[slot]
  if not a then return end
  for i, item in ipairs(D.agenda) do
    if item.id == a.id then
      table.remove(D.agenda, i)
      break
    end
  end
  P.save(D)
  drawCalendar()
  drawAgenda()
  drawWeekly()
  status('Agenda dihapus.', 2)
end

-- Kotak input jadwal mingguan mengikuti kolom hari yang diklik. Sisi kiri
-- disejajarkan dengan kolom hari; untuk Minggu kotak digeser ke kiri agar
-- seluruhnya tetap di dalam kartu. Saat mengubah, kotak menimpa baris
-- agenda yang diklik. Saat menambah, kotak muncul di atas tombol plus.
local function weeklyInputBox(d, row, add)
  d = math.max(1, math.min(7, tonumber(d) or 1))
  row = math.max(1, math.min(3, tonumber(row) or 1))
  local w, h = 124, 28
  local cx = 555.5 + 127 * (d - 1)
  local x = math.floor(cx - w / 2 + 0.5)
  local y = add and 892 or (810 + (row - 1) * 26)
  return x, y, w, h
end

function AddAgendaFor(d)
  local dates = weekDates(weekOffset)
  local key = dates[tonumber(d) or 0]
  if not key then return end
  local x, y, w, h = weeklyInputBox(d, 1, true)
  openInput('agenda_add_date', key, x, y, w, h, 9.5, '')
end

function EditWeekly(d, s)
  local dates = weekDates(weekOffset)
  local key = dates[tonumber(d) or 0]
  if not key then return end
  local list = {}
  for _, a in ipairs(agendasOn(key)) do
    if not categoryHidden[(a.c or 0) + 1] then
      list[#list + 1] = a
    end
  end
  local a = list[tonumber(s) or 0]
  if not a then return end
  local x, y, w, h = weeklyInputBox(d, s)
  openInput('agenda_edit', a.id, x, y, w, h, 9.5, agendaValue(a))
end

function DeleteWeekly(d, s)
  local dates = weekDates(weekOffset)
  local key = dates[tonumber(d) or 0]
  if not key then return end
  local list = {}
  for _, a in ipairs(agendasOn(key)) do
    if not categoryHidden[(a.c or 0) + 1] then
      list[#list + 1] = a
    end
  end
  local a = list[tonumber(s) or 0]
  if not a then return end
  for i, item in ipairs(D.agenda) do
    if item.id == a.id then
      table.remove(D.agenda, i)
      break
    end
  end
  P.save(D)
  drawCalendar()
  drawAgenda()
  drawWeekly()
  status('Agenda dihapus.', 2)
end

function PrevWeek()
  weekOffset = weekOffset - 1
  D.ui.weekOffset = weekOffset
  P.save(D)
  drawWeekly()
end

function NextWeek()
  weekOffset = weekOffset + 1
  D.ui.weekOffset = weekOffset
  P.save(D)
  drawWeekly()
end

function WeekToday()
  weekOffset = 0
  D.ui.weekOffset = 0
  P.save(D)
  drawWeekly()
  status('Kembali ke minggu ini.', 2)
end

function ToggleCategory(cat)
  cat = tonumber(cat) or 0
  if cat < 1 or cat > 4 then return end
  categoryHidden[cat] = not categoryHidden[cat] or nil
  D.ui.hideCats[cat] = categoryHidden[cat] and true or nil
  P.save(D)
  drawWeekly()
end

function AddExpense()
  openInput('expense_add', nil, 54, 808, 376, 34, 8.5,
    displayDate(today) .. ' | ')
end

function EditExpense(slot)
  slot = tonumber(slot) or 0
  local idx = (expensePage - 1) * EXPENSES_PER_PAGE + slot
  local e = D.expenses[idx]
  if not e then return end
  openInput('expense_edit', e.id, 54, 808 + (slot - 1) * 38, 376, 32, 8.5,
    displayDate(e.date) .. ' | ' .. e.text .. ' | ' .. tostring(e.amount))
end

function DeleteExpense(slot)
  slot = tonumber(slot) or 0
  local idx = (expensePage - 1) * EXPENSES_PER_PAGE + slot
  if not D.expenses[idx] then return end
  table.remove(D.expenses, idx)
  expensePage = math.min(expensePage, expensePageCount())
  D.ui.expensePage = expensePage
  P.save(D)
  drawExpenses()
  status('Pengeluaran dihapus.', 2)
end

function PrevExpensePage()
  if expensePage <= 1 then return end
  expensePage = expensePage - 1
  D.ui.expensePage = expensePage
  P.save(D)
  drawExpenses()
end

function NextExpensePage()
  if expensePage >= expensePageCount() then return end
  expensePage = expensePage + 1
  D.ui.expensePage = expensePage
  P.save(D)
  drawExpenses()
end

function NextNotePage()
  notePage = notePage % notePageCount() + 1
  D.ui.notePage = notePage
  P.save(D)
  drawNotes()
end

function AddNote()
  if #D.notes >= MAX_NOTES then
    status('Catatan penuh (8).', 3)
    return
  end
  openInput('note_add', nil, 1444, 790, 340, 32, 9.5, '')
end

function EditNoteSlot(slot)
  slot = tonumber(slot) or 0
  local idx = (notePage - 1) * NOTES_PER_PAGE + slot
  local n = D.notes[idx]
  if not n then return end
  openInput('note_edit', idx, 1444, 830 + (slot - 1) * 58, 420, 54, 9.5, n.t)
end

function DeleteNoteSlot(slot)
  slot = tonumber(slot) or 0
  local idx = (notePage - 1) * NOTES_PER_PAGE + slot
  if not D.notes[idx] then return end
  table.remove(D.notes, idx)
  notePage = math.min(notePage, notePageCount())
  D.ui.notePage = notePage
  P.save(D)
  drawNotes()
  status('Catatan dihapus.', 2)
end

function OpenApp(i)
  local app = D.apps[tonumber(i) or 0]
  if not app then return end
  if not runTarget(app.target) then
    status('Target aplikasi masih kosong.', 3)
  end
end

function EditApp(i)
  i = tonumber(i) or 0
  local app = D.apps[i]
  if not app then return end
  local x = 560 + (i - 1) * 96 - 160
  openInput('app_edit', i, x, 926, 320, 36, 9.5,
    app.label .. ' | ' .. app.target)
end

-- Menu klik kanan untuk Quick Links dan dock. Rainmeter hanya mendukung
-- ContextTitle pada section [Rainmeter], jadi judul/aksi menu papan
-- ditukar sementara dengan pilihan target, lalu dikembalikan.
local BOARD_MENU = {
  { 'Pindah monitor', '[!CommandMeasure Script "PindahMonitor()"]' },
  { 'Kembali ke hari ini', '[!CommandMeasure Script "GoToday()"]' },
  { 'Muat ulang papan', '[!Refresh]' },
}

local function setBoardMenu()
  for n, item in ipairs(BOARD_MENU) do
    local suffix = n == 1 and '' or tostring(n)
    SKIN:Bang('!SetOption', 'Rainmeter', 'ContextTitle' .. suffix, item[1])
    SKIN:Bang('!SetOption', 'Rainmeter', 'ContextAction' .. suffix, item[2])
  end
end

local function openPickMenu(kind, i)
  i = tonumber(i) or 0
  if (kind ~= 'link' and kind ~= 'app') or i < 1 then return end
  local items = {
    { 'Pilih aplikasi atau file...', 'PickFile' },
    { 'Pilih folder...', 'PickFolder' },
    { 'Ketik manual...', 'PickManual' },
  }
  for n, item in ipairs(items) do
    local suffix = n == 1 and '' or tostring(n)
    SKIN:Bang('!SetOption', 'Rainmeter', 'ContextTitle' .. suffix, item[1])
    SKIN:Bang('!SetOption', 'Rainmeter', 'ContextAction' .. suffix,
      '[!CommandMeasure Script "' .. item[2] .. "('" .. kind .. "'," .. i ..
      ')"]')
  end
  SKIN:Bang('!SkinCustomMenu')
  setBoardMenu()
end

function ContextLink(i) openPickMenu('link', i) end
function ContextApp(i) openPickMenu('app', i) end

function PickFile(kind, i)
  pickKind, pickIndex, pickFolder = tostring(kind or ''), tonumber(i) or 0,
    false
  SKIN:Bang('!CommandMeasure', 'MeasurePilihFile', 'Run')
  status('Pilih aplikasi, pintasan, atau file...', 20)
end

function PickFolder(kind, i)
  pickKind, pickIndex, pickFolder = tostring(kind or ''), tonumber(i) or 0,
    true
  SKIN:Bang('!CommandMeasure', 'MeasurePilihFolder', 'Run')
  status('Pilih folder untuk pintasan...', 20)
end

function PickManual(kind, i)
  if kind == 'link' then
    EditLink(i)
  else
    EditApp(i)
  end
end

function PilihSelesai(mode)
  local name = mode == 'folder' and 'MeasurePilihFolder' or 'MeasurePilihFile'
  local measure = SKIN:GetMeasure(name)
  local out = measure and P.trim(measure:GetStringValue()) or ''
  if out == '' then return end

  local target, icon, label = out:match('^(.-)|(.-)|(.*)$')
  target = P.trim(target or ''):gsub('"', '')
  icon = P.trim(icon or '')
  label = P.trim(label or '')
  if target == '' or
     not (target:match('^%a:') or target:match('^\\\\')) then
    status('Berkas yang dipilih tidak valid.', 3)
    return
  end

  local entry
  if pickKind == 'link' then entry = D.links[pickIndex] end
  if pickKind == 'app' then entry = D.apps[pickIndex] end
  if not entry then return end

  entry.target = target
  if icon ~= '' then
    entry.icon = icon
  else
    entry.icon = pickFolder and 'icon_folder.png' or 'icon_file.png'
  end
  if label ~= '' then
    entry.label = label:sub(1, pickKind == 'link' and 24 or 20)
  end
  P.save(D)
  if pickKind == 'link' then drawLinks() else drawApps() end
  status((pickKind == 'link' and 'Pintasan' or 'Aplikasi') ..
    ' diperbarui.', 2)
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
  setOpt('MeasureInput', 'DefaultValue', P.inputSafe(value or ''))
  setShape('MeterInputFrame',
    'Rectangle 0,0,' .. w .. ',' .. h .. ',8 | Fill Color 255,253,248,255 | ' ..
    'StrokeWidth 1.6 | Stroke Color 198,101,122,255')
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

local function parseExpenseInput(v)
  local ds, text, amount = v:match('^(.-)%s*|%s*(.-)%s*|%s*(.+)$')
  if not ds then
    status('Format: dd-mm-yyyy | keterangan | jumlah.', 4)
    return nil
  end
  local dateKey = parseExpenseDate(ds)
  if not dateKey then
    status('Tanggal harus dd-mm-yyyy.', 4)
    return nil
  end
  text = P.trim(text or '')
  if text == '' then
    status('Keterangan tidak boleh kosong.', 4)
    return nil
  end
  local value = parsePrice(amount)
  if value <= 0 then
    status('Jumlah harus lebih dari 0.', 4)
    return nil
  end
  return dateKey, text:sub(1, 80), value
end

function CommitInput()
  if not inputMeasure then return end
  local v = P.trim(inputMeasure:GetStringValue())
  local mode, ref = inputMode, inputRef
  inputMode, inputRef = nil, nil
  show('MeterInputFrame', false)
  redraw()
  if not mode or v == '' then return end

  if mode == 'name_edit' then
    local name = P.trim(v:gsub('[|\r\n]', ' ')):sub(1, 22)
    if name == '' then return end
    D.userName = name
    P.save(D)
    drawClock(true)
    status('Nama sapaan diperbarui.', 2)
  elseif mode == 'link_edit' then
    local l = D.links[ref or 0]
    if not l then return end
    local label, target = v:match('^(.-)%s*|%s*(.+)$')
    label, target = P.trim(label or ''), P.trim(target or '')
    if target == '' then
      status('Target pintasan tidak boleh kosong.', 3)
      return
    end
    if label ~= '' then l.label = label:sub(1, 24) end
    l.target = target:gsub('"', '')
    P.save(D)
    drawLinks()
    status('Pintasan diubah.', 2)
  elseif mode == 'app_edit' then
    local app = D.apps[ref or 0]
    if not app then return end
    local label, target = v:match('^(.-)%s*|%s*(.+)$')
    label, target = P.trim(label or ''), P.trim(target or '')
    if target == '' then
      status('Target aplikasi tidak boleh kosong.', 3)
      return
    end
    if label ~= '' then app.label = label:sub(1, 20) end
    app.target = target:gsub('"', '')
    P.save(D)
    drawApps()
    status('Aplikasi diubah.', 2)
  elseif mode == 'prio_edit' then
    local p = D.priorities[ref or 0]
    if not p then return end
    p.t = v
    p.done = false
    P.save(D)
    drawPriorities()
    status('Prioritas diubah.', 2)
  elseif mode == 'task_add' then
    if #D.todos >= MAX_TASKS then
      status('Daftar task penuh (5).', 3)
      return
    end
    D.todos[#D.todos + 1] = { id = uid(), t = v, done = false, dd = '' }
    D.ui.filter = 'semua'
    P.save(D)
    drawTodos()
    status('Task ditambahkan.', 2)
  elseif mode == 'task_edit' then
    local t = D.todos[ref or 0]
    if not t then return end
    t.t = v
    P.save(D)
    drawTodos()
    status('Task diubah.', 2)
  elseif mode == 'timer_intent' then
    D.timer.intent = v:sub(1, 48)
    P.save(D)
    drawTimer(true)
    status('Niat sesi diubah.', 2)
  elseif mode == 'agenda_add' or mode == 'agenda_add_date' or
         mode == 'agenda_edit' then
    local tm, text, cat = parseAgenda(v)
    if not text or text == '' then
      status('Format agenda: 09:00 Nama agenda.', 4)
      return
    end
    if mode == 'agenda_edit' then
      local found = nil
      for _, a in ipairs(D.agenda) do
        if a.id == ref then
          found = a
          break
        end
      end
      if not found then return end
      found.tm = tm
      found.t = text
      found.c = cat
      selectedDate = found.d
    else
      local dateKey = selectedDate
      if mode == 'agenda_add_date' then dateKey = tostring(ref) end
      if not parseKey(dateKey) then dateKey = today end
      D.agenda[#D.agenda + 1] = {
        id = uid(), d = dateKey, tm = tm, t = text, c = cat,
      }
      selectedDate = dateKey
      local d = parseKey(selectedDate)
      viewYear, viewMonth = d.year, d.month
    end
    D.selectedDate = selectedDate
    P.save(D)
    drawCalendar()
    drawAgenda()
    drawWeekly()
    status(mode == 'agenda_edit' and 'Agenda diubah.' or
      'Agenda ditambahkan.', 2)
  elseif mode == 'expense_add' then
    local dateKey, text, amount = parseExpenseInput(v)
    if not dateKey then return end
    local id = uid()
    D.expenses[#D.expenses + 1] = {
      id = id, date = dateKey, text = text, amount = amount,
    }
    sortExpenses(D.expenses)
    expensePage = expensePageOf(id)
    D.ui.expensePage = expensePage
    P.save(D)
    drawExpenses()
    status('Pengeluaran ditambahkan.', 2)
  elseif mode == 'expense_edit' then
    local e = nil
    for _, item in ipairs(D.expenses) do
      if item.id == ref then
        e = item
        break
      end
    end
    if not e then return end
    local dateKey, text, amount = parseExpenseInput(v)
    if not dateKey then return end
    e.date, e.text, e.amount = dateKey, text, amount
    sortExpenses(D.expenses)
    expensePage = expensePageOf(e.id)
    D.ui.expensePage = expensePage
    P.save(D)
    drawExpenses()
    status('Pengeluaran diubah.', 2)
  elseif mode == 'note_add' then
    if #D.notes >= MAX_NOTES then
      status('Catatan penuh (8).', 3)
      return
    end
    D.notes[#D.notes + 1] = { id = uid(), t = v, c = #D.notes % 4 }
    notePage = notePageCount()
    D.ui.notePage = notePage
    P.save(D)
    drawNotes()
    status('Catatan ditambahkan.', 2)
  elseif mode == 'note_edit' then
    local n = D.notes[ref or 0]
    if not n then return end
    n.t = v
    P.save(D)
    drawNotes()
    status('Catatan diubah.', 2)
  end
end

-- ------------------------------------------------------------------
-- monitor dan siklus hidup
-- ------------------------------------------------------------------

function PindahMonitor()
  D.monitor = layar.nextIndex(D.monitor or 0)
  appliedMonitor = D.monitor
  P.save(D)
  layar.applyCurrent(0, 0, appliedMonitor)
  monitorSignature = layar.signature()
  lastMonitorCheck = os.time()
  status('Pindah ke monitor ' .. tostring(D.monitor), 2)
end

local function drawAll()
  drawLinks()
  drawPriorities()
  drawTodos()
  drawClock(true)
  drawTimer(true)
  drawCalendar()
  drawAgenda()
  drawExpenses()
  drawWeekly()
  drawNotes()
  drawApps()
end

function Initialize()
  layar = dofile(SKIN:GetVariable('@') .. 'Lua\\layar.lua')
  local settings = SKIN:GetVariable('SETTINGSPATH', '')
  if settings == '' then
    settings = (os.getenv('APPDATA') or '') .. '\\Rainmeter\\'
  end
  P.dataPath = settings .. 'PastelBoard.data.lua'

  D = P.load()
  inputMeasure = SKIN:GetMeasure('MeasureInput')
  math.randomseed(os.time() + math.floor((os.clock() % 1) * 100000))

  today = P.today()
  selectedDate = D.selectedDate or today
  if not parseKey(selectedDate) then selectedDate = today end
  D.selectedDate = selectedDate
  local sd = parseKey(selectedDate)
  viewYear, viewMonth = sd.year, sd.month

  notePage = D.ui.notePage or 1
  expensePage = D.ui.expensePage or 1
  weekOffset = D.ui.weekOffset or 0
  categoryHidden = {}
  for i = 1, 4 do
    categoryHidden[i] = D.ui.hideCats[i] and true or nil
  end

  if D.prioritiesDate ~= today then
    for _, p in ipairs(D.priorities) do p.done = false end
    D.prioritiesDate = today
    P.save(D)
  end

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
  end

  appliedMonitor = D.monitor or 0
  layar.applyCurrent(0, 0, appliedMonitor)
  monitorSignature = layar.signature()
  lastMonitorCheck = os.time()

  drawAll()
  hideToast()
  show('MeterInputFrame', false)
  redraw()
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
      local sd = parseKey(d)
      viewYear, viewMonth = sd.year, sd.month
    end
    if D.prioritiesDate ~= d then
      for _, p in ipairs(D.priorities) do p.done = false end
      D.prioritiesDate = d
    end
    P.save(D)
    drawClock(true)
    drawPriorities()
    drawTodos()
    drawCalendar()
    drawAgenda()
    drawExpenses()
    drawWeekly()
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
      monitorSignature = sig
    end
  end
end
