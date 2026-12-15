import * as T from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { RoomEnvironment } from "three/examples/jsm/environments/RoomEnvironment.js";

function profile(width: number, height: number, radius: number) {
  const x = width / 2, y = height / 2, r = radius;
  const shape = new T.Shape();
  shape.moveTo(-x + r, -y);
  shape.lineTo(x - r, -y);
  shape.absarc(x-r, -y+r, r, -Math.PI/2, 0);
  shape.absarc(x-r, y-r, r, 0, Math.PI/2);
  shape.absarc(-x+r, y-r, r, Math.PI/2, Math.PI);
  shape.absarc(-x+r, -y+r, r, Math.PI, Math.PI*1.5);
  return shape;
}

function plug(typeC: boolean) {
  const group = new T.Group();
  const metal = new T.MeshStandardMaterial({color: 0xd6dce5, metalness: .92, roughness: .29});
  const housing = new T.MeshStandardMaterial({color: typeC ? 0xbfc6cd : 0x384454, metalness: .38, roughness: .37});
  const rubber = new T.MeshStandardMaterial({color: typeC ? 0xcbd0d1 : 0x18212e, roughness: .62});
  const dark = new T.MeshStandardMaterial({color: 0x080d14});
  const trim = new T.MeshStandardMaterial({color: 0xff9b25, metalness: .45, roughness: .23});
  const gold = new T.MeshStandardMaterial({color: 0xffc568, metalness: .8, roughness: .25});
  const add = (geometry: T.BufferGeometry, material: T.Material, z: number, y=0, x=0) => {
    const mesh = new T.Mesh(geometry, material);
    mesh.position.set(x, y, z);
    group.add(mesh);
    return mesh;
  };
  const box = (w:number,h:number,d:number,r:number) => new RoundedBoxGeometry(w,h,d,3,r);
  const w = typeC ? 1.22 : 1.51, h = typeC ? .72 : .86;
  add(box(w,h,1.96,.19),housing,-1);
  add(box(w+.005,h+.005,.085,.04),trim,-.32);
  add(box(w-.045,h-.045,.07,.035),rubber,-.21);
  add(box(w-.23,h-.22,.09,.04),dark,-.04);
  const cylinder = (r:number,d:number) => new T.CylinderGeometry(r,r,d,40).rotateX(Math.PI/2);
  add(cylinder(.26,.82),rubber,-2.28);
  for(let i=0;i<5;i++) add(cylinder(.28,.07),housing,-2.04-i*.135);
  const curve = new T.CatmullRomCurve3([
    new T.Vector3(0,0,-2.62), new T.Vector3(0,0,-3.1),
    new T.Vector3(.08,-.12,-3.8), new T.Vector3(.6,-.68,-5.3),new T.Vector3(1,-1,-8)
  ]);
  add(new T.TubeGeometry(curve,48,.155,24,false),rubber,0);

  const length = typeC ? .86 : 1.12;
  const shell = profile(typeC ? .99 : 1.25,typeC ? .36 : .49,typeC ? .179 : .048);
  shell.holes.push(profile(typeC ? .89 : 1.16,typeC ? .26 : .40,typeC ? .129 : .02));
  add(new T.ExtrudeGeometry(shell,{depth:length,bevelSize:.007,bevelThickness:.007,bevelSegments:2}),metal,0);
  add(box(typeC ? .85 : 1.15,typeC ? .25 : .39,.12,.04),dark,.14);
  if(typeC){
    for(const side of [-1,1]){
      add(box(.68,.04,.68,.012),dark,.51,side*.111);
      for(let i=0;i<12;i++) add(box(.027,.01,.34,.004),gold,.6,side*.087,(i-5.5)*.052);
    }
  }else{
    const blue = new T.MeshStandardMaterial({color:0x1167ae});
    add(box(1.14,.15,1.04,.016),blue,.54,.119);
    for(let i=0;i<4;i++) add(box(.12,.012,.64,.004),gold,.69,.04,(i-1.5)*.24);
    for(const side of [-1,1]){
      add(box(.218,.01,.24,.005),dark,.68,.252,side*.32);
      add(box(.19,.008,.21,.004),blue,.68,.26,side*.32);
    }
  }
  return group;
}

