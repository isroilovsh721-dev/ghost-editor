// Azia Sushi: umumiy chizma qismlari (SVG satr qaytaradi)
const C={nori:'#13231D',nori2:'#1F3A30',rice:'#FFF6E6',rice2:'#EBDCC2',salmon:'#FF7043',salmon2:'#FFB59A',red:'#E5391F',cream:'#FBE9CF',avo:'#B9CF57',avo2:'#7FA23A',cuc:'#DDEBA8',cuc2:'#3F7D3A',steel:'#E9EEF0',steel2:'#B8C4C8',wood:'#C98A4B',wood2:'#8F5A2A'};
function rng(s){return()=>{s=(s*1664525+1013904223)>>>0;return s/4294967296}}
const grain=(x,y,s,a,f=C.rice)=>`<g transform="translate(${x} ${y}) rotate(${a}) scale(${s})"><path d="M-20 1C-20-8-9-11 2-10C14-9 21-5 20 2C19 9 8 11-3 10C-13 10-20 8-20 1Z" fill="${f}"/><path d="M-12 5C-4 8 7 7 14 3" stroke="${C.rice2}" stroke-width="2.4" fill="none" stroke-linecap="round"/></g>`;
// roll kesimi, radius 200
function face(seed=1){const r=rng(seed);let g='';
 for(let i=0;i<190;i++){const a=r()*6.283,d=92+r()*82;g+=grain(Math.cos(a)*d,Math.sin(a)*d,.72,r()*180,r()>.3?C.rice:'#FFFDF7')}
 return `<circle r="200" fill="${C.nori}"/><circle r="188" fill="${C.nori2}"/><circle r="182" fill="${C.rice2}"/>${g}
 <circle r="98" fill="${C.rice2}"/>
 <path d="M-86-12C-84-62-34-92 20-84C62-78 86-46 84-8L-10 6Z" fill="${C.salmon}"/>
 <path d="M-62-22C-48-56-16-70 18-66M-34-14C-22-38 0-50 32-46M0-8C10-22 28-30 58-24" stroke="${C.salmon2}" stroke-width="9" fill="none" stroke-linecap="round"/>
 <path d="M-88 0L-8 12L-14 86C-56 82-86 50-88 0Z" fill="${C.avo}"/><path d="M-88 0C-86 50-56 82-14 86" stroke="${C.avo2}" stroke-width="10" fill="none"/>
 <path d="M4 12L86 2C86 48 52 84 0 88Z" fill="${C.cuc}"/><path d="M86 2C86 48 52 84 0 88" stroke="${C.cuc2}" stroke-width="12" fill="none"/>
 <ellipse cx="30" cy="38" rx="4" ry="9" transform="rotate(-40 30 38)" fill="#fff"/><ellipse cx="48" cy="28" rx="4" ry="9" transform="rotate(-60 48 28)" fill="#fff"/><ellipse cx="22" cy="58" rx="4" ry="9" transform="rotate(-15 22 58)" fill="#fff"/>`}
// tik turgan bo'lak (3/4 ko'rinish)
const piece=(x,y,s,seed,h=190)=>`<g transform="translate(${x} ${y}) scale(${s})"><ellipse cx="26" cy="${h+18}" rx="214" ry="118" fill="#000" opacity=".16"/><path d="M-200 0V${h}A200 112 0 0 0 200 ${h}V0Z" fill="${C.nori}"/><path d="M-160 78V${h+48}M-120 96V${h+72}" stroke="${C.nori2}" stroke-width="14" stroke-linecap="round"/><g transform="scale(1 .56)">${face(seed)}</g></g>`;
const stick=(x1,y1,x2,y2,w1=17,w2=34)=>{const a=Math.atan2(y2-y1,x2-x1),nx=-Math.sin(a),ny=Math.cos(a);const p=(x,y,w)=>`${x+nx*w} ${y+ny*w}`;
 return `<path d="M${p(x1,y1,w1)}L${p(x2,y2,w2)}L${p(x2,y2,-w2)}L${p(x1,y1,-w1)}Z" fill="${C.wood}" stroke="${C.wood}" stroke-width="10" stroke-linejoin="round"/><path d="M${p(x1,y1,w1)}L${p(x2,y2,w2)}L${p(x2,y2,w2*.3)}L${p(x1,y1,w1*.3)}Z" fill="${C.wood2}"/>`};
