"""Susun GitBoard.ini dari tata letak konsep 1920x1050.

Skrip ini menulis seluruh meter secara eksplisit supaya mudah dibaca dan
diubah. Meter yang datanya diurus gitboard.lua dibuat dengan
UpdateDivider=-1; Lua memperbarui teks/posisinya lewat Bang.

Jalankan dari akar repo:
    py GitBoard/source/scripts/make_skin.py
"""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "skin" / "GitBoard.ini"

PARTS: list[str] = []


def add(name: str, body: str = "") -> None:
    # Seluruh teks memakai JetBrains Mono supaya papan terasa seperti
    # terminal. Gaya tebal dipasang lewat StringStyle agar tidak perlu
    # beberapa berkas font terpisah.
    body = body.replace("FontFace=Fredoka SemiBold",
                        "FontFace=JetBrains Mono\nStringStyle=Bold")
    body = body.replace("FontFace=Fredoka Bold",
                        "FontFace=JetBrains Mono\nStringStyle=Bold")
    body = body.replace("FontFace=Consolas Bold",
                        "FontFace=JetBrains Mono\nStringStyle=Bold")
    body = body.replace("FontFace=Chewy",
                        "FontFace=JetBrains Mono\nStringStyle=Bold")
    body = body.replace("FontFace=Fredoka", "FontFace=JetBrains Mono")
    body = body.replace("FontFace=Consolas", "FontFace=JetBrains Mono")
    text = f"[{name}]\n{body.strip()}\n"
    PARTS.append(text)


def var_block() -> None:
    add(
        "Variables",
        """
; ---- VARIABEL PEMBARUAN ----
PembaruanId=gitboard
PembaruanName=Git Board
PembaruanVersion=1.0
PembaruanManifest=https://latiefahmad.github.io/boardland/updates/gitboard.txt
PembaruanAccent=123,231,224
; ---- AKHIR VARIABEL PEMBARUAN ----

; Angka suhu tanpa simbol derajat; simbolnya ada di MeterCuacaSuhu.
CuacaSuhu=--

""",
    )


def rainmeter() -> None:
    add(
        "Rainmeter",
        """
Update=60
AccurateText=1
MouseActionCursor=1
AlwaysOnTop=-2
Draggable=0
DynamicWindowSize=0
DefaultWindowX=0
DefaultWindowY=0
OnRefreshAction=[!ZPos -2][!Draggable 0]
ContextTitle=Pindah monitor
ContextAction=[!CommandMeasure Script "PindahMonitor()"]
ContextTitle2=Buka panduan
ContextAction2=[!CommandMeasure MeasurePanduan "Run"]
ContextTitle3=Muat ulang papan
ContextAction3=[!Refresh]
""",
    )
    add(
        "Metadata",
        """
Name=Git Board
Author=Latief Ahmad
Version=1.0
License=CC BY-NC 4.0
Information=Papan gelap 1920x1050 bergaya editor kode: kalender, agenda, target, timer fokus, catatan tempel, kebiasaan, jadwal salat Kemenag, cuaca Open-Meteo, dan akuarium.
""",
    )


def measures() -> None:
    add(
        "MeasureDesktopGuard",
        """
Measure=Calc
Formula=1
UpdateDivider=10
OnUpdateAction=[!ZPos -2 "GitBoard"]
""",
    )
    add(
        "MeasureBaterai",
        """
Measure=Plugin
Plugin=PowerPlugin
PowerState=Percent
UpdateDivider=10
""",
    )
    add(
        "MeasureBateraiStatus",
        """
Measure=Plugin
Plugin=PowerPlugin
PowerState=Status
UpdateDivider=10
""",
    )
    add(
        "MeasureInput",
        """
Measure=Plugin
Plugin=InputText.dll
X=740
Y=60
W=240
H=34
FontFace=JetBrains Mono
FontSize=11
FontColor=245,243,250,255
SolidColor=22,23,28,255
BorderColor=123,231,224,255
AntiAlias=1
FocusDismiss=1
InputLimit=0
UpdateDivider=-1
Command1=[]$UserInput$
Command2=[!CommandMeasure Script "CommitInput()"]
OnDismissAction=[!CommandMeasure Script "CancelInput()"]
""",
    )
    add(
        "Script",
        """
Measure=Script
ScriptFile=#@#Lua\\gitboard.lua
UpdateDivider=1
""",
    )
    add(
        "MeasurePanduan",
        """
Measure=Plugin
Plugin=RunCommand
Program=powershell.exe
Parameter=-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File "#@#Scripts\\BukaPanduan.ps1" -Path "#@#Panduan.txt"
State=Hide
UpdateDivider=-1
""",
    )
    add(
        "MeasureShalat",
        """
Measure=Plugin
Plugin=RunCommand
Program=powershell.exe
Parameter=-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File "#@#Scripts\\AmbilSholat.ps1"
State=Hide
UpdateDivider=-1
""",
    )
    add(
        "MeasureCuaca",
        """
Measure=Plugin
Plugin=RunCommand
Program=powershell.exe
Parameter=-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File "#@#Scripts\\AmbilCuaca.ps1"
State=Hide
UpdateDivider=-1
""",
    )


