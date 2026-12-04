# Pegboard

Dua skin Rainmeter untuk desktop Windows:

- **Papan Kerja** — papan kerja harian: jam, tugas, kalender, catatan tempel,
  jurnal, timer fokus, dan polaroid.
- **Pojok Kerja** — sudut meja hangat: jam, tugas, catatan, kutipan, akuarium,
  dan pintasan aplikasi.

Keduanya dibuat dengan Rainmeter 5.0 atau lebih baru. Tidak perlu akun dan
tidak ada langganan.

## Struktur folder

```
Pegboard/
├── PapanKerja/
│   ├── skin/       salinan skin siap dipasang
│   ├── source/     skrip pembuat, aset, desain, dan arsip
│   └── release/    paket .rmskin + dokumentasi
├── PojokKerja/
│   ├── skin/       salinan skin siap dipasang
│   ├── source/     skrip pembuat, aset, dan dokumen sumber
│   └── release/    paket .rmskin + dokumentasi
└── README.md
```

Folder `skin/` adalah salinan kerja. Skin yang benar-benar dipakai Rainmeter
ada di:

```
%USERPROFILE%\Documents\Rainmeter\Skins\PapanKerja
%USERPROFILE%\Documents\Rainmeter\Skins\PojokKerja
```

Saat memasang dari sumber, salin **isi** folder `skin/` ke folder tujuan
tersebut. Jangan menyalin seluruh folder produk ke dalam `Skins`, karena
folder `source` dan `release` bukan bagian dari skin.

## Papan Kerja

| Lokasi | Isi |
|---|---|
| `PapanKerja/skin/` | INI, Lua, font, gambar, dan skrip skin |
| `PapanKerja/source/scripts/` | generator INI dan aset (`make_*.py`, `pet_*.py`) |
| `PapanKerja/source/assets/` | font, `board_original.png`, `jurnal.png`, banner |
| `PapanKerja/source/design/` | mockup HTML asli dan versi Melayu |
| `PapanKerja/source/generated/` | `wallpaper.html` dan `jurnal.html` hasil generate |
| `PapanKerja/source/tools/` | alat bantu pemeriksa/terjemah HTML |
| `PapanKerja/source/backup/` | cadangan Lua versi lama |
| `PapanKerja/release/` | `PapanKerja_1.0.rmskin`, checksum, dan dokumen |

Untuk membungkus ulang paket:

```powershell
py PapanKerja\source\scripts\make_rmskin.py
```

Skrip itu hanya membungkus isi `skin/`. Jalankan generator di
`source/scripts/` lebih dulu kalau mengubah INI atau aset.

## Pojok Kerja

| Lokasi | Isi |
|---|---|
| `PojokKerja/skin/` | INI, Lua, font, gambar, dan skrip skin |
| `PojokKerja/source/scripts/` | `build_skin.py`, `make_assets.py`, `make_rmskin.py` |
| `PojokKerja/source/lua/` | sumber Lua (`pojok.lua`, `layar.lua`, dan lainnya) |
| `PojokKerja/source/assets/` | font, skrip pemilih, wallpaper referensi, banner |
| `PojokKerja/source/docs/` | sumber README, Panduan, dan CARA-INSTALL |
| `PojokKerja/source/generated/` | pratinjau aset dan wallpaper bersih |
| `PojokKerja/source/reference/` | mockup desain dan arsip percobaan lama |
| `PojokKerja/release/` | `PojokKerja_1.0.rmskin`, checksum, dan dokumen |

Urutan build:

```powershell
py PojokKerja\source\scripts\make_assets.py
py PojokKerja\source\scripts\build_skin.py
py PojokKerja\source\scripts\make_rmskin.py
```

## Data pengguna

Data skin tidak disimpan di folder proyek. Lokasinya:

```
%APPDATA%\Rainmeter\PapanKerja.data.lua
%APPDATA%\Rainmeter\PapanKerja.foto\
%APPDATA%\Rainmeter\PojokKerja.data.lua
%APPDATA%\Rainmeter\PojokKerja.pilihan.txt
%APPDATA%\Rainmeter\PojokKerja.waktu.txt
```

Paket `.rmskin` tidak membawa data pengguna. Saat memindahkan skin ke komputer
lain, salin juga berkas data yang ingin dipertahankan.

## Memeriksa paket

Setiap folder `release/` berisi berkas `.sha256`. Di PowerShell:

```powershell
Get-FileHash .\PapanKerja\release\PapanKerja_1.0.rmskin -Algorithm SHA256
Get-FileHash .\PojokKerja\release\PojokKerja_1.0.rmskin -Algorithm SHA256
```

Bandingkan hasilnya dengan isi berkas `.sha256` masing-masing.
