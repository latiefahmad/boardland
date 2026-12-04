-- datapojok.lua
-- Lapisan data Pojok Kerja. Berdiri sendiri: tidak membaca data, aset,
-- atau pengaturan Papan Kerja. Semua data pengguna disimpan di folder
-- pengaturan Rainmeter dengan nama PojokKerja.data.lua.

local P = {}

local SETTINGS = SKIN:GetVariable('SETTINGSPATH', '')
SETTINGS = SETTINGS:gsub('[/\\]+$', '')
P.dataPath = SETTINGS .. '\\PojokKerja.data.lua'

P.HARI = { 'Minggu', 'Senin', 'Selasa', 'Rabu', 'Kamis', 'Jumat', 'Sabtu' }
P.HARI3 = { 'Min', 'Sen', 'Sel', 'Rab', 'Kam', 'Jum', 'Sab' }
P.BULAN = { 'Januari', 'Februari', 'Maret', 'April', 'Mei', 'Juni',
            'Juli', 'Agustus', 'September', 'Oktober', 'November', 'Desember' }
P.BLN = { 'Jan', 'Feb', 'Mar', 'Apr', 'Mei', 'Jun',
          'Jul', 'Agu', 'Sep', 'Okt', 'Nov', 'Des' }

P.KUTIPAN = {
  'Sedikit-sedikit, lama-lama menjadi bukit.',
  'Kerja pelan-pelan, yang penting selesai.',
  'Meja rapi, pikiran ringan.',
  'Istirahat sebentar juga bagian dari kerja.',
  'Satu tugas kecil hari ini lebih baik dari sepuluh rencana.',
  'Jangan lupa minum air.',
  'Tarik napas. Kamu sudah sampai sejauh ini.',
  'Hari yang tenang juga hari yang produktif.',
}

local seq = 0

function P.trim(s)
  return (tostring(s or ''):gsub('^%s+', ''):gsub('%s+$', ''))
end

function P.clean(s, limit)
  local v = P.trim(s)
  v = v:gsub('[%c]+', ' ')
  v = v:gsub('%s+', ' ')
  if limit and #v > limit then v = v:sub(1, limit) end
  return v
end

-- Teks aman untuk meter String dan bang Rainmeter.
function P.safe(v)
  local s = tostring(v or '')
  s = s:gsub('[\r\n]+', ' ')
  s = s:gsub('"', "'")
  s = s:gsub('%[', '('):gsub('%]', ')')
  s = s:gsub('#', '')
  return s
end

function P.pathSafe(v)
  local s = tostring(v or '')
  s = s:gsub('[\r\n]+', ' ')
  s = s:gsub('"', '')
  return P.trim(s)
end

function P.newId()
  seq = seq + 1
  return tostring(os.time()) .. '-' .. tostring(seq) .. '-' ..
    tostring(math.random(100, 999))
end

function P.pad(n)
  return string.format('%02d', tonumber(n) or 0)
end

function P.todayKey()
  return os.date('%Y-%m-%d')
end

function P.addDays(offset)
  local t = os.date('*t')
  local ts = os.time({ year = t.year, month = t.month, day = t.day + (offset or 0), hour = 12 })
  return os.date('%Y-%m-%d', ts)
end

function P.keyParts(key)
  local y, m, d = tostring(key or ''):match('^(%d%d%d%d)%-(%d%d)%-(%d%d)$')
  if not y then return nil end
  return { year = tonumber(y), month = tonumber(m), day = tonumber(d) }
end

function P.validKey(key)
  local d = P.keyParts(key)
  if not d then return false end
  local ok, t = pcall(os.time, { year = d.year, month = d.month, day = d.day, hour = 12 })
  if not ok then return false end
  local back = os.date('%Y-%m-%d', t)
  return back == key
end

function P.validTime(v)
  local h, m = tostring(v or ''):match('^(%d%d):(%d%d)$')
  if not h then return false end
  h, m = tonumber(h), tonumber(m)
  return h >= 0 and h <= 23 and m >= 0 and m <= 59
end

function P.dayLabel(key)
  local today = P.todayKey()
  if key == today then return 'Hari ini' end
  if key == P.addDays(1) then return 'Besok' end
  local d = P.keyParts(key)
  if not d then return key end
  local ts = os.time({ year = d.year, month = d.month, day = d.day, hour = 12 })
  local wd = tonumber(os.date('%w', ts)) + 1
  return P.HARI3[wd] .. ', ' .. d.day .. ' ' .. P.BLN[d.month]
end

function P.eventPast(ev)
  if not ev or not P.validKey(ev.date) or not P.validTime(ev.time) then return false end
  local d = P.keyParts(ev.date)
  local h, m = ev.time:match('^(%d%d):(%d%d)$')
  local ts = os.time({ year = d.year, month = d.month, day = d.day,
                       hour = tonumber(h), min = tonumber(m) })
  return ts < os.time()