def wallpaper_and_header() -> None:
    add(
        "MeterLatar",
        """
Meter=Image
ImageName=#@#Images\\wallpaper.jpg
X=0
Y=0
W=1920
H=1050
UpdateDivider=-1
""",
    )
    add(
        "MeterTanggal",
        """
Meter=String
X=197
Y=44
StringAlign=CenterTop
FontFace=Fredoka SemiBold
FontSize=14
FontColor=245,243,250,255
AntiAlias=1
Text=~/ Memuat tanggal...
UpdateDivider=-1
""",
    )
    add(
        "MeterMerek",
        """
Meter=String
X=197
Y=70
StringAlign=CenterTop
FontFace=Consolas
FontSize=9
FontColor=100,101,112,255
AntiAlias=1
Text=$ git board v1.0
UpdateDivider=-1
""",
    )
    add(
        "MeterJam",
        """
Meter=String
X=514
Y=64
StringAlign=CenterCenter
FontFace=Fredoka SemiBold
FontSize=54
FontColor=123,231,224,255
AntiAlias=1
Text=--:--
UpdateDivider=-1
""",
    )
    add(
        "MeterJamTitik",
        """
Meter=Shape
Shape=Rectangle 0,0,20,50 | Fill Color 35,36,41,255 | StrokeWidth 0
X=505
Y=35
AntiAlias=1
Hidden=1
UpdateDivider=-1
""",
    )

    # Kartu cuaca.
    add(
        "MeterCuacaIkon",
        """
Meter=Image
ImageName=#@#Images\\cuaca_cerah_berawan.png
X=690
Y=40
W=40
H=40
UpdateDivider=-1
""",
    )
    add(
        "MeterCuacaKota",
        """
Meter=String
X=740
Y=66
W=204
ClipString=1
FontFace=Fredoka SemiBold
FontSize=9.5
FontColor=245,243,250,255
AntiAlias=1
InlineSetting=Color | 123,231,224,255
InlinePattern=\\| (.*)
Text=Makassar | Mendung
UpdateDivider=-1
""",
    )
    add(
        "MeterCuacaSuhu",
        """
Meter=String
X=740
Y=30
FontFace=Fredoka Bold
FontSize=22
FontColor=245,243,250,255
AntiAlias=1
Text=#CuacaSuhu#°C
DynamicVariables=1
UpdateDivider=-1
""",
    )
    add(
        "MeterCuacaHit",
        """
Meter=Shape
Shape=Rectangle 0,0,232,80,18 | Fill Color 0,0,0,1 | StrokeWidth 0
X=666
Y=24
AntiAlias=1
UpdateDivider=-1
ToolTipText=Klik untuk mengganti kota cuaca & jadwal salat
LeftMouseUpAction=[!CommandMeasure Script "GantiKotaSholat()"]
""",
    )

    # Baterai: wadah ada di wallpaper, isinya diatur Lua dari PowerPlugin.
    add(
        "MeterBateraiIkon",
        """
Meter=Shape
Shape=Rectangle 0,0,20,10,2 | Fill Color 0,0,0,1 | StrokeWidth 1 | Stroke Color 37,197,80,220
Shape2=Rectangle 20,3,3,4 | Fill Color 37,197,80,220 | StrokeWidth 0
X=800
Y=148
AntiAlias=1
UpdateDivider=-1
""",
    )
    add(
        "MeterBateraiIsi",
        """
Meter=Shape
Shape=Rectangle 0,0,16,6,1 | Fill Color 37,197,80,220 | StrokeWidth 0
X=802
Y=150
AntiAlias=1
UpdateDivider=-1
""",
    )
    add(
        "MeterBateraiPersen",
        """
Meter=String
X=850
Y=153
StringAlign=CenterCenter
FontFace=Consolas Bold
FontSize=9
FontColor=37,197,80,255
AntiAlias=1
Text=100%
UpdateDivider=-1
""",
    )

    # Toast kecil di atas rak.
    add(
        "MeterStatusBg",
        """
Meter=Shape
Shape=Rectangle 0,0,460,26,8 | Fill Color 27,28,33,242 | StrokeWidth 1 | Stroke Color 55,56,64,255
X=440
Y=116
AntiAlias=1
Hidden=1
UpdateDivider=-1
""",
    )
    add(
        "MeterStatus",
        """
Meter=String
X=452
Y=129
StringAlign=LeftCenter
FontFace=Consolas
FontSize=9
FontColor=250,204,21,255
AntiAlias=1
W=436
H=22
ClipString=1
Text=
Hidden=1
UpdateDivider=-1
""",
    )


