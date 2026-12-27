// node render.cjs            -> to'liq video kadrlari; node render.cjs t1,t2,.. -> sinov kadrlari
const {chromium}=require('playwright'),fs=require('fs');(async()=>{const out=process.env.OUT,ts=process.argv[2]?process.argv[2].split(',').map(Number):null;fs.mkdirSync(out,{recursive:true});
const N=ts?ts.length:990;let next=0;await Promise.all([...Array(4)].map(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log('XATO',e.message));await p.goto('file://'+__dirname+'/anim.html');
await p.evaluate(async()=>{await document.fonts.load('800 50px D');await document.fonts.load('600 50px M');await Promise.all([...document.images].map(i=>i.decode()))});
while(next<N){const i=next++;await p.evaluate(t=>render(t),ts?ts[i]:i/60);await p.screenshot({path:`${out}/${String(i).padStart(4,'0')}.jpg`,type:'jpeg',quality:96})}await b.close()}))})()