end

function P.fileName(path)
  local s = tostring(path or ''):gsub('[/\\]+$', '')
  if s == '' then return '' end
  local name = s:match('([^/\\]+)$')
  return name or s
end

-- Nama tampilan tanpa ekstensi, dipakai untuk pintasan aplikasi.
function P.displayName(path)
  local name = P.fileName(path)
  local base = name:match('^(.*)%.[^%.]+$')
  if base and base ~= '' then return base end
  return name
end

-- Potong teks panjang dengan elipsis agar pas di kartu kecil.
function P.elide(text, limit)
  local s = tostring(text or '')
  local n = tonumber(limit) or 20
  if #s <= n then return s end
  if n <= 3 then return s:sub(1, n) end
  return s:sub(1, n - 3) .. '...'
end

function P.fileExt(path)
  local name = P.fileName(path)
  local ext = name:match('%.([%w]+)$')
  return ext and ext:lower() or ''
end

function P.fileIcon(path)
  local ext = P.fileExt(path)
  if ext == '' then return 'kosong' end
  if ext:match('^docx?$') or ext == 'odt' or ext == 'rtf' then return 'doc' end
  if ext:match('^xlsx?$') or ext == 'csv' or ext == 'ods' then return 'xls' end
  if ext:match('^pptx?$') or ext == 'odp' then return 'ppt' end
  if ext == 'pdf' then return 'pdf' end
  if ext == 'txt' or ext == 'md' or ext == 'log' then return 'txt' end
  if ext == 'png' or ext == 'jpg' or ext == 'jpeg' or ext == 'gif' or
     ext == 'webp' or ext == 'bmp' or ext == 'svg' then return 'img' end
  if ext == 'lua' or ext == 'py' or ext == 'js' or ext == 'ts' or
     ext == 'html' or ext == 'css' or ext == 'json' or ext == 'xml' or
     ext == 'ps1' or ext == 'bat' or ext == 'cmd' then return 'kode' end
  return 'lain'
end

function P.fileKind(path)
  local ext = P.fileExt(path)
  if ext == '' then return 'berkas' end
  return ext:upper()
end

function P.appIcon(path, name)
  local s = (tostring(path or '') .. ' ' .. tostring(name or '')):lower()
  if s:match('https?://') or s:match('browser') or s:match('chrome') or
     s:match('firefox') or s:match('msedge') or s:match('opera') then
    return 'browser'
  end
  if s:match('explorer') then return 'berkas' end
  if s:match('notepad') or s:match('word') or s:match('catatan') then return 'catatan' end
  if s:match('ms%-settings') or s:match('control') or s:match('pengaturan') then return 'pengaturan' end
  if s:match('spotify') or s:match('music') or s:match('musik') or
     s:match('%.mp3') or s:match('%.wav') or s:match('%.flac') then
    return 'musik'
  end
  return 'lain'
end

function P.folderLabel(path, fallback)
  local name = P.fileName(path)
  if name ~= '' then return name end
  return fallback or 'Pilih folder'
end

local function joinPath(a, b)
  if a == nil or a == '' then return '' end
  return a:gsub('[/\\]+$', '') .. '\\' .. b
end

local function defaultFolders()
  local home = os.getenv('USERPROFILE') or ''
  return {
    { path = joinPath(home, 'Documents'), nama = 'Dokumen' },
    { path = joinPath(home, 'Downloads'), nama = 'Unduhan' },
    { path = joinPath(home, 'Pictures'), nama = 'Gambar' },
    { path = joinPath(home, 'Music'), nama = 'Musik' },
  }
end

local function defaultApps()
  return {
    { path = 'https://www.google.com', nama = 'Browser', ikon = 'browser' },
    { path = 'explorer.exe', nama = 'Berkas', ikon = 'berkas' },
    { path = 'notepad.exe', nama = 'Catatan', ikon = 'catatan' },
    { path = 'ms-settings:', nama = 'Pengaturan', ikon = 'pengaturan' },
  }
end

local function defaultFiles()
  local t = {}
  for i = 1, 4 do t[i] = { path = '', nama = '' } end
  return t
end

