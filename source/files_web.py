import json
from rooms import rooms
from pathlib import Path
root=Path(__file__).resolve().parents[1];data=[]
labels=dict(front="南立面",court="水庭",aerial="宅地鸟瞰",tea="茶室",living="会客厅",master="主卧",roof="日光露台",game="电竞房",collection="收藏室",cinema="影音室",gym="健身房",ax0="地下层轴测",ax1="一层轴测",ax2="二层轴测",ax3="三层轴测",p1="全景 · 南庭院",p2="全景 · 会客厅",p3="全景 · 主卧",p4="全景 · 露台",p5="全景 · 餐厅",Tour="漫游影片",Portfolio="设计汇报册",Atlas="建筑图册",Courtyard="设计工程")
labels.update({'real-'+k:'AI 写实 · '+v for k,v in list(labels.items())})
labels.update({k:'全景 · '+name for k,l,name,*_ in rooms if len(k)>2 and k not in labels})
for folder in ['drawings','model','media','media/tour','source']:
 for p in sorted((root/folder).glob('*')):
  if not p.is_file() or p.suffix in ['.webp','.js','.css']:continue
  n=p.stat().st_size
  data.append([folder+'/'+p.name,('全景 · '+next(r[2] for r in rooms if r[0]==p.stem)) if folder=='media/tour' else labels.get(p.stem,p.name),p.suffix[1:].upper()+' · '+('%.1f MB'%(n/1048576) if n>1048576 else '%d KB'%max(1,n/1024))])
(root/'media/archive.js').write_text('const archiveFiles='+json.dumps(data,ensure_ascii=False)+""";
for(const [path,label,info] of archiveFiles){const a=document.createElement('a');a.href=path;a.download=path.split('/').pop();a.append(document.createTextNode(label));const sm=document.createElement('small');sm.textContent=info;a.append(sm,document.createTextNode('↓'));document.querySelector('#allFiles').append(a)}
""",encoding='utf8')

