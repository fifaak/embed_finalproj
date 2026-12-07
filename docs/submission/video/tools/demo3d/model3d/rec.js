// usage: node rec.js clips.json outdir [onlyClip]
const {chromium}=require('playwright'); const fs=require('fs');
const clips=JSON.parse(fs.readFileSync(process.argv[2])); const out=process.argv[3]; const only=process.argv[4];
const FPS=30;
(async()=>{
 const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 for (const c of clips){ if(only && c.id!==only) continue;
  const p=await b.newPage({viewport:{width:1920,height:1080},deviceScaleFactor:1});
  await p.addInitScript(()=>{ let vt=1000; let cbs=[]; performance.now=()=>vt; const D0=Date.now(); Date.now=()=>D0+vt;
    window.requestAnimationFrame=cb=>{cbs.push(cb);return cbs.length};
    window.__tick=(ms)=>{vt+=ms; const c=cbs; cbs=[]; c.forEach(f=>{try{f(vt)}catch(e){console.log('ERR',e.message)}});}; });
  p.on('console',m=>{ if(/ERR|rror/.test(m.text())) console.log('page:',m.text())});
  await p.goto('file:///tmp/rec3d/rec.html'); await p.waitForTimeout(1500);
  await p.evaluate(()=>{ const g=window.__sg; g.pca.visible=false; g.controls.enableDamping=false; g.controls.autoRotate=false;
     window.__set=(k)=>{ const T=g.THREE; const t=new T.Vector3(...k.tgt); const r=k.r, az=k.az*Math.PI/180, el=k.el*Math.PI/180;
       g.camera.position.set(t.x+r*Math.cos(el)*Math.sin(az), t.y+r*Math.sin(el), t.z+r*Math.cos(el)*Math.cos(az)); g.controls.target.copy(t); };
     window.__pivotPos=()=>{const v=new g.THREE.Vector3(); g.pivot.getWorldPosition(v); return [v.x,v.y,v.z];}; });
  // warm-up (labels, toggles settle)
  for (const [k,v] of Object.entries(c.init||{})) await p.evaluate(([k,v])=>{ const g=window.__sg; if(k in {xray:1,explode:1,spin:1}) g.setToggle(k,v); else g.S[k]=v; },[k,v]);
  for(let i=0;i<40;i++) await p.evaluate(()=>window.__tick(33.333));
  const n=Math.round(c.dur*FPS); const kf=c.keys; const ev=(c.events||[]).slice();
  fs.mkdirSync(`${out}/${c.id}`,{recursive:true});
  const lerp=(a,b,k)=>a+(b-a)*k, sm=t=>t*t*(3-2*t);
  for(let f=0;f<n;f++){ const t=f/FPS;
    while(ev.length && ev[0].t<=t){ const e=ev.shift(); await p.evaluate(([k,v])=>{ const g=window.__sg; if(k in {xray:1,explode:1,spin:1}) g.setToggle(k,v); else g.S[k]=v; },[e.k,e.v]); }
    let i=0; while(i<kf.length-2 && t>kf[i+1].t) i++; const A=kf[i],B=kf[i+1]; const k=sm(Math.min(1,Math.max(0,(t-A.t)/(B.t-A.t))));
    const K={tgt:[0,1,2].map(j=>lerp(A.tgt[j],B.tgt[j],k)), r:lerp(A.r,B.r,k), az:lerp(A.az,B.az,k), el:lerp(A.el,B.el,k)};
    await p.evaluate(K=>{window.__set(K); window.__tick(33.333);},K);
    await p.screenshot({path:`${out}/${c.id}/f${String(f).padStart(4,'0')}.jpg`,type:'jpeg',quality:92});
    if(f%60==0) console.log(c.id,f,'/',n);
  }
  await p.close();
 }
 await b.close();
})();