function P.seed()
  local today = P.todayKey()
  return {
    version = 2,
    rev = 0,
    nama = 'Latief',
    kutipan = P.KUTIPAN[1],
    akuarium_nama = 'akuarium',
    catatan_index = 1,
    catatan = {
      'Rapat kecil jam 4 sore. Bawa catatan dan kopi.',
      '',
      '',
      '',
    },
    tugas = {
      { judul = 'Rapikan meja dan seduh kopi', selesai = true },
      { judul = 'Balas tiga email penting', selesai = false },
      { judul = 'Tulis rencana minggu ini', selesai = false },
      { judul = 'Jalan sebentar, tarik napas', selesai = false },
    },
    acara = {
      { id = P.newId(), date = P.addDays(1), time = '09:00', judul = 'Pengarahan mingguan' },
      { id = P.newId(), date = P.addDays(2), time = '14:30', judul = 'Kirim laporan bulanan' },
      { id = P.newId(), date = P.addDays(4), time = '10:00', judul = 'Belanja bahan kopi' },
    },
    berkas = defaultFiles(),
    folder = defaultFolders(),
    aplikasi = defaultApps(),
    setelan = {
      latar = 'auto',
      lampu = 'auto',
      akuarium = true,
      monitor = 0,
    },
    timer = {
      fokus = 25,
      left = 25 * 60,
      run = false,
      endAt = 0,
    },
    _today = today,
  }
end

local function validLatar(v)
  return v == 'auto' or v == 'pagi' or v == 'siang' or v == 'sore' or v == 'malam'
end

local function validLampu(v)
  return v == 'auto' or v == 'nyala' or v == 'mati'
end

