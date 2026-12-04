-- papan.lua
-- Lapisan data bersama untuk Papan Kerja.
-- Data disimpan sebagai berkas Lua di folder pengaturan Rainmeter agar tidak
-- tertimpa saat skin diperbarui.

local P = {}

local SETTINGS = SKIN:GetVariable('SETTINGSPATH', '')
P.dataPath = SETTINGS .. 'PapanKerja.data.lua'

local HARI = { 'Minggu', 'Senin', 'Selasa', 'Rabu', 'Kamis', 'Jumat', 'Sabtu' }
local BULAN = { 'Januari', 'Februari', 'Maret', 'April', 'Mei', 'Juni',
                'Juli', 'Agustus', 'September', 'Oktober', 'November', 'Desember' }
local BLN = { 'Jan', 'Feb', 'Mar', 'Apr', 'Mei', 'Jun',
              'Jul', 'Agu', 'Sep', 'Okt', 'Nov', 'Des' }

P.HARI = HARI
P.BULAN = BULAN
P.BLN = BLN

P.PETS = { kucing = true, rubah = true, bebek = true }
P.PET_LABELS = { kucing = 'Calico', rubah = 'Kitsune', bebek = 'Bebek' }

function P.petOf(data)
  local pet = data and data.pet or 'kucing'
  if not P.PETS[pet] then pet = 'kucing' end
  return pet
end

function P.pad(n)
  return string.format('%02d', tonumber(n) or 0)
end

function P.key(d)
  return string.format('%04d-%02d-%02d', d.year, d.month, d.day)
end

function P.today()
  return P.key(os.date('*t'))
end

function P.parse(k)
  local y, m, d = tostring(k or ''):match('^(%d%d%d%d)%-(%d%d)%-(%d%d)$')
  if not y then return nil end
  return { year = tonumber(y), month = tonumber(m), day = tonumber(d) }
end

function P.addDays(k, n)
  local d = P.parse(k)
  if not d then return k end
  local t = os.time({ year = d.year, month = d.month, day = d.day + n, hour = 12 })
  return P.key(os.date('*t', t))
end

function P.longDate(k)
  local d = P.parse(k)
  if not d then return '' end
  local w = os.time({ year = d.year, month = d.month, day = d.day, hour = 12 })
  return HARI[tonumber(os.date('%w', w)) + 1] .. ', ' .. d.day .. ' ' .. BULAN[d.month]
end

-- Teks aman untuk String meter / bang Rainmeter.
-- Karakter yang dapat ditafsirkan sebagai variabel atau memotong argumen
-- dibersihkan agar teks tetap tampil utuh.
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

-- Sapaan di kepala papan. Data lama tanpa bagian ini memakai nilai bawaan.
function P.greetOf(data)
  local g = (data and data.greet) or {}
  return {
    name = P.trim(g.name or 'Latief'),
    mode = g.mode or 'auto',
    custom = P.trim(g.custom or 'Halo'),
  }
end

function P.greeting(data)
  local g = P.greetOf(data)
  local mode = g.mode
  local h = tonumber(os.date('%H')) or 0
  local text
  if mode == 'custom' then
    text = g.custom
  elseif mode == 'pagi' then
    text = 'Selamat Pagi'
  elseif mode == 'siang' then
    text = 'Selamat Siang'
  elseif mode == 'malam' then
    text = 'Selamat Malam'
  else
    if h >= 4 and h < 11 then
      text = 'Selamat Pagi'
    elseif h >= 11 and h < 18 then
      text = 'Selamat Siang'
    else
      text = 'Selamat Malam'
    end
  end
  if text == '' then text = 'Halo' end
  if g.name ~= '' then
    return text .. ', ' .. g.name
  end
  return text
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
  local body = '-- Papan Kerja: data pengguna. Jangan diedit saat Rainmeter berjalan.\nreturn '
    .. serialize(data, 0) .. '\n'
  local f = io.open(P.dataPath, 'w')
  if not f then
    return false
  end
  f:write(body)
  f:close()
  return true
end