def calendar() -> None:
    add(
        "MeterKalenderJudul",
        """
Meter=String
X=1014
Y=44
StringAlign=LeftCenter
FontFace=Consolas
FontSize=10.5
FontColor=224,225,232,255
AntiAlias=1
Text=$ kalender.sh
UpdateDivider=-1
""",
    )
    add(
        "MeterKalBulan",
        """
Meter=String
X=1190
Y=68
StringAlign=CenterTop
FontFace=JetBrains Mono
StringStyle=Bold
FontSize=20
FontColor=123,231,224,255
AntiAlias=1
Text=Desember
UpdateDivider=-1
""",
    )
    add(
        "MeterKalTahun",
        """
Meter=String
X=1424
Y=70
StringAlign=RightTop
FontFace=JetBrains Mono
FontSize=18
FontColor=100,101,112,255
AntiAlias=1
Text=2026
UpdateDivider=-1
""",
    )
    add(
        "MeterKalHijri",
        """
Meter=String
X=1190
Y=100
StringAlign=CenterTop
FontFace=Fredoka
FontSize=9.5
FontColor=138,139,150,255
AntiAlias=1
Text=Kalender Hijriah
UpdateDivider=-1
""",
    )

    for idx, x in ((1, 1020), (2, 1325)):
        add(
            f"MeterKalNav{idx}",
            f"""
Meter=String
X={x + 15}
Y=80
StringAlign=CenterCenter
FontFace=JetBrains Mono
StringStyle=Bold
FontSize=16
FontColor=123,231,224,255
AntiAlias=1
Text={'<' if idx == 1 else '>'}
UpdateDivider=-1
""",
        )
        add(
            f"MeterKalNavHit{idx}",
            f"""
Meter=Shape
Shape=Rectangle 0,0,30,30,8 | Fill Color 0,0,0,1 | StrokeWidth 0
X={x}
Y=66
AntiAlias=1
UpdateDivider=-1
ToolTipText={'Bulan sebelumnya' if idx == 1 else 'Bulan berikutnya'}
LeftMouseUpAction=[!CommandMeasure Script "{'PrevMonth()' if idx == 1 else 'NextMonth()'}"]
""",
        )

    weekdays = ["SEN", "SEL", "RAB", "KAM", "JUM", "SAB", "MIN"]
    for c, name in enumerate(weekdays):
        add(
            f"MeterKalHariNama{c + 1}",
            f"""
Meter=String
X={966 + c * 64 + 32}
Y=134
StringAlign=CenterTop
FontFace=Consolas
FontSize=8.5
FontColor=100,101,112,255
AntiAlias=1
Text={name}
UpdateDivider=-1
""",
        )

    # Latar pilihan dan hari ini berada di bawah angka tanggal.
    add(
        "MeterKalPilih",
        """
Meter=Shape
Shape=Rectangle 0,0,40,32,8 | Fill Color 123,231,224,255 | StrokeWidth 0
X=978
Y=154
AntiAlias=1
Hidden=1
UpdateDivider=-1
""",
    )
    add(
        "MeterKalHariIni",
        """
Meter=Shape
Shape=Rectangle 0,0,40,32,8 | Fill Color 0,0,0,0 | StrokeWidth 1.2 | Stroke Color 123,231,224,220
X=978
Y=154
AntiAlias=1
Hidden=1
UpdateDivider=-1
""",
    )

    for i in range(42):
        row, col = divmod(i, 7)
        cx = 966 + col * 64 + 32
        cy = 154 + row * 38 + 16
        add(
            f"MeterKalHari{i + 1}",
            f"""
Meter=String
X={cx}
Y={cy}
StringAlign=CenterCenter
FontFace=Fredoka SemiBold
FontSize=11.5
FontColor=230,228,238,255
AntiAlias=1
Text=
UpdateDivider=-1
""",
        )
    for i in range(42):
        row, col = divmod(i, 7)
        add(
            f"MeterKalTitik{i + 1}",
            f"""
Meter=Shape
Shape=Ellipse 3,3,3 | Fill Color 244,114,182,255 | StrokeWidth 0
X={966 + col * 64 + 29}
Y={154 + row * 38 + 33}
AntiAlias=1
Hidden=1
UpdateDivider=-1
""",
        )
    for i in range(42):
        row, col = divmod(i, 7)
        add(
            f"MeterKalHit{i + 1}",
            f"""
Meter=Shape
Shape=Rectangle 0,0,60,32,8 | Fill Color 0,0,0,1 | StrokeWidth 0
X={966 + col * 64 + 2}
Y={154 + row * 38 + 2}
AntiAlias=1
UpdateDivider=-1
LeftMouseUpAction=[!CommandMeasure Script "SelectCell({i + 1})"]
""",
        )

    add(
        "MeterAgendaKeyword",
        """
Meter=String
X=966
Y=404
FontFace=JetBrains Mono
FontSize=9.5
FontColor=167,139,250,255
AntiAlias=1
Text=const
UpdateDivider=-1
""",
    )
    add(
        "MeterAgendaVar",
        """
Meter=String
X=1012
Y=404
FontFace=JetBrains Mono
FontSize=9.5
FontColor=251,146,60,255
AntiAlias=1
Text=agenda
UpdateDivider=-1
""",
    )
    add(
        "MeterAgendaOp",
        """
Meter=String
X=1066
Y=404
FontFace=JetBrains Mono
FontSize=9.5
FontColor=214,211,224,255
AntiAlias=1
Text== [
UpdateDivider=-1
""",
    )
    add(
        "MeterAgendaTambahBg",
        """
Meter=Shape
Shape=Rectangle 0,0,150,24,7 | Fill Color 41,42,48,255 | StrokeWidth 1 | Stroke Color 61,62,71,255
X=1264
Y=400
AntiAlias=1
UpdateDivider=-1
""",
    )
    add(
        "MeterAgendaTambah",
        """
Meter=String
X=1339
Y=412
StringAlign=CenterCenter
FontFace=Consolas
FontSize=9.5
FontColor=123,231,224,255
AntiAlias=1
Text=+ agenda
UpdateDivider=-1
""",
    )
    add(
        "MeterAgendaTambahHit",
        """
Meter=Shape
Shape=Rectangle 0,0,150,24,7 | Fill Color 0,0,0,1 | StrokeWidth 0
X=1264
Y=400
AntiAlias=1
UpdateDivider=-1
ToolTipText=Tambah agenda pada tanggal terpilih
LeftMouseUpAction=[!CommandMeasure Script "AddAgenda()"]
""",
    )
    add(
        "MeterAgendaRingkas",
        """
Meter=String
X=966
Y=428
FontFace=JetBrains Mono
FontSize=9
FontColor=100,101,112,255
AntiAlias=1
W=450
H=16
ClipString=1
Text=// memuat agenda...
UpdateDivider=-1
""",
    )

    for i in range(4):
        y = 450 + i * 34
        add(
            f"MeterAgendaJamBg{i + 1}",
            f"""
Meter=Shape
Shape=Rectangle 0,0,50,20,5 | Fill Color 30,31,36,255 | StrokeWidth 1 | Stroke Color 244,114,182,255
X=966
Y={y}
AntiAlias=1
Hidden=1
UpdateDivider=-1
""",
        )
        add(
            f"MeterAgendaJam{i + 1}",
            f"""
Meter=String
X=991
Y={y + 10}
StringAlign=CenterCenter
FontFace=JetBrains Mono
StringStyle=Bold
FontSize=8.5
FontColor=244,114,182,255
AntiAlias=1
Text=
Hidden=1
UpdateDivider=-1
""",
        )
        add(
            f"MeterAgendaTeks{i + 1}",
            f"""
Meter=String
X=1028
Y={y - 2}
FontFace=JetBrains Mono
FontSize=10.5
FontColor=253,230,138,255
AntiAlias=1
W=330
H=24
ClipString=1
Text=
Hidden=1
UpdateDivider=-1
""",
        )
        add(
            f"MeterAgendaHapus{i + 1}",
            f"""
Meter=String
X=1388
Y={y + 1}
FontFace=JetBrains Mono
FontSize=13
FontColor=100,101,112,255
AntiAlias=1
Text=×
Hidden=1
UpdateDivider=-1
""",
        )
        add(
            f"MeterAgendaHapusHit{i + 1}",
            f"""
Meter=Shape
Shape=Rectangle 0,0,26,26,7 | Fill Color 0,0,0,1 | StrokeWidth 0
X=1378
Y={y - 5}
AntiAlias=1
Hidden=1
UpdateDivider=-1
ToolTipText=Hapus agenda ini
LeftMouseUpAction=[!CommandMeasure Script "DeleteAgendaSlot({i + 1})"]
""",
        )

    add(
        "MeterAgendaHint",
        """
Meter=String
X=966
Y=588
FontFace=JetBrains Mono
FontSize=8.5
FontColor=100,101,112,255
AntiAlias=1
Text=// contoh: 14:30 rapat tim
UpdateDivider=-1
""",
    )


