"""Vytvoří launcher ikony mravence bez externích knihoven."""
from pathlib import Path
import math, struct, zlib
root = Path("android/app/src/main/res")
BG = (248, 193, 104, 255)
DARK = (43, 30, 30, 255)
LIGHT = (255, 247, 215, 255)
def segment(x,y,ax,ay,bx,by,r):
    dx,dy=bx-ax,by-ay
    t=max(0,min(1,((x-ax)*dx+(y-ay)*dy)/(dx*dx+dy*dy)))
    return (x-ax-t*dx)**2+(y-ay-t*dy)**2 <= r*r
def ellipse(x,y,cx,cy,rx,ry):
    return ((x-cx)/rx)**2+((y-cy)/ry)**2<=1
def pixel(x,y,foreground):
    if foreground:
        x=(x-.5)/.65+.5; y=(y-.5)/.65+.5
    legs=[(.42,.43,.20,.28),(.42,.50,.16,.50),(.42,.57,.20,.75),(.58,.43,.80,.28),(.58,.50,.84,.50),(.58,.57,.80,.75),(.44,.25,.35,.10),(.56,.25,.65,.10)]
    if ellipse(x,y,.465,.26,.025,.025) or ellipse(x,y,.535,.26,.025,.025):
        return LIGHT
    if any(segment(x,y,*q,.023) for q in legs) or ellipse(x,y,.50,.29,.12,.13) or ellipse(x,y,.50,.49,.09,.13) or ellipse(x,y,.50,.71,.18,.17):
        return DARK
    return (0,0,0,0) if foreground else BG
def png(path,size,foreground=False):
    data=bytearray()
    for y in range(size):
        data.append(0)
        for x in range(size):
            samples=[pixel((x+a)/size,(y+b)/size,foreground) for a,b in ((.25,.25),(.75,.25),(.25,.75),(.75,.75))]
            data.extend(sum(c[i] for c in samples)//4 for i in range(4))
    def chunk(t,d):
        return struct.pack(">I",len(d))+t+d+struct.pack(">I",zlib.crc32(t+d)&0xffffffff)
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_bytes(b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">2I5B",size,size,8,6,0,0,0))+chunk(b"IDAT",zlib.compress(data))+chunk(b"IEND",b""))
for density,size in (("mdpi",48),("hdpi",72),("xhdpi",96),("xxhdpi",144),("xxxhdpi",192)):
    folder=root/("mipmap-"+density)
    png(folder/"ic_launcher.png",size)
    png(folder/"ic_launcher_round.png",size)
    png(folder/"ic_launcher_foreground.png",int(size*2.25),True)
bg=root/"drawable/ic_launcher_background.xml"
bg.parent.mkdir(parents=True,exist_ok=True)
bg.write_text('<?xml version="1.0" encoding="utf-8"?><shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle"><solid android:color="#F8C168"/></shape>',encoding="utf-8")