-- Simpan hanya pilihan monitor. Data lain dibaca ulang lebih dulu supaya
-- perubahan dari panel lain (catatan, sapaan, ikon) tidak tertimpa data lama.
function P.saveMonitor(value)
  local fresh = P.load()
  fresh.monitor = math.floor(tonumber(value) or 0)
  if fresh.monitor < 0 then fresh.monitor = 0 end
  P.save(fresh)
  return fresh
end

local function seed()
  local today = P.today()
  local d = {
    rev = 1,
    todos = {
      { id = P.uid(), t = 'Periksa dan balas email penting', done = true, dd = today },
      { id = P.uid(), t = 'Siapkan laporan mingguan', done = false, dd = '' },
      { id = P.uid(), t = 'Rencanakan tugas minggu depan', done = false, dd = '' },
    },
    notes = {
      { id = P.uid(), slot = 1, t = 'Jangan lupa: rapat Senin 09.00', c = 0, x = 486, y = 480, sx = true },
      { id = P.uid(), slot = 2, t = 'Ide: daftar periksa sebelum cuti', c = 1, x = 700, y = 500, sx = true },
      { id = P.uid(), slot = 3, t = '', c = 3, x = 500, y = 700, sx = true },
    },
    agenda = {
      { id = P.uid(), d = P.addDays(today, 1), t = 'Pengarahan mingguan', tm = '' },
      { id = P.uid(), d = P.addDays(today, 2), t = 'Kirim laporan', tm = '09:00' },
      { id = P.uid(), d = P.addDays(today, 5), t = 'Pelatihan bulanan', tm = '' },
    },
    journal = {},
    pomo = {},
    fsec = {},
    tdone = {},
    greet = { name = 'Latief', mode = 'auto', custom = 'Halo' },
    pet = 'kucing',
    monitor = 0,
    motto = { a = 'sedikit-sedikit,', b = 'lama-lama menjadi bukit' },
    mottoI = 0,
    selectedDate = today,
    timer = { mode = 'fokus', left = 1500, run = false, endAt = 0 },
    gcal = {},
    ui = { notesStarted = false },
  }
  return d
end

function P.normalize(d)
  d = d or {}
  d.todos = d.todos or {}
  d.notes = d.notes or {}
  d.agenda = d.agenda or {}
  d.journal = d.journal or {}
  d.pomo = d.pomo or {}
  d.fsec = d.fsec or {}
  d.tdone = d.tdone or {}
  d.tv = nil
  d.tvI = nil
  d.motto = d.motto or { a = 'sedikit-sedikit,', b = 'lama-lama menjadi bukit' }
  d.selectedDate = d.selectedDate or P.today()
  d.timer = d.timer or { mode = 'fokus', left = 1500, run = false, endAt = 0 }
  d.gcal = d.gcal or {}
  d.ui = d.ui or {}
  d.pet = P.petOf(d)
  d.monitor = math.floor(tonumber(d.monitor) or 0)
  if d.monitor < 0 then d.monitor = 0 end
  for i, n in ipairs(d.notes) do
    n.slot = tonumber(n.slot) or i
    n.c = tonumber(n.c) or 0
    n.x = tonumber(n.x) or 0
    n.y = tonumber(n.y) or 0
    -- Data lama menyimpan koordinat panggung 1600x900. Data baru
    -- menyimpan piksel layar 1920x1080 (sx = true).
    if not n.sx then
      n.x = n.x * 1.2
      n.y = n.y * 1.2
      n.sx = true
    end
    n.x = math.max(0, math.min(1716, n.x))
    n.y = math.max(14.4, math.min(880, n.y))
    n.t = tostring(n.t or '')
  end
  for _, t in ipairs(d.todos) do
    t.done = t.done and true or false
    t.t = tostring(t.t or '')
    t.dd = tostring(t.dd or '')
  end
  for _, a in ipairs(d.agenda) do
    a.t = tostring(a.t or '')
    a.tm = tostring(a.tm or '')
  end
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
    return P.normalize(data)
  end
  local d = seed()
  P.save(d)
  return d
end

