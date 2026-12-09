# Tim vung chu: so anh goc EN voi cac ban ban dia hoa (xx-XX) cua chinh game -> vung khac nhau = vung co chu.
import sys, os, json, re, numpy as np
from PIL import Image, ImageDraw
png, outdir = sys.argv[1], sys.argv[2]
CELL=4; PAD=1
loc=re.compile(r'^(.*)\.([a-z]{2}-[A-Z]{2})\.png$')
groups={}
for root,_,fs in os.walk(png):
    for f in fs:
        m=loc.match(f)
        if m:
            rel=os.path.relpath(os.path.join(root,m.group(1)+'.png'),png)
            if rel.startswith(('Fonts','Strings','Data')): continue
            groups.setdefault(rel,[]).append((m.group(2),os.path.relpath(os.path.join(root,f),png)))
res=[]; os.makedirs(outdir+'/crops',exist_ok=True); os.makedirs(outdir+'/preview',exist_ok=True)
for base,vars_ in sorted(groups.items()):
    bp=os.path.join(png,base)
    if not os.path.exists(bp): res.append({'texture':base,'error':'no base'}); continue
    b=np.asarray(Image.open(bp).convert('RGBA')).astype(np.int16); H,W=b.shape[:2]
    mask=np.zeros((H,W),bool); used=[]; skipped=[]
    for lang,vp in sorted(vars_):
        v=np.asarray(Image.open(os.path.join(png,vp)).convert('RGBA')).astype(np.int16)
        if v.shape!=b.shape:
            skipped.append(f'{lang}:{v.shape[1]}x{v.shape[0]}')
            h=min(H,v.shape[0]); w=min(W,v.shape[1])
            mask[:h,:w]|=(np.abs(b[:h,:w]-v[:h,:w]).max(-1)>8); used.append(lang); continue
        mask|=(np.abs(b-v).max(-1)>8); used.append(lang)
    gh,gw=(H+CELL-1)//CELL,(W+CELL-1)//CELL
    g=np.zeros((gh,gw),bool)
    ys,xs=np.nonzero(mask); g[ys//CELL,xs//CELL]=True
    # gian no 1 o de noi chu cai thanh cum
    gd=g.copy(); gd[1:]|=g[:-1]; gd[:-1]|=g[1:]; gd[:,1:]|=g[:,:-1]; gd[:,:-1]|=g[:,1:]
    lab=np.zeros(g.shape,np.int32); n=0; boxes=[]
    for (y0,x0) in zip(*np.nonzero(gd)):
        if lab[y0,x0]: continue
        n+=1; st=[(y0,x0)]; lab[y0,x0]=n; ymn=ymx=y0; xmn=xmx=x0
        while st:
            y,x=st.pop(); ymn=min(ymn,y);ymx=max(ymx,y);xmn=min(xmn,x);xmx=max(xmx,x)
            for dy,dx in ((1,0),(-1,0),(0,1),(0,-1)):
                yy,xx=y+dy,x+dx
                if 0<=yy<gh and 0<=xx<gw and gd[yy,xx] and not lab[yy,xx]: lab[yy,xx]=n; st.append((yy,xx))
        x1=max(0,xmn*CELL); y1=max(0,ymn*CELL); x2=min(W,(xmx+1)*CELL); y2=min(H,(ymx+1)*CELL)
        sub=mask[y1:y2,x1:x2]
        if sub.sum()<6: continue
        boxes.append([int(x1),int(y1),int(x2-x1),int(y2-y1)])
    boxes.sort(key=lambda r:(r[1],r[0]))
    im=Image.open(bp).convert('RGBA'); key=base[:-4].replace('/','__')
    bg=Image.new('RGBA',im.size,(70,70,70,255)); bg.alpha_composite(im); d=ImageDraw.Draw(bg)
    regs=[]
    for i,(x,y,w,h) in enumerate(boxes,1):
        rid=f'{key}#{i:03d}'; cf=f'crops/{key}__{i:03d}.png'
        c=im.crop((x,y,x+w,y+h)); cbg=Image.new('RGBA',c.size,(70,70,70,255)); cbg.alpha_composite(c)
        cbg.resize((w*4,h*4),Image.NEAREST).save(os.path.join(outdir,cf))
        d.rectangle([x,y,x+w-1,y+h-1],outline=(255,0,0,255),width=2); regs.append({'id':rid,'x':x,'y':y,'w':w,'h':h,'crop':cf})
    bg.save(f'{outdir}/preview/{key}.png')
    res.append({'texture':base,'size':[W,H],'langs':used,'size_mismatch':skipped,'regions':regs})
json.dump(res,open(outdir+'/regions.json','w'),ensure_ascii=False,indent=1)
print(len(res),'textures',sum(len(r.get('regions',[])) for r in res),'regions')
for r in res: print(r['texture'],len(r.get('regions',[])),r.get('size_mismatch') or '',r.get('error',''))
