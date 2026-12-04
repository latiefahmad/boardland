-- pengaturan.lua - panel pengaturan Papan Kerja
local P
local layar
local D
local resetArmed, resetUntil = false, 0
local deleteArmed, deleteUntil = false, 0
local statusUntil = 0
local lastMonitor = 0
local lastSignature = ''

local INK = '42,29,20,255'
local WHITE = '255,250,240,255'
local RED = '224,67,58,255'
local YELLOW = '255,216,74,255'

local SETTINGS
local TASKBAR_STATUS_FILE
local GCAL_URL_FILE
local GCAL_ICS_FILE
local GCAL_STATUS_FILE
local gcalBusy = false
local inputMode = nil

local function readFile(path)
  local f = io.open(path, 'rb')
  if not f then return nil end
  local body = f:read('*a')
  f:close()
  return body
end

local function writeFile(path, body)
  local f = io.open(path, 'w')
  if not f then return false end
  f:write(body)
  f:close()
  return true
end

local function shortUrl(url)
  url = tostring(url or '')
  if #url > 74 then
    return url:sub(1, 36) .. '...' .. url:sub(-30)
  end
  return url
end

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
  return 'Rectangle 0,0,' .. w .. ',' .. h .. ',10 | Fill Color ' .. fill ..
    ' | StrokeWidth 3 | Stroke Color ' .. INK
end

local function status(msg, seconds)
  setText('MeterStatus', msg)
  statusUntil = os.time() + (seconds or 4)
end

local function updateInfo()
  D = P.load()
  local n = #D.notes
  setText('MeterDataInfo', n .. ' catatan - data & kemajuan di PC ini')
  setText('MeterNoteInfo', n .. ' catatan aktif - ' .. (5 - n) .. ' slot kosong')
end

local function updateIconsLabel()
  local hidden = D.ui and D.ui.iconsHidden and true or false
  setText('MeterIconsText', hidden and 'Tampilkan ikon desktop' or 'Sembunyikan ikon desktop')
end

local function updateTaskbarLabel()
  local auto = D and D.ui and D.ui.taskbarAutoHide and true or false
  setText('MeterTaskbarText', auto and 'Taskbar: auto-hide' or 'Taskbar: tampil')
  setOpt('MeterTaskbarBg', 'Shape', buttonShape(260, 30, auto and YELLOW or WHITE))
end

local function updateMonitorLabel()
  local m = layar.metrics(D.monitor)
  setText('MeterMonitorLink', 'pindah monitor ' .. m.index .. '/' .. m.count)
end

local CHIPS = {
  auto = 'MeterGreetAutoBg',
  pagi = 'MeterGreetPagiBg',
  siang = 'MeterGreetSiangBg',
  malam = 'MeterGreetMalamBg',
  custom = 'MeterGreetCustomBg',
}

local PET_CHIPS = {
  kucing = 'MeterPetKucingBg',
  rubah = 'MeterPetRubahBg',
  bebek = 'MeterPetBebekBg',
}

local function notifyBoard()
  SKIN:Bang('!CommandMeasure', 'Script', 'GreetingChanged()', 'PapanKerja')
end

local function updateGreetingUI()
  local g = P.greetOf(D)
  local name = g.name ~= '' and g.name or '(kosong)'
  local custom = g.custom ~= '' and g.custom or 'Halo'
  setText('MeterNameText', 'Nama: ' .. name)
  setText('MeterGreetFieldText', 'Sapaan: ' .. custom)
  setText('MeterGreetInfo', 'Contoh: ' .. P.greeting(D))
  for mode, meter in pairs(CHIPS) do
    local fill = (mode == g.mode) and '158,215,160,255' or '255,250,240,255'
    setOpt(meter, 'Shape',
      'Rectangle 0,0,104,38,9 | Fill Color ' .. fill ..
      ' | StrokeWidth 3 | Stroke Color 42,29,20,255')
  end
end

local function updatePetUI()
  local pet = P.petOf(D)
  for name, meter in pairs(PET_CHIPS) do
    local fill = (name == pet) and '158,215,160,255' or '255,250,240,255'
    setOpt(meter, 'Shape',
      'Rectangle 0,0,84,44,9 | Fill Color ' .. fill ..
      ' | StrokeWidth 3 | Stroke Color 42,29,20,255')
  end
