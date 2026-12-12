// The source canvas holds the current pose and camera. The separate light layer
// samples that render once per view change and only covers model parts.
const clamp = (n,low,high)=>Math.min(high,Math.max(low,n));
function distance(x,y,points) {
  let shortest=Infinity;
  for(let i=0;i<points.length;i++){
    const [a,b]=points[Math.max(0,i-1)],[c,d]=points[i];
    const dx=c-a,dy=d-b;
    const t=clamp(((x-a)*dx+(y-b)*dy)/(dx*dx+dy*dy||1),0,1);
    shortest=Math.min(shortest,Math.hypot(x-a-t*dx,y-b-t*dy));
  }
  return shortest;
}
function trace(ctx,part) {
  const {points,radius}=part;
  ctx.beginPath();
  if(points.length===1){
    ctx.arc(...points[0],radius,0,2*Math.PI);ctx.fill();
  }else{
    ctx.lineWidth=2*radius;ctx.lineCap='round';ctx.lineJoin='round';
    points.forEach(([x,y],i)=>i?ctx.lineTo(x,y):ctx.moveTo(x,y));ctx.stroke();
  }
}
function paint(layer,source,items,selection) {
  if(layer.width!==source.width)layer.width=source.width;
  if(layer.height!==source.height)layer.height=source.height;
  const g=layer.getContext('2d');
  if(!g)return;
  const w=source.clientWidth,h=source.clientHeight;
  if(!w||!h)return;
  g.setTransform(layer.width/w,0,0,layer.height/h,0,0);
  g.clearRect(0,0,w,h);
  g.globalCompositeOperation='source-over';
  for(const item of items){
    g.fillStyle=g.strokeStyle=selection?(item.inspectColor||item.color):'#fff7dd';
    for(const part of item.parts)trace(g,part);
  }
  if(!items.length)return;
  // Transparent scene pixels retain zero alpha even within an enlarged limb segment.
  g.globalCompositeOperation='destination-in';
  g.drawImage(source,0,0,w,h);
  g.globalCompositeOperation='source-over';
}

// Surface parts have a shared depth map in display order. Honour a visible
// hand or foot even when its projected joint is closer to a different segment.
function visiblePart(mesh,x,y,slop){
  const {w,h}=mesh, ids=mesh.read();
  if(x>=0&&x<w&&y>=0&&y<h){
    const id=ids[Math.floor(y)*w+Math.floor(x)];
    if(id)return id;
  }
  let best=slop*slop+1,id=0;
  for(let j=Math.max(0,Math.floor(y-slop));j<=Math.min(h-1,y+slop);j++){
    for(let i=Math.max(0,Math.floor(x-slop));i<=Math.min(w-1,x+slop);i++){
      const d=(i+.5-x)**2+(j+.5-y)**2;
      if(d<best && ids[j*w+i]){id=ids[j*w+i];best=d;}
    }
  }
  return id;
}