def todo() -> None:
    add(
        "MeterTaskJudul",
        """
Meter=String
X=1544
Y=44
StringAlign=LeftCenter
FontFace=Consolas
FontSize=10.5
FontColor=224,225,232,255
AntiAlias=1
Text=$ todo.md
UpdateDivider=-1
""",
    )
    add(
        "MeterTaskHeading",
        """
Meter=String
X=1494
Y=66
FontFace=JetBrains Mono
StringStyle=Bold
FontSize=15
FontColor=244,114,182,255
AntiAlias=1
Text=# to-do hari ini
UpdateDivider=-1
""",
    )
    add(
        "MeterTaskCount",
        """
Meter=String
X=1494
Y=94
FontFace=JetBrains Mono
FontSize=9.5
FontColor=138,139,150,255
AntiAlias=1
Text=> 0 dari 0 selesai
UpdateDivider=-1
""",
    )

    for i in range(5):
        y = 124 + i * 52
        add(
            f"MeterTaskNum{i + 1}",
            f"""
Meter=String
X=1494
Y={y + 20}
StringAlign=LeftCenter
FontFace=JetBrains Mono
FontSize=9
FontColor=100,101,112,255
AntiAlias=1
Text={i + 1:02d}
Hidden=1
UpdateDivider=-1
""",
        )
        add(
            f"MeterTaskCek{i + 1}",
            f"""
Meter=String
X=1526
Y={y + 20}
StringAlign=LeftCenter
FontFace=JetBrains Mono
StringStyle=Bold
FontSize=12
FontColor=100,101,112,255
AntiAlias=1
Text=[ ]
Hidden=1
UpdateDivider=-1
""",
        )
        add(
            f"MeterTaskText{i + 1}",
            f"""
Meter=String
X=1568
Y={y + 12}
FontFace=JetBrains Mono
FontSize=11
FontColor=232,230,240,255
AntiAlias=1
W=264
H=40
ClipString=2
Text=
Hidden=1
UpdateDivider=-1
""",
        )
        add(
            f"MeterTaskDel{i + 1}",
            f"""
Meter=String
X=1846
Y={y + 20}
StringAlign=LeftCenter
FontFace=JetBrains Mono
FontSize=13
FontColor=100,101,112,255
AntiAlias=1
Text=×
Hidden=1
UpdateDivider=-1
""",
        )
        add(
            f"MeterTaskCekHit{i + 1}",
            f"""
Meter=Shape
Shape=Rectangle 0,0,40,40,8 | Fill Color 0,0,0,1 | StrokeWidth 0
X=1518
Y={y + 2}
AntiAlias=1
Hidden=1
UpdateDivider=-1
ToolTipText=Tandai selesai
LeftMouseUpAction=[!CommandMeasure Script "ToggleTask({i + 1})"]
""",
        )
        add(
            f"MeterTaskTextHit{i + 1}",
            f"""
Meter=Shape
Shape=Rectangle 0,0,276,44,8 | Fill Color 0,0,0,1 | StrokeWidth 0
X=1562
Y={y}
AntiAlias=1
Hidden=1
UpdateDivider=-1
ToolTipText=Klik untuk selesai, klik kanan untuk mengubah
LeftMouseUpAction=[!CommandMeasure Script "ToggleTask({i + 1})"]
RightMouseUpAction=[!CommandMeasure Script "EditTask({i + 1})"]
""",
        )
        add(
            f"MeterTaskDelHit{i + 1}",
            f"""
Meter=Shape
Shape=Rectangle 0,0,30,30,8 | Fill Color 0,0,0,1 | StrokeWidth 0
X=1836
Y={y + 2}
AntiAlias=1
Hidden=1
UpdateDivider=-1
ToolTipText=Hapus target
LeftMouseUpAction=[!CommandMeasure Script "DeleteTask({i + 1})"]
""",
        )

    add(
        "MeterTaskAddBg",
        """
Meter=Shape
Shape=Rectangle 0,0,320,40,8 | Fill Color 27,28,33,255 | StrokeWidth 1 | Stroke Color 55,56,64,255
X=1494
Y=540
AntiAlias=1
UpdateDivider=-1
""",
    )
    add(
        "MeterTaskAddPrompt",
        """
Meter=String
X=1508
Y=560
StringAlign=LeftCenter
FontFace=JetBrains Mono
StringStyle=Bold
FontSize=11
FontColor=123,231,224,255
AntiAlias=1
Text=>
UpdateDivider=-1
""",
    )
    add(
        "MeterTaskAddText",
        """
Meter=String
X=1526
Y=560
StringAlign=LeftCenter
FontFace=JetBrains Mono
FontSize=10
FontColor=100,101,112,255
AntiAlias=1
Text=tambah tugas...
UpdateDivider=-1
""",
    )
    add(
        "MeterTaskAddPlusBg",
        """
Meter=Shape
Shape=Rectangle 0,0,34,32,7 | Fill Color 167,139,250,255 | StrokeWidth 0
X=1822
Y=544
AntiAlias=1
UpdateDivider=-1
""",
    )
    add(
        "MeterTaskAddPlus",
        """
Meter=String
X=1839
Y=560
StringAlign=CenterCenter
FontFace=JetBrains Mono
StringStyle=Bold
FontSize=15
FontColor=23,20,30,255
AntiAlias=1
Text=+
UpdateDivider=-1
""",
    )
    add(
        "MeterTaskAddHit",
        """
Meter=Shape
Shape=Rectangle 0,0,372,40,8 | Fill Color 0,0,0,1 | StrokeWidth 0
X=1494
Y=540
AntiAlias=1
UpdateDivider=-1
ToolTipText=Tambah target baru
LeftMouseUpAction=[!CommandMeasure Script "AddTask()"]
""",
    )
    add(
        "MeterTaskClear",
        """
Meter=String
X=1494
Y=470
FontFace=JetBrains Mono
FontSize=9.5
FontColor=167,139,250,255
AntiAlias=1
Text=$ clear --done
UpdateDivider=-1
""",
    )
    add(
        "MeterTaskClearHit",
        """
Meter=Shape
Shape=Rectangle 0,0,140,20,6 | Fill Color 0,0,0,1 | StrokeWidth 0
X=1494
Y=466
AntiAlias=1
UpdateDivider=-1
ToolTipText=Hapus semua target yang sudah selesai
LeftMouseUpAction=[!CommandMeasure Script "ClearDone()"]
""",
    )
    add(
        "MeterTaskQuote",
        """
Meter=String
X=1494
Y=496
FontFace=JetBrains Mono
FontSize=9.5
FontColor=100,101,112,255
AntiAlias=1
Text=// mulai dari yang kecil.
UpdateDivider=-1
""",
    )


