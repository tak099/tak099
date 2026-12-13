const ST={};LINES.forEach(l=>ST[l.id]=l.s);
const LN=id=>LINES.find(l=>l.id===id);
/* ---------- talking robot ---------- */
const NAVY='#0a2540';
const eyes=(ex,lx,ly,bl,t)=>{let o='';
 for(const s of [-1,1]){const cx=s*40+lx,cy=-14+ly;
  if(ex==='happy'||ex==='calm')o+=`<path d="M${cx-18} ${cy+8} Q${cx} ${cy-16} ${cx+18} ${cy+8}" stroke="#8FD3FF" stroke-width="9" fill="none" stroke-linecap="round"/>`;
  else if(ex==='star'){const r=22+3*Math.sin(t*6);o+=g(cx,cy,r/30,`<path d="M0 -30 L8 -9 L30 -9 L12 5 L19 27 L0 14 L-19 27 L-12 5 L-30 -9 L-8 -9Z" fill="#FFC53D"/>`,1,t*40%360*0)}
  else if(ex==='heart'){const r=1+0.12*Math.sin(t*9);o+=g(cx,cy,r,`<path d="M0 16 C-30 -6 -22 -30 0 -14 C22 -30 30 -6 0 16Z" fill="#FF5C8A"/>`)}
  else if(ex==='oops')o+=s<0?`<path d="M${cx-14} ${cy-12} L${cx+14} ${cy+12} M${cx+14} ${cy-12} L${cx-14} ${cy+12}" stroke="#8FD3FF" stroke-width="8" stroke-linecap="round"/>`:`<rect x="${cx-13}" y="${cy-20}" width="26" height="40" rx="13" fill="#8FD3FF"/>`;
  else if(ex==='wink'&&s>0)o+=`<path d="M${cx-18} ${cy} H${cx+18}" stroke="#8FD3FF" stroke-width="9" stroke-linecap="round"/>`;
  else{const h=Math.max(4,40*(1-bl));o+=`<rect x="${cx-14}" y="${cy-h/2}" width="28" height="${h}" rx="${Math.min(14,h/2)}" fill="#8FD3FF"/>`;if(h>16)o+=`<circle cx="${cx+5}" cy="${cy-8}" r="5" fill="#ffffff" opacity=".9"/>`}
 }
 if(ex==='curious')o+=`<path d="M22 -52 L58 -44" stroke="#8FD3FF" stroke-width="7" stroke-linecap="round"/>`;
 if(ex==='oops')o+=`<path d="M78 -70 q8 14 0 22 q-8 -8 0 -22Z" fill="#8FD3FF" opacity=".8"/>`;
 return o};
