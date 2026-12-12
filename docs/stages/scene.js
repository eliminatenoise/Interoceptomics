let paintPerformer;
let performerModule;
function requestPerformer(canvas) {
  if(!performerModule){
    performerModule=import('./figure/performer.js').then(module=>{
      paintPerformer=module.paintPerformer;
    }).catch(()=>{paintPerformer=()=>false;});
  }
  if(!canvas.dataset.performerPending){
    canvas.dataset.performerPending='true';
    performerModule.then(()=>{
      delete canvas.dataset.performerPending;
      if(canvas.dataset.performer==='joints')canvas.dispatchEvent(new Event('performerready'));
    });
  }
}
// Original, unitless geometry. The drawn paths are specified here, never inferred from a recording.
const mint = '#73e9bd', amber = '#ffc878', blue = '#8bc4ff', paper = '#e0eee5';
const inspection = '#e0beff';
const models = {
  body: ['Articulated movement', [[mint,'Programmed limb'],[inspection,'Inspection label'],[paper,'Linked segments']]],
  juggle: ['Hand-to-hand timing', [[mint,'Programmed limb'],[inspection,'Inspection label'],[amber,'Programmed object']]],
  box: ['Response to a cue', [[mint,'Programmed limb'],[inspection,'Inspection label'],[amber,'Screen cue']]],
  target: ['Two-hand timing', [[mint,'Programmed limb'],[inspection,'Inspection label'],[amber,'Virtual target']]],
  straight: ['Straight corridor', [[mint,'Route position'],[blue,'Entrance'],[amber,'Exit']]],
  winding: ['Winding corridor', [[mint,'Route position'],[blue,'Entrance'],[amber,'Exit']]],
  guide: ['Follow a timed reference', [[mint,'Task position'],[amber,'Guide position']]],
  compare: ['Two comparison groups', [[blue,'Reference group'],[mint,'Comparison group']]],
  mechanics: ['A constrained hinge', [[paper,'Linked segments'],[mint,'Endpoint'],[amber,'Available arc']]],
  loop: ['The sensorimotor loop', [[mint,'Motor path'],[amber,'Sensory return']]]
};
const straightPath = [[-3,0],[3,0]];
// Sample a smooth centreline for the proposed winding corridor.
const windingPath = Array.from({length: 33}, (_, i) => {
  const part = i / 32;
  return [-3 + 6 * part, 1.25 * Math.sin(2.5 * Math.PI * part - Math.PI / 2)];
});
const limbNames = {'left-arm':'Left arm','right-arm':'Right arm','left-leg':'Left leg','right-leg':'Right leg'};
function atDistance(path,t) {
  const lengths=path.slice(1).map(([x,z],i)=>Math.hypot(x-path[i][0],z-path[i][1]));
  let distance=t*lengths.reduce((a,b)=>a+b,0);
  for(let i=0;i<lengths.length;i++){
    if(distance<=lengths[i] || i===lengths.length-1){
      const f=distance/lengths[i], a=path[i], b=path[i+1];
      return [a[0]+(b[0]-a[0])*f,a[1]+(b[1]-a[1])*f];
    }
    distance-=lengths[i];
  }
}
export function sceneInfo(scene) {
  const k=scene.replace('-replay','');
  const [title,keys]=models[k];
  return {title, keys:scene.endsWith('-replay')?[...keys,[paper,'Replay position']]:keys};
}
export function showScene(canvas, step, limb, t, angle, mode, camera={}, regions=[]) {
  const {width,height}=canvas.getBoundingClientRect();
  if(!width || !height) return '';
  const dpr=Math.min(devicePixelRatio || 1,2);
  const w=Math.round(width*dpr),h=Math.round(height*dpr);
  if(canvas.width!==w || canvas.height!==h){canvas.width=w;canvas.height=h;}
  const ctx=canvas.getContext('2d');
  if(!ctx) return 'The interactive canvas is unavailable. Use the step description and evidence below.';
  ctx.setTransform(1,0,0,1,0,0);ctx.clearRect(0,0,w,h);
  ctx.setTransform(dpr,0,0,dpr,0,0);
  delete canvas.dataset.performer;
  const panX=(camera.x||0)/100,panY=(camera.y||0)/100;
  ctx.translate(width*panX,height*panY);
  const base=step.scene.replace('-replay',''), human=['body','juggle','box','target'].includes(base);
  const az=(angle+(human?-13:-22))*Math.PI/180, el=(human?.14:.44)+(camera.tilt||0)*Math.PI/180;
  const scale=Math.min(width/(human?7.8:9.4),height/(human?3.55:4.6))*(camera.zoom||100)/100;
  const lift=human?1.65:.58;
  function project([x,y,z]){
    const u=x*Math.cos(az)-z*Math.sin(az), v=x*Math.sin(az)+z*Math.cos(az);
    return [width*.5+u*scale,height*.5-((y-lift)*Math.cos(el)-v*Math.sin(el))*scale];
  }
  // Keep picking and lighting on the same projected geometry as the drawing.
  // Width is the size of the illustrated feature in world units. Small points
  // receive an enlarged touch target separately in the inspection controls.
  function region(name, color, detail, points, radius, key=name) {
    let entry=regions.find(item=>item.key===key);
    if(!entry){entry={key,name,color,detail,parts:[]};regions.push(entry);}
    entry.parts.push({points:points.map(p=>{
      const [x,y]=project(p);
      return [x+width*panX,y+height*panY];
    }),radius:Math.max(2,radius*scale)});
  }
  function stroke(points,color,weight=1,dash=[]){
    ctx.beginPath();ctx.strokeStyle=color;ctx.lineWidth=weight;ctx.setLineDash(dash);
    points.map(project).forEach(([x,y],i)=>i?ctx.lineTo(x,y):ctx.moveTo(x,y));ctx.stroke();ctx.setLineDash([]);
  }
  function face(points,color){
    ctx.beginPath();ctx.fillStyle=color;
    points.map(project).forEach(([x,y],i)=>i?ctx.lineTo(x,y):ctx.moveTo(x,y));ctx.closePath();ctx.fill();
  }
  function orb(p,rad,color){
    const [x,y]=project(p),r=Math.max(2,rad*scale);
    const g=ctx.createRadialGradient(x-r*.32,y-r*.4,r*.05,x,y,r);
    g.addColorStop(0,'#f1fff2');g.addColorStop(.38,color);g.addColorStop(1,color+'96');
    ctx.fillStyle=g;ctx.beginPath();ctx.arc(x,y,r,0,2*Math.PI);ctx.fill();
  }
  function label(p,text,color=paper){
    const [x,y]=project(p);ctx.fillStyle=color;ctx.font='600 '+(width<480?10:12)+'px system-ui, sans-serif';ctx.textAlign='center';ctx.fillText(text,x,y);
  }
  function circle(x,y,z,r,color){
    stroke(Array.from({length:41},(_,i)=>[x+r*Math.cos(i*Math.PI/20),y,z+r*Math.sin(i*Math.PI/20)]),color,2);
  }
  for(let i=-4;i<=4;i+=.5)stroke([[i,0,-2.1],[i,0,2.1]],'#739a8c2c');
  for(let i=-2;i<=2;i+=.5)stroke([[-4,0,i],[4,0,i]],'#739a8c2c');
  ctx.lineCap='round';ctx.lineJoin='round';
  const ref=Math.max(0,mode==='delayed'?t-.2:t), pct=Math.round(t*100);
  if(base==='straight'||base==='winding'){
    const path=base==='straight'?straightPath:windingPath, halfWidth=.35;
    const offsets=path.slice(1).map(([x,z],i)=>{
      const dx=x-path[i][0],dz=z-path[i][1],len=Math.hypot(dx,dz);
      return [-dz/len,dx/len];
    });
    const rail=side=>path.map(([x,z],i)=>{
      const a=offsets[Math.max(0,i-1)],b=offsets[Math.min(i,offsets.length-1)];
      const m=side*halfWidth/(1+a[0]*b[0]+a[1]*b[1]);
      return [x+(a[0]+b[0])*m,z+(a[1]+b[1])*m];
    });
    const sides=[rail(-1),rail(1)],panes=[];
    const pt=([x,z],y)=>[x,y,z];
    for(let i=1;i<path.length;i++) {
      const [a,b]=sides;
      face([pt(a[i-1],0),pt(a[i],0),pt(b[i],0),pt(b[i-1],0)],'#546760');
      for(const side of sides){
        const p=side[i-1],q=side[i];
        face([pt(p,-.08),pt(q,-.08),pt(q,0),pt(p,0)],'#384842');
        panes.push({depth:Math.sin(az)*(p[0]+q[0])+Math.cos(az)*(p[1]+q[1]),p,q});
      }
    }
    panes.sort((a,b)=>a.depth-b.depth);
    for(const {p,q} of panes){
      face([pt(p,.02),pt(q,.02),pt(q,.25),pt(p,.25)],'#afd8dd2e');
      stroke([pt(p,.24),pt(q,.24)],'#c7e3e6a8',1.25);
    }
    for(const side of sides){
      for(let i=0;i<side.length;i++){
        if(i!==0&&i!==side.length-1&&i%8!==0)continue;
        stroke([pt(side[i],-.055),pt(side[i],.25)],'#adc8c2',1.3);
      }
    }
    stroke(path.map(([x,z])=>[x,.02,z]),'#91b5adad',1.4,[3,5]);
    for(const [p,color] of [[path[0],blue],[path.at(-1),amber]])circle(p[0],.015,p[1],.23,color);
    const [x,z]=atDistance(path,t);orb([x,.17,z],.17,mint);
    region('Route position',mint,'The dot marks the selected time on the programmed route.',[[x,.17,z]],.17);
    region('Entrance',blue,'The course begins at this ring.',[pt(path[0],.015)],.23);
    region('Exit',amber,'The course ends at this ring.',[pt(path.at(-1),.015)],.23);
    for(const side of sides){
      region('Corridor walls','#b5d7d6','The low, transparent walls follow the sides of the course.',
        side.map(p=>pt(p,.15)),.105);
    }
    if(step.scene.endsWith('-replay')&&mode!=='off'){
      const [rx,rz]=atDistance(path,ref);circle(rx,.11,rz,.25,paper);
      region('Replay position',paper,'The pale ring shows the programmed reference time.',
        Array.from({length:25},(_,i)=>[rx+.25*Math.cos(i*Math.PI/12),.11,rz+.25*Math.sin(i*Math.PI/12)]),.035);
    }
    if(step.id==='0.2')return 'The dot is '+pct+'% along the programmed corridor. Use the Camera frame slider above to follow the rat’s measured position on the W-track.';
    if(step.id==='0.4')return 'The schematic marker is '+pct+'% along the programmed winding course.';
    return 'Prescribed route '+pct+'% complete.'+(step.scene.endsWith('-replay')?' Replay '+(mode==='off'?'off.':Math.round(ref*100)+'% through the same route.'):'')+' No animal position has been recorded.';
  }
  if(human){
    const flex=Math.sin(t*Math.PI), shoulderY=2.45;
    const neck=[0,2.67,0], pelvis=[0,1.53,0];
    const ends={}, chains={};
    for(const [side,s] of [['left',1],['right',-1]]){
      for(const part of ['arm','leg']){
        const key=side+'-'+part,on=key===limb,arm=part==='arm';
        const symmetric=arm&&['juggle','target'].includes(base);
        const f=on?flex:symmetric?.48*(1+Math.sin(t*2*Math.PI+s)):0;
        const joint=arm?[s*.42,shoulderY,0]:[s*.22,1.55,0];
        const mid=arm?[s*(.59+.29*f),1.91+.2*f,.50*f]:[s*(.24+.13*f),.83+.16*f,.54*f];
        const end=arm?[s*(.65+.44*f),1.37+.78*f,.80*f]:[s*(.25+.19*f),.13+.36*f,.72*f+.1];
        chains[key]=[joint, mid, end];
        ends[key]=end;
      }
    }
    const shadow=ctx.createRadialGradient(0,0,.08,0,0,1);
    shadow.addColorStop(0,'#051411bb');shadow.addColorStop(.64,'#071b155a');shadow.addColorStop(1,'#0a1b1700');
    for(const name of ['left-leg','right-leg']){
      const sole=chains[name][2],[x,y]=project([sole[0],.005,sole[2]]);
      ctx.save();ctx.translate(x,y);ctx.scale(scale*.27,Math.max(3,scale*.11*Math.abs(Math.cos(el))));
      ctx.fillStyle=shadow;ctx.fillRect(-1,-1,2,2);ctx.restore();
    }
    if(!paintPerformer)requestPerformer(canvas);
    const painted=paintPerformer?.(ctx,chains,limb,{width,height,dpr,scale,lift,az,el,panX,panY});
    canvas.dataset.performer=painted?'surface':'joints';
    if(!painted) {
      face([[-.4,shoulderY,0],[.4,shoulderY,0],[.24,1.55,0],[-.24,1.55,0]],'#87b6aa55');
      stroke([pelvis,neck],paper,3);orb([0,2.97,0],.22,paper);
      for(const [key,chain] of Object.entries(chains)) {
        const color=key===limb?mint:'#a8c3b9';
        stroke([[0,chain[0][1],0],...chain],color,Math.max(4,scale*.09));
        chain.forEach((p,i)=>orb(p,i===2?.105:.095,color));
      }
    } else {
      circle(ends[limb][0],ends[limb][1],ends[limb][2],.12,mint);
    }
    for(const [name,chain] of Object.entries(chains)){
      region(limbNames[name],name===limb?mint:paper,
        name===limb?'This limb is selected for the programmed movement.':'The '+limbNames[limb].toLowerCase()+' follows the programmed movement.',
        chain,name.endsWith('arm')?.12:.16);
    }
    region('Torso',paper,'The torso connects the shoulder and hip joints.',[pelvis,neck],.29);
    region('Head',paper,'The head is part of the illustrated body.',[[0,2.97,0]],.21);
    if(painted){
      // Part IDs use the rig's segment order, followed by torso and head.
      const parts=['Left arm','Left leg','Right arm','Right leg','Torso','Head'];
      for(const item of regions){
        item.partId=parts.indexOf(item.name)+1;
        item.mesh=painted;
      }
    }
    if(base==='juggle'){
      const x=(t-.5)*2.2, object=[x,2.15+1.08*Math.sin(Math.PI*t),.55];orb(object,.13,amber);
      region('Programmed object',amber,'The object follows a preset hand-to-hand path.',[object],.13);
    }
    if(base==='box'||base==='target'){
      const x=base==='box'?1.55:-1.48,color=amber;
      const pts=Array.from({length:49},(_,i)=>[x+.3*Math.cos(i*Math.PI/24),2.04+.3*Math.sin(i*Math.PI/24),.75]);
      stroke(pts,color,2);
      region(base==='box'?'Screen cue':'Virtual target',amber,
        base==='box'?'The ring marks the cue for the virtual action.':'The ring marks the target for the two-hand task.',
        pts,.035);
      if(base==='target')stroke([ends[limb],[x,2.04,.75]],'#ffc87899',1,[3,5]);
    }
    for(const item of regions)item.inspectColor=inspection;
    return limbNames[limb]+' selected. The programmed pose is at '+pct+'% of the task. The sketch runs without a camera, trained model or participant recording.';
  }
  if(base==='loop'){
    const nodes=[[-2.8,.75,0],[-1.4,.75,0],[0,.75,0],[1.4,.75,0],[2.8,.75,0]];
    const names=['Brain','Spine','Peripheral','Muscle','Motion'];
    stroke(nodes,mint,3);
    const back=[[2.8,.75,0],[2.8,.25,1.4],[-2.8,.25,1.4],nodes[0]];
    stroke(back,amber,2,[5,4]);label([0,.1,1.5],'Sensory feedback',amber);
    nodes.forEach((p,i)=>{
      const caption=[p[0],p[1]+.35,p[2]];
      orb(p,.13,paper);label(caption,names[i]);
      const details=['The motor path starts here.', 'This link represents spinal signalling.',
        'This link represents the peripheral nerves.', 'This link represents the muscle.',
        'This endpoint represents the resulting movement.'];
      region(names[i],paper,details[i],[p],.14);
      region(names[i],paper,details[i],[caption],.20);
    });
    region('Motor path',mint,'The line links the motor stages in order.',nodes,.04);
    region('Sensory return',amber,'The dashed path leads from movement back toward the brain.',back,.04);
    region('Sensory return',amber,'The dashed path leads from movement back toward the brain.',[[0,.1,1.5]],.25);
    const locations=[...nodes,...back.slice(1)], dist=t*(locations.length-1);
    const n=Math.min(locations.length-2,Math.floor(dist));
    const point=locations[n].map((v,i)=>v+(locations[n+1][i]-v)*(dist-n));
    orb(point,.20,n<4?mint:amber);
    return 'The marker follows the '+(n<4?'motor path':'sensory return')+'. Its timing is invented. Each link would require its own observation.';
  }
  if(base==='compare'){
    const sample=Math.min(3,Math.floor(t*4));
    for(const [i,x0,color] of [[0,-1.65,blue],[1,1.65,mint]]){
      circle(x0,0,0,.94,color+'99');
      for(let n=0;n<4;n++){
        const x=x0+.4*(n%2?1:-1), z=n<2?-.32:.32;
        const p=[x,.36,z];stroke([[x,0,z],p],color,2);orb(p,n===sample?.22:.125,color);
        region(i?'Comparison group':'Reference group',color,
          'Four schematic markers stand for observations in this group.',[[x,0,z],p],n===sample?.22:.125);
      }
      label([x0,1.1,0],i?'Comparison':'Reference');
      region(i?'Comparison group':'Reference group',color,
        'Four schematic markers stand for observations in this group.',[[x0,1.1,0]],.24);
    }
    return 'Comparison item '+(sample+1)+' of four highlighted in each group. These are placeholders for paired observations. No biological effect size is assigned.';
  }
  if(base==='mechanics'){
    const theta=.18+1.55*t, pivot=[0,.45,0], end=[2.1*Math.cos(theta),.45+2.1*Math.sin(theta),0];
    stroke(Array.from({length:33},(_,i)=>{const a=.18+1.55*i/32;return [2.1*Math.cos(a),.45+2.1*Math.sin(a),0];}),amber,2,[4,5]);
    function link(a,b,half,thick) {
      const dx=b[0]-a[0],dy=b[1]-a[1],len=Math.hypot(dx,dy);
      function point(p,side,z){return [p[0]-dy/len*side*half,p[1]+dx/len*side*half,z];}
      const planes=[
        [[point(a,-1,-thick),point(b,-1,-thick),point(b,1,-thick),point(a,1,-thick)],'#657d78'],
        [[point(a,-1,thick),point(b,-1,thick),point(b,1,thick),point(a,1,thick)],'#a9bab2'],
        [[point(a,1,-thick),point(b,1,-thick),point(b,1,thick),point(a,1,thick)],'#d4ded1'],
        [[point(a,-1,-thick),point(b,-1,-thick),point(b,-1,thick),point(a,-1,thick)],'#526d68'],
        [[point(b,1,-thick),point(b,-1,-thick),point(b,-1,thick),point(b,1,thick)],'#86958e']
      ];
      const depth=plane=>plane[0].reduce((total,[x,y,z])=>total+(x*Math.sin(az)+z*Math.cos(az))*Math.cos(el)+y*Math.sin(el),0);
      planes.sort((a,b)=>depth(a)-depth(b));
      for(const [pts,c] of planes)face(pts,c);
    }
    link([-2,.45,0],pivot,.11,.105);link(pivot,end,.105,.08);
    const cap=(z,r)=>Array.from({length:41},(_,i)=>[pivot[0]+r*Math.cos(i*Math.PI/20),pivot[1]+r*Math.sin(i*Math.PI/20),z]);
    for(const z of (Math.cos(az)>0?[-.14,.14]:[.14,-.14])){
      face(cap(z,.205),'#7591a0');stroke(cap(z,.205),'#a4bec4',1.4);
      face(cap(z,.09),'#455b64');stroke(cap(z,.075),'#81a5b3',1);
    }
    orb(end,.115,mint);
    region('Endpoint',mint,'The outer tip follows the arc as task time changes.',[end],.14);
    region('Pivot','#a4bec4','Both segments meet at this hinge.',[pivot],.205);
    region('Linked segments',paper,'One segment stays fixed while the other turns about the pivot.',[[-2,.45,0],pivot,end],.105);
    region('Available arc',amber,'The dashed curve shows the endpoint positions allowed in the drawing.',
      Array.from({length:33},(_,i)=>{const a=.18+1.55*i/32;return [2.1*Math.cos(a),.45+2.1*Math.sin(a),0];}),.035);
    return 'Geometric hinge angle '+Math.round(theta*180/Math.PI)+'°. The arc shows the allowed positions in this drawing. It contains no measured torque, force or muscle activation.';
  }
  function trace(u,z){return [(u-.5)*5.7,.7+.4*Math.sin(2*Math.PI*u),z];}
  for(const [z,c,name] of [[-.7,mint,'Task'],[.9,amber,'Guide']]){
    const off=z>0&&mode==='off';stroke(Array.from({length:41},(_,i)=>trace(i/40,z)),off?'#718680':c,2,off?[3,6]:[]);
    if(!off)orb(trace(z>0?ref:t,z),.17,c);
    const title=name+' position', detail=z<0?'The green trace shows the programmed task.':
      off?'The guide is switched off. Its path is shown as a dashed line.':'The amber trace shows the timed reference.';
    if(!off)region(title,c,detail,[trace(z>0?ref:t,z)],.17);
    region(title,c,detail,Array.from({length:41},(_,i)=>trace(i/40,z)),.035);
    region(title,c,detail,[[-2.4,1.22,z]],.16);
    label([-2.4,1.22,z],name,c);
  }
  return 'Task marker '+pct+'%. Guide '+(mode==='off'?'off':Math.round(ref*100)+'%')+'. The two prescribed timelines illustrate a comparison. Neither is a recording or a learning result.';
}
