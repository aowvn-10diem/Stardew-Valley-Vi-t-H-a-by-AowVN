import json, os, re, csv, glob
from PIL import Image
S=os.environ['S']; R='/home/user/Stardew-Valley-Vi-t-H-a-by-AowVN'; OUT=S+'/pkg'
os.makedirs(OUT,exist_ok=True)
man=[json.loads(l) for l in open(S+'/export/manifest_raw.jsonl')]
regs=json.load(open(S+'/work/regions/regions.json'))
loc={r['texture']:r for r in regs}
scr={}
for f in glob.glob(S+'/screen/out*.jsonl'):
    for l in open(f):
        try: j=json.loads(l)
        except: continue
        scr[os.path.relpath(j['path'],S+'/export/png')]=j
tx={}
for f in glob.glob(S+'/screen/tx*.jsonl'):
    for l in open(f):
        try: j=json.loads(l); tx[j['id']]=j
        except: pass
# EN->VI theo key
en=json.load(open(S+'/en_strings.json'))
norm=lambda s:re.sub(r'[^a-z0-9]+',' ',s.lower()).strip()
idx={}
for fn,d in en.items():
    p=f'{R}/source/Strings/{fn}.json'
    vi=json.load(open(p,encoding='utf-8')) if os.path.exists(p) else {}
    if not isinstance(d,dict): continue
    for k,v in d.items():
        if isinstance(v,str) and 0<len(v)<=60:
            idx.setdefault(norm(v),[]).append((f'Strings/{fn}:{k}',v,vi.get(k,'')))
def match(t):
    out=[]
    for part in [p.strip() for p in t.split('|')]:
        n=norm(part)
        if len(n)<2: continue
        h=idx.get(n)
        if h: out.append(f'{part} => {h[0][2] or "(chua dich)"} [{h[0][0]}]')
    return ' ; '.join(out)
FONT={'Fonts/SpriteFont1.png','Fonts/SmallFont.png','Fonts/tinyFont.png','LooseSprites/font_bold.png','LooseSprites/font_colored.png'}
locre=re.compile(r'\.([a-z]{2}-[A-Z]{2})\.png$')
rows=[]; vrows=[]
for m in man:
    for p in m.get('png',[]):
        im=Image.open(S+'/export/png/'+p); w,h=im.size
        kind='spritefont' if 'SpriteFont' in m.get('reader','') else 'texture'
        lm=locre.search(p)
        if lm: grp='X_ban_ngon_ngu_khac (tham khao, khong ve)'; note=f'ban {lm.group(1)} cua game'
        elif p in FONT: grp='B_font (them glyph tieng Viet)'; note='font: ve them ky tu co dau; giu luoi o glyph'
        elif p in loc: grp='A_co_chu_ve_lai'; note=f"{len(loc[p]['regions'])} vung chu (game co ban rieng {len(loc[p]['langs'])} ngon ngu)"
        elif p.startswith('Fonts/'): grp='X_font_ngon_ngu_khac (khong dung)'; note='font CJK/Nga'
        elif p in scr and scr[p]['has_text']=='yes': grp='C_co_chu_can_xem'; note='Haiku thay chu: '+scr[p].get('text','')
        elif p in scr and scr[p]['has_text']=='unsure': grp='C_nghi_co_chu'; note='Haiku nghi co chu: '+scr[p].get('text','')
        else: grp='D_khong_chu'; note=''
        rows.append(dict(png=p,xnb=m['xnb'],loai=kind,rong=w,cao=h,nhom=grp,ghi_chu=note))
        if grp.startswith('C_'):
            t=scr[p].get('text','')
            vrows.append(dict(id=p[:-4].replace('/','__')+'#all',png=p,x=0,y=0,w=w,h=h,crop='',text_en=t,goi_y_vi=match(t),vi_chot='',trang_thai='cho_chot_dich'))
for r in regs:
    for g in r.get('regions',[]):
        t=tx.get(g['id'],{}); te=t.get('text_en','')
        vrows.insert(0,None) if False else None
        vrows.append(dict(id=g['id'],png=r['texture'],x=g['x'],y=g['y'],w=g['w'],h=g['h'],crop='vung_chu/'+g['crop'],text_en=te,goi_y_vi=match(te) if te else '',vi_chot='',trang_thai='cho_chot_dich'))
vrows.sort(key=lambda r:(not r['id'].count('#all')==0, r['id']))
with open(OUT+'/danh_muc_anh.csv','w',newline='',encoding='utf-8-sig') as f:
    wr=csv.DictWriter(f,fieldnames=list(rows[0]));wr.writeheader();wr.writerows(rows)
json.dump(rows,open(OUT+'/danh_muc_anh.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
with open(OUT+'/vung_chu_can_dich.csv','w',newline='',encoding='utf-8-sig') as f:
    wr=csv.DictWriter(f,fieldnames=list(vrows[0]));wr.writeheader();wr.writerows(vrows)
from collections import Counter
print(Counter(r['nhom'] for r in rows)); print(len(vrows),'vung;',sum(1 for v in vrows if v['goi_y_vi']),'co goi y VI')
