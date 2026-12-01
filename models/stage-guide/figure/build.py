"""Build the generic Stage Guide performer from the CC0 MakeHuman hm08 assets."""
from pathlib import Path
import argparse
from array import array
from base64 import b64encode
from collections import defaultdict
from hashlib import sha256
import json
import math
import sys
from urllib.request import urlopen

revision = 'a8bc2d54ff0ac92e78ff71431b1023eda42bf482'
base = f'https://raw.githubusercontent.com/makehumancommunity/makehuman/{revision}/makehuman/data/'
sources = {
    '3dobjs/base.obj':'8e761e6624b8f54536409135d1636da63b32486a90d4897f84e121d144f6fb4c',
    'rigs/default.mhskel':'99f179bce0aa850b45d4191a1d0d234c5851f881c057439470ded3bddf729a24',
    'rigs/default_weights.mhw':'0f3641d651ae3d00ad6b4ccee43142edb109d3bd909d27d9e4139ef1beed8625'
}
args=argparse.ArgumentParser()
args.add_argument('--source-dir', type=Path)
args=args.parse_args()
def read(name):
    data=(args.source_dir/Path(name).name).read_bytes() if args.source_dir else urlopen(base+name,timeout=30).read()
    assert sha256(data).hexdigest()==sources[name]
    return data.decode('utf-8')
def pack(code, values):
    data=array(code,values)
    if sys.byteorder!='little': data.byteswap()
    return b64encode(data.tobytes()).decode('ascii')

vertices=[]
triangles=[]
group=''
for line in read('3dobjs/base.obj').splitlines():
    if line.startswith('v '): vertices.append(tuple(map(float,line[2:].split())))
    elif line.startswith('g '): group=line[2:].strip()
    elif line.startswith('f ') and group=='body':
        ids=[int(s.split('/')[0])-1 for s in line[2:].split()]
        triangles.extend((ids[0],ids[k],ids[k+1]) for k in range(1,len(ids)-1))
joints=json.loads(read('rigs/default.mhskel'))['joints']
def point(label):
    ids=joints[label+'____head']
    return [sum(vertices[i][k] for i in ids)/len(ids) for k in range(3)]
hip,shoulder=point('upperleg01.L'),point('upperarm01.L')
scale=[.42/shoulder[0], .90/(shoulder[1]-hip[1]), .90/(shoulder[1]-hip[1])]
def stage(p):
    return [p[0]*scale[0],1.55+(p[1]-hip[1])*scale[1],(p[2]-hip[2])*scale[2]]
landmarks=[]
prefixes=[('upperarm','lowerarm','wrist'),('upperleg','lowerleg','foot')]
weights=defaultdict(lambda:[0.0]*9)
for side_index,side in enumerate(('L','R')):
    for kind,(upper,lower,end) in enumerate(prefixes):
        landmarks.append([stage(point(k)) for k in (upper+'01.'+side,lower+'01.'+side,end+'.'+side)])
ranges=(('upperarm',),('lowerarm','wrist','finger','metacarpal'),('upperleg',),('lowerleg','foot','toe'))
for bone, pairs in json.loads(read('rigs/default_weights.mhw'))['weights'].items():
    if not bone.endswith(('.L','.R')): continue
    for part, prefixes_for_slot in enumerate(ranges):
        if bone.startswith(prefixes_for_slot):
            slot=1+part+(4 if bone.endswith('.R') else 0)
            for i,w in pairs: weights[i][slot]+=w
            break

rest=list(map(stage,vertices))
normals=defaultdict(lambda:[0.,0.,0.])
for a,b,c in triangles:
    u=[rest[b][i]-rest[a][i] for i in range(3)]
    v=[rest[c][i]-rest[a][i] for i in range(3)]
    n=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]]
    for index in (a,b,c):
        for k in range(3):normals[index][k]+=n[k]
use=sorted({i for tri in triangles for i in tri})
remap={src:i for i,src in enumerate(use)}
positions=[]; normal=[]; binding=[]
for i in use:
    positions.extend(round(x*8000) for x in rest[i])
    n=normals[i];length=math.hypot(*n) or 1
    normal.extend(round(x/length*127) for x in n)
    w=weights[i]; w[0]=max(0,1-sum(w))
    slots=sorted(range(9),key=lambda k:-w[k])[:3]
    total=sum(w[k] for k in slots)
    quant=[round(255*w[k]/total) for k in slots]
    quant[0]+=255-sum(quant)
    binding.extend([*slots,*quant])
indices=[remap[i] for tri in triangles for i in tri]
asset={'joints':landmarks,'positionScale':8000,'positions':pack('h',positions),'normals':pack('b',normal),
       'binding':pack('B',binding),'indices':pack('H',indices)}
dest=Path(__file__).resolve().parents[3]/'docs/stages/figure/surface.js'
dest.write_text('// Generic adult surface, MakeHuman Team, CC0. See sources.html.\nexport default '+json.dumps(asset,separators=(',',':'))+';\n')
print(len(use),'vertices;',len(triangles),'triangles;',dest.stat().st_size,'bytes;',sha256(dest.read_bytes()).hexdigest())
