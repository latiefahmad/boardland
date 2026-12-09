# BoardLand

Koleksi skin Rainmeter untuk desktop Windows:

- **BluePastel** - papan pastel biru-ungu dengan kalender, to-do, self-care, catatan, dan rak buku.
- **Papan Kerja** - meja mustard dengan tugas, kalender, jurnal, catatan tempel, polaroid, dan radio fokus.
- **Pojok Kerja** - sudut meja hangat dengan akuarium, papan catatan, tugas, dan lampu meja.
- **Black Board** - papan gelap dengan target, catatan progresif, timer, kalender Hijriah, agenda, jadwal salat Kemenag per kota, galeri foto yang bisa diganti, HUD volume, dan pemutar musik berspectrum.
- **Git Board** - papan gelap bergaya editor kode dengan kalender, agenda, target, catatan tempel, timer, kebiasaan, akuarium, cuaca Open-Meteo, dan jadwal salat Kemenag per kota.
- **Pastel Board** - papan pastel dengan sapaan yang bisa diubah, pengeluaran harian, quick links dan dock yang bisa dipilih lewat klik kanan, timer fokus, kalender, agenda, jadwal mingguan, dan catatan.
- **Cat Board** - meja kayu hangat dengan kucing menggemaskan di rak, jam balok, papan target, kalender iCal/ICS, to-do, kutipan, Pomodoro, dan pesan penyemangat yang semuanya bisa diubah.
- **Classic Board** - papan krem-oranye dengan kucing di sudut atas, jam besar, sapaan, pintasan, cuaca Open-Meteo, kalender iCal/ICS, to-do bertanggal, Pomodoro, produktivitas, NowPlaying, target harian, jurnal dua halaman, dan kutipan yang hampir semuanya bisa diubah.

Situs: <https://latiefahmad.github.io/boardland/>  
Rilis: <https://github.com/latiefahmad/boardland/releases>

Semua skin memakai Rainmeter 4.5.28 atau lebih baru. Tidak perlu akun dan tidak ada langganan. Seluruh skin dilisensikan CC BY-NC 4.0.

Black Board mengambil jadwal salat dari Kemenag lewat MyQuran. Git Board memakai sumber Kemenag yang sama untuk jadwal salat, lalu mengambil cuaca terkini dari Open-Meteo. Kalau internet tidak tersedia, jadwal salat dihitung lokal dari tanggal. Foto galeri pilihanmu dirender ke folder skin supaya bisa dibaca Rainmeter, sedangkan data catatan dan timer tetap di `%APPDATA%\Rainmeter`. Kota cuaca di Git Board mengikuti kota jadwal salat, jadi cukup diisi sekali lewat antarmuka dan disimpan otomatis. Cat Board menerima satu sumber iCal/ICS dari URL atau berkas lokal, menyimpan cache offline, dan menyinkronkan ulang secara berkala. Classic Board memakai sumber iCal/ICS dan cuaca Open-Meteo, dengan jurnal dua halaman yang disimpan per tanggal.

## Lisensi

