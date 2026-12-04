"""Generate the five sticky-note skins for Papan Kerja."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / "skin" / "Catatan"

TEMPLATE = """; Catatan tempel {slot} - Papan Kerja
; Jangan ubah angka Slot: dipakai untuk mencocokkan data.

[Rainmeter]
Update=1000
AccurateText=1
AlwaysOnTop=0
Draggable=1
DynamicWindowSize=0
MouseActionCursor=1
OnRefreshAction=[!ZPos 0][!Draggable 1]

[Metadata]
Name=Catatan {slot}
Author=Latief Ahmad
Version=1.0
Information=Catatan tempel yang bisa digeser lewat selotip.

[Variables]
Slot={slot}
Ink=42,29,20,255
Mute=122,106,92,255
Paper=255,250,240,255
InkAlpha=42,29,20,64
Tape=255,255,255,170
TapeLine=42,29,20,90

[MeasureInput]
Measure=Plugin
Plugin=InputText.dll
X=12
Y=54
W=180
H=98
FontFace=Fredoka
FontSize=13.5
FontColor=42,29,20,255
SolidColor=255,250,240,255
BorderColor=42,29,20,255
AntiAlias=1
FocusDismiss=1
InputLimit=0
UpdateDivider=-1
Command1=[]$UserInput$
Command2=[!CommandMeasure Script "CommitInput()"]
OnDismissAction=[!CommandMeasure Script "CancelInput()"]

[Script]
Measure=Script
ScriptFile=#@#Lua\\catatan.lua
UpdateDivider=1

[MeterShadow]
Meter=Shape
Shape=Rectangle 4.8,21.6,204,192,3.6 | Fill Color #InkAlpha# | StrokeWidth 0
X=0
Y=0
AntiAlias=1

[MeterCard]
Meter=Shape
Shape=Rectangle 0,14.4,204,192,3.6 | Fill Color 255,226,122,255 | StrokeWidth 3.6 | Stroke Color #Ink#
X=0
Y=0
AntiAlias=1

[MeterTape]
Meter=Shape
Shape=Rectangle 0,0,84,26.4,1.2 | Fill Color #Tape# | StrokeWidth 2.4 | Stroke Color #TapeLine#
X=60
Y=2.4
AntiAlias=1
ToolTipText=Seret catatan untuk menggeser

[MeterText]
Meter=String
X=12
Y=54
W=180
H=98
StringAlign=LeftTop
FontFace=Fredoka Bold
FontSize=13.5
FontColor=42,29,20,255
AntiAlias=1
ClipString=2
Text=

[MeterSwatch]
Meter=Shape
Shape=Ellipse 10.8,10.8,10.8 | Fill Color 251,184,204,255 | StrokeWidth 2.4 | Stroke Color #Ink#
X=170.4
Y=176.4
AntiAlias=1
LeftMouseUpAction=[!CommandMeasure Script "CycleColor()"]
ToolTipText=Ganti warna catatan

[MeterEditHit]
Meter=Shape
Shape=Rectangle 0,0,180,98,0 | Fill Color 0,0,0,1 | StrokeWidth 0
X=12
Y=54
AntiAlias=1
LeftMouseUpAction=[!CommandMeasure Script "EditNote()"]
ToolTipText=Klik untuk menulis

[MeterCloseCircle]
Meter=Shape
Shape=Ellipse 28,186.4,11.2 | Fill Color 255,250,240,235 | StrokeWidth 2.4 | Stroke Color #Ink#
X=0
Y=0
AntiAlias=1

[MeterCloseX]
Meter=String
X=28
Y=186.4
StringAlign=CenterCenter
FontFace=Fredoka Bold
FontSize=15.3
FontColor=122,106,92,255
AntiAlias=1
Text=×
MouseOverAction=[!CommandMeasure Script "HoverClose(true)"]
MouseLeaveAction=[!CommandMeasure Script "HoverClose(false)"]
LeftMouseUpAction=[!CommandMeasure Script "DeleteNote()"]
ToolTipText=Hapus catatan

[MeterCloseHit]
Meter=Shape
Shape=Rectangle 16,174,24,24,0 | Fill Color 0,0,0,1 | StrokeWidth 0
X=0
Y=0
AntiAlias=1
MouseOverAction=[!CommandMeasure Script "HoverClose(true)"]
MouseLeaveAction=[!CommandMeasure Script "HoverClose(false)"]
LeftMouseUpAction=[!CommandMeasure Script "DeleteNote()"]
ToolTipText=Hapus catatan
"""

for slot in range(1, 6):
    folder = ROOT / f"Catatan{slot}"
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"Catatan{slot}.ini"
    path.write_text(TEMPLATE.format(slot=slot), encoding="utf-16")
    print("wrote", path)
