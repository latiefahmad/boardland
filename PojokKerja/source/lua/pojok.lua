-- pojok.lua - logika papan utama Pojok Kerja
--
-- Berdiri sendiri dan tidak membaca data, aset, atau pengaturan Papan Kerja.
-- Semua data pengguna disimpan di PojokKerja.data.lua oleh datapojok.lua.

local P
local layar
local D

local initialized = false
local appliedMonitor = nil
local monitorSignature = ''
local animTime = 0
local FRAME = 0.1

local inputMeasure
local inputOpen = false
local inputMode = nil
local inputRef = nil
local pendingWaktu = nil

local perbaruiTimer
local perbaruiAcara

local toastUntil = 0
local toastShown = false

local pilihBusy = false
local pilihStart = 0
local waktuBusy = false
local waktuStart = 0
local waktuMode = 'baru'
local waktuId = ''
local ikonBusy = false
local ikonStart = 0
local berkasIkonBusy = false
local berkasIkonStart = 0

local timer = { left = 25 * 60, run = false, endAt = 0 }
local lastTimerText = ''
local lastTimerSave = 0
local flashUntil = 0

local lastClockKey = ''
local lastDateKey = ''
local lastSec = 0
local lastFase = 0

-- Rainmeter kadang menempatkan skin "On Desktop" di atas taskbar, terutama
-- setelah session change (lock/unlock atau reconnect). Karena itu z-order
-- diperiksa ulang secara berkala, bukan hanya sekali saat skin dimuat.
local zFixNext = 0
local ZFIX_INTERVAL = 1

local latarAktif = 'A'
local latarSekarang = ''
local fade = nil

local lampAlpha = 0
local lampTarget = 0

local akuAlpha = 0
local akuTarget = 0

local tampilAcara = {}

local TANK_X, TANK_Y = 260, 600
local TANK_W, TANK_H = 440, 193
local FISH_MIN_X, FISH_MAX_X = 286, 630
local FISH_MIN_Y, FISH_MAX_Y = 634, 711
local FISH_W, FISH_H = 46, 29

local fish = {}
local bubbles = {}
local pellets = {}
local feedUntil = 0

local INK = '42,29,20,255'
local MUTE = '122,106,92,255'
local CORAL = '217,107,95,255'
local CORAL_D = '176,88,76,255'
local SAGE = '111,139,90,255'
local SAGE_D = '109,137,89,255'
local BROWN = '107,76,54,255'
local PAPER = '255,250,240,255'
local BUTTER = '245,217,139,255'

local BERKAS_BOX = {
  { x = 195, y = 166, w = 120, h = 120 },
  { x = 335, y = 166, w = 120, h = 120 },
  { x = 475, y = 166, w = 120, h = 120 },
  { x = 612, y = 166, w = 120, h = 120 },
}

local BUKU_BOX = {
  { x = 186, y = 843, w = 170, h = 20 },
  { x = 186, y = 905, w = 170, h = 20 },
  { x = 186, y = 964, w = 170, h = 20 },
  { x = 186, y = 1022, w = 170, h = 20 },
}

local function setText(meter, text)
  local s = P.safe(text)
  SKIN:Bang('!SetOption', meter, 'Text', s)
  SKIN:Bang('!UpdateMeter', meter)
end

local function setOpt(meter, opt, value)
  SKIN:Bang('!SetOption', meter, opt, tostring(value))
  SKIN:Bang('!UpdateMeter', meter)
end

local function setOptFast(meter, opt, value)
  SKIN:Bang('!SetOption', meter, opt, tostring(value))
end

local function show(meter)
  SKIN:Bang('!ShowMeter', meter)
end

local function hide(meter)
  SKIN:Bang('!HideMeter', meter)
end

local function redraw()
  SKIN:Bang('!Redraw')
end

local function toast(msg, seconds)
  toastUntil = os.time() + (seconds or 4)
  toastShown = true
  setText('MeterToastText', msg)
  show('MeterToastBg')
  show('MeterToastText')
  redraw()
end

local function hideToast()
  if not toastShown then return end
  toastShown = false
  hide('MeterToastBg')
  hide('MeterToastText')
  redraw()
end

local function berkasShape(i, hover)
  local b = BERKAS_BOX[i]
  local fill = hover and '255,252,246,255' or '255,250,240,255'
  local stroke = hover and CORAL or '229,205,180,255'
  local sw = hover and '2.0' or '1.2'
  return 'Rectangle 0,0,' .. b.w .. ',' .. b.h .. ',12 | Fill Color ' .. fill ..
    ' | StrokeWidth ' .. sw .. ' | Stroke Color ' .. stroke
end

local function bukuShape(i, hover)
  local fill = hover and '255,246,226,255' or '255,250,240,238'
  local stroke = hover and CORAL or '229,205,180,255'
  return 'Rectangle 0,0,168,24,7 | Fill Color ' .. fill ..
    ' | StrokeWidth 1.2 | Stroke Color ' .. stroke
end

local function timerBgShape(warn)
  local fill = warn and '236,132,120,255' or '244,190,180,248'
  local stroke = warn and '176,62,52,255' or CORAL_D
  return 'Rectangle 0,0,150,115,16 | Fill Color ' .. fill ..
    ' | StrokeWidth 2.2 | Stroke Color ' .. stroke
end

local function progressShape(done, total)
  local w = 0
  if total > 0 then w = math.floor(295 * done / total + 0.5) end
  return 'Rectangle 0,0,' .. w .. ',6,3 | Fill Color 143,168,115,255 | StrokeWidth 0'
end

local function cekShape(done)
  if done then
    return 'Rectangle 0,0,18,18,5 | Fill Color 111,139,90,255 | StrokeWidth 2 | Stroke Color 109,137,89,255'
  end
  return 'Rectangle 0,0,18,18,5 | Fill Color 255,250,240,255 | StrokeWidth 2 | Stroke Color 107,76,54,255'
end

local function badgeShape(past)
  local fill = past and '255,250,240,220' or '245,217,139,205'
  local stroke = past and '201,176,148,255' or '181,137,47,255'
  return 'Rectangle 0,0,60,32,8 | Fill Color ' .. fill ..
    ' | StrokeWidth 1.2 | Stroke Color ' .. stroke
end

local function formatTimer(sec)
  sec = math.max(0, math.floor(tonumber(sec) or 0))
  local m = math.floor(sec / 60)
  local s = sec % 60
  return string.format('%02d:%02d', m, s)
end

local function faseSekarang()
  local pilihan = D.setelan.latar
  if pilihan ~= 'auto' then return pilihan end
  local h = tonumber(os.date('%H')) or 12
  if h >= 5 and h < 10 then return 'pagi' end
  if h >= 10 and h < 15 then return 'siang' end
  if h >= 15 and h < 18 then return 'sore' end
  return 'malam'
end

local temaMalam = nil

local function terapkanTema(fase)
  local malam = fase == 'malam'
  if temaMalam == malam then return end
  temaMalam = malam
  local warna = {
    MalamTinta = malam and '48,34,24,255' or '42,29,20,255',
    MalamKoralTua = malam and '170,88,76,255' or '176,88,76,255',
    MalamRedup = malam and '128,110,94,255' or '122,106,92,255',
    MalamSageTua = malam and '100,126,82,255' or '109,137,89,255',
    MalamCoklat = malam and '102,72,50,255' or '107,76,54,255',
  }
  for grup, w in pairs(warna) do
    SKIN:Bang('!SetOptionGroup', grup, 'FontColor', w)
    SKIN:Bang('!UpdateMeterGroup', grup)
  end
  redraw()
