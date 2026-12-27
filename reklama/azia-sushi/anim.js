const T=16.5, cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)), P=(t,a,b)=>cl((t-a)/(b-a)), L=(a,b,p)=>a+(b-a)*p;
const oC=p=>1-(1-p)**3, oE=p=>p>=1?1:1-2**(-10*p), iC=p=>p**3, io=p=>p<.5?4*p**3:1-(2-2*p)**3/2;
const back=p=>p<=0?0:1+2.4*(p-1)**3+1.4*(p-1)**2, spr=p=>p<=0?0:p>=1?1:1-Math.exp(-6.5*p)*Math.cos(13*p);
const bg=c=>`<rect width="1080" height="1920" fill="${c}"/>`, circ=(x,y,r,c)=>r>0?`<circle cx="${x}" cy="${y}" r="${r}" fill="${c}"/>`:'';
const g=(x,y,sx,sy,s,rot=0)=>`<g transform="translate(${x} ${y}) rotate(${rot}) scale(${sx} ${sy})">${s}</g>`;
// pop: so'z pastdan sakrab chiqadi
const word=(t,t0,s,x,y,z,f)=>{const p=P(t,t0,t0+.45);return p<=0?'':`<g opacity="${cl(p*4)}">${g(x,y+L(90,0,back(p)),L(.8,1,back(p)),L(.8,1,back(p)),text(s,0,0,z,f))}</g>`};
// ---- 1. dona
function s1(t){const G=1190;let y,sq=1,rot=-38;
 if(t<.42){y=L(-250,G,(t/.42)**2);rot=L(-190,-38,t/.42);sq=1.1}
 else if(t<.98){const p=(t-.42)/.56;y=G-1300*.27*p*(1-p)*4*.75;rot=-38+360*io(p)}
 else if(t<1.24){const p=(t-.98)/.26;y=G-55*p*(1-p)*4}
 else if(t<1.5)y=G; else if(t<1.78){y=G-430*oC(P(t,1.5,1.78));rot=-38-200*P(t,1.5,1.78)} else {y=L(G-430,G,P(t,1.78,1.95)**2);rot=-238-160*P(t,1.78,1.95)}
 for(const [h,a] of [[.42,.32],[.98,.16]]) if(t>=h&&t<h+.2)sq=1-a*Math.sin(Math.PI*P(t,h,h+.2));
 if(t>1.36&&t<1.5)sq=1-.2*P(t,1.36,1.5);
 const hh=cl((G-y)/900);let puff='';for(const h of[.42,.98]){const p=P(t,h,h+.4);if(p>0&&p<1)for(let i=0;i<8;i++){const d=i<4?-1:1,k=i%4;puff+=circ(540+d*(150+oC(p)*(120+k*55)),1405-Math.sin(p*3.1)*(20+k*26),(16-k*2)*(1-p),B.c)}}
 return bg(B.o)+circ(540,1130,420*back(P(t,.3,.8)),B.o2)+`<ellipse cx="540" cy="1420" rx="${L(260,90,hh)}" ry="${L(44,16,hh)}" fill="${B.o3}"/>`+puff+
 `<g transform="translate(540 ${y+(1-sq)*160}) scale(${2-sq} ${sq})">${grain(0,0,11.5,rot)}</g>`+word(t,.45,'Hammasi bitta',540,400,98,B.k)+word(t,.72,'donadan',540,515,98,B.c)+word(t,.92,'boshlanadi',540,630,98,B.c)}
