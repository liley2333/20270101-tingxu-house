"""Generate the offline CAD geometry used by cad.html from the project's model space."""
import json,ezdxf
from pathlib import Path
from collections import defaultdict
root=Path(__file__).resolve().parents[1]
model=ezdxf.readfile(root/'drawings/Courtyard.dxf').modelspace()
sheets=[defaultdict(list) for _ in range(8)]
frames=[e for e in model.query('LWPOLYLINE') if e.dxf.layer=='A-FRAME']
scales=[100,65,75,75,75,75,125,100]
for e in model:
 if e.dxftype()=='DIMENSION':ents=list(e.virtual_entities())
 elif e.dxftype()=='HATCH':continue
 else:ents=[e]
 for k in ents:
  layer=e.dxf.layer;typ=k.dxftype()
  if layer=='A-FRAME':continue
  d=k.dxf
  if typ=='LWPOLYLINE':pts=k.get_points('xy')
  elif typ=='LINE':pts=[d.start,d.end]
  elif typ in ['TEXT','MTEXT','INSERT']:pts=[d.insert]
  elif typ=="POINT":continue
  else:raise RuntimeError(typ)
  x,y=pts[0][0],pts[0][1]
  i=int((x+17000)//50000);offset=i*50000;sc=scales[i]
  f=frames[i].get_points('xy')
  if layer=='A-NOTE' and (x>f[1][0] or y>f[2][1]-sc*12):continue
  group=sheets[i][layer]
  if typ in ['TEXT','MTEXT']:
   h=d.height if typ=='TEXT' else d.char_height
   group.append(['t',round(x-offset),-round(y),round(h*1.24),-round(d.rotation),d.text if typ=='TEXT' else k.plain_text()])
  elif typ=='INSERT':
   x=x-offset;l=sc*1.1
   group.append(['l',0,0,[round(x-l),round(-y+l),round(x+l),round(-y-l)]])
  else:group.append(['l',int(typ=='LWPOLYLINE' and k.closed),int(d.linetype=='DASHED'),[round(a) for p in pts for a in (p[0]-offset,-p[1])]])
(root/'media/cad-data.js').write_text('const drawings='+json.dumps(sheets,ensure_ascii=False,separators=(',',':'))+';',encoding='utf8')
print([sum(map(len,s.values())) for s in sheets])



