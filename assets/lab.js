
(()=>{
const FORCE=/[?&]force/.test(location.search);let LANG=(function(){try{return localStorage.getItem('zt-lang')==='ar'?'ar':'en'}catch(e){return 'en'}})();const RM=matchMedia('(prefers-reduced-motion:reduce)').matches;
const SMALL=matchMedia('(max-width:820px)').matches||matchMedia('(pointer:coarse)').matches;
if(RM)document.documentElement.classList.add('rm');
const $=s=>document.querySelector(s);
/* ===== HERO SHADER ===== */
(function(){
const c=$('#gl'),hero=$('#hero');if(!c||!hero)return;
let gl=null;
if(!SMALL&&!RM){try{gl=c.getContext('webgl',{antialias:false,alpha:false,powerPreference:'low-power'})}catch(e){}}
if(!gl){hero.classList.add('nogl');{const h=$('#hint');if(h)h.textContent=SMALL?'SCROLL':''}return}
const vs='attribute vec2 p;void main(){gl_Position=vec4(p,0.,1.);}';
const fs=`precision mediump float;uniform vec2 R;uniform vec2 M;uniform float T;uniform float K;uniform float I;
float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
void main(){
 vec2 uv=gl_FragCoord.xy/R;float asp=R.x/R.y;
 float seam=.74;
 vec2 q=vec2(uv.x*asp,uv.y);vec2 mq=vec2(M.x*asp,M.y);
 float d=distance(q,mq);
 float mask=exp(-d*d*26.)*K;
 float side=step(seam,uv.x);
 float near=exp(-pow((uv.x-seam)*asp/.12,2.));
 float off=.5*side*(1.-mask);
 float wob=(n(vec2(uv.x*3.+T*.07,uv.y*2.))-.5)*.7*(1.-.7*mask);
 float tear=mask*near*sin(uv.y*140.+T*26.)*.22;
 float y=uv.y*R.y/14.+wob+off+tear;
 float dl=abs(fract(y)-.5);
 float line=1.-smoothstep(.03,.085,dl);
 float sd=abs(uv.x-seam);
 vec3 ember=vec3(1.,.42,.21);
 vec3 base=mix(vec3(.82,.84,.88)*.5,vec3(.62,.64,.68)*.3,side);
 vec3 col=base*line;
 col=mix(col,ember*line*1.15,clamp(mask*1.3,0.,1.));
 col+=ember*smoothstep(.0016,.0,sd)*.85;
 col+=ember*exp(-sd*sd*9000.)*.10;
 float fade=smoothstep(.12,.68,uv.x);
 col*=mix(.1,1.,fade);
 col*=1.-.5*smoothstep(.6,1.3,distance(uv,vec2(.74,.5)));
 col*=smoothstep(0.,.25,I*1.3-(1.-uv.x));
 col=max(col,vec3(.031,.035,.039));
 gl_FragColor=vec4(col,1.);}`;
function sh(t,s){const o=gl.createShader(t);gl.shaderSource(o,s);gl.compileShader(o);if(!gl.getShaderParameter(o,gl.COMPILE_STATUS))console.log('shader',gl.getShaderInfoLog(o));return o}
const pr=gl.createProgram();gl.attachShader(pr,sh(gl.VERTEX_SHADER,vs));gl.attachShader(pr,sh(gl.FRAGMENT_SHADER,fs));gl.linkProgram(pr);
if(!gl.getProgramParameter(pr,gl.LINK_STATUS)){console.log('link fail',gl.getProgramInfoLog(pr));hero.classList.add('nogl');return}
gl.useProgram(pr);const b=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW);
const loc=gl.getAttribLocation(pr,'p');gl.enableVertexAttribArray(loc);gl.vertexAttribPointer(loc,2,gl.FLOAT,false,0,0);
const uR=gl.getUniformLocation(pr,'R'),uM=gl.getUniformLocation(pr,'M'),uT=gl.getUniformLocation(pr,'T'),uK=gl.getUniformLocation(pr,'K'),uI=gl.getUniformLocation(pr,'I'),tStart=performance.now();
let scale=.75,mx=.8,my=.5,tx=.8,ty=.5,k=.55,tk=.55,vis=true,last=0,slow=0,run=true;
function size(){const w=hero.clientWidth,h=hero.clientHeight;c.width=Math.max(2,w*scale|0);c.height=Math.max(2,h*scale|0);gl.viewport(0,0,c.width,c.height)}
size();addEventListener('resize',size);
hero.addEventListener('pointermove',e=>{const r=hero.getBoundingClientRect();tx=(e.clientX-r.left)/r.width;ty=1-(e.clientY-r.top)/r.height;tk=1;{const h=$('#hint');if(h)h.style.opacity=0}});
hero.addEventListener('pointerleave',()=>{tk=.55;tx=.8;ty=.5});
new IntersectionObserver(e=>{vis=e[0].isIntersecting;if(vis&&run)requestAnimationFrame(f)}).observe(hero);
document.addEventListener('visibilitychange',()=>{if(!document.hidden&&vis&&run)requestAnimationFrame(f)});
let auto=0;
function f(t){
 if(!vis||document.hidden||!run)return;
 const dt=t-last;last=t;
 if(!FORCE&&dt>34&&dt<500){slow++;if(slow>40){if(scale>.5){scale=.5;size();slow=0}else{run=false;hero.classList.add('nogl');return}}}else if(slow>0)slow-=.5;
 mx+=(tx-mx)*.12;my+=(ty-my)*.12;k+=(tk-k)*.08;
 if(tk<1){auto=t*.0004;tx=.74+.2*Math.sin(auto*3);ty=.5+.22*Math.sin(auto*2.1+1)}   // idle: the probe drifts across the seam by itself
 gl.uniform2f(uR,c.width,c.height);gl.uniform2f(uM,mx,my);gl.uniform1f(uT,t*.001);gl.uniform1f(uK,k);{const q=Math.min(1,(t-tStart)/1700);gl.uniform1f(uI,1-Math.pow(1-q,3))}
 gl.drawArrays(gl.TRIANGLES,0,3);requestAnimationFrame(f)}
requestAnimationFrame(f);
})();
if(!$('#sc')&&!$('#pg'))return;

/* ===== ISOMETRIC SCENE ===== */
const TILES={A17:{x:2,y:1,t:'A',l:'A-17'},A18:{x:2,y:3,t:'A',l:'A-18'},B41:{x:7,y:3,t:'B',l:'B-41'},B42:{x:7,y:1,t:'B',l:'B-42'}};
const REQ={A:{x:-1.6,y:2},B:{x:10.6,y:2}};
const LANE={json:1,pdf:3};
const EM='#FF6B35',OK='#3DD68C',WN='#FFC53D',INK='#08090A';
function setup(cv){const dpr=Math.min(devicePixelRatio||1,SMALL?1.5:2);const w=cv.clientWidth,h=cv.clientHeight;if(cv.width!==w*dpr|0||cv.height!==h*dpr|0){cv.width=w*dpr|0;cv.height=h*dpr|0}const x=cv.getContext('2d');x.setTransform(cv.width/w,0,0,cv.height/h,0,0);return{x,w,h}}
function proj(w,h){
 const tall=w<h*1.25;const U=tall?(x,y)=>y*.86-x*.1:(x,y)=>x-y*.55,V=tall?(x,y,z)=>x*.5+y*.04-z*.9:(x,y,z)=>x*.16+y*.42-z*.9;
 const pts=[[-1.9,-.4,0],[10.9,-.4,0],[-1.9,4.4,0],[10.9,4.4,0],[4.5,-.4,3],[4.5,4.4,0],[-1.6,2,1.5]];
 const S1=pts.map(p=>[U(p[0],p[1]),V(p[0],p[1],p[2])]);
 const minx=Math.min(...S1.map(p=>p[0])),maxx=Math.max(...S1.map(p=>p[0])),miny=Math.min(...S1.map(p=>p[1])),maxy=Math.max(...S1.map(p=>p[1]));
 const S=Math.min((w-24)/(maxx-minx),(h-56)/(maxy-miny));
 const ox=(w-(maxx-minx)*S)/2-minx*S,oy=(h-(maxy-miny)*S)/2-miny*S+4;
 return (x,y,z)=>[U(x,y)*S+ox,V(x,y,z)*S+oy,S]}
function poly(x,P,fill,stroke,lw){x.beginPath();P.forEach((p,i)=>i?x.lineTo(p[0],p[1]):x.moveTo(p[0],p[1]));x.closePath();if(fill){x.fillStyle=fill;x.fill()}if(stroke){x.strokeStyle=stroke;x.lineWidth=lw||1;x.stroke()}}
function box(x,P,x0,y0,z0,dx,dy,dz,top,side,edge){
 const a=P(x0,y0,z0+dz),b=P(x0+dx,y0,z0+dz),c=P(x0+dx,y0+dy,z0+dz),d=P(x0,y0+dy,z0+dz),e=P(x0+dx,y0,z0),f=P(x0+dx,y0+dy,z0),g=P(x0,y0+dy,z0);
 poly(x,[g,f,c,d],side[0],edge);poly(x,[e,f,c,b],side[1],edge);poly(x,[a,b,c,d],top,edge)}
const ease=t=>t<.5?2*t*t:1-Math.pow(-2*t+2,2)/2,cl=(v,a=0,b=1)=>Math.max(a,Math.min(b,v));
function pathPts(role,tid,route){
 const r=REQ[role],t=TILES[tid],own=t.t===role;
 if(own)return{pts:[[r.x,r.y],[t.x+.7,t.y+.7]],wallAt:null};
 const wx=4.5,ly=LANE[route];
 const pre=[r.x,r.y],mid=[wx,ly],end=[t.x+.7,t.y+.7];
 return{pts:[pre,mid,end],wallAt:1}}
function plen(p){let L=0,s=[];for(let i=1;i<p.length;i++){const d=Math.hypot(p[i][0]-p[i-1][0],p[i][1]-p[i-1][1]);s.push(d);L+=d}return{L,s}}
function at(pts,u){const{L,s}=plen(pts);let d=u*L;for(let i=0;i<s.length;i++){if(d<=s[i]||i===s.length-1){const f=s[i]?d/s[i]:0;return[pts[i][0]+(pts[i+1][0]-pts[i][0])*f,pts[i][1]+(pts[i+1][1]-pts[i][1])*f]}d-=s[i]}}
function frac(pts,i){const{L,s}=plen(pts);let a=0;for(let k=0;k<i;k++)a+=s[k];return a/L}

/* label placement: keeps annotation labels from colliding with each other or
   with the canvas edges. Boxes are reset at the top of every draw(). */
function placeLabel(x,t,px,py,color,cw,ch){
  x.save();x.fillStyle=color;
  const tw=x.measureText(t).width, al=x.textAlign;
  const boxes=x.__lb||(x.__lb=[]);
  let bx = al==='center' ? px-tw/2 : al==='right' ? px-tw : px;
  let by = py-9;
  bx = Math.max(6, Math.min(bx, cw-6-tw));
  const free=(a,b)=>!boxes.some(o=>a<o.x+o.w+4 && o.x<a+tw+4 && b<o.y+o.h+4 && o.y<b+11+4);
  let n=0;
  while(!free(bx,by) && n<14){
    by += 13; n++;
    if(by+11 > ch-6){ by = py-9-13*n; }
    if(by < 4){ by = py-9+13*n; }
  }
  x.fillText(t,bx,by+9);
  boxes.push({x:bx,y:by,w:tw,h:11});
  x.restore();
}

/* model: {reveal,pkt:{role,tid,route,t,verdict:'ok'|'deny'|'leak'},fixed,hit:{tid,kind}} */
function draw(cv,m){
 const{x,w,h}=setup(cv);x.clearRect(0,0,w,h);x.__lb=[];
 const P=proj(w,h);const rv=m.reveal==null?1:m.reveal;
 const lift=k=>(1-ease(cl(rv*1.4-k)))*1.6;
 x.globalAlpha=1;x.font='11px "IBM Plex Mono",monospace';x.textAlign='center';
 // slabs
 [['A',0,4],['B',5,9]].forEach(([n,x0,x1],i)=>{
  const o=lift(i*.3);x.globalAlpha=cl(rv*1.6-i*.3);
  box(x,P,x0,-.3,-.25+o*0,x1-x0,4.6,.25,'#17191d',['#101215','#0c0d10'],'#2a2e34');
  x.strokeStyle='#ffffff10';x.lineWidth=1;for(let g=1;g<(x1-x0);g++){const a=P(x0+g,-.3,0),b=P(x0+g,4.3,0);x.beginPath();x.moveTo(a[0],a[1]);x.lineTo(b[0],b[1]);x.stroke()}for(let g=0;g<5;g++){const a=P(x0,g,0),b=P(x1,g,0);x.beginPath();x.moveTo(a[0],a[1]);x.lineTo(b[0],b[1]);x.stroke()}
  const c=P((x0+x1)/2,4.35,0);placeLabel(x,'TENANT '+n,c[0]-30,c[1]+22,'#7d838b',w,h)});
 x.globalAlpha=1;
 // wall panels (json lane solid, pdf lane has the hole unless fixed)
 const wr=cl(rv*1.5-.4);x.globalAlpha=wr;
 const wp=(y0,y1,solid,col)=>{const a=P(4.5,y0,0),b=P(4.5,y1,0),c=P(4.5,y1,2.6),d=P(4.5,y0,2.6);poly(x,[a,b,c,d],solid?col+'30':null,solid?col:'#ffffff30',solid?1.4:1)};
 wp(-.3,2,true,'#FFC53D');
 const holeOpen=!m.fixed;
 wp(2,4.3,!holeOpen,m.fixed?'#FFC53D':EM);
 if(holeOpen){const a=P(4.5,2,0),b=P(4.5,4.3,0),c=P(4.5,4.3,2.4),d=P(4.5,2,2.4);x.setLineDash([4,5]);poly(x,[a,b,c,d],'#ff6b3510',EM+'aa',1.2);x.setLineDash([]);
  const l=P(4.5,3.15,2.75);placeLabel(x,'PDF: no check',l[0],l[1],EM,w,h)}
 const l2=P(4.5,.55,2.75);placeLabel(x,'JSON: checked',l2[0],l2[1],WN,w,h);
 if(m.fixed){const l=P(4.5,3.15,2.75);placeLabel(x,'PDF: checked',l[0],l[1],WN,w,h)}
 x.globalAlpha=1;
 // tiles
 Object.entries(TILES).forEach(([id,t],i)=>{
  const a=cl(rv*1.6-.5-i*.08);if(a<=0)return;x.globalAlpha=a;
  let top='#262a30',sd=['#1b1e23','#15171b'],ed='#3a3f47';
  if(m.hit&&m.hit.tid===id){const g=m.hit.kind==='leak',k=m.hit.kind==='ok';top=g?EM:k?OK:'#262a30';sd=g?['#b24a24','#8a3a1c']:k?['#2a9d6a','#1f7a52']:sd;ed=g?'#ffb08f':ed}
  if(m.hit&&m.hit.tid===id&&m.hit.kind==='leak'){const g0=P(t.x+.7,t.y+.7,0),r=g0[2]*2.6,gr=x.createRadialGradient(g0[0],g0[1],0,g0[0],g0[1],r);gr.addColorStop(0,'#ff6b3566');gr.addColorStop(1,'#ff6b3500');x.fillStyle=gr;x.fillRect(g0[0]-r,g0[1]-r,r*2,r*2)}
  box(x,P,t.x,t.y,0,1.4,1.4,.55+(m.hit&&m.hit.tid===id&&m.hit.kind!=='deny'?.25:0),top,sd,ed);
  const c=P(t.x+.7,t.y+1.5,0);const tall=w<h*1.25;placeLabel(x,t.l,c[0]-8,c[1]+(tall?20:12),'#c9cdd2',w,h)});
 x.globalAlpha=1;
 // requesters
 ['A','B'].forEach(r=>{if(m.onlyReq&&m.onlyReq!==r&&!(m.pkt&&m.pkt.role===r))return;const q=REQ[r],a=cl(rv*2-1);x.globalAlpha=a;
  const act=m.pkt&&m.pkt.role===r;box(x,P,q.x-.35,q.y-.35,0,.7,.7,.7,act?'#f2f3f5':'#2b2f36',['#9a9ea5','#7c8087'],'#444');
  const c=P(q.x,q.y,1.2);placeLabel(x,'token '+r,c[0],c[1]-(w<h*1.25?12:0),act?'#f2f3f5':'#7d838b',w,h)});
 x.globalAlpha=1;
 // packet
 if(m.pkt){
  const k=m.pkt,{pts,wallAt}=pathPts(k.role,k.tid,k.route);
  let u=ease(cl(k.t)),endU=1,bounce=false;
  const wf=wallAt?frac(pts,1):null;
  if(k.verdict==='deny'&&wf!=null){ if(u<.6){u=u/.6*wf}else{u=wf-(u-.6)/.4*wf*.35;bounce=true} }
  const trail=[];for(let i=0;i<=14;i++){const uu=Math.max(0,u-(i*.012));trail.push(at(pts,uu))}
  const col=k.verdict==='leak'?EM:(k.verdict==='deny'?WN:'#f2f3f5');
  x.lineCap='round';
  for(let i=0;i<trail.length-1;i++){const a=P(trail[i][0],trail[i][1],.55),b=P(trail[i+1][0],trail[i+1][1],.55);x.strokeStyle=col;x.globalAlpha=(1-i/trail.length)*.8;x.lineWidth=4*(1-i/trail.length)+1;x.beginPath();x.moveTo(a[0],a[1]);x.lineTo(b[0],b[1]);x.stroke()}
  x.globalAlpha=1;const p=at(pts,u),s=P(p[0],p[1],.55);
  x.fillStyle=col;x.shadowColor=col;x.shadowBlur=14;x.beginPath();x.arc(s[0],s[1],6,0,6.3);x.fill();x.shadowBlur=0;
  const lb=P(p[0],p[1],1.1);placeLabel(x,k.route==='pdf'?'.pdf':'json',lb[0],lb[1]+15,k.route==='pdf'?EM:'#f2f3f5',w,h);
  if(wf!=null&&k.verdict==='deny'&&u>=wf-.02){const w1=P(4.5,LANE[k.route],1.2);x.strokeStyle=WN;x.lineWidth=2;x.beginPath();x.arc(w1[0],w1[1],14+8*Math.sin(k.t*30),0,6.3);x.stroke()}
  if(k.verdict==='leak'&&wf!=null&&Math.abs(u-wf)<.06&&!RM){m.glitch=1}
 }
}
/* ===== STORY ===== */
const sc=$('#sc'),steps=[...document.querySelectorAll('.step')],dots=[...document.querySelectorAll('#dots i')],story=$('#story');
const N=5;
function storyModel(i,t){
 if(i===0)return{reveal:t,fixed:false,onlyReq:'A'};
 if(i===1)return{reveal:1,fixed:false,onlyReq:'A',pkt:{role:'A',tid:'A17',route:'json',t:cl(t*1.25),verdict:'ok'},hit:t>.8?{tid:'A17',kind:'ok'}:null};
 if(i===2)return{reveal:1,fixed:false,onlyReq:'A',pkt:{role:'A',tid:'B42',route:'json',t:cl(t*1.2),verdict:'deny'},hit:t>.75?{tid:'B42',kind:'deny'}:null};
 if(i===3)return{reveal:1,fixed:false,onlyReq:'A',pkt:{role:'A',tid:'B42',route:'pdf',t:cl(t*1.2),verdict:'leak'},hit:t>.8?{tid:'B42',kind:'leak'}:null};
 return{reveal:1,fixed:true,onlyReq:'A',pkt:{role:'A',tid:'B42',route:'pdf',t:cl(t*1.2),verdict:'deny'},hit:t>.75?{tid:'B42',kind:'deny'}:null}}
let curStep=-1,pend=false,lastP=-1;
function onScroll(){if(pend)return;pend=true;requestAnimationFrame(()=>{pend=false;upd()})}
function upd(){
 const r=story.getBoundingClientRect(),H=story.offsetHeight-innerHeight;
 if(r.bottom<-50||r.top>innerHeight+50)return;
 const p=cl(-r.top/H);const f=p*N;const i=Math.min(N-1,Math.floor(f));const t=cl(f-i);
 if(i!==curStep){curStep=i;steps.forEach((s,k)=>s.classList.toggle('on',k===i));dots.forEach((d,k)=>d.classList.toggle('on',k===i))}
 // hold the scrubbing in the first 80% of each step, rest is reading time
 const tt=cl(t/.8);
 draw(sc,storyModel(i,tt))}
if(!RM){addEventListener('scroll',onScroll,{passive:true});addEventListener('resize',onScroll);upd()}
else{ // static cards, one canvas each
 steps.forEach((s,i)=>{const c=document.createElement('canvas');s.insertBefore(c,s.firstChild);requestAnimationFrame(()=>draw(c,storyModel(i,1)))})}

/* ===== PLAYGROUND ===== */
const pg=$('#pg');
const st={role:'A',obj:'B42',route:'pdf',fix:0};
const policy=(role,tid)=>TILES[tid].t===role;
const answer=(role,tid,route,fix)=>{ if(route==='json'||fix)return policy(role,tid)?200:403; return 200 }; // pdf route: no check as found
function seg(id,key){document.querySelectorAll('#'+id+' .chip').forEach(b=>b.onclick=()=>{document.querySelectorAll('#'+id+' .chip').forEach(o=>o.setAttribute('aria-pressed',o===b));st[key]=b.dataset.v;if(key==='fix')st.fix=+b.dataset.v;buildMx();idle()})}
seg('c-role','role');seg('c-obj','obj');seg('c-route','route');seg('c-fix','fix');
const mx=$('#mx');const OBJ=['A17','A18','B41','B42'];const ROLES=['A','B'];
let cells={};
function buildMx(){
 let h='';['json','pdf'].forEach(rt=>{h+='<div class="mxt"><h3>'+(LANG==='ar'?(rt==='json'?'مسار JSON':'مسار PDF'):(rt==='json'?'JSON ROUTE':'PDF ROUTE'))+'</h3><table><tr><th></th>'+OBJ.map(o=>'<th>'+TILES[o].l+'</th>').join('')+'</tr>'+ROLES.map(r=>'<tr><td>'+(LANG==='ar'?'التوكن ':'token ')+r+'</td>'+OBJ.map(o=>{const k=r+o+rt,v=cells[k];const cls=v==null?'':(v.code===200&&!policy(r,o)?'bad':v.code===200?'ok':'no');return '<td><i class="'+cls+'" data-k="'+k+'">'+(v==null?'.':v.code+(cls==='bad'?' !':''))+'</i></td>'}).join('')+'</tr>').join('')+'</table></div>'});
 mx.innerHTML=h}
cells={};buildMx();
const out=$('#out');
function say(role,tid,route,fix){const AR=LANG==='ar';
 const c=answer(role,tid,route,fix),exp=policy(role,tid)?200:403,url=route==='json'?'/api/invoices/'+TILES[tid].l.slice(2):'/invoices/'+TILES[tid].l.slice(2)+'.pdf';
 const cls=c===exp?(c===200?'ok':'no'):'bad';
 out.innerHTML='GET '+url+' as '+role+'<br><b class="'+cls+'">'+c+'</b> '+(AR?'(السياسة تقول '+exp+')':'(policy says '+exp+')')+(c!==exp?'<br><b class="bad">'+(AR?'عدم تطابق: توكن '+role+' قرأ فاتورة تخص '+(role==='A'?'B':'A')+'.':'Mismatch: a'+(role==='A'?'n':'')+' '+role+' token read a '+(role==='A'?'B':'A')+' invoice.')+'</b>':'');
 cells[role+tid+route]={code:c};buildMx();return {c,exp}}
let anim=0;
function model(role,tid,route,fix,t,v){return{reveal:1,fixed:!!fix,pkt:t==null?null:{role,tid,route,t,verdict:v},hit:t!=null&&t>.8?{tid,kind:v}:null}}
function verdict(role,tid,route,fix){const c=answer(role,tid,route,fix),own=policy(role,tid);return c===200?(own?'ok':'leak'):'deny'}
function idle(){draw(pg,{reveal:1,fixed:!!st.fix})}
function send(done){
 const role=st.role,tid=st.obj,route=st.route,fix=st.fix,v=verdict(role,tid,route,fix);
 if(RM){draw(pg,model(role,tid,route,fix,1,v));say(role,tid,route,fix);done&&done();return}
 cancelAnimationFrame(anim);const t0=performance.now(),dur=1500;
 (function f(n){const t=cl((n-t0)/dur);draw(pg,model(role,tid,route,fix,t,v));if(t<1)anim=requestAnimationFrame(f);else{say(role,tid,route,fix);done&&done()}})(t0)}
$('#send').onclick=()=>send();
$('#sweep').onclick=async()=>{cells={};buildMx();const keep={...st};
 for(const rt of ['json','pdf'])for(const r of ROLES)for(const o of OBJ){
  st.role=r;st.obj=o;st.route=rt;
  if(RM){say(r,o,rt,st.fix);continue}
  await new Promise(res=>{const role=r,tid=o,route=rt,fix=st.fix,v=verdict(role,tid,route,fix),t0=performance.now(),dur=170;(function f(n){const t=cl((n-t0)/dur);draw(pg,model(role,tid,route,fix,t,v));if(t<1)requestAnimationFrame(f);else{say(role,tid,route,fix);res()}})(t0)})}
 Object.assign(st,keep);idle()};
if(!RM){addEventListener('resize',idle)}
idle();
new IntersectionObserver(e=>{if(e[0].isIntersecting)idle()}).observe(pg);

/* ===== LANGUAGE (lab only) ===== */
const AR_T={"lt": "حالة 01: تفاعلية", "ls": "مسودة ترجمة، تحتاج مراجعة", "s0n": "01 / الإعداد", "s0h": "مستأجران. كل فاتورة تخص واحدًا فقط.", "s0p": "منتج فوترة يحتفظ بفواتير المستأجر A والمستأجر B. الجدار بينهما هو القاعدة: لا تقرأ إلا ما يملكه مستأجرك.", "s1n": "02 / خط الأساس", "s1h": "A يطلب فاتورة A. مسموح.", "s1p": "هذا هو الطلب الضابط. بدون طلب سليم معروف لا يوجد ما نقارن به.", "s2n": "03 / الحدّ صامد", "s2h": "A يطلب فاتورة B. مرفوض.", "s2p": "مسار JSON يتحقق من الملكية. الجدار يقوم بدوره.", "s3n": "04 / المسار الشقيق", "s3h": "نفس الطلب، مسار آخر. تمت الإجابة.", "s3p": "مسار PDF لم يحصل على التحقق. تغيير واحد: نفس التوكن ونفس رقم الفاتورة، وإجابة مختلفة.", "s4n": "05 / الإصلاح", "s4h": "تحقق واحد أمام المسارين.", "s4p": "اقتراح مسودة: فرض الملكية في طبقة مشتركة واحدة حتى لا تتباعد المسارات الشقيقة.", "pt": "جرّب", "ph": "أرسل طلبًا. <em>اقرأ المصفوفة.</em>", "pp": "اختر من يطلب، وماذا يطلب، وعبر أي مسار. تمتلئ المصفوفة بالإجابات وتُظهر أين يختلف الواقع عن السياسة.", "g1": "من يطلب", "g2": "ماذا يطلب", "g3": "عبر أي مسار", "g4": "الخادم", "cA": "التوكن A", "cB": "التوكن B", "cf0": "كما وُجد", "cf1": "مع تحقق مشترك", "send": "أرسل الطلب", "sweep": "شغّل الـ 16", "out": "لم يُرسل أي طلب بعد.", "nt": "مثال معملي مُركَّب", "np": "هذا نموذج وليس نظامًا حقيقيًا ولا اكتشافًا حقيقيًا. يتبع مثال فاتورة عبر المستأجرين في قاعدة المعرفة. الإجابات محسوبة بقواعد بسيطة داخل الصفحة، فهي توضح الفكرة ولا تقيس شيئًا."};
function applyLang(l){LANG=l;const lab=$('#lab');if(!lab)return;lab.setAttribute('dir',l==='ar'?'rtl':'ltr');lab.setAttribute('lang',l==='ar'?'ar':'en');
 lab.querySelectorAll('[data-k]').forEach(e=>{if(e.dataset.en==null)e.dataset.en=e.innerHTML;e.innerHTML=l==='ar'&&AR_T[e.dataset.k]?AR_T[e.dataset.k]:e.dataset.en});
 document.querySelectorAll('#lang button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.l===l));
 if(typeof buildMx==='function'){buildMx();const o=$('#out');if(o&&!/GET /.test(o.textContent))o.textContent=l==='ar'?AR_T.out:o.dataset.en||'No request sent yet.'}}
document.querySelectorAll('#lang button').forEach(b=>b.onclick=()=>{try{localStorage.setItem('zt-lang',b.dataset.l)}catch(e){}applyLang(b.dataset.l)});
setTimeout(()=>applyLang(LANG),0);
if(/[?&]bench/.test(location.search)){setTimeout(()=>{const r=[];[[sc,()=>storyModel(3,.9)],[pg,()=>({reveal:1,fixed:false,pkt:{role:'A',tid:'B42',route:'pdf',t:.6,verdict:'leak'}})]].forEach(([c,m])=>{if(!c)return;const t=performance.now();for(let i=0;i<200;i++)draw(c,m());r.push(((performance.now()-t)/200).toFixed(2))});console.log('draw-ms-per-frame',r.join(' | '))},1500)}
})();
