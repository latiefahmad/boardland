-- pembaruan.lua - panel pembaruan bersama BoardLand
--
-- Panel ini dibuka oleh badge di papan utama atau oleh tautan
-- "periksa pembaruan" di panel pengaturan. Semua data identitas skin
-- dibaca dari berkas status di %APPDATA%\Rainmeter, lalu manifest
-- diunduh ulang agar panel selalu memakai informasi terbaru.
--
-- Berkas ini sengaja hanya memakai ASCII agar aman dibaca Rainmeter
-- tanpa perlu konversi UTF-16. Teks dari manifest dibatasi pada
-- karakter ASCII oleh tools/build_site.py.

local SETTINGS = ''
local STATUS = ''
local REQUEST = ''
local RESULT = ''
local PS1 = ''

local status = {}
local remote = nil
local sibuk = false
local mulaiUnduh = 0
local tutupPada = 0
local siap = false

local function siapkan()
  if siap then return end
  SETTINGS = SKIN:GetVariable('SETTINGSPATH', '')
  STATUS = SETTINGS .. 'Pegboard.pembaruan'
  REQUEST = SETTINGS .. 'Pegboard.unduh.txt'
  RESULT = SETTINGS .. 'Pegboard.unduh.hasil.txt'
  PS1 = SKIN:GetVariable('CURRENTPATH', '') .. 'UnduhPembaruan.ps1'
  siap = true
end

local function angka(value, fallback)
  local n = tonumber(value)
  if not n then return fallback end
  return n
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

local function ukuran(n)
  n = tonumber(n)
  if not n or n <= 0 then return '' end
  if n >= 1024 * 1024 then
    return string.format('%.1f MB', n / 1024 / 1024)
  end
  return string.format('%d KB', math.floor(n / 1024 + 0.5))
end

local function set(meter, option, value)
  value = tostring(value or '')
  SKIN:Bang('!SetOption', meter, option, value)
  SKIN:Bang('!UpdateMeter', meter)
end

local function tampil(meter, ya)
  SKIN:Bang(ya and '!ShowMeter' or '!HideMeter', meter)
  SKIN:Bang('!UpdateMeter', meter)
end

local function sembunyikanTombol()
  for _, meter in ipairs({
    'MeterUnduhBg', 'MeterUnduhText', 'MeterUnduhHit',
    'MeterNantiBg', 'MeterNantiText', 'MeterNantiHit',
  }) do
    tampil(meter, false)
  end
end

local function pakaiAksen(warna)
  local r, g, b = tostring(warna or ''):match('^(%d+),(%d+),(%d+)')
  if not r then r, g, b = '124', '92', '224' end
  local c = r .. ',' .. g .. ',' .. b
  set('MeterAksen', 'Shape',
    'Rectangle 0,0,462,7,3 | Fill Color ' .. c .. ',255 | StrokeWidth 0')
  set('MeterJudulBaru', 'FontColor', c .. ',255')
  set('MeterUnduhBg', 'Shape',
    'Rectangle 0,0,250,48,12 | Fill Color ' .. c ..
    ',255 | StrokeWidth 3 | Stroke Color 42,29,20,255')
  set('MeterNantiBg', 'Shape',
    'Rectangle 0,0,134,48,12 | Fill Color 255,250,240,0 | StrokeWidth 2 | ' ..
    'Stroke Color ' .. c .. ',255')
  set('MeterNantiText', 'FontColor', c .. ',255')
end

local function aturPosisi()
  local w, h = 476, 530
  local sx = angka(status.screen_x, 0)
  local sy = angka(status.screen_y, 0)
  local sw = angka(status.screen_w, 0)
  local sh = angka(status.screen_h, 0)
  if sw <= 0 or sh <= 0 then
    sx = angka(SKIN:GetVariable('WORKAREAX', '0'), 0)
    sy = angka(SKIN:GetVariable('WORKAREAY', '0'), 0)
    sw = angka(SKIN:GetVariable('WORKAREAWIDTH', '1920'), 1920)
    sh = angka(SKIN:GetVariable('WORKAREAHEIGHT', '1080'), 1080)
  end
  local x = sx + (sw - w) / 2
  local y = sy + (sh - h) / 2
  SKIN:Bang('!Move', math.floor(x + 0.5), math.floor(y + 0.5))
