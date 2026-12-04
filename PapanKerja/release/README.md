# Papan Kerja

Papan kerja digital untuk desktop Windows. Satu layar berisi jam, tugas,
kalender, catatan tempel, jurnal, timer fokus, polaroid, dan beberapa hal
kecil lain yang membuat hari terasa lebih rapi.

Dibuat dengan Rainmeter. Tanpa akun dan tanpa langganan. Internet hanya
dipakai saat kamu mengimpor kalender Google atau membuka Spotify.

## Sekilas

- Resolusi: menyesuaikan layar otomatis (desain dasar **1920 x 1080**)
- Rainmeter **4.5.28** atau lebih baru
- Windows 10/11 64-bit
- Data tersimpan lokal di `%APPDATA%\Rainmeter\PapanKerja.data.lua`
- Pemakaian RAM Rainmeter sekitar 70–85 MB saat papan dan catatan aktif
- Pemakaian CPU saat idle sekitar 1%
- Tanpa audio latar, tanpa akun, tanpa sinkronisasi cloud; panel musik
  hanya membaca sesi media Windows

## Isi folder

| Berkas | Keterangan |
| --- | --- |
| `PapanKerja_1.1.1.rmskin` | Paket skin yang dipasang lewat Rainmeter |
| `Panduan.txt` | Panduan singkat, juga bisa dibuka dari panel pengaturan |
| `README.md` | Berkas yang sedang kamu baca |
| `PapanKerja_1.1.1.rmskin.sha256` | Checksum untuk memeriksa keutuhan paket |

## Cara memasang

