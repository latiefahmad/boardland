-- pengaturan_pojok.lua - panel pengaturan Pojok Kerja
--
-- Panel ini membaca dan menulis data yang sama dengan papan utama lewat
-- datapojok.lua. Setiap perubahan langsung disimpan dan papan diminta
-- memuat ulang datanya, tanpa menghentikan timer yang sedang berjalan.

local P
local layar
local D
local inputMeasure
local siap = false
local lastMonitor = nil
local lastSignature = ''
local TASKBAR_STATUS_FILE
local taskbarAuto = false

local INK = '42,29,20,255'
local MUTE = '122,106,92,255'
local CORAL = '217,107,95,255'
local CORAL_D = '176,88,76,255'
local SAGE = '111,139,90,255'
local SAGE_D = '109,137,89,255'
local SAGE_L = '214,226,196,255'
local BUTTER = '245,217,139,255'
local BUTTER_D = '181,137,47,255'
local PAPER = '255,250,240,255'
local CREAM = '255,252,246,255'
local PEACH = '229,205,180,255'
local BROWN = '107,76,54,255'

local LATAR = {
  { key = 'auto', meter = 'MeterLatarAuto', bg = 'MeterLatarAutoBg' },
  { key = 'pagi', meter = 'MeterLatarPagi', bg = 'MeterLatarPagiBg' },
  { key = 'siang', meter = 'MeterLatarSiang', bg = 'MeterLatarSiangBg' },
  { key = 'sore', meter = 'MeterLatarSore', bg = 'MeterLatarSoreBg' },
  { key = 'malam', meter = 'MeterLatarMalam', bg = 'MeterLatarMalamBg' },
}

local LAMPU = {
  { key = 'auto', meter = 'MeterLampuAuto', bg = 'MeterLampuAutoBg' },
  { key = 'nyala', meter = 'MeterLampuNyala', bg = 'MeterLampuNyalaBg' },
  { key = 'mati', meter = 'MeterLampuMati', bg = 'MeterLampuMatiBg' },
}

local function setText(meter, text)
  local value = P.safe(text)
  SKIN:Bang('!SetOption', meter, 'Text', value)
  SKIN:Bang('!UpdateMeter', meter)
end

local function setOpt(meter, option, value)
  SKIN:Bang('!SetOption', meter, option, tostring(value))
  SKIN:Bang('!UpdateMeter', meter)
end

local function pilihanShape(width, aktif)
  local fill = aktif and BUTTER or PAPER
  local stroke = aktif and BUTTER_D or PEACH
  local tebal = aktif and '1.6' or '1.2'
  return 'Rectangle 0,0,' .. width .. ',36,10 | Fill Color ' .. fill ..
    ' | StrokeWidth ' .. tebal .. ' | Stroke Color ' .. stroke
end

local function segarkan()
  if not D then return end

  setText('MeterNamaNilai', D.nama)
  setText('MeterTimerNilai', tostring(D.timer.fokus) .. ' menit')

  for _, opsi in ipairs(LATAR) do
    local aktif = D.setelan.latar == opsi.key
    setOpt(opsi.bg, 'Shape', pilihanShape(92, aktif))
    setOpt(opsi.meter, 'FontColor', aktif and INK or BROWN)
  end

  for _, opsi in ipairs(LAMPU) do
    local aktif = D.setelan.lampu == opsi.key
    setOpt(opsi.bg, 'Shape', pilihanShape(160, aktif))
    setOpt(opsi.meter, 'FontColor', aktif and INK or BROWN)
  end

  local aku = D.setelan.akuarium
  setOpt('MeterAkuBg', 'Shape',
    'Rectangle 0,0,500,38,10 | Fill Color ' .. (aku and SAGE_L or PAPER) ..
    ' | StrokeWidth 1.2 | Stroke Color ' .. (aku and SAGE or PEACH))
  setText('MeterAkuStatus', aku and 'aktif' or 'nonaktif')
  setOpt('MeterAkuStatus', 'FontColor', aku and SAGE_D or CORAL_D)

  setOpt('MeterTaskbarTampilBg', 'Shape', pilihanShape(160, not taskbarAuto))
  setOpt('MeterTaskbarAutoBg', 'Shape', pilihanShape(160, taskbarAuto))
  setOpt('MeterTaskbarTampil', 'FontColor', not taskbarAuto and INK or BROWN)
  setOpt('MeterTaskbarAuto', 'FontColor', taskbarAuto and INK or BROWN)
end

local function simpan()
  if not D then return end
  P.save(D)
end

local function beritahuPapan()
  SKIN:Bang('!CommandMeasure', 'Script', 'MuatUlang()', 'PojokKerja')
end

-- Panel mengikuti pilihan monitor yang disimpan papan utama. Membaca satu
-- angka dari berkas data jauh lebih ringan daripada memuat ulang seluruh data
-- setiap detik, dan tidak memicu peringatan config tidak aktif.
local function monitorDariBerkas()
  local f = io.open(P.dataPath, 'r')
  if not f then return nil end
  local isi = f:read('*a')
  f:close()
  return tonumber(isi:match('%["monitor"%]%s*=%s*(%d+)'))