end

local function updateGcalInfo()
  local g = D.gcal or {}
  local info
  if gcalBusy then
    info = 'Mengunduh kalender dari internet...'
  elseif g.err and g.err ~= '' then
    info = 'Impor terakhir gagal: ' .. tostring(g.err)
  elseif tonumber(g.when) and (tonumber(g.count) or 0) > 0 then
    info = 'Terakhir impor ' .. os.date('%d/%m %H:%M', tonumber(g.when)) ..
      ' - ' .. tostring(tonumber(g.count) or 0) .. ' acara (90 hari ke depan).'
  elseif tonumber(g.when) then
    info = 'Kalender terbaca, tetapi tidak ada acara dalam 90 hari ke depan.'
  else
    info = 'Belum ada kalender yang diimpor.'
  end
  if #info > 92 then info = info:sub(1, 89) .. '...' end
  setText('MeterGcalInfo', info)
  if g.url and g.url ~= '' then
    setText('MeterGcalUrl', 'Tautan: ' .. shortUrl(g.url))
  else
    setText('MeterGcalUrl', 'Tempel alamat iCal publik dari Google Calendar.')
  end
end

local function revertReset()
  resetArmed = false
  setText('MeterResetText', 'Reset data contoh')
  setColor('MeterResetText', INK)
  setOpt('MeterResetBg', 'Shape', buttonShape(292, 44, YELLOW))
  updateInfo()
end

local function revertDelete()
  deleteArmed = false
  setText('MeterDelNotesText', 'Hapus semua catatan')
  setColor('MeterDelNotesText', INK)
  setOpt('MeterDelNotesBg', 'Shape', buttonShape(292, 44, YELLOW))
end

function Initialize()
  layar = dofile(SKIN:GetVariable('@') .. 'Lua\\layar.lua')
  P = dofile(SKIN:GetVariable('@') .. 'Lua\\papan.lua')
  SETTINGS = SKIN:GetVariable('SETTINGSPATH', '')
  TASKBAR_STATUS_FILE = SETTINGS .. 'PapanKerja.taskbar'
  GCAL_URL_FILE = SETTINGS .. 'PapanKerja.gcal.url'
  GCAL_ICS_FILE = SETTINGS .. 'PapanKerja.kalender.ics'
  GCAL_STATUS_FILE = SETTINGS .. 'PapanKerja.kalender.status'
  D = P.load()
  lastMonitor = D.monitor or 0
  lastSignature = layar.signature()
  layar.applyCentered(636, 946, lastMonitor)
  updateInfo()
  updateIconsLabel()
  updateTaskbarLabel()
  updatePetUI()
  updateGcalInfo()
  updateGreetingUI()
  updateMonitorLabel()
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
    layar.applyCentered(636, 946, lastMonitor)
    updateMonitorLabel()
  end
  local now = os.time()
  if resetArmed and now > resetUntil then revertReset() end
  if deleteArmed and now > deleteUntil then revertDelete() end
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
  -- Biarkan panel tetap aktif sampai RunCommand selesai; FinishAction
  -- pada MeasureHelp yang menutup panel setelah panduan terbuka.
  SKIN:Bang('!CommandMeasure', 'MeasureHelp', 'Run')
end

-----------------------------------------------------------------------
-- sapaan
-----------------------------------------------------------------------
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
    auto = 'otomatis mengikuti waktu',
    pagi = 'Selamat Pagi',
    siang = 'Selamat Siang',
    malam = 'Selamat Malam',
    custom = 'sapaan custom',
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
  SKIN:Bang('!Refresh', 'PapanKerja\\Kucing')
  status('Hewan diubah ke ' .. (P.PET_LABELS[pet] or pet) .. '.')
end

local function editInput(kind, x, y, w, h, font, size, limit, value)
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
  editInput('name', 42, 154, 248, 32, 'Fredoka', 12.6, 18, g.name)
  status('Ketik nama, lalu tekan Enter.')
end

