// FB monogram in brushed aluminium (studio reflections). Fallback: the SVG mark stays if WebGL fails.
import * as THREE from 'three';
import {SVGLoader} from '/js/SVGLoader.js';
const stk=document.querySelector('.mark .stk');
const RM=matchMedia('(prefers-reduced-motion:reduce)').matches;
try{
  const r=new THREE.WebGLRenderer({antialias:true,alpha:true});
  r.setPixelRatio(Math.min(2,devicePixelRatio||1));r.toneMapping=THREE.ACESFilmicToneMapping;r.toneMappingExposure=1;r.outputColorSpace=THREE.SRGBColorSpace;
  stk.appendChild(r.domElement);
  const sc=new THREE.Scene();
  const cam=new THREE.PerspectiveCamera(28,1,10,10000);cam.position.set(0,0,3600);
const studio=new THREE.Scene();
studio.add(new THREE.Mesh(new THREE.SphereGeometry(50,48,24),new THREE.MeshBasicMaterial({side:THREE.BackSide,vertexColors:true})));
{const geo=studio.children[0].geometry,pos=geo.attributes.position,c=[];
 for(let i=0;i<pos.count;i++){const y=pos.getY(i)/50;const k=THREE.MathUtils.smoothstep(y,-.06,.04),v=THREE.MathUtils.lerp(.025+.04*(1+y),.12+1.6*Math.pow(Math.max(y,0),1.1),k);c.push(v*.97,v,v*1.06)}
 geo.setAttribute('color',new THREE.Float32BufferAttribute(c,3));}
const sbox=(w,h,x,y,z,k)=>{const m=new THREE.Mesh(new THREE.PlaneGeometry(w,h),new THREE.MeshBasicMaterial({color:new THREE.Color(k,k,k*1.02),side:THREE.DoubleSide}));m.position.set(x,y,z);m.lookAt(0,0,0);studio.add(m)};
sbox(26,10,0,34,14,9);      // overhead softbox
sbox(4,40,-26,6,28,10);     // tall strip front-left
sbox(1.6,40,22,4,34,12);    // thin strip front-right
sbox(3,40,40,2,-6,6);       // rim strip right
sbox(18,14,12,12,-32,3);    // back fill
sbox(60,1.2,0,-3,40,8);     // horizon line in front
const dk=(w,h,x,y,z)=>{const m=new THREE.Mesh(new THREE.PlaneGeometry(w,h),new THREE.MeshBasicMaterial({color:0x050506,side:THREE.DoubleSide}));m.position.set(x,y,z);m.lookAt(0,0,0);studio.add(m)};
dk(9,40,6,10,44);          // dark flags in front give chrome its contrast
dk(6,40,-14,10,42);dk(30,10,0,16,40);
const pm=new THREE.PMREMGenerator(r);const env=pm.fromScene(studio,.015).texture;sc.environment=env;

  const mat=new THREE.MeshPhysicalMaterial({color:0xc9ccd2,metalness:1,roughness:.32,anisotropy:.85,envMapIntensity:1});
  const svg=stk.querySelector('svg.main').outerHTML.replace('<path','<path fill="#000"');
  const data=new SVGLoader().parse(svg);const g=new THREE.Group();
  data.paths.forEach(p=>SVGLoader.createShapes(p).forEach(s=>{
    const geo=new THREE.ExtrudeGeometry(s,{depth:110,bevelEnabled:true,bevelThickness:28,bevelSize:20,bevelOffset:-2,bevelSegments:12,curveSegments:40});
    g.add(new THREE.Mesh(geo,mat))}));
  const box=new THREE.Box3().setFromObject(g),c=box.getCenter(new THREE.Vector3());g.children.forEach(m=>m.geometry.translate(-c.x,-c.y,-c.z));
  g.scale.set(1,-1,1);const piv=new THREE.Group();piv.add(g);sc.add(piv);
  function size(){const w=r.domElement.clientWidth,h=r.domElement.clientHeight;r.setSize(w,h,false);cam.aspect=w/h;cam.updateProjectionMatrix()}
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
    r.render(sc,cam)})(0);
}catch(e){console.warn('3D off',e)}
