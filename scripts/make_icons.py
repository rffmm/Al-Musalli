# Generates the launcher icons into android-res/ (run once locally; output is committed)
import os, math
from PIL import Image, ImageDraw
S=4  # supersample
GOLD1=(245,226,176);GOLD2=(201,162,87);DARK=(16,40,31);BG=(4,25,22)

def gold_tile(size, radius_ratio=.27):
    n=size*S
    tile=Image.new("RGBA",(n,n),(0,0,0,0))
    grad=Image.new("RGBA",(n,n))
    px=grad.load()
    for y in range(n):
        for x in range(n):
            t=(x+y)/(2*n)
            px[x,y]=tuple(int(GOLD1[i]*(1-t)+GOLD2[i]*t) for i in range(3))+(255,)
    mask=Image.new("L",(n,n),0)
    ImageDraw.Draw(mask).rounded_rectangle((0,0,n-1,n-1),radius=int(n*radius_ratio),fill=255)
    tile.paste(grad,(0,0),mask)
    d=ImageDraw.Draw(tile)
    # crescent: dark disc minus offset disc
    cx,cy,r=n*.47,n*.53,n*.27
    cres=Image.new("L",(n,n),0);cd=ImageDraw.Draw(cres)
    cd.ellipse((cx-r,cy-r,cx+r,cy+r),fill=255)
    cd.ellipse((cx-r+n*.14,cy-r-n*.10,cx+r+n*.14,cy+r-n*.10),fill=0)
    tile.paste(Image.new("RGBA",(n,n),DARK+(255,)),(0,0),cres)
    # sparkle plus
    px0,py0,l,w=n*.70,n*.30,n*.085,n*.035
    d.rounded_rectangle((px0-l,py0-w/2,px0+l,py0+w/2),radius=w/2,fill=DARK)
    d.rounded_rectangle((px0-w/2,py0-l,px0+w/2,py0+l),radius=w/2,fill=DARK)
    return tile.resize((size,size),Image.LANCZOS)

def foreground(size):  # adaptive icon layer: tile inside safe zone (~58%)
    img=Image.new("RGBA",(size,size),(0,0,0,0))
    t=gold_tile(int(size*.58))
    img.paste(t,((size-t.width)//2,(size-t.height)//2),t)
    return img

def legacy(size,round_=False):
    img=Image.new("RGBA",(size,size),BG+(255,))
    t=gold_tile(int(size*.72))
    img.paste(t,((size-t.width)//2,(size-t.height)//2),t)
    m=Image.new("L",(size*S,size*S),0);md=ImageDraw.Draw(m)
    if round_: md.ellipse((0,0,size*S-1,size*S-1),fill=255)
    else: md.rounded_rectangle((0,0,size*S-1,size*S-1),radius=int(size*S*.22),fill=255)
    m=m.resize((size,size),Image.LANCZOS)
    out=Image.new("RGBA",(size,size),(0,0,0,0));out.paste(img,(0,0),m);return out

L={"mdpi":48,"hdpi":72,"xhdpi":96,"xxhdpi":144,"xxxhdpi":192}
F={"mdpi":108,"hdpi":162,"xhdpi":216,"xxhdpi":324,"xxxhdpi":432}
root="android-res"
for k in L:
    d=f"{root}/mipmap-{k}";os.makedirs(d,exist_ok=True)
    legacy(L[k]).save(f"{d}/ic_launcher.png")
    legacy(L[k],True).save(f"{d}/ic_launcher_round.png")
    foreground(F[k]).save(f"{d}/ic_launcher_foreground.png")
os.makedirs(f"{root}/values",exist_ok=True)
open(f"{root}/values/ic_launcher_background.xml","w").write('<?xml version="1.0" encoding="utf-8"?>\n<resources>\n    <color name="ic_launcher_background">#041916</color>\n</resources>\n')
os.makedirs(f"{root}/drawable",exist_ok=True)
open(f"{root}/drawable/splash.xml","w").write('''<?xml version="1.0" encoding="utf-8"?>
<layer-list xmlns:android="http://schemas.android.com/apk/res/android">
    <item><shape android:shape="rectangle"><solid android:color="#041916"/></shape></item>
    <item android:gravity="center"><bitmap android:src="@mipmap/ic_launcher_foreground" android:gravity="center"/></item>
</layer-list>
''')
# preview
legacy(512).save("icon-preview.png"); foreground(432).save("fg-preview.png")
print("ok")