end

local function tombolUtama(teks, aksi)
  set('MeterUnduhText', 'Text', teks)
  SKIN:Bang('!SetOption', 'MeterUnduhHit', 'LeftMouseUpAction',
    '[!CommandMeasure ScriptPanel "' .. aksi .. '"]')
  SKIN:Bang('!UpdateMeter', 'MeterUnduhHit')
  tampil('MeterUnduhBg', true)
  tampil('MeterUnduhText', true)
  tampil('MeterUnduhHit', true)
end

local function tombolKedua(teks, aksi, ya)
  set('MeterNantiText', 'Text', teks)
  SKIN:Bang('!SetOption', 'MeterNantiHit', 'LeftMouseUpAction',
    '[!CommandMeasure ScriptPanel "' .. aksi .. '"]')
  SKIN:Bang('!UpdateMeter', 'MeterNantiHit')
  tampil('MeterNantiBg', ya)
  tampil('MeterNantiText', ya)
  tampil('MeterNantiHit', ya)
end

local function tampilMemeriksa()
  set('MeterJudulBaru', 'Text', 'Memeriksa pembaruan...')
  set('MeterVersi', 'Text', status.version and ('Kamu memakai ' .. status.version) or '')
  set('MeterPesan', 'Text',
    'BoardLand membaca manifest pembaruan. Hanya beberapa kilobyte, tanpa mengunduh installer.')
  set('MeterCatatan', 'Text', '')
  set('MeterUkuran', 'Text', '')
  sembunyikanTombol()
  SKIN:Bang('!Redraw')
end