function EditGreeting()
  D = P.load()
  local g = P.greetOf(D)
  editInput('custom', 318, 154, 280, 32, 'Fredoka', 12.6, 24, g.custom)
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
    D.greet.name = value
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
  else
    CommitGcalUrl()
  end
end

function PindahLayar()
  local sekarang, daftar = layar.resolve(D.monitor)
  if #daftar < 2 then
    layar.applyCentered(636, 946, sekarang.index)
    status('Hanya satu monitor terdeteksi.')
    return
  end
  local tujuan = layar.nextIndex(sekarang.index)
  P.saveMonitor(tujuan)
  D.monitor = tujuan
  lastMonitor = tujuan
  local m = layar.applyCentered(636, 946, tujuan)
  lastSignature = layar.signature()
  updateMonitorLabel()
  SKIN:Bang('!CommandMeasure', 'Script', 'TerapkanMonitor()', 'PapanKerja')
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
    local icons = old.ui and old.ui.iconsHidden
    local taskbar = old.ui and old.ui.taskbarAutoHide
    local pet = P.petOf(old)
    local monitor = old.monitor
    os.remove(P.dataPath)
    local fresh = P.load()
    fresh.ui = fresh.ui or {}
    if icons ~= nil then
      fresh.ui.iconsHidden = icons
    end
    if taskbar ~= nil then
      fresh.ui.taskbarAutoHide = taskbar
    end
    fresh.pet = pet
    if monitor ~= nil then fresh.monitor = monitor end
    P.save(fresh)
    SKIN:Bang('!RefreshApp')
    return
  end
  resetArmed = true
  resetUntil = os.time() + 4
  setText('MeterResetText', 'Klik lagi untuk reset')
  setColor('MeterResetText', WHITE)
  setOpt('MeterResetBg', 'Shape', buttonShape(292, 44, RED))
  setText('MeterDataInfo', 'Klik sekali lagi dalam 4 detik untuk reset data + kemajuan.')
  status('Klik sekali lagi dalam 4 detik untuk reset data contoh dan kemajuan.')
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
  -- Baca berkas status yang ditulis skrip; output RunCommand bisa kosong
  -- pada sebagian versi Rainmeter, jadi berkas ini lebih andal.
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

function AddNote()
  D = P.load()
  local used = {}
  for _, n in ipairs(D.notes) do
    used[tonumber(n.slot) or 1] = true
  end
  local slot
  for i = 1, 5 do
    if not used[i] then slot = i; break end
  end
  if not slot then
    status('Slot catatan penuh (5).')
    return
  end
  local x = 500 + (slot - 1) * 28
  local y = 470 + (slot - 1) * 24
  table.insert(D.notes, {
    id = P.uid(), slot = slot, t = '', c = (slot - 1) % 5,
    x = x, y = y, sx = true,
  })
  P.save(D)
  SKIN:Bang('!ActivateConfig', 'PapanKerja\\Catatan\\Catatan' .. slot, 'Catatan' .. slot .. '.ini')
  updateInfo()
  status('Catatan baru ditambahkan.')
end

function DeleteAllNotes()
  D = P.load()
  if #D.notes == 0 then
    status('Tidak ada catatan untuk dihapus.')
    return
  end
  if deleteArmed and os.time() <= deleteUntil then
    local slots = {}
    for _, n in ipairs(D.notes) do
      slots[tonumber(n.slot) or 1] = true
    end
    D.notes = {}
    P.save(D)
    deleteArmed = false
    for slot in pairs(slots) do
      SKIN:Bang('!DeactivateConfig', 'PapanKerja\\Catatan\\Catatan' .. slot)
    end
    updateInfo()
    revertDelete()
    status('Semua catatan dihapus.')
    return
  end
  deleteArmed = true
  deleteUntil = os.time() + 4
  setText('MeterDelNotesText', 'Yakin? Klik lagi')
  setColor('MeterDelNotesText', WHITE)
  setOpt('MeterDelNotesBg', 'Shape', buttonShape(292, 44, RED))
  status('Klik sekali lagi untuk menghapus semua catatan.')
end