// Follow the closest visible point to the named joint. Place the caption in
// the nearer free margin. A hidden part keeps its button and description.
function reveal(layer,marker,item){
  const {mesh,partId}=item,{w,h}=mesh, ids=mesh.read();
  const lead=item.parts[0].points, [cx,cy]=lead[Math.floor(lead.length/2)];
  const g=layer.getContext('2d');
  // Trace horizontal spans of the visible part. Collect the body's margins
  // in the same pass to keep even a wrapped caption off the figure.
  const path=new Path2D(),left=new Int32Array(h).fill(w),right=new Int32Array(h).fill(-1);
  let best=Infinity,ax,ay;
  for(let y=0;y<h;y++){
    let start=-1;
    for(let x=0;x<w;x++){
      const id=ids[y*w+x];
      if(id){
        left[y]=Math.min(left[y],x);
        right[y]=x;
      }
      if(id===partId){
        if(start<0)start=x;
        const d=(x-cx)**2+(y-cy)**2;
        if(d<best){ax=x;ay=y;best=d;}
      }else if(start>=0){
        path.rect(start,y,x-start,1);
        start=-1;
      }
    }
    if(start>=0)path.rect(start,y,w-start,1);
  }
  if(!Number.isFinite(best)){marker.hidden=true;return;}
  g.setTransform(layer.width/w,0,0,layer.height/h,0,0);
  // Keep the movement colour visible when the same limb is inspected.
  g.strokeStyle=g.fillStyle=item.inspectColor;
  g.globalAlpha=.34;g.fill(path);g.globalAlpha=1;
  marker.style.transform='none';
  marker.style.left='0px';
  marker.style.maxWidth='32%';
  const labelW=marker.offsetWidth,labelH=marker.offsetHeight;
  const center=Math.round(clamp(ay-labelH/2,4,h-labelH-4));
  for(let delta=0;delta<h;delta+=4){
    for(const y of [center-delta,center+delta]){
      if(y<4||y+labelH>h-4)continue;
      let l=ax,r=ax;
      for(let j=y-3;j<y+labelH+3;j++){
        l=Math.min(l,left[j]);r=Math.max(r,right[j]);
      }
      const roomLeft=l-4-labelW,roomRight=w-4-r-labelW;
      if(Math.max(roomLeft,roomRight)<5)continue;
      const onLeft=roomRight<5 || (roomLeft>=5 && ax-l<r-ax);
      const x=onLeft?l-Math.min(18,roomLeft)-labelW:r+Math.min(18,roomRight);
      marker.style.left=x+'px';marker.style.top=y+'px';
      g.lineWidth=1.5;g.beginPath();g.moveTo(onLeft?x+labelW:x,y+labelH/2);g.lineTo(ax,ay);g.stroke();
      g.beginPath();g.arc(ax,ay,3,0,2*Math.PI);g.fill();
      return;
    }
  }
  // A close crop may fill the canvas. Its label and detail stay below.
  marker.hidden=true;
}

