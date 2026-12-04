-- layar.lua - skala dan posisi Pojok Kerja mengikuti monitor
--
-- Kanvas dasar papan adalah 1920x1080. Setiap monitor mendapat zoom sendiri
-- agar papan muat penuh, lalu dipusatkan di monitor itu. Nomor @N mengikuti
-- urutan perangkat yang dilaporkan Rainmeter dan bisa berbeda di tiap
-- komputer, jadi monitor utama dikenali dari PSCREENAREA*. Pilihan monitor
-- disimpan di data pengguna oleh datapojok.lua (setelan.monitor) dan
-- diterapkan ulang setiap skin dimuat.

local L = {}

L.BASE_W = 1920
L.BASE_H = 1080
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

local function monitorKe(index)
  local w = positif(SKIN:GetVariable('SCREENAREAWIDTH@' .. index, ''), 0)
  local h = positif(SKIN:GetVariable('SCREENAREAHEIGHT@' .. index, ''), 0)
  if w <= 0 or h <= 0 then return nil end
  return {
    index = index,
    x = angka(SKIN:GetVariable('SCREENAREAX@' .. index, ''), 0),
    y = angka(SKIN:GetVariable('SCREENAREAY@' .. index, ''), 0),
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
    daftar[1] = {
      index = 1,
      x = angka(SKIN:GetVariable('PSCREENAREAX', ''), 0),
      y = angka(SKIN:GetVariable('PSCREENAREAY', ''), 0),
      w = positif(SKIN:GetVariable('PSCREENAREAWIDTH', ''), L.BASE_W),
      h = positif(SKIN:GetVariable('PSCREENAREAHEIGHT', ''), L.BASE_H),
    }
  end
  return daftar
end

-- Baca pilihan monitor dari data pengguna tanpa memuat seluruh data.
-- Dipakai panel dan pemeriksaan berkala agar papan mengikuti pilihan yang
-- disimpan, sama seperti BluePastel dan Papan Kerja.
function L.savedMonitor()
  local path = SKIN:GetVariable('SETTINGSPATH', '') .. 'PojokKerja.data.lua'
  local f = io.open(path, 'r')
  if not f then return nil end
  local body = f:read('*a')
  f:close()
  local n = body:match('\n%s*%["monitor"%]%s*=%s*(%d+)')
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
  local px = tonumber(SKIN:GetVariable('PSCREENAREAX', ''))
  local py = tonumber(SKIN:GetVariable('PSCREENAREAY', ''))
  local pw = positif(SKIN:GetVariable('PSCREENAREAWIDTH', ''), 0)
  local ph = positif(SKIN:GetVariable('PSCREENAREAHEIGHT', ''), 0)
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

function L.metrics(index)
  local m, daftar = L.resolve(index)
  local zoom = math.min(m.w / L.BASE_W, m.h / L.BASE_H)
  if zoom < 0.1 then zoom = 0.1 end
  if zoom > 5.0 then zoom = 5.0 end
  -- Rainmeter menyimpan zoom sebagai persen bulat. Samakan pembulatan agar
  -- posisi jendela dan isi papan memakai angka yang sama.
  zoom = math.floor(zoom * 100 + 0.5) / 100
  local x = m.x + math.max(0, (m.w - L.BASE_W * zoom) / 2)
  local y = m.y + math.max(0, (m.h - L.BASE_H * zoom) / 2)
  return {
    index = m.index,
    count = #daftar,
    monitorX = m.x,
    monitorY = m.y,
    w = m.w,
    h = m.h,
    zoom = zoom,
    x = x,
    y = y,
  }
end

local function px(value)
  return tostring(math.floor(value + 0.5))
end

-- Pasang zoom lalu pindahkan papan ke monitor terpilih. Posisi awal memakai
-- koordinat kanvas 1920x1080.
function L.applyCurrent(baseX, baseY, index)
  local m = L.metrics(index)
  local bx = angka(baseX, 0)
  local by = angka(baseY, 0)
  SKIN:Bang('!SetZoomFactor', string.format('%.4f', m.zoom))
  SKIN:Bang('!Move', px(m.x + bx * m.zoom), px(m.y + by * m.zoom))
  return m
end

-- Untuk panel lepas seperti Pengaturan, pusatkan berdasarkan ukuran aslinya.
-- Panel memakai skala sendiri: mengecil hanya kalau tidak muat, dan tidak
-- ikut mengecil bersama papan. capZoom membatasi zoom di layar besar.
function L.applyCentered(baseW, baseH, index, capZoom)
  local m = L.metrics(index)
  local w = angka(baseW, L.BASE_W)
  local h = angka(baseH, L.BASE_H)
  local zoom = math.min(m.w / w, m.h / h)
  if zoom < 0.1 then zoom = 0.1 end
  if zoom > 5.0 then zoom = 5.0 end
  zoom = math.floor(zoom * 100 + 0.5) / 100
  local cap = tonumber(capZoom)
  if cap and zoom > cap then zoom = cap end
  local x = m.monitorX + (m.w - w * zoom) / 2
  local y = m.monitorY + (m.h - h * zoom) / 2
  SKIN:Bang('!SetZoomFactor', string.format('%.4f', zoom))
  SKIN:Bang('!Move', px(x), px(y))
  return { index = m.index, zoom = zoom, x = x, y = y }
end

return L
