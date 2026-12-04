# -*- coding: utf-8 -*-
"""Buat wallpaper.html statis dari desktop-peg.html yang sudah diterjemahkan."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]
src = ROOT / "source" / "design" / "desktop-peg.html"
out = ROOT / "source" / "generated" / "wallpaper.html"
s = src.read_text(encoding="utf-8")

# Hapus link Google Fonts, ganti @font-face lokal.
s = re.sub(r'\s*<link rel="preconnect"[^>]*>', "", s)
s = re.sub(r'\s*<link rel="stylesheet" href="https://fonts\.googleapis\.com[^>]*>', "", s)

fonts = r"""
@font-face{font-family:'Chewy';src:url('../../skin/@Resources/Fonts/Chewy-Regular.ttf') format('truetype');font-display:block}
@font-face{font-family:'Fredoka';font-weight:400;src:url('../../skin/@Resources/Fonts/Fredoka-Regular.ttf') format('truetype');font-display:block}
@font-face{font-family:'Fredoka';font-weight:600;src:url('../../skin/@Resources/Fonts/Fredoka-SemiBold.ttf') format('truetype');font-display:block}
@font-face{font-family:'Fredoka';font-weight:700;src:url('../../skin/@Resources/Fonts/Fredoka-Bold.ttf') format('truetype');font-display:block}
@font-face{font-family:'VT323';src:url('../../skin/@Resources/Fonts/VT323-Regular.ttf') format('truetype');font-display:block}
"""

still = r"""
/* ---------- mode wallpaper statis (Rainmeter) ---------- */
html,body{width:1920px;height:1080px;overflow:hidden}
.stage{transform:scale(1.2);transform-origin:0 0}
#pdate,#pclock,#st{color:transparent !important}
#pdate{transform:none !important;min-width:210px;justify-content:center}
#pclock{min-width:117.6px;justify-content:center}
#st{display:inline-flex;align-items:center;justify-content:center;text-align:center;min-width:194px}
#install{display:none !important}
#tcount{visibility:hidden !important;min-height:20.88px}
.prog,.motto{transform:none !important}
#tin{color:transparent !important}
#tin::placeholder{color:transparent !important}
#mta,#mtb{visibility:hidden !important}
.mbtn{display:none !important}
#cmon,#cyr{color:transparent !important;-webkit-text-stroke:0 !important;text-shadow:none !important}
#gbtn{display:none !important}
#cgrid{min-height:169px}
.agenda{visibility:hidden !important}
#adate{color:transparent !important}
#adate::-webkit-calendar-picker-indicator{opacity:0 !important}
#atext{color:transparent !important}
#atext::placeholder{color:transparent !important}
#mlabel,#clock,#fmlabel{visibility:hidden !important}
.modes button{color:transparent !important}
#goic{visibility:hidden !important}
.fmrow{visibility:hidden !important}
.rfoot{visibility:hidden !important}
.tvbar .tvbtn{display:none !important}
#tvname{color:transparent !important}
.prog li span{visibility:hidden !important}
#sample{display:none !important}
.jov{display:none !important}
/* layar TV kosong: pola halus agar tidak terlihat seperti kotak mati */
.scr{background:radial-gradient(circle at 50% 45%,#2c4042 0,#1d2a2c 62%)}
.scr::before{content:"";position:absolute;inset:0;background:repeating-linear-gradient(0deg,rgba(255,255,255,.035) 0 2px,transparent 2px 5px);pointer-events:none}
"""

# Sisipkan font + override sebelum </style>.
s = s.replace("</style>", fonts + still + "\n</style>", 1)
s = s.replace("<title>Papan Kerja</title>", "<title>Papan Kerja — Wallpaper</title>")

# Hapus skrip interaktif sepenuhnya.
s = re.sub(r"<script>.*?</script>", "", s, flags=re.S)

# Hapus overlay jurnal (tidak perlu di wallpaper).
# Mulai dari <div class="jov" sampai </div> penutup sebelum </body>; overlay ini
# berada setelah stage dan sebelum script yang sudah dihapus.
s = re.sub(r'\s*<!-- jurnal -->\s*<div class="jov".*?</div>\s*</div>\s*</body>', "\n</body>", s, flags=re.S)

out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(s, encoding="utf-8")
print("wrote", out, len(s))
