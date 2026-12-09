const XNB=require(process.env.XNBJS);const fs=require('fs');const path=require('path');console.log=()=>{};
const [dir,out]=process.argv.slice(2);const res={};
for(const f of fs.readdirSync(dir)){if(!f.endsWith('.xnb')||/\.[a-z]{2}-[A-Z]{2}\.xnb$/.test(f))continue;
 try{const b=fs.readFileSync(path.join(dir,f));const x=XNB.bufferToXnb(b.buffer.slice(b.byteOffset,b.byteOffset+b.length));
 const c=x.content&&x.content.content!==undefined?x.content.content:x.content; if(c&&typeof c==='object')res[f.slice(0,-4)]=c;}catch(e){process.stderr.write(f+' '+e+'\n')}}
fs.writeFileSync(out,JSON.stringify(res));
