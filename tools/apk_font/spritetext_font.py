"""Mo rong LooseSprites/font_bold + font_colored (SpriteText: bong bong thoai, tieu de) cho tieng Viet.
SpriteText (ngon ngu Latin) lay o chu theo cong thuc: num = ma_ky_tu - 32,
rect = (num*8 % W, num*8 // W * 16 [+224 neu chu Junimo], 8, 16).
=> Chi can doi chieu rong anh W=2048 (256 o/hang) va ve o chu Viet dung vi tri ma Unicode; khong can sua code game.
Bo cuc cu (W=128): hang 0-13 chu thuong num 0..223, hang 14-27 chu Junimo num 0..223, hang 28+ num 448+.
Dung: python3 -I spritetext_font.py <font_bold.png> <font_colored.png> <out_dir>"""
import sys,unicodedata
from PIL import Image
OW=128;NW=2048
def old_cells(im):
    """tra ve {('n'|'j', num): o 8x16}"""
    out={}
    for r in range(im.height//16):
        for c in range(OW//8):
            k=r*16+c
            cell=im.crop((c*8,r*16,c*8+8,r*16+16))
            if not cell.getbbox(): continue
            if 14<=r<=27: out[('j',k-224)]=cell
            else: out[('n',k)]=cell
    return out
def pos(kind,num):
    return (num*8%NW, num*8//NW*16+(224 if kind=='j' else 0))

MK={ # 2=net chinh, 1=bong, 0=vien mo (ma mau lay theo tung anh)
 'grave':['122.','.122'],'acute':['.122','122.'],'tilde':['.02202','02.22.'],
 'circ':['.1222.','122.22'],'breve':['12..12','.1222.'],'hook':['1220','..22','.12.'],
 'hook2':['1220','.12.'],'dot':['122','11.']}
TONES={'́':'acute','̀':'grave','̉':'hook','̃':'tilde','̣':'dot'}
MODS={'̂':'circ','̆':'breve','̛':'horn'}

def vn_chars():
    out=set()
    for b in 'aAeEiIoOuUyY':
        for m in ['','̂','̆','̛']:
            for t in ['','́','̀','̉','̃','̣']:
                s=unicodedata.normalize('NFC',b+m+t)
                if len(s)==1: out.add(s)
    return sorted(out|{'đ','Đ'})

class Cell:
    def __init__(s,img,pal): s.im=img.copy();s.pal=pal
    def bbox(s): return s.im.getbbox()
    def put(s,shape,x,y):
        for r,l in enumerate(shape):
            for c,ch in enumerate(l):
                if ch!='.' and 0<=x+c<8 and 0<=y+r<16: s.im.putpixel((x+c,y+r),s.pal[ch])
    def shift(s,dx,dy):
        n=Image.new('RGBA',(8,16),(0,0,0,0));n.paste(s.im,(dx,dy));s.im=n

def palette(cells):
    """mau 0/1/2 lay tu dau huyen cua 'a' (a` - a)"""
    a=cells[('n',ord('à')-32)];b=cells[('n',ord('a')-32)]
    cols=[];
    for y in range(16):
        for x in range(8):
            p=a.getpixel((x,y))
            if p[3] and b.getpixel((x,y))[3]==0: cols.append(p)
    # grave ['122.','.122'] => pixel dau tien la '1', thu hai la '2'
    pal={'1':cols[0],'2':cols[1]}
    # '0' = mau vien mo: lay tu o 'a' goc hang dau ('.02222..')
    for x in range(8):
        p=b.getpixel((x,6))
        if p[3]: pal['0']=p;break
    return pal

def compose(cells,pal,ch):
    d=unicodedata.normalize('NFD',ch);base=d[0];marks=d[1:]
    tones=[TONES[m] for m in marks if m in TONES];mods=[MODS[m] for m in marks if m in MODS]
    lower=base.islower()
    if ch=='Đ': return Cell(cells[('n',ord('Ð')-32)],pal)
    src='d' if ch=='đ' else base
    if base=='i' and any(t!='dot' for t in tones): src='ı'
    key=('n',ord(src)-32) if src!='ı' else ('n',99)
    c=Cell(cells[key],pal)
    if ch=='đ':
        x0,y0,x1,y1=c.bbox();c.put(['122222'],x1-5,y0+2);return c
    if 'dot' in tones and not lower: c.shift(0,-2)
    x0,y0,x1,y1=c.bbox();cx=(x0+x1)/2.0
    if lower: xtop=6 if base not in 'i' else 6
    else: xtop=y0
    def left(shape,sh=0): return int(round(cx-len(shape[0])/2.0))+sh
    if 'horn' in mods:
        # moc gan vao vai tren ben phai, nho len 2 dong tren than chu
        if x1>=7 and x0>0: c.shift(-1,0);x0-=1;x1-=1;cx-=1
        elif x1>=8:  # chu rong het o (U): bo 1 cot giua de co cho moc
            n=Image.new('RGBA',(8,16),(0,0,0,0));n.paste(c.im.crop((0,0,3,16)),(0,0));n.paste(c.im.crop((4,0,8,16)),(3,0));c.im=n;x1-=1;cx-=0.5
        c.put(['..12','.122','.2..'],x1-2,xtop-2)
    top=xtop-1  # dong ngay tren than chu (de 1 dong trong)
    if 'horn' in mods: top=xtop-2
    mod=[m for m in mods if m in('circ','breve')]
    if mod:
        s=MK[mod[0]];y=top-len(s)+ (1 if lower else 1);c.put(s,left(s),y);top=y-0
    for t in tones:
        if t=='dot':
            s=MK['dot'];yb=12 if lower else 13
            if base in 'yY': c.put(s,left(s)+1,14);continue
            c.put(s,left(s),yb+1);continue
        s=MK[t]
        if mod and t=='hook': s=MK['hook2']
        sh=0
        if mod: sh={'acute':2,'grave':-2,'hook':2,'tilde':0}[t]
        if 'horn' in mods: sh=-1
        y=top-len(s)+ (0 if mod else 0)
        if not mod and lower: y=top-len(s)
        c.put(s,left(s,sh),max(0,y))
    return c

def build(paths,outdir):
    ims=[Image.open(p).convert('RGBA') for p in paths]
    outs=[]
    for im in ims:
        cells=old_cells(im);pal=palette(cells)
        new={}
        for k,v in cells.items(): new[k]=v
        for ch in vn_chars():
            n=ord(ch)-32
            if ('n',n) in cells: continue
            new[('n',n)]=compose(cells,pal,ch).im
        H=max(pos(k,n)[1] for (k,n) in new)+16;H=1<<(H-1).bit_length()
        out=Image.new('RGBA',(NW,H),(0,0,0,0))
        for (k,n),cimg in new.items(): out.paste(cimg,pos(k,n))
        outs.append(out)
    return outs

if __name__=='__main__':
    import os
    outs=build(sys.argv[1:3],sys.argv[3])
    for p,o in zip(sys.argv[1:3],outs): o.save(os.path.join(sys.argv[3],os.path.basename(p))); print(p,o.size)