def timer() -> None:
    add(
        "MeterTimerJudul",
        """
Meter=String
X=106
Y=284
StringAlign=LeftCenter
FontFace=Consolas
FontSize=10.5
FontColor=224,225,232,255
AntiAlias=1
Text=$ focus.terminal
UpdateDivider=-1
""",
    )
    tabs = [("Fokus", "fokus"), ("Rehat", "rehat"), ("Panjang", "panjang")]
    for i, (label, key) in enumerate(tabs):
        x = 70 + i * 104
        cx = x + 48
        add(
            f"MeterTimerTabBg{label}",
            f"""
Meter=Shape
Shape=Rectangle 0,0,96,28,8 | Fill Color 94,234,212,255 | StrokeWidth 0
X={x}
Y=310
AntiAlias=1
Hidden=1
UpdateDivider=-1
""",
        )
        add(
            f"MeterTimerTab{label}",
            f"""
Meter=String
X={cx}
Y=324
StringAlign=CenterCenter
FontFace=Fredoka SemiBold
FontSize=10.5
FontColor=154,155,166,255
AntiAlias=1
Text={label}
UpdateDivider=-1
""",
        )
        add(
            f"MeterTimerTabHit{label}",
            f"""
Meter=Shape
Shape=Rectangle 0,0,96,28,8 | Fill Color 0,0,0,1 | StrokeWidth 0
X={x}
Y=310
AntiAlias=1
UpdateDivider=-1
ToolTipText=Mode {label.lower()}
LeftMouseUpAction=[!CommandMeasure Script "SetTimerMode('{key}')"]
""",
        )

    add(
        "MeterTimerRingBg",
        """
Meter=Shape
X=147
Y=355
AntiAlias=1
UpdateDivider=-1
Shape=Ellipse 75,75,66 | Fill Color 0,0,0,0 | StrokeWidth 9 | Stroke Color 58,59,68,255
""",
    )
    add(
        "MeterTimerRing",
        """
Meter=Shape
X=147
Y=355
AntiAlias=1
Hidden=1
UpdateDivider=-1
Shape=Ellipse 75,75,66 | Fill Color 0,0,0,0 | StrokeWidth 9 | Stroke Color 94,234,212,255
""",
    )
    add(
        "MeterTimerClock",
        """
Meter=String
X=222
Y=426
StringAlign=CenterCenter
FontFace=Fredoka SemiBold
FontSize=30
FontColor=245,243,250,255
AntiAlias=1
Text=25:00
UpdateDivider=-1
""",
    )
    add(
        "MeterTimerPlayBg",
        """
Meter=Shape
Shape=Ellipse 26,26,26 | Fill Color 94,234,212,255 | StrokeWidth 0
X=196
Y=515
AntiAlias=1
UpdateDivider=-1
""",
    )
    add(
        "MeterTimerIkonPlay",
        """
Meter=Shape
X=196
Y=515
AntiAlias=1
UpdateDivider=-1
PathPlay=18,13 | LineTo 38,26 | LineTo 18,39 | ClosePath 1
Shape=Path PathPlay | Fill Color 17,22,26,255 | StrokeWidth 0
""",
    )
    add(
        "MeterTimerIkonPause",
        """
Meter=Shape
Shape=Rectangle 16,14,4,24,2 | Fill Color 17,22,26,255 | StrokeWidth 0
Shape2=Rectangle 32,14,4,24,2 | Fill Color 17,22,26,255 | StrokeWidth 0
X=196
Y=515
AntiAlias=1
Hidden=1
UpdateDivider=-1
""",
    )
    add(
        "MeterTimerPlayHit",
        """
Meter=Shape
Shape=Ellipse 28,28,28 | Fill Color 0,0,0,1 | StrokeWidth 0
X=194
Y=513
AntiAlias=1
UpdateDivider=-1
ToolTipText=Mulai atau jeda timer
LeftMouseUpAction=[!CommandMeasure Script "ToggleTimer()"]
""",
    )
    add(
        "MeterTimerResetBg",
        """
Meter=Shape
Shape=Ellipse 16,16,16 | Fill Color 38,39,45,255 | StrokeWidth 1 | Stroke Color 61,62,71,255
X=144
Y=525
AntiAlias=1
UpdateDivider=-1
""",
    )
    add(
        "MeterTimerResetIkon",
        """
Meter=String
X=160
Y=541
StringAlign=CenterCenter
FontFace=Segoe UI Symbol
FontSize=14
FontColor=154,155,166,255
AntiAlias=1
Text=↺
UpdateDivider=-1
""",
    )
    add(
        "MeterTimerResetHit",
        """
Meter=Shape
Shape=Ellipse 18,18,18 | Fill Color 0,0,0,1 | StrokeWidth 0
X=142
Y=523
AntiAlias=1
UpdateDivider=-1
ToolTipText=Atur ulang timer
LeftMouseUpAction=[!CommandMeasure Script "ResetTimer()"]
""",
    )
    add(
        "MeterTimerSkipBg",
        """
Meter=Shape
Shape=Ellipse 16,16,16 | Fill Color 38,39,45,255 | StrokeWidth 1 | Stroke Color 61,62,71,255
X=268
Y=525
AntiAlias=1
UpdateDivider=-1
""",
    )
    add(
        "MeterTimerSkipIkon",
        """
Meter=String
X=284
Y=540
StringAlign=CenterCenter
FontFace=Consolas Bold
FontSize=15
FontColor=154,155,166,255
AntiAlias=1
Text=»
UpdateDivider=-1
""",
    )
    add(
        "MeterTimerSkipHit",
        """
Meter=Shape
Shape=Ellipse 18,18,18 | Fill Color 0,0,0,1 | StrokeWidth 0
X=266
Y=523
AntiAlias=1
UpdateDivider=-1
ToolTipText=Lewati ke mode berikutnya
LeftMouseUpAction=[!CommandMeasure Script "SkipTimer()"]
""",
    )
    add(
        "MeterTimerHint",
        """
Meter=String
X=222
Y=584
StringAlign=CenterTop
FontFace=Consolas
FontSize=9
FontColor=100,101,112,255
AntiAlias=1
Text=> satu sesi, satu commit.
UpdateDivider=-1
""",
    )


