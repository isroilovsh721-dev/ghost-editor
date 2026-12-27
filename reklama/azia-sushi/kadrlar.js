const F=[];
F.push(()=>`<rect width="1080" height="1920" fill="${C.nori}"/><path d="M540 0L150 1920H930Z" fill="#fff" opacity=".045"/><ellipse cx="540" cy="1440" rx="260" ry="46" fill="#000" opacity=".35"/>
${grain(540,1120,13,-38)}${text('Hammasi bitta',540,400,98,C.rice)}${text('donadan',540,515,98,C.salmon)}${text('boshlanadi',540,630,98,C.salmon)}`);
F.push(()=>{const r=rng(9);let g='';for(let i=0;i<1100;i++){const t=i/1100,a=t*21+r()*.55,d=170+Math.pow(t,1.15)*1000+r()*110;g+=grain(540+Math.cos(a)*d,960+Math.sin(a)*d,1+t*2.7,a*57.3+90+r()*30-15,r()>.25?C.rice:'#FFE3CF')}
return `<rect width="1080" height="1920" fill="${C.red}"/><circle cx="540" cy="960" r="640" fill="${C.salmon}" opacity=".45"/>${g}<circle cx="540" cy="960" r="150" fill="${C.nori}"/>`});
F.push(()=>{const r=rng(4);let rice='';for(let i=0;i<420;i++)rice+=grain(-262+r()*524,-262+r()*524,1.05,r()*180,r()>.3?C.rice:'#fff');
const slab=(w,h,top,side,side2,t,dx=0,dy=0,extra='')=>{let k=t*.7071*2;return `<g transform="translate(${dx} ${dy})"><path d="M${-w} ${h}L${w} ${h}L${w} ${-h}L${w+k} ${-h+k}L${w+k} ${h+k}L${-w+k} ${h+k}Z" fill="${side}"/><path d="M${w} ${h}L${w} ${-h}L${w+k} ${-h+k}L${w+k} ${h+k}Z" fill="${side2}"/><rect x="${-w}" y="${-h}" width="${2*w}" height="${2*h}" fill="${top}"/>${extra}</g>`};
let str='';for(let i=-250;i<260;i+=62)str+=`<path d="M${i} -70Q${i+44} 0 ${i} 70" stroke="${C.salmon2}" stroke-width="13" fill="none"/>`;
const lab=(t,y,left)=>`<g><path d="M${left?70:1010} ${y+22}H${left?330:750}" stroke="${C.nori}" stroke-width="5"/><text x="${left?70:1010}" y="${y}" font-size="50" fill="${C.nori}" text-anchor="${left?'start':'end'}">${t}</text></g>`;
return `<rect width="1080" height="1920" fill="${C.cream}"/><ellipse cx="540" cy="1650" rx="430" ry="110" fill="${C.nori}" opacity=".12"/>
${iso(1420,slab(290,290,C.nori2,C.nori,'#0B1511',12,0,0,`<path d="M-290-150H290M-290 0H290M-290 150H290" stroke="${C.nori}" stroke-width="8"/>`))}
${iso(1110,slab(275,275,C.rice2,'#D9C6A5','#C9B48F',34,0,0,rice))}
${iso(790,slab(275,72,C.salmon,'#D94F26','#C24420',54,0,0,str))}
${iso(520,slab(275,34,C.cuc,C.cuc2,'#2E6230',46,0,-62)+slab(275,34,C.avo,C.avo2,'#66852B',46,0,62))}
${lab('Bodring',400,false)}${lab('Avokado',390,true)}${lab('Losos',690,true)}${lab('Guruch',1025,false)}${lab('Nori',1290,true)}`});
F.push(()=>`<rect width="1080" height="1920" fill="${C.avo}"/><path d="M0 1130H1080V1920H0Z" fill="${C.avo2}"/>
${piece(250,790,.92,3)}${piece(560,1040,1.06,5)}${piece(905,1370,1.2,8)}
<g transform="translate(400 900) rotate(39)"><path d="M-760-230H330C400-230 440-190 452-128L-760-20Z" fill="${C.steel}"/><path d="M-760-62L452-140L452-128L-760-20Z" fill="${C.steel2}"/></g>
<g stroke="${C.rice}" stroke-width="14" stroke-linecap="round"><path d="M890 860L960 770M960 930L1040 880M800 820L830 720"/></g>
${text('Chiq!',335,1690,170,C.rice,'transform="rotate(-6 335 1690)"')}`);
F.push(()=>`<rect width="1080" height="1920" fill="${C.red}"/><circle cx="540" cy="760" r="450" fill="${C.salmon}"/><ellipse cx="560" cy="800" rx="336" ry="336" fill="#000" opacity=".16"/>
<g transform="translate(540 760) scale(1.62)">${face(12)}</g>${stick(812,600,1230,150)}${stick(858,712,1290,330)}
${text('AZIA',540,1405,190,C.rice)}${text('SUSHI',540,1580,190,C.rice)}${text('Bitta donadan katta ta’mgacha',540,1680,46,C.rice)}`);
