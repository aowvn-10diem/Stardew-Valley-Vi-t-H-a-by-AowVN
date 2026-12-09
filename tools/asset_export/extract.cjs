// node extract.cjs <ContentDir> <outDir> <manifest.jsonl>
const XNB=require(process.env.XNBJS);const fs=require('fs');const path=require('path');
const toBuf=async d=>(d&&d.arrayBuffer)?await d.arrayBuffer():d;console.log=()=>{};console.warn=()=>{};
const [src,out,man]=process.argv.slice(2);
const files=[];(function walk(d){for(const e of fs.readdirSync(d,{withFileTypes:true})){const p=path.join(d,e.name);if(e.isDirectory())walk(p);else if(e.name.endsWith('.xnb'))files.push(p);}})(src);
files.sort();fs.mkdirSync(path.dirname(man),{recursive:true});const mf=fs.createWriteStream(man);mf.on('error',e=>{process.stderr.write('MF '+e+'\n');process.exit(2)});
(async()=>{let n=0;for(const f of files){const rel=path.relative(src,f).split(path.sep).join('/');const base=path.basename(f,'.xnb');
 let rec={xnb:rel};
 try{const buf=fs.readFileSync(f);const x=XNB.bufferToXnb(buf.buffer.slice(buf.byteOffset,buf.byteOffset+buf.length));
  const t=x.content&&x.content.type||x.readers?.[0]?.type||'?';rec.reader=(x.readers?.[0]?.type)||t;
  const outs=await XNB.xnbDataToFiles(x,{fileName:base});
  const pngs=outs.filter(o=>o.extension==='png');
  if(pngs.length){const dir=path.join(out,path.dirname(rel));fs.mkdirSync(dir,{recursive:true});
   rec.png=[];for(const o of pngs){const name=base+'.png';fs.writeFileSync(path.join(dir,name),Buffer.from(await toBuf(o.data)));rec.png.push(path.dirname(rel)+'/'+name);}
   const js=outs.find(o=>o.extension==='json');if(/SpriteFont/i.test(rec.reader)&&js){fs.writeFileSync(path.join(dir,base+'.font.json'),Buffer.from(await toBuf(js.data)));rec.fontjson=path.dirname(rel)+'/'+base+'.font.json';}
  }
 }catch(e){rec.error=String(e&&e.message||e).slice(0,200);}
 mf.write(JSON.stringify(rec)+'\n');if(++n%250==0)console.error(n,'/',files.length);}
 mf.end();})();
