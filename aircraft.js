export const AIRCRAFT=[
{id:'hawk',name:'BAE Systems Hawk T1',short:'Hawk T1',type:'Advanced jet trainer',price:0,len:11.9,span:9.4,mass:5100,max:285,stall:45,accel:8.6,turn:.70,roll:2.1,boost:false,engines:1,gear:1.55,desc:'forgiving handling / excellent training aircraft'},
{id:'su27',name:'Sukhoi Su-27 Flanker',short:'Su-27 Flanker',type:'Air superiority fighter',price:5000,len:21.9,span:14.7,mass:23400,max:690,stall:65,accel:12,turn:.76,roll:2.2,boost:true,engines:2,gear:1.9,desc:'Twin-engine power and sustained turns'},
{id:'gripen',name:'Saab JAS 39 Gripen',short:'JAS 39 Gripen',type:'Multirole fighter',price:12500,len:14.1,span:8.4,mass:8500,max:620,stall:55,accel:13,turn:.93,roll:2.8,boost:true,engines:1,gear:1.65,desc:'Canard-delta agility and rapid response'},
{id:'f14',name:'Grumman F-14 Tomcat',short:'F-14 Tomcat',type:'Fleet defense interceptor',price:20000,len:19.1,span:19.5,mass:27000,max:690,stall:67,accel:11.5,turn:.63,roll:1.7,boost:true,engines:2,gear:2,desc:'Variable-sweep wings and carrier capability'},
{id:'su37',name:'Sukhoi Su-37 Terminator',short:'Su-37 Terminator',type:'Thrust-vectoring demonstrator',price:35000,len:22.2,span:14.7,mass:25000,max:690,stall:58,accel:14,turn:1.06,roll:2.6,boost:true,engines:2,gear:1.9,vector:true,desc:'Supermaneuverable thrust-vectoring airframe'},
{id:'f22',name:'Lockheed Martin F-22 Raptor',short:'F-22 Raptor',type:'Stealth air superiority fighter',price:60000,len:18.9,span:13.6,mass:26000,max:680,stall:58,accel:16,turn:1.02,roll:2.7,boost:true,engines:2,gear:2,vector:true,desc:'High thrust, supercruise and agile handling'},
{id:'su57',name:'Sukhoi Su-57 Felon',short:'Su-57 Felon',type:'Fifth-generation fighter',price:75000,len:20.1,span:14.1,mass:25000,max:720,stall:56,accel:16.5,turn:1.12,roll:2.8,boost:true,engines:2,gear:2,vector:true,desc:'Extreme agility and high-energy performance'}];

export const LIVERIES=[['factory','Factory finish',null],['arctic','Arctic gray',0x9caab2],['night','Midnight',0x242e35],['desert','Desert sand',0xb79a73],['demo','Display red',0x9d2933]];

// Minimal GLB reader for the original uncompressed indexed meshes shipped with this game.
export async function loadAircraft(T,a){
 const r=await fetch(`assets/${a.id}.glb`);
 if(!r.ok)throw Error(`Missing ${a.id}.glb (${r.status})`);
 const b=await r.arrayBuffer(),d=new DataView(b);
 if(d.getUint32(0,true)!==0x46546c67)throw Error('Invalid GLB');
 const n=d.getUint32(12,true),j=JSON.parse(new TextDecoder().decode(new Uint8Array(b,20,n))),off=28+n;
 const read=i=>{const x=j.accessors[i],v=j.bufferViews[x.bufferView],p=off+(v.byteOffset||0)+(x.byteOffset||0);return x.componentType===5126?new Float32Array(b,p,x.count*3):new Uint16Array(b,p,x.count)};
 const mats=j.materials.map(m=>{const p=m.pbrMetallicRoughness,c=p.baseColorFactor;return new T.MeshStandardMaterial({name:m.name,color:new T.Color(c[0],c[1],c[2]),metalness:p.metallicFactor,roughness:p.roughnessFactor,side:T.DoubleSide,transparent:c[3]!==undefined&&c[3]<1,opacity:c[3]??1,emissive:m.emissiveFactor?new T.Color(...m.emissiveFactor):0x000000,emissiveIntensity:.8})});
 const model=new T.Group(),parts={};
 for(const node of j.nodes){
  const p=j.meshes[node.mesh].primitives[0],g=new T.BufferGeometry();
  g.setAttribute('position',new T.BufferAttribute(read(p.attributes.POSITION),3));
  g.setIndex(new T.BufferAttribute(read(p.indices),1));
  g.computeVertexNormals();
  const m=new T.Mesh(g,mats[p.material]);
  m.name=node.name;m.castShadow=true;m.receiveShadow=true;model.add(m);parts[m.name]=m;
 }
 model.userData={parts,mats};
 return model;
}