Desain, teks, dan gambar skin dilisensikan di bawah
[Creative Commons Attribution-NonCommercial 4.0 International](https://creativecommons.org/licenses/by-nc/4.0/)
(CC BY-NC 4.0). Kamu boleh memakai, menyalin, dan mengubah skin untuk
keperluan pribadi atau nonkomersial dengan mencantumkan kredit. Penggunaan
komersial memerlukan izin. Teks lengkap ada di `shared/Lisensi-Skin.txt`
dan di dalam setiap paket sebagai `@Resources\Lisensi.txt`.

Font yang disertakan memiliki lisensi masing-masing. Lihat
`@Resources\Fonts\Lisensi-Font.txt` di dalam paket.

## Isi repo

| Folder | Isi |
|---|---|
| `BluePastel/`, `PapanKerja/`, `PojokKerja/`, `BlackBoard/`, `GitBoard/`, `PastelBoard/`, `CatBoard/`, `ClassicBoard/` | sumber, INI hasil generate, dan paket rilis tiap skin |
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
%USERPROFILE%\Documents\Rainmeter\Skins\BlackBoard
%USERPROFILE%\Documents\Rainmeter\Skins\GitBoard
%USERPROFILE%\Documents\Rainmeter\Skins\PastelBoard
%USERPROFILE%\Documents\Rainmeter\Skins\CatBoard
%USERPROFILE%\Documents\Rainmeter\Skins\ClassicBoard
%USERPROFILE%\Documents\Rainmeter\Skins\BoardLand
```

## Build

Jalankan dari akar repo:

```powershell
py tools\build_all.py
```

Perintah itu menjalankan generator INI, memasang badge/tautan pembaruan, membungkus
semua `.rmskin`, lalu membangun ulang `docs/` dan manifest di `docs/updates/`.
Ukuran dan SHA-256 paket ditulis balik ke `versions.json` oleh `tools/build_site.py`.

Paket yang sudah dirilis dibekukan. Untuk merilis Git Board saja, jangan jalankan
`build_all.py` karena langkah itu ikut membungkus ulang paket lama. Jalankan
urutan khusus berikut:

```powershell
py GitBoard\source\scripts\make_assets.py
py GitBoard\source\scripts\make_skin.py
py GitBoard\source\scripts\make_preview.py
py GitBoard\source\scripts\make_rmskin.py
py tools\build_site.py
```

Black Board, Pastel Board, Cat Board, dan Classic Board memakai urutan yang sama; ganti `GitBoard` dengan `BlackBoard`, `PastelBoard`, `CatBoard`, atau `ClassicBoard`.
Karena paket lama dibekukan, `build_all.py` hanya dipakai untuk membangun ulang
seluruh koleksi sekaligus.

Build satu langkah juga bisa dijalankan terpisah, misalnya:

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
- Saat ada versi lebih baru, badge membuka panel `BoardLand\Pembaruan`.
- Panel menawarkan **Unduh Sekarang** atau **Nanti**. Tidak ada unduhan diam-diam.
- Unduhan memakai PowerShell bawaan Windows, dicek ukuran dan SHA-256, lalu installer dibuka.
- Pilihan **Nanti** menyimpan versi yang dilewati; badge hanya muncul lagi untuk versi yang lebih baru.

Status pembaruan disimpan di `%APPDATA%\Rainmeter\BoardLand.pembaruan`. Berkas
permintaan dan hasil unduhan memakai nama `BoardLand.unduh.txt` dan
`BoardLand.unduh.hasil.txt` di folder yang sama. Data pengguna tidak ikut diganti.

## Data pengguna

Data skin disimpan di `%APPDATA%\Rainmeter`, bukan di folder paket:

```text
%APPDATA%\Rainmeter\PapanKerja.data.lua
%APPDATA%\Rainmeter\PapanKerja.foto\
%APPDATA%\Rainmeter\PojokKerja.data.lua
%APPDATA%\Rainmeter\PojokKerja.pilihan.txt
%APPDATA%\Rainmeter\PojokKerja.waktu.txt
%APPDATA%\Rainmeter\BlackBoard.data.lua
%APPDATA%\Rainmeter\BlackBoard.foto\
%APPDATA%\Rainmeter\BlackBoard.shalat\
%APPDATA%\Rainmeter\GitBoard.data.lua
%APPDATA%\Rainmeter\GitBoard.shalat\
%APPDATA%\Rainmeter\GitBoard.cuaca\
%APPDATA%\Rainmeter\PastelBoard.data.lua
%APPDATA%\Rainmeter\PastelBoard.icons\
%APPDATA%\Rainmeter\CatBoard.data.lua
%APPDATA%\Rainmeter\CatBoard.kalender.ics
%APPDATA%\Rainmeter\CatBoard.kalender.txt
%APPDATA%\Rainmeter\CatBoard.kalender.status
%APPDATA%\Rainmeter\CatBoard.kalender.log
%APPDATA%\Rainmeter\ClassicBoard.data.lua
%APPDATA%\Rainmeter\ClassicBoard.kalender.txt
%APPDATA%\Rainmeter\ClassicBoard.kalender.ics
%APPDATA%\Rainmeter\ClassicBoard.kalender.status
%APPDATA%\Rainmeter\ClassicBoard.kalender.log
%APPDATA%\Rainmeter\ClassicBoard.cuaca.kota.txt
%APPDATA%\Rainmeter\ClassicBoard.cuaca.txt
%APPDATA%\Rainmeter\ClassicBoard.cuaca.status
%APPDATA%\Rainmeter\ClassicBoard.cuaca.log
```

Paket `.rmskin` tidak membawa data pengguna. Saat memindahkan skin ke komputer lain,
salin juga berkas data yang ingin dipertahankan.

## Publikasi

GitHub Pages disajikan dari branch `main` folder `docs/`. Paket `.rmskin` diunggah
ke GitHub Releases dan tidak disimpan di git.

Contoh membuat rilis untuk satu skin:

```powershell
gh release create bluepastel-v1.1.1 "BluePastel\release\BluePastel_1.1.1.rmskin" `
  --title "BluePastel 1.1.1" --notes "Lisensi seragam, skala monitor, dan Rainmeter 4.5.28."

gh release create pastelboard-v1.0 "PastelBoard\release\PastelBoard_1.0.rmskin" `
  --title "Pastel Board 1.0" --notes "Sapaan, pengeluaran harian, picker quick links, dan timer fokus."

gh release create catboard-v1.0 "CatBoard\release\CatBoard_1.0.rmskin" `
  --title "Cat Board 1.0" --notes "Rak kucing, target berlapis, kalender iCal/ICS, to-do, kutipan, dan Pomodoro."

gh release create classicboard-v1.0.0 "ClassicBoard\release\ClassicBoard_1.0.0.rmskin" `
  --title "Classic Board 1.0.0" --notes "Jam besar, cuaca, kalender iCal/ICS, to-do, Pomodoro, NowPlaying, target harian, dan jurnal dua halaman."
```

Gunakan URL `github.io` di manifest dan tautan unduhan, termasuk setelah domain
kustom dipasang, supaya skin versi lama tetap memeriksa alamat yang sama.
