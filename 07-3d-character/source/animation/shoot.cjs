const {chromium}=require('playwright'),fs=require('fs'),path=require('path');const S='/tmp/claude-0/s/663887126243/scratchpad/';const job=JSON.parse(process.argv[2]);
(async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const p=await b.newPage({viewport:{width:job.w||1080,height:job.h||1920}});p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>m.type()=='error'&&!/ERR_FAILED|404/.test(m.text())&&console.log(m.text().slice(0,900)));
await p.route('**/*',r=>{const u=new URL(r.request().url());let f;if(u.host=='x.test')f=S+(/(rig|speech)\.json/.test(u.pathname)?'an':'site_an')+u.pathname;else if(u.host.includes('jsdelivr'))f=S+'gp/node_modules/three'+u.pathname.replace(/^\/npm\/three@[\d.]+/,'');else return r.abort();if(!fs.existsSync(f))return r.abort();
r.fulfill({body:fs.readFileSync(f),contentType:{'.html':'text/html','.js':'text/javascript','.glb':'model/gltf-binary','.json':'application/json'}[path.extname(f)]})});
await p.goto('http://x.test/anim.html');await p.waitForSelector('body[data-ready]',{timeout:25000,state:'attached'});
for(const x of job.items){await p.evaluate(x=>{window.__dbg=x.dbg;window.__at=x.at;if(x.c)__hand(x.c,x.s||0);if(typeof x.f=='number')__frame(x.f);else __test(x.pose,x.m)},x);await p.screenshot({path:S+x.o,type:x.o.endsWith('jpg')?'jpeg':'png',...(x.o.endsWith('jpg')?{quality:95}:{})})}
if(job.pick)console.log(JSON.stringify(await p.evaluate(()=>__pick())));await b.close()})()
