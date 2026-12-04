-- pembaruan_badge.lua - label pembaruan di papan utama
--
-- Setiap papan utama punya satu WebParser yang membaca manifest di
-- https://latiefahmad.github.io/boardland/updates/<id>.txt. Skrip ini
-- membandingkan versi manifest dengan versi skin, menampilkan label
-- kecil di bawah papan, lalu membuka panel bersama Pegboard\Pembaruan.
--
-- Berkas ini hanya memakai ASCII. Data non-ASCII tidak pernah ditulis
-- ke berkas status; panel membaca teks lengkap langsung dari manifest.

local SETTINGS = ''
local STATUS = ''
local ID = ''
local NAMA = ''
local VERSI = ''
local MANIFEST = ''
local AKSEN = ''

local status = {}
local remote = nil
local shown = false
local lastRead = 0
local siap = false

local function siapkan()
  if siap then return end
  SETTINGS = SKIN:GetVariable('SETTINGSPATH', '')
  STATUS = SETTINGS .. 'Pegboard.pembaruan'
  ID = SKIN:GetVariable('PembaruanId', '')
  NAMA = SKIN:GetVariable('PembaruanName', '')
  VERSI = SKIN:GetVariable('PembaruanVersion', '')
  MANIFEST = SKIN:GetVariable('PembaruanManifest', '')
  AKSEN = SKIN:GetVariable('PembaruanAccent', '')
  siap = true
end

local function bacaBerkas(path)
  local f = io.open(path, 'r')
  if not f then return nil end
  local body = f:read('*a')
  f:close()
  return body
end

local function tulisBerkas(path, body)
  local f = io.open(path, 'w')
  if not f then return false end
  f:write(body)
  f:close()
  return true
end

local function parseBaris(body)
  local t = {}
  if not body then return t end
  body = body:gsub('\r\n', '\n'):gsub('\r', '\n')
  for baris in body:gmatch('[^\n]+') do
    local k, v = baris:match('^%s*([%w_]+)%s*=%s*(.-)%s*$')
    if k then t[k] = v end
  end
  return t
end

local function bacaStatus()
  return parseBaris(bacaBerkas(STATUS))
end

local function satuBaris(value)
  value = tostring(value or '')
  value = value:gsub('[\r\n]+', ' ')
  value = value:gsub('%s+$', '')
  return value
end

local function tulisStatus(t)
  local keys = {
    'id', 'name', 'version', 'manifest', 'accent', 'checked',
    'remote_version', 'remote_url', 'remote_sha256', 'remote_size',
    'remote_notes', 'dismissed',
    'screen_x', 'screen_y', 'screen_w', 'screen_h',
  }
  local out = {}
  for _, k in ipairs(keys) do
    local v = t[k]
    if v ~= nil and tostring(v) ~= '' then
      out[#out + 1] = k .. '=' .. satuBaris(v)
    end
  end
  return tulisBerkas(STATUS, table.concat(out, '\n') .. '\n')
end

local function versi(value)
  local t = {}
  for n in tostring(value or ''):gmatch('%d+') do
    t[#t + 1] = tonumber(n)
  end
  return t
end

local function lebihBaru(a, b)
  local x, y = versi(a), versi(b)
  if #x == 0 or #y == 0 then return false end
  for i = 1, math.max(#x, #y) do
    local p = x[i] or 0
    local q = y[i] or 0
    if p > q then return true end
    if p < q then return false end
  end
  return false
end

local function tampil(ya, version)
  if ya then
    SKIN:Bang('!SetOption', 'MeterPembaruanTeks', 'Text',
      'Pembaruan ' .. tostring(version or '') .. '  |  klik')
    SKIN:Bang('!UpdateMeter', 'MeterPembaruanTeks')
  end
  if ya ~= shown then
    SKIN:Bang(ya and '!ShowMeterGroup' or '!HideMeterGroup', 'PembaruanBadge')
    SKIN:Bang('!UpdateMeterGroup', 'PembaruanBadge')
    shown = ya
  end
  SKIN:Bang('!Redraw')
end

function Initialize()
  siapkan()
  status = bacaStatus()
  shown = false
  lastRead = 0
  SKIN:Bang('!HideMeterGroup', 'PembaruanBadge')
  SKIN:Bang('!UpdateMeterGroup', 'PembaruanBadge')
end

function CekSelesai()
  siapkan()
  local measure = SKIN:GetMeasure('MeasurePembaruanManifest')
  local body = measure and measure:GetStringValue() or ''
  local m = parseBaris(body)
  remote = nil
  if not m.version or not m.url or not m.sha256 then
    tampil(false)
    return
  end
  if #m.sha256 ~= 64 or not m.sha256:match('^[0-9a-fA-F]+$') then
    tampil(false)
    return
  end
  remote = m
  status = bacaStatus()
  status.id = ID
  status.name = NAMA
  status.version = VERSI
  status.manifest = MANIFEST
  status.accent = AKSEN
  status.remote_version = m.version
  status.remote_url = m.url
  status.remote_sha256 = m.sha256
  status.remote_size = m.size or ''
  status.remote_notes = m.notes or ''
  status.checked = os.time()
  status.screen_x = SKIN:GetVariable('SCREENAREAX', '')
  status.screen_y = SKIN:GetVariable('SCREENAREAY', '')
  status.screen_w = SKIN:GetVariable('SCREENAREAWIDTH', '')
  status.screen_h = SKIN:GetVariable('SCREENAREAHEIGHT', '')
  tulisStatus(status)
  if lebihBaru(m.version, VERSI) and m.version ~= (status.dismissed or '') then
    tampil(true, m.version)
  else
    tampil(false)
  end
end

function CekGagal()
  -- Biarkan label yang sudah tampil. Pemeriksaan berikutnya akan
  -- mencoba lagi tanpa menampilkan pesan error ke pengguna.
end

function Buka()
  siapkan()
  if not remote then return end
  status = bacaStatus()
  status.id = ID
  status.name = NAMA
  status.version = VERSI
  status.manifest = MANIFEST
  status.accent = AKSEN
  status.remote_version = remote.version
  status.remote_url = remote.url
  status.remote_sha256 = remote.sha256
  status.remote_size = remote.size or ''
  status.remote_notes = remote.notes or ''
  status.checked = os.time()
  status.screen_x = SKIN:GetVariable('SCREENAREAX', '')
  status.screen_y = SKIN:GetVariable('SCREENAREAY', '')
  status.screen_w = SKIN:GetVariable('SCREENAREAWIDTH', '')
  status.screen_h = SKIN:GetVariable('SCREENAREAHEIGHT', '')
  tulisStatus(status)
  SKIN:Bang('!ActivateConfig', 'Pegboard\\Pembaruan', 'Pembaruan.ini')
end

function Update()
  siapkan()
  local now = os.time()
  if now - lastRead < 5 then return end
  lastRead = now
  if not shown or not remote then return end
  status = bacaStatus()
  if status.dismissed == remote.version or not lebihBaru(remote.version, VERSI) then
    tampil(false)
  end
end
