import {bindStudyCamera} from '../study-camera.mjs';
export function cameraRig(canvas, selectView) {
  const ctx=canvas.getContext('2d');
  let rig=null,active=0,yaw=-.52,pitch=-.37;
  let available=[],targets=[];
  function draw(){
    if(!rig||!canvas.clientWidth||!ctx)return;
    targets=[];
    const w=canvas.clientWidth,h=canvas.clientHeight,ratio=Math.min(2,devicePixelRatio||1);
    if(canvas.width!==Math.round(w*ratio)||canvas.height!==Math.round(h*ratio)){canvas.width=Math.round(w*ratio);canvas.height=Math.round(h*ratio);}
    ctx.setTransform(ratio,0,0,ratio,0,0);ctx.fillStyle='#122730';ctx.fillRect(0,0,w,h);
    const points=[...rig.pad,...rig.cameras.flatMap(c=>[c.origin,...c.cone])];
    const lo=[0,1,2].map(k=>Math.min(...points.map(p=>p[k]))),hi=[0,1,2].map(k=>Math.max(...points.map(p=>p[k])));
    const centre=lo.map((v,i)=>(v+hi[i])/2),span=Math.max(.01,Math.hypot(...hi.map((v,i)=>v-lo[i])));
    const scale=Math.min(w-60,h-45)/span*camera.zoom;
    function xy(p){
      const [x,y,z]=p.map((v,i)=>v-centre[i]);const u=Math.cos(yaw)*x+Math.sin(yaw)*z,v=-Math.sin(yaw)*x+Math.cos(yaw)*z;
      return [w*(.5+camera.x)+u*scale,h*(.5+camera.y)-(Math.cos(pitch)*y-Math.sin(pitch)*v)*scale];
    }
    function line(p,q,col,width=1){ctx.beginPath();ctx.moveTo(...xy(p));ctx.lineTo(...xy(q));ctx.strokeStyle=col;ctx.lineWidth=width;ctx.stroke();}
    const activeCamera=rig.cameras.find(c=>c.id===active);
    ctx.setLineDash([3,5]);for(const p of rig.pad)line(activeCamera.origin,p,'#69868b');ctx.setLineDash([]);
    ctx.beginPath();rig.pad.forEach((p,i)=>ctx[i?'lineTo':'moveTo'](...xy(p)));ctx.closePath();ctx.fillStyle='#77b9ab';ctx.fill();ctx.strokeStyle='#b5e5d8';ctx.stroke();
    for(const c of rig.cameras){
      const color=c.id===active?'#ffd283':c.id===3?'#f29c57':'#81b7dc';
      for(let i=0;i<4;i++){line(c.origin,c.cone[i],color);line(c.cone[i],c.cone[(i+1)%4],color,1.2);}
      const [x,y]=xy(c.origin);ctx.beginPath();ctx.arc(x,y,c.id===active?4.5:3,0,2*Math.PI);ctx.fillStyle=color;ctx.fill();
      ctx.font='600 13px system-ui,sans-serif';
      const label='Camera '+c.id;
      const labelX=Math.max(2,Math.min(w-65,x+6)),labelY=Math.max(15,Math.min(h-4,y-5));
      ctx.fillText(label,labelX,labelY);
      targets.push({id:c.id,x,y,labelX,labelY,width:ctx.measureText(label).width});
    }
    canvas.dataset.camera=String(active);
  }
  function viewAt(x,y){
    const label=targets.findLast(target=>x>=target.labelX && x<=target.labelX+target.width &&
      y>=target.labelY-13 && y<=target.labelY+2);
    if(label)return available.includes(label.id)?label.id:null;
    let closest=null,distance=Infinity;
    for(const target of targets){
      const offset=Math.hypot(x-target.x,y-target.y);
      if(offset<=12&&offset<distance){closest=target.id;distance=offset;}
    }
    return available.includes(closest)?closest:null;
  }
  const camera=bindStudyCamera(canvas,{
    rotate(x,y){yaw+=x;pitch=Math.max(-1.45,Math.min(1.45,pitch+-1*y));},
    rotateDrag(x,y){yaw+=x*0.011;pitch=Math.max(-1.45,Math.min(1.45,pitch+0.011*y));},
    resetView(){yaw=-.52;pitch=-.37;},
    draw,
    pick(x,y){
      const view=viewAt(x,y);
      if(view!==null&&view!==active)selectView(view);
    }
  });
  canvas.addEventListener('pointermove',event=>{
    const rect=canvas.getBoundingClientRect();
    const view=event.buttons||event.pointerType==='touch'?null:viewAt(event.clientX-rect.left,event.clientY-rect.top);
    canvas.style.cursor=view===null?'':'pointer';
  });
  const observer=new ResizeObserver(draw);observer.observe(canvas);
  return {set(data,view,views){rig=data;active=view;available=views;draw();},dispose(){observer.disconnect();}};
}