function P.monthCells(year, month)
  local first = os.time({ year = year, month = month, day = 1, hour = 12 })
  local wd = tonumber(os.date('%w', first)) -- 0 = Minggu
  local off = (wd + 6) % 7                   -- Senin = 0
  local cells = {}
  for i = 0, 41 do
    local t = os.time({ year = year, month = month, day = 1 - off + i, hour = 12 })
    local dt = os.date('*t', t)
    cells[#cells + 1] = {
      k = P.key(dt),
      n = dt.day,
      out = (dt.month ~= month),
      wd = tonumber(os.date('%w', t)),
    }
  end
  return cells
end

-----------------------------------------------------------------------
-- impor kalender iCal (Google Calendar)
-----------------------------------------------------------------------
local ICS_WD = { SU = 0, MO = 1, TU = 2, WE = 3, TH = 4, FR = 5, SA = 6 }

local function icsUnescape(s)
  s = tostring(s or '')
  s = s:gsub('\\[nN]', ' ')
  s = s:gsub('\\,', ','):gsub('\\;', ';'):gsub('\\\\', '\\')
  return P.trim(s)
end

local function icsUtcLocal(t)
  local now = os.time()
  local offset = os.time(os.date('!*t', now)) - now
  local epoch = os.time(t) - offset
  local l = os.date('*t', epoch)
  return {
    year = l.year, month = l.month, day = l.day,
    hour = l.hour, min = l.min, sec = l.sec,
  }
end

function P.icsDate(v)
  v = tostring(v or '')
  local y, m, d, h, mi, se, z =
    v:match('^(%d%d%d%d)(%d%d)(%d%d)T(%d%d)(%d%d)(%d%d)(Z?)$')
  if y then
    local t = {
      year = tonumber(y), month = tonumber(m), day = tonumber(d),
      hour = tonumber(h), min = tonumber(mi), sec = tonumber(se),
      allDay = false,
    }
    if z == 'Z' then
      t = icsUtcLocal(t)
      t.allDay = false
    end
    return t
  end
  y, m, d = v:match('^(%d%d%d%d)(%d%d)(%d%d)$')
  if y then
    return {
      year = tonumber(y), month = tonumber(m), day = tonumber(d),
      hour = 0, min = 0, sec = 0, allDay = true,
    }
  end
  return nil
end

local function icsRrule(v)
  local r = {}
  for part in tostring(v or ''):gmatch('[^;]+') do
    local k, val = part:match('^([^=]+)=(.*)$')
    if k then r[k:upper()] = val end
  end
  return r
end

local function icsProp(line)
  local head, value = line:match('^([^:]+):(.*)$')
  if not head then return nil end
  local name = head:match('^([^;]+)')
  return name and name:upper() or nil, value
end

