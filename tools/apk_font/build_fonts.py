#!/usr/bin/env python3
"""Sinh XNB font tieng Viet cho CA PC va Android tu than XNB goc da giai nen.
Dung: python3 -I build_fonts.py <thu_muc_than_goc> <ra_dir> [platform: a|w|both]
<thu_muc_than_goc> chua (than da giai nen, .xnb.bin) cho tung nen tang:
   <dir>/{a,w}/Fonts/{SmallFont,SpriteFont1,tinyFont}.xnb.bin
   <dir>/{a,w}/LooseSprites/{font_bold,font_colored}.xnb.bin
Ra: <ra_dir>/{apk/assets/Content, pc/Content}/... (.xnb nen LZ4; APK platform 'a', PC platform 'w') + preview PNG.
Font SpriteFont (SmallFont, SpriteFont1, tinyFont) giong het nhau giua PC va Android (chi khac ten reader o header)."""
import sys,os,struct
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import fontkit as K, fontgen as FG, fontbuild as FB, ttfmarks as T, spritetext_font as ST, xnb
import lz4.block
from PIL import Image

def pack(body,plat):
    # PC (MonoGame 3.8, ContentManager) doc duoc ca co nen LZ4 0x40 -> dung LZ4 cho ca hai nen tang
    comp=lz4.block.compress(body,mode='high_compression',store_size=False)
    return b'XNB'+plat.encode()+bytes([5,0x40])+struct.pack('<II',14+len(comp),len(body))+comp

def spritefont(raw,name):
    f,G=K.load(raw);body=open(raw,'rb').read()
    M=FG.metrics(G)
    for ch in FG.vn_chars():
        if ch in G: continue
        g=T.make(G,ch) if name=='tinyFont' else FG.compose(G,M,ch)
        if g: G[ch]=g
    out,atlas=FB.build_xnb(body,G,f,None)
    prev=FB.render(G,f,"Tiếng Việt: Ăn cơm chưa? Đường đi Pelican\nẢnh ẵm ậy ỗ ợ ừ ỹ Ỵ ẫ ể ổ ở ữ Ấ Ồ ĐÔNG",scale=2)
    return out,prev

def tex_read(body):
    rd,sh,p=xnb.header(body);t,p2=xnb.r7(body,p)
    fmt,w,h,m,sz=struct.unpack('<iiiii',body[p2:p2+20])
    rw,rh=(w>>16 or w),(h>>16 or h);pw,ph=w&0xffff,h&0xffff
    im=Image.frombytes('RGBA',(pw,ph),body[p2+20:p2+20+sz]).crop((0,0,rw,rh))
    return body[:p2],fmt,(w>>16)!=0,im

def tex_write(head,im,packed):
    w,h=im.size
    dw=(w|(w<<16)) if packed else w;dh=(h|(h<<16)) if packed else h
    data=im.tobytes()
    return head+struct.pack('<iiiii',0,dw,dh,1,len(data))+data

def main(src,out,plats):
    os.makedirs(out,exist_ok=True)
    for plat in plats:
        root=os.path.join(out,'apk/assets/Content' if plat=='a' else 'pc/Content')
        d=os.path.join(src,plat)
        for n in ['SmallFont','SpriteFont1','tinyFont']:
            body,prev=spritefont(os.path.join(d,'Fonts',n+'.xnb.bin'),n)
            os.makedirs(os.path.join(root,'Fonts'),exist_ok=True)
            open(os.path.join(root,'Fonts',n+'.xnb'),'wb').write(pack(body,plat))
            prev.save(os.path.join(out,'preview_%s.png'%n))
        pngs=[];heads=[]
        for n in ['font_bold','font_colored']:
            head,fmt,packed,im=tex_read(open(os.path.join(d,'LooseSprites',n+'.xnb.bin'),'rb').read())
            assert fmt==0,(n,fmt);p=os.path.join(out,'_%s_%s.png'%(plat,n));im.save(p);pngs.append(p);heads.append((head,packed))
        news=ST.build(pngs,out)
        os.makedirs(os.path.join(root,'LooseSprites'),exist_ok=True)
        for n,(head,packed),im in zip(['font_bold','font_colored'],heads,news):
            open(os.path.join(root,'LooseSprites',n+'.xnb'),'wb').write(pack(tex_write(head,im,packed),plat))
            im.save(os.path.join(out,'preview_%s.png'%n))
        for p in pngs: os.remove(p)
        print('xong',plat,root)

if __name__=='__main__':
    pl=sys.argv[3] if len(sys.argv)>3 else 'both'
    main(sys.argv[1],sys.argv[2],['a','w'] if pl=='both' else [pl])