end

local function warnaTinta()
  return temaMalam and '48,34,24,255' or INK
end

local function warnaRedup()
  return temaMalam and '128,110,94,255' or MUTE
end

local function setLatarInstan(fase)
  fade = nil
  latarSekarang = fase
  latarAktif = 'A'
  SKIN:Bang('!SetOption', 'MeterLatarA', 'ImageName', '#@#Images\\Latar\\' .. fase .. '.jpg')
  setOpt('MeterLatarA', 'ImageAlpha', 255)
  show('MeterLatarA')
  hide('MeterLatarB')
  terapkanTema(fase)
end

local function selesaikanFade()
  if not fade then return end
  local lain = fade.target == 'A' and 'B' or 'A'
  setOpt('MeterLatar' .. fade.target, 'ImageAlpha', 255)
  hide('MeterLatar' .. lain)
  latarAktif = fade.target
  latarSekarang = fade.fase
  fade = nil
end

local function gantiLatar(fase, instan)
  if instan then
    setLatarInstan(fase)
    return
  end
  if fase == latarSekarang and not fade then return end
  terapkanTema(fase)
  selesaikanFade()
  local target = latarAktif == 'A' and 'B' or 'A'
  SKIN:Bang('!SetOption', 'MeterLatar' .. target, 'ImageName',
    '#@#Images\\Latar\\' .. fase .. '.jpg')
  setOpt('MeterLatar' .. target, 'ImageAlpha', 0)
  show('MeterLatar' .. target)
  fade = { target = target, fase = fase, t = 0 }
end

local function targetLampu()
  if D.setelan.lampu == 'nyala' then return 255 end
  if D.setelan.lampu == 'mati' then return 0 end
  local fase = faseSekarang()
  if fase == 'malam' or fase == 'sore' then return 255 end
  return 0
end

local function setLampuAlpha(a)
  lampAlpha = math.max(0, math.min(255, a))
  if lampAlpha <= 0 then
    hide('MeterLampu')
  else
    show('MeterLampu')
    setOpt('MeterLampu', 'ImageAlpha', math.floor(lampAlpha))
  end
end

local function targetAkuarium()
  if not D.setelan.akuarium then return 0 end
  if faseSekarang() == 'malam' then return 255 end
  return 0
end

local function setAkuAlpha(a)
  akuAlpha = math.max(0, math.min(255, a))
  if akuAlpha <= 0 then
    hide('MeterAkuariumCahaya')
  else
    show('MeterAkuariumCahaya')
    setOpt('MeterAkuariumCahaya', 'ImageAlpha', math.floor(akuAlpha))
  end
end

local function inisialisasiAkuarium()
  fish = {
    { nama = 'coral', x = 290, y = 660, dir = 1, lastDir = 1, speed = 24, phase = 0.2, baseY = 660, amp = 7 },
    { nama = 'kuning', x = 430, y = 690, dir = -1, lastDir = -1, speed = 19, phase = 1.7, baseY = 690, amp = 8 },
    { nama = 'biru', x = 530, y = 650, dir = 1, lastDir = 1, speed = 28, phase = 3.1, baseY = 650, amp = 6 },
    { nama = 'lavender', x = 600, y = 704, dir = -1, lastDir = -1, speed = 21, phase = 4.2, baseY = 704, amp = 5 },
  }
  bubbles = {}
  for i = 1, 8 do
    bubbles[i] = {
      x = TANK_X + 385 + math.random(-4, 10),
      y = TANK_Y + 134 - (i - 1) * 16,
      speed = 14 + math.random() * 14,
      phase = math.random() * 6.28,
    }
  end
  pellets = {}
  for i = 1, 8 do
    pellets[i] = { active = false, x = 0, y = 0, speed = 0 }
    hide('MeterPelet' .. i)
  end
end

local function perbaruiIkanSatu(i, dt, makan)
  local f = fish[i]
  if not f then return end
  local targetX = nil
  if makan then
    local best = nil
    for _, p in ipairs(pellets) do
      if p.active then
        local d = math.abs((p.x + 5) - (f.x + FISH_W / 2))
        if not best or d < best then
          best = d
          targetX = p.x
        end
      end
    end
  end
  local speed = f.speed
  if targetX then
    speed = 60
    if targetX < f.x - 6 then f.dir = -1
    elseif targetX > f.x + FISH_W + 6 then f.dir = 1 end
  end
  f.x = f.x + f.dir * speed * dt
  if f.x < FISH_MIN_X then f.x = FISH_MIN_X; f.dir = 1 end
  if f.x > FISH_MAX_X then f.x = FISH_MAX_X; f.dir = -1 end
  local y = f.baseY + math.sin(animTime * 0.85 + f.phase) * f.amp
  y = math.max(FISH_MIN_Y, math.min(FISH_MAX_Y, y))
  if f.dir ~= f.lastDir then
    f.lastDir = f.dir
    setOptFast('MeterIkan' .. i, 'ImageName',
      '#@#Images\\Akuarium\\ikan_' .. f.nama .. (f.dir >= 0 and '_kanan.png' or '_kiri.png'))
  end
  setOptFast('MeterIkan' .. i, 'X', math.floor(f.x + 0.5))
  setOptFast('MeterIkan' .. i, 'Y', math.floor(y + 0.5))
end

local function perbaruiAkuarium(force)
  if not D.setelan.akuarium and not force then return end
  local sekarang = os.time()
  local makan = sekarang <= feedUntil

  for i = 1, #fish do perbaruiIkanSatu(i, FRAME, makan) end

  for i, b in ipairs(bubbles) do
    b.y = b.y - b.speed * FRAME
    b.x = b.x + math.sin(animTime * 1.6 + b.phase) * 0.35
    if b.y < TANK_Y + 26 then
      b.y = TANK_Y + 134
      b.x = TANK_X + 385 + math.random(-4, 10)
      b.speed = 14 + math.random() * 14
    end
    setOptFast('MeterGelembung' .. i, 'X', math.floor(b.x + 0.5))
    setOptFast('MeterGelembung' .. i, 'Y', math.floor(b.y + 0.5))
  end

  for i, p in ipairs(pellets) do
    if p.active then
      p.y = p.y + p.speed * FRAME
      if p.y > TANK_Y + 159 then
        p.active = false
        hide('MeterPelet' .. i)
      else
        setOptFast('MeterPelet' .. i, 'X', math.floor(p.x + 0.5))
        setOptFast('MeterPelet' .. i, 'Y', math.floor(p.y + 0.5))
        for _, f in ipairs(fish) do
          if math.abs((p.x + 5) - (f.x + FISH_W / 2)) < 28 and
             math.abs((p.y + 5) - (f.y + FISH_H / 2)) < 26 then
            p.active = false
            hide('MeterPelet' .. i)
            break
          end
        end
      end
    end
  end
  SKIN:Bang('!Redraw')
end

local function terapkanAnimasiAkuarium()
  local aktif = D.setelan.akuarium and true or false
  for i = 1, #fish do
    if aktif then show('MeterIkan' .. i) else hide('MeterIkan' .. i) end
  end
  for i = 1, #bubbles do
    if aktif then show('MeterGelembung' .. i) else hide('MeterGelembung' .. i) end
  end
  if not aktif then
    feedUntil = 0
    for i, p in ipairs(pellets) do
      p.active = false
      hide('MeterPelet' .. i)
    end
  end