def notes() -> None:
    add(
        "MeterCatatanJudul",
        """
Meter=String
X=680
Y=282
StringAlign=CenterTop
FontFace=Consolas
FontSize=10.5
FontColor=154,155,166,255
AntiAlias=1
Text=$ sticky_notes/
UpdateDivider=-1
""",
    )
    for i in range(2):
        x = 450 + i * 236
        add(
            f"MeterCatatanBayang{i + 1}",
            f"""
Meter=Shape
Shape=Rectangle 0,0,224,200,7 | Fill Color 0,0,0,80 | StrokeWidth 0
X={x + 3}
Y=319
AntiAlias=1
Hidden=1
UpdateDivider=-1
""",
        )
        add(
            f"MeterCatatanBg{i + 1}",
            f"""
Meter=Shape
Shape=Rectangle 0,0,224,200,6 | Fill Color 246,227,160,255 | StrokeWidth 0
X={x}
Y=316
AntiAlias=1
Hidden=1
UpdateDivider=-1
""",
        )
        add(
            f"MeterCatatanTeks{i + 1}",
            f"""
Meter=String
X={x + 16}
Y=336
FontFace=Chewy
FontSize=13
LineHeight=19
FontColor=60,48,30,255
AntiAlias=1
W=192
H=142
ClipString=2
Text=
Hidden=1
UpdateDivider=-1
""",
        )
        add(
            f"MeterCatatanNomor{i + 1}",
            f"""
Meter=String
X={x + 16}
Y=492
FontFace=Consolas
FontSize=7.5
FontColor=96,74,46,190
AntiAlias=1
Text=-
Hidden=1
UpdateDivider=-1
""",
        )
        add(
            f"MeterCatatanHit{i + 1}",
            f"""
Meter=Shape
Shape=Rectangle 0,0,224,200,6 | Fill Color 0,0,0,1 | StrokeWidth 0
X={x}
Y=316
AntiAlias=1
Hidden=1
UpdateDivider=-1
LeftMouseUpAction=[!CommandMeasure Script "EditNoteSlot({i + 1})"]
RightMouseUpAction=[!CommandMeasure Script "DeleteNoteSlot({i + 1})"]
""",
        )

    buttons = [
        ("Prev", 620, 533, "<", "Halaman sebelumnya", "PageNotes(-1)"),
        ("Next", 714, 533, ">", "Halaman berikutnya", "PageNotes(1)"),
    ]
    for name, x, y, glyph, tip, action in buttons:
        add(
            f"MeterCatatan{name}Bg",
            f"""
Meter=Shape
Shape=Rectangle 0,0,26,24,7 | Fill Color 41,42,48,255 | StrokeWidth 1 | Stroke Color 61,62,71,255
X={x}
Y={y}
AntiAlias=1
UpdateDivider=-1
""",
        )
        add(
            f"MeterCatatan{name}",
            f"""
Meter=String
X={x + 13}
Y={y + 12}
StringAlign=CenterCenter
FontFace=Consolas Bold
FontSize=12
FontColor=154,155,166,255
AntiAlias=1
Text={glyph}
UpdateDivider=-1
""",
        )
        add(
            f"MeterCatatan{name}Hit",
            f"""
Meter=Shape
Shape=Rectangle 0,0,26,24,7 | Fill Color 0,0,0,1 | StrokeWidth 0
X={x}
Y={y}
AntiAlias=1
UpdateDivider=-1
ToolTipText={tip}
LeftMouseUpAction=[!CommandMeasure Script "{action}"]
""",
        )
    add(
        "MeterCatatanHalaman",
        """
Meter=String
X=680
Y=545
StringAlign=CenterCenter
FontFace=Consolas
FontSize=9
FontColor=138,139,150,255
AntiAlias=1
Text=1 / 1
UpdateDivider=-1
""",
    )
    add(
        "MeterCatatanAddBg",
        """
Meter=Shape
Shape=Rectangle 0,0,116,26,8 | Fill Color 41,42,48,255 | StrokeWidth 1 | Stroke Color 61,62,71,255
X=792
Y=532
AntiAlias=1
UpdateDivider=-1
""",
    )
    add(
        "MeterCatatanAdd",
        """
Meter=String
X=850
Y=545
StringAlign=CenterCenter
FontFace=Consolas
FontSize=9
FontColor=123,231,224,255
AntiAlias=1
Text=+ catatan
UpdateDivider=-1
""",
    )
    add(
        "MeterCatatanAddHit",
        """
Meter=Shape
Shape=Rectangle 0,0,116,26,8 | Fill Color 0,0,0,1 | StrokeWidth 0
X=792
Y=532
AntiAlias=1
UpdateDivider=-1
ToolTipText=Tambah catatan baru
LeftMouseUpAction=[!CommandMeasure Script "AddNote()"]
""",
    )
    add(
        "MeterCatatanKutipan",
        """
Meter=String
X=680
Y=580
StringAlign=CenterTop
FontFace=Consolas
FontSize=10.5
FontColor=167,139,250,255
AntiAlias=1
Text=> kecil, konsisten, selesai.
UpdateDivider=-1
""",
    )


def apps() -> None:
    add(
        "MeterAppsJudul",
        """
Meter=String
X=106
Y=650
StringAlign=LeftCenter
FontFace=Consolas
FontSize=10.5
FontColor=224,225,232,255
AntiAlias=1
Text=$ apps.lnk
UpdateDivider=-1
""",
    )
    items = [
        ("Browser", "app_browser.png", 106, 686, "https://github.com", "Buka browser"),
        ("Explorer", "app_explorer.png", 222, 686, "explorer.exe", "Buka File Explorer"),
        ("Notepad", "app_notepad.png", 338, 686, "notepad.exe", "Buka Notepad"),
        ("Kalkulator", "app_calculator.png", 106, 786, "calc.exe", "Buka Kalkulator"),
        ("Setelan", "app_settings.png", 222, 786, "ms-settings:", "Buka Setelan Windows"),
        ("Sampah", "app_recycle.png", 338, 786, "shell:RecycleBinFolder", "Buka Recycle Bin"),
        ("Chat", "app_chat.png", 106, 886, "https://web.whatsapp.com", "Buka Chat"),
        ("Musik", "app_music.png", 222, 886, "https://open.spotify.com", "Buka Musik"),
        ("Kamera", "app_camera.png", 338, 886, "microsoft.windows.camera:", "Buka Kamera"),
    ]
    for i, (label, image, cx, y, target, tip) in enumerate(items, 1):
        add(
            f"MeterAppsIkon{i}",
            f"""
Meter=Image
ImageName=#@#Images\\{image}
X={cx - 22}
Y={y}
W=44
H=44
UpdateDivider=-1
""",
        )
        add(
            f"MeterAppsLabel{i}",
            f"""
Meter=String
X={cx}
Y={y + 50}
StringAlign=CenterTop
FontFace=Fredoka
FontSize=9.5
FontColor=154,155,166,255
AntiAlias=1
Text={label}
UpdateDivider=-1
""",
        )
        add(
            f"MeterAppsHit{i}",
            f"""
Meter=Shape
Shape=Rectangle 0,0,84,94,10 | Fill Color 0,0,0,1 | StrokeWidth 0
X={cx - 42}
Y={y - 6}
AntiAlias=1
UpdateDivider=-1
ToolTipText={tip}
LeftMouseUpAction=[!CommandMeasure Script "OpenApp({i})"]
RightMouseUpAction=[!CommandMeasure Script "EditApp({i})"]
""",
        )
    add(
        "MeterAppsPrompt",
        """
Meter=String
X=56
Y=992
FontFace=Consolas
FontSize=9
FontColor=100,101,112,255
AntiAlias=1
Text=$ open apps
UpdateDivider=-1
""",
    )


def aquarium() -> None:
    add(
        "MeterAkuariumJudul",
        """
Meter=String
X=514
Y=650
StringAlign=LeftCenter
FontFace=Consolas
FontSize=10.5
FontColor=224,225,232,255
AntiAlias=1
Text=$ aquarium.js
UpdateDivider=-1
""",
    )
    add(
        "MeterFeedBg",
        """
Meter=Shape
Shape=Rectangle 0,0,72,22,7 | Fill Color 45,46,54,255 | StrokeWidth 1 | Stroke Color 74,222,128,255
X=820
Y=634
AntiAlias=1
UpdateDivider=-1
""",
    )
    add(
        "MeterFeedText",
        """
Meter=String
X=856
Y=645
StringAlign=CenterCenter
FontFace=Consolas
FontSize=8.2
FontColor=74,222,128,255
AntiAlias=1
Text=+ pelet
UpdateDivider=-1
""",
    )
    add(
        "MeterFeedHit",
        """
Meter=Shape
Shape=Rectangle 0,0,72,22,7 | Fill Color 0,0,0,1 | StrokeWidth 0
X=820
Y=634
AntiAlias=1
UpdateDivider=-1
ToolTipText=Beri makan ikan & penyu
LeftMouseUpAction=[!CommandMeasure Script "BeriMakan()"]
""",
    )
    add(
        "MeterAkuarium",
        """
Meter=Image
ImageName=#@#Images\\akuarium.png
X=452
Y=678
W=446
H=330
UpdateDivider=-1
""",
    )
    fish = [
        ("orange", 500, 730),
        ("gold", 690, 780),
        ("amber", 555, 850),
    ]
    for i, (color, x, y) in enumerate(fish, 1):
        add(
            f"MeterIkan{i}",
            f"""
Meter=Image
ImageName=#@#Images\\ikan_mas_{color}_kanan.png
X={x}
Y={y}
W=84
H=63
UpdateDivider=-1
""",
        )
    add(
        "MeterPenyu",
        """
Meter=Image
ImageName=#@#Images\\penyu_kiri.png
X=750
Y=835
W=96
H=60
UpdateDivider=-1
""",
    )
    for i in range(6):
        add(
            f"MeterGelembung{i + 1}",
            f"""
Meter=Image
ImageName=#@#Images\\gelembung.png
X={500 + i * 68}
Y={955 - i * 38}
W=12
H=12
UpdateDivider=-1
""",
        )
    for i in range(10):
        add(
            f"MeterPelet{i + 1}",
            """
Meter=Image
ImageName=#@#Images\\pelet.png
X=0
Y=0
W=8
H=8
Hidden=1
UpdateDivider=-1
""",
        )