const text=(t,x,y,s,f,o='')=>`<text x="${x}" y="${y}" font-size="${s}" fill="${f}" text-anchor="middle" ${o}>${t}</text>`;
// izometrik qatlam
const iso=(y,inner)=>`<g transform="translate(540 ${y}) scale(1 .5) rotate(45)">${inner}</g>`;
// ---- AZIA brendi ----
const B={o:'#FF6200',o2:'#FF8A2B',o3:'#D94A00',k:'#140C06',c:'#FFF3DF',cap:'#FFA23A',cap2:'#F27A1A',cap3:'#FFC673',sauce:'#5A1408',sauce2:'#A33A1C',nori:'#1C1712',nori2:'#352C22'};
// Logo: asl rasmdan vektorga ko'chirilgan, 2086x754
const logo=(x,y,s,f=B.k)=>{const A='M0 531L270 0H332L602 531H520L449 394H153L84 531ZM299 108L190 320H410Z';const X=[207,399,580,757,933,1124,1312,1502,1698,1891];
 return `<g transform="translate(${x} ${y}) scale(${s}) translate(-1043 -377)" fill="${f}" fill-rule="evenodd"><path d="${A}"/><path d="M689 0H1162V60L792 456H1175V531H681V467L1050 71H689Z"/><path d="M1309 0H1393V531H1309Z"/><path d="${A}" transform="translate(1484 0)"/>${[...'RESTAURANT'].map((c,i)=>`<text x="${X[i]}" y="749" font-size="162" text-anchor="middle" style="font-family:M;font-weight:600">${c}</text>`).join('')}</g>`};
const noriTube=(h=250)=>`<path d="M-200 0V${h}A200 66 0 0 0 200 ${h}V0Z" fill="${B.nori}"/><path d="M-165 60V${h+20}M-128 70V${h-40}M150 70V${h+10}" stroke="${B.nori2}" stroke-width="13" stroke-linecap="round"/><ellipse rx="200" ry="66" fill="${B.nori2}"/><ellipse rx="186" ry="57" fill="${B.nori}"/>`;
function riceDisc(seed=2,h=70){const r=rng(seed);let g='';for(let i=0;i<150;i++){const a=r()*6.283,d=Math.sqrt(r());g+=grain(Math.cos(a)*d*178,Math.sin(a)*d*52+(Math.sin(a)>0?r()*h:0),.95,r()*180,r()>.3?C.rice:'#fff')}
 return `<path d="M-186 0V${h}A186 58 0 0 0 186 ${h}V0A186 58 0 0 0-186 0Z" fill="${C.rice2}"/>${g}`}
const cap=()=>`<path d="M-202 30C-214-60-140-150 0-152C140-150 214-60 202 30C196 62 168 56 150 74C128 96 100 74 74 92C44 112 14 84-14 98C-46 112-70 82-98 86C-128 90-140 62-166 62C-186 60-198 50-202 30Z" fill="${B.cap}"/><path d="M-202 30C-198 50-186 60-166 62C-140 62-128 90-98 86C-70 82-46 112-14 98C14 84 44 112 74 92C100 74 128 96 150 74C168 56 196 62 202 30C160 50 60 62 0 60C-80 58-160 46-202 30Z" fill="${B.cap2}"/><path d="M-150-50C-120-100-70-122-20-126" stroke="${B.cap3}" stroke-width="20" fill="none" stroke-linecap="round"/><circle cx="60" cy="-60" r="15" fill="${B.cap2}" opacity=".7"/><circle cx="-60" cy="-20" r="20" fill="${B.cap2}" opacity=".55"/><circle cx="120" cy="0" r="17" fill="${B.cap2}" opacity=".7"/>`;
function sesame(n=30,seed=3,f='#FFF0CC'){const r=rng(seed);let g='';for(let i=0;i<n;i++){const a=r()*6.283,d=Math.sqrt(r());g+=grain(Math.cos(a)*d*96,-88+Math.sin(a)*d*40,.62,r()*180,f)}return g}
const roll=(x,y,s)=>`<g transform="translate(${x} ${y}) scale(${s})"><ellipse cx="20" cy="330" rx="240" ry="62" fill="#000" opacity=".22"/><g transform="translate(0 80)">${noriTube()}</g><g transform="translate(0 40)">${riceDisc()}</g>${cap()}${sauce()}${sesame()}</g>`;
// Sous: bitta uzluksiz zigzag + tomchilar
{const z='M-168-6C-176-60-150-96-132-92C-108-88-128 6-106 22C-84 34-92-128-62-130C-34-130-60 28-34 42C-8 52-18-146 10-144C38-142 14 34 40 44C66 50 54-128 80-124C108-118 88 16 110 26C132 32 124-88 144-80C164-70 168-30 168 0';
var sauce=()=>`<g fill="none" stroke-linecap="round" stroke-linejoin="round"><path d="${z}" stroke="${B.sauce}" stroke-width="25"/><path d="M-106 20V72M-34 40V104M40 42V84M110 24V62" stroke="${B.sauce}" stroke-width="23"/><path d="${z}" stroke="${B.sauce2}" stroke-width="5" transform="translate(-5 -3)" stroke-dasharray="70 46"/></g>`}
