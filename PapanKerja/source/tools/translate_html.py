# -*- coding: utf-8 -*-
"""Terjemahkan desktop-peg.html dari Melayu ke Indonesia."""
from pathlib import Path
import re

p = Path(__file__).resolve().parents[1] / "design" / "desktop-peg.html"
s = p.read_text(encoding="utf-8")

# Pasangan frasa spesifik (diterapkan lebih dulu).
R = [
    ('<html lang="ms">', '<html lang="id">'),

    # komentar desain
    ('/* VOICE: ceria, comel, macam sudut meja yang dihias sendiri',
     '/* VOICE: ceria, menggemaskan, seperti sudut meja yang dihias sendiri'),
    ('IDEA: papan pegboard kuning di dinding: rak, papan klip, polaroid, nota lekat, kalendar, radio fokus',
     'IDEA: papan pegboard kuning di dinding: rak, papan klip, polaroid, catatan tempel, kalender, radio fokus'),
    ('PICTURE: seluruh skrin ialah satu ilustrasi; setiap alat ialah objek di atas papan',
     'PICTURE: seluruh layar adalah satu ilustrasi; setiap alat adalah objek di atas papan'),
    ('COLOUR and TYPE: kuning mustard, merah radio, merah jambu, biru langit; Chewy (kartun), Fredoka, VT323 untuk skrin LCD',
     'COLOUR and TYPE: kuning mustard, merah radio, merah muda, biru langit; Chewy (kartun), Fredoka, VT323 untuk layar LCD'),
    ('LAYOUT: pentas 1600×900 yang diskala penuh skrin; di telefon objek bertindan dalam satu lajur */',
     'LAYOUT: panggung 1600×900 yang diskalakan penuh layar; di ponsel objek bertumpuk dalam satu kolom */'),
    ('<!-- tarikh & jam -->', '<!-- tanggal & jam -->'),
    ('<!-- pokok menjalar -->', '<!-- tanaman menjalar -->'),
    ('<!-- pasu bunga -->', '<!-- pot bunga -->'),
    ('<!-- bekas pensel -->', '<!-- tempat pensil -->'),
    ('<!-- mug senyum -->', '<!-- mug tersenyum -->'),
    ('<!-- buku bertindan -->', '<!-- buku bertumpuk -->'),
    ('<!-- papan klip tugasan -->', '<!-- papan klip tugas -->'),
    ('<!-- nota lekat (boleh dialih) -->', '<!-- catatan tempel (bisa digeser) -->'),
    ('<!-- rak bawah, kucing, butang nota -->', '<!-- rak bawah, kucing, tombol catatan -->'),
    ('<!-- kalendar & agenda -->', '<!-- kalender & agenda -->'),
    ('<!-- kad moto -->', '<!-- kartu motto -->'),
    ('<!-- tingkap matahari terbenam -->', '<!-- jendela matahari terbenam -->'),
    ('/* ---------- kucing piksel ---------- */', '/* ---------- kucing piksel ---------- */'),
    ('/* ---------- kalendar & agenda ---------- */', '/* ---------- kalender & agenda ---------- */'),
    ('/* ---------- radio fokus: pemasa ---------- */', '/* ---------- radio fokus: pengatur waktu ---------- */'),
    ('/* ---------- radio fokus: bunyi alam ---------- */', '/* ---------- radio fokus: suara alam ---------- */'),
    ('/* ---------- kemajuan ---------- */', '/* ---------- kemajuan ---------- */'),
    ('/* ---------- kad kata semangat ---------- */', '/* ---------- kartu kata semangat ---------- */'),
    ('/* ---------- mula ---------- */', '/* ---------- mulai ---------- */'),

    # UI statis
    ('>Memuatkan…<', '>Memuat…<'),
    ('>Pasang sebagai app<', '>Pasang sebagai aplikasi<'),
    ('aria-label="Senarai tugasan"', 'aria-label="Daftar tugas"'),
    ('>tugasan hari ini<', '>tugas hari ini<'),
    ('placeholder="tambah tugasan…"', 'placeholder="tambah tugas…"'),
    ('aria-label="Tugasan baharu"', 'aria-label="Tugas baru"'),
    ('title="Klik untuk tukar gambar"', 'title="Klik untuk ganti gambar"'),
    ('aria-label="Buang gambar"', 'aria-label="Hapus gambar"'),
    ('aria-label="Tukar kata-kata"', 'aria-label="Ganti kata-kata"'),
    ('title="Tukar kata-kata"', 'title="Ganti kata-kata"'),
    ('+ nota lekat', '+ catatan tempel'),
    ('aria-label="Kalendar dan agenda"', 'aria-label="Kalender dan agenda"'),
    ('aria-label="Bulan sebelum"', 'aria-label="Bulan sebelumnya"'),
    ('aria-label="Bulan seterusnya"', 'aria-label="Bulan berikutnya"'),
    ('aria-label="Sambung Google Calendar"', 'aria-label="Hubungkan Google Calendar"'),
    ('title="Google Calendar"', 'title="Google Calendar"'),
    ('>Sambung Google Calendar<', '>Hubungkan Google Calendar<'),
    ('Tampal pautan <i>Web app</i> daripada skrip Google anda. Acara akan dikemas kini setiap 15 minit (baca sahaja).',
     'Tempel tautan <i>Web app</i> dari skrip Google kamu. Acara akan diperbarui setiap 15 menit (hanya baca).'),
    ('aria-label="Pautan skrip Google"', 'aria-label="Tautan skrip Google"'),
    ('>Putus<', '>Putuskan<'),
    ('>Sambung<', '>Hubungkan<'),
    ('aria-label="Tarikh"', 'aria-label="Tanggal"'),
    ('aria-label="Tambah acara"', 'aria-label="Tambah acara"'),
    ('>Taklimat mingguan<', '>Pengarahan mingguan<'),
    ('"Taklimat mingguan"', '"Pengarahan mingguan"'),
    ('>Hantar laporan<', '>Kirim laporan<'),
    ('"Hantar laporan"', '"Kirim laporan"'),
    ('>Latihan bulanan<', '>Pelatihan bulanan<'),
    ('"Latihan bulanan"', '"Pelatihan bulanan"'),
    ('aria-label="Radio fokus — pemasa Pomodoro"', 'aria-label="Radio fokus — pengatur waktu Pomodoro"'),
    ('FM · SENYAP', 'FM · HENING'),
    ('>rehat+<', '>istirahat+<'),
    ('>rehat<', '>istirahat<'),
    ("l:'REHAT PANJANG'", "l:'ISTIRAHAT PANJANG'"),
    ("l:'REHAT'", "l:'ISTIRAHAT'"),
    ('aria-label="Set semula"', 'aria-label="Atur ulang"'),
    ('aria-label="Mula"', 'aria-label="Mulai"'),
    ('aria-label="Langkau"', 'aria-label="Lewati"'),
    ('>stesen ▸<', '>stasiun ▸<'),
    ('aria-label="Kelantangan"', 'aria-label="Volume"'),
    ('aria-label="Saluran sebelum"', 'aria-label="Saluran sebelumnya"'),
    ('aria-label="Saluran seterusnya"', 'aria-label="Saluran berikutnya"'),
    ('TIADA SALURAN', 'TIDAK ADA SALURAN'),
    ('Main sendiri (senyap) bila desktop dibuka', 'Putar otomatis (hening) saat desktop dibuka'),
    ('aria-label="Henti"', 'aria-label="Hentikan"'),
    ('Buang saluran ini', 'Hapus saluran ini'),
    ('aria-label="Tambah saluran"', 'aria-label="Tambah saluran"'),
    ('title="Tambah saluran"', 'title="Tambah saluran"'),
    ('placeholder="tampal pautan YouTube…"', 'placeholder="tempel tautan YouTube…"'),
    ('aria-label="Pautan YouTube"', 'aria-label="Tautan YouTube"'),
    ('nama saluran (pilihan)', 'nama saluran (opsional)'),
    ('placeholder="tulis sesuatu…"', 'placeholder="tulis sesuatu…"'),
    ('>‹ semalam<', '>‹ kemarin<'),
    ('>esok ›<', '>besok ›<'),
    ('Apa perasaan anda hari ini?', 'Bagaimana perasaanmu hari ini?'),
    ('Saya bersyukur untuk…', 'Aku bersyukur untuk…'),
    ('placeholder="Tulis apa sahaja yang berlaku hari ini…"', 'placeholder="Tulis apa saja yang terjadi hari ini…"'),
    ('aria-label="Cerita hari ini"', 'aria-label="Cerita hari ini"'),
    ('aria-label="Tutup jurnal"', 'aria-label="Tutup jurnal"'),
    ('aria-label="Tukar gambar 1"', 'aria-label="Ganti gambar 1"'),
    ('aria-label="Tukar gambar 2"', 'aria-label="Ganti gambar 2"'),
    ('aria-label="Tukar gambar 3"', 'aria-label="Ganti gambar 3"'),
    ('>sikit-sikit,<', '>sedikit-sedikit,<'),
    ('>lama-lama jadi bukit<', '>lama-lama menjadi bukit<'),

    # JS: tanggal
    ("const HARI=['Ahad','Isnin','Selasa','Rabu','Khamis','Jumaat','Sabtu'];",
     "const HARI=['Minggu','Senin','Selasa','Rabu','Kamis','Jumat','Sabtu'];"),
    ("const BULAN=['Januari','Februari','Mac','April','Mei','Jun','Julai','Ogos','September','Oktober','November','Disember'];",
     "const BULAN=['Januari','Februari','Maret','April','Mei','Juni','Juli','Agustus','September','Oktober','November','Desember'];"),
    ("const BLN=['Jan','Feb','Mac','Apr','Mei','Jun','Jul','Ogo','Sep','Okt','Nov','Dis'];",
     "const BLN=['Jan','Feb','Mar','Apr','Mei','Jun','Jul','Agu','Sep','Okt','Nov','Des'];"),
    ("const HDR=['IS','SE','RA','KH','JU','SA','AH']", "const HDR=['SN','SL','RB','KM','JM','SB','MG']"),

    # JS: data contoh
    ("t:'Semak dan balas e-mel penting'", "t:'Periksa dan balas email penting'"),
    ("t:'Rancang tugasan minggu depan'", "t:'Rencanakan tugas minggu depan'"),
    ("t:'Jangan lupa: mesyuarat Isnin 0900'", "t:'Jangan lupa: rapat Senin 09.00'"),
    ("t:'Idea: senarai semak sebelum cuti'", "t:'Ide: daftar periksa sebelum cuti'"),

    # JS: teks dinamis
    ("done+' daripada '+all.length+' selesai'", "done+' dari '+all.length+' selesai'"),
    ("'Belum ada tugasan'", "'Belum ada tugas'"),
    ('aria-label="Tanda selesai"', 'aria-label="Tandai selesai"'),
    ('aria-label="Teks tugasan"', 'aria-label="Teks tugas"'),
    ('aria-label="Padam"', 'aria-label="Hapus"'),
    ('aria-label="Tukar warna"', 'aria-label="Ganti warna"'),
    ('aria-label="Padam nota"', 'aria-label="Hapus catatan"'),
    ('title="Seret untuk alih"', 'title="Seret untuk geser"'),
    ('aria-label="Nota"', 'aria-label="Catatan"'),
    ('aria-label="Padam acara"', 'aria-label="Hapus acara"'),
    ('Tiada acara akan datang. Tambah di bawah.', 'Belum ada acara mendatang. Tambahkan di bawah.'),
    ("$('#atext').placeholder='acara… (cth: 14:30 mesyuarat)';", "$('#atext').placeholder='acara… (mis. 14:30 rapat)';"),

    # JS: status & sinkron
    ("status('disimpan')", "status('tersimpan')"),
    ("status('gagal simpan')", "status('gagal menyimpan')"),
    ("status(WALL?'disimpan dalam komputer ini':'disimpan')", "status(WALL?'tersimpan di komputer ini':'tersimpan')"),
    ("gstat('Kali terakhir: '+pad(d.getHours())+':'+pad(d.getMinutes()))", "gstat('Terakhir: '+pad(d.getHours())+':'+pad(d.getMinutes()))"),
    ("gstat('Segerak hanya berfungsi dalam versi kertas dinding (Lively).')", "gstat('Sinkronisasi hanya berfungsi di versi wallpaper (Lively).')"),
    ("gstat('Belum disambung.')", "gstat('Belum terhubung.')"),
    ("gstat('Menyegerak…')", "gstat('Menyinkronkan…')"),
    ("t:String(e.t||'(tiada tajuk)')", "t:String(e.t||'(tanpa judul)')"),
    ("gstat('Gagal sambung. Semak pautan dan akses \"Anyone\".')", "gstat('Gagal terhubung. Periksa tautan dan akses \"Anyone\".')"),
    ("gstat('Pautan tidak dikenali. Pastikan ia berakhir dengan /exec')", "gstat('Tautan tidak dikenali. Pastikan berakhir dengan /exec')"),
    ("gstat('Diputuskan.')", "gstat('Terputus.')"),

    # JS: TV
    ("'TIADA SALURAN'", "'TIDAK ADA SALURAN'"),
    ("Tekan <b>+ saluran</b> dan tampal pautan video atau senarai main YouTube.",
     "Tekan <b>+ saluran</b> dan tempel tautan video atau playlist YouTube."),
    ("Video main terus dalam versi kertas dinding.<br>", "Video dapat diputar langsung di versi wallpaper.<br>"),
    ("'pautan YouTube tidak sah — cuba lagi'", "'tautan YouTube tidak valid — coba lagi'"),

    # JS: kemajuan
    ("' sesi fokus'", "' sesi fokus'"),
    ("' minit fokus'", "' menit fokus'"),
    ("' minit'", "' menit'"),
    ("' tugasan selesai'", "' tugas selesai'"),
    ("'0 minit'", "'0 menit'"),
    ('0 tugasan selesai</span>', '0 tugas selesai</span>'),

    # JS: jurnal
    ("' patah perkataan'", "' kata'"),

    # JS: stasiun
    ("{n:'SENYAP'}", "{n:'HENING'}"),

    # JS: teks contoh
    ("S.sample?'Tugasan, nota dan agenda ialah contoh — ubah atau padam sesuka hati.'",
     "S.sample?'Tugas, catatan, dan agenda adalah contoh — ubah atau hapus sesuka hati.'"),

    # motto awal
    (">sedikit-sedikit,<", ">sedikit-sedikit,<"),

    # perbaikan frase motto yang tidak boleh terkena regex umum
    ("['rehat bila penat,','bukan berhenti']", "['istirahat bila lelah,','bukan berhenti']"),
    ("['hari ini penat,','esok bangga']", "['hari ini lelah,','besok bangga']"),
]