1. Pasang Rainmeter 4.5.28 atau lebih baru dari [rainmeter.net](https://www.rainmeter.net/).
2. Klik dua kali `PapanKerja_1.1.1.rmskin`.
3. Di jendela pemasang, biarkan opsi **Muat skin setelah pemasangan** tercentang.
4. Klik **Pasang**.
5. Papan akan muncul di desktop. Kalau jendela lain sedang terbuka, tekan
   `Win + D` atau klik area kosong desktop.

Kalau Papan Kerja sudah pernah terpasang dan kamu memasang ulang, tutup
Rainmeter dulu lewat ikon tray supaya berkas lama bisa dicadangkan dengan
aman.

Paket ini tidak ditandatangani secara digital. Kalau Windows SmartScreen
menampilkan peringatan, pilih **More info** lalu **Run anyway**. Kamu juga
bisa memeriksa checksum dengan perintah:

```powershell
Get-FileHash .\PapanKerja_1.1.1.rmskin -Algorithm SHA256
```

Bandingkan hasilnya dengan isi berkas `.sha256`.

## Melihat papan

Papan berjalan di lapisan desktop, di bawah jendela aplikasi lain. Itu
sebabnya papan hanya terlihat saat desktop ditampilkan.

- Tekan `Win + D` untuk menampilkan desktop.
- Catatan tempel adalah jendela terpisah yang bisa digeser ke mana saja dan
  selalu tampil di atas papan.
- Jurnal terbuka sebagai lapisan penuh. Klik di luar buku atau tombol tutup
  untuk kembali ke papan.

## Yang bisa dilakukan

### Sapaan

Bagian atas papan menampilkan sapaan yang mengikuti waktu, misalnya
"Selamat Pagi, Latief". Buka pengaturan untuk mengganti nama dan memilih
sapaan otomatis, Pagi, Siang, Malam, atau teks custom.

### Hewan

Pilih Calico, Kitsune, atau Bebek lewat panel pengaturan. Hewan itu berjalan
bolak-balik di atas rak papan, berhenti sebentar di ujung, lalu berlari kecil
sebelum berjalan lagi. Pilihan tersimpan otomatis bersama data lain.

### Tugas hari ini

- Klik kotak di kiri untuk menandai tugas selesai.
- Klik teks tugas untuk mengubahnya, lalu tekan `Enter`.
- Klik tanda `x` di kanan untuk menghapus tugas.
- Tombol `+` di bawah daftar menambah tugas baru. Maksimal 8 tugas.

### Kalender dan agenda

- Panah kiri/kanan di atas kalender untuk pindah bulan.
- Klik tanggal untuk memilihnya. Agenda baru disimpan pada tanggal itu.
  Tanggal yang sudah lewat tidak bisa dipakai untuk agenda baru.
- Isi kolom acara di bawah, lalu klik `+`.
- Contoh: `14:30 rapat` akan dipecah menjadi jam `14:30` dan judul `rapat`.
- Agenda yang akan datang tampil dengan label `HARI INI`, `BESOK`, atau
  tanggal singkat.

### Kalender Google

- Buka Google Calendar di browser, pilih kalender, lalu buka
  **Setelan kalender > Integrasikan kalender**.
- Salin **Alamat rahasia dalam format iCal** (berakhiran `.ics`).
- Buka panel pengaturan Papan Kerja, klik **Impor kalender**, tempel
  tautan, lalu tekan `Enter`.
- Papan mengambil acara untuk 90 hari ke depan, maksimal 250 acara.
- Agenda yang kamu tulis sendiri tidak diubah. Saat mengimpor ulang,
  acara hasil impor sebelumnya diganti dengan yang baru.
- Tombol **Hapus impor** membuang acara hasil impor tanpa menyentuh
  agenda manual.
- Internet hanya dibutuhkan saat impor. Tautan disimpan supaya kamu bisa
  mengimpor ulang dengan cepat.

### Radio fokus

- Pilih mode **fokus** (25 menit), **istirahat** (5 menit), atau
  **istirahat+** (15 menit).
- Tombol play memulai atau menjeda. Tombol panah memulai ulang sesi.
- Setiap empat sesi fokus, papan menawarkan istirahat panjang.
- Jumlah sesi dan menit fokus hari ini tampil di kartu kemajuan.

### Catatan tempel

- Klik `+ catatan tempel` di papan untuk menambah catatan (maksimal 5).
- Geser kartu untuk memindahkannya. Posisi terakhir diingat.
- Klik teks untuk mengubah, klik bulatan warna untuk mengganti warna, dan
  klik `×` kecil di pojok kiri bawah untuk menghapus.
- Catatan juga bisa ditambah atau dihapus lewat panel pengaturan.

### Polaroid

- Klik salah satu foto polaroid untuk memilih gambar dari komputer.
- Foto ditampilkan utuh. Kalau bentuk fotonya tidak persegi, ruang kosong
  di sekeliling foto diisi warna kertas seperti polaroid asli.
- Klik kanan foto untuk membuka panel **atur foto**. Panel itu bisa
  memilih polaroid 1, 2, atau 3, menggeser posisi, memperbesar,
  mengembalikan posisi ke tengah, atau menghapus foto.
- Tombol **Hapus** perlu diklik dua kali. Setelah dihapus, ilustrasi awal
  polaroid muncul lagi.
- Foto asli tidak dipindahkan atau diubah. Papan menyimpan salinan kecil
  untuk ditampilkan.

### Jurnal

- Klik tombol `jurnal` di kanan bawah papan.
- Pilih suasana hati, isi tiga hal yang kamu syukuri, dan tulis cerita hari
  itu. Tekan `Enter` saat mengedit untuk menyimpan.
- Gunakan `kemarin` dan `besok` untuk berpindah hari. Tanggal yang belum
  terjadi tidak bisa dibuka.
- Titik kecil di kalender mini menandai hari yang sudah punya catatan.
- Klik di luar buku atau tombol `x` untuk menutup jurnal.

### Panel musik Spotify

- Kartu now-playing di layar TV kecil menampilkan sampul, judul, artis,
  album, waktu, dan progres lagu Spotify yang sedang diputar.
- Tombol putar/jeda, sebelumnya/berikutnya, acak, dan ulangi mengontrol
  Spotify yang sedang aktif.
- Panel mengikuti sesi media Windows. Saat Spotify memutar lagu, Spotify
  yang tampil; Spotify Web di browser juga bisa tampil.
- Klik sampul atau tombol hijau `BUKA SPOTIFY` untuk membuka aplikasi
  Spotify. Kalau aplikasi belum terpasang, Spotify Web akan dibuka.
- Tidak perlu akun tambahan, API key, OAuth, atau proses pembantu. Panel
  hanya membaca metadata yang sudah disediakan Windows dan Spotify.

### Langit

Jendela langit di pojok kanan bawah mengikuti jam komputer. Pagi berwarna
matahari terbit, siang matahari tinggi, sore matahari terbenam, dan malam
gelap berbintang. Tidak perlu internet atau pengaturan tambahan.

### Motto dan kemajuan

- Klik kartu motto untuk mengganti kalimat penyemangat.
- Kartu kemajuan menampilkan sesi fokus, menit fokus, dan tugas selesai
  hari ini.

### Pengaturan

Klik ikon roda gigi di atas papan untuk membuka panel pengaturan.

- **Sapaan** mengubah nama dan memilih sapaan otomatis, Pagi, Siang,
  Malam, atau Custom.
- **Buka folder data** membuka lokasi berkas data di Explorer.
- **Reset data contoh** mengembalikan tugas, agenda, catatan, jurnal, dan
  kemajuan fokus ke contoh awal. Foto polaroid, pilihan hewan, serta
  pengaturan desktop/taskbar tetap. Klik dua kali untuk memastikan.
- **Sembunyikan ikon desktop** membuat desktop lebih bersih. Latar papan
  tetap terlihat. Klik lagi untuk menampilkan ikon.
- **Taskbar** bawaannya selalu tampil. Klik tombolnya untuk memilih
  auto-hide, lalu klik lagi untuk menampilkan taskbar seperti semula.
- **Hewan** memilih Calico, Kitsune, atau Bebek yang berjalan di rak papan.
- **Tambah catatan** membuat slot catatan baru.
- **Hapus semua catatan** menghapus seluruh catatan tempel.
- **Impor kalender** membuka kotak untuk menempel tautan iCal Google
  Calendar.
- **Hapus impor** membuang acara hasil impor; agenda manual tetap ada.
- **Buka panduan** membuka `Panduan.txt`.
- **Tutup pengaturan** menutup panel.

## Data dan cadangan

Semua data disimpan di:

```
%APPDATA%\Rainmeter\PapanKerja.data.lua
```

Berkas itu berisi tabel Lua sederhana dan menyimpan data serta kemajuan
per pengguna Windows. Untuk mencadangkan, tutup Rainmeter lalu salin berkas
tersebut ke tempat lain. Jangan mengeditnya saat Rainmeter sedang berjalan.

Paket `.rmskin` tidak membawa berkas data. Jadi saat dipasang di komputer
atau laptop lain, Papan Kerja mulai dengan data contoh dan kemajuan nol.
Kalau ingin memindahkan data, salin berkas di atas ke folder yang sama di
komputer baru.

Pengaturan foto polaroid disimpan terpisah di:

```
%APPDATA%\Rainmeter\PapanKerja.foto\
```

Foto asli tetap di folder asalnya. Papan hanya menyimpan salinan kecil
untuk ditampilkan. Menghapus foto lewat panel tidak menghapus foto asli.

Tautan iCal yang terakhir dipakai juga disimpan di berkas data yang sama.
Data tidak dikirim ke mana pun. Tidak ada akun, server, atau telemetri.
Saat impor kalender, Papan Kerja hanya mengunduh berkas `.ics` dari tautan
yang kamu tempel; tautan itu tidak dikirim ke pihak lain.

## Mengatur tampilan

Papan menyesuaikan sendiri ukuran layar saat dimuat. Desain aslinya
1920 x 1080, lalu seluruh isi papan diperkecil atau diperbesar dengan
rasio yang sama sampai muat di layar. Teks, gambar, dan area klik ikut
menyesuaikan, jadi tidak perlu mengatur resolusi atau skala Windows.

- Papan muncul di monitor utama secara default dan dipusatkan. Kalau
  rasionya bukan 16:9, akan ada tepi kosong tipis di atas/bawah atau
  kiri/kanan.
- Untuk pindah ke monitor lain, buka **Pengaturan** lalu klik
  **pindah monitor x/y** di bagian *Desktop & Hewan*, atau klik kanan
  papan lalu pilih **Pindah monitor**. Papan, panel, catatan, dan hewan
  ikut pindah dan memakai skala monitor itu. Pilihan terakhir diingat.
- Panel pengaturan, jurnal, atur foto, catatan, dan hewan memakai skala
  yang sama supaya tetap sejajar dengan papan.
- Papan memakai latar penuh sesuai layar, jadi wallpaper Windows tidak
  terlihat saat papan aktif. Latar itu sudah menyatu dengan desain papan.

## Tips dan masalah umum

**Papan tidak terlihat.**
Tekan `Win + D`. Papan sengaja berada di lapisan desktop agar tidak
mengganggu jendela lain.

**Kotak isian tidak muncul saat pertama diklik.**
Ini kadang terjadi setelah skin dimuat ulang. Klik sekali lagi.

**Jendela pilih foto tidak terlihat.**
Jendela itu bisa terbuka di belakang aplikasi lain. Tekan `Alt + Tab` atau
lihat taskbar, lalu pilih jendela **Pilih foto untuk polaroid**.

**Foto polaroid tidak bisa digeser.**
Perbesar dulu fotonya lewat panel **atur foto**. Saat foto masih utuh,
memang belum ada bagian yang perlu digeser.

**Ikon desktop tidak mau disembunyikan.**
Pastikan Rainmeter berjalan sebagai pengguna yang sama dan tidak dijalankan
sebagai administrator. Kalau masih gagal, sembunyikan ikon lewat klik kanan
desktop > **View** > **Show desktop icons**.

**Spotify tidak terbuka.**
Kalau aplikasi Spotify terpasang, panel akan membukanya. Kalau belum,
panel membuka Spotify Web di browser default. Pastikan komputer terhubung
ke internet untuk Spotify Web.

**Impor kalender gagal.**
Pastikan tautan diawali `https://`, berakhiran `.ics`, dan bisa dibuka di
browser. Tautan `webcal://` juga diterima dan diubah otomatis. Kalau server
menolak, coba salin ulang alamat iCal dari Google Calendar. Impor butuh
koneksi internet; agenda yang sudah ada tidak berubah kalau impor gagal.

**Panel musik kosong atau tidak mau dikontrol.**
Pastikan Spotify sedang memutar lagu, bukan dijeda. Panel mengikuti sesi
media Windows; kalau aplikasi lain sedang memutar media, aplikasi itu yang
tampil. Papan tidak memutar audio sendiri, jadi suara tetap diatur di
Spotify.

**Kemajuan fokus atau tugas tidak muncul di komputer lain.**
Itu normal. Data dan kemajuan disimpan per pengguna Windows di komputer
masing-masing, bukan di dalam paket. Instalasi baru mulai dari data contoh
dan kemajuan nol. Kalau ingin membawa data lama, salin
`%APPDATA%\Rainmeter\PapanKerja.data.lua` dari komputer lama ke folder yang
sama di komputer baru. Tombol **Reset data contoh** mengembalikan data dan
kemajuan di komputer ini ke contoh awal.

**Teks terlihat kecil atau terpotong.**
Papan menyesuaikan ukuran layar otomatis. Kalau tampilan masih aneh,
tutup Rainmeter, hapus folder skin lama, lalu pasang ulang paket. Pastikan
Rainmeter 4.5.28 atau lebih baru sudah terpasang.

## Menghapus

1. Buka pengaturan Papan Kerja dan tampilkan kembali ikon desktop.
2. Buka Rainmeter > **Manage**, pilih `PapanKerja`, lalu **Unload**.
3. Hapus folder `PapanKerja` dari folder Skins Rainmeter.
4. Kalau ingin menghapus data, hapus juga
   `%APPDATA%\Rainmeter\PapanKerja.data.lua`.
5. Kalau ingin menghapus pengaturan foto, hapus folder
   `%APPDATA%\Rainmeter\PapanKerja.foto`. Foto asli tidak ikut terhapus.

## Lisensi dan kredit

Papan Kerja adalah bagian dari koleksi **BoardLand** oleh Latief Ahmad.
Desain, teks, dan gambar skin dilisensikan di bawah
[CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). Kamu boleh
memakai, menyalin, dan mengubah skin untuk keperluan nonkomersial dengan
mencantumkan kredit. Penggunaan komersial memerlukan izin. Teks lisensi
lengkap ada di `@Resources\Lisensi.txt` di dalam folder skin.

Font yang disertakan memiliki lisensi masing-masing:

- **Chewy** oleh Font Diner, Inc DBA Sideshow (Apache License 2.0).
- **Fredoka** oleh The Fredoka Project Authors (SIL Open Font License 1.1).
- **VT323** oleh The VT323 Project Authors (SIL Open Font License 1.1).

Teks lisensi font ada di `@Resources\Fonts\Lisensi-Font.txt`.

Rainmeter adalah perangkat lunak terpisah dan tidak disertakan dalam paket
ini. Unduh Rainmeter dari situs resminya.

## Versi

**1.1.1** - Desember 2026

- Lisensi CC BY-NC 4.0 dipakai seragam oleh semua skin.
- Skala otomatis monitor disamakan dengan BluePastel dan Pojok Kerja.
- Kebutuhan minimum memakai Rainmeter 4.5.28, versi stabil.

Selamat bekerja. Sedikit-sedikit, lama-lama menjadi bukit.
