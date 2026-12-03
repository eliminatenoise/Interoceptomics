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
    g.fillStyle=g.strokeStyle=selection?item.color:'#fff7dd';
    for(const part of item.parts)trace(g,part);
  }
  // Transparent scene pixels retain zero alpha even within an enlarged limb segment.
  g.globalCompositeOperation='destination-in';
  g.drawImage(source,0,0,w,h);
  g.globalCompositeOperation='source-over';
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
    if(force || active!==current?.key){
      active=current?.key;
      paint(picked,source,current?[current]:[],true);
      const detail=current?`${current.name}. ${current.detail}`:'Point to a part or choose its label.';
      if(description.textContent!==detail)description.textContent=detail;
      marker.hidden=!current;
      if(current)marker.textContent=current.name;
    }
    if(current){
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
    let best=null, nearest=Infinity;
    const slop=e.pointerType==='touch'?10:4;
    for(const r of regions){
      for(const part of r.parts){
        const d=distance(x,y,part.points);
        if(d<=part.radius+slop && d<nearest){nearest=d;best=r.key;}
      }
    }
    return best;
  }
  function choose(key) {
    locked=locked===key?null:key;over=null;renderSelection();
  }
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
        return b;
      }));
      buttons=signature;
    }
    paint(light,source,regions,false);renderSelection(true);
  };
}