missing = []
for old, new in R:
    if old not in s:
        missing.append(old)
    s = s.replace(old, new)

# Kata umum yang aman diganti dengan batas kata.
SAFE = [
    (r'\btugasan\b', 'tugas'),
    (r'\bTugasan\b', 'Tugas'),
    (r'\bkalendar\b', 'kalender'),
    (r'\bKalendar\b', 'Kalender'),
    (r'\bpautan\b', 'tautan'),
    (r'\bPautan\b', 'Tautan'),
    (r'\bpadam\b', 'hapus'),
    (r'\bPadam\b', 'Hapus'),
    (r'\bnota\b', 'catatan'),
    (r'\bNota\b', 'Catatan'),
    (r'\bstesen\b', 'stasiun'),
    (r'\bkelantangan\b', 'volume'),
    (r'\bminit\b', 'menit'),
    (r'\btampal\b', 'tempel'),
    (r'\bTampal\b', 'Tempel'),
    (r'\bbutang\b', 'tombol'),
    (r'\bsegerak\b', 'sinkron'),
    (r'\bdiputuskan\b', 'terputus'),
    (r'\bmesyuarat\b', 'rapat'),
    (r'\bsemalam\b', 'kemarin'),
    (r'\bperkataan\b', 'kata'),
    (r'\btingkap\b', 'jendela'),
    (r'\bkad\b', 'kartu'),
    (r'\bpensel\b', 'pensil'),
    (r'\bpasu\b', 'pot'),
    (r'\bbertindan\b', 'bertumpuk'),
    (r'\bsenyum\b', 'tersenyum'),
    (r'\bSenyum\b', 'Tersenyum'),
    (r'\bsemak\b', 'periksa'),
    (r'\bSemak\b', 'Periksa'),
    (r'\bseterusnya\b', 'berikutnya'),
    (r'\bSeterusnya\b', 'Berikutnya'),
    (r'\bsambung\b', 'hubungkan'),
    (r'\bSambung\b', 'Hubungkan'),
    (r'\btukar\b', 'ganti'),
    (r'\bTukar\b', 'Ganti'),
    (r'\bbuang\b', 'hapus'),
    (r'\bBuang\b', 'Hapus'),
    (r'\btiada\b', 'tidak ada'),
    (r'\bTiada\b', 'Tidak ada'),
    (r'\besok\b', 'besok'),
    (r'\bEsok\b', 'Besok'),
    (r'\bhantar\b', 'kirim'),
    (r'\bHantar\b', 'Kirim'),
    (r'\bTaklimat\b', 'Pengarahan'),
    (r'\bLatihan\b', 'Pelatihan'),
    (r'\bdisimpan\b', 'tersimpan'),
    (r'\bDisimpan\b', 'Tersimpan'),
    (r'\brancang\b', 'rencanakan'),
    (r'\bRancang\b', 'Rencanakan'),
    (r'\be-mel\b', 'email'),
    (r'\bialah\b', 'adalah'),
    (r'\bdaripada\b', 'dari'),
    (r'\blangkau\b', 'lewati'),
    (r'\bLangkau\b', 'Lewati'),
    (r'\bmain\b', 'putar'),
    (r'\bMain\b', 'Putar'),
    (r'\bhenti\b', 'hentikan'),
    (r'\bHenti\b', 'Hentikan'),
    (r'\bMula\b', 'Mulai'),
    (r'\bSENYAP\b', 'HENING'),
]