local function tampilTersedia(m)
  set('MeterJudulBaru', 'Text', m.version .. ' tersedia')
  set('MeterVersi', 'Text', status.version and ('Kamu memakai ' .. status.version) or '')
  set('MeterPesan', 'Text', m.highlight or 'Versi baru sudah siap diunduh.')
  local info = {}
  local besar = ukuran(m.size)
  if besar ~= '' then info[#info + 1] = 'Paket ' .. besar end
  info[#info + 1] = 'Checksum SHA-256 disertakan'
  set('MeterCatatan', 'Text', table.concat(info, '  |  '))
  set('MeterUkuran', 'Text',
    'Installer diunduh ke folder sementara, diperiksa, lalu dibuka. ' ..
    'Pemasangan tetap kamu putuskan.')
  tombolUtama('Unduh Sekarang', 'Unduh()')
  tombolKedua('Nanti', 'Nanti()', true)
  SKIN:Bang('!Redraw')
end

local function tampilTerbaru(m)
  set('MeterJudulBaru', 'Text', 'Sudah versi terbaru')
  set('MeterVersi', 'Text', 'Kamu memakai ' .. (status.version or m.version or ''))
  set('MeterPesan', 'Text',
    'Tidak ada pembaruan yang lebih baru. Papan ini memakai versi terbaru yang tersedia.')
  set('MeterCatatan', 'Text', 'Pemeriksaan berikutnya berjalan otomatis saat papan dimuat ulang.')
  set('MeterUkuran', 'Text', '')
  tombolUtama('Tutup', 'Tutup()')
  tombolKedua('', '', false)
  SKIN:Bang('!Redraw')
end

local function tampilGagal(pesan)
  set('MeterJudulBaru', 'Text', 'Pemeriksaan gagal')
  set('MeterVersi', 'Text', status.version and ('Kamu memakai ' .. status.version) or '')
  set('MeterPesan', 'Text', (pesan or 'Pembaruan tidak bisa diperiksa.') ..
    ' Periksa koneksi internet, lalu coba lagi.')
  set('MeterCatatan', 'Text', '')
  set('MeterUkuran', 'Text', '')
  tombolUtama('Coba lagi', 'Mulai()')
  tombolKedua('Tutup', 'Tutup()', true)
  SKIN:Bang('!Redraw')
end

local function tampilKosong()
  set('MeterJudulBaru', 'Text', 'Belum ada data')
  set('MeterVersi', 'Text', '')
  set('MeterPesan', 'Text',
    'Buka panel ini lewat label pembaruan di papan, atau lewat tautan periksa pembaruan di pengaturan skin.')
  set('MeterCatatan', 'Text', '')
  set('MeterUkuran', 'Text', '')
  tombolUtama('Tutup', 'Tutup()')
  tombolKedua('', '', false)
  SKIN:Bang('!Redraw')
end

function Initialize()
  siapkan()
  status = bacaStatus()
end

function Mulai()
  siapkan()
  status = bacaStatus()
  remote = nil
  sibuk = false
  tutupPada = 0
  pakaiAksen(status.accent)
  set('MeterSub', 'Text', status.name or 'BoardLand')
  aturPosisi()
  if not status.manifest or status.manifest == '' then
    tampilKosong()
    return
  end
  tampilMemeriksa()
  SKIN:Bang('!SetOption', 'MeasureManifest', 'URL', status.manifest)
  SKIN:Bang('!EnableMeasure', 'MeasureManifest')
  SKIN:Bang('!CommandMeasure', 'MeasureManifest', 'Update')
end

function CekSelesai()
  siapkan()
  local measure = SKIN:GetMeasure('MeasureManifest')
  local body = measure and measure:GetStringValue() or ''
  local m = parseBaris(body)
  if not m.version or not m.url or not m.sha256 then
    tampilGagal('Manifest pembaruan tidak bisa dibaca.')
    return
  end
  if #m.sha256 ~= 64 or not m.sha256:match('^[0-9a-fA-F]+$') then
    tampilGagal('Checksum di manifest tidak valid.')
    return
  end
  remote = m
  status.remote_version = m.version
  status.remote_url = m.url
  status.remote_sha256 = m.sha256
  status.remote_size = m.size or ''
  status.remote_notes = m.notes or ''
  status.checked = os.time()
  tulisStatus(status)
  if lebihBaru(m.version, status.version or '') then
    tampilTersedia(m)
  else
    tampilTerbaru(m)
  end
end

function CekGagal()
  siapkan()
  tampilGagal('Manifest pembaruan tidak bisa dihubungi.')
end

local function tampilGagalUnduh(pesan)
  set('MeterJudulBaru', 'Text', 'Unduhan gagal')
  set('MeterVersi', 'Text', status.version and ('Kamu memakai ' .. status.version) or '')
  set('MeterPesan', 'Text', pesan or 'Berkas tidak berhasil diunduh.')
  set('MeterCatatan', 'Text', 'Berkas yang gagal tidak dibuka.')
  set('MeterUkuran', 'Text', '')
  tombolUtama('Coba lagi', 'Unduh()')
  tombolKedua('Tutup', 'Tutup()', true)
  SKIN:Bang('!Redraw')
end

local function jalankanUnduh()
  local cek = io.open(PS1, 'r')
  if not cek then
    sibuk = false
    tampilGagalUnduh('Skrip pengunduh tidak ditemukan di folder panel.')
    return
  end
  cek:close()
  local function kutip(path)
    return '"' .. path .. '"'
  end
  local cmd = 'start "" /B powershell.exe -NoProfile -WindowStyle Hidden ' ..
    '-ExecutionPolicy Bypass -File ' .. kutip(PS1) ..
    ' -Permintaan ' .. kutip(REQUEST) ..
    ' -Hasil ' .. kutip(RESULT)
  local ok = os.execute(cmd)
  if ok ~= 0 and ok ~= true then
    sibuk = false
    tampilGagalUnduh('PowerShell tidak bisa dijalankan untuk mengunduh.')
  end
end

local function selesaikanUnduhan()
  local badan = bacaBerkas(RESULT)
  if not badan or badan == '' then return false end
  local hasil = parseBaris(badan)
  if not hasil.ok then return false end
  sibuk = false
  if hasil.ok == '1' then
    set('MeterJudulBaru', 'Text', 'Installer dibuka')
    set('MeterVersi', 'Text', status.version and ('Kamu memakai ' .. status.version) or '')
    set('MeterPesan', 'Text',
      'Selesaikan pemasangan di jendela Rainmeter. Data dan pengaturanmu tidak dihapus.')
    set('MeterCatatan', 'Text', hasil.path or '')
    set('MeterUkuran', 'Text', 'Setelah Install, skin versi baru dimuat ulang.')
    tombolUtama('Tutup', 'Tutup()')
    tombolKedua('', '', false)
    SKIN:Bang('!ZPos', '0')
    tutupPada = os.time() + 4
  else
    tampilGagalUnduh(hasil.message or 'Berkas tidak berhasil diunduh.')
    return true
  end
  SKIN:Bang('!Redraw')
  return true
end

function Unduh()
  siapkan()
  if sibuk or not remote then return end
  local url = tostring(remote.url or '')
  local sha = tostring(remote.sha256 or ''):lower()
  if not url:match('^https://github%.com/latiefahmad/boardland/releases/download/') then
    tampilGagal('Alamat unduhan di manifest tidak dikenal.')
    return
  end
  if #sha ~= 64 or not sha:match('^[0-9a-f]+$') then
    tampilGagal('Checksum di manifest tidak valid.')
    return
  end
  local id = tostring(status.id or 'pegboard'):gsub('[^%w%-%_]', '')
  local v = tostring(remote.version or 'baru'):gsub('[^%w%._%-]', '')
  local nama = url:match('/([%w%._%-]+%.rmskin)$')
  if not nama or #nama > 96 then
    nama = id .. '_' .. v .. '.rmskin'
  end
  local badan = table.concat({
    'url=' .. url,
    'sha256=' .. sha,
    'size=' .. tostring(remote.size or ''),
    'file=' .. nama,
  }, '\n') .. '\n'
  if not tulisBerkas(REQUEST, badan) then
    tampilGagal('Berkas permintaan unduhan tidak bisa ditulis.')
    return
  end
  os.remove(RESULT)
  sibuk = true
  tutupPada = 0
  mulaiUnduh = os.time()
  set('MeterJudulBaru', 'Text', 'Mengunduh ' .. remote.version)
  set('MeterVersi', 'Text', status.version and ('Kamu memakai ' .. status.version) or '')
  set('MeterPesan', 'Text',
    'Berkas diunduh dari GitHub Releases, lalu dicocokkan dengan SHA-256 dari manifest.')
  set('MeterCatatan', 'Text', 'Jangan tutup panel ini sampai unduhan selesai.')
  set('MeterUkuran', 'Text', '')
  sembunyikanTombol()
  SKIN:Bang('!Redraw')
  jalankanUnduh()
end

function Update()
  siapkan()
  if tutupPada > 0 and os.time() >= tutupPada then
    tutupPada = 0
    Tutup()
    return
  end
  if not sibuk then return end
  if selesaikanUnduhan() then return end
  if os.time() - mulaiUnduh > 180 then
    sibuk = false
    tampilGagalUnduh('Unduhan melebihi batas waktu. Coba lagi saat koneksi stabil.')
  end
end

function Nanti()
  siapkan()
  if remote and remote.version then
    status.dismissed = remote.version
    tulisStatus(status)
  end
  Tutup()
end

function Tutup()
  siapkan()
  SKIN:Bang('!DeactivateConfig', 'Pegboard\\Pembaruan')
end
