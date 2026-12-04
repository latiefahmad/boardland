# -*- coding: utf-8 -*-
"""Buat latar jurnal 1920x1080 dari desain HTML yang sudah diterjemahkan."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]
src_html = ROOT / "source" / "design" / "desktop-peg.html"
wall = ROOT / "source" / "generated" / "wallpaper.html"
out = ROOT / "source" / "generated" / "jurnal.html"

s = wall.read_text(encoding="utf-8")
orig = src_html.read_text(encoding="utf-8")

# Ambil blok overlay jurnal dari sumber asli.
m = re.search(r'<div class="jov" id="jov".*?</div>\s*</div>\s*</div>\s*</div>', orig, re.S)
if not m:
    raise SystemExit("blok jurnal tidak ditemukan")
jov = m.group(0)

# Sisipkan baris syukur statis (tiga garis putus-putus) karena JS dihapus.
grat_static = (
    '<div class="grat" id="grat">'
    '<label>1.<span class="gline"></span></label>'
    '<label>2.<span class="gline"></span></label>'
    '<label>3.<span class="gline"></span></label>'
    '</div>'
)
jov = jov.replace('<div class="grat" id="grat"></div>', grat_static)

extra = r"""
/* ---------- latar jurnal statis ---------- */
html,body{width:1920px;height:1080px;overflow:hidden}
.jov{display:flex !important;position:fixed;inset:0}
.book{zoom:1.2;width:980px;max-height:none;margin:0 auto}
.page{min-height:520px}
#jdate,#jwk,#jmh{color:transparent !important}
#jtext{color:transparent !important}
#jtext::placeholder{color:transparent !important}
#jwc{color:transparent !important}
#faces{min-height:66px}
#jcal{min-height:150px}
.lined{background:repeating-linear-gradient(transparent 0 23px,rgba(42,29,20,.18) 23px 24px) !important;line-height:24px;font-size:16px}
.gline{flex:1;height:28px;border-bottom:2px dashed rgba(42,29,20,.35);margin:0 2px 0 4px}
.grat label{display:flex;gap:6px;align-items:center;font-weight:800}
.grat{gap:6px}
"""
s = s.replace("</style>", extra + "\n</style>", 1)
s = s.replace("</div>\n\n<!-- jurnal -->", "</div>\n\n<!-- jurnal -->", 1)
if '</body>' not in s:
    raise SystemExit("body tidak ditemukan")
s = s.replace("</body>", jov + "\n</body>", 1)
s = s.replace("<title>Papan Kerja — Wallpaper</title>", "<title>Papan Kerja — Jurnal</title>")
out.write_text(s, encoding="utf-8")
print("wrote", out, len(s))