-----------------------------------------------------------------------
-- kalender google
-----------------------------------------------------------------------
function EditGcal()
  if gcalBusy then
    status('Masih mengunduh kalender, tunggu sebentar.')
    return
  end
  D = P.load()
  local url = (D.gcal and D.gcal.url) or ''
  editInput('gcal', 36, 650, 568, 24, 'Fredoka', 11.7, 0, url)
  status('Tempel tautan iCal, lalu tekan Enter.')
end

function CancelInput()
  inputMode = nil
  if gcalBusy then
    status('Masih mengunduh kalender...')
  end
end

function CommitGcalUrl()
  if gcalBusy then
    status('Masih mengunduh kalender, tunggu sebentar.')
    return
  end
  local measure = SKIN:GetMeasure('MeasureInput')
  local url = P.trim(measure and measure:GetStringValue() or '')
  if url == '' then
    status('Tautan belum diisi.')
    return
  end
  if url:match('^webcal://') then
    url = 'https://' .. url:sub(10)
  end
  if not url:match('^https?://') then
    status('Tautan harus diawali https://')
    return
  end

  D = P.load()
  D.gcal = D.gcal or {}
  D.gcal.url = url
  P.save(D)
  if not writeFile(GCAL_URL_FILE, url) then
    status('Gagal menyiapkan berkas tautan.')
    return
  end
  os.remove(GCAL_STATUS_FILE)
  gcalBusy = true
  updateGcalInfo()
  status('Mengunduh kalender...')
  SKIN:Bang('!CommandMeasure', 'MeasureGcalFetch', 'Run')
end

function GcalFetched()
  gcalBusy = false
  D = P.load()
  D.gcal = D.gcal or {}
  local st = readFile(GCAL_STATUS_FILE)
  if not st or st == '' then
    D.gcal.err = 'unduhan tidak selesai'
    P.save(D)
    updateGcalInfo()
    status('Impor gagal: unduhan tidak selesai.', 5, true)
    return
  end
  local okFlag, detail = st:match('^(%u+)|(.*)$')
  if okFlag ~= 'OK' then
    local msg = P.trim(detail or st)
    if msg == '' then msg = 'tidak diketahui' end
    D.gcal.err = msg
    P.save(D)
    updateGcalInfo()
    status('Impor gagal: ' .. msg, 6, true)
    return
  end

  local body = readFile(GCAL_ICS_FILE)
  if not body or body == '' then
    D.gcal.err = 'berkas kalender kosong'
    P.save(D)
    updateGcalInfo()
    status('Impor gagal: berkas kalender kosong.', 5, true)
    return
  end

  local ok, added, err = pcall(P.importGcal, D, body, 90)
  if not ok then
    D.gcal.err = 'kalender tidak bisa dibaca'
    P.save(D)
    updateGcalInfo()
    status('Impor gagal: kalender tidak bisa dibaca.', 5, true)
    return
  end
  if err then
    D.gcal.err = err
    P.save(D)
    updateGcalInfo()
    status('Impor gagal: ' .. err, 5, true)
    return
  end

  D.gcal.err = nil
  D.gcal.when = os.time()
  D.gcal.count = added
  P.save(D)
  updateGcalInfo()
  updateInfo()
  SKIN:Bang('!CommandMeasure', 'Script', 'ReloadAgenda()', 'PapanKerja')
  status('Selesai: ' .. tostring(added) .. ' acara diimpor.')
end

function ClearGcal()
  if gcalBusy then
    status('Masih mengunduh kalender, tunggu sebentar.')
    return
  end
  D = P.load()
  local kept, removed = {}, 0
  for _, a in ipairs(D.agenda or {}) do
    if a.src == 'gcal' then
      removed = removed + 1
    else
      kept[#kept + 1] = a
    end
  end
  if removed == 0 then
    status('Tidak ada acara impor untuk dihapus.')
    return
  end
  D.agenda = kept
  D.gcal = D.gcal or {}
  D.gcal.count = 0
  D.gcal.when = nil
  D.gcal.err = nil
  P.save(D)
  updateGcalInfo()
  updateInfo()
  SKIN:Bang('!CommandMeasure', 'Script', 'ReloadAgenda()', 'PapanKerja')
  status(tostring(removed) .. ' acara impor dihapus.')
end