function robot(t){
 const f=Math.min(MOUTH.length-1,Math.round(t*30)),m=MOUTH[f]||0;
 const cur=LINES.filter(l=>t>=l.s-0.05).pop()||LINES[0];
 const ai=LINES.find(l=>l.who==='ai'&&t>=l.s&&t<=l.e+0.32);
 const ex=t<LN('react').s?'listen':(ai?ai.expr:cur.expr);
 const tb=t%3.4;const bl=(ex==='listen'||ex==='dream'||ex==='curious'||ex==='wink'&&false)||true?(tb<0.14?Math.sin(tb/0.14*Math.PI):0):0;
 const listen=ex==='listen';const lx=listen?6:Math.sin(t*0.7)*5,ly=listen?-10:(ex==='dream'||ex==='star'?-8:0);
 const eyeEx=(ex==='listen'||ex==='dream'||ex==='curious')?'open':ex;
 const tilt=listen?-6:ex==='curious'?7:Math.sin(t*1.6)*2.5+m*3*Math.sin(t*9);
 const bob=Math.sin(t*2.2)*6-m*8;
 // mouth
 let mouth;
 if(m>0.06)mouth=`<rect x="${-26+8*m}" y="${30-4-22*m}" width="${52-16*m}" height="${8+44*m}" rx="${4+18*m}" fill="#FF5C8A"/>`;
 else if(ex==='oops')mouth=`<path d="M-22 34 q11 -10 22 0 q11 10 22 0" stroke="#FF5C8A" stroke-width="7" fill="none" stroke-linecap="round"/>`;
 else if(listen)mouth=`<ellipse cx="0" cy="34" rx="12" ry="9" fill="#FF5C8A"/>`;
 else mouth=`<path d="M-24 28 Q0 48 24 28" stroke="#FF5C8A" stroke-width="8" fill="none" stroke-linecap="round"/>`;
 const cheeks=(ex==='happy'||ex==='heart'||ex==='calm')?`<circle cx="-70" cy="24" r="12" fill="#FF5C8A" opacity=".45"/><circle cx="70" cy="24" r="12" fill="#FF5C8A" opacity=".45"/>`:'';
 const glow=0.35+0.65*m;
 // arms
 const fl=LN('sF'),hug=t>=fl.s&&t<fl.e+0.3?eo(P(t,fl.s+0.2,0.6))*(1-P(t,fl.e,0.3)):0;
 const jl=LN('sJ'),wave=t>=jl.s?Math.sin((t-jl.s)*10)*25:0;
 const hi=t<LN('sB').s&&t>=LN('react').s?Math.sin((t-LN('react').s)*9)*20*(1-P(t,LN('react').e-0.2,0.3)):0;
 const arm=(s,lift,sw)=>{const sx=s*96,sy=150;const a=(s*(-20-lift*110)+(s>0?sw:0))*Math.PI/180;const ex2=sx+Math.sin(a)*s*0+s*Math.cos(Math.PI/2+a*s)*-0+0;const hx=sx+s*Math.sin(Math.abs(lift)*1.9+0.35)*110,hy=sy+Math.cos(Math.abs(lift)*1.9+0.35)*110;return `<path d="M${sx} ${sy} L${hx} ${hy}" stroke="${INK}" stroke-width="22" stroke-linecap="round"/><circle cx="${hx}" cy="${hy}" r="20" fill="#8FD3FF" stroke="${INK}" stroke-width="6"/>`};
 const rl=Math.max(hug,(wave||hi)?0.85+((wave||hi)/100):0),ll=hug;
 const body=`<rect x="-92" y="112" width="184" height="170" rx="56" fill="${SOFT}" stroke="${INK}" stroke-width="8"/>${g(0,196,0.42,steps(1))}`;
 const head=`<g transform="rotate(${tilt})"><line x1="0" y1="-104" x2="0" y2="-150" stroke="${INK}" stroke-width="8"/><circle cy="-160" r="${16+6*m}" fill="#FF5C8A" opacity="${0.6+0.4*glow}"/><circle cy="-160" r="${30+14*m}" fill="#FF5C8A" opacity="${0.15*glow}"/><rect x="-128" y="-34" width="22" height="64" rx="10" fill="${INK}"/><rect x="106" y="-34" width="22" height="64" rx="10" fill="${INK}"/><rect x="-112" y="-104" width="224" height="200" rx="58" fill="#8FD3FF" stroke="${INK}" stroke-width="8"/><rect x="-88" y="-78" width="176" height="146" rx="40" fill="${NAVY}"/>${eyes(eyeEx,lx,ly,bl,t)}${mouth}${cheeks}</g>`;
 return g(540,1290+bob,2.05,`<ellipse cx="0" cy="300" rx="150" ry="16" fill="#000" opacity=".25"/><rect x="-26" y="92" width="52" height="30" fill="${INK}"/>${arm(-1,ll,0)}${arm(1,rl,wave||hi)}${body}${head}`);
}
/* ---------- speech bubble ---------- */
const ART={sB:[1090,.8],sC:[1040,.7],sD:[990,.5],sE:[1000,.58],sF:[990,.78],sG:[1020,.65],sH:[1010,.56],sI:[1000,.64],sJ:[980,.85]};
function bubble(t){
 const r=LN('react');if(t<r.s-0.25)return'';
 const k=eb(P(t,r.s-0.25,0.4));
 const cur=LINES.filter(l=>l.who==='ai'&&t>=l.s-0.2).pop()||r;
 let inner='';
 if(cur.id==='react'){const u=t-r.s;inner=[0,1,2].map(i=>`<circle cx="${440+i*100}" cy="${700-Math.max(0,Math.sin(u*7-i*0.9))*30}" r="26" fill="${INK}" opacity=".85"/>`).join('')+`<text x="540" y="580" text-anchor="middle" font-size="60" font-weight="900" fill="${PINK}" opacity="${P(u,0.1,0.3)}">Ooh.</text>`;}
 else{const [cy,s]=ART[cur.id];const fn={sB,sC,sD,sE,sF,sG,sH,sI,sJ}[cur.id];const ik=eb(P(t,cur.s-0.2,0.35));
  inner=`<g transform="translate(540 665) scale(${s*(0.85+0.15*ik)}) translate(-540 ${-cy})" opacity="${C(ik*1.6)}">${fn(t)}</g>`;}
 return g(540,665,k,`<g transform="translate(-540 -665)"><path d="M610 880 L700 950 L690 880Z" fill="${SOFT}" stroke="${INK}" stroke-width="7" stroke-linejoin="round"/><rect x="100" y="440" width="880" height="450" rx="48" fill="${SOFT}" stroke="${INK}" stroke-width="7"/><rect x="616" y="876" width="80" height="12" fill="${SOFT}"/><clipPath id="bc"><rect x="106" y="446" width="868" height="438" rx="44"/></clipPath><g clip-path="url(#bc)">${inner}</g></g>`);
}
/* ---------- the question (frame 0 full) ---------- */
function question(t){const r=LN('react');const out=P(t,r.s-0.35,0.3);if(out>=1)return'';
 return `<g opacity="${1-out}" transform="translate(0 ${-out*40})">${g(540,500,1,`<rect x="-150" y="-34" width="300" height="68" rx="34" fill="${PINK}"/><text y="12" text-anchor="middle" font-size="32" font-weight="900" fill="#ffffff" letter-spacing="3">MY QUESTION</text>`)}${g(540,700,1,`<rect x="-440" y="-140" width="880" height="280" rx="44" fill="#ffffff"/><path d="M300 130 L330 200 L360 130Z" fill="#ffffff"/><text y="-30" text-anchor="middle" font-size="58" font-weight="800" fill="${NAVY}">"If you became <tspan fill="#ff3d7f">human</tspan></text><text y="50" text-anchor="middle" font-size="58" font-weight="800" fill="${NAVY}">for one day, what would</text><text y="120" text-anchor="middle" font-size="58" font-weight="800" fill="${NAVY}" dx="0">you do?"</text>`)}</g>`;}
/* ---------- render ---------- */
const S=document.getElementById('s'),CAP=document.getElementById('cap'),PL=document.getElementById('pills');
const fmtWord=w=>w[0]==='*'?`<b>${w.slice(1)}</b>`:w[0]==='^'?`<i>${w.slice(1)}</i>`:w;
window.render=t=>{
 const f=Math.min(MOUTH.length-1,Math.round(t*30)),m=MOUTH[f]||0;
 let body=`<defs><radialGradient id="gl"><stop offset="0" stop-color="#8FD3FF" stop-opacity=".22"/><stop offset="1" stop-color="#8FD3FF" stop-opacity="0"/></radialGradient></defs><circle cx="540" cy="1290" r="${470+60*m}" fill="url(#gl)"/>`;
 for(let i=0;i<14;i++){const y=1900-((t*(20+rnd(i)*30)+rnd(i+3)*1900)%1900);body+=`<circle cx="${60+rnd(i+7)*960}" cy="${y}" r="${3+rnd(i+11)*4}" fill="#8FD3FF" opacity="${0.12+0.15*rnd(i+5)}"/>`}
 body+=question(t)+bubble(t)+robot(t);
 body+=`<g opacity=".55">${g(452,148,0.18,steps(1))}<text x="482" y="158" font-size="26" font-weight="700" fill="${INK}">@TheFreeAIDesk</text></g>`;
 S.innerHTML=body;
 const ph=CAPS.find(p=>t>=p[0]&&t<p[1])||CAPS[CAPS.length-1];
 const ws=ph[2].split(' '),dur=(ph[1]-ph[0])*0.6;
 CAP.innerHTML=ws.map((w,i)=>{const k=ph===CAPS[0]?1:P(t,ph[0]+i*dur/ws.length,0.16);return `<span style="opacity:${k};transform:translateY(${(1-eo(k))*18}px)">${fmtWord(w)}</span>`}).join('');
 PL.style.opacity=0;
};
window.DURATION=TOTAL;
window.render(0);
}
