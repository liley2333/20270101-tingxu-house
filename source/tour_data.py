from rooms import rooms
from design import walls,openings,symbols
import os,json
from pathlib import Path
from collections import defaultdict
root=Path(__file__).resolve().parents[1]
# Ground-level targets, in the same metres and axes as design.py.
# If a crossing is a turn, separate targets specify each side.
links=[
('p1','entry',4.91,-.34),
('p1','garage',1.91,-.45,2.05,.52),
('p1','garden',7.86,-3.8,5.26,-3.75),
('garage','hall',3.64,5.4,3.92,5.45),
('entry','hall',5.2,4.92,5.08,2.25),
('hall','pass',3.21,6.55,4.15,6.21),
('pass','office',3.03,8.3,3.06,8.48),
('pass','wc1',2.32,7.46,2.16,7.57),
('hall','p2',7.26,4.64,6.62,4.77),
('p2','tea',10.46,4.89,10.42,4.99),
('hall','p5',7.18,6.6,5.95,6.05),
('p5','tea',9.12,6.29,9.37,6.39),
('p5','kitchen',9.12,9.76,9.44,9.8),
('lower','hall',4.51,7.92,5.9,7.67),
('hall','landing2',4.51,7.96,5.9,7.68),
('landing2','lobby',4.51,7.95,5.88,7.7),
('lower','bench',6.24,5.34,5.44,6.58),
('bench','store',4.12,5.05,3.88,5.10),
('bench','season',8.59,5.10,8.82,5.18),
('lower','plant',2.93,7.68,2.92,7.93),
('lower','cinema',7.6,7.67,7.68,7.98),
('landing2','study',5.43,4.04,5.43,6.18),
('landing2','west',3.49,6.73,4.89,6.53),
('west','north',3.03,8.1,3.02,8.25),
('west','wc2',2.47,6.53,2.33,6.57),
('study','south',4.54,4.57,4.24,4.33),
('study','suite',6.55,4.81,6.75,4.83),
('suite','closet',8.04,5.41,8.06,5.55),
('suite','bath',10.85,5.4,10.88,5.65),
('suite','p3',7.01,3.45,7.02,4.03),
('lobby','p4',5.14,4.81,5.16,4.52),
('lobby','game',3.88,5.81,3.67,5.81),
('lobby','gym',6.44,6.52,6.76,6.42),
('lobby','wash',3.93,7.08,2.97,7.93),
('wash','wc3',2.22,8.67,2.05,8.69),
('gym','gallery',8.26,8.12,8.36,8.42),
('p4','gym',8.81,4.51,8.48,4.89)]
data={}
for id,f,name,x,y,lon,lat,e in rooms:
 data[id]=dict(f=f,name=name,x=x,y=y,lon=lon,lat=lat,links={})
for a,b,x,y,*back in links:
 data[a]['links'][b]=[x,y];data[b]['links'][a]=back or [x,y]
# The east sitting room has only a narrow gap in the source plan. No walk-through door is implied.
data['family']['jump']='landing2'
data['landing2']['jump']='family'
maps={}
for f in [-1,0,1,2]:
 segs=[]
 for lev,v,u,a,b,t in walls:
  if lev==f:segs.append([u,a,u,b,t] if v else [a,u,b,u,t])
 for lev,v,u,a,b,k,t in openings:
  if lev==f and k in ('f','w','s','g'):segs.append([u,a,u,b,.045] if v else [a,u,b,u,.045])
 furniture=[[round(x,3),round(y,3),w,d,k,s] for lev,x,y,w,d,k,s in symbols if (lev==f or (lev==8 and f==0 and y<0)) and d<12]
 maps[f]=dict(walls=segs,furn=furniture)
assert len(data)==36
reached={'p1'}
for _ in range(36):
 for i in list(reached):
  reached.update(data[i]['links'])
  if 'jump' in data[i]:reached.add(data[i]['jump'])
assert set(data)==reached
for id,v in data.items():
 assert all(id in data[k]['links'] for k in v['links'])
print(len(data),'points',len(links),'portal pairs')
(root/'media/rooms.js').write_text('const ROOMS='+json.dumps(data,separators=(',',':'),ensure_ascii=False)+',LAYOUTS='+json.dumps(maps,separators=(',',':'))+';',encoding='utf8')