for pat, repl in SAFE:
    s, n = re.subn(pat, repl, s)
    if n == 0:
        missing.append(pat)

# Ganti blok daftar motto sekaligus agar tidak ada sisa Melayu.
motto_id = """const MOTTOS=[['sedikit-sedikit,','lama-lama menjadi bukit'],['di mana ada kemauan,','di situ ada jalan'],['berakit-rakit ke hulu,','berenang-renang ke tepian'],
  ['belakang parang,','kalau diasah pun tajam'],['satu langkah kecil,','tetap sebuah kemajuan'],['istirahat bila lelah,','bukan berhenti'],
  ['lakukan yang terbaik,','sisanya serahkan pada Allah'],['hari ini lelah,','besok bangga']];"""
s2, n = re.subn(r"const MOTTOS=\[.*?\];", motto_id, s, count=1, flags=re.S)
if n:
    s = s2
else:
    missing.append('blok MOTTOS')

# Teks statis motto awal.
s = s.replace('>sikit-sikit,<', '>sedikit-sedikit,<').replace('>lama-lama jadi bukit<', '>lama-lama menjadi bukit<')

p.write_text(s, encoding="utf-8")
print(f"Frasa tidak ditemukan: {len(missing)}")
for m in missing:
    print("  -", repr(m))

# Cek kerusakan penggantian ganda.
bad = ['tertersenyum', 'Mulaii', 'Hentikankan', 'bbesok', 'berhentikan', 'berhentikan', 'Tidak adaa', 'catatatan']
for b in bad:
    if b in s:
        print("PERINGATAN pola rusak:", b)
