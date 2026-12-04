-- papan.lua
-- Lapisan data bersama untuk BluePastel.
-- Data disimpan sebagai berkas Lua di folder pengaturan Rainmeter agar tidak
-- tertimpa saat skin diperbarui.

local P = {}

local SETTINGS = SKIN:GetVariable('SETTINGSPATH', '')
P.dataPath = SETTINGS .. 'BluePastel.data.lua'

local HARI = { 'Minggu', 'Senin', 'Selasa', 'Rabu', 'Kamis', 'Jumat', 'Sabtu' }
local BULAN = { 'Januari', 'Februari', 'Maret', 'April', 'Mei', 'Juni',
                'Juli', 'Agustus', 'September', 'Oktober', 'November', 'Desember' }
local BLN = { 'Jan', 'Feb', 'Mar', 'Apr', 'Mei', 'Jun',
              'Jul', 'Agu', 'Sep', 'Okt', 'Nov', 'Des' }

P.HARI = HARI
P.BULAN = BULAN
P.BLN = BLN

P.PETS = {
  kucing = true, rubah = true, bebek = true, capybara = true,
  ayam = true, hamster = true, domba = true,
}
P.PET_LABELS = {
  kucing = 'Calico', rubah = 'Kitsune', bebek = 'Bebek',
  capybara = 'Capybara', ayam = 'Ayam', hamster = 'Hamster', domba = 'Domba',
}

-- Kata-kata contoh. Data lama yang masih memakai ayat bawaan diganti
-- sekali saat dimuat supaya judul baru langsung terasa konsisten.
local OLD_VERSE_TEXT = 'TUHAN adalah gembalaku, takkan kekurangan aku.'
local OLD_VERSE_REF = 'Mazmur 23:1'
local NEW_VERSE_TEXT = 'Hal-hal besar dimulai dari langkah kecil yang dikerjakan hari ini.'

-- Empat kebiasaan self-care. Nama bisa diubah pengguna dari papan.
local DEFAULT_HABITS = { 'Mandi Pagi', 'Gym / Lari', 'Makan Siang', 'Tidur Cukup' }

P.NOTE_COLORS = {
  { 255, 240, 184 }, -- kuning
  { 232, 223, 255 }, -- lavender
  { 221, 240, 255 }, -- biru
  { 255, 225, 236 }, -- pink
}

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

function P.fullDate(k)
  local d = P.parse(k)
  if not d then return '' end
  local w = os.time({ year = d.year, month = d.month, day = d.day, hour = 12 })
  return HARI[tonumber(os.date('%w', w)) + 1] .. ', ' .. d.day .. ' ' ..
    BULAN[d.month] .. ' ' .. d.year
end

-- Teks aman untuk String meter / bang Rainmeter.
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

-- Nama orang dan label pendek selalu diawali huruf besar.
function P.titleCase(v)
  local s = P.trim(v)
  s = s:gsub('%S+', function(w)
    w = w:gsub('^(%a)', function(c) return c:upper() end)
    w = w:gsub("([%-/'])(%a)", function(sep, c) return sep .. c:upper() end)
    return w
  end)
  return s
end

function P.greetOf(data)
  local g = (data and data.greet) or {}
  return {
    name = P.titleCase(g.name or 'Latief'),
    mode = g.mode or 'auto',
    custom = P.titleCase(g.custom or 'Halo'),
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
  elseif mode == 'sore' then
    text = 'Selamat Sore'
  elseif mode == 'malam' then
    text = 'Selamat Malam'
  else
    if h >= 4 and h < 11 then
      text = 'Selamat Pagi'
    elseif h >= 11 and h < 15 then
      text = 'Selamat Siang'
    elseif h >= 15 and h < 18 then
      text = 'Selamat Sore'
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
  local body = '-- BluePastel: data pengguna. Jangan diedit saat Rainmeter berjalan.\nreturn '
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
-- perubahan dari panel lain tidak tertimpa data lama.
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
      { id = P.uid(), t = 'Minum kopi', done = false, dd = '' },
      { id = P.uid(), t = 'Belajar Python part 5, 1 jam', done = false, dd = '' },
      { id = P.uid(), t = 'Revisi Mint Academy dari jordon', done = false, dd = '' },
    },
    agenda = {
      { id = P.uid(), d = today, tm = '09:00', t = 'Kirim laporan' },
      { id = P.uid(), d = P.addDays(today, 1), tm = '', t = 'Pengarahan mingguan' },
      { id = P.uid(), d = P.addDays(today, 5), tm = '', t = 'Pelatihan bulanan' },
    },
    notes = {
      { id = P.uid(), slot = 1, t = 'jangan lupa minum air', c = 0, type = 'sticky' },
      { id = P.uid(), slot = 2, t = 'Jangan nyerah sama dunia', c = 1, type = 'sticky' },
    },
    verse = {
      text = NEW_VERSE_TEXT,
      ref = '',
      history = {},
    },
    water = { [today] = 0 },
    habits = { [today] = { h1 = false, h2 = false, h3 = false, h4 = false } },
    habitNames = { DEFAULT_HABITS[1], DEFAULT_HABITS[2], DEFAULT_HABITS[3], DEFAULT_HABITS[4] },
    pomo = {},
    fsec = {},
    tdone = {},
    greet = { name = 'Latief', mode = 'auto', custom = 'Halo' },
    pet = 'kucing',
    monitor = 0,
    focusMin = 25,
    waterGoal = 8,
    selectedDate = today,
    timer = { mode = 'fokus', left = 1500, run = false, endAt = 0 },
    ui = { iconsHidden = false, taskbarAutoHide = false },
  }
  return d