def habits() -> None:
    add(
        "MeterHabitJudul",
        """
Meter=String
X=1014
Y=650
StringAlign=LeftCenter
FontFace=Consolas
FontSize=10.5
FontColor=224,225,232,255
AntiAlias=1
Text=$ habits.git
UpdateDivider=-1
""",
    )
    add(
        "MeterHabitRingkas",
        """
Meter=String
X=1190
Y=674
StringAlign=CenterTop
FontFace=Fredoka SemiBold
FontSize=11.5
FontColor=230,228,238,255
AntiAlias=1
Text=0 dari 4 kebiasaan hari ini
UpdateDivider=-1
""",
    )
    headers = ["SEN", "SEL", "RAB", "KAM", "JUM", "SAB", "MIN"]
    for c, label in enumerate(headers):
        add(
            f"MeterHabitHari{c + 1}",
            f"""
Meter=String
X={1137 + c * 42}
Y=704
StringAlign=CenterTop
FontFace=Consolas
FontSize=8
FontColor=100,101,112,255
AntiAlias=1
Text={label}
UpdateDivider=-1
""",
        )
    names = ["Minum air", "Olahraga", "Baca buku", "Tidur awal"]
    for r, name in enumerate(names):
        y = 748 + r * 52
        add(
            f"MeterHabitLabel{r + 1}",
            f"""
Meter=String
X=958
Y={y + 15}
StringAlign=LeftCenter
FontFace=Fredoka
FontSize=10.8
FontColor=214,211,224,255
AntiAlias=1
Text={name}
UpdateDivider=-1
""",
        )
    for r in range(4):
        for c in range(7):
            add(
                f"MeterHabitSel{r + 1}_{c + 1}",
                f"""
Meter=Shape
Shape=Rectangle 0,0,34,30,7 | Fill Color 39,40,47,255 | StrokeWidth 1 | Stroke Color 61,62,71,255
X={1120 + c * 42}
Y={748 + r * 52}
AntiAlias=1
UpdateDivider=-1
""",
            )
            add(
                f"MeterHabitHit{r + 1}_{c + 1}",
                f"""
Meter=Shape
Shape=Rectangle 0,0,34,30,7 | Fill Color 0,0,0,1 | StrokeWidth 0
X={1120 + c * 42}
Y={748 + r * 52}
AntiAlias=1
UpdateDivider=-1
ToolTipText=Tandai kebiasaan
LeftMouseUpAction=[!CommandMeasure Script "ToggleHabit({r + 1},{c + 1})"]
""",
            )
    add(
        "MeterHabitAktif",
        """
Meter=String
X=958
Y=942
FontFace=Fredoka SemiBold
FontSize=10
FontColor=74,222,128,255
AntiAlias=1
Text=0 hari aktif minggu ini
UpdateDivider=-1
""",
    )
    add(
        "MeterHabitTotal",
        """
Meter=String
X=1422
Y=943
StringAlign=RightTop
FontFace=Consolas
FontSize=9.5
FontColor=138,139,150,255
AntiAlias=1
Text=0/28 kotak
UpdateDivider=-1
""",
    )
    add(
        "MeterHabitKutipan",
        """
Meter=String
X=1190
Y=978
StringAlign=CenterTop
FontFace=Chewy
FontSize=13
FontColor=167,139,250,255
AntiAlias=1
Text=satu kotak, satu langkah.
UpdateDivider=-1
""",
    )


def prayer() -> None:
    add(
        "MeterSholatJudul",
        """
Meter=String
X=1544
Y=650
StringAlign=LeftCenter
FontFace=Consolas
FontSize=10.5
FontColor=224,225,232,255
AntiAlias=1
Text=$ sholat.json
UpdateDivider=-1
""",
    )
    add(
        "MeterSholatKota",
        """
Meter=String
X=1494
Y=669
FontFace=Fredoka
FontSize=10
FontColor=154,155,166,255
AntiAlias=1
W=320
H=16
ClipString=1
Text=Makassar
UpdateDivider=-1
""",
    )
    add(
        "MeterSholatGantiBg",
        """
Meter=Shape
Shape=Rectangle 0,0,44,20,6 | Fill Color 41,42,48,255 | StrokeWidth 1 | Stroke Color 61,62,71,255
X=1822
Y=665
AntiAlias=1
UpdateDivider=-1
""",
    )
    add(
        "MeterSholatGanti",
        """
Meter=String
X=1844
Y=675
StringAlign=CenterCenter
FontFace=Consolas
FontSize=8
FontColor=123,231,224,255
AntiAlias=1
Text=ganti
UpdateDivider=-1
""",
    )
    add(
        "MeterSholatGantiHit",
        """
Meter=Shape
Shape=Rectangle 0,0,44,20,6 | Fill Color 0,0,0,1 | StrokeWidth 0
X=1822
Y=665
AntiAlias=1
UpdateDivider=-1
ToolTipText=Ganti kota cuaca & jadwal salat
LeftMouseUpAction=[!CommandMeasure Script "GantiKotaSholat()"]
""",
    )
    add(
        "MeterSholatBerikut",
        """
Meter=String
X=1680
Y=688
StringAlign=CenterTop
FontFace=Fredoka SemiBold
FontSize=11.5
FontColor=250,204,21,255
AntiAlias=1
Text=Memuat jadwal Kemenag...
UpdateDivider=-1
""",
    )
    add(
        "MeterSholatHitung",
        """
Meter=String
X=1680
Y=724
StringAlign=CenterCenter
FontFace=Consolas Bold
FontSize=26
FontColor=94,234,212,255
AntiAlias=1
Text=--:--:--
UpdateDivider=-1
""",
    )
    names = ["Subuh", "Dzuhur", "Ashar", "Maghrib", "Isya"]
    for i, name in enumerate(names):
        x = 1494 + i * 74
        add(
            f"MeterSholatAktif{i + 1}",
            f"""
Meter=Shape
Shape=Rectangle 0,0,72,40,8 | Fill Color 94,234,212,26 | StrokeWidth 0
X={x - 1}
Y=743
AntiAlias=1
Hidden=1
UpdateDivider=-1
""",
        )
        add(
            f"MeterSholatNama{i + 1}",
            f"""
Meter=String
X={x + 36}
Y=747
StringAlign=CenterTop
FontFace=Consolas
FontSize=8.2
FontColor=138,139,150,255
AntiAlias=1
Text={name}
UpdateDivider=-1
""",
        )
        add(
            f"MeterSholatWaktu{i + 1}",
            f"""
Meter=String
X={x + 36}
Y=761
StringAlign=CenterTop
FontFace=Fredoka SemiBold
FontSize=11.5
FontColor=245,243,250,255
AntiAlias=1
Text=--:--
UpdateDivider=-1
""",
        )
    add(
        "MeterSholatSumber",
        """
Meter=String
X=1494
Y=792
FontFace=Fredoka
FontSize=8.2
FontColor=100,101,112,255
AntiAlias=1
W=372
H=14
ClipString=1
Text=Sumber: Kemenag · myquran.com
UpdateDivider=-1
""",
    )


