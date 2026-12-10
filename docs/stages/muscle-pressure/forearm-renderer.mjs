// A depth-buffered orthographic view of the published right-forearm meshes.
const point = (a,i) => a.subarray(i*3,i*3+3);
const clamp = (v,a,b) => Math.min(b,Math.max(a,v));

function unpack(base64,Type) {
  const bytes = Uint8Array.from(atob(base64),c=>c.charCodeAt(0));
  return new Type(bytes.buffer);
}

function normalsFor(p,tri) {
  const normals = new Float32Array(p.length);
  for (let i=0; i<tri.length; i+=3) {
    const ai=3*tri[i], bi=3*tri[i+1], ci=3*tri[i+2];
    const ax=p[bi]-p[ai], ay=p[bi+1]-p[ai+1], az=p[bi+2]-p[ai+2];
    const bx=p[ci]-p[ai], by=p[ci+1]-p[ai+1], bz=p[ci+2]-p[ai+2];
    const x=ay*bz-az*by, y=az*bx-ax*bz, z=ax*by-ay*bx;
    for (const k of [ai,bi,ci]) {
      normals[k]+=x; normals[k+1]+=y; normals[k+2]+=z;
    }
  }
  for (let i=0; i<p.length; i+=3) {
    const length=Math.hypot(normals[i],normals[i+1],normals[i+2])||1;
    normals[i]/=length; normals[i+1]/=length; normals[i+2]/=length;
  }
  return normals;
}

export function decodeForearm(data) {
  const low=[Infinity,Infinity,Infinity], high=[-Infinity,-Infinity,-Infinity];
  const meshes = data.structures.map((row,n)=>{
    const p = Float32Array.from(unpack(row.vertices,Int16Array),v=>v*.1);
    const i = unpack(row.indices,Uint16Array);
    if (p.length%3 || i.length!==3*row.faces || i.some(k=>k>=p.length/3)) {
      throw Error('Anatomy mesh is incomplete.');
    }
    for (let j=0;j<p.length;j++) {
      const axis=j%3;
      low[axis]=Math.min(low[axis],p[j]); high[axis]=Math.max(high[axis],p[j]);
    }
    return {id:row.id,name:row.name,n:n+1,kind:row.kind, p,i, normals:normalsFor(p,i),
      screen:new Float32Array(p.length),light:new Float32Array(p.length/3)};
  });
  if (meshes.length<1||meshes.length>65534) throw Error('Unexpected number of anatomy meshes.');
  return {
    meshes, centre:low.map((v,i)=>(v+high[i])*.5),
    span:high[1]-low[1], cross:Math.max(high[0]-low[0],high[2]-low[2]),
    length:data.length, dorsal:Math.sign(data.frame[2][1]),
  };
}

// Use a triangle on the visible atlas surface, near the middle of the selected muscle
// belly. This places an illustration. The experiment does not provide an atlas coordinate.
export function contactOnAtlas(meshes,model,ids) {
  const nominal=-.37*model.length;
  let chosen, best=-Infinity;
  for (const mesh of meshes) {
    if (!ids.includes(mesh.id)) continue;
    for (let j=0; j<mesh.i.length; j+=3) {
      const a=point(mesh.p,mesh.i[j]), b=point(mesh.p,mesh.i[j+1]), c=point(mesh.p,mesh.i[j+2]);
      const x=(a[0]+b[0]+c[0])/3, y=(a[1]+b[1]+c[1])/3, z=(a[2]+b[2]+c[2])/3;
      if (y>-.16*model.length || y<-.57*model.length) continue;
      const score=model.dorsal*z-.48*Math.abs(y-nominal);
      if (score>best) { chosen=[x,y,z];best=score; }
    }
  }
  if (!chosen) throw Error('Missing illustrative contact on the atlas.');
  return chosen;
}