function P.normalize(d)
  d = type(d) == 'table' and d or {}
  d.version = 2
  if type(d.nama) ~= 'string' then d.nama = 'Latief' end
  d.nama = P.clean(d.nama, 24)
  if type(d.kutipan) ~= 'string' or P.trim(d.kutipan) == '' then
    d.kutipan = P.KUTIPAN[1]
  end
  d.kutipan = P.clean(d.kutipan, 140)
  if type(d.akuarium_nama) ~= 'string' or P.trim(d.akuarium_nama) == '' then
    d.akuarium_nama = 'akuarium'
  end
  d.akuarium_nama = P.clean(d.akuarium_nama, 18)
  if d.akuarium_nama == '' then d.akuarium_nama = 'akuarium' end

  d.tugas = type(d.tugas) == 'table' and d.tugas or {}
  local tugas = {}
  for _, t in ipairs(d.tugas) do
    if type(t) == 'table' then
      local judul = P.clean(t.judul, 90)
      if judul ~= '' then
        tugas[#tugas + 1] = { judul = judul, selesai = t.selesai == true }
      end
    end
  end
  while #tugas > 5 do table.remove(tugas) end
  d.tugas = tugas

  d.acara = type(d.acara) == 'table' and d.acara or {}
  local acara = {}
  for _, e in ipairs(d.acara) do
    if type(e) == 'table' and P.validKey(e.date) and P.validTime(e.time) then
      local judul = P.clean(e.judul, 90)
      if judul ~= '' then
        acara[#acara + 1] = {
          id = tostring(e.id or P.newId()),
          date = e.date,
          time = e.time,
          judul = judul,
        }
      end
    end
  end
  while #acara > 60 do table.remove(acara) end
  d.acara = acara

  d.catatan = type(d.catatan) == 'table' and d.catatan or {}
  local catatan = {}
  for i = 1, 4 do
    local c = d.catatan[i]
    catatan[i] = type(c) == 'string' and P.clean(c, 140) or ''
  end
  d.catatan = catatan
  d.catatan_index = 1

  d.berkas = type(d.berkas) == 'table' and d.berkas or {}
  local berkas = {}
  for i = 1, 4 do
    local b = d.berkas[i]
    if type(b) ~= 'table' then b = { path = '', nama = '' } end
    berkas[i] = {
      path = P.pathSafe(b.path),
      nama = P.clean(b.nama, 60),
      ikonfile = tostring(b.ikonfile or ''):match('^[%w%._%-]+$') or '',
    }
  end
  d.berkas = berkas

  local fd = defaultFolders()
  d.folder = type(d.folder) == 'table' and d.folder or {}
  local folder = {}
  for i = 1, 4 do
    local f = d.folder[i]
    if type(f) ~= 'table' then f = fd[i] end
    folder[i] = {
      path = P.pathSafe(f.path),
      nama = P.clean(f.nama, 30),
    }
    if folder[i].nama == '' then folder[i].nama = fd[i].nama end
  end
  d.folder = folder

  local ad = defaultApps()
  d.aplikasi = type(d.aplikasi) == 'table' and d.aplikasi or {}
  local apps = {}
  for i = 1, 4 do
    local a = d.aplikasi[i]
    if type(a) ~= 'table' then a = ad[i] end
    apps[i] = {
      path = P.pathSafe(a.path),
      nama = P.clean(a.nama, 30),
      ikon = tostring(a.ikon or ''),
      ikonfile = tostring(a.ikonfile or ''):match('^[%w%._%-]+$') or '',
    }
    if apps[i].nama == '' then apps[i].nama = ad[i].nama end
    if apps[i].ikon == '' then apps[i].ikon = P.appIcon(apps[i].path, apps[i].nama) end
  end
  d.aplikasi = apps

  d.setelan = type(d.setelan) == 'table' and d.setelan or {}
  if not validLatar(d.setelan.latar) then d.setelan.latar = 'auto' end
  if not validLampu(d.setelan.lampu) then d.setelan.lampu = 'auto' end
  if d.setelan.akuarium == nil then d.setelan.akuarium = true end
  d.setelan.akuarium = d.setelan.akuarium == true
  d.setelan.monitor = math.floor(tonumber(d.setelan.monitor) or 0)
  if d.setelan.monitor < 0 then d.setelan.monitor = 0 end
  if d.setelan.monitor > 16 then d.setelan.monitor = 16 end

  d.timer = type(d.timer) == 'table' and d.timer or {}
  d.timer.fokus = math.max(5, math.min(180, tonumber(d.timer.fokus) or 25))
  d.timer.left = math.max(0, math.min(180 * 60, tonumber(d.timer.left) or d.timer.fokus * 60))
  d.timer.run = d.timer.run == true
  d.timer.endAt = tonumber(d.timer.endAt) or 0
  if d.timer.run and d.timer.endAt <= os.time() then
    d.timer.run = false
    d.timer.left = 0
    d.timer.endAt = 0
  end

  return d
end

local function serialize(v, depth)
  local t = type(v)
  if t == 'nil' then return 'nil' end
  if t == 'number' or t == 'boolean' then return tostring(v) end
  if t == 'string' then return string.format('%q', v) end
  if t ~= 'table' then return 'nil' end
  local pad = string.rep('  ', depth)
  local pad2 = string.rep('  ', depth + 1)
  local isArray = true
  local max = 0
  for k in pairs(v) do
    if type(k) ~= 'number' or k < 1 or k % 1 ~= 0 then isArray = false; break end
    if k > max then max = k end
  end
  if isArray then
    for i = 1, max do if v[i] == nil then isArray = false; break end end
  end
  if isArray then
    if max == 0 then return '{}' end
    local out = { '{' }
    for i = 1, max do out[#out + 1] = pad2 .. serialize(v[i], depth + 1) .. ',' end
    out[#out + 1] = pad .. '}'
    return table.concat(out, '\n')
  end
  local keys = {}
  for k in pairs(v) do keys[#keys + 1] = k end
  table.sort(keys, function(a, b) return tostring(a) < tostring(b) end)
  if #keys == 0 then return '{}' end
  local out = { '{' }
  for _, k in ipairs(keys) do
    out[#out + 1] = pad2 .. '[' .. string.format('%q', tostring(k)) .. '] = ' ..
      serialize(v[k], depth + 1) .. ','
  end
  out[#out + 1] = pad .. '}'
  return table.concat(out, '\n')
end

function P.save(data)
  data = data or {}
  data.rev = (tonumber(data.rev) or 0) + 1
  local body = '-- Pojok Kerja: data pengguna. Jangan diedit saat Rainmeter berjalan.\nreturn ' ..
    serialize(data, 0) .. '\n'
  local f = io.open(P.dataPath, 'w')
  if not f then return false end
  f:write(body)
  f:close()
  return true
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
  local d = P.normalize(P.seed())
  P.save(d)
  return d
end

function P.reset(preserve)
  local simpan = {}
  if preserve then
    local ok, lama = pcall(dofile, P.dataPath)
    if ok and type(lama) == 'table' then
      simpan.nama = lama.nama
      simpan.setelan = lama.setelan
    end
  end
  os.remove(P.dataPath)
  local d = P.normalize(P.seed())
  if preserve then
    if type(simpan.nama) == 'string' then d.nama = P.clean(simpan.nama, 24) end
    if type(simpan.setelan) == 'table' then
      if validLatar(simpan.setelan.latar) then d.setelan.latar = simpan.setelan.latar end
      if validLampu(simpan.setelan.lampu) then d.setelan.lampu = simpan.setelan.lampu end
      if simpan.setelan.akuarium ~= nil then
        d.setelan.akuarium = simpan.setelan.akuarium == true
      end
    end
  end
  P.save(d)
  return d
end

function P.sortedEvents(d, filterToday)
  local today = P.todayKey()
  local out = {}
  for _, e in ipairs((d and d.acara) or {}) do
    if not filterToday or e.date >= today then
      out[#out + 1] = e
    end
  end
  table.sort(out, function(a, b)
    local ka = tostring(a.date) .. ' ' .. tostring(a.time)
    local kb = tostring(b.date) .. ' ' .. tostring(b.time)
    if ka == kb then return tostring(a.id) < tostring(b.id) end
    return ka < kb
  end)
  return out
end

function P.findEvent(d, id)
  for i, e in ipairs((d and d.acara) or {}) do
    if e.id == id then return e, i end
  end
  return nil, nil
end

return P
