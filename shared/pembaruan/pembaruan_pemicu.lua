-- pembaruan_pemicu.lua - tautan pembaruan di panel pengaturan
--
-- Panel pengaturan tidak perlu WebParser sendiri. Skrip kecil ini
-- menulis identitas skin ke berkas status, lalu membuka panel
-- Panel Pembaruan BoardLand. Panel yang akan memeriksa manifest terbaru.

local SETTINGS = ''
local STATUS = ''
local siap = false

local function siapkan()
  if siap then return end
  SETTINGS = SKIN:GetVariable('SETTINGSPATH', '')
  STATUS = SETTINGS .. 'Pegboard.pembaruan'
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

function Buka()
  siapkan()
  local t = parseBaris(bacaBerkas(STATUS))
  t.id = SKIN:GetVariable('PembaruanId', '')
  t.name = SKIN:GetVariable('PembaruanName', '')
  t.version = SKIN:GetVariable('PembaruanVersion', '')
  t.manifest = SKIN:GetVariable('PembaruanManifest', '')
  t.accent = SKIN:GetVariable('PembaruanAccent', '')
  t.checked = os.time()
  t.screen_x = SKIN:GetVariable('SCREENAREAX', '')
  t.screen_y = SKIN:GetVariable('SCREENAREAY', '')
  t.screen_w = SKIN:GetVariable('SCREENAREAWIDTH', '')
  t.screen_h = SKIN:GetVariable('SCREENAREAHEIGHT', '')
  tulisStatus(t)
  SKIN:Bang('!ActivateConfig', 'Pegboard\\Pembaruan', 'Pembaruan.ini')
end
