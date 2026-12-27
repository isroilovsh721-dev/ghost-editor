const DUR=[6,7,6];
const drop=(t,t0,y)=>{const p=P(t,t0,t0+.34);if(p<=0)return null;const e=t>t0+.34?Math.exp(-9*(t-t0-.34))*Math.sin(26*(t-t0-.34)):0;return{y:L(-500,y,p*p),q:1-.13*e}};
// 1: "Bu nima bo'ladi?"  (pastki qism viktorina stikeri uchun bo'sh)
function st1(t){const Y=860,S=1.35,n=drop(t,.9,Y),r=drop(t,1.5,Y);let s=bg(B.c)+circ(540,900,400*back(P(t,.1,.6)),'#FFDDB0');
 if(n)s+=`<ellipse cx="560" cy="${Y+330*S}" rx="${240*S*P(t,1,1.24)}" ry="${60*S*P(t,1,1.24)}" fill="#140C06" opacity=".14"/>`+g(540,n.y+(1-n.q)*330*S,S*(2-n.q),S*n.q,`<g transform="translate(0 80)">${noriS}</g>`);
 if(r)s+=g(540,r.y,S*(2-r.q),S*r.q,`<g transform="translate(0 40)">${riceS}</g>`);
 const q=back(P(t,2.2,2.6)),w=1+.035*Math.sin((t-2.6)*5)*P(t,2.6,3);if(q>0)s+=g(540,Y,S*q*w,S*q*w,`<path d="M-202 30C-214-60-140-150 0-152C140-150 214-60 202 30C160 66-160 66-202 30Z" fill="${B.c}" stroke="${B.o}" stroke-width="11" stroke-dasharray="32 24" stroke-dashoffset="${-t*46}" stroke-linecap="round"/><text y="12" font-size="150" text-anchor="middle" fill="${B.o}">?</text>`);
 return[s+word(t,.2,'Bu nima',540,370,120,B.k)+word(t,.45,'bo‘ladi?',540,505,120,B.o),'']}
// 2: chizma | haqiqiy
function st2(t){const k=.82,s=Z*k,x=t<1?1080:540+(t<1.7?L(540,-330,io(P(t,1,1.7))):-330*Math.cos((t-1.7)*1.6)*L(1,.0,io(P(t,5.4,6.4))));
 const cy=880+(0);zal.style.transform=`translate(${540-PX*s}px,${cy-PY*s}px) scale(${s})`;W.style.clipPath=`inset(0 0 0 ${x}px)`;
 let a=bg(B.o)+circ(540,880,395,B.o2)+g(540,(900-1010)*k+cy,1.9*k,1.9*k,full);
 const tag=(n,xx,o,w)=>o>0?g(xx,1385,o,o,`<rect x="${-w/2}" y="-46" width="${w}" height="92" rx="46" fill="${B.k}"/>`+text(n,0,17,46,B.c)):'';
 let c=`<rect width="1080" height="440" fill="${B.o}"/><rect y="1470" width="1080" height="450" fill="${B.o}"/>`+(x<1080?`<path d="M${x} 440V1470" stroke="${B.c}" stroke-width="12"/><circle cx="${x}" cy="955" r="50" fill="${B.c}"/><path d="M${x-10} 935L${x-28} 955L${x-10} 975M${x+10} 935L${x+28} 955L${x+10} 975" stroke="${B.o}" stroke-width="9" fill="none" stroke-linecap="round" stroke-linejoin="round"/>`:'')
 +tag('Chizma',205,back(P(t,.4,.8))*P(x,350,400),290)+tag('Haqiqiy',870,(1-P(x,660,715)),310)+word(t,.15,'Qaysi biri',540,275,104,B.k)+word(t,.4,'mazaliroq?',540,392,104,B.c);
 return[a,c]}
// 3: video chiqdi (karta ichida reklamaning o'zi, eng qiziq joyida to'xtaydi)
function st3(t){const p=back(P(t,.35,.85)),v=4.02+cl(t-.6,0,4.9);V.style.display=p>0?'':'none';V.style.transform=`translate(0,${L(1500,0,p)}px)`;window.vf=Math.round(v*60);
 const y=L(1500,0,p),b=Math.sin(t*6)*9;
 return[bg(B.o)+circ(540,950,560*back(P(t,.1,.7)),B.o2)+`<rect x="246" y="${446+y}" width="588" height="1008" rx="66" fill="${B.k}"/>`,
 word(t,.15,'Yangi reklama',540,270,100,B.k)+word(t,.4,'chiqdi!',540,390,110,B.c)+word(t,1.5,'Oxiri profilda',540,1545,82,B.k)+(t>1.8?`<path d="M540 ${1585+b}V${1655+b}M506 ${1623+b}L540 ${1657+b}L574 ${1623+b}" stroke="${B.c}" stroke-width="16" fill="none" stroke-linecap="round" stroke-linejoin="round" opacity="${P(t,1.8,2.1)}"/>`:'')]}
window.story=async(n,t,dir)=>{W.style.display=n==1?'':'none';V.style.display='none';const[a,c]=[st1,st2,st3][n](t);A.innerHTML=a;TOP.innerHTML=c;if(n==2){V.src=`${dir}/${String(vf).padStart(4,'0')}.jpg`;await V.decode()}};