export function prepareAircraft(T,source,a,livery='factory'){
 const model=source.clone(true),parts={};
 model.traverse(o=>{
  if(o.isMesh){
   o.material=o.material.clone();
   parts[o.name]=o;
   const c=LIVERIES.find(l=>l[0]===livery)?.[2];
   if(c!==null&&c!==undefined&&o.material.name==='Livery')o.material.color.setHex(c);
  }
 });
 const pivot=(names,x,y,z)=>{
  const g=new T.Group();g.position.set(x,y,z);model.add(g);
  for(const n of names){const m=parts[n];if(m){g.add(m);m.position.set(-x,-y,-z)}}
  return g;
 };
 const wings=[],flaps=[],tails=[],nozzles=[],canards=[],rudders=[];
 for(const s of [-1,1]){
  const k=s<0?'L':'R';
  if(a.id==='f14'){
   const w=pivot(['wing_'+k,'winglight_'+k],s*1.17,0,-a.len*.08);
   const f=pivot(['flap_'+k],s*a.span*.26,0,a.len*.095);
   w.attach(f);
   wings.push(w);flaps.push(f);
  }else{
   if(parts['wing_'+k]||parts['winglight_'+k])wings.push(pivot(['wing_'+k,'winglight_'+k],s*a.span*.14,0,0));
   flaps.push(pivot(['flap_'+k],s*a.span*.26,0,a.len*.25));
  }
  tails.push(pivot(['tailplane_'+k],s*a.span*.12,0,a.len*.29));
  if(parts['canard_'+k])canards.push(pivot(['canard_'+k],s*a.span*.12,0,-a.len*.20));
  if(parts['rudder_'+k])rudders.push(pivot(['rudder_'+k],s*a.span*.08,a.gear*1.0,a.len*.37));
  if(parts['nozzle_'+k])nozzles.push(pivot(['nozzle_'+k,'exhaust_'+k],a.engines===2?s*1.05:0,-.3,a.len*.42));
 }
 const gear=new T.Group();model.add(gear);for(const n in parts)if(n.startsWith('gear_'))gear.add(parts[n]);
 const flames=[];
 for(let i=0;i<a.engines;i++){
  const s=a.engines===1?0:i===0?-1:1,group=new T.Group();
  group.position.set(s*1.05,-.3,a.len*.49);
  const outerGeo=new T.ConeGeometry(a.engines===1?.52:.46,6.2,18,1,true);
  outerGeo.rotateX(Math.PI/2);outerGeo.translate(0,0,3.1);
  const outer=new T.Mesh(outerGeo,new T.MeshBasicMaterial({color:0x5a8dff,transparent:true,opacity:.34,side:T.DoubleSide,depthWrite:false,blending:T.AdditiveBlending}));
  const coreGeo=new T.ConeGeometry(a.engines===1?.32:.28,4.7,16,1,true);
  coreGeo.rotateX(Math.PI/2);coreGeo.translate(0,0,2.4);
  const core=new T.Mesh(coreGeo,new T.MeshBasicMaterial({color:0xbfe8ff,transparent:true,opacity:.7,side:T.DoubleSide,depthWrite:false,blending:T.AdditiveBlending}));
  group.add(outer,core);
  const diamonds=[];
  for(let n=0;n<5;n++){
   const ring=new T.Mesh(new T.TorusGeometry(.24-n*.028,.035,7,18),new T.MeshBasicMaterial({color:n%2?0x8dc3ff:0xffa862,transparent:true,opacity:.78,blending:T.AdditiveBlending,depthWrite:false}));
   ring.rotation.x=Math.PI/2;ring.position.z=.55+n*.7;group.add(ring);diamonds.push(ring);
  }
  model.add(group);group.visible=false;flames.push({group,outer,core,diamonds});
 }
 model.userData={wings,flaps,tails,nozzles,gear,flames,canards,rudders};
 return model;
}

const clampSurface=x=>Math.max(-.5,Math.min(.5,x));
export function animateAircraft(model,a,s,t){
 const p=model.userData;if(!p.gear)return;
 p.gear.scale.y+=(Number(s.gear)-p.gear.scale.y)*.12;
 p.gear.visible=p.gear.scale.y>.035;
 const flapAngle = (s.flapAnim??s.flaps)*0.32 + (s.brake?0.14:0);
 p.flaps.forEach((f,i)=>{f.rotation.x=-flapAngle+(s.bank||0)*(i===0?-.09:.09)});
 p.tails.forEach((f,i)=>{f.rotation.x=(s.pitch||0)*.48 + (s.freestyle?clampSurface(s.pitchRate*.12):0)});
 p.canards?.forEach((c,i)=>{c.rotation.x=-(s.pitch||0)*.40 - (s.flapAnim??s.flaps)*0.12 + (s.freestyle?clampSurface(-s.pitchRate*.18):0)});
 p.rudders?.forEach((r,i)=>{r.rotation.y=(s.yawInput||0)*(i===0?-0.22:0.22)});
 p.wings.forEach((w,i)=>{
  if(a.id==='f14')w.rotation.y=(i===0?1:-1)*Math.max(0,Math.min(1,(s.speed-120)/350))* .66;
  else w.rotation.z=0;
 });
 p.nozzles.forEach(n=>{n.rotation.x=a.vector?((s.pitch||0)*.22 + (s.freestyle?clampSurface(s.pitchRate*.18):0)):0});
 p.flames.forEach((flame,i)=>{
  const throttle=Math.max(0,s.throttle||0), boost=!!s.boost, active=throttle>.05||boost;
  flame.group.visible=active;
  const pulse=.88+.12*Math.sin(t*42+i*1.7);
  const len=.35+throttle*.60+(boost?.55:0);
  flame.group.scale.set(1,1,len*pulse);
  flame.outer.material.opacity=.10+throttle*.18+(boost?.18:0);
  flame.core.material.opacity=.24+throttle*.30+(boost?.24:0);
  flame.outer.scale.setScalar(1.0+(boost?.18:0));
  flame.core.scale.setScalar(.9+(boost?.12:0));
  flame.diamonds.forEach((ring,n)=>{
   ring.visible=boost||throttle>.35;
   ring.material.opacity=(boost?.72:.32)+(Math.sin(t*28+n+i)*.06);
   ring.scale.setScalar(1+(boost?.16:0)+(n*.012));
  });
 });
}
