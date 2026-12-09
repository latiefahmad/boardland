-- layar.lua - skala dan posisi Classic Board mengikuti monitor
--
-- Papan digambar pada kanvas 1920x1050, pas untuk area kerja 1920x1080
-- dengan taskbar 30 px. Setiap monitor mendapat zoom sendiri agar seluruh
-- isi papan muat penuh di area kerja (tanpa taskbar), lalu dipusatkan di
-- area itu. Nomor @N mengikuti urutan perangkat yang dilaporkan Rainmeter
-- dan bisa berbeda di tiap komputer, jadi monitor utama dikenali dari
-- PWORKAREA*.
--
-- Pilihan monitor disimpan di data pengguna oleh classicboard.lua
-- (D.monitor) dan diterapkan ulang setiap skin dimuat.

local L = {}

L.BASE_W = 1920
L.BASE_H = 1050
L.MIN_ZOOM = 0.1
L.MAX_ZOOM = 5.0
L.MAX_MONITOR = 16

local function angka(value, fallback)
  local n = tonumber(value)
  if not n then return fallback end
  return n
end

local function positif(value, fallback)
  local n = tonumber(value)
  if not n or n <= 0 then return fallback end
  return n
end

local function workVar(index, name)
  local v = SKIN:GetVariable('WORKAREA' .. name .. '@' .. index, '')
  if v == '' then
    v = SKIN:GetVariable('SCREENAREA' .. name .. '@' .. index, '')
  end
  return v
end

local function monitorKe(index)
  local w = positif(workVar(index, 'WIDTH'), 0)
  local h = positif(workVar(index, 'HEIGHT'), 0)
  if w <= 0 or h <= 0 then return nil end
  return {
    index = index,
    x = angka(workVar(index, 'X'), 0),
    y = angka(workVar(index, 'Y'), 0),
    w = w,
    h = h,
  }
end

