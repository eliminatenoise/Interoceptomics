import { bindStudyCamera } from '../study-camera.mjs';
import { contactOnAtlas, decodeForearm, forearmPainter } from './forearm-renderer.mjs';

const source = new URL('./forearm.json',import.meta.url);
const sourceDigest = 'f9b8340494b41e2d6de78c4b6dea9cd38c36e9887aab16c6445c1a090cebbeb5';
const sites = {
  radial: ['FJ1490','FJ1489'],
  fingers: ['FJ1492'],
  ulnar: ['FJ1472','FJ1517'],
};
const defaultSite = 'fingers';
const boneIds = {radius:'FJ3349',ulna:'FJ3391'};
const probe = {id:'example-probe',kind:'probe',name:'Illustrative surface probe'};

async function loadReference() {
  const response = await fetch(source);
  if (!response.ok) throw Error('The reference forearm could not be loaded.');
  const bytes = await response.arrayBuffer();
  const sha = await crypto.subtle.digest('SHA-256',bytes);
  const actual = Array.from(new Uint8Array(sha),x=>x.toString(16).padStart(2,'0')).join('');
  if (actual!==sourceDigest) throw Error('The reference forearm does not match this edition.');
  return decodeForearm(JSON.parse(new TextDecoder().decode(bytes)));
}

