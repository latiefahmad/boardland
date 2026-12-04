# -*- coding: utf-8 -*-
"""Pita hewan kecil: jendela 324x66 di atas papan, animasi idle/walk/run.

Calico, Kitsune, atau Bebek berjalan dari x=192 sampai x=408 (lokal 0..216),
berhenti sebentar di ujung, berbalik, lalu berlari kecil sebelum berjalan
lagi. Pita ini transparan, click-through, dan tidak bisa digeser.
"""
from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / "skin" / "Kucing" / "Kucing.ini"
OUT.parent.mkdir(parents=True, exist_ok=True)

L = []


def a(line=""):
    L.append(line)


a("[Rainmeter]")
a("Update=167")
a("AccurateText=1")
a("MouseActionCursor=0")
a("AlwaysOnTop=0")
a("Draggable=0")
a("DynamicWindowSize=0")
a("DefaultWindowX=192")
a("DefaultWindowY=909")
a("OnRefreshAction=[!ZPos 0][!Draggable 0][!ClickThrough 1]")
a("ClickThrough=1")
a("")
a("[Metadata]")
a("Name=Hewan")
a("Author=Latief Ahmad")
a("Version=1.0")
a("Information=Calico, Kitsune, atau Bebek piksel yang berjalan di atas rak papan.")
a("")
a("[Variables]")
a("CatX=0")
a("Pet=kucing")
a("Sprite=kucing-walk-1-kanan")
a("")
a("[Script]")
a("Measure=Script")
a("ScriptFile=#@#Lua\\kucing.lua")
a("")
a("; Kanvas transparan menentukan ukuran jendela pita.")
a("[MeterStage]")
a("Meter=Shape")
a("Shape=Rectangle 0,0,324,66,0 | Fill Color 0,0,0,0 | StrokeWidth 0")
a("X=0")
a("Y=0")
a("AntiAlias=1")
a("")
a("; Satu meter gambar; nama berkas diganti oleh kucing.lua tiap tick.")
a("[MeterPet]")
a("Meter=Image")
a("ImageName=#@#Images\\Cat\\#Sprite#.png")
a("X=#CatX#")
a("Y=0")
a("W=96")
a("H=66")
a("AntiAlias=0")
a("DynamicVariables=1")
a("")

OUT.write_text("\n".join(L), encoding="utf-16")
print("wrote", OUT, "lines", len(L))
