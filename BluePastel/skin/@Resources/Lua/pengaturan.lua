-- pengaturan.lua - panel pengaturan BluePastel
local P
local layar
local D
local resetArmed, resetUntil = false, 0
local statusUntil = 0
local lastMonitor = 0
local lastSignature = ''
local inputMode = nil

local INK = '58,42,92,255'
local MUTE = '150,132,180,255'
local PURPLE = '124,92,224,255'
local LAV = '196,178,240,255'
local WHITE = '255,253,250,255'
local PALE = '232,223,255,255'
local RED = '214,90,106,255'

local SETTINGS
local TASKBAR_STATUS_FILE

local CHIPS = {
  auto = 'MeterGreetAutoBg',
  pagi = 'MeterGreetPagiBg',
  siang = 'MeterGreetSiangBg',
  sore = 'MeterGreetSoreBg',
  malam = 'MeterGreetMalamBg',
  custom = 'MeterGreetCustomBg',
}

local CHIP_TEXT = {
  auto = 'MeterGreetAutoText',
  pagi = 'MeterGreetPagiText',
  siang = 'MeterGreetSiangText',
  sore = 'MeterGreetSoreText',
  malam = 'MeterGreetMalamText',
  custom = 'MeterGreetCustomText',
}

local PET_CHIPS = {
  kucing = 'MeterPetKucingBg',
  rubah = 'MeterPetRubahBg',
  bebek = 'MeterPetBebekBg',
  capybara = 'MeterPetCapybaraBg',
  ayam = 'MeterPetAyamBg',
  hamster = 'MeterPetHamsterBg',
  domba = 'MeterPetDombaBg',
}

local PET_TEXT = {
  kucing = 'MeterPetKucingText',
  rubah = 'MeterPetRubahText',
  bebek = 'MeterPetBebekText',
  capybara = 'MeterPetCapybaraText',
  ayam = 'MeterPetAyamText',
  hamster = 'MeterPetHamsterText',
  domba = 'MeterPetDombaText',
}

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

local function setColor(meter, color)
  setOpt(meter, 'FontColor', color)
end

local function setMeasureOpt(measure, opt, value)
  SKIN:Bang('!SetOption', measure, opt, tostring(value))
  SKIN:Bang('!UpdateMeasure', measure)
end

local function buttonShape(w, h, fill)
  return 'Rectangle 0,0,' .. w .. ',' .. h .. ',9 | Fill Color ' .. fill ..
    ' | StrokeWidth 2 | Stroke Color ' .. LAV
end

local function clamp(n, lo, hi)
  n = tonumber(n) or lo
  if n < lo then return lo end
  if n > hi then return hi end
  return n
end

-- Semua kata di panel pengaturan diawali huruf besar.
local function titleCase(s)
  s = tostring(s or '')
  s = s:gsub('%S+', function(w)
    w = w:gsub('^(%a)', function(c) return c:upper() end)
    w = w:gsub("([%-/'])(%a)", function(sep, c) return sep .. c:upper() end)
    return w
  end)
  return s
end

local function status(msg, seconds)
  setText('MeterStatus', titleCase(msg))
  statusUntil = os.time() + (seconds or 4)
end

local function notifyBoard()
  SKIN:Bang('!CommandMeasure', 'Script', 'GreetingChanged()', 'BluePastel')
end

local function updateGreetingUI()
  D = P.load()
  local g = P.greetOf(D)
  setText('MeterNameValue', g.name ~= '' and g.name or '(Belum Diisi)')
  setText('MeterCustomValue', g.custom ~= '' and g.custom or 'Halo')
  setText('MeterGreetInfo', 'Contoh: ' .. P.greeting(D))
  for mode, meter in pairs(CHIPS) do
    local on = (mode == g.mode)
    setOpt(meter, 'Shape', buttonShape(78, 30, on and PALE or WHITE))
    setColor(CHIP_TEXT[mode], on and PURPLE or INK)
  end
end

local function updatePetUI()
  local pet = P.petOf(D)
  for name, meter in pairs(PET_CHIPS) do
    local on = (name == pet)
    setOpt(meter, 'Shape', buttonShape(118, 34, on and PALE or WHITE))
    setColor(PET_TEXT[name], on and PURPLE or INK)
  end
end

local function updateFocusUI()
  setText('MeterFocusValue', clamp(D.focusMin, 5, 180) .. ' Menit')
end

local function updateMonitorLabel()
  local m = layar.metrics(D.monitor)
  setText('MeterMonitorValue', 'Monitor ' .. m.index .. ' Dari ' .. m.count ..
    '  >  Pindah')
end