-- Daftar monitor yang sedang terpasang, urut nomor Rainmeter (@1, @2, ...).
function L.monitors()
  local daftar = {}
  for i = 1, L.MAX_MONITOR do
    local m = monitorKe(i)
    if m then daftar[#daftar + 1] = m end
  end
  if #daftar == 0 then
    local function primary(name, fallback)
      local v = SKIN:GetVariable('PWORKAREA' .. name, '')
      if v == '' then v = SKIN:GetVariable('PSCREENAREA' .. name, '') end
      return v ~= '' and v or fallback
    end
    daftar[1] = {
      index = 1,
      x = angka(primary('X', '0'), 0),
      y = angka(primary('Y', '0'), 0),
      w = positif(primary('WIDTH', tostring(L.BASE_W)), L.BASE_W),
      h = positif(primary('HEIGHT', tostring(L.BASE_H)), L.BASE_H),
    }
  end
  return daftar
end

-- Baca pilihan monitor dari data pengguna tanpa memuat seluruh data.
-- Dipakai panel agar bisa mengikuti papan tanpa membaca ulang semua data.
function L.savedMonitor()
  local settings = SKIN:GetVariable('SETTINGSPATH', '')
  if settings == '' then
    settings = (os.getenv('APPDATA') or '') .. '\\Rainmeter\\'
  end
  local path = settings .. 'ClassicBoard.data.lua'
  local f = io.open(path, 'r')
  if not f then return nil end
  local body = f:read('*a')
  f:close()
  local n = body:match('\n%s*monitor%s*=%s*(%d+)')
    or body:match('\n%s*%["monitor"%]%s*=%s*(%d+)')
  return tonumber(n)
end

-- Sidik jari tata letak monitor. Dipakai untuk mendeteksi monitor yang
-- dicabut/dipasang atau resolusi yang berubah saat skin sedang berjalan.
function L.signature()
  local bagian = {}
  for _, m in ipairs(L.monitors()) do
    bagian[#bagian + 1] = m.index .. ':' .. m.x .. ',' .. m.y .. ',' ..
      m.w .. 'x' .. m.h
  end
  return table.concat(bagian, '|')
end

-- Kembalikan monitor yang dipilih. Kalau nomornya sudah tidak ada (misalnya
-- laptop dilepas dari monitor tambahan), pakai monitor utama.
function L.resolve(index)
  local daftar = L.monitors()
  local mau = math.floor(angka(index, 0))
  if mau > 0 then
    for _, m in ipairs(daftar) do
      if m.index == mau then return m, daftar end
    end
  end
  local px = tonumber(SKIN:GetVariable('PWORKAREAX', '') ~= ''
    and SKIN:GetVariable('PWORKAREAX', '')
    or SKIN:GetVariable('PSCREENAREAX', ''))
  local py = tonumber(SKIN:GetVariable('PWORKAREAY', '') ~= ''
    and SKIN:GetVariable('PWORKAREAY', '')
    or SKIN:GetVariable('PSCREENAREAY', ''))
  local pw = positif(SKIN:GetVariable('PWORKAREAWIDTH', '') ~= ''
    and SKIN:GetVariable('PWORKAREAWIDTH', '')
    or SKIN:GetVariable('PSCREENAREAWIDTH', ''), 0)
  local ph = positif(SKIN:GetVariable('PWORKAREAHEIGHT', '') ~= ''
    and SKIN:GetVariable('PWORKAREAHEIGHT', '')
    or SKIN:GetVariable('PSCREENAREAHEIGHT', ''), 0)
  if px and py and pw > 0 and ph > 0 then
    for _, m in ipairs(daftar) do
      if m.x == px and m.y == py and m.w == pw and m.h == ph then
        return m, daftar
      end
    end
  end
  return daftar[1], daftar
end

function L.nextIndex(index)
  local sekarang, daftar = L.resolve(index)
  for i, m in ipairs(daftar) do
    if m.index == sekarang.index then
      return daftar[(i % #daftar) + 1].index
    end
  end
  return daftar[1].index
end

-- Ukuran monitor terpilih, faktor zoom, dan titik kiri-atas papan di layar.
function L.metrics(index)
  local m, daftar = L.resolve(index)
  local zoom = math.min(m.w / L.BASE_W, m.h / L.BASE_H)
  if zoom < L.MIN_ZOOM then zoom = L.MIN_ZOOM end
  if zoom > L.MAX_ZOOM then zoom = L.MAX_ZOOM end
  -- Rainmeter menyimpan zoom sebagai persen bulat. Bulatkan ke bawah agar
  -- papan tidak pernah lebih besar dari area kerja setelah pembulatan.
  zoom = math.floor(zoom * 100 + 0.0001) / 100
  if zoom < L.MIN_ZOOM then zoom = L.MIN_ZOOM end
  local bx = m.x + math.max(0, (m.w - L.BASE_W * zoom) / 2)
  local by = m.y + math.max(0, (m.h - L.BASE_H * zoom) / 2)
  return {
    index = m.index,
    count = #daftar,
    monitorX = m.x,
    monitorY = m.y,
    w = m.w,
    h = m.h,
    zoom = zoom,
    boardX = bx,
    boardY = by,
  }
end

local function px(value)
  return tostring(math.floor(value + 0.5))
end

-- Terapkan zoom lalu pindahkan skin ini. Posisi memakai koordinat papan
-- 1920x1050, bukan koordinat layar.
function L.applyCurrent(baseX, baseY, index)
  local m = L.metrics(index)
  SKIN:Bang('!SetZoomFactor', string.format('%.4f', m.zoom))
  SKIN:Bang('!Move',
    px(m.boardX + (tonumber(baseX) or 0) * m.zoom),
    px(m.boardY + (tonumber(baseY) or 0) * m.zoom))
  -- SetZoomFactor tidak selalu menggambar ulang isi jendela saat papan
  -- berpindah monitor; redraw memastikan skala baru langsung terlihat.
  SKIN:Bang('!Redraw')
  return m
end

-- Untuk panel yang tidak menempel di papan: pusatkan berdasarkan ukuran
-- aslinya (misalnya 636x946 untuk pengaturan, 536x416 untuk foto).
function L.applyCentered(baseW, baseH, index)
  local m = L.metrics(index)
  local x = m.monitorX + (m.w - (tonumber(baseW) or L.BASE_W) * m.zoom) / 2
  local y = m.monitorY + (m.h - (tonumber(baseH) or L.BASE_H) * m.zoom) / 2
  SKIN:Bang('!SetZoomFactor', string.format('%.4f', m.zoom))
  SKIN:Bang('!Move', px(x), px(y))
  return m
end

-- Ubah posisi jendela di layar menjadi koordinat papan 1920x1050.
function L.toBoard(screenX, screenY, index)
  local m = L.metrics(index)
  return (screenX - m.boardX) / m.zoom, (screenY - m.boardY) / m.zoom
end

return L

