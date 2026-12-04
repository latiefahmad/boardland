-- foto.lua - panel atur foto polaroid Papan Kerja
local P
local layar

local slot = 1
local busy, busyUntil = false, 0
local statusUntil = 0
local deleteArmed, deleteUntil = false, 0
local lastImg = nil
local lastMonitor = 0
local lastSignature = ''

local INK = '42,29,20,255'
local WHITE = '255,250,240,255'
local MUTE = '122,106,92,255'
local RED = '224,67,58,255'
local YELLOW = '255,216,74,255'
local BOARD = 'PapanKerja'

local function setText(meter, text)
  SKIN:Bang('!SetOption', meter, 'Text', P.safe(text))
  SKIN:Bang('!UpdateMeter', meter)
  SKIN:Bang('!Redraw')
end

local function setOpt(meter, opt, value)
  SKIN:Bang('!SetOption', meter, opt, tostring(value))
  SKIN:Bang('!UpdateMeter', meter)
  SKIN:Bang('!Redraw')
end

local function setImage(meter, name)
  SKIN:Bang('!SetOption', meter, 'ImageName', name)
  SKIN:Bang('!UpdateMeter', meter)
  SKIN:Bang('!Redraw')
end

local function buttonShape(w, h, fill)
  return 'Rectangle 0,0,' .. w .. ',' .. h .. ',10 | Fill Color ' .. fill ..
    ' | StrokeWidth 3 | Stroke Color ' .. INK
end

local function status(msg, seconds, errorColor)
  setText('MeterStatus', msg)
  setOpt('MeterStatus', 'FontColor', errorColor and RED or MUTE)
  statusUntil = os.time() + (seconds or 3)
end

local function updateTabs()
  for i = 1, 3 do
    local fill = (i == slot) and YELLOW or WHITE
    setOpt('MeterTab' .. i .. 'Bg', 'Shape',
      'Rectangle 0,0,32,32,8 | Fill Color ' .. fill ..
      ' | StrokeWidth 2.4 | Stroke Color ' .. INK)
  end
end

local function loadSlot(n)
  slot = math.max(1, math.min(3, tonumber(n) or 1))
  local path, st = P.photoPath(slot)
  if path then
    setImage('MeterPreview', path)
    setOpt('MeterPreview', 'Hidden', '0')
    setOpt('MeterPreviewEmpty', 'Hidden', '1')
    setText('MeterZoomText', math.floor((tonumber(st.zoom) or 1) * 100 + 0.5) .. '%')
    lastImg = path
  else
    setImage('MeterPreview', 'kosong.png')
    setOpt('MeterPreview', 'Hidden', '1')
    setOpt('MeterPreviewEmpty', 'Hidden', '0')
    setText('MeterZoomText', '-')
    lastImg = nil
  end
  setText('MeterSub', 'polaroid ' .. slot .. ' dari 3')
  updateTabs()
end

local function boardPhoto(i)
  local meter = 'MeterFoto' .. i
  local name = P.photoPath(i)
  if name then
    SKIN:Bang('!SetOption', meter, 'ImageName', name, BOARD)
    SKIN:Bang('!SetOption', meter, 'Hidden', '0', BOARD)
  else
    SKIN:Bang('!SetOption', meter, 'ImageName', 'kosong.png', BOARD)
    SKIN:Bang('!SetOption', meter, 'Hidden', '1', BOARD)
  end
  SKIN:Bang('!UpdateMeter', meter, BOARD)
end

local function refreshBoard()
  for i = 1, 3 do boardPhoto(i) end
  SKIN:Bang('!Redraw', BOARD)
end

local function revertDelete()
  deleteArmed = false
  setText('MeterHapusText', 'Hapus')
  setOpt('MeterHapusText', 'FontColor', INK)
  setOpt('MeterHapusBg', 'Shape', buttonShape(100, 42, YELLOW))
end

