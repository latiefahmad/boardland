# Pegboard

Tiga skin Rainmeter untuk desktop Windows:

- **BluePastel** - papan pastel biru-ungu dengan kalender, to-do, self-care, catatan, rak buku, dan hewan kecil.
- **Papan Kerja** - meja mustard dengan tugas, kalender, jurnal, catatan tempel, polaroid, dan radio fokus.
- **Pojok Kerja** - sudut meja hangat dengan akuarium, papan catatan, tugas, dan lampu meja.

Situs: <https://latiefahmad.github.io/boardland/>  
Rilis: <https://github.com/latiefahmad/boardland/releases>

Semua skin memakai Rainmeter 5.0 atau lebih baru. Tidak perlu akun dan tidak ada langganan.

## Isi repo

| Folder | Isi |
|---|---|
| `BluePastel/`, `PapanKerja/`, `PojokKerja/` | sumber, INI hasil generate, dan paket rilis tiap skin |
| `shared/pembaruan/` | panel pembaruan, skrip badge, dan pengunduh PowerShell |
| `site/` | templat halaman landing |
| `docs/` | hasil situs untuk GitHub Pages dan manifest pembaruan |
| `tools/` | generator situs, patch skin, dan build semua paket |
| `versions.json` | sumber tunggal versi, tag rilis, ukuran, hash, dan changelog |

Folder `skin/` di tiap produk adalah salinan kerja yang dipakai untuk membuat paket.
Skin yang benar-benar dipakai Rainmeter ada di:

```text
%USERPROFILE%\Documents\Rainmeter\Skins\BluePastel
%USERPROFILE%\Documents\Rainmeter\Skins\PapanKerja
%USERPROFILE%\Documents\Rainmeter\Skins\PojokKerja
%USERPROFILE%\Documents\Rainmeter\Skins\Pegboard
```

## Build

Jalankan dari akar repo:

```powershell
py tools\build_all.py
```

Perintah itu menjalankan generator INI, memasang badge/tautan pembaruan, membungkus
ketiga `.rmskin`, lalu membangun ulang `docs/` dan manifest di `docs/updates/`.
Ukuran dan SHA-256 paket ditulis balik ke `versions.json` oleh `tools/build_site.py`.

Build satu langkah bisa dijalankan terpisah, misalnya:

```powershell
py tools\patch_skins.py
py PapanKerja\source\scripts\make_rmskin.py
py tools\build_site.py
```

## Versi dan pembaruan

`versions.json` adalah sumber kebenaran. Saat menaikkan versi:

1. Ubah `version`, `released`, `tag`, `file`, dan `changelog` di `versions.json`.
2. Jalankan `py tools\build_all.py`.
3. Periksa hash dan ukuran baru di `versions.json`.
4. Commit, push, lalu unggah paket ke GitHub Releases dengan tag yang sama.
5. Pastikan `docs/updates/<id>.txt` sudah memuat versi, URL, ukuran, dan hash baru.

Alur pembaruan di dalam skin:

- Badge kecil di papan memeriksa `https://latiefahmad.github.io/boardland/updates/<id>.txt`.
- Saat ada versi lebih baru, badge membuka panel `Pegboard\Pembaruan`.
- Panel menawarkan **Unduh Sekarang** atau **Nanti**. Tidak ada unduhan diam-diam.
- Unduhan memakai PowerShell bawaan Windows, dicek ukuran dan SHA-256, lalu installer dibuka.
- Pilihan **Nanti** menyimpan versi yang dilewati; badge hanya muncul lagi untuk versi yang lebih baru.

Status pembaruan disimpan di `%APPDATA%\Rainmeter\Pegboard.pembaruan`. Berkas
permintaan dan hasil unduhan memakai nama `Pegboard.unduh.txt` dan
`Pegboard.unduh.hasil.txt` di folder yang sama. Data pengguna tidak ikut diganti.

## Data pengguna

Data skin disimpan di `%APPDATA%\Rainmeter`, bukan di folder paket:

```text
%APPDATA%\Rainmeter\PapanKerja.data.lua
%APPDATA%\Rainmeter\PapanKerja.foto\
%APPDATA%\Rainmeter\PojokKerja.data.lua
%APPDATA%\Rainmeter\PojokKerja.pilihan.txt
%APPDATA%\Rainmeter\PojokKerja.waktu.txt
```

Paket `.rmskin` tidak membawa data pengguna. Saat memindahkan skin ke komputer lain,
salin juga berkas data yang ingin dipertahankan.

## Publikasi

GitHub Pages disajikan dari branch `main` folder `docs/`. Paket `.rmskin` diunggah
ke GitHub Releases dan tidak disimpan di git.

Contoh membuat rilis untuk satu skin:

```powershell
gh release create bluepastel-v1.1.0 "BluePastel\release\BluePastel_1.1.0.rmskin" `
  --title "BluePastel 1.1.0" --notes "Pemeriksa pembaruan, panel unduhan, dan pemeriksaan SHA-256."
```

Gunakan URL `github.io` di manifest dan tautan unduhan, termasuk setelah domain
kustom dipasang, supaya skin versi lama tetap memeriksa alamat yang sama.