export function bindInspection(source) {
  const frame=source.parentElement;
  // Internal paint surfaces do not become extra scene controls or accessible canvases.
  function surface(id){
    const host=document.getElementById(id),pixels=document.createElement('canvas');
    pixels.style.cssText='width:100%;height:100%;display:block';
    host.attachShadow({mode:'closed'}).append(pixels);
    return pixels;
  }
  const light=surface('scene-light'),picked=surface('scene-highlight');
  const controls=document.querySelector('#scene-regions');
  const description=document.querySelector('#region-detail');
  const marker=document.querySelector('#region-marker');
  const pointers=new Map();
  let regions=[],stage,buttons='',locked=null,over=null,active=null,drag=false;
  function renderSelection(force=false) {
    const current=regions.find(r=>r.key===(over||locked));
    const changed=force || active!==current?.key;
    if(changed){
      active=current?.key;
      paint(picked,source,current&&!current.mesh?[current]:[],true);
      let detail='Point to a part or choose its label.';
      if(current){
        const name=current.inspectColor?'You’re inspecting the '+current.name.toLowerCase():current.name;
        detail=name+'. '+current.detail;
      }
      if(description.textContent!==detail)description.textContent=detail;
      marker.hidden=!current;
      if(current)marker.textContent=current.name;
      frame.style.setProperty('--inspection',current?.inspectColor||'');
    }
    if(current?.mesh){
      if(changed)reveal(picked,marker,current);
    }else if(current){
      marker.style.transform='';marker.style.maxWidth='';
      const part=current.parts[0];
      const [x,y]=part.points[Math.floor(part.points.length/2)];
      marker.style.left=clamp(x/source.clientWidth*100,12,88)+'%';
      marker.style.top=clamp(y/source.clientHeight*100,16,95)+'%';
    }
    for(const b of controls.children){
      b.setAttribute('aria-pressed',String(b.dataset.key===locked));
      b.classList.toggle('targeted',b.dataset.key===active);
    }
    frame.classList.toggle('has-region',Boolean(current));
  }
  function inspect(e) {
    const rect=source.getBoundingClientRect(),x=e.clientX-rect.left,y=e.clientY-rect.top;
    let best=null, nearest=Infinity, inside=false;
    const slop=e.pointerType==='touch'?10:4;
    for(const r of regions){
      if(r.mesh)continue;
      for(const part of r.parts){
        const d=distance(x,y,part.points);
        if(d<=part.radius+slop && d<nearest){nearest=d;best=r.key;inside=d<=part.radius;}
      }
    }
    const mesh=regions[0]?.mesh;
    if(!mesh || inside)return best;
    // The drawn cue wins where it covers the figure. Its enlarged tap target
    // must not steal an adjacent hand.
    const part=visiblePart(mesh,x,y,best?0:slop);
    return regions.find(r=>r.partId===part)?.key??best;
  }
  function choose(key) {
    locked=locked===key?null:key;over=null;renderSelection();
  }
  // After a camera drag, a touchscreen may deliver a tap without a click.
  // Consume only a short, stationary, single-finger tap on a figure label.
  // Other gestures and keyboard activation use the browser's normal behavior.
  let tap;
  controls.addEventListener('touchstart',e=>{
    const b=e.target.closest('button');
    tap=null;
    if(!source.dataset.performer||!b||e.touches.length!==1)return;
    const {clientX,clientY,identifier}=e.touches[0];
    tap={b,clientX,clientY,identifier,time:e.timeStamp};
  },{passive:true});
  controls.addEventListener('touchmove',e=>{
    if(!tap)return;
    const t=e.touches[0];
    if(e.touches.length!==1||Math.hypot(t.clientX-tap.clientX,t.clientY-tap.clientY)>10)tap=null;
  },{passive:true});
  controls.addEventListener('touchcancel',()=>{tap=null;},{passive:true});
  controls.addEventListener('touchend',e=>{
    const start=tap;
    tap=null;
    if(!start||!e.cancelable||e.touches.length||e.timeStamp-start.time>500)return;
    const {clientX,clientY,identifier}=e.changedTouches[0];
    if(identifier!==start.identifier||Math.hypot(clientX-start.clientX,clientY-start.clientY)>10)return;
    if(!start.b.contains(document.elementFromPoint(clientX,clientY)))return;
    e.preventDefault();
    choose(start.b.dataset.key);
  },{passive:false});
  controls.addEventListener('click',e=>{
    const b=e.target.closest('button');
    if(b&&controls.contains(b))choose(b.dataset.key);
  });
  for(const event of ['focusin','pointerover'])controls.addEventListener(event,e=>{
    if(e.pointerType==='touch')return;
    const b=e.target.closest('button');if(b){over=b.dataset.key;renderSelection();}
  });
  for(const event of ['focusout','pointerout'])controls.addEventListener(event,()=>{over=null;renderSelection();});
  source.addEventListener('pointerdown',e=>{
    pointers.set(e.pointerId,[e.clientX,e.clientY]);
    if(pointers.size>1||e.button!==0)drag=true;
  });
  source.addEventListener('pointermove',e=>{
    const origin=pointers.get(e.pointerId);
    if(origin&&Math.hypot(e.clientX-origin[0],e.clientY-origin[1])>4)drag=true;
    over=origin||e.pointerType==='touch'?null:inspect(e);
    renderSelection();
  });
  source.addEventListener('pointerleave',()=>{over=null;renderSelection();});
  source.addEventListener('pointerup',e=>{
    const origin=pointers.get(e.pointerId);
    if(origin&&!drag&&Math.hypot(e.clientX-origin[0],e.clientY-origin[1])<=4)choose(inspect(e));
    pointers.delete(e.pointerId);if(!pointers.size)drag=false;
  });
  for(const event of ['pointercancel','lostpointercapture'])source.addEventListener(event,e=>{
    pointers.delete(e.pointerId);if(!pointers.size)drag=false;
  });
  const visibility=()=>frame.classList.toggle('light-visible',frame.dataset.onscreen==='yes'&&!document.hidden);
  new IntersectionObserver(entries=>{
    frame.dataset.onscreen=entries[0].isIntersecting?'yes':'no';visibility();
  }).observe(frame);
  document.addEventListener('visibilitychange',visibility);
  return (id,items)=>{
    if(!items.length)return;
    if(id!==stage){locked=over=null;stage=id;}
    regions=items;
    if(!regions.some(r=>r.key===locked))locked=null;
    const signature=JSON.stringify(regions.map(r=>[r.key,r.name,r.color]));
    if(buttons!==signature){
      controls.replaceChildren(...regions.map(r=>{
        const b=document.createElement('button');
        b.type='button';b.dataset.key=r.key;b.textContent=r.name;
        b.style.setProperty('--part-colour',r.color);
        if(r.inspectColor)b.style.setProperty('--inspection',r.inspectColor);
        return b;
      }));
      buttons=signature;
    }
    paint(light,source,regions,false);renderSelection(true);
  };
}
