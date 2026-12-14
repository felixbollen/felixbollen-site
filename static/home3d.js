// FB monogram as wrinkled, iridescent glass on white (favourite 1). Fallback: the SVG mark stays if WebGL fails.
import * as THREE from 'three';
import {SVGLoader} from '/js/SVGLoader.js';
const stk=document.querySelector('.mark .stk');
const RM=matchMedia('(prefers-reduced-motion:reduce)').matches;
try{
  const r=new THREE.WebGLRenderer({antialias:true,alpha:true});
  r.setPixelRatio(Math.min(2,devicePixelRatio||1));r.outputColorSpace=THREE.LinearSRGBColorSpace;
  stk.appendChild(r.domElement);
  const sc=new THREE.Scene();
  const cam=new THREE.PerspectiveCamera(28,1,10,10000);cam.position.set(0,0,3600);
  const white=new THREE.DataTexture(new Uint8Array([255,255,255,255]),1,1);white.needsUpdate=true;
  // material settings
  const U={uBg:{value:white},uRes:{value:new THREE.Vector2(1,1)},uPtr:{value:new THREE.Vector2()},uTime:{value:0},
    uRefr:{value:0.55},uDisp:{value:0.6},uWr:{value:0.6},uFrost:{value:0.45},uIri:{value:1},
    uTint:{value:new THREE.Vector3(1,1,1)},uMilk:{value:0},uLight:{value:1},uWhite:{value:1},uDim:{value:1}};
  const vs=`
varying vec3 vN;varying vec3 vObjN;varying vec3 vP;varying vec3 vView;
void main(){vec4 mv=modelViewMatrix*vec4(position,1.);vView=mv.xyz;vObjN=normal;vP=position/1318.;gl_Position=projectionMatrix*mv;}`;
const fs=`
precision highp float;
uniform mat3 normalMatrix;
uniform sampler2D uBg;uniform vec2 uRes;uniform vec2 uPtr;uniform float uTime;
uniform float uRefr,uDisp,uWr,uFrost,uIri,uMilk,uLight,uWhite,uDim;uniform vec3 uTint;
varying vec3 vObjN;varying vec3 vP;varying vec3 vView;
float h3(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float n3(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);
 return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),
            mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}
// crumpled film: ridged fbm
float wr(vec3 p){float a=0.,m=.55;for(int i=0;i<5;i++){float n=1.-abs(n3(p)*2.-1.);a+=n*n*m;p=p*2.07+vec3(3.1,1.7,7.3);m*=.48;}return a;}
float gb(float v,float c,float w){float d=(v-c)/w;return exp(-d*d);}
vec3 env(vec3 d){d=normalize(d);float v=d.y*.5+.5;
 vec3 e=mix(vec3(.015),vec3(.16),pow(v,1.15));
 e+=vec3(1.)*gb(d.x,-.36+uPtr.x*.11,.05)*.95+vec3(1.)*gb(d.x,.46+uPtr.x*.065,.018)*1.15
   +vec3(1.)*gb(d.y,.63-uPtr.y*.09,.045)*.5;return e;}
vec3 envW(vec3 d){d=normalize(d);float v=d.y*.5+.5;
 vec3 e=mix(vec3(.5),vec3(.98),pow(v,.7));
 e-=vec3(.55)*gb(d.x,-.36+uPtr.x*.11,.07)+vec3(.6)*gb(d.x,.46+uPtr.x*.065,.03)+vec3(.35)*gb(d.y,-.25+uPtr.y*.1,.12);
 return clamp(e,.08,1.);}
vec3 film(float ph){return mix(vec3(1.),.5+.5*cos(vec3(0.,2.0944,4.1888)+ph*6.2832),.72);}
void main(){
 vec3 n0=normalize(vObjN);
 // wrinkle normal: gradient of ridged noise, projected onto surface
 vec3 q=vP*10.+vec3(0.,0.,.37);float e=.004;
 float h=wr(q);
 vec3 g=vec3(wr(q+vec3(e,0,0))-h,wr(q+vec3(0,e,0))-h,wr(q+vec3(0,0,e))-h)/e;
 vec3 nObj=normalize(n0-uWr*.045*(g-dot(g,n0)*n0));
 vec3 N=normalize(normalMatrix*nObj),Ng=normalize(normalMatrix*n0);
 vec3 V=normalize(-vView);
 float facing=clamp(dot(N,V),0.,1.),gf=clamp(dot(Ng,V),0.,1.);
 float fres=pow(1.-mix(facing,gf,.6),3.1);
 float side=1.-smoothstep(.34,.82,abs(n0.z));
 vec2 uv=gl_FragCoord.xy/uRes;
 vec2 bend=N.xy*(.012+.07*uRefr)*mix(1.,1.8,side)*(1.+fres*.35);
 float sp=uDisp*(.2+fres*1.9+side*.42);
 float rad=(.0012+uFrost*.006)*mix(1.,1.5,side);
 vec3 tr=vec3(0.);
 for(int i=0;i<8;i++){float a=float(i)*2.39996+h*6.;float rr=sqrt((float(i)+.5)/8.)*rad;vec2 o=vec2(cos(a),sin(a))*rr;
  tr.r+=texture2D(uBg,clamp(uv+bend*(1.+sp)+o,.002,.998)).r;
  tr.g+=texture2D(uBg,clamp(uv+bend+o,.002,.998)).g;
  tr.b+=texture2D(uBg,clamp(uv+bend*(1.-sp)+o,.002,.998)).b;}
 tr/=8.;
 float loss=clamp(.03+fres*.12+side*.05,0.,.25);
 tr*=(1.-loss)*uTint;
 float pk=max(max(tr.r,tr.g),tr.b),lu=dot(tr,vec3(.2126,.7152,.0722));
 tr+=tr/max(pk,.001)*(1.-smoothstep(.12,.72,lu))*.09*(1.-uLight);
 vec3 R=reflect(-V,N);
 vec3 rf=mix(env(R),env(R)*.6+.05,side*.8);
 vec3 LA=normalize(vec3(-.48+uPtr.x*.36,.62-uPtr.y*.26,.78)),LB=normalize(vec3(.68-uPtr.x*.24,.1+uPtr.y*.2,.72));
 float hA=pow(max(dot(N,normalize(LA+V)),0.),mix(120.,50.,side)),hB=pow(max(dot(N,normalize(LB+V)),0.),mix(70.,35.,side));
 float dc=vP.x*.9-vP.y*.5+uPtr.x*.34-uPtr.y*.18;
 float sweep=gb(dc,.35+sin(uTime*.28)*.25,.07)*smoothstep(.6,.98,facing)*(1.-side*.8);
 float ph=(1.-facing)*1.65+dot(N.xy,vec2(.37,-.29))*.34+h*.25+uTime*.01;
 vec3 fc=film(ph);
 float fm=clamp((fres*.76+hA*.82+hB*.46+side*.16)*uIri,0.,1.35);
 vec3 surf=rf*(.06+fres*.62)*(1.-side*.5)*fc
  +vec3(1.)*fres*mix(.42,.2,side)
  +vec3(1.)*hA*mix(.95,.25,side)+vec3(.95)*hB*mix(.4,.12,side)+vec3(1.)*sweep*.16
  +fc*fm*.12;
 // micro relief catches light
 float rel=clamp(length(nObj-n0)*6.,0.,1.);
 surf+=vec3(.9)*rel*.05*(1.-uLight*.5);
 vec3 col=tr+surf*mix(.85,.55,uLight);
 col=mix(col,vec3(1.),uMilk*(1.+side*1.2));
 col=max(col,tr*.85);
 if(uWhite>.5){ // clear glass on pure white: shape comes from dark studio reflections
  vec3 ew=envW(R)*mix(vec3(1.),fc,.55*min(uIri,1.));
  float k=clamp(.45+fres*.6+side*.3,0.,1.);
  col=mix(vec3(1.),ew,k);
  col*=1.-rel*.28;
  col+=vec3(1.)*hA*mix(.9,.3,side)+vec3(1.)*hB*.35+fc*fm*.05;
  col=mix(col,vec3(.86,.9,.9),side*.12);
 }
 gl_FragColor=vec4(min(col*uDim,vec3(1.25)),1.);
}`;
  const mat=new THREE.ShaderMaterial({uniforms:U,vertexShader:vs,fragmentShader:fs});
  const svg=stk.querySelector('svg.main').outerHTML.replace('<path','<path fill="#000"');
  const data=new SVGLoader().parse(svg);const g=new THREE.Group();
  data.paths.forEach(p=>SVGLoader.createShapes(p).forEach(s=>{
    const geo=new THREE.ExtrudeGeometry(s,{depth:120,bevelEnabled:true,bevelThickness:20,bevelSize:13,bevelSegments:6,curveSegments:36});
    g.add(new THREE.Mesh(geo,mat))}));
  const box=new THREE.Box3().setFromObject(g),c=box.getCenter(new THREE.Vector3());g.children.forEach(m=>m.geometry.translate(-c.x,-c.y,-c.z));
  g.scale.set(1,-1,1);const piv=new THREE.Group();piv.add(g);sc.add(piv);
  function size(){const w=r.domElement.clientWidth,h=r.domElement.clientHeight;r.setSize(w,h,false);cam.aspect=w/h;cam.updateProjectionMatrix();const v=new THREE.Vector2();r.getDrawingBufferSize(v);U.uRes.value.copy(v)}
  new ResizeObserver(size).observe(stk);size();stk.classList.add('gl');
  let tx=0,ty=0,cx=0,cy=0,last=-1e4,b0=null,g0=null;
  const set=(x,y)=>{tx=Math.max(-1,Math.min(1,x));ty=Math.max(-1,Math.min(1,y));last=performance.now()};
  addEventListener('pointermove',e=>{if(e.pointerType==='mouse')set((e.clientX/innerWidth-.5)*2,(e.clientY/innerHeight-.5)*2)});
  const ori=e=>{if(e.gamma==null)return;if(b0==null){b0=e.beta;g0=e.gamma}set((e.gamma-g0)/25,(e.beta-b0)/25)};
  const btn=document.querySelector('.gyro');
  if(typeof DeviceOrientationEvent!=='undefined'){
    if(typeof DeviceOrientationEvent.requestPermission==='function'){
      if(matchMedia('(pointer:coarse)').matches&&btn)btn.classList.add('on');
      const ask=()=>DeviceOrientationEvent.requestPermission().then(s=>{if(s==='granted'){addEventListener('deviceorientation',ori);btn&&btn.classList.remove('on')}}).catch(()=>{});
      btn&&btn.addEventListener('click',ask);document.addEventListener('touchend',ask,{once:true});
    }else addEventListener('deviceorientation',ori);
  }
  let vis=true;new IntersectionObserver(es=>vis=es[0].isIntersecting).observe(stk);
  (function loop(t){requestAnimationFrame(loop);if(!vis)return;let x=tx,y=ty;
    if(t-last>2500&&!RM){x=Math.sin(t/2600)*.55;y=Math.cos(t/3300)*.3}
    cx+=(x-cx)*.06;cy+=(y-cy)*.06;piv.rotation.y=cx*.75;piv.rotation.x=cy*.5;piv.position.x=cx*60;
    U.uPtr.value.set(cx,cy);U.uTime.value=t/1000;r.render(sc,cam)})(0);
}catch(e){console.warn('3D off',e)}