local function updateTaskbarLabel()
  local auto = D and D.ui and D.ui.taskbarAutoHide and true or false
  setText('MeterTaskbarText', auto and 'Taskbar: Auto-Hide' or 'Taskbar: Tampil')
end

local function updateIconsLabel()
  local hidden = D and D.ui and D.ui.iconsHidden and true or false
  setText('MeterIconsText', hidden and 'Ikon Desktop: Disembunyikan' or 'Ikon Desktop: Tampil')
end

local function revertReset()
  resetArmed = false
  setText('MeterResetText', 'Reset Data')
  setColor('MeterResetText', INK)
  setOpt('MeterResetBg', 'Shape', buttonShape(160, 38, WHITE))
end

function Initialize()
  layar = dofile(SKIN:GetVariable('@') .. 'Lua\\layar.lua')
  P = dofile(SKIN:GetVariable('@') .. 'Lua\\papan.lua')
  SETTINGS = SKIN:GetVariable('SETTINGSPATH', '')
  TASKBAR_STATUS_FILE = SETTINGS .. 'BluePastel.taskbar'
  D = P.load()
  lastMonitor = D.monitor or 0
  lastSignature = layar.signature()
  layar.applyCentered(620, 880, lastMonitor)
  updateGreetingUI()
  updatePetUI()
  updateFocusUI()
  updateMonitorLabel()
  updateTaskbarLabel()
  updateIconsLabel()
  SKIN:Bang('!CommandMeasure', 'MeasureTaskbarStatus', 'Run')
end

function Update()
  local mon = layar.savedMonitor()
  local sig = layar.signature()
  if (mon and mon ~= lastMonitor) or sig ~= lastSignature then
    if mon then
      D.monitor = mon
      lastMonitor = mon
    end
    lastSignature = sig
    layar.applyCentered(620, 880, lastMonitor)
    updateMonitorLabel()
  end
  local now = os.time()
  if resetArmed and now > resetUntil then revertReset() end
  if statusUntil > 0 and now > statusUntil then
    setText('MeterStatus', '')
    statusUntil = 0
  end
end

function OpenData()
  SKIN:Bang('!CommandMeasure', 'MeasureOpenData', 'Run')
  status('Membuka folder data...')
end

function OpenHelp()
  SKIN:Bang('!CommandMeasure', 'MeasureHelp', 'Run')
end

function SetGreeting(mode)
  if not CHIPS[mode] then return end
  D = P.load()
  D.greet = P.greetOf(D)
  if D.greet.mode == mode then
    status('Sapaan ini sudah aktif.')
    return
  end
  D.greet.mode = mode
  P.save(D)
  updateGreetingUI()
  notifyBoard()
  local labels = {
    auto = 'Otomatis Mengikuti Waktu',
    pagi = 'Selamat Pagi',
    siang = 'Selamat Siang',
    sore = 'Selamat Sore',
    malam = 'Selamat Malam',
    custom = 'Sapaan Custom',
  }
  status('Sapaan diubah ke ' .. labels[mode] .. '.')
end

function SetPet(pet)
  if not PET_CHIPS[pet] then return end
  D = P.load()
  if P.petOf(D) == pet then
    status('Hewan ini sudah aktif.')
    return
  end
  D.pet = pet
  P.save(D)
  updatePetUI()
  SKIN:Bang('!ActivateConfig', 'BluePastel\\Hewan', 'Hewan.ini')
  SKIN:Bang('!Refresh', 'BluePastel\\Hewan')
  status('Hewan diubah ke ' .. (P.PET_LABELS[pet] or pet) .. '.')
end

local function editInput(kind, x, y, w, h, size, limit, value)
  inputMode = kind
  setMeasureOpt('MeasureInput', 'X', x)
  setMeasureOpt('MeasureInput', 'Y', y)
  setMeasureOpt('MeasureInput', 'W', w)
  setMeasureOpt('MeasureInput', 'H', h)
  setMeasureOpt('MeasureInput', 'FontFace', 'Fredoka')
  setMeasureOpt('MeasureInput', 'FontSize', size)
  setMeasureOpt('MeasureInput', 'InputLimit', limit)
  setMeasureOpt('MeasureInput', 'DefaultValue', value)
  SKIN:Bang('!CommandMeasure', 'MeasureInput', 'ExecuteBatch 1-2')
end

function EditName()
  D = P.load()
  local g = P.greetOf(D)
  editInput('name', 70, 158, 480, 28, 10.5, 18, g.name)
  status('Ketik nama, lalu tekan Enter.')
end

