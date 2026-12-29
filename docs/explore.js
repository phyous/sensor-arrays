'use strict';
const $=s=>document.querySelector(s);
const canvas=$('#figure'), c=canvas.getContext('2d');
const frame=$('.orbit'), stage=$('.stage'), note=$('.note'), run=$('.run');
const chapters=[...document.querySelectorAll('.chapter')];
const buttons=[...document.querySelectorAll('[data-val]')];
const motion=matchMedia('(prefers-reduced-motion:reduce)');
const mobile=matchMedia('(max-width:780px) and (orientation:portrait),(max-width:599px)');
const tau=Math.PI*2, aqua='#8ee2db', gold='#ffcc91', cream='#fff8e7';
let scene=0,time=0,val=Number(buttons[0].dataset.val),playing=!motion.matches;
let visible=false,raf=0,last=0;
c.setTransform(2,0,0,2,0,0);
function line(x,y,x2,y2,col,w=1){
 c.beginPath();c.moveTo(x,y);c.lineTo(x2,y2);c.strokeStyle=col;c.lineWidth=w;c.stroke();
}
function dot(x,y,r,col,glow=0){
 c.shadowColor=col;c.shadowBlur=glow;c.fillStyle=col;c.beginPath();c.arc(x,y,r,0,tau);c.fill();c.shadowBlur=0;
}
function label(txt,x,y,col=cream,size=21,align='center',font='DM',weight=500){
 c.fillStyle=col;c.font=weight+' '+size+'px '+font+', sans-serif';c.textAlign=align;c.fillText(txt,x,y);
}
let seed=671;
function random(){seed=(seed*16807)%2147483647;return seed/2147483647}
const dust=Array.from({length:255},()=>[random()*700,random()*550,.3+random(),.06+.4*random()]);
function background(){
 c.clearRect(0,0,700,580);
 for(const [x,y,r,a] of dust) dot(x,y,r,'rgba(178,216,232,'+a+')');
}
// Positions from the draft's A and J examples, in grid units.
const layouts={72:[0,1,2,3,4,10,12,14,21,29,36,43,48,51,56,61,66,67,71,72],66:[0,1,2,3,4,5,6,7,8,9,10,11,24,26,39,41,53,54,65,66]};
const menu=$('#remove');
let off=10, pairs=[], covered, missing, gap, lost;
menu.addEventListener('change',()=>{off=Number(menu.value);refresh()});
function update(){
 const sites=layouts[val];
 if(menu.dataset.layout!==String(val)){
  menu.replaceChildren(new Option('All on',-1),...sites.map((p,i)=>new Option('Off at '+p+(i===0||i===19?' · end':''),i)));
  menu.dataset.layout=val;
  menu.value=String(off);
 }
 pairs=[];covered=new Set();missing=[];
 for(let i=0;i<20;i++)for(let j=i+1;j<20;j++){
  if(i===off||j===off) continue;
  pairs.push([sites[i],sites[j]]);covered.add(sites[j]-sites[i]);
 }
 for(let i=1;i<=val;i++)if(!covered.has(i))missing.push(i);
 lost=sites[off];
 gap=pairs.filter(([a,b])=>b-a>20&&b-a<66);
 note.textContent=(off===-1?'All on':'Off at '+lost)+' · '+(missing.length?'Missing '+missing.join(', '):'All '+val+' distances covered');
}
const grid=x=>44+x*8.5;
function arch(a,b,col,w){
 const r=(b-a)*4.25;
 c.beginPath();c.ellipse(grid(a)+r,336,r,r*.94,0,Math.PI,tau);c.strokeStyle=col;c.lineWidth=w;c.stroke();
}
function draw(){
 background();
 const sites=layouts[val];
 const highlight=scene===2?pairs.filter(([a,b])=>b-a===20):[gap[(Math.floor(time/4)*11+7)%gap.length]];
 const arc=highlight[0]||gap[0];
 if(!highlight.length)highlight.push(arc);
 const distance=arc[1]-arc[0];
 const selector=scene===1;
 for(const [a,b] of pairs)arch(a,b,selector?'#8bdcd51c':(b-a>40?'#a1d9d457':'#83c9cb42'),1.3);
 for(const [a,b] of highlight){
  const r=4.25*(b-a),theta=Math.PI*(1+(time%4)/4);
  arch(a,b,'#e7b76f40',10);arch(a,b,gold,3);
  const x=grid(a)+r*(1+Math.cos(theta)),y=336+r*.94*Math.sin(theta);
  dot(x,y,8,'#ffca80',26);dot(x,y,4.5,cream,8);
 }
 line(36,336,664,336,'#b5d5d5aa',2);
 for(let step=0;step<=72;step++){
  const x=grid(step);line(x,350,x,350+(step%12===0?12:5),'#a4c7c9ab',1.5);
  if(step%12===0)label(step,x,386,'#c0d1d9',19);
 }
 for(const p of sites){
  const x=grid(p);
  if(p===lost){
   line(x-6,314,x+6,326,'#ff906e',3);line(x+6,314,x-6,326,'#ff906e',3);
   dot(x,336,4.3,'#ff876c');dot(x,336,2,'#08141c');continue;
  }
  if(highlight.some(pair=>pair.includes(p))){dot(x,336,13,'#fabe745e',15);dot(x,336,6,cream,8)}
  else dot(x,336,3.6,gold,7);
 }
 const txt=scene===1?arc[1]+' − '+arc[0]+' = '+distance+' units':scene===2?(off<0?'190 working pairs':'171 pairs left'):covered.size+' of '+val+' distances';
 label(txt,350,447,missing.length?'#ffb29b':cream,43,'center','Newsreader',440);
 for(let i=1;i<=72;i++){
  const x=45+34*((i-1)%18),y=468+20*Math.floor((i-1)/18);
  const col=i>val?'#20323b':!covered.has(i)?'#fc886d':i===distance?gold:'#76d6cf';
  c.fillStyle=col;c.beginPath();c.roundRect(x,y,30,14,3);c.fill();
 }
 label('1',27,482,aqua,17);
 label('72',674,542,val===72?aqua:'#82999b',17);
}
function refresh(){
 for(const b of buttons) b.setAttribute('aria-pressed',Number(b.dataset.val)===val);
 run.classList.toggle('still',!playing);
 run.setAttribute('aria-label',playing?'Pause animation':'Play animation');
 update();
 draw();
}
function sync(){
 cancelAnimationFrame(raf);last=0;
 if(visible&&playing&&!document.hidden) raf=requestAnimationFrame(tick);
}
function tick(now){
 if(!last||now-last>=32){
  if(last) time+=Math.min(.09,(now-last)*.001);
  last=now;draw();
 }
 raf=requestAnimationFrame(tick);
}
function scrollStory(){
 const top=frame.getBoundingClientRect().top;
 const progress=mobile.matches?Math.min(1,Math.max(0,1-top/165)):0;
 frame.style.setProperty('--p',progress);
 const point=mobile.matches?innerHeight*.69:innerHeight*.51;
 const next=chapters.filter(el=>el.getBoundingClientRect().top<=point).length;
 if(scene!==next){scene=next;refresh()}
}
buttons.forEach(b=>b.addEventListener('click',()=>{val=Number(b.dataset.val);refresh()}));
run.addEventListener('click',()=>{playing=!playing;refresh();sync()});
motion.addEventListener('change',()=>{playing=!motion.matches;refresh();sync()});
document.addEventListener('visibilitychange',sync);
new IntersectionObserver(([row])=>{visible=row.isIntersecting;sync()}).observe(frame);
addEventListener('resize',scrollStory);
addEventListener('scroll',scrollStory,{passive:true});
refresh();scrollStory();
document.fonts.ready.then(()=>{draw();canvas.dataset.ready='true'});
