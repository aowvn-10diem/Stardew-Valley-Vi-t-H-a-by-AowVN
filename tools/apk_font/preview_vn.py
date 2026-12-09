"""Anh preview theo quy chuan font viet hoa (nhom de loi + dong test) cho 4 font game.
Dung: python3 -I preview_vn.py <than_font_dir (Fonts/*.xnb.bin)> <font_bold.png> <ra_dir> [scale]"""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import fontkit as K, fontbuild as FB
from PIL import Image
FULL="""Á À Ả Ã Ạ Ă Ắ Ằ Ẳ Ẵ Ặ Â Ấ Ầ Ẩ Ẫ Ậ
É È Ẻ Ẽ Ẹ Ê Ế Ề Ể Ễ Ệ  Í Ì Ỉ Ĩ Ị
Ó Ò Ỏ Õ Ọ Ô Ố Ồ Ổ Ỗ Ộ Ơ Ớ Ờ Ở Ỡ Ợ
Ú Ù Ủ Ũ Ụ Ư Ứ Ừ Ử Ữ Ự  Ý Ỳ Ỷ Ỹ Ỵ Đ
á à ả ã ạ ă ắ ằ ẳ ẵ ặ â ấ ầ ẩ ẫ ậ
é è ẻ ẽ ẹ ê ế ề ể ễ ệ  í ì ỉ ĩ ị
ó ò ỏ õ ọ ô ố ồ ổ ỗ ộ ơ ớ ờ ở ỡ ợ
ú ù ủ ũ ụ ư ứ ừ ử ữ ự  ý ỳ ỷ ỹ ỵ đ"""
TEST="""D Đ d đ
Đường đúng đắn đất đẹp đầu tư
Đẹp đẽ đầy đủ đúng điệu
Ơ Ớ Ờ Ở Ỡ Ợ  ơ ớ ờ ở ỡ ợ
Ư Ứ Ừ Ử Ữ Ự  ư ứ ừ ử ữ ự
Ả ả Ẩ ẩ Ể ể Ỉ ỉ Ỏ ỏ Ổ ổ Ở ở Ủ ủ Ử ử Ỷ ỷ
Ã ã Ẫ ẫ Ễ ễ Ĩ ĩ Õ õ Ỗ ỗ Ỡ ỡ Ũ ũ Ữ ữ Ỹ ỹ
Ạ ạ Ẹ ẹ Ị ị Ọ ọ Ộ ộ Ợ ợ Ụ ụ Ự ự Ỵ ỵ"""
def sprite(png,text,bg):
    im=Image.open(png);W=im.width;lines=text.split('\n')
    can=Image.new('RGBA',(max(len(l) for l in lines)*8+8,len(lines)*18+4),bg)
    for j,l in enumerate(lines):
        for i,ch in enumerate(l):
            n=ord(ch)-32;can.alpha_composite(im.crop((n*8%W,n*8//W*16,n*8%W+8,n*8//W*16+16)),(4+i*8,2+j*18))
    return can
def main(fd,bold,out,scale=3):
    os.makedirs(out,exist_ok=True)
    for n in ['SmallFont','SpriteFont1','tinyFont']:
        f,G=K.load(os.path.join(fd,n+'.xnb.bin'));f['ls']=int(f['ls']*1.6)  # gian dong de nhin ro dau (chi preview)
        miss=[c for c in FULL if not c.isspace() and c not in G]
        for tag,t in (('day_du',FULL),('nhom_de_loi',TEST)):
            FB.render(G,f,t,scale=2 if n=='tinyFont' else scale).save(os.path.join(out,'%s_%s.png'%(n,tag)))
        print(n,'thieu glyph:',''.join(miss) or 'khong')
    for tag,t in (('day_du',FULL),('nhom_de_loi',TEST)):
        c=sprite(bold,t,(40,40,90,255));c.resize((c.width*scale,c.height*scale),Image.NEAREST).save(os.path.join(out,'font_bold_%s.png'%tag))
    im=Image.open(bold);W=im.width
    miss=[c for c in FULL if not c.isspace() and not im.crop(((ord(c)-32)*8%W,(ord(c)-32)*8//W*16,(ord(c)-32)*8%W+8,(ord(c)-32)*8//W*16+16)).getbbox()]
    print('font_bold thieu glyph:',''.join(miss) or 'khong')
if __name__=='__main__': main(*sys.argv[1:4])
