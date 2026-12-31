from design import *
from pathlib import Path
from base64 import b64encode
import json,ast
pal=ast.literal_eval if False else eval(Path('build.py').read_text().split('palette=')[1].split('\nmats=')[0],{'dict':dict,'__builtins__':{}})
clean=[]
for n,m,s,x,y,z,w,d,h,b,a in objects:
 if w>30 or d>30 or m=='hill' or (w<.02 and d<.02):continue
 clean.append([n,m,s,*map(lambda a:round(a,4),[x,y,z,w,d,h])])
for n,x,y,z,h,k in flora:
 if k=='far':continue
 if k=='tree':
  clean.append([n,'walnut','cyl',x,y,z,.15,.15,h*.74])
  for i in range(9):
   a=i*2.4
   clean.append([n,'leaf'+str(i%4+1),'ball',x+cos(a)*h*.18,y+sin(a)*h*.18,z+h*R(.42,.66),h*.41,h*.42,h*.4])
 else:clean.append([n,random.choice(['leaf2','leaf3','leaf4','leaf6'] if k!='flower' else ['coral','yellow','leaf3']),'ball',x,y,z,h*.83,h*.87,h])
d=Path('House/media')
(d/'scene.js').write_text('const PALETTE='+json.dumps(pal)+', PARTS='+json.dumps(clean,separators=(',',':'))+';')
for i in range(1,6):
 p=d/f'p{i}.jpg'
 if p.exists():(d/f'p{i}.js').write_text('window.panos['+str(i)+']="data:image/jpeg;base64,'+b64encode(p.read_bytes()).decode()+'";')