end

function BeriMakan(px, py)
  if not D.setelan.akuarium then
    toast('Animasi akuarium sedang dimatikan.', 3)
    return
  end
  local fx = tonumber(px)
  local fy = tonumber(py)
  local cx = TANK_X + TANK_W * 0.5
  local cy = TANK_Y + TANK_H * 0.22
  if fx and fy then
    fx = math.max(0, math.min(100, fx)) / 100
    fy = math.max(0, math.min(100, fy)) / 100
    cx = TANK_X + TANK_W * fx
    cy = TANK_Y + TANK_H * fy
  end
  -- Pelet muncul di titik klik, tetapi tetap di dalam air.
  cx = math.max(TANK_X + 30, math.min(TANK_X + TANK_W - 40, cx))
  cy = math.max(TANK_Y + 36, math.min(TANK_Y + 126, cy))
  feedUntil = os.time() + 8
  for i, p in ipairs(pellets) do
    p.active = true
    p.x = math.max(TANK_X + 24,
      math.min(TANK_X + TANK_W - 30, cx + math.random(-22, 22)))
    p.y = math.max(TANK_Y + 32,
      math.min(TANK_Y + 130, cy + math.random(-7, 7)))
    p.speed = 24 + math.random() * 18
    show('MeterPelet' .. i)
    setOptFast('MeterPelet' .. i, 'X', math.floor(p.x))
    setOptFast('MeterPelet' .. i, 'Y', math.floor(p.y))
  end
  toast('Ikan-ikan diberi makan.', 3)
  redraw()
end

local function perbaruiJam(paksa)
  local key = os.date('%Y-%m-%d %H:%M')
  if not paksa and key == lastClockKey then return end
  lastClockKey = key
  local t = os.date('*t')
  local h = tonumber(t.hour) or 12
  local sapaan = 'Selamat malam'
  if h >= 5 and h < 10 then sapaan = 'Selamat pagi'
  elseif h >= 10 and h < 15 then sapaan = 'Selamat siang'
  elseif h >= 15 and h < 18 then sapaan = 'Selamat sore' end
  local nama = P.trim(D.nama)
  if nama ~= '' then sapaan = sapaan .. ', ' .. nama end
  setText('MeterSapaan', sapaan)
  setText('MeterJam', os.date('%H:%M'))
  setText('MeterTanggal', P.HARI[tonumber(t.wday)] .. ', ' .. t.day .. ' ' ..
    P.BULAN[tonumber(t.month)] .. ' ' .. t.year)

  local dateKey = os.date('%Y-%m-%d')
  if dateKey ~= lastDateKey then
    lastDateKey = dateKey
    perbaruiAcara()
  end
end

local function simpanTimer()
  if not D then return end
  D.timer.fokus = math.floor((D.timer.fokus or 25) + 0.5)
  D.timer.left = math.max(0, math.floor(timer.left))
  D.timer.run = timer.run
  D.timer.endAt = timer.endAt
  P.save(D)
end

local function timerSelesai()
  timer.run = false
  timer.left = 0
  timer.endAt = 0
  D.timer.fokus = D.timer.fokus or 25
  D.timer.left = 0
  D.timer.run = false
  D.timer.endAt = 0
  P.save(D)
  flashUntil = os.time() + 4
  setOpt('MeterTimerBg', 'Shape', timerBgShape(true))
  toast('Waktu fokus selesai. Istirahat sebentar, ya.', 7)
  perbaruiTimer(true)
end

perbaruiTimer = function(paksa)
  local now = os.time()
  if timer.run then
    local left = timer.endAt - now
    if left <= 0 then
      timerSelesai()
      return
    end
    timer.left = left
  end
  local teks = formatTimer(timer.left)
  local label = 'SIAP'
  if timer.run then label = 'FOKUS' elseif timer.left <= 0 then label = 'SELESAI' end
  if not paksa and teks == lastTimerText then return end
  lastTimerText = teks
  setText('MeterTimerWaktu', teks)
  setText('MeterTimerLabel', label)
  setText('MeterTimerMulaiText', timer.run and 'jeda' or 'mulai')
  local total = math.max(60, (tonumber(D.timer.fokus) or 25) * 60)
  local frac = 1 - math.min(1, math.max(0, timer.left / total))
  local w = math.floor(120 * frac + 0.5)
  setOpt('MeterTimerProgres', 'Shape',
    'Rectangle 0,0,' .. w .. ',4,2 | Fill Color 176,88,76,210 | StrokeWidth 0')
end

function PerbaruiTimer(paksa)
  perbaruiTimer(paksa)
end

function ToggleTimer()
  if timer.run then
    timer.left = math.max(0, timer.endAt - os.time())
    timer.run = false
    timer.endAt = 0
    toast('Timer dijeda.', 3)
  else
    if timer.left <= 0 then
      timer.left = (tonumber(D.timer.fokus) or 25) * 60
    end
    timer.endAt = os.time() + timer.left
    timer.run = true
    toast('Timer fokus dimulai. Semangat!', 3)
  end
  simpanTimer()
  perbaruiTimer(true)
  redraw()
end

function ResetTimer()
  timer.left = (tonumber(D.timer.fokus) or 25) * 60
  timer.run = false
  timer.endAt = 0
  flashUntil = 0
  setOpt('MeterTimerBg', 'Shape', timerBgShape(false))
  simpanTimer()
  perbaruiTimer(true)
  toast('Timer diatur ulang.', 3)
  redraw()
end

function TambahMenit(delta)
  local d = tonumber(delta) or 0
  if timer.run then
    timer.endAt = timer.endAt + d * 60
    timer.left = math.max(0, timer.endAt - os.time())
  else
    timer.left = math.max(60, math.min(180 * 60, timer.left + d * 60))
  end
  simpanTimer()
  perbaruiTimer(true)
  toast((d >= 0 and 'Ditambah ' or 'Dikurangi ') .. math.abs(d) .. ' menit.', 2)
  redraw()
end

local function berkasAda(path)
  local f = io.open(path, 'rb')
  if f then f:close(); return true end
  return false
end

local function ikonLokal(nama, sub)
  if nama == nil or nama == '' then return nil end
  local path = SKIN:GetVariable('@') .. 'Images\\Ikon\\' ..
    (sub or 'Aplikasi') .. '\\' .. nama
  if berkasAda(path) then return path end
  return nil
end

local function bisaIkon(path)
  if path == nil or path == '' then return false end
  if path:match('^%a[%w+.-]*://') then return false end
  if path:match('^shell:') then return false end
  return true
end