export function mountScene(canvas: HTMLCanvasElement, state: {current: {busy:boolean; paused:boolean}}) {
  const renderer = new T.WebGLRenderer({canvas,alpha:true,antialias:true});
  renderer.setPixelRatio(Math.min(devicePixelRatio,2));
  const scene = new T.Scene();
  const pmrem = new T.PMREMGenerator(renderer);
  const room = new RoomEnvironment();
  const env = pmrem.fromScene(room,.04);
  scene.environment = env.texture;
  room.dispose();
  pmrem.dispose();
  const camera = new T.OrthographicCamera(-5.25,5.25,2.5,-2.5,.1,60);
  camera.position.z = 15;
  const key = new T.DirectionalLight(0xfff5df,1.12);
  key.position.set(-2,6,4);
  const rim = new T.DirectionalLight(0x87dbff,1.8);
  rim.position.set(1,3,-4);
  const glow = new T.PointLight(0xff942d,2,6);
  glow.position.z = 1;
  const ends = [plug(true),plug(false)];
  scene.add(key,rim,glow,...ends);

  const reduced = matchMedia("(prefers-reduced-motion: reduce)");
  let px=0, py=0, time=0, last=0, frame=0, visible=true, approach=0;
  function draw(now:number) {
    frame=0;
    const moving = !reduced.matches && !state.current.paused;
    if(moving && visible) frame=requestAnimationFrame(draw);
    if(moving && visible && now-last<32) return;
    const dt = Math.min((now-last)/1000,.05);
    last=now;
    if(moving) time+=dt;
    approach += ((state.current.busy ? 1 : 0)-approach)*Math.min(1,dt*6);
    ends.forEach((end,index)=>{
      const side = index ? 1 : -1;
      const wave = Math.sin(time*1.35+index*2);
      end.position.set(side*(2.24-.39*approach),wave*.17-side*.22,0);
      end.rotation.set(.48+wave*.105+py*.16,-side*(.96+Math.cos(time)*.1)+px*.22,
        -side*.27+Math.sin(time*1.1)*.14+px*.12,"ZYX");
    });
    glow.intensity = 2+approach*(4+2*Math.sin(6*time));
    renderer.render(scene,camera);
  }
  function refresh(){
    cancelAnimationFrame(frame);
    last=0;
    frame=requestAnimationFrame(draw);
  }
  const resize = new ResizeObserver(()=>{
    const {clientWidth:w,clientHeight:h}=canvas;
    if(!w || !h) return;
    renderer.setSize(w,h,false);
    camera.top=camera.right*h/w;
    camera.bottom=-camera.top;
    camera.updateProjectionMatrix();
    refresh();
  });
  const observer = new IntersectionObserver(([entry])=>{visible=entry.isIntersecting; refresh();});
  function pointer(event:PointerEvent){
    if(reduced.matches || state.current.paused) return;
    const rect=canvas.getBoundingClientRect();
    px=(event.clientX-rect.left)/rect.width-.5;
    py=(event.clientY-rect.top)/rect.height-.5;
  }
  resize.observe(canvas);
  observer.observe(canvas);
  canvas.addEventListener("pointermove",pointer);
  reduced.addEventListener("change",refresh);
  function dispose(){
    cancelAnimationFrame(frame);
    resize.disconnect();
    observer.disconnect();
    reduced.removeEventListener("change",refresh);
    canvas.removeEventListener("pointermove",pointer);
    scene.traverse(obj=>{
      if(obj instanceof T.Mesh){obj.geometry.dispose();obj.material.dispose();}
    });
    env.dispose();
    renderer.dispose();
  }
  return { dispose, refresh };
}