// ---- 2. bo'ron
const gr=(()=>{const r=rng(9);return[...Array(2300)].map((_,i)=>[i/1100,r()*.55,r()*110,r()*30-15,r()>.25?C.rice:'#FFE3CF'])})();
function s2(t){const u=P(t,1.95,3.95),f=.15*u+2.05*u*u;let s='';
 for(const[t0,ja,jd,jr,c]of gr){const q=t0-f;if(q<-.1||q>1.02)continue;const k=cl((q+.1)/.1),a=q*21+ja+u*2.5,d=(170+Math.pow(Math.max(q,0),1.15)*1000+jd)*(k<1&&q<0?k*k:1);
  s+=grain((540+Math.cos(a)*d).toFixed(1),(960+Math.sin(a)*d).toFixed(1),((1+Math.max(q,0)*2.7)*(q<0?Math.max(k,.3):1)).toFixed(2),(a*57.3+90+jr).toFixed(0),c)}
 const w=1+.05*Math.sin(t*38)*u;
 return bg(B.k)+circ(540,960,620,'#2A1A0E')+s+circ(540,960,150*w,B.o)+circ(540,960,L(20,128,u)*w,B.c)}
// ---- roll qismlari
const ZP=document.createElementNS('http://www.w3.org/2000/svg','path');ZP.setAttribute('d',z0());const ZL=ZP.getTotalLength();
function z0(){return sauce().match(/d="([^"]+)"/)[1]}
const noriS=noriTube(),riceS=riceDisc(),capS=cap(),zz=z0();
const sauceP=p=>{if(p<=0)return'';const dr=[[-106,20,72],[-34,40,104],[40,42,84],[110,24,62]].map(([x,a,b],i)=>{const q=oC(P(p,.2+i*.2,.55+i*.2));return q>0?`<path d="M${x} ${a}V${L(a,b,q)}" stroke="${B.sauce}" stroke-width="23"/>`:''}).join('');
 return`<g fill="none" stroke-linecap="round" stroke-linejoin="round"><path d="${zz}" stroke="${B.sauce}" stroke-width="25" stroke-dasharray="${ZL*p} 9999"/>${dr}<path d="${zz}" stroke="${B.sauce2}" stroke-width="5" transform="translate(-5 -3)" stroke-dasharray="70 46" opacity="${P(p,.9,1.2)}"/></g>`};