end

function SetLatar(nilai)
  if not siap then return end
  if nilai ~= 'auto' and nilai ~= 'pagi' and nilai ~= 'siang' and
     nilai ~= 'sore' and nilai ~= 'malam' then
    return
  end
  D.setelan.latar = nilai
  simpan()
  segarkan()
  beritahuPapan()
end

function SetLampu(nilai)
  if not siap then return end
  if nilai ~= 'auto' and nilai ~= 'nyala' and nilai ~= 'mati' then return end
  D.setelan.lampu = nilai
  simpan()
  segarkan()
  beritahuPapan()
end

function ToggleAkuarium()
  if not siap then return end
  D.setelan.akuarium = not D.setelan.akuarium
  simpan()
  segarkan()
  beritahuPapan()
end

function TaskbarStatus()
  if not siap then return end
  local state = ''
  local f = io.open(TASKBAR_STATUS_FILE, 'r')
  if f then
    state = f:read('*a') or ''
    f:close()
  end
  if state == '' then
    local measure = SKIN:GetMeasure('MeasureTaskbarStatus')
    state = measure and measure:GetStringValue() or ''
  end
  state = state:upper():gsub('%s+', '')
  taskbarAuto = state:find('AUTOHIDE', 1, true) ~= nil
  segarkan()
end

function SetTaskbar(mode)
  if not siap then return end
  local want = mode == 'auto'
  taskbarAuto = want
  segarkan()
  local measure = want and 'MeasureTaskbarAuto' or 'MeasureTaskbarShow'
  SKIN:Bang('!CommandMeasure', measure, 'Run')
end

function TimerMinus()
  if not siap then return end
  D.timer.fokus = math.max(5, (tonumber(D.timer.fokus) or 25) - 5)
  if not D.timer.run then
    D.timer.left = D.timer.fokus * 60
    D.timer.endAt = 0
  end
  simpan()
  segarkan()
  beritahuPapan()
end

function TimerPlus()
  if not siap then return end
  D.timer.fokus = math.min(180, (tonumber(D.timer.fokus) or 25) + 5)
  if not D.timer.run then
    D.timer.left = D.timer.fokus * 60
    D.timer.endAt = 0
  end
  simpan()
  segarkan()
  beritahuPapan()
end

function UbahNama()
  if not siap then return end
  SKIN:Bang('!SetOption', 'MeasureInput', 'DefaultValue', P.safe(D.nama))
  SKIN:Bang('!UpdateMeasure', 'MeasureInput')
  SKIN:Bang('!CommandMeasure', 'MeasureInput', 'ExecuteBatch 1-2')
end

function BatalNama()
  if not siap then return end
  segarkan()
end

function CommitNama()
  if not siap then return end
  local teks = ''
  if inputMeasure then teks = inputMeasure:GetStringValue() or '' end
  teks = P.clean(teks, 24)
  if teks ~= '' then
    D.nama = teks
    simpan()
    segarkan()
    beritahuPapan()
  end
end

function BukaData()
  SKIN:Bang('!CommandMeasure', 'MeasureBuka', 'Run')
end

function PindahLayar()
  if not siap then return end
  local sekarang, daftar = layar.resolve(D.setelan.monitor)
  if #daftar < 2 then
    layar.applyCentered(560, 700, sekarang.index, 1.0)
    return
  end
  local tujuan = layar.nextIndex(sekarang.index)
  D.setelan.monitor = tujuan
  lastMonitor = tujuan
  simpan()
  layar.applyCentered(560, 700, tujuan, 1.0)
  lastSignature = layar.signature()
  SKIN:Bang('!CommandMeasure', 'Script', 'MuatUlang()', 'PojokKerja')
end

function Tutup()
  SKIN:Bang('!DeactivateConfig')
end

function Initialize()
  layar = dofile(SKIN:GetVariable('@') .. 'Lua\\layar.lua')
  P = dofile(SKIN:GetVariable('@') .. 'Lua\\datapojok.lua')
  inputMeasure = SKIN:GetMeasure('MeasureInput')
  TASKBAR_STATUS_FILE = SKIN:GetVariable('SETTINGSPATH') .. 'PojokKerja.taskbar'
  D = P.load()
  lastMonitor = D.setelan.monitor
  lastSignature = layar.signature()
  layar.applyCentered(560, 700, D.setelan.monitor, 1.0)
  siap = true
  segarkan()
  SKIN:Bang('!CommandMeasure', 'MeasureTaskbarStatus', 'Run')
  SKIN:Bang('!ZPos', '1')
end

function Update()
  if not siap then return end
  local monitor = monitorDariBerkas()
  if monitor and monitor ~= lastMonitor then
    lastMonitor = monitor
    D.setelan.monitor = monitor
    lastSignature = layar.signature()
    layar.applyCentered(560, 700, monitor, 1.0)
    return
  end
  local sig = layar.signature()
  if sig ~= lastSignature then
    lastSignature = sig
    layar.applyCentered(560, 700, D.setelan.monitor, 1.0)
  end
end