function P.parseICS(body)
  body = tostring(body or ''):gsub('\r\n', '\n'):gsub('\r', '\n')
  body = body:gsub('\n[ \t]', '')
  local out, cur, inEvent, inAlarm = {}, nil, false, false
  for line in body:gmatch('[^\n]+') do
    if line == 'BEGIN:VEVENT' then
      inEvent, cur = true, {}
    elseif line == 'END:VEVENT' then
      -- VEVENT pembatalan hanya punya RECURRENCE-ID tanpa DTSTART.
      if cur and (cur.start or cur.recurid) then
        cur.summary = (cur.summary and cur.summary ~= '') and cur.summary or '(tanpa judul)'
        out[#out + 1] = cur
      end
      inEvent, cur = false, nil
    elseif inEvent then
      if line == 'BEGIN:VALARM' then
        inAlarm = true
      elseif line == 'END:VALARM' then
        inAlarm = false
      elseif not inAlarm then
        local name, value = icsProp(line)
        if name == 'UID' then
          cur.uid = P.trim(value)
        elseif name == 'SUMMARY' then
          cur.summary = icsUnescape(value)
        elseif name == 'DTSTART' then
          cur.start = P.icsDate(value)
        elseif name == 'DTEND' then
          cur.finish = P.icsDate(value)
        elseif name == 'RECURRENCE-ID' then
          cur.recurid = P.icsDate(value)
        elseif name == 'RRULE' then
          cur.rrule = icsRrule(value)
        elseif name == 'STATUS' then
          cur.cancelled = P.trim(value):upper() == 'CANCELLED'
        end
      end
    end
  end
  return out
end

local function icsKey(y, m, d)
  return P.key(os.date('*t', os.time({ year = y, month = m, day = d, hour = 12 })))
end

local function icsDayNum(y, m, d)
  return math.floor(os.time({ year = y, month = m, day = d, hour = 12 }) / 86400 + 0.5)
end

local function icsMonthLen(y, m)
  return tonumber(os.date('%d', os.time({ year = y, month = m + 1, day = 0, hour = 12 })))
end

local function icsNthWeekday(y, m, wd, n)
  local first = os.time({ year = y, month = m, day = 1, hour = 12 })
  local firstWd = tonumber(os.date('%w', first))
  local day = 1 + (wd - firstWd) % 7 + (n - 1) * 7
  if day < 1 or day > icsMonthLen(y, m) then return nil end
  return day
end

local function icsByDay(r)
  local list = {}
  if not r.BYDAY then return list end
  for token in r.BYDAY:gmatch('[^,]+') do
    local wd = ICS_WD[token:sub(-2):upper()]
    if wd then list[#list + 1] = wd end
  end
  table.sort(list)
  return list
end

function P.expandICS(events, fromKey, toKey)
  local out, seen, overrides, used = {}, {}, {}, {}
  local function sig(uid, key)
    return tostring(uid or '') .. '|' .. tostring(key)
  end

  for _, e in ipairs(events) do
    if e.recurid then
      overrides[sig(e.uid, P.key(e.recurid))] = e
    end
  end

  local function push(e, y, m, d, h, mi)
    local key = icsKey(y, m, d)
    if key < fromKey or key > toKey then return end
    local text = e.summary or '(tanpa judul)'
    if #text > 90 then text = text:sub(1, 87) .. '...' end
    local tm = e.start.allDay and '' or string.format('%02d:%02d', h or 0, mi or 0)
    local s = key .. '|' .. tm .. '|' .. text
    if seen[s] then return end
    seen[s] = true
    out[#out + 1] = { d = key, tm = tm, t = text }
  end

  local function expandOne(e)
    local st = e.start
    if not st then return end
    if not e.rrule then
      if not e.recurid then
        push(e, st.year, st.month, st.day, st.hour, st.min)
      end
      return
    end

    local r = e.rrule
    local freq = (r.FREQ or ''):upper()
    local interval = math.max(1, tonumber(r.INTERVAL) or 1)
    local count = tonumber(r.COUNT) or 0
    local untilDate = r.UNTIL and P.icsDate(r.UNTIL) or nil
    local baseKey = P.key(st)
    local generated = 0
    local stop = false

    local function occurrence(y, m, d, h, mi)
      generated = generated + 1
      if count > 0 and generated > count then
        stop = true
        return
      end
      local key = icsKey(y, m, d)
      local tm = st.allDay and '' or string.format('%02d:%02d', h or 0, mi or 0)
      if untilDate then
        local uk = P.key(untilDate)
        local utm = string.format('%02d:%02d', untilDate.hour or 0, untilDate.min or 0)
        if key > uk or (key == uk and not untilDate.allDay and tm > utm) then
          stop = true
          return
        end
      end
      local osig = sig(e.uid, key)
      if overrides[osig] then
        used[osig] = true
        if not overrides[osig].cancelled then
          local ov = overrides[osig].start
          if ov then push(overrides[osig], ov.year, ov.month, ov.day, ov.hour, ov.min) end
        end
      elseif key >= baseKey then
        push(e, y, m, d, h, mi)
      end
      if key > toKey then stop = true end
    end

    if freq == 'DAILY' then
      local baseDay = icsDayNum(st.year, st.month, st.day)
      local fromDay = icsDayNum(P.parse(fromKey).year, P.parse(fromKey).month, P.parse(fromKey).day)
      local skip = math.max(0, math.floor((fromDay - baseDay) / interval))
      generated = skip
      local k = skip
      while not stop and k < skip + 4000 do
        local t = os.date('*t', os.time({
          year = st.year, month = st.month, day = st.day + k * interval, hour = 12,
        }))
        occurrence(t.year, t.month, t.day, st.hour, st.min)
        k = k + 1
      end
    elseif freq == 'WEEKLY' then
      local byday = icsByDay(r)
      local perWeek = #byday > 0 and #byday or 1
      local baseEpoch = os.time({ year = st.year, month = st.month, day = st.day, hour = 12 })
      local mondayOffset = (tonumber(os.date('%w', baseEpoch)) + 6) % 7
      local weekStart = baseEpoch - mondayOffset * 86400
      local fd = P.parse(fromKey)
      local fromEpoch = os.time({ year = fd.year, month = fd.month, day = fd.day, hour = 12 })
      local weekDiff = math.floor((fromEpoch - weekStart) / (7 * 86400))
      local skipWeeks = math.max(0, math.floor(weekDiff / interval))
      local preStart = 0
      if #byday > 0 then
        for _, wd in ipairs(byday) do
          local off = (wd + 6) % 7
          if weekStart + off * 86400 < baseEpoch then
            preStart = preStart + 1
          end
        end
      end
      generated = math.max(0, skipWeeks * perWeek - preStart)
      local wk = skipWeeks
      while not stop and wk < skipWeeks + 800 do
        if #byday > 0 then
          for _, wd in ipairs(byday) do
            local off = (wd + 6) % 7
            local dayEpoch = weekStart + (wk * 7 * interval + off) * 86400
            if dayEpoch >= baseEpoch then
              local t = os.date('*t', dayEpoch)
              occurrence(t.year, t.month, t.day, st.hour, st.min)
              if stop then break end
            end
          end
        else
          local t = os.date('*t', weekStart + (wk * 7 * interval + mondayOffset) * 86400)
          occurrence(t.year, t.month, t.day, st.hour, st.min)
        end
        wk = wk + 1
      end
    elseif freq == 'MONTHLY' then
      local mo = 0
      while not stop and mo < 800 do
        local total = (st.month - 1) + mo * interval
        local y = st.year + math.floor(total / 12)
        local m = total % 12 + 1
        local days = {}
        if r.BYMONTHDAY then
          for token in r.BYMONTHDAY:gmatch('[^,]+') do
            local n = tonumber(token)
            if n then
              if n < 0 then n = icsMonthLen(y, m) + n + 1 end
              if n >= 1 and n <= icsMonthLen(y, m) then days[#days + 1] = n end
            end
          end
        elseif r.BYDAY then
          local token = r.BYDAY:match('^([+-]?%d)(%a%a)$')
          if token then
            local nth = tonumber(r.BYDAY:match('^([+-]?%d)'))
            local wd = ICS_WD[r.BYDAY:sub(-2):upper()]
            if nth and wd and nth > 0 then
              local d = icsNthWeekday(y, m, wd, nth)
              if d then days[1] = d end
            end
          else
            local wds = icsByDay(r)
            for _, wd in ipairs(wds) do
              for d = 1, icsMonthLen(y, m) do
                if tonumber(os.date('%w', os.time({ year = y, month = m, day = d, hour = 12 }))) == wd then
                  days[#days + 1] = d
                end
              end
            end
          end
        else
          if st.day <= icsMonthLen(y, m) then days[1] = st.day end
        end
        table.sort(days)
        for _, d in ipairs(days) do
          occurrence(y, m, d, st.hour, st.min)
          if stop then break end
        end
        mo = mo + 1
      end
    elseif freq == 'YEARLY' then
      local yr = 0
      while not stop and yr < 400 do
        local y = st.year + yr * interval
        local m = st.month
        if r.BYMONTH then
          local bm = tonumber(r.BYMONTH:match('^%s*(%d+)'))
          if bm and bm >= 1 and bm <= 12 then m = bm end
        end
        local days = {}
        if r.BYMONTHDAY then
          for token in r.BYMONTHDAY:gmatch('[^,]+') do
            local n = tonumber(token)
            if n then
              if n < 0 then n = icsMonthLen(y, m) + n + 1 end
              if n >= 1 and n <= icsMonthLen(y, m) then days[#days + 1] = n end
            end
          end
        else
          if st.day <= icsMonthLen(y, m) then days[1] = st.day end
        end
        for _, d in ipairs(days) do
          occurrence(y, m, d, st.hour, st.min)
          if stop then break end
        end
        yr = yr + 1
      end
    else
      push(e, st.year, st.month, st.day, st.hour, st.min)
    end
  end

  for _, e in ipairs(events) do
    if not e.recurid then expandOne(e) end
  end

  for k, e in pairs(overrides) do
    if not used[k] and not e.cancelled and e.start then
      push(e, e.start.year, e.start.month, e.start.day, e.start.hour, e.start.min)
    end
  end

  table.sort(out, function(a, b)
    local ka, kb = a.d .. a.tm, b.d .. b.tm
    if ka == kb then return a.t < b.t end
    return ka < kb
  end)
  return out
end

function P.importGcal(data, body, days)
  local parsed = P.parseICS(body)
  if #parsed == 0 then return 0, 'tidak ada acara di kalender' end
  local today = P.today()
  local toKey = P.addDays(today, tonumber(days) or 90)
  local events = P.expandICS(parsed, today, toKey)

  local keep, seen = {}, {}
  for _, a in ipairs(data.agenda or {}) do
    if a.src ~= 'gcal' then
      keep[#keep + 1] = a
      seen[tostring(a.d) .. '|' .. tostring(a.tm or '') .. '|' .. tostring(a.t or '')] = true
    end
  end

  local imported, added = {}, 0
  for _, e in ipairs(events) do
    local sig = e.d .. '|' .. e.tm .. '|' .. e.t
    if not seen[sig] then
      seen[sig] = true
      imported[#imported + 1] = {
        id = P.uid(), d = e.d, tm = e.tm, t = e.t, src = 'gcal',
      }
      added = added + 1
    end
  end

  local cap = 250
  for i = 1, math.min(#imported, cap) do
    keep[#keep + 1] = imported[i]
  end
  data.agenda = keep
  return math.min(added, cap)
end

-----------------------------------------------------------------------
-- foto polaroid
-- Foto pengguna disimpan terpisah dari data utama: berkas render dan
-- keterangannya ada di folder PapanKerja.foto agar tidak ikut terhapus
-- saat data contoh direset.
-----------------------------------------------------------------------
P.photoDir = SETTINGS .. 'PapanKerja.foto\\'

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

function P.readPhoto(slot)
  slot = tonumber(slot) or 1
  local st = readKV(P.photoDir .. 'foto' .. slot .. '.txt')
  if not st then return nil end
  st.zoom = tonumber(st.zoom) or 1
  st.ox = tonumber(st.ox) or 0
  st.oy = tonumber(st.oy) or 0
  if st.img then
    st.img = tostring(st.img):match('[^\\/]+$') or ''
  end
  return st
end

function P.photoPath(slot)
  local st = P.readPhoto(slot)
  if not st then return nil end
  -- Rainmeter hanya memuat gambar dari folder skin. Foto yang sudah dirender
  -- disimpan sebagai berkas tetap di @Resources\Images\Foto.
  local name = 'polaroid' .. slot .. '.png'
  local abs = SKIN:GetVariable('@') .. 'Images\\Foto\\' .. name
  local f = io.open(abs, 'rb')
  if not f then return nil, st end
  f:close()
  return name, st
end

function P.photoPanelSlot()
  local st = readKV(P.photoDir .. 'panel.txt')
  local n = st and tonumber(st.slot) or 1
  if not n or n < 1 or n > 3 then return 1 end
  return n
end

function P.setPhotoPanel(slot)
  slot = math.max(1, math.min(3, tonumber(slot) or 1))
  return writeKV(P.photoDir .. 'panel.txt', { { 'slot', slot } })
end

function P.photoCommand(slot, action)
  slot = math.max(1, math.min(3, tonumber(slot) or 1))
  return writeKV(P.photoDir .. 'perintah.txt', {
    { 'slot', slot },
    { 'action', action },
  })
end

function P.photoResult()
  local res = readKV(P.photoDir .. 'hasil.txt')
  if not res then return nil end
  os.remove(P.photoDir .. 'hasil.txt')
  return res
end

return P