const ses=(()=>{const r=rng(3);return[...Array(30)].map(()=>{const a=r()*6.283,d=Math.sqrt(r());return[Math.cos(a)*d*96,-88+Math.sin(a)*d*40,r()*180,r()]})})();
const sesP=(t,t0)=>ses.map(([x,y,a,d])=>{const p=P(t,t0+d*.45,t0+d*.45+.32);return p<=0?'':grain(x,L(y-620,y,p*p)-(p>=1?18*Math.sin(Math.PI*P(t,t0+d*.45+.32,t0+d*.45+.5)):0),.62,a+(1-p)*300,'#FFF0CC')}).join('');
const full=noriS&&(()=>`<g transform="translate(0 80)">${noriS}</g><g transform="translate(0 40)">${riceS}</g>${capS}${sauceP(1.2)}${sesP(99,0)}`)();
const lab=(t,t0,t1,s,y,l,c=B.k)=>{const p=oC(P(t,t0,t0+.3))*(1-P(t,t1,t1+.15));if(p<=0)return'';return`<path d="M${l?60:1020} ${y+22}H${l?L(60,275,p):L(1020,805,p)}" stroke="${c}" stroke-width="5"/><g opacity="${p}">${`<text x="${l?60:1020}" y="${y+L(24,0,p)}" font-size="46" fill="${c}" text-anchor="${l?'start':'end'}">${s}</text>`}</g>`};
// ---- 3-4. yig'ish va sous
function s34(t){const jn=iC(P(t,5.95,6.2)),hit=t>6.2?Math.exp(-7*(t-6.2))*Math.cos(24*(t-6.2)):0;
 const zm=io(P(t,6.3,6.85)),S=L(1.25,1.9,zm),Y=L(930,900,zm);
 const drop=(t0,y)=>{const p=P(t,t0,t0+.34);if(p<=0)return null;const e=t>t0+.34?Math.exp(-9*(t-t0-.34))*Math.sin(26*(t-t0-.34)):0;return{y:L(-500,y,p*p)+e*0,q:1-.13*e}};
 const fl=(i)=>Math.sin(t*3.2+i)*9*(1-jn);
 const n=drop(4.05,1290),r=drop(4.5,930),c=drop(4.95,650);let s='';
 const wipe=P(t,6.25,6.7);const fx=(0);
 s+=bg(B.c);if(wipe>0)s+=circ(540,1000,1300*oC(wipe),B.o)+circ(540,1000,480*back(P(t,6.4,6.95)),B.o2);
 const sh=n?P(t,4.2,4.39):0;s+=`<ellipse cx="540" cy="${L(1660,Y+330*S,Math.max(jn,wipe))}" rx="${(L(300,235*S,zm))*sh}" ry="${L(62,60*S,zm)*sh}" fill="#140C06" opacity=".16"/>`;
 const put=(o,ye,off,art,i)=>{if(!o)return'';const y=L(o.y+(i?fl(i):0),Y+off*S,Math.max(jn,0));const q=o.q*(1-.1*hit);return g(540,y+(i?0:(1-q)*250*S),S*(2-q),S*q,art)};
 s+=put(n,0,80,noriS,0)+put(r,0,40,riceS,1)+(c?(()=>{const y=L(c.y+fl(2),Y,jn),q=c.q*(1-.16*hit);return g(540,y+(1-q)*70*S,S*(2-q),S*q,capS)})():'');
 // sous
 const p=P(t,6.95,7.95);if(t>6.75){const e=ZP.getPointAtLength(ZL*io(p)*.4+ZL*p*.6),pp=(io(p)*.4+p*.6),x=540+e.x*S,ye=Y+e.y*S;
  s+=g(540,Y,S,S,sauceP(pp+(t>7.95?P(t,7.95,8.25)*.4:0)));
  const h0=P(t,6.75,6.95),tail=iC(P(t,7.95,8.2)),top=L(-60,ye,tail),bot=L(-60,ye,h0*h0);if(tail<1){const tx=540+(x-540)*.35;s+=`<path d="M${L(tx-20,x-8,tail)} ${top}L${L(tx+20,x+8,tail)} ${top}Q${x+14} ${(top+bot)/2} ${x+17} ${bot}Q${x} ${bot+18} ${x-17} ${bot}Q${x-14} ${(top+bot)/2} ${L(tx-20,x-8,tail)} ${top}Z" fill="${B.sauce}"/>`}}
 if(t>8.05)s+=g(540,Y,S,S,sesP(t,8.05));
 s+=lab(t,4.35,5.85,'Nori',1290,true)+lab(t,4.8,5.85,'Guruch',930,false)+lab(t,5.25,5.85,'Krem',640,true)+lab(t,7.1,8.85,'Sous',470,true)+lab(t,8.2,8.85,'Kunjut',470,false);
 return s}