export function mountForearm(panel,onSelection) {
  const canvas=panel.querySelector('#forearm-canvas');
  const overlay=panel.querySelector('#forearm-probe');
  const controls=panel.querySelectorAll('button[data-study-site]');
  const forceView=panel.querySelector('#forearm-force');
  const structureView=panel.querySelector('#picked-structure');
  const regionView=panel.querySelector('#probe-region');
  const message=panel.querySelector('#forearm-status');
  const layer=panel.querySelector('#forearm-bones');
  let site=defaultSite,force=0;
  let painter=null, contacts={}, model, camera, renderFrame=0;
  let yaw=Math.PI+.51,pitch=.2,bonesOnly=false;
  let inspected=null;
  let context, visibleProbe=null, labelPoint=null;
  const visibility=panel.querySelector('#landmark-visibility');
  const landmarks=panel.querySelectorAll('[data-landmark]');

  function mark(point,text) {
    if (!point) return;
    const density=canvas.width/canvas.clientWidth;
    const [x,y]=point;
    context.save();
    context.scale(density,density);
    const cx=x/density,cy=y/density,w=overlay.width/density,h=overlay.height/density;
    context.font='600 13px system-ui, sans-serif';
    const width=context.measureText(text).width+12;
    // Keep the caption off the visible anatomy when there is room on either side.
    let best=Infinity,left,top;
    for(const side of [cx+20,cx-width-20]) for(const above of [cy-32,cy+12]) {
      const x=Math.max(3,Math.min(w-width-3,side));
      const y=Math.max(3,Math.min(h-25,above));
      let covered=0;
      for(let v=y+2;v<y+22;v+=4) for(let u=x+2;u<x+width;u+=4) {
        if(painter.at(u*density,v*density)?.mesh) covered++;
      }
      if(covered<best){best=covered;left=x;top=y;}
    }
    const edge=cx<left?left:left+width;
    context.strokeStyle='#f5fff9';context.lineWidth=1.5;
    context.beginPath();context.moveTo(cx,cy);context.lineTo(edge,top+11);context.stroke();
    context.fillStyle='#152827';context.fillRect(left,top,width,22);
    context.fillStyle='#fff';context.textAlign='left';context.textBaseline='middle';
    context.fillText(text,left+6,top+11);
    context.beginPath();context.arc(cx,cy,3.3,0,Math.PI*2);context.stroke();
    context.restore();
  }

  function indicator() {
    if (!painter||!context||!panel.dataset.camera) return;
    if (overlay.width!==canvas.width||overlay.height!==canvas.height) {
      overlay.width=canvas.width;overlay.height=canvas.height;
    }
    const [w,h]=[overlay.width,overlay.height];
    context.clearRect(0,0,w,h);
    const pos=contacts[site];
    const a=painter.project(pos);
    const b=painter.project([pos[0],pos[1],pos[2]+27*model.dorsal]);
    const inView=painter.at(a[0],a[1]);
    const visible=!bonesOnly&&Boolean(inView)&&a[2]>=inView.depth-1.7*painter.scale()&&b[2]>=a[2];
    panel.dataset.contactVisible=String(visible);
    visibleProbe=null;
    const hidden=(inspected===probe && !visible) ||
      (inspected && Object.values(boneIds).includes(inspected.id) && !labelPoint);
    visibility.hidden=!hidden;
    if(hidden) visibility.textContent=inspected===probe?'The probe is out of sight. Show probe returns to the contact.':
      inspected.name+' is out of sight. Use its Show button to expose it.';
    if (!visible) {mark(labelPoint,inspected?.name);return;}
    const density=canvas.width/Math.max(1,canvas.clientWidth);
    const brightness=Math.max(0,Math.min(1,force/3));
    const offsetX=b[0]-a[0],offsetY=b[1]-a[1],length=Math.hypot(offsetX,offsetY);
    const radius=Math.max(2.5*density,painter.scale()*2.5);
    visibleProbe={a,b,radius};
    // A warmer rim marks higher pooled force. The illustrated contact stays fixed.
    const glow=context.createRadialGradient(a[0],a[1],radius*.3,a[0],a[1],radius*(2+brightness*2.3));
    glow.addColorStop(0,'rgba(255,206,139,'+(.15+.56*brightness)+')');
    glow.addColorStop(1,'rgba(255,151,48,0)');
    context.fillStyle=glow;
    context.fillRect(0,0,w,h);
    if (length>radius*.8) {
      const sx=-offsetY/length,sy=offsetX/length;
      const light=context.createLinearGradient(
        a[0]-sx*radius,a[1]-sy*radius,a[0]+sx*radius,a[1]+sy*radius);
      light.addColorStop(0,'#304146');
      light.addColorStop(.22,'#b3c3bf');
      light.addColorStop(.48,'#f4ead5');
      light.addColorStop(.74,'#6c7d7b');
      light.addColorStop(1,'#17292c');
      context.fillStyle=light;
      context.beginPath();
      context.moveTo(a[0]-sx*radius,a[1]-sy*radius);
      context.lineTo(b[0]-sx*radius,b[1]-sy*radius);
      context.lineTo(b[0]+sx*radius,b[1]+sy*radius);
      context.lineTo(a[0]+sx*radius,a[1]+sy*radius);
      context.closePath();context.fill();
    }
    context.lineWidth=(1.65+brightness)*density;
    context.strokeStyle=brightness>.12?'#ffe0aa':'#c6bbab';
    context.beginPath();
    context.arc(a[0],a[1],radius,0,2*Math.PI);context.stroke();
    if(inspected===probe) mark(b,'Example probe');
    else mark(labelPoint,inspected?.name);
  }

  function draw() {
    if (!painter||renderFrame) return;
    renderFrame=requestAnimationFrame(()=>{
      renderFrame=0;
      painter.draw(yaw,pitch,camera,sites[site],bonesOnly,inspected?.id);
      labelPoint=inspected && Object.values(boneIds).includes(inspected.id)?painter.visiblePoint(inspected):null;
      panel.dataset.camera=[yaw,pitch,camera.x,camera.y,camera.zoom]
        .map(v=>v.toFixed(5)).join(',');
      indicator();
    });
  }

  function inspect(mesh) {
    inspected=mesh;
    panel.dataset.inspected=mesh?.id||'';
    structureView.value=mesh?.name||structureView.defaultValue;
    for(const control of landmarks) {
      const id=boneIds[control.dataset.landmark]||probe.id;
      control.setAttribute('aria-pressed',String(mesh?.id===id));
    }
    draw();
  }

  function select(next,emit=false) {
    site=Object.hasOwn(sites,next)?next:defaultSite;
    panel.dataset.site=site;
    for (const button of controls)
      button.setAttribute('aria-pressed',String(button.dataset.studySite===site));
    regionView.value=panel.querySelector('[data-study-site="'+site+'"]').dataset.structure;
    draw();
    if (emit) onSelection(site);
  }

  function pick(x,y) {
    const px=x*canvas.width/canvas.clientWidth,py=y*canvas.height/canvas.clientHeight;
    if (visibleProbe) {
      const {a,b,radius}=visibleProbe;
      const dx=b[0]-a[0],dy=b[1]-a[1],len=dx*dx+dy*dy;
      const t=len?Math.max(0,Math.min(1,((px-a[0])*dx+(py-a[1])*dy)/len)):0;
      if (Math.hypot(px-a[0]-t*dx,py-a[1]-t*dy)<=radius+1) {
        inspect(probe);return;
      }
    }
    const mesh=painter.at(px,py)?.mesh||null;
    inspect(mesh);
  }

  function setReading(bin,newtons) {
    force=newtons;
    panel.dataset.bin=String(bin);
    panel.dataset.force=String(force);
    forceView.value=force.toFixed(3)+' N';
    indicator();
  }
  controls.forEach(button=>button.addEventListener('click',()=>select(button.dataset.studySite,true)));
  for (const control of landmarks) control.addEventListener('click',()=>{
    const id=boneIds[control.dataset.landmark];
    bonesOnly=Boolean(id);
    layer.setAttribute('aria-pressed',String(bonesOnly));
    camera.reset();
    if(!id) yaw=model.dorsal<0?Math.PI:0;
    inspect(id?model.meshes.find(mesh=>mesh.id===id):probe);
  });
  layer.addEventListener('click',()=>{
    bonesOnly=!bonesOnly;
    layer.setAttribute('aria-pressed',String(bonesOnly));
    if (bonesOnly&&(inspected?.kind==='muscle'||inspected===probe)) inspect(null);
    else draw();
  });
  inspect(null);
  select(site);
  loadReference().then(value=>{
    model=value;
    contacts=Object.fromEntries(Object.entries(sites).map(([key,ids])=>
      [key,contactOnAtlas(model.meshes,model,ids)]));
    painter=forearmPainter(canvas,model);
    context=overlay.getContext('2d');
    const startYaw=model.dorsal<0?Math.PI+.51:.51;
    yaw=startYaw;
    camera=bindStudyCamera(canvas,{
      rotate(dx,dy){yaw+=dx;pitch=Math.max(-1.44,Math.min(1.44,pitch+dy));},
      rotateDrag(dx,dy){yaw+=dx*.009;pitch=Math.max(-1.44,Math.min(1.44,pitch+dy*.009));},
      resetView(){yaw=startYaw;pitch=.2;},
      draw,
      pick,
    });
    canvas.addEventListener('keydown',event=>{
      if (event.key!=='Enter'||event.altKey||event.ctrlKey||event.metaKey) return;
      event.preventDefault();
      pick(canvas.clientWidth/2,canvas.clientHeight/2);
    });
    panel.dataset.meshes=String(model.meshes.length);
    panel.dataset.source=sourceDigest;
    panel.dataset.model='ready';
    layer.disabled=false;
    for(const control of landmarks) control.disabled=false;
    message.hidden=true;
    new ResizeObserver(draw).observe(canvas);
    draw();
  }).catch(()=>{
    panel.dataset.model='unavailable';
    message.textContent='The reference forearm did not load. The recording below is available.';
  });
  return {get site(){return site;},select,setReading};
}
