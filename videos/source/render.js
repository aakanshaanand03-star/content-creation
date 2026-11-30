const {chromium}=require('playwright');const {spawn}=require('child_process');const fs=require('fs');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
const errs=[];p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>{if(m.type()==='error')errs.push(m.text())});
await p.goto('file://'+__dirname+'/video.html');await p.waitForFunction('window.ready===true');
const mode=process.argv[2];
if(mode==='preview'){const ts=process.argv[3].split(',').map(Number);for(const t of ts){await p.evaluate(t=>renderFrame(t),t);await p.screenshot({path:`prev_${t}.jpg`,type:'jpeg',quality:80})}}
else{const ff=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-framerate','30','-c:v','mjpeg','-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','17','-preset','slow','-r','30','silent.mp4']);
 const t0=Date.now();for(let f=0;f<900;f++){await p.evaluate(t=>renderFrame(t),f/30);const buf=await p.screenshot({type:'jpeg',quality:95});if(!ff.stdin.write(buf))await new Promise(r=>ff.stdin.once('drain',r));if(f%150==0)console.log('frame',f,((Date.now()-t0)/1000).toFixed(0)+'s')}
 ff.stdin.end();await new Promise(r=>ff.on('close',r));}
console.log('errors:',errs.slice(0,5));await b.close()})();