// ---- 5. haqiqiy rasm (roll ustiga aniq tushadi)
const PX=425,PY=1567-480,Z=5.2;
function render(t){let a='',c='';const zv=t>=8.95&&t<11.6;
 if(t<1.95)a=s1(t);else if(t<4.05){a=s2(t)}else if(t<9.15)a=s34(t);else if(t<13.2)a=bg(B.o);
 if(t>=1.95&&t<2.3){/* qora doira ochiladi */const r=1500*oC(P(t,1.95,2.3));a=s1(1.949)+`<clipPath id="k"><circle cx="540" cy="1400" r="${r}"/></clipPath><g clip-path="url(#k)">${s2(t)}</g>`}
 if(t>=3.8&&t<4.05)a+=circ(540,960,1200*iC(P(t,3.8,4.05)),B.c);
 zal.style.display=zv?'':'none';
 if(zv){const u=io(P(t,9.2,10.0)),s=L(Z,1,u)*(1+.05*P(t,9.95,11.6)),q=(L(Z,1,u)-1)/(Z-1),cx=L(425,540,q),cy=L(1567,1010,q);
  zal.style.transform=`translate(${cx-PX*s}px,${cy-PY*s}px) scale(${s})`;const r=1300*oC(P(t,8.95,9.2));
  // doira niqob rasm koordinatasida
  zal.style.clipPath=t<9.2?`circle(${r/s}px at ${(540-(cx-PX*s))/s}px ${(1010-(cy-PY*s))/s}px)`:'none';
  if(t<9.2)c+=`<circle cx="540" cy="1010" r="${r}" fill="none" stroke="${B.c}" stroke-width="${40*(1-P(t,8.95,9.2))}"/>`;
  c+=`<g transform="translate(${-1100*oE(P(t,11.1,11.6))} 0)">${t>9.7?`<rect width="1080" height="${480*oC(P(t,9.6,9.95))}" fill="${B.o}"/>`:''}`+word(t,9.85,'Bu endi',540,245,120,B.k)+word(t,10.1,'rasm emas',540,380,120,B.c)+'</g>'}
 // ---- 6. uch rasm
 const on=t>=11.1&&t<13.4;bk.style.display=t>=11.6&&on?'':'none';
 [0,1,2].forEach(i=>{const e=document.getElementById('s'+i),p=oE(P(t,11.1+i*.16,11.6+i*.16));e.style.display=on&&p>0?'':'none';if(!on)return;e.style.transform=`translateX(${(i%2?-1:1)*1100*(1-p)}px)`;e.firstChild.style.transform=`translateX(${(i%2?1:-1)*L(-14,14,P(t,11.1,13.4))}px) scale(${L(1.13,1.05,P(t,11.1,13.4))})`;
  const q=P(t,11.5+i*.18,11.85+i*.18);if(q>0){const s=['Rollar','Ramen','Setlar'][i],w=[398,350,398][i],y=[480,1124,1500][i];c+=g(50+w/2,y+56,back(q),back(q),`<rect x="${-w/2}" y="-56" width="${w}" height="112" rx="56" fill="${B.o}"/>`+text(s,0,21,58,B.k))}});
 // ---- 7. yakun
 if(t>=13.05){const r=1200*oC(P(t,13.05,13.4));c+=circ(540,960,r,B.o);
  if(t>13.15){c+=circ(540,470,330*back(P(t,13.2,13.65)),B.o2);const p=P(t,13.3,13.62),e=t>13.62?Math.exp(-7*(t-13.62))*Math.sin(24*(t-13.62)):0,q=1-.16*e+(t>14.3?.018*Math.sin((t-14.3)*4.2)*P(t,14.3,14.8):0);
   if(p>0)c+=`<ellipse cx="560" cy="780" rx="${268*p}" ry="${62*p}" fill="#140C06" opacity=".2"/>`+g(540,L(-500,410,p*p)+(1-q)*370,1.12*(2-q),1.12*q,full);
   const lp=P(t,13.7,14.15);if(lp>0)c+=`<clipPath id="lg"><rect x="0" y="880" width="1080" height="${340}"/></clipPath><g clip-path="url(#lg)">${logo(540,1060+L(330,0,oE(lp)),.4)}</g>`;
   [['Ish vaqti','09:00 – 00:00',50],['Buyurtma','91 149 90 70',50],['Manzil','Qo‘qon, Charxiy 5',44]].forEach(([l,v,z],i)=>{const p=oC(P(t,14.05+i*.14,14.45+i*.14)),y=1385+i*108;if(p<=0)return;c+=`<g opacity="${p}" transform="translate(0 ${L(40,0,p)})"><text x="110" y="${y}" font-size="36" fill="${B.k}">${l}</text><text x="950" y="${y+4}" font-size="${z}" fill="${B.k}" text-anchor="end">${v}</text></g><path d="M110 ${y+42}H${L(110,950,p)}" stroke="${B.k}" stroke-width="4"/>`})}}
 A.innerHTML=a;TOP.innerHTML=c}
window.render=render;