end

local function clamp(n, lo, hi)
  n = tonumber(n) or lo
  if n < lo then return lo end
  if n > hi then return hi end
  return n
end

function P.normalize(d)
  d = d or {}
  d.todos = d.todos or {}
  d.agenda = d.agenda or {}
  d.notes = d.notes or {}
  d.water = d.water or {}
  d.habits = d.habits or {}
  d.pomo = d.pomo or {}
  d.fsec = d.fsec or {}
  d.tdone = d.tdone or {}
  d.verse = d.verse or {}
  d.verse.text = tostring(d.verse.text or '')
  d.verse.ref = tostring(d.verse.ref or '')
  d.verse.history = d.verse.history or {}
  if d.verse.text == OLD_VERSE_TEXT and d.verse.ref == OLD_VERSE_REF then
    d.verse.text = NEW_VERSE_TEXT
    d.verse.ref = ''
  end
  d.greet = P.greetOf(d)
  d.ui = d.ui or {}
  d.pet = P.petOf(d)
  d.monitor = math.floor(tonumber(d.monitor) or 0)
  if d.monitor < 0 then d.monitor = 0 end
  d.focusMin = clamp(d.focusMin or 25, 5, 180)
  d.waterGoal = clamp(d.waterGoal or 8, 1, 12)
  d.selectedDate = d.selectedDate or P.today()
  if not P.parse(d.selectedDate) then d.selectedDate = P.today() end
  d.timer = d.timer or {}
  local mode = d.timer.mode
  if mode ~= 'fokus' and mode ~= 'istirahat' and mode ~= 'panjang' then
    mode = 'fokus'
  end
  d.timer.mode = mode
  d.timer.left = math.max(0, math.floor(tonumber(d.timer.left) or 0))
  d.timer.run = d.timer.run and true or false
  d.timer.endAt = math.max(0, math.floor(tonumber(d.timer.endAt) or 0))

  for i, n in ipairs(d.notes) do
    n.id = n.id or P.uid()
    n.slot = tonumber(n.slot) or i
    n.c = tonumber(n.c) or 0
    n.type = (n.type == 'buku') and 'buku' or 'sticky'
    n.t = tostring(n.t or '')
  end
  for _, t in ipairs(d.todos) do
    t.id = t.id or P.uid()
    t.done = t.done and true or false
    t.t = tostring(t.t or '')
    t.dd = tostring(t.dd or '')
  end
  for _, a in ipairs(d.agenda) do
    a.id = a.id or P.uid()
    a.t = tostring(a.t or '')
    a.tm = tostring(a.tm or '')
    a.d = tostring(a.d or P.today())
  end
  for k, v in pairs(d.water) do
    d.water[k] = clamp(v, 0, 99)
  end
  d.habitNames = d.habitNames or {}
  for i = 1, 4 do
    local nama = P.titleCase(d.habitNames[i] or '')
    if nama == '' then nama = DEFAULT_HABITS[i] end
    d.habitNames[i] = nama
  end
  for k, v in pairs(d.habits) do
    if type(v) ~= 'table' then
      v = {}
      d.habits[k] = v
    end
    -- Data lama memakai kunci mandi/gym/makan. Pindahkan ke h1-h3
    -- supaya kebiasaan keempat bisa ditambahkan tanpa kehilangan data.
    if v.h1 == nil and v.mandi ~= nil then v.h1 = v.mandi end
    if v.h2 == nil and v.gym ~= nil then v.h2 = v.gym end
    if v.h3 == nil and v.makan ~= nil then v.h3 = v.makan end
    v.h1 = v.h1 and true or false
    v.h2 = v.h2 and true or false
    v.h3 = v.h3 and true or false
    v.h4 = v.h4 and true or false
    v.mandi, v.gym, v.makan = nil, nil, nil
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

-- Reset ke data contoh, tetapi pertahankan pilihan monitor, hewan, dan
-- pengaturan desktop supaya tampilan tidak berubah.
function P.resetData()
  local old = P.load()
  local fresh = seed()
  fresh.monitor = old.monitor or 0
  fresh.pet = P.petOf(old)
  fresh.greet = P.greetOf(old)
  fresh.habitNames = old.habitNames or fresh.habitNames
  fresh.ui = old.ui or fresh.ui
  P.save(fresh)
  return fresh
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

return P
