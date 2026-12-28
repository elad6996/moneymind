/* MONEY MIND – גלובוס דף הבית (בקשת אלעד, 28.12.2026). זהה לדף הפרטי "המפה שלי": מסתובב לכל כיוון, ממשיך בתנופה ומתיישר לאט.
מפת חום: כל מדינה נצבעת לפי השינוי היומי במדד הבורסה שלה, מתוך data/markets.json (tools/markets.py). טבעת הנרות היא קישוט, לא נתוני שוק.
תוספות עדינות: הילה מתחזקת בזמן אחיזה, ורמז גרירה קצר בביקור הראשון. העיצוב ב-assets/globe.css */
// Exchanges: [id on the globe, key, city, index, hub no., region]
const MK=[[18,'tokyo','טוקיו','Nikkei 225',4,0],[17,'seoul','סיאול','KOSPI',20,0],[16,'taipei','טאיפיי','TAIEX',19,0],[15,'shanghai','שנגחאי','SSE Composite',18,0],[14,'hongkong','הונג קונג','Hang Seng',3,0],[13,'singapore','סינגפור','STI',7,0],[19,'sydney','סידני','ASX 200',8,0],[12,'mumbai','מומבאי','Nifty 50',9,0],[9,'telaviv','תל אביב','TA-35',2,1],[10,'riyadh','ריאד','TASI',17,1],[11,'dubai','דובאי','DFM General',11,1],[5,'frankfurt','פרנקפורט','DAX',5,2],[4,'london','לונדון','FTSE 100',1,2],[6,'paris','פריז','CAC 40',15,2],[7,'milan','מילאנו','FTSE MIB',16,2],[8,'johannesburg','יוהנסבורג','JSE All Share',13,2],[1,'newyork','ניו יורק','S&P 500',0,3],[2,'toronto','טורונטו','S&P/TSX',14,3],[3,'saopaulo','סאו פאולו','Ibovespa',10,3]].map(([id,key,city,index,hub,reg])=>({id,key,city,index,hub,reg}));
const HV=new Float32Array(40),read=document.getElementById('read');let newest='',heatOn=false,asOf='',spinTo=()=>{},relabel=()=>{};
const el=(t,c,x)=>{const e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e};
const pct=p=>(p>0?'+':p<0?'-':'')+Math.abs(p).toFixed(2)+'%',dir=p=>p>=.05?'u':p<=-.05?'d':'',day=d=>{const[,m,n]=d.split('-');return+n+'.'+ +m};
const say=(...l)=>read.replaceChildren(...l.map(a=>{const s=el('span');s.append(...a);return s}));
const rest=t=>say(['כל הסיכומים במקום אחד.'],['הבורסות: ',t||asOf]);
function pick(id){const m=MK.find(m=>m.id===id&&m.v); if(!m){spinTo(0);return rest()}
const v=m.v;say([el('strong','',m.city),' · ',el('bdi','',m.index)],[...(v.l!=null?[el('bdi','',v.l.toLocaleString('en-US',{minimumFractionDigits:2,maximumFractionDigits:2})),' ']:[]),el('bdi','pc '+dir(v.p),pct(v.p)),' · ',v.s==='live'?'נכון ל־':v.s==='holiday'?'חג, נעילה ':'נעילה ',el('bdi','',v.s==='live'&&v.t?(v.d===newest?'':day(v.d)+', ')+v.t:day(v.d))]);
spinTo(m.id)}
// newest briefing first; an exchange it did not cover keeps its last reading, up to 5 days back
function paint(docs){const d=docs[0]||{},it={};newest=String(d.asOf||'').slice(0,10);for(const x of docs)for(const[k,v]of Object.entries(x.items||{}))if(!it[k]&&(new Date(newest)-new Date(v.d))/864e5<=5)it[k]=v;let n=0;HV.fill(0);
for(const m of MK){const v=it[m.key];m.v=v&&Number.isFinite(v.p)&&/^\d{4}-\d\d-\d\d$/.test(v.d)?v:null;if(!m.v)continue;n++;const a=Math.abs(v.p);HV[m.id*2]=a<.05?0:Math.sign(v.p)*Math.min(1,Math.pow(a/2,.6));HV[m.id*2+1]=v.s==='holiday'?.5:1}
if(!n)return rest('אין נתונים כרגע');heatOn=true;const w=new Date(d.asOf);asOf='נכון ל־'+w.toLocaleString('he-IL',{timeZone:'Asia/Jerusalem',day:'numeric',month:'numeric'}).replace('/','.')+', '+w.toLocaleTimeString('he-IL',{timeZone:'Asia/Jerusalem',hour:'2-digit',minute:'2-digit'});rest();relabel()}
fetch('data/markets.json',{cache:'no-cache'}).then(r=>r.ok?r.json():Promise.reject()).then(d=>paint([d])).catch(()=>rest('אין נתונים כרגע'));
{
const cv=document.getElementById('globe'),hero=cv.parentElement,txt=hero.querySelector('.txt'),grab=document.getElementById('grab');
const gl=cv.getContext('webgl',{alpha:false,depth:false,antialias:true,powerPreference:'low-power'});
const D=Math.PI/180,{sin,cos,PI,hypot,min,max}=Math;
const vec=(a,o)=>[cos(a*D)*sin(o*D),sin(a*D),cos(a*D)*cos(o*D)];
// Financial centres; HUBID ties each one to its exchange
const hubs=[[40.7,-74],[51.5,-.1],[32.1,34.8],[22.3,114.2],[35.7,139.7],[50.1,8.7],[41.9,-87.6],[1.35,103.8],[-33.9,151.2],[19.1,72.9],[-23.5,-46.6],[25.2,55.3],[37.8,-122.4],[-26.2,28],[43.7,-79.4],[48.9,2.3],[45.5,9.2],[24.7,46.7],[31.2,121.5],[25,121.5],[37.6,127]].map(h=>vec(...h)),HUBID=[1,4,9,14,18,5,1,13,19,12,3,11,1,8,2,6,7,10,15,16,17];
const links=[[0,1],[0,2],[1,2],[2,3],[3,4],[4,12],[0,12],[5,11],[11,9],[9,7],[7,8],[10,0],[13,11],[6,1]];
// Large cities [lat, lon]: warm light clusters on the night side
const cities=[34,-118,29.8,-95.4,25.8,-80.2,33.7,-84.4,43.7,-79.4,47.6,-122.3,39.7,-105,19.4,-99.1,4.7,-74.1,-12,-77,-33.4,-70.7,-34.6,-58.4,-22.9,-43.2,-15.8,-47.9,10.5,-66.9,40.4,-3.7,48.9,2.3,52.5,13.4,45.5,9.2,41.9,12.5,52.2,21,59.3,18,55.8,37.6,50.5,30.5,41,29,38,23.7,30,31.2,33.6,-7.6,6.5,3.4,5.6,-.2,-1.3,36.8,9,38.7,-4.4,15.3,-33.9,18.4,24.7,46.7,35.7,51.4,24.9,67,28.6,77.2,13,77.6,22.6,88.4,23.8,90.4,13.8,100.5,-6.2,106.8,14.6,121,10.8,106.7,25,121.5,31.2,121.5,39.9,116.4,30.6,104,23.1,113.3,37.6,127,34.7,135.5,-37.8,145,-31.9,115.9,-36.8,174.8,41.3,69.2,55,82.9,43.2,76.9].reduce((o,v,i,q)=>i%2?o:[...o,vec(v,q[i+1])],[]);
const FLAT=`precision highp float;uniform vec2 uS,uC;uniform float uR,uT,uI;uniform mat3 uG,uK,uO;
vec3 place(vec3 p){float k=1./(1.-p.z/6.);return vec3(p.xy*k,k);}
float shown(vec3 p,vec2 s){return p.z>.1?1.:smoothstep(.985,1.015,length(s));}
vec4 clip(vec2 s){vec2 q=(uC+vec2(s.x,-s.y)*uR)/uS*2.-1.;return vec4(q.x,-q.y,0.,1.);}
// Candle ring: upright from the side, opens outwards like petals as the view nears a pole, so it always reads as candles
vec3 lean(vec3 p,vec3 o,float R0){float a=1.05*smoothstep(.35,.95,abs(uK[1].z)),c=cos(a),s=sin(a);vec3 d=normalize(vec3(o.x,0.,o.z));float r=dot(p,d)-R0;return p+d*(r*c+p.y*s-r-R0*.115*a)+vec3(0.,p.y*c-r*s-p.y,0.);}
`;
const POINTS=FLAT+`attribute vec3 aP,aD;attribute vec4 aM;uniform float uD,uF,uL;uniform vec2 uH[20];varying vec4 vC;varying vec4 vH;
const vec3 GOLD=vec3(1.,.75,.35),ICE=vec3(.76,.85,1.),BLUE=vec3(.25,.40,1.);
vec3 tone(float h){return mix(vec3(.72,.80,1.),h>0.?vec3(.08,.93,.50):vec3(1.,.15,.10),smoothstep(0.,.22,abs(h)));}
void main(){float k=aM.x,t=aM.y,s=aM.z,e=aM.w,z=1.,a=1.;vec3 p=aP,c=ICE;vH=vec4(0.);
float id=k>2.5&&k<6.5||k>.5&&k<1.5?0.:floor(aD.x+.5);vec2 h2=uH[int(id)];float on=step(.01,h2.y)*uF,me=uL<.5?0.:abs(id-uL)<.5?1.:-1.,hm=abs(h2.x);
if(k<.5){ // land: flat discs lying on the sphere
p=uG*mix(aP*(1.+.9*fract(s*7.3)),aP,uI);float f=max(p.z,0.),l=clamp(dot(p,vec3(-.49,.59,.64)),0.,1.),night=1.-smoothstep(.1,.75,l);
float sweep=exp(-pow((aP.y-sin(uT*.35)*1.15)*7.,2.));
c=mix(BLUE,ICE,clamp(l*l*.9+t*.22,0.,1.));c=mix(c,GOLD,e*(.45+.55*night));
a=(.30+.75*l)*(.60+.40*t)*(.88+.12*sin(uT*1.7+s*40.))+sweep*.16+e*(.25+.6*night);
c=mix(c,tone(h2.x)*(.72+.30*hm+.22*l),on);a=mix(a*mix(1.,.50,uF),(.40+.42*hm+.22*l+.10*t)*(.55+.45*h2.y)*(1.+(me>0.?.35:me*.35)),on); // heat: daily change of the local index
float g=pow(.5+.5*sin(uT*(1.2+1.9*fract(s*17.3))+s*97.),12.)*step(.62,fract(s*53.7))*on*(.65+.35*h2.y); // sparkles in the country's own colour
  a*=1.-.16*on*(.5+.5*sin(uT*1.7+s*40.));c=mix(c,mix(tone(h2.x),vec3(1.),.10),g);a=mix(a,1.05,g);a*=smoothstep(.12,.5,f);z=1.24+.14*t+.12*e*(1.-on)+.16*hm*on+.75*g;
vH.yz=p.xy/max(length(p.xy),.001);vH.w=min(1./max(p.z,.2),4.)-1.;}
else if(k<1.5){ // capital flow
p=uG*aP;float h=fract(uT*.075+s)*1.5-.1,d=h-t,q=d>0.?exp(-d*5.):exp(-d*d*20000.),hd=exp(-d*d*22000.);
c=mix(GOLD,vec3(1.,.93,.78),q*q*q);a=(.21+.62*q*q)*smoothstep(0.,.03,min(t,1.-t)+.012);z=.72+.42*q*q+1.5*hd;vH.x=hd;a*=uI*(1.-.35*uF);}
else if(k<2.5){p=uG*(aP*(1.+t*e));c=mix(mix(vec3(1.,.93,.75),GOLD,t),tone(h2.x),on);a=pow(1.-t,1.8)*.55*uI;z=.95-.35*t;}
else if(k<3.5){float q=fract(uT*.28+s);p=uG*normalize(aP+aD*(.012+q*.1));c=GOLD;a=(1.-q)*(1.-q)*.5*uI;z=.62;}
else if(k<4.5){ // average line on the candle ring
p=uK*lean(aP,aP,1.25);float d=fract(t-uT*.03);c=mix(BLUE*1.15,ICE,pow(d,10.));a=(.26+.5*pow(d,16.))*uI;z=.68+.5*pow(d,30.);}
else if(k<6.5){c=ICE;a=.10+.45*s*(.6+.4*sin(uT*.8+t*50.));z=.6+s*.75;gl_Position=vec4(aP.xy,0.,1.);gl_PointSize=max(z*uD,1.5);vC=vec4(c,a);return;}
else if(k<7.5){p=uG*aP;c=mix(GOLD,mix(tone(h2.x),vec3(1.),.35),on);a=.95*uI;z=e;vH.x=2.;}
else{p=uG*aP;float l=clamp(dot(p,vec3(-.49,.59,.64)),0.,1.);c=vec3(1.,.62,.24);a=.26*(.45+.55*t)*(1.-.85*smoothstep(.1,.8,l))*uI*(1.-.5*uF);c=mix(c,tone(h2.x),on);a=mix(a*step(id,.5),(.30+.45*hm)*(.55+.45*h2.y)*(1.+.32*sin(uT*2.1+id*1.7))*uI,on);z=e*(me>0.?1.35:1.);vH.x=1.;}
vec3 q=place(p);gl_Position=clip(q.xy);float w=z*uD*1.35*q.z*(k<.5||k>7.5?clamp(uR/140.,.9,1.35):1.);
a*=shown(p,q.xy)*min(1.,w*w/3.6);gl_PointSize=max(w,1.9); // sub-pixel points fade instead of flickering
if(k>.5&&k<6.)a*=mix(.22,1.,smoothstep(-1.,.6,p.z));if(k>6.5||k>1.5&&k<3.5)a*=smoothstep(.05,.35,p.z);
if(vH.x<.01)vH.x=-min(2.6/gl_PointSize,.95);vC=vec4(c,a);}`;
const POINTF=`precision highp float;varying vec4 vC;varying vec4 vH;void main(){vec2 q=(gl_PointCoord-.5)*vec2(2.,-2.);q+=vH.yz*dot(q,vH.yz)*vH.w;float r=length(q),a;
if(vH.x<0.)a=1.-smoothstep(1.+vH.x,1.,r);else{float g=max(exp(-r*r*5.)-.0067,0.);a=vH.x>1.5?g*.42+smoothstep(.2,.1,r):mix(1.-smoothstep(.3,1.,r),g,vH.x);}
gl_FragColor=vec4(vC.rgb*vC.a*a,1.);}`;
const CANDV=FLAT+`attribute vec3 aP,aD;attribute vec4 aM;varying vec4 vC;void main(){vec3 p=uK*lean(aP+vec3(0.,.008*sin(uT*.9+aM.z*6.),0.),aP,1.25),q=place(p);gl_Position=clip(q.xy);
float f=dot(uK*lean(aD,aP,0.),normalize(vec3(0.,0.,6.)-p)); // solid boxes: only faces turned to the viewer, shaded by angle
vec3 c=aM.x>.5?vec3(1.,.74,.32):vec3(.36,.52,1.);c=mix(c,vec3(1.),.14*aM.w*f);float front=smoothstep(-1.,.7,p.z),along=(uK*normalize(vec3(-aP.z,0.,aP.x))).z;along*=along;
vC=vec4(c,aM.y*step(0.,f)*(.30+.70*smoothstep(0.,.8,f))*mix(.14,1.,pow(front,1.3))*(1.-.75*along*along)*shown(p,q.xy)*uI);}`;
const CANDF=`precision highp float;varying vec4 vC;void main(){gl_FragColor=vec4(vC.rgb*vC.a,1.);}`;
const BACKV=`attribute vec3 aP;void main(){gl_Position=vec4(aP.xy,0.,1.);}`;
const BACKF=FLAT+`uniform float uD,uB;vec3 dir,n;float u;
vec2 grad(vec3 a){return u*(a.xy-dot(a,dir)/dot(n,dir)*n.xy);} // exact screen gradient of dot(n,a): even hairlines at any angle
void main(){vec2 f=vec2(gl_FragCoord.x/uD,uS.y-gl_FragCoord.y/uD);vec2 s0=(f-uC)/uR*vec2(1.,-1.),s=s0/1.01419;float r=length(s),px=1./(uR*uD);
vec3 bg=vec3(.026,.036,.068);vec2 v=r>0.?s/r:vec2(0.);float up=.5+.5*dot(v,normalize(vec2(-.6,.8))),dn=1.-up;
float o=max(r-1.,0.);vec3 halo=(vec3(.40,.58,1.)*exp(-o*42.)*.34+vec3(.17,.31,1.)*exp(-o*11.)*.34+vec3(.13,.21,.85)*exp(-o*3.4)*.17)*(.10+.90*up*up)+(vec3(1.,.70,.34)*exp(-o*38.)*.30+vec3(1.,.52,.20)*exp(-o*9.)*.13)*dn*dn*dn;
vec3 col=bg+halo*(1.+.5*uB);
if(r<1.+2.*px){float S=min(dot(s0,s0),1.02857);u=(36.-sqrt(max(36.-35.*S,0.)))/(S+36.);n=vec3(s0*u,6.-6.*u);dir=vec3(s0,-6.);
float z=clamp(dot(n,-normalize(dir)),0.,1.),F=1.-z,l=dot(n,vec3(-.49,.59,.64)),day=smoothstep(-.25,1.,l);
vec3 b=mix(vec3(.012,.017,.042),vec3(.030,.068,.240),day*day);
float h=max(dot(n,vec3(-.271,.326,.906)),0.);b+=vec3(.30,.46,1.)*(pow(h,9.)*.085+pow(h,70.)*.075); // silk sheen on the ocean
b+=(vec3(.16,.32,1.)*pow(F,2.6)*.50+vec3(.42,.62,1.)*pow(F,9.)*.62)*(.08+.92*up*up);b+=(vec3(1.,.55,.22)*pow(F,5.)*.30+vec3(1.,.76,.42)*pow(F,14.)*.45)*dn*dn*dn;
vec3 g=n*uG;float cl=max(length(g.xz),.02);vec2 ga=grad(uG[1])/cl,go=(g.z*grad(uG[0])-g.x*grad(uG[2]))/(cl*cl);
float la=asin(clamp(g.y,-1.,1.))/.2618,lo=atan(g.x,g.z)/.2618;float A=abs(fract(la+.5)-.5)*.2618/max(length(ga)*px,1e-5),B=abs(fract(lo+.5)-.5)*.2618/max(length(go)*px,1e-5),hw=.28*uD;
A=1.-smoothstep(hw-.5,hw+.7,A);B=(1.-smoothstep(hw-.5,hw+.7,B))*smoothstep(.2578,.2598,cl);
b+=vec3(.30,.46,1.)*max(A,B)*(.05+.085*day)*smoothstep(.02,.5,z);
col=mix(b,col,smoothstep(1.-px,1.+px,r));}
float edge=smoothstep(0.,1.,clamp((uS.y-f.y)/44.,0.,1.));col=mix(vec3(.0431,.0549,.0745),col,edge);
float d=fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453),d2=fract(sin(dot(gl_FragCoord.xy,vec2(39.346,11.135)))*24634.6345);col+=(d+d2-1.)*max(edge,.5)/255.;gl_FragColor=vec4(col,1.);}`;
let roof=0,focus=0,sel=0,fade=0,tap=null,G0=null,W,H,R,cx,cy,dpr,spin=8*D,V=[1,0,0,0,1,0,0,0,1],om=[0,0],drag=null,idle=9,ease=1,way=1,cap=2.5,fit=true,fr=0,tm=0,was=0,wasCap=0,late=0,last=0,clock=0,raf=0,seen=true,born=0,held=0,hint=null,P,C,B,pts,can,quad,nP,nC;
const T=16*D;
function prog(v,f){const p=gl.createProgram();for(const [t,s] of[[gl.VERTEX_SHADER,v],[gl.FRAGMENT_SHADER,f]]){const o=gl.createShader(t);gl.shaderSource(o,s);gl.compileShader(o);if(!gl.getShaderParameter(o,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(o));gl.attachShader(p,o)}
['aP','aD','aM'].forEach((n,i)=>gl.bindAttribLocation(p,i,n));gl.linkProgram(p);const u={};for(const n of['uS','uC','uR','uT','uI','uG','uK','uO','uD','uH','uF','uL','uB'])u[n]=gl.getUniformLocation(p,n);return{p,u}}
function buf(a){const b=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(a),gl.STATIC_DRAW);return b}
function bind(b){gl.bindBuffer(gl.ARRAY_BUFFER,b);[[3,0],[3,12],[4,24]].forEach(([n,o],i)=>{gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,n,gl.FLOAT,false,40,o)})}
let seed=7;const rnd=()=>(seed=seed*16807%2147483647)/2147483647;
function build(px,cm){
const o=[],put=(p,d,m)=>o.push(...p,...d,...m),Z=[0,0,0];
const land=(a,l)=>{if(a<-80)return true;const x=((Math.floor((l+180)*2)%720)+720)%720,y=min(359,max(0,Math.floor((90-a)*2)));return px[(y*720+x)*4]>127},own=(a,l)=>{const x=((Math.floor((l+180)*2)%720)+720)%720,y=min(359,max(0,Math.floor((90-a)*2)));return Math.round(cm[(y*720+x)*4]/12)};
// Even spiral lattice: same density everywhere, clean at the poles
const S=1.12,M=33500;for(let i=0;i<M;i++){const y=1-2*(i+.5)/M,a=Math.asin(y)/D,l=(i*137.50776405)%360-180;if(!land(a,l))continue;
const g=S/max(.05,cos(a*D)),coast=!(land(a+S,l)&&land(a-S,l)&&land(a,l+g)&&land(a,l-g)),v=vec(a,l),near=(h,w)=>Math.exp((v[0]*h[0]+v[1]*h[1]+v[2]*h[2]-1)/w);
let e=0;for(const h of hubs)e=max(e,near(h,.0022));for(const h of cities)e=max(e,.9*near(h,.0007));if(rnd()<.006)e=max(e,.6);
put(v,[own(a,l),0,0],[0,coast?1:.3,rnd(),e<.03?0:e])}
for(const h of cities)put(h,Z,[8,rnd(),0,8.5]);
hubs.forEach((h,i)=>{if(i!==6&&i!==12)put(h,[HUBID[i],0,0],[8,1,0,[2,3,7,11].includes(i)?21:12])}); // glow in the exchange's colour; larger where the country itself is tiny
links.forEach(([i,j],m)=>{const a=hubs[i],b=hubs[j],w=Math.acos(a[0]*b[0]+a[1]*b[1]+a[2]*b[2]),n=Math.round(230*w)+40;
for(let q=0;q<=n;q++){const t=q/n,s=sin((1-t)*w)/sin(w),u=sin(t*w)/sin(w),h=1+.2*w*Math.pow(sin(PI*t),.9)*.8;put(a.map((x,k)=>(x*s+b[k]*u)*h),Z,[1,t,m*.618%1,0])}});
hubs.forEach((h,i)=>{const big=i<5,L=.13;if(big)for(let q=0;q<40;q++)put(h,[HUBID[i],0,0],[2,q/39,0,L]);
if(big){const r=hypot(h[0],h[2]),e1=[h[2]/r,0,-h[0]/r],e2=[h[1]*e1[2]-h[2]*e1[1],h[2]*e1[0]-h[0]*e1[2],h[0]*e1[1]-h[1]*e1[0]];for(const f of[0,.5])for(let q=0;q<90;q++){const c=cos(q*4*D),s=sin(q*4*D);put(h,e1.map((x,k)=>x*c+e2[k]*s),[3,0,i*.21+f,0])}}
put(h,[HUBID[i],0,0],[7,0,0,big?13:9])});
// Decorative candle ring, not market data
const N=144,rr=1.25,trend=i=>.030*sin(i/N*4*PI)+.022*sin(i/N*10*PI+1),f=i=>{const h=sin((i%N)*127.1+3)*43758.5453;return trend(i)+.050*((h-Math.floor(h))*2-1)},t=[];
for(let i=0;i<N;i++){const O=f(i),K=f(i+1),up=K>=O?1:0,m=(O+K)/2,hh=max(Math.abs(K-O)/2,.009),lo=m-hh,hi=m+hh,A=i/N*2*PI,ca=cos(A),sa=sin(A),sd=rnd();
const at=(x,y,e)=>{const r=rr+e;return[r*ca-x*sa,y,r*sa+x*ca]},dv=(x,y,e)=>[e*ca-x*sa,y,e*sa+x*ca];
const quad=(q,nn,al,g)=>[0,1,2,0,2,3].forEach(k=>t.push(...at(...q[k]),...dv(...nn),up,al,sd,g));
const box=(w,a,b,al,g,caps)=>{for(const k of[-1,1]){quad([[-w,a,k*w],[w,a,k*w],[w,b,k*w],[-w,b,k*w]],[0,0,k],al,g);quad([[k*w,a,-w],[k*w,a,w],[k*w,b,w],[k*w,b,-w]],[k,0,0],al,g);if(caps){const y=k>0?b:a;quad([[-w,y,-w],[w,y,-w],[w,y,w],[-w,y,w]],[0,k,0],al,g)}}};
box(.0062,lo,hi,1,1,1);box(.0018,hi,hi+.008+.026*rnd(),.7,0);box(.0018,lo-.008-.026*rnd(),lo,.7,0)}
for(let i=0;i<1700;i++){const x=i/1700,A=x*2*PI,q=x*N,y=trend(q);put([rr*cos(A),y,rr*sin(A)],Z,[4,x,0,0])}
for(let i=0;i<150;i++)put([rnd()*2-1,rnd()*2-1,0],Z,[6,rnd(),rnd()**3,0]);
return[o,t]}
// column-major rotation: yaw, then tilt, then roll
function mat(y,t,r){const a=cos(y),b=sin(y),c=cos(t),s=sin(t),e=cos(r),f=sin(r),m=[[a,0,b],[b*s,c,-a*s],[-b*c,s,a*c]],X=m[0].map((v,i)=>v*e-m[1][i]*f),Y=m[0].map((v,i)=>v*f+m[1][i]*e),q=[X,Y,m[2]];return[0,1,2].flatMap(j=>[q[0][j],q[1][j],q[2][j]])}
const mul=(A,B)=>[0,1,2].flatMap(j=>[0,1,2].map(i=>A[i]*B[j*3]+A[i+3]*B[j*3+1]+A[i+6]*B[j*3+2]));
// turn the whole scene by an angle vector (radians, screen axes), then re-orthonormalise
function turn(x,y,z){const a=hypot(x,y,z);if(a<1e-7)return;x/=a;y/=a;z/=a;const c=cos(a),s=sin(a),k=1-c;V=mul([c+x*x*k,y*x*k+z*s,z*x*k-y*s,x*y*k-z*s,c+y*y*k,z*y*k+x*s,x*z*k+y*s,y*z*k-x*s,c+z*z*k],V);
let [p,q,r,u,v,w]=V,n=hypot(p,q,r);p/=n;q/=n;r/=n;const d=p*u+q*v+r*w;u-=d*p;v-=d*q;w-=d*r;n=hypot(u,v,w);u/=n;v/=n;w/=n;V=[p,q,r,u,v,w,q*w-r*v,r*u-p*w,p*v-q*u]}
// First visit only: a soft fingertip draws one figure of eight and the globe follows it, then never again. Any touch ends it
const KEY='mm-globe-hint',known=()=>{try{return localStorage.getItem(KEY)}catch{return 1}};
function hintEnd(){if(!hint)return;const h=hint;hint=null;try{localStorage.setItem(KEY,'1')}catch{}if(h.el){h.el.style.opacity=0;setTimeout(()=>h.el.remove(),400)}}
function hintStep(t){hint.t+=t;const s=(hint.t-2.6)/3;if(s<0)return false;if(s>=1){hintEnd();idle=ease=0;return false}
if(!hint.el){hint.el=document.createElement('i');hint.el.className='tip';hint.el.setAttribute('aria-hidden','true');hero.append(hint.el);hint.p=[0,0]}
const q=min(1,max(0,(s-.1)/.8)),a=(q-sin(q*2*PI)/(2*PI))*2*PI,x=.5*sin(a),y=-.3*sin(a*2);
turn(y-hint.p[1],x-hint.p[0],0);hint.p=[x,y];hint.el.style.opacity=min(1,s*10,(1-s)*10);hint.el.style.transform=`translate(${cx+x*R}px,${cy+y*R}px)`;return true}
spinTo=id=>{sel=id;if(id){focus=12;om=[0,0]}else if(focus){focus=0;ease=0;idle=3.5}};
function move(dt){const t=dt/1000;clock+=t;const led=hint&&!drag&&!focus&&hintStep(t);held+=((drag||led?1:0)-held)*(1-Math.exp(-t*(drag||led?8:2.2)));fade+=((heatOn?1:0)-fade)*(1-Math.exp(-t*2.2));
if(drag||led)return;
idle+=t;if(focus&&(focus-=t)<=0){focus=ease=0;sel=0;pick(0)}
if(focus){idle=max(idle,6.5);const h=hubs[MK.find(m=>m.id===sel).hub],d=-Math.atan2(h[0],h[2])-spin;spin+=(d-2*PI*Math.round(d/2/PI))*(1-Math.exp(-t*3))} // turn to the chosen exchange and rest there
else{ease=min(1,ease+t*1.5);spin+=t*.16*ease*way} // otherwise never stands still
turn(om[1]*t,om[0]*t,0);const f=Math.exp(-t*1.5);om[0]*=f;om[1]*=f;
if(idle>3.5){const Y=cos(T),Z=sin(T),a=V[3]*Y+V[6]*Z,b=V[4]*Y+V[7]*Z,c=V[5]*Y+V[8]*Z,x=b*Z-c*Y,y=c*0-a*Z,z=a*Y,n=hypot(x,y,z),g=Math.atan2(n,b*Y+c*Z),e=min(1,(idle-3.5)/3);
if(g>.002){const h=g*(1-Math.exp(-t*(focus?3:.7)*e));n>1e-4?turn(x/n*h,y/n*h,z/n*h):turn(h,0,0)}
// hand leftover twist about the axis over to the spin: the globe does not notice, the ring glides home
const q=2*Math.atan2((V[6]-V[2])*Y+(V[1]-V[3])*Z,1+V[0]+V[4]+V[8])*(1-Math.exp(-t*(focus?3:.35)*e*max(0,b*Y+c*Z)));spin+=q;turn(-a*q,-b*q,-c*q)}} // drifts back upright
function frame(){
const G=mul(V,mat(spin,T,0)),K=mul(V,mat(spin*.6+clock*.02,15*D,-14*D)),O=mul(V,mat(0,62*D,24*D)),I=1-Math.pow(1-min(1,max(0,clock-born)/1.6),4);
const use=({p,u})=>{gl.useProgram(p);gl.uniform2f(u.uS,W,H);gl.uniform2f(u.uC,cx,cy);gl.uniform1f(u.uR,R);gl.uniform1f(u.uT,clock+20);gl.uniform1f(u.uI,I);gl.uniform1f(u.uD,dpr);gl.uniform1f(u.uB,held);gl.uniformMatrix3fv(u.uG,false,G);gl.uniformMatrix3fv(u.uK,false,K);gl.uniformMatrix3fv(u.uO,false,O);if(u.uH){gl.uniform2fv(u.uH,HV);gl.uniform1f(u.uF,fade);gl.uniform1f(u.uL,sel)}};G0=G;
gl.viewport(0,0,cv.width,cv.height);gl.disable(gl.BLEND);use(B);bind(quad);gl.drawArrays(gl.TRIANGLES,0,3);
gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_COLOR);use(P);bind(pts);gl.drawArrays(gl.POINTS,0,nP);use(C);bind(can);gl.drawArrays(gl.TRIANGLES,0,nC);
// labels: city and daily change; no two may touch, and one that is showing keeps its place
const used=[];for(const m of tags){const[X,Y,z]=spot(m.hub);m.z=z;let s=0;if(z>.5&&(m.v||!heatOn&&m.hub<5))for(const k of m.o>.05?[m.k]:[1,-1]){const x=X,y=Y+k*(m.h/2+8);if(y-m.h/2>roof&&y+m.h/2<H-46&&x>m.w/2+4&&x<W-m.w/2-4&&used.every(u=>Math.abs(u[0]-x)>(u[2]+m.w)/2+5||Math.abs(u[1]-y)>(u[3]+m.h)/2+1)){s=1;m.k=k;used.push([x,y,m.w,m.h]);break}}
const o=s*min(1,max(0,(z-.5)*7))*I;m.on=s;m.o=snap?o:m.o+(o-m.o)*.16;m.lab.style.opacity=m.o<.02?0:m.o;m.lab.style.transform=`translate(${X}px,${Y+m.k*(m.h/2+8)}px) translate(-50%,-50%)`}
tags.sort((a,b)=>(b.id===sel)-(a.id===sel)||b.on-a.on||a.n-b.n)}
const spot=i=>{const h=hubs[i],G=G0,x=G[0]*h[0]+G[3]*h[1]+G[6]*h[2],y=G[1]*h[0]+G[4]*h[1]+G[7]*h[2],z=G[2]*h[0]+G[5]*h[1]+G[8]*h[2],k=R/(1-z/6);return[cx+x*k,cy-y*k,z]};
let snap=false;const ORDER=[1,9,18,14,4,5,15,12,19,3,17,2,10,16,6,13,11,7,8],tags=MK.map(m=>{m.lab=el('span','lab');m.lab.setAttribute('aria-hidden','true');hero.insertBefore(m.lab,hero.querySelector('.in'));return Object.assign(m,{o:0,k:1,on:0,w:0,h:0,n:ORDER.indexOf(m.id)})}).sort((a,b)=>a.n-b.n);
relabel=()=>{for(const m of tags){m.lab.replaceChildren(m.city,...(m.v?[el('b',dir(m.v.p),pct(m.v.p))]:[]));m.w=m.lab.offsetWidth;m.h=m.lab.offsetHeight}};relabel();document.fonts?.ready.then(relabel);
function size(){dpr=min(devicePixelRatio||1,cap);W=hero.clientWidth;H=hero.clientHeight;cv.width=W*dpr;cv.height=H*dpr;const wide=W>=700||W>=600&&innerHeight<=540;const top=wide?0:txt.offsetTop+txt.offsetHeight,room=H-top-(wide?0:40);roof=top+6;R=wide?min(H*.375,W*.215):min(W*.355,room*.405,170);cx=wide?max(W*.31,W/2-230):W/2;cy=wide?H*.5:top+room*.5;const g=R*1.06;grab.style.cssText=`left:${cx-g}px;top:${cy-g}px;width:${2*g}px;height:${2*g}px`;frame()}
// Lighter on weak phones: 90 measured frames decide a step, and a step that buys no smoothness (30 Hz screen, power saving) is undone for good
function lens(d){if(!fit||clock<3||d>200||++fr<31)return;tm+=d;if(d>22)late++;if(fr<120)return;const a=tm/90,n=late;fr=tm=late=0;
if(was&&a>was*.85){fit=false;cap=wasCap;size()}else if(n>36&&dpr>1.3){was=a;wasCap=cap;cap=max(1.2,dpr*.7);size()}else was=0}
function tick(t){raf=0;if(!seen||document.hidden||gl.isContextLost()){last=fr=tm=late=0;return}
const d=last?t-last:16;last=t;move(min(50,d));frame();lens(d);
raf=requestAnimationFrame(tick)}
function go(){if(!raf)raf=requestAnimationFrame(tick)}
function boot(px,cm){
B=prog(BACKV,BACKF);P=prog(POINTS,POINTF);C=prog(CANDV,CANDF);const [o,t]=build(px,cm);pts=buf(o);nP=o.length/10;can=buf(t);nC=t.length/10;quad=buf([[-1,-1],[3,-1],[-1,3]].flatMap(q=>[...q,0,0,0,0,0,0,0,0]))}
const OWNER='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';
const LAND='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';
const flat=()=>{grab.remove();hero.classList.add('flat')};
if(gl){const load=u=>new Promise(ok=>{const im=new Image();im.onload=()=>{const k=document.createElement('canvas');k.width=720;k.height=360;const x=k.getContext('2d');x.drawImage(im,0,0);ok(x.getImageData(0,0,720,360).data)};im.src='data:image/png;base64,'+u});
Promise.all([load(LAND),load(OWNER)]).then(([px,cm])=>{
try{boot(px,cm)}catch{return flat()}
if(!known()&&!matchMedia('(prefers-reduced-motion:reduce)').matches)hint={t:0};
const free=()=>{if(drag){drag=null;om=[0,0]}},ro=new ResizeObserver(()=>{free();size()});ro.observe(hero);ro.observe(txt);
const io=new IntersectionObserver(e=>{seen=e.at(-1).isIntersecting;go()});io.observe(hero);
cv.addEventListener('webglcontextlost',e=>e.preventDefault());cv.addEventListener('webglcontextrestored',()=>{seed=7;boot(px,cm);size();go()});
// the surface point under the finger (x, y, depth), so the globe turns exactly as far as the finger pulls it
const at=(e,l,o)=>{const x=(e.clientX-l)/R,y=(e.clientY-o)/R,q=x*x+y*y,z=(q/6+Math.sqrt(max(0,1-q*35/36)))/(1+q/36),k=1-z/6;return[x*k,y*k,max(z,.6)]};
grab.addEventListener('pointerdown',e=>{if(e.button||drag&&!e.isPrimary)return;if(hint)hintEnd();tap=[e.clientX,e.clientY,e.timeStamp];const b=hero.getBoundingClientRect(),l=b.left+cx,o=b.top+cy;drag={id:e.pointerId,l,o,p:at(e,l,o),t:e.timeStamp};om=[0,0];idle=ease=0;try{grab.setPointerCapture(e.pointerId)}catch{}go()});
grab.addEventListener('pointermove',e=>{if(!drag||e.pointerId!==drag.id)return;const p=at(e,drag.l,drag.o),q=drag.p,z=(p[2]+q[2])/2,x=(p[0]-q[0])/z,y=(p[1]-q[1])/z,t=max(4,e.timeStamp-drag.t)/1000,k=1-Math.exp(-t/.035);if(focus&&tap&&hypot(e.clientX-tap[0],e.clientY-tap[1])>9)pick(0);turn(y,x,0);om=[om[0]+(x/t-om[0])*k,om[1]+(y/t-om[1])*k];drag.p=p;drag.t=e.timeStamp});
// a pause before letting go bleeds the speed off gradually; the idle spin then carries on the way it was thrown
const drop=e=>{if(!drag||e.pointerId!==drag.id)return;const f=Math.exp(-max(0,e.timeStamp-drag.t-24)/35)*min(1,7/(hypot(...om)||1));om=om.map(v=>v*f);
const s=om[1]*(V[3]*cos(T)+V[6]*sin(T))+om[0]*(V[4]*cos(T)+V[7]*sin(T));if(Math.abs(s)>.4)way=Math.sign(s);drag=null;idle=0;
if(e.type==='pointerup'&&tap&&e.timeStamp-tap[2]<450&&hypot(e.clientX-tap[0],e.clientY-tap[1])<10){const b=hero.getBoundingClientRect(),x=e.clientX-b.left,y=e.clientY-b.top;let id=0,n=34;om=[0,0]; // a tap picks the nearest exchange, by its dot or its label
for(const m of tags){if(!m.v)continue;const[X,Y,z]=spot(m.hub);if(z<.12)continue;const d=min(hypot(X-x,Y-y),m.on&&Math.abs(X-x)<m.w/2+4&&Math.abs(Y+m.k*(m.h/2+8)-y)<m.h/2+4?6:99);if(d<n){n=d;id=m.id}}pick(id)}};
for(const n of['pointerup','pointercancel','lostpointercapture'])grab.addEventListener(n,drop);
for(const n of['touchstart','touchmove'])grab.addEventListener(n,e=>e.cancelable&&e.preventDefault(),{passive:false});
grab.addEventListener('keydown',e=>{const d={ArrowLeft:[-1,0],ArrowRight:[1,0],ArrowUp:[0,-1],ArrowDown:[0,1]}[e.key];if(d){e.preventDefault();if(hint)hintEnd();om=om.map((v,i)=>max(-3,min(3,v+d[i])));idle=0}});
document.addEventListener('visibilitychange',()=>{if(document.hidden)free();go()});
})}else flat();
}
