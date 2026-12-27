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