local function run(action)
  if busy then
    status('Tunggu sebentar...', 1)
    return
  end
  if action ~= 'pilih' and action ~= 'hapus' then
    local path = P.photoPath(slot)
    if not path then
      status('Pilih foto dulu.', 3, true)
      return
    end
  end
  if action == 'hapus' and not P.photoPath(slot) then
    status('Belum ada foto untuk dihapus.', 3, true)
    return
  end
  if not P.photoCommand(slot, action) then
    status('Folder foto belum siap.', 3, true)
    return
  end
  busy = true
  busyUntil = os.time() + (action == 'pilih' and 600 or 90)
  SKIN:Bang('!CommandMeasure', 'MeasureFoto', 'Run')
  if action == 'pilih' then
    status('Pilih foto di jendela yang terbuka...', 8)
  elseif action == 'hapus' then
    status('Menghapus foto...', 8)
  else
    status('Memproses foto...', 8)
  end
end

function Initialize()
  layar = dofile(SKIN:GetVariable('@') .. 'Lua\\layar.lua')
  P = dofile(SKIN:GetVariable('@') .. 'Lua\\papan.lua')
  lastMonitor = layar.savedMonitor() or 0
  lastSignature = layar.signature()
  layar.applyCentered(536, 416, lastMonitor)
  SKIN:Bang('!CommandMeasure', 'MeasureFotoDir', 'Run')
  slot = P.photoPanelSlot()
  loadSlot(slot)
end

function Update()
  local mon = layar.savedMonitor()
  local sig = layar.signature()
  if (mon and mon ~= lastMonitor) or sig ~= lastSignature then
    if mon then lastMonitor = mon end
    lastSignature = sig
    layar.applyCentered(536, 416, lastMonitor)
  end
  local now = os.time()
  if busy and now > busyUntil then
    busy = false
    status('Proses foto terlalu lama. Coba lagi.', 4, true)
  end
  if deleteArmed and now > deleteUntil then revertDelete() end
  if statusUntil > 0 and now >= statusUntil then
    setText('MeterStatus', '')
    statusUntil = 0
  end
  local want = P.photoPanelSlot()
  if want ~= slot and not busy then
    loadSlot(want)
  elseif not busy then
    local path = P.photoPath(slot)
    if path ~= lastImg then loadSlot(slot) end
  end
end

function PilihSlot(n)
  if busy then
    status('Tunggu proses foto selesai.', 2)
    return
  end
  n = math.max(1, math.min(3, tonumber(n) or 1))
  P.setPhotoPanel(n)
  loadSlot(n)
  status('', 0)
end

function Geser(arah)
  run(tostring(arah or ''))
end

function ZoomIn()
  run('zoomin')
end

function ZoomOut()
  run('zoomout')
end

function Tengah()
  run('tengah')
end

function PilihFoto()
  run('pilih')
end

function HapusFoto()
  if busy then
    status('Tunggu proses foto selesai.', 2)
    return
  end
  if not P.photoPath(slot) then
    status('Belum ada foto untuk dihapus.', 3, true)
    return
  end
  if deleteArmed and os.time() <= deleteUntil then
    deleteArmed = false
    revertDelete()
    run('hapus')
    return
  end
  deleteArmed = true
  deleteUntil = os.time() + 4
  setText('MeterHapusText', 'Yakin?')
  setOpt('MeterHapusText', 'FontColor', WHITE)
  setOpt('MeterHapusBg', 'Shape', buttonShape(100, 42, RED))
  status('Klik sekali lagi untuk menghapus foto.', 4)
end

function FotoSelesai()
  busy = false
  local res = P.photoResult()
  if not res then
    status('Foto gagal diproses. Coba lagi.', 4, true)
    return
  end
  if res.ok ~= '1' then
    if res.err and res.err ~= '' then
      status(res.err, 4, true)
    else
      status('Tidak ada foto yang dipilih.', 3)
    end
    return
  end
  refreshBoard()
  loadSlot(slot)
  if res.action == 'hapus' then
    status('Foto dihapus. Ilustrasi awal kembali.', 3)
  elseif res.action == 'pilih' then
    status('Foto dipasang. Atur posisinya dengan panah.', 4)
  elseif res.action == 'zoomin' or res.action == 'zoomout' then
    status('Zoom ' .. (res.zoom or '100') .. '%.', 2)
  else
    status('Posisi foto disimpan.', 2)
  end
end

function Tutup()
  SKIN:Bang('!DeactivateConfig', SKIN:GetVariable('CURRENTCONFIG'))
end