local function perbaruiBerkasSatu(i)
  local b = D.berkas[i]
  local path = b.path or ''
  local nama = b.nama or ''
  if path == '' then
    setOpt('MeterBerkasIkon' .. i, 'ImageName', '#@#Images\\Ikon\\berkas_kosong.png')
    setOpt('MeterBerkasIkon' .. i, 'ImageAlpha', 150)
    setText('MeterBerkasNama' .. i, 'Pilih berkas')
    setOpt('MeterBerkasNama' .. i, 'FontSize', 9.4)
    setText('MeterBerkasJenis' .. i, 'klik kanan')
    hide('MeterBerkasHapus' .. i)
    setOpt('MeterBerkasHit' .. i, 'ToolTipText',
      'Klik untuk memilih berkas - klik kanan untuk mengganti - tengah untuk mengosongkan')
  else
    if nama == '' then nama = P.displayName(path) end
    nama = P.elide(nama, 20)
    local lokal = ikonLokal(b.ikonfile, 'Berkas')
    if lokal then
      setOpt('MeterBerkasIkon' .. i, 'ImageName',
        '#@#Images\\Ikon\\Berkas\\' .. b.ikonfile)
    else
      setOpt('MeterBerkasIkon' .. i, 'ImageName',
        '#@#Images\\Ikon\\berkas_' .. P.fileIcon(path) .. '.png')
    end
    setOpt('MeterBerkasIkon' .. i, 'ImageAlpha', 255)
    setText('MeterBerkasNama' .. i, nama)
    setOpt('MeterBerkasNama' .. i, 'FontSize', #nama > 16 and 7.8 or 9.2)
    setText('MeterBerkasJenis' .. i, P.fileKind(path):upper())
    show('MeterBerkasHapus' .. i)
    setOpt('MeterBerkasHit' .. i, 'ToolTipText',
      path .. ' - klik untuk membuka - kanan ganti - tengah kosongkan')
  end
  setOpt('MeterBerkasHover' .. i, 'Hidden', '1')
end

local function perbaruiTugas()
  local total = #D.tugas
  local done = 0
  for _, t in ipairs(D.tugas) do if t.selesai then done = done + 1 end end
  setText('MeterTugasHitung', done .. ' dari ' .. total .. ' selesai')
  setOpt('MeterProgresIsi', 'Shape', progressShape(done, total))
  setOpt('MeterProgresIsi', 'Hidden', total == 0 and '1' or '0')
  for i = 1, 5 do
    local t = D.tugas[i]
    if t then
      show('MeterTugasCekBg' .. i)
      show('MeterTugasTeks' .. i)
      show('MeterTugasHapus' .. i)
      show('MeterTugasHapusKlik' .. i)
      setOpt('MeterTugasCekBg' .. i, 'Shape', cekShape(t.selesai))
      setOpt('MeterTugasCek' .. i, 'Hidden', t.selesai and '0' or '1')
      setText('MeterTugasTeks' .. i, t.judul)
      setOpt('MeterTugasTeks' .. i, 'FontColor', t.selesai and warnaRedup() or warnaTinta())
    else
      hide('MeterTugasCekBg' .. i)
      hide('MeterTugasCek' .. i)
      hide('MeterTugasTeks' .. i)
      hide('MeterTugasHapus' .. i)
      hide('MeterTugasHapusKlik' .. i)
    end
  end
  setOpt('MeterTugasKosong', 'Hidden', total == 0 and '0' or '1')
end

perbaruiAcara = function()
  local list = P.sortedEvents(D, true)
  tampilAcara = {}
  for i = 1, math.min(3, #list) do tampilAcara[i] = list[i] end
  for i = 1, 3 do
    local e = tampilAcara[i]
    if e then
      local past = P.eventPast(e)
      show('MeterAcaraBadgeBg' .. i)
      show('MeterAcaraWaktu' .. i)
      show('MeterAcaraJudul' .. i)
      show('MeterAcaraTanggal' .. i)
      show('MeterAcaraHapus' .. i)
      show('MeterAcaraHapusKlik' .. i)
      show('MeterAcaraHit' .. i)
      setOpt('MeterAcaraBadgeBg' .. i, 'Shape', badgeShape(past))
      setText('MeterAcaraWaktu' .. i, e.time)
      setText('MeterAcaraJudul' .. i, e.judul)
      setOpt('MeterAcaraJudul' .. i, 'FontColor', past and warnaRedup() or warnaTinta())
      setText('MeterAcaraTanggal' .. i, P.dayLabel(e.date))
    else
      hide('MeterAcaraBadgeBg' .. i)
      hide('MeterAcaraWaktu' .. i)
      hide('MeterAcaraJudul' .. i)
      hide('MeterAcaraTanggal' .. i)
      hide('MeterAcaraHapus' .. i)
      hide('MeterAcaraHapusKlik' .. i)
      hide('MeterAcaraHit' .. i)
    end
  end
  setOpt('MeterAcaraKosong', 'Hidden', #tampilAcara == 0 and '0' or '1')
end

function PerbaruiAcara()
  perbaruiAcara()
end

local function perbaruiCatatanSatu(i)
  local isi = D.catatan[i] or ''
  local meter = 'MeterCatatan' .. i
  if isi == '' then
    setText(meter, 'Tulis catatan...')
    setOpt(meter, 'FontColor', temaMalam and '196,176,158,255' or '150,128,108,255')
    setOpt('MeterCatatanHit' .. i, 'ToolTipText', 'Klik untuk menulis catatan')
  else
    setText(meter, isi)
    setOpt(meter, 'FontColor', warnaTinta())
    setOpt('MeterCatatanHit' .. i, 'ToolTipText', 'Klik untuk mengubah catatan')
  end
  local size = 10.2
  if #isi > 100 then size = 7.2
  elseif #isi > 70 then size = 8.2
  elseif #isi > 40 then size = 9.2 end
  setOpt(meter, 'FontSize', size)
  setOpt('MeterCatatanHover' .. i, 'Hidden', '1')
end

local function perbaruiCatatan()
  for i = 1, 4 do perbaruiCatatanSatu(i) end
end

local function perbaruiAkuariumNama()
  local nama = P.trim(D.akuarium_nama or 'akuarium')
  if nama == '' then nama = 'akuarium' end
  setText('MeterAkuariumLabel', nama)
  local size = 8.4
  if #nama > 14 then size = 6.6
  elseif #nama > 10 then size = 7.4 end
  setOpt('MeterAkuariumLabel', 'FontSize', size)
end

local function perbaruiKutipan()
  local q = D.kutipan or ''
  setText('MeterKutipan', q)
  local size = 9.8
  if #q > 110 then size = 7.2
  elseif #q > 75 then size = 8.0
  elseif #q > 45 then size = 8.8 end
  setOpt('MeterKutipan', 'FontSize', size)
end

local function perbaruiFolderSatu(i)
  local f = D.folder[i]
  local path = f.path or ''
  local nama = f.nama or ''
  if path == '' then
    setText('MeterBukuLabel' .. i, 'Pilih folder')
    setOpt('MeterBukuLabel' .. i, 'FontColor', MUTE)
    setOpt('MeterBukuHit' .. i, 'ToolTipText', 'Klik untuk memilih folder')
  else
    if nama == '' then nama = P.folderLabel(path) end
    setText('MeterBukuLabel' .. i, P.elide(nama, 17))
    setOpt('MeterBukuLabel' .. i, 'FontColor', INK)
    setOpt('MeterBukuHit' .. i, 'ToolTipText',
      path .. ' - klik untuk membuka - kanan ganti - tengah kosongkan')
  end
  setOpt('MeterBukuLabelBg' .. i, 'Shape', bukuShape(i, false))
end

local function perbaruiAplikasiSatu(i)
  local a = D.aplikasi[i]
  local path = a.path or ''
  local nama = a.nama or ''
  local ikon = a.ikon or ''
  if path == '' then
    setOpt('MeterAplikasiIkon' .. i, 'ImageName', '#@#Images\\Ikon\\app_lain.png')
    setOpt('MeterAplikasiIkon' .. i, 'ImageAlpha', 150)
    setText('MeterAplikasiLabel' .. i, 'Pilih aplikasi')
    setOpt('MeterAplikasiLabel' .. i, 'FontSize', 7.6)
    setOpt('MeterAplikasiHit' .. i, 'ToolTipText', 'Klik kanan untuk memilih aplikasi')
  else
    if ikon == '' then ikon = P.appIcon(path, nama) end
    if nama == '' then nama = P.displayName(path) end
    local lokal = ikonLokal(a.ikonfile)
    if lokal then
      setOpt('MeterAplikasiIkon' .. i, 'ImageName',
        '#@#Images\\Ikon\\Aplikasi\\' .. a.ikonfile)
    else
      setOpt('MeterAplikasiIkon' .. i, 'ImageName', '#@#Images\\Ikon\\app_' .. ikon .. '.png')
    end
    setOpt('MeterAplikasiIkon' .. i, 'ImageAlpha', 255)
    setText('MeterAplikasiLabel' .. i, P.elide(nama, 13))
    setOpt('MeterAplikasiLabel' .. i, 'FontSize', #nama > 10 and 7.6 or 8.8)
    setOpt('MeterAplikasiHit' .. i, 'ToolTipText',
      path .. ' - klik buka - kanan ganti - tengah ganti nama')
  end
  setOpt('MeterAplikasiHover' .. i, 'Hidden', '1')
end

local function perbaruiSemua()
  for i = 1, 4 do
    perbaruiBerkasSatu(i)
    perbaruiFolderSatu(i)
    perbaruiAplikasiSatu(i)
  end
  perbaruiTugas()
  perbaruiAcara()
  perbaruiCatatan()
  perbaruiAkuariumNama()
  perbaruiKutipan()
  perbaruiTimer(true)
  redraw()
end

function HoverBerkas(i, on)
  setOpt('MeterBerkasHover' .. i, 'Hidden', on == 1 and '0' or '1')
end

function HoverCatatan(i, on)
  setOpt('MeterCatatanHover' .. i, 'Hidden', on == 1 and '0' or '1')
end

function HoverBuku(i, on)
  local f = D.folder[i]
  setOpt('MeterBukuLabelBg' .. i, 'Shape', bukuShape(i, on == 1))
  if f and f.path ~= '' then
    setOpt('MeterBukuLabel' .. i, 'FontColor', on == 1 and CORAL_D or INK)
  else
    setOpt('MeterBukuLabel' .. i, 'FontColor', on == 1 and CORAL_D or MUTE)
  end
end

function HoverAplikasi(i, on)
  setOpt('MeterAplikasiHover' .. i, 'Hidden', on == 1 and '0' or '1')
end

function HoverTambahTugas(on)
  local fill = on == 1 and '255,246,226,245' or '255,250,240,235'
  local stroke = on == 1 and CORAL or '229,205,180,255'
  setOpt('MeterTambahTugasBg', 'Shape',
    'Rectangle 0,0,295,30,9 | Fill Color ' .. fill ..
    ' | StrokeWidth 1.4 | Stroke Color ' .. stroke)
end

local function openPath(path)
  path = P.pathSafe(path)
  if path == '' then return end
  SKIN:Bang('!SetOption', 'MeasureBuka', 'Parameter', '/c start "" "' .. path .. '"')
  SKIN:Bang('!UpdateMeasure', 'MeasureBuka')
  SKIN:Bang('!CommandMeasure', 'MeasureBuka', 'Run')
end

function BukaBerkas(i)
  local b = D.berkas[i]
  if not b or b.path == '' then
    PilihBerkas(i)
    return
  end
  openPath(b.path)
  toast('Membuka ' .. P.elide(b.nama ~= '' and b.nama or P.displayName(b.path), 32) .. '.', 3)
end

function PilihBerkas(i)
  if pilihBusy then toast('Pemilih berkas masih terbuka.', 2); return end
  pilihBusy = true
  pilihStart = os.time()
  SKIN:Bang('!SetVariable', 'PilihMode', 'berkas')
  SKIN:Bang('!SetVariable', 'PilihSlot', tostring(i))
  SKIN:Bang('!UpdateMeasure', 'MeasurePilih')
  SKIN:Bang('!CommandMeasure', 'MeasurePilih', 'Run')
end

function HapusBerkas(i)
  D.berkas[i] = { path = '', nama = '', ikonfile = '' }
  P.save(D)
  perbaruiBerkasSatu(i)
  redraw()
  toast('Kartu berkas dikosongkan.', 3)
end

function BukaFolder(i)
  local f = D.folder[i]
  if not f or f.path == '' then
    PilihFolder(i)
    return
  end
  openPath(f.path)
  toast('Membuka folder ' .. P.elide(f.nama ~= '' and f.nama or P.folderLabel(f.path), 32) .. '.', 3)
end

function PilihFolder(i)
  if pilihBusy then toast('Pemilih folder masih terbuka.', 2); return end
  pilihBusy = true
  pilihStart = os.time()
  SKIN:Bang('!SetVariable', 'PilihMode', 'folder')
  SKIN:Bang('!SetVariable', 'PilihSlot', tostring(i))
  SKIN:Bang('!UpdateMeasure', 'MeasurePilih')
  SKIN:Bang('!CommandMeasure', 'MeasurePilih', 'Run')
end

function HapusFolder(i)
  D.folder[i] = { path = '', nama = 'Pilih folder' }
  P.save(D)
  perbaruiFolderSatu(i)
  redraw()
  toast('Pintasan folder dikosongkan.', 3)
end

function BukaAplikasi(i)
  local a = D.aplikasi[i]
  if not a or a.path == '' then
    PilihAplikasi(i)
    return
  end
  openPath(a.path)
  toast('Membuka ' .. P.elide(a.nama ~= '' and a.nama or 'aplikasi', 28) .. '.', 3)
end

function PilihAplikasi(i)
  if pilihBusy then toast('Pemilih aplikasi masih terbuka.', 2); return end
  pilihBusy = true
  pilihStart = os.time()
  SKIN:Bang('!SetVariable', 'PilihMode', 'aplikasi')
  SKIN:Bang('!SetVariable', 'PilihSlot', tostring(i))
  SKIN:Bang('!UpdateMeasure', 'MeasurePilih')
  SKIN:Bang('!CommandMeasure', 'MeasurePilih', 'Run')
end

function UbahNamaAplikasi(i)
  local a = D.aplikasi[i]
  if not a then return end
  BukaInput('app_nama', i, 'Nama pintasan aplikasi', a.nama or '', 30)
end

function BukaKalkulator()
  openPath('calc.exe')
  toast('Membuka Kalkulator Windows.', 3)
end

function BukaPengaturan()
  SKIN:Bang('!ActivateConfig', 'PojokKerja\\Pengaturan', 'Pengaturan.ini')
  SKIN:Bang('!Refresh', 'PojokKerja\\Pengaturan')
end

local function readKV(path)
  local f = io.open(path, 'r')
  if not f then return nil end
  local t = {}
  for line in f:lines() do
    local k, v = line:match('^([^=]+)=(.*)$')
    if k then t[k] = v end
  end
  f:close()
  return t
end

function PilihanSelesai()
  pilihBusy = false
  pilihStart = 0
  local path = SKIN:GetVariable('SETTINGSPATH') .. 'PojokKerja.pilihan.txt'
  local kv = readKV(path)
  if not kv then
    toast('Pemilih ditutup tanpa hasil.', 3)
    return
  end
  os.remove(path)
  local slot = tonumber(kv.slot) or 0
  if kv.ok ~= '1' or slot < 1 or slot > 4 then
    toast('Pilihan dibatalkan.', 3)
    return
  end
  local p = P.pathSafe(kv.path)
  if p == '' then
    toast('Tidak ada yang dipilih.', 3)
    return
  end
  if kv.mode == 'berkas' then
    D.berkas[slot] = {
      path = p,
      nama = P.displayName(p),
      ikonfile = '',
    }
    perbaruiBerkasSatu(slot)
    MintaIkonBerkas({ [slot] = true })
    toast('Berkas disimpan di kartu ' .. slot .. '.', 3)
  elseif kv.mode == 'folder' then
    D.folder[slot] = { path = p, nama = P.folderLabel(p) }
    perbaruiFolderSatu(slot)
    toast('Folder disimpan di buku ' .. slot .. '.', 3)
  elseif kv.mode == 'aplikasi' then
    local nama = P.displayName(p)
    if nama == '' then nama = 'Aplikasi' end
    D.aplikasi[slot] = {
      path = p,
      nama = nama,
      ikon = P.appIcon(p, nama),
      ikonfile = '',
    }
    perbaruiAplikasiSatu(slot)
    MintaIkon({ [slot] = true })
    toast('Aplikasi disimpan di kotak ' .. slot .. '.', 3)
  end
  P.save(D)
  redraw()
end

-- Jalankan Ikon.ps1 untuk mengambil ikon asli aplikasi dari Windows.
-- slots: tabel opsional { [1]=true, ... }; tanpa argumen berarti semua slot
-- yang belum punya ikon tersimpan.
function MintaIkon(slots)
  if ikonBusy and ikonStart > 0 and os.time() - ikonStart < 30 then return end
  local daftar = {}
  for i = 1, 4 do
    local mau = slots == nil or slots[i] == true
    if mau then
      local a = D.aplikasi[i]
      local path = a and a.path or ''
      if bisaIkon(path) then
        local sudah = a.ikonfile ~= '' and ikonLokal(a.ikonfile) ~= nil
        if slots ~= nil or not sudah then
          daftar[#daftar + 1] = i .. '|' .. path
        end
      end
    end
  end
  if #daftar == 0 then return end

  local path = SKIN:GetVariable('SETTINGSPATH') .. 'PojokKerja.ikon.daftar.txt'
  local f = io.open(path, 'w')
  if not f then return end
  f:write(table.concat(daftar, '\r\n'))
  f:write('\r\n')
  f:close()

  ikonBusy = true
  ikonStart = os.time()
  SKIN:Bang('!CommandMeasure', 'MeasureIkon', 'Run')
end

-- Dipanggil oleh FinishAction MeasureIkon setelah Ikon.ps1 selesai.
function IkonSelesai()
  ikonBusy = false
  ikonStart = 0
  local hasil = SKIN:GetVariable('@') .. 'Images\\Ikon\\Aplikasi\\PojokKerja.ikon.hasil.txt'
  local f = io.open(hasil, 'r')
  if not f then return end
  local berubah = false
  for line in f:lines() do
    local slot, nama = line:match('^(%d+)=([%w%._%-]+)$')
    slot = tonumber(slot)
    if slot and slot >= 1 and slot <= 4 and D.aplikasi[slot] then
      D.aplikasi[slot].ikonfile = nama
      perbaruiAplikasiSatu(slot)
      berubah = true
    end
  end
  f:close()
  os.remove(hasil)
  os.remove(SKIN:GetVariable('SETTINGSPATH') .. 'PojokKerja.ikon.daftar.txt')
  if berubah then
    P.save(D)
    redraw()
  end
end

-- Versi untuk empat kartu berkas.
function MintaIkonBerkas(slots)
  if berkasIkonBusy and berkasIkonStart > 0 and os.time() - berkasIkonStart < 30 then return end
  local daftar = {}
  for i = 1, 4 do
    local mau = slots == nil or slots[i] == true
    if mau then
      local b = D.berkas[i]
      local path = b and b.path or ''
      if bisaIkon(path) then
        local sudah = (b.ikonfile or '') ~= '' and
          ikonLokal(b.ikonfile, 'Berkas') ~= nil
        if slots ~= nil or not sudah then
          daftar[#daftar + 1] = i .. '|' .. path
        end
      end
    end
  end
  if #daftar == 0 then return end

  local path = SKIN:GetVariable('SETTINGSPATH') .. 'PojokKerja.berkas.daftar.txt'
  local f = io.open(path, 'w')
  if not f then return end
  f:write(table.concat(daftar, '\r\n'))
  f:write('\r\n')
  f:close()

  berkasIkonBusy = true
  berkasIkonStart = os.time()
  SKIN:Bang('!CommandMeasure', 'MeasureIkonBerkas', 'Run')
end

-- Dipanggil oleh FinishAction MeasureIkonBerkas.
function BerkasIkonSelesai()
  berkasIkonBusy = false
  berkasIkonStart = 0
  local hasil = SKIN:GetVariable('@') .. 'Images\\Ikon\\Berkas\\PojokKerja.berkas.hasil.txt'
  local f = io.open(hasil, 'r')
  if not f then return end
  local berubah = false
  for line in f:lines() do
    local slot, nama = line:match('^(%d+)=([%w%._%-]+)$')
    slot = tonumber(slot)
    if slot and slot >= 1 and slot <= 4 and D.berkas[slot] then
      D.berkas[slot].ikonfile = nama
      perbaruiBerkasSatu(slot)
      berubah = true
    end
  end
  f:close()
  os.remove(hasil)
  os.remove(SKIN:GetVariable('SETTINGSPATH') .. 'PojokKerja.berkas.daftar.txt')
  if berubah then
    P.save(D)
    redraw()
  end
end

function WaktuSelesai()
  waktuBusy = false
  waktuStart = 0
  local path = SKIN:GetVariable('SETTINGSPATH') .. 'PojokKerja.waktu.txt'
  local kv = readKV(path)
  if not kv then
    toast('Pemilih waktu ditutup tanpa hasil.', 3)
    return
  end
  os.remove(path)
  if kv.ok ~= '1' or not P.validKey(kv.date) or not P.validTime(kv.time) then
    toast('Pemilihan waktu dibatalkan.', 3)
    return
  end
  if waktuMode == 'baru' then
    local d = P.keyParts(kv.date)
    local h, m = kv.time:match('^(%d%d):(%d%d)$')
    local ts = os.time({ year = d.year, month = d.month, day = d.day,
                         hour = tonumber(h), min = tonumber(m) })
    if ts < os.time() then
      toast('Pilih waktu setelah sekarang.', 4)
      return
    end
    pendingWaktu = { date = kv.date, time = kv.time }
    BukaInput('acara_baru', nil, 'Judul acara', '', 80)
  else
    local e = P.findEvent(D, waktuId)
    if not e then
      toast('Acara tidak ditemukan.', 3)
      return
    end
    e.date = kv.date
    e.time = kv.time
    P.save(D)
    perbaruiAcara()
    redraw()
    toast('Waktu acara diperbarui.', 3)
  end
end

function TambahAcara()
  if waktuBusy then toast('Pemilih waktu masih terbuka.', 2); return end
  waktuBusy = true
  waktuStart = os.time()
  waktuMode = 'baru'
  waktuId = ''
  local t = os.date('*t')
  local h = (tonumber(t.hour) + 1) % 24
  local date = os.date('%Y-%m-%d')
  if h == 0 then date = P.addDays(1) end
  SKIN:Bang('!SetVariable', 'WaktuTanggal', date)
  SKIN:Bang('!SetVariable', 'WaktuJam', string.format('%02d:00', h))
  SKIN:Bang('!UpdateMeasure', 'MeasureWaktu')
  SKIN:Bang('!CommandMeasure', 'MeasureWaktu', 'Run')
end

function UbahWaktuAcaraUrut(i)
  local e = tampilAcara[i]
  if not e then return end
  if waktuBusy then toast('Pemilih waktu masih terbuka.', 2); return end
  waktuBusy = true
  waktuStart = os.time()
  waktuMode = 'ubah'
  waktuId = e.id
  SKIN:Bang('!SetVariable', 'WaktuTanggal', e.date)
  SKIN:Bang('!SetVariable', 'WaktuJam', e.time)
  SKIN:Bang('!UpdateMeasure', 'MeasureWaktu')
  SKIN:Bang('!CommandMeasure', 'MeasureWaktu', 'Run')
end

function UbahAcaraUrut(i)
  local e = tampilAcara[i]
  if not e then return end
  BukaInput('acara_edit', e.id, 'Judul acara', e.judul, 80)
end

function HapusAcaraUrut(i)
  local e = tampilAcara[i]
  if not e then return end
  for j = #D.acara, 1, -1 do
    if D.acara[j].id == e.id then table.remove(D.acara, j); break end
  end
  P.save(D)
  perbaruiAcara()
  redraw()
  toast('Acara dihapus.', 3)
end

function TambahTugas()
  BukaInput('tugas', nil, 'Tugas baru', '', 80)
end

function UbahTugas(i)
  local t = D.tugas[i]
  if not t then return end
  BukaInput('tugas_edit', i, 'Ubah tugas', t.judul, 80)
end

function ToggleTugas(i)
  local t = D.tugas[i]
  if not t then return end
  t.selesai = not t.selesai
  P.save(D)
  perbaruiTugas()
  redraw()
end

function HapusTugas(i)
  local t = D.tugas[i]
  if not t then return end
  table.remove(D.tugas, i)
  P.save(D)
  perbaruiTugas()
  redraw()
  toast('Tugas dihapus.', 2)
end

function UbahCatatan(i)
  local slot = tonumber(i) or 1
  if slot < 1 or slot > 4 then slot = 1 end
  BukaInput('catatan_edit', slot, 'Catatan ' .. slot, D.catatan[slot] or '', 120)
end

function UbahNamaAkuarium()
  BukaInput('akuarium_nama', nil, 'Nama akuarium', D.akuarium_nama or 'akuarium', 18)
end

function KutipanBerikut()
  local now = D.kutipan or ''
  local pilih = now
  for _ = 1, 10 do
    local q = P.KUTIPAN[math.random(1, #P.KUTIPAN)]
    if q ~= now then pilih = q; break end
  end
  D.kutipan = pilih
  P.save(D)
  perbaruiKutipan()
  redraw()
end

function UbahKutipan()
  BukaInput('kutipan', nil, 'Kata hari ini', D.kutipan or '', 120)
end

local function dialogHint(mode)
  if mode == 'tugas' or mode == 'tugas_edit' then
    return 'Ketik tugas, lalu tekan Enter. Esc untuk batal.'
  elseif mode == 'acara_baru' or mode == 'acara_edit' then
    return 'Ketik judul acara, lalu tekan Enter. Esc untuk batal.'
  elseif mode == 'catatan_edit' then
    return 'Ketik catatan, lalu tekan Enter. Esc untuk batal.'
  elseif mode == 'akuarium_nama' then
    return 'Ketik nama akuarium, lalu tekan Enter. Esc untuk batal.'
  elseif mode == 'kutipan' then
    return 'Ketik kata hari ini, lalu tekan Enter. Esc untuk batal.'
  elseif mode == 'app_nama' then
    return 'Ketik nama pintasan, lalu tekan Enter. Esc untuk batal.'
  end
  return 'Tekan Enter untuk menyimpan. Esc untuk batal.'
end

function BukaInput(mode, ref, prompt, value, limit)
  inputMode = mode
  inputRef = ref
  inputOpen = true
  setText('MeterInputPrompt', prompt)
  setText('MeterInputHint', dialogHint(mode))
  SKIN:Bang('!SetOption', 'MeasureInput', 'DefaultValue', P.safe(value or ''))
  SKIN:Bang('!SetOption', 'MeasureInput', 'InputLimit', tostring(limit or 120))
  SKIN:Bang('!SetOption', 'MeasureInput', 'X', '672')
  SKIN:Bang('!SetOption', 'MeasureInput', 'Y', '492')
  SKIN:Bang('!SetOption', 'MeasureInput', 'W', '576')
  SKIN:Bang('!SetOption', 'MeasureInput', 'H', '40')
  SKIN:Bang('!ShowMeterGroup', 'InputOverlay')
  SKIN:Bang('!UpdateMeasure', 'MeasureInput')
  SKIN:Bang('!CommandMeasure', 'MeasureInput', 'ExecuteBatch 1-2')
  redraw()
end

local function tutupInput()
  inputOpen = false
  inputMode = nil
  inputRef = nil
  pendingWaktu = nil
  SKIN:Bang('!HideMeterGroup', 'InputOverlay')
  redraw()
end

function CancelInput()
  if not inputOpen then return end
  tutupInput()
end

function CommitInput()
  if not inputOpen then return end
  local teks = ''
  if inputMeasure then teks = inputMeasure:GetStringValue() or '' end
  teks = P.clean(teks, 140)
  local mode = inputMode
  local ref = inputRef
  local waktu = pendingWaktu
  local bolehKosong = mode == 'catatan_edit' or mode == 'akuarium_nama'
  tutupInput()
  if teks == '' and not bolehKosong then
    toast('Tidak ada teks yang disimpan.', 3)
    return
  end
  local changed = false

  if mode == 'tugas' then
    if #D.tugas >= 5 then toast('Maksimal 5 tugas.', 3); return end
    D.tugas[#D.tugas + 1] = { judul = teks, selesai = false }
    perbaruiTugas()
    toast('Tugas ditambahkan.', 3)
    changed = true
  elseif mode == 'tugas_edit' then
    local t = D.tugas[ref]
    if not t then return end
    t.judul = teks
    perbaruiTugas()
    toast('Tugas diperbarui.', 3)
    changed = true
  elseif mode == 'acara_baru' then
    if not waktu then toast('Waktu acara tidak tersedia.', 3); return end
    D.acara[#D.acara + 1] = {
      id = P.newId(),
      date = waktu.date,
      time = waktu.time,
      judul = teks,
    }
    perbaruiAcara()
    toast('Acara ditambahkan.', 3)
    changed = true
  elseif mode == 'acara_edit' then
    local e = P.findEvent(D, ref)
    if not e then return end
    e.judul = teks
    perbaruiAcara()
    toast('Acara diperbarui.', 3)
    changed = true
  elseif mode == 'catatan_edit' then
    local slot = tonumber(ref) or 1
    if slot < 1 or slot > 4 then slot = 1 end
    D.catatan[slot] = teks
    perbaruiCatatan()
    toast(teks == '' and 'Catatan dikosongkan.' or 'Catatan diperbarui.', 3)
    changed = true
  elseif mode == 'akuarium_nama' then
    D.akuarium_nama = teks ~= '' and P.clean(teks, 18) or 'akuarium'
    perbaruiAkuariumNama()
    toast('Nama akuarium diperbarui.', 3)
    changed = true
  elseif mode == 'kutipan' then
    D.kutipan = teks
    perbaruiKutipan()
    toast('Kata hari ini diperbarui.', 3)
    changed = true
  elseif mode == 'app_nama' then
    local a = D.aplikasi[ref]
    if not a then return end
    a.nama = teks
    a.ikon = P.appIcon(a.path, teks)
    perbaruiAplikasiSatu(ref)
    toast('Nama aplikasi diperbarui.', 3)
    changed = true
  end
  if changed then P.save(D) end
  redraw()
end

function ToggleLampu()
  if targetLampu() > 0 then
    D.setelan.lampu = 'mati'
    toast('Lampu dimatikan.', 2)
  else
    D.setelan.lampu = 'nyala'
    toast('Lampu dinyalakan.', 2)
  end
  P.save(D)
  lampTarget = targetLampu()
  redraw()
end

local cekFase

local function perbaruiFade()
  if fade then
    fade.t = fade.t + 1
    local a = math.min(255, math.floor(255 * fade.t / 10))
    setOpt('MeterLatar' .. fade.target, 'ImageAlpha', a)
    if fade.t >= 10 then
      local target = fade.target
      local fase = fade.fase
      local lain = target == 'A' and 'B' or 'A'
      latarAktif = target
      latarSekarang = fase
      setOpt('MeterLatar' .. target, 'ImageAlpha', 255)
      hide('MeterLatar' .. lain)
      fade = nil
    end
  end

  if lampAlpha < lampTarget then
    setLampuAlpha(math.min(lampTarget, lampAlpha + 26))
  elseif lampAlpha > lampTarget then
    setLampuAlpha(math.max(lampTarget, lampAlpha - 26))
  end

  if akuAlpha < akuTarget then
    setAkuAlpha(math.min(akuTarget, akuAlpha + 22))
  elseif akuAlpha > akuTarget then
    setAkuAlpha(math.max(akuTarget, akuAlpha - 22))
  end
end

function PindahMonitor()
  if not initialized then return end
  local sekarang, daftar = layar.resolve(D.setelan.monitor)
  if #daftar < 2 then
    appliedMonitor = D.setelan.monitor
    layar.applyCurrent(0, 0, appliedMonitor)
    monitorSignature = layar.signature()
    toast('Hanya satu monitor terdeteksi.', 3)
    return
  end
  local tujuan = layar.nextIndex(sekarang.index)
  D.setelan.monitor = tujuan
  P.save(D)
  appliedMonitor = tujuan
  local m = layar.applyCurrent(0, 0, tujuan)
  monitorSignature = layar.signature()
  toast('Pindah ke monitor ' .. tostring(tujuan) .. ' (zoom ' ..
    tostring(math.floor(m.zoom * 100 + 0.5)) .. '%).', 4)
end

function MuatUlang()
  if not initialized then return end
  D = P.load()
  if D.setelan.monitor ~= appliedMonitor then
    appliedMonitor = D.setelan.monitor
    layar.applyCurrent(0, 0, appliedMonitor)
    monitorSignature = layar.signature()
  end
  timer.left = D.timer.left
  timer.run = D.timer.run
  timer.endAt = D.timer.endAt
  lastClockKey = ''
  lastTimerText = ''
  lastDateKey = ''
  perbaruiSemua()
  perbaruiJam(true)
  perbaruiTimer(true)
  cekFase()
  terapkanAnimasiAkuarium()
  perbaruiAkuarium(true)
  toast('Pengaturan diperbarui.', 3)
end

function PengaturanBerubah()
  MuatUlang()
end

function TutupPojok()
  if not initialized then return end
  if timer.run then
    timer.left = math.max(0, timer.endAt - os.time())
  end
  simpanTimer()
  P.save(D)
end

cekFase = function()
  local fase = faseSekarang()
  if fase ~= latarSekarang then
    gantiLatar(fase, false)
  end
  lampTarget = targetLampu()
  akuTarget = targetAkuarium()
end

function Initialize()
  layar = dofile(SKIN:GetVariable('@') .. 'Lua\\layar.lua')
  P = dofile(SKIN:GetVariable('@') .. 'Lua\\datapojok.lua')
  math.randomseed(os.time())
  D = P.load()
  appliedMonitor = D.setelan.monitor
  layar.applyCurrent(0, 0, appliedMonitor)
  monitorSignature = layar.signature()
  inputMeasure = SKIN:GetMeasure('MeasureInput')
  timer.left = D.timer.left
  timer.run = D.timer.run
  timer.endAt = D.timer.endAt
  inisialisasiAkuarium()
  setLatarInstan(faseSekarang())
  lampTarget = targetLampu()
  setLampuAlpha(lampTarget > 0 and 255 or 0)
  akuTarget = targetAkuarium()
  setAkuAlpha(akuTarget > 0 and 255 or 0)
  terapkanAnimasiAkuarium()
  perbaruiSemua()
  MintaIkon()
  MintaIkonBerkas()
  perbaruiJam(true)
  perbaruiTimer(true)
  perbaruiAkuarium(true)
  lastSec = os.time()
  lastFase = lastSec
  lastTimerSave = lastSec
  initialized = true
  SKIN:Bang('!ZPos', '-2')
  SKIN:Bang('!Draggable', '0')
  zFixNext = os.time() + ZFIX_INTERVAL
end

function Update()
  if not initialized then return end
  animTime = animTime + FRAME
  local now = os.time()

  if now >= zFixNext then
    SKIN:Bang('!ZPos', '-2')
    zFixNext = now + ZFIX_INTERVAL
  end

  if now ~= lastSec then
    lastSec = now
    perbaruiJam(false)
    perbaruiTimer(false)

    if now - lastFase >= 30 then
      lastFase = now
      cekFase()
    end

    if timer.run and now - lastTimerSave >= 60 then
      lastTimerSave = now
      simpanTimer()
    end

    if pilihBusy and pilihStart > 0 and now - pilihStart > 180 then
      pilihBusy = false
      pilihStart = 0
      toast('Pemilih berkas ditutup. Coba lagi.', 3)
    end
    if waktuBusy and waktuStart > 0 and now - waktuStart > 180 then
      waktuBusy = false
      waktuStart = 0
      toast('Pemilih waktu ditutup. Coba lagi.', 3)
    end
    if ikonBusy and ikonStart > 0 and now - ikonStart > 30 then
      ikonBusy = false
      ikonStart = 0
    end
    if berkasIkonBusy and berkasIkonStart > 0 and now - berkasIkonStart > 30 then
      berkasIkonBusy = false
      berkasIkonStart = 0
    end

    if flashUntil > 0 and now > flashUntil then
      flashUntil = 0
      setOpt('MeterTimerBg', 'Shape', timerBgShape(false))
    end
    if toastShown and now > toastUntil then
      hideToast()
    end

    local mon = layar.savedMonitor()
    local sig = layar.signature()
    if (mon and mon ~= appliedMonitor) or sig ~= monitorSignature then
      if mon then
        D.setelan.monitor = mon
        appliedMonitor = mon
      end
      monitorSignature = sig
      layar.applyCurrent(0, 0, appliedMonitor)
    end
  end

  perbaruiFade()
  perbaruiAkuarium(false)
end
