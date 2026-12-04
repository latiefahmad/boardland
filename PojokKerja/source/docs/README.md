# Pojok Kerja 1.1.1

Pojok Kerja adalah sudut kerja digital untuk desktop Windows. Satu layar
berisi jam, ruangan yang berubah mengikuti waktu, lampu meja, tugas, event,
timer fokus, empat kartu berkas, pintasan aplikasi, empat buku pintasan
folder, empat papan catatan, kata hari ini, kalkulator, dan akuarium kecil
di bawah papan.

Dibuat dengan Rainmeter. Tanpa akun, tanpa langganan, dan tanpa internet.
Semua data tersimpan lokal di komputer kamu. Pojok Kerja adalah skin
mandiri: ia tidak membaca data atau gambar dari skin lain. Karena memakai
seluruh layar, jalankan Pojok Kerja sendiri, bukan bersama skin layar penuh
lain.

Tidak ada hewan peliharaan di Pojok Kerja. Sebagai gantinya ada akuarium
dengan ikan kecil, gelembung, dan tanaman air. Ikan bisa diberi makan
dengan mengklik titik mana pun di dalam akuarium.

## Sekilas

- Resolusi: menyesuaikan layar otomatis (desain dasar **1920 x 1080**)
- Mendukung beberapa monitor; papan diskalakan otomatis agar muat
- Rainmeter **4.5.28** atau lebih baru
- Windows 10/11 64-bit
- Data tersimpan lokal di `%APPDATA%\Rainmeter\PojokKerja.data.lua`
- Tanpa audio latar, tanpa akun, dan tanpa sinkronisasi cloud
- Perubahan latar dan lampu dibuat memudar halus, jadi tidak berkedip
- Kalkulator membuka aplikasi Kalkulator bawaan Windows
- Paket `.rmskin` tidak membawa data pengguna; data contoh dibuat saat
  pertama kali dijalankan

## Isi folder

| Berkas | Keterangan |
| --- | --- |
| `PojokKerja_1.1.1.rmskin` | Paket skin yang dipasang lewat Rainmeter |
| `CARA-INSTALL.txt` | Langkah pemasangan singkat |
| `Panduan.txt` | Panduan singkat pemakaian |
| `README.md` | Berkas yang sedang kamu baca |
| `PojokKerja_1.1.1.rmskin.sha256` | Checksum untuk memeriksa keutuhan paket |

## Cara memasang

Untuk pemasangan baru, kamu hanya perlu:

1. Rainmeter **4.5.28** atau lebih baru dari [rainmeter.net](https://www.rainmeter.net/).
2. Berkas `PojokKerja_1.1.1.rmskin`.

Tidak perlu membawa folder proyek, berkas data, atau gambar. Paket sudah
berisi seluruh skin, font, gambar, dan skrip.

1. Pasang Rainmeter 4.5.28 atau lebih baru.
2. Klik dua kali `PojokKerja_1.1.1.rmskin`.
3. Di jendela pemasang, biarkan opsi **Muat skin setelah pemasangan**
   tercentang.
4. Klik **Pasang**.
5. Pojok Kerja akan muncul di desktop. Kalau jendela lain sedang terbuka,
   tekan `Win + D` atau klik area kosong desktop.

Kalau Pojok Kerja sudah pernah terpasang dan kamu memasang ulang, tutup
Rainmeter dulu lewat ikon tray supaya berkas lama bisa dicadangkan dengan
aman.

Paket ini tidak ditandatangani secara digital. Kalau Windows SmartScreen
menampilkan peringatan, pilih **More info** lalu **Run anyway**. Kamu juga
bisa memeriksa checksum dengan perintah:

```powershell
Get-FileHash .\PojokKerja_1.1.1.rmskin -Algorithm SHA256
```

Bandingkan hasilnya dengan isi berkas `.sha256`.

## Melihat pojok

Pojok Kerja berjalan di lapisan desktop, di bawah jendela aplikasi lain.
Itu sebabnya pojok hanya terlihat saat desktop ditampilkan.

- Tekan `Win + D` untuk menampilkan desktop.
- Klik ikon roda gigi di bagian atas papan untuk membuka pengaturan.
- Panel pengaturan adalah jendela terpisah yang selalu tampil di atas
  pojok. Tutup dengan tombol `x` di kanan atas atau tombol **selesai**.

## Yang bisa dilakukan

### Sapaan dan jam

Bagian atas meja menampilkan sapaan yang mengikuti waktu, jam besar, dan
tanggal lengkap. Nama bisa diganti lewat panel pengaturan.

### Ruangan dan lampu

Ruangan berganti mengikuti jam komputer dan dibuat memudar halus, bukan
berkedip:

| Waktu | Suasana |
| --- | --- |
| 05.00 - 09.59 | pagi |
| 10.00 - 14.59 | siang |
| 15.00 - 17.59 | sore |
| 18.00 - 04.59 | malam |

Lampu meja menyala otomatis saat sore dan malam, lalu mati pada pagi
sampai siang. Klik lampu untuk menyalakan atau mematikannya. Di
pengaturan, mode lampu bisa diganti menjadi **Otomatis**, **Nyala**, atau
**Mati**. Perubahan lampu memudar halus.

### Akuarium

Akuarium kecil duduk di bawah papan, di sisi kiri meja. Ikan berenang
bolak-balik, gelembung naik, dan tanaman air bergoyang pelan.

- Klik titik mana pun di dalam akuarium untuk memberi makan. Pelet muncul
  di titik klik, lalu jatuh dan ikan mendekatinya.
- Klik kanan akuarium untuk mengganti nama pada labelnya (maksimal 18
  karakter). Nama awal: **akuarium**.
- Buka pengaturan untuk mematikan **animasi ikan dan gelembung**. Akuarium
  tetap terlihat, tetapi ikan dan gelembung disembunyikan.
- Saat animasi dimatikan, klik akuarium hanya menampilkan pesan singkat.

### Tugas hari ini

- Klik kotak di kiri untuk menandai tugas selesai atau belum.
- Klik teks tugas untuk mengubahnya, lalu tekan `Enter`.
- Klik tanda `x` di kanan untuk menghapusnya.
- Tombol `+ tambah tugas` menambah tugas baru. Maksimal 5 tugas.
- Bilah kemajuan di atas daftar menunjukkan berapa tugas yang sudah selesai.

### Event

Event menampilkan tiga acara terdekat.

- Klik baris acara untuk membuka kalender dan pemilih jam.
- Klik kanan baris acara untuk mengubah judulnya.
- Klik tengah baris acara atau klik tanda `x` di kanan untuk menghapusnya.
- Tombol `+ tambah acara` membuka kalender, lalu meminta judul acara.

Pemilih jadwal memakai kalender Windows. Pilih tanggal, atur jam, lalu klik
**Pilih**. Setelah itu tulis judul acara dan tekan `Enter`. Acara dengan
tanggal yang sudah lewat tidak ditampilkan di daftar Event.

### Timer fokus

- Klik angka timer atau tombol hijau **mulai** untuk memulai atau menjeda.
- Klik tombol kuning **ulang** untuk mengembalikan timer ke durasi fokus.
- Durasi fokus diatur di pengaturan, dari 5 sampai 180 menit.
- Saat timer habis, timer berhenti dan pesan istirahat muncul di baris
  sapaan.

### Kartu berkas

- Ada empat kartu berkas di papan, tersusun dua kali dua.
- Klik kartu untuk membuka berkasnya. Kartu kosong akan membuka pemilih
  berkas.
- Klik kanan kartu untuk memilih atau mengganti berkas.
- Klik tengah kartu atau klik tanda `x` kecil di pojok kartu untuk
  melepas berkas dari kartu itu.
- Kartu kosong bertuliskan "Pilih berkas" sampai kamu memilih berkas.
- Ikon kartu mengikuti ikon berkas dari Windows. Kalau ikon tidak bisa
  dibaca, dipakai ikon jenis berkas (PDF, dokumen, gambar, dan seterusnya).
- Berkas asli tidak dipindahkan atau diubah. Pojok Kerja hanya menyimpan
  jalurnya.

### Aplikasi

- Empat pintasan aplikasi tersedia di bangku depan.
- Klik ikon untuk membuka aplikasi.
- Klik kanan ikon untuk memilih aplikasi lain.
- Klik tengah ikon untuk mengganti namanya.
- Ikon aplikasi diambil otomatis dari Windows, termasuk ikon di dalam
  berkas pintasan `.lnk`. Kalau ikon tidak bisa dibaca, dipakai ikon
  cadangan.
- Pintasan bawaan memakai aplikasi standar Windows: Browser, Berkas
  (Explorer), Catatan (Notepad), dan Pengaturan.

### Buku pintasan folder

Empat buku di kiri bawah adalah pintasan folder. Setiap buku punya label
krem di punggungnya yang miring mengikuti bentuk buku.

- Klik buku untuk membuka foldernya. Buku kosong akan membuka pemilih
  folder.
- Klik kanan buku untuk memilih atau mengganti folder.
- Klik tengah buku untuk mengosongkan pintasan.
- Label buku mengikuti nama folder yang dipilih.
- Pintasan bawaan: Dokumen, Unduhan, Gambar, dan Musik.
- Buku tidak bisa digeser; posisinya tetap di atas meja.

### Papan catatan

Empat kertas di bawah kartu berkas adalah papan catatan.

- Klik salah satu papan untuk menulis atau mengubah catatannya, lalu tekan
  `Enter`.
- Setiap papan menyimpan catatan sendiri.
- Kosongkan teks untuk mengosongkan papan itu.
- Catatan disimpan otomatis bersama data lain.

### Kata hari ini

- Klik kartu kata untuk memilih kalimat penyemangat secara acak.
- Klik kanan kartu kata untuk menulis kalimat sendiri (maksimal 120
  karakter). Ukuran huruf menyesuaikan agar tidak ada kata terpotong.
- Kosongkan isian kata untuk kembali ke daftar acak.

### Kalkulator

Klik badan kalkulator di meja untuk membuka aplikasi Kalkulator Windows.
Pojok Kerja tidak membuat kalkulator sendiri; aplikasi bawaan Windows yang
dibuka.

### Pindah monitor

Pojok Kerja bisa dipakai di monitor kedua atau ketiga.

- Klik kanan papan, buka **Custom skin actions**, lalu pilih **Pindah monitor**.
- Atau klik link **pindah monitor** di panel pengaturan.
- Menu **Display monitor** bawaan Rainmeter tidak dipakai; Pojok Kerja
  mengatur skala dan posisinya sendiri.
- Papan berpindah ke monitor berikutnya dan diskalakan otomatis agar muat
  penuh. Di monitor 1366 x 768, skala yang dipakai sekitar 71%.
- Pilihan monitor disimpan, jadi tetap dipakai setelah refresh atau
  Rainmeter dijalankan ulang.
- Panel pengaturan ikut pindah dan tetap 100% selama layarnya cukup.
- Kalau monitor tambahan dilepas, Pojok Kerja kembali ke monitor utama.

## Pengaturan

Klik ikon roda gigi di bagian atas papan untuk membuka panel pengaturan.

- **Nama panggilan** mengubah nama yang tampil di jam dan sapaan.
- **Suasana latar** memilih **Auto**, **Pagi**, **Siang**, **Sore**, atau
  **Malam**. Mode Auto mengikuti jam komputer.
- **Lampu meja** memilih **Auto**, **Nyala**, atau **Mati**.
- **Akuarium** menyalakan atau mematikan animasi ikan dan gelembung.
- **Taskbar** memilih **Tampil** atau **Auto sembunyi**. Ini mengatur
  taskbar Windows yang asli, dan pilihannya tersimpan.
- **Pindah monitor** memindahkan papan dan panel ke monitor berikutnya.
- **Timer fokus** mengurangi atau menambah 5 menit (5 sampai 180 menit).
- **Buka folder data** membuka lokasi berkas data di Explorer.
- **Selesai** menyimpan perubahan dan menutup panel.

Perubahan langsung diterapkan ke papan dan disimpan otomatis.

## Data dan cadangan

Semua data disimpan di:

```
%APPDATA%\Rainmeter\PojokKerja.data.lua
```

Berkas itu berisi tabel Lua sederhana dan menyimpan data serta kemajuan
per pengguna Windows. Untuk mencadangkan, tutup Rainmeter lalu salin berkas
tersebut ke tempat lain. Jangan mengeditnya saat Rainmeter sedang berjalan.

Berkas pilihan sementara dari jendela pilih berkas, aplikasi, atau folder:

```
%APPDATA%\Rainmeter\PojokKerja.pilihan.txt
```

Berkas sementara dari pemilih tanggal dan jam:

```
%APPDATA%\Rainmeter\PojokKerja.waktu.txt
```

Berkas itu dibuat dan dihapus otomatis oleh Pojok Kerja. Kalau jendela
pilihan dibatalkan, data tidak berubah.

Paket `.rmskin` tidak membawa berkas data. Jadi saat dipasang di komputer
atau laptop lain, Pojok Kerja mulai dengan data contoh. Kalau ingin
memindahkan data, salin berkas `PojokKerja.data.lua` ke folder yang sama di
komputer baru. Data bersifat opsional: Pojok Kerja tetap berjalan tanpa
berkas itu dan akan membuat data contoh baru.

## Tips dan masalah umum

- Jika kotak isian tidak muncul saat pertama diklik, klik sekali lagi. Ini
  kadang terjadi setelah skin dimuat ulang.
- Jika Pojok Kerja tertutup jendela lain, klik desktop atau tekan `Win + D`.
- Jika taskbar Windows tiba-tiba tersembunyi, buka pengaturan dan pilih
  **Tampil** pada bagian Taskbar.
- Saat memilih berkas, aplikasi, atau folder, jendela pilihan Windows bisa
  terbuka di belakang. Tekan `Alt + Tab` atau cek taskbar.
- Kalau jendela pilihan ditutup, tidak ada yang berubah. Coba klik kanan
  lagi.
- Pojok Kerja memakai seluruh layar. Jika skin layar penuh lain juga aktif,
  nonaktifkan salah satunya supaya tidak saling menutupi.
- Pojok Kerja mendeteksi monitor dan menyesuaikan zoom otomatis. Di
  monitor 1366 x 768, papan memakai skala sekitar 71% agar muat penuh.
  Gunakan **Pindah monitor** lewat klik kanan atau panel pengaturan.
  Kalau monitor tambahan dilepas, papan kembali ke monitor utama.
- Data tersimpan di komputer ini. Di komputer lain angkanya mulai dari
  contoh awal.
- Rainmeter 4.5.28 atau lebih baru diperlukan.

## Lisensi dan kredit

Pojok Kerja adalah bagian dari koleksi **BoardLand** oleh Latief Ahmad.
Desain, teks, dan gambar skin dilisensikan di bawah
[CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). Kamu boleh
memakai, menyalin, dan mengubah skin untuk keperluan nonkomersial dengan
mencantumkan kredit. Penggunaan komersial memerlukan izin. Teks lisensi
lengkap ada di `@Resources\Lisensi.txt` di dalam folder skin.

Font yang disertakan memiliki lisensi masing-masing: Chewy (Apache License
2.0), Fredoka dan VT323 (SIL Open Font License 1.1). Teks lisensi font ada
di `@Resources\Fonts\Lisensi-Font.txt`.

Dibuat dengan [Rainmeter](https://www.rainmeter.net/).

Selamat bekerja. Sedikit-sedikit, lama-lama menjadi bukit.