def readme() -> None:
    add(
        "MeterReadmeJudul",
        """
Meter=String
X=1544
Y=846
StringAlign=LeftCenter
FontFace=Consolas
FontSize=10.5
FontColor=224,225,232,255
AntiAlias=1
Text=$ README.md
UpdateDivider=-1
""",
    )
    add(
        "MeterReadmeKutipan",
        """
Meter=String
X=1486
Y=872
FontFace=Chewy
FontSize=12.5
FontColor=244,114,182,255
AntiAlias=1
W=270
H=72
ClipString=2
Text=# "Konsisten lebih penting daripada sempurna."
UpdateDivider=-1
""",
    )
    add(
        "MeterReadmeFokus",
        """
Meter=String
X=1486
Y=956
FontFace=Consolas
FontSize=9.5
FontColor=94,234,212,255
AntiAlias=1
Text=fokus hari ini · 0m
UpdateDivider=-1
""",
    )
    add(
        "MeterReadmeVersi",
        """
Meter=String
X=1486
Y=980
FontFace=Fredoka
FontSize=8.5
FontColor=100,101,112,255
AntiAlias=1
Text=Git Board v1.0 · BoardLand
UpdateDivider=-1
""",
    )
    add(
        "MeterReadmeKutipanHit",
        """
Meter=Shape
Shape=Rectangle 0,0,270,76,6 | Fill Color 0,0,0,1 | StrokeWidth 0
X=1486
Y=868
AntiAlias=1
UpdateDivider=-1
ToolTipText=Klik untuk mengubah kutipan README
LeftMouseUpAction=[!CommandMeasure Script "EditReadmeQuote()"]
""",
    )
    add(
        "MeterReadmeBebek",
        """
Meter=Image
ImageName=#@#Images\\bebek.png
X=1770
Y=894
W=84
H=84
UpdateDivider=-1
""",
    )


def update_badge() -> None:
    add(
        "ScriptPembaruan",
        """
Measure=Script
ScriptFile=#@#Lua\\pembaruan_badge.lua
UpdateDivider=5
""",
    )
    add(
        "MeasurePembaruanManifest",
        """
Measure=WebParser
URL=#PembaruanManifest#
RegExp=(?s)(.*)
UpdateRate=7200
UpdateDivider=1
FinishAction=[!CommandMeasure ScriptPembaruan "CekSelesai()"]
OnConnectErrorAction=[!CommandMeasure ScriptPembaruan "CekGagal()"]
OnRegExpErrorAction=[!CommandMeasure ScriptPembaruan "CekGagal()"]
""",
    )
    add(
        "MeterPembaruanBayang",
        """
Meter=Shape
Shape=Rectangle 0,0,184,28,8 | Fill Color 0,0,0,90 | StrokeWidth 0
X=179
Y=71
AntiAlias=1
Hidden=1
Group=PembaruanBadge
UpdateDivider=-1
""",
    )
    add(
        "MeterPembaruanBg",
        """
Meter=Shape
Shape=Rectangle 0,0,180,24,8 | Fill Color 30,31,36,255 | StrokeWidth 1.2 | Stroke Color 182,156,255,255
X=176
Y=68
AntiAlias=1
Hidden=1
Group=PembaruanBadge
UpdateDivider=-1
""",
    )
    add(
        "MeterPembaruanTitik",
        """
Meter=Shape
Shape=Ellipse 5,5,5 | Fill Color 182,156,255,255 | StrokeWidth 0
X=188
Y=78
AntiAlias=1
Hidden=1
Group=PembaruanBadge
UpdateDivider=-1
""",
    )
    add(
        "MeterPembaruanTeks",
        """
Meter=String
X=206
Y=80
StringAlign=LeftCenter
FontFace=Fredoka Bold
FontSize=9
FontColor=245,243,250,255
AntiAlias=1
Hidden=1
Group=PembaruanBadge
UpdateDivider=-1
Text=Pembaruan
ToolTipText=Lihat pembaruan yang tersedia
LeftMouseUpAction=[!CommandMeasure ScriptPembaruan "Buka()"]
""",
    )
    add(
        "MeterPembaruanHit",
        """
Meter=Shape
Shape=Rectangle 0,0,180,24,8 | Fill Color 0,0,0,1 | StrokeWidth 0
X=176
Y=68
AntiAlias=1
Group=PembaruanBadge
UpdateDivider=-1
ToolTipText=Lihat pembaruan yang tersedia
LeftMouseUpAction=[!CommandMeasure ScriptPembaruan "Buka()"]
""",
    )


def input_frame() -> None:
    add(
        "MeterInputFrame",
        """
Meter=Shape
Shape=Rectangle 0,0,10,10,6 | Fill Color 22,23,28,255 | StrokeWidth 1 | Stroke Color 123,231,224,255
X=-100
Y=-100
AntiAlias=1
Hidden=1
UpdateDivider=-1
""",
    )


def main() -> None:
    rainmeter()
    var_block()
    measures()
    wallpaper_and_header()
    calendar()
    todo()
    timer()
    notes()
    apps()
    aquarium()
    habits()
    prayer()
    readme()
    update_badge()
    input_frame()

    text = "\n".join(PARTS).rstrip() + "\n"
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_bytes(b"\xff\xfe" + text.encode("utf-16-le"))
    print(f"GitBoard.ini: {OUT.stat().st_size} byte, {len(PARTS)} bagian")


if __name__ == "__main__":
    main()