function EditGreeting()
  D = P.load()
  local g = P.greetOf(D)
  editInput('custom', 70, 266, 480, 28, 10.5, 24, g.custom)
  status('Ketik sapaan custom, lalu tekan Enter.')
end

function CommitField()
  local measure = SKIN:GetMeasure('MeasureInput')
  local value = P.trim(measure and measure:GetStringValue() or '')
  local mode = inputMode
  inputMode = nil
  if mode == 'name' then
    D = P.load()
    D.greet = P.greetOf(D)
    D.greet.name = P.titleCase(value)
    P.save(D)
    updateGreetingUI()
    notifyBoard()
    status(value ~= '' and 'Nama disimpan.' or 'Nama dikosongkan.')
  elseif mode == 'custom' then
    D = P.load()
    D.greet = P.greetOf(D)
    if value == '' then value = 'Halo' end
    D.greet.custom = value
    D.greet.mode = 'custom'
    P.save(D)
    updateGreetingUI()
    notifyBoard()
    status('Sapaan custom disimpan.')
  end
end

function CancelField()
  inputMode = nil
end

function ChangeFocus(delta)
  D = P.load()
  D.focusMin = clamp((D.focusMin or 25) + (tonumber(delta) or 0), 5, 180)
  P.save(D)
  updateFocusUI()
  SKIN:Bang('!CommandMeasure', 'Script', 'FocusChanged()', 'BluePastel')
  status('Durasi fokus: ' .. D.focusMin .. ' menit.')
end

function PindahLayar()
  local sekarang, daftar = layar.resolve(D.monitor)
  if #daftar < 2 then
    layar.applyCentered(620, 880, sekarang.index)
    status('Hanya satu monitor terdeteksi.')
    return
  end
  local tujuan = layar.nextIndex(sekarang.index)
  P.saveMonitor(tujuan)
  D.monitor = tujuan
  lastMonitor = tujuan
  local m = layar.applyCentered(620, 880, tujuan)
  lastSignature = layar.signature()
  updateMonitorLabel()
  SKIN:Bang('!CommandMeasure', 'Script', 'TerapkanMonitor()', 'BluePastel')
  status('Pindah ke monitor ' .. tostring(tujuan) .. ' (zoom ' ..
    tostring(math.floor(m.zoom * 100 + 0.5)) .. '%).')
end

function ClosePanel()
  SKIN:Bang('!DeactivateConfig', SKIN:GetVariable('CURRENTCONFIG'))
end

function ResetData()
  if resetArmed and os.time() <= resetUntil then
    resetArmed = false
    local old = P.load()
    os.remove(P.dataPath)
    local fresh = P.load()
    fresh.monitor = old.monitor
    fresh.pet = P.petOf(old)
    fresh.greet = P.greetOf(old)
    fresh.habitNames = old.habitNames or fresh.habitNames
    fresh.ui = old.ui or fresh.ui
    fresh.focusMin = old.focusMin
    fresh.waterGoal = old.waterGoal
    P.save(fresh)
    SKIN:Bang('!RefreshApp')
    return
  end
  resetArmed = true
  resetUntil = os.time() + 4
  setText('MeterResetText', 'Klik Lagi')
  setColor('MeterResetText', WHITE)
  setOpt('MeterResetBg', 'Shape', buttonShape(160, 38, RED))
  status('Klik sekali lagi dalam 4 detik untuk reset data contoh.')
end

function ToggleIcons()
  D = P.load()
  D.ui = D.ui or {}
  local hidden = D.ui.iconsHidden and true or false
  local wantHide = not hidden
  local measure = wantHide and 'MeasureIconsHide' or 'MeasureIconsShow'
  SKIN:Bang('!CommandMeasure', measure, 'Run')
  D.ui.iconsHidden = wantHide
  P.save(D)
  updateIconsLabel()
  status(wantHide and 'Ikon desktop disembunyikan.' or 'Ikon desktop ditampilkan.')
end

function TaskbarStatus()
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
  D = P.load()
  D.ui = D.ui or {}
  D.ui.taskbarAutoHide = state:find('AUTOHIDE', 1, true) ~= nil
  P.save(D)
  updateTaskbarLabel()
end

function ToggleTaskbar()
  D = P.load()
  D.ui = D.ui or {}
  local auto = D.ui.taskbarAutoHide and true or false
  local want = not auto
  local measure = want and 'MeasureTaskbarAuto' or 'MeasureTaskbarShow'
  SKIN:Bang('!CommandMeasure', measure, 'Run')
  D.ui.taskbarAutoHide = want
  P.save(D)
  updateTaskbarLabel()
  status(want and 'Taskbar akan disembunyikan otomatis.' or 'Taskbar selalu tampil.')
end
