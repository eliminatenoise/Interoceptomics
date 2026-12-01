import {bindStudyCamera} from '../study-camera.mjs';
export function cameraRig(canvas) {
  const ctx=canvas.getContext('2d');
  let rig=null,active=0,yaw=-.52,pitch=-.37;
  function draw(){
    if(!rig||!canvas.clientWidth||!ctx)return;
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
      ctx.font='600 13px system-ui,sans-serif';ctx.fillText('Camera '+c.id,Math.max(2,Math.min(w-65,x+6)),Math.max(15,Math.min(h-4,y-5)));
    }
    canvas.dataset.camera=String(active);
  }
  const camera=bindStudyCamera(canvas,{
    rotate(x,y){yaw+=x;pitch=Math.max(-1.45,Math.min(1.45,pitch+-1*y));},
    rotateDrag(x,y){yaw+=x*0.011;pitch=Math.max(-1.45,Math.min(1.45,pitch+0.011*y));},
    resetView(){yaw=-.52;pitch=-.37;},
    draw(){draw();}
  });
  const observer=new ResizeObserver(draw);observer.observe(canvas);
  return {set(data,view){rig=data;active=view;draw();},dispose(){observer.disconnect();}};
}
