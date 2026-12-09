"""Sinh glyph tieng Viet cho font khu rang cua (tinyFont): giu chu goc cua game,
chi lay phan DAU (thanh, mu, moc, trang) render tu TTF dam roi ghep vao, can theo khung chu goc."""
import sys,os,unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fontkit as K
from PIL import Image, ImageDraw, ImageFont, ImageChops

TTF='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'

def _render(ch,fnt,S=200):
    im=Image.new('L',(S,S),0);ImageDraw.Draw(im).text((S//4,S//4),ch,font=fnt,fill=255);return im

def base_in_font(ch,G):
    """chu co san trong font gan nhat voi ch (bo dan dau tu ngoai vao)"""
    d=unicodedata.normalize('NFD',ch)
    for k in range(len(d),0,-1):
        c=unicodedata.normalize('NFC',d[:k])
        if len(c)==1 and c in G and (k==len(d) or c!=ch): 
            if c!=ch: return c
    return d[0] if d[0] in G else None

def make(G,ch,ttf=TTF):
    if ch in 'đĐ':
        src='Ð' if ch=='Đ' else None
        if src and src in G: return _copy(G[src],ch)
    b=base_in_font(ch,G)
    if ch=='đ': b='d'
    if b is None: return None
    gb=G[b];cb,oy=_cell(gb)
    ref=G['o'];rc,roy=_cell(ref);ro=rc.getbbox();ro=(ro[0],ro[1]+roy-oy,ro[2],ro[3]+roy-oy)
    xh=ro[3]-ro[1]
    # chon co chu TTF sao cho chieu cao 'o' khop
    size=40
    for _ in range(3):
        fnt=ImageFont.truetype(ttf,size);bo=_render('o',fnt).getbbox();size=max(4,int(round(size*xh/(bo[3]-bo[1]))))
    fnt=ImageFont.truetype(ttf,size)
    tb=_render(b,fnt);tt=_render(ch if ch!='đ' else 'đ',fnt)
    diff=ImageChops.subtract(tt,tb)
    diff=diff.point(lambda v:255 if v>=110 else (v*2 if v>40 else 0))
    if not diff.getbbox(): return None
    # can: khung chu goc TTF -> khung chu goc game
    bbT=tb.getbbox();bbG=cb.getbbox()
    # can giua ngang, can day (baseline) doc
    dx=((bbG[0]+bbG[2])-(bbT[0]+bbT[2]))/2.0;dy=bbG[3]-bbT[3]
    if b.lower() in 'iı' and ch.lower()!='ị':
        # bo cham i
        cb=cb.copy();px=cb.load();top=ro[1]
        for y in range(0,max(0,top)):
            for x in range(cb.width): px[x,y]=(0,0,0,0)
    PAD=40
    db=diff.getbbox()
    x0=min(0,int(db[0]+dx));y0=min(0,int(db[1]+dy));x1=max(cb.width,int(db[2]+dx)+1);y1=max(cb.height,int(db[3]+dy)+1)
    canvas=Image.new('RGBA',(x1-x0,y1-y0),(0,0,0,0));canvas.alpha_composite(cb,(-x0,-y0))
    mark=Image.new('RGBA',diff.size,(255,255,255,0));mark.putalpha(diff)
    canvas.alpha_composite(mark,(int(round(dx))-x0,int(round(dy))-y0))
    bb=canvas.getbbox()
    ng=K.Glyph();ng.ch=ch;ng.img=canvas.crop(bb)
    ng.cx=bb[0]+x0;ng.cy=bb[1]+y0+oy
    extra=max(0,(bb[2]+x0)-max(gb.cw,gb.cx+gb.img.width))
    ng.cw=gb.cw+extra;ng.chh=gb.chh;k=list(gb.kern);k[1]+=extra;ng.kern=k
    return ng

def _cell(g):
    """anh o chu, goc toa do y = min(0,cy) de khong cat phan nam tren dong (cy am)"""
    oy=min(0,g.cy)
    im=Image.new('RGBA',(max(g.cw,g.cx+g.img.width),max(g.chh,g.cy+g.img.height)-oy),(0,0,0,0))
    im.paste(g.img,(g.cx,g.cy-oy));return im,oy

def _copy(g,ch):
    ng=K.Glyph();ng.ch=ch;ng.cw,ng.chh,ng.cx,ng.cy=g.cw,g.chh,g.cx,g.cy;ng.img=g.img.copy();ng.kern=list(g.kern);return ng