export function forearmPainter(canvas,model) {
  const context=canvas.getContext('2d',{alpha:true});
  let pixels,depths,identities,view;
  if (!context) throw Error('Canvas drawing is unavailable.');
  const roll=-.85, cr=Math.cos(roll), sr=Math.sin(roll);
  function project(v) {
    const [x,y,z]=v.map((a,i)=>a-model.centre[i]);
    const {cy,sy,cp,sp,ox,oy,scale}=view;
    const rx=cy*x+sy*z, rz=cy*z-sy*x, ry=cp*y-sp*rz;
    return [ox+scale*(cr*rx-sr*ry),oy-scale*(sr*rx+cr*ry),scale*(sp*y+cp*rz)];
  }
  function cache(mesh,pigment) {
    const p=mesh.p,norm=mesh.normals,out=mesh.screen,l=mesh.light;
    const {cy,sy,cp,sp,ox,oy,scale}=view;
    const [cx,ct,cz]=model.centre;
    for (let i=0; i<p.length; i+=3) {
      const x=p[i]-cx,y=p[i+1]-ct,z=p[i+2]-cz;
      const rx=cy*x+sy*z, rz=cy*z-sy*x, ry=cp*y-sp*rz;
      out[i]=ox+scale*(cr*rx-sr*ry);
      out[i+1]=oy-scale*(sr*rx+cr*ry);
      out[i+2]=scale*(sp*y+cp*rz);
      const u=cy*norm[i]+sy*norm[i+2], dw=cy*norm[i+2]-sy*norm[i];
      const v=cp*norm[i+1]-sp*dw, w=sp*norm[i+1]+cp*dw;
      const nx=cr*u-sr*v, ny=sr*u+cr*v;
      const diffuse=clamp((-.42*nx+.54*ny+.72*w)*(w<0?-1:1),0,1);
      const sheen=.10*Math.max(0,(.97*Math.abs(w)-.21*nx+.22*ny))**12;
      l[i/3]=.43+.62*diffuse+sheen;
    }
    mesh.pigment=pigment;
  }
  function raster(mesh) {
    const {w,h}=view,values=pixels.data,i=mesh.i,p=mesh.screen,l=mesh.light;
    const [red,green,blue]=mesh.pigment;
    for (let k=0; k<i.length; k+=3) {
      const a=3*i[k],b=3*i[k+1],c=3*i[k+2];
      const ax=p[a],ay=p[a+1],ex=p[b]-ax,ey=p[b+1]-ay,fx=p[c]-ax,fy=p[c+1]-ay;
      const area=ex*fy-ey*fx;
      if (Math.abs(area)<.0001) continue;
      const left=Math.max(0,Math.ceil(Math.min(ax,p[b],p[c])-.5));
      const right=Math.min(w-1,Math.floor(Math.max(ax,p[b],p[c])-.5));
      const top=Math.max(0,Math.ceil(Math.min(ay,p[b+1],p[c+1])-.5));
      const bottom=Math.min(h-1,Math.floor(Math.max(ay,p[b+1],p[c+1])-.5));
      if (left>right||top>bottom) continue;
      const za=p[a+2],dz1=p[b+2]-za,dz2=p[c+2]-za;
      const shade=l[i[k]],ds1=l[i[k+1]]-shade,ds2=l[i[k+2]]-shade;
      const uStep=fy/area,vStep=-ey/area;
      for (let y=top; y<=bottom; y++) {
        const dy=y+.5-ay,dx=left+.5-ax;
        let u=(dx*fy-dy*fx)/area,v=(ex*dy-ey*dx)/area;
        for (let x=left,j=y*w+left; x<=right; x++,j++,u+=uStep,v+=vStep) {
          if (u<0||v<0||u+v>1) continue;
          const z=za+u*dz1+v*dz2;
          if (z<=depths[j]) continue;
          depths[j]=z; identities[j]=mesh.n;
          const tone=shade+u*ds1+v*ds2, q=4*j;
          values[q]=red*tone;values[q+1]=green*tone;values[q+2]=blue*tone;values[q+3]=255;
        }
      }
    }
  }
  function draw(yaw,pitch,camera,selected,bonesOnly,inspected) {
    const density=Math.min(1.7,window.devicePixelRatio||1);
    const w=Math.max(1,Math.round(canvas.clientWidth*density)),h=Math.max(1,Math.round(canvas.clientHeight*density));
    if (!pixels||w!==canvas.width||h!==canvas.height) {
      canvas.width=w; canvas.height=h;
      pixels=context.createImageData(w,h);
      depths=new Float32Array(w*h);
      identities=new Uint16Array(w*h);
    }
    pixels.data.fill(0); depths.fill(-Infinity); identities.fill(0);
    const span=model.span, cross=model.cross;
    view={cy:Math.cos(yaw),sy:Math.sin(yaw),cp:Math.cos(pitch),sp:Math.sin(pitch),
      ox:w*(.5+camera.x),oy:h*(.5+camera.y),w,h,
      scale:camera.zoom*.87*Math.min(w/(cross+.79*span),h/(.73*span+.62*cross))};
    for (const mesh of model.meshes) {
      if (bonesOnly&&mesh.kind==='muscle') continue;
      const tint=(mesh.n*13)%12-6;
      let pigment=mesh.kind==='bone'?[226,213,185]:[171+tint,93+tint,84+tint];
      if (mesh.id===inspected) pigment=[141,212,230];
      else if (selected.includes(mesh.id)) pigment=[236,158,104];
      cache(mesh,pigment); raster(mesh);
    }
    context.putImageData(pixels,0,0);
  }
  function at(x,y) {
    if (!view||x<0||y<0||x>=view.w||y>=view.h) return null;
    const i=Math.floor(y)*view.w+Math.floor(x);
    return {mesh:model.meshes[identities[i]-1],depth:depths[i]};
  }
  // Place the label on a pixel that survived the depth test in this view.
  function visiblePoint(mesh) {
    const screen=mesh.screen, {w,h}=view;
    let left=Infinity,right=-Infinity,top=Infinity,bottom=-Infinity;
    for(let i=0;i<screen.length;i+=3) {
      left=Math.min(left,screen[i]);right=Math.max(right,screen[i]);
      top=Math.min(top,screen[i+1]);bottom=Math.max(bottom,screen[i+1]);
    }
    const cx=(left+right)/2,cy=(top+bottom)/2;
    let nearest=null,best=Infinity;
    for(let y=Math.max(0,Math.floor(top));y<Math.min(h,Math.ceil(bottom));y++) {
      for(let x=Math.max(0,Math.floor(left));x<Math.min(w,Math.ceil(right));x++) {
        if(identities[y*w+x]!==mesh.n) continue;
        const distance=(x-cx)**2+(y-cy)**2;
        if(distance<best){best=distance;nearest=[x+.5,y+.5];}
      }
    }
    return nearest;
  }
  return {draw,project,at,visiblePoint,scale:()=>view.scale};
}
