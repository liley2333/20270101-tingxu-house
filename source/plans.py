from design import *
from pathlib import Path
import ezdxf,math,os
from ezdxf.enums import TextEntityAlignment as Align
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics as fonts
from reportlab.lib.colors import HexColor
from reportlab.lib.units import mm
from reportlab.lib.utils import simpleSplit
from PIL import Image
D='House/drawings/'
fonts.registerFont(TTFont('CN','C:/Windows/Fonts/msyh.ttc'))
fonts.registerFont(TTFont('BD','C:/Windows/Fonts/msyhbd.ttc'))
P=Canvas(D+'Atlas.pdf',pagesize=(420*mm,297*mm));P.setTitle('庭序  /  建筑与景观概念图册')
doc=ezdxf.new('R2010',setup=True);doc.units=4;M=doc.modelspace()
doc.styles.add('CN',font='msyh.ttc')
ink='#202F30';sub='#536B65';light='#ADB9B3';accent='#A4502B';teal='#176560';sand='#F1ECE3';fog='#F6F7F3'
for name,c,lw in [('A-WALL',7,50),('A-DOOR',32,20),('A-GLAZ',4,18),('A-STAIR',7,20),('A-FURN',8,15),('A-DIMS',3,13),('A-NOTE',7,18),('A-GRID',8,13),('A-SITE',7,30),('L-PLANT',94,18),('P-WATER',5,30),('P-STORM',4,30),('P-WASTE',30,30),('A-FRAME',8,20),('A-ELEV',7,25)]:
 doc.layers.add(name,color=c,lineweight=lw)
def rect(x,y,w,h,fill,stroke=None,l=.2):
 if fill:P.setFillColor(HexColor(fill))
 if stroke:P.setStrokeColor(HexColor(stroke))
 P.setLineWidth(l);P.rect(x,y,w,h,fill=int(bool(fill)),stroke=int(bool(stroke)))
def stroke(pts,c=ink,w=.2,dash=0,fill=None,close=False):
 p=P.beginPath();p.moveTo(*pts[0])
 for a in pts[1:]:p.lineTo(*a)
 if close:p.close()
 P.setLineWidth(w);P.setStrokeColor(HexColor(c));P.setDash([dash,dash*.65] if dash else [])
 if fill:P.setFillColor(HexColor(fill))
 P.drawPath(p,stroke=1,fill=int(bool(fill)));P.setDash([])
def tx(x,y,t,h=3.1,c=ink,f='CN',align='left',ang=0):
 P.saveState();P.translate(x,y);P.rotate(ang);P.setFillColor(HexColor(c));P.setFont(f,h)
 getattr(P,{'left':'drawString','mid':'drawCentredString','right':'drawRightString'}[align])(0,-.35*h,str(t));P.restoreState()
def xy(x,y):return (ox+x*S,oy+y*S)
def dc(x,y):return (round(x*1000+off,3),round(y*1000,3))
def line(pts,layer='A-FURN',c=sub,w=.18,dash=0,fill=None,close=False):
 stroke([xy(*p) for p in pts],c,w,dash,fill,close)
 if layer:M.add_lwpolyline([dc(*p) for p in pts],close=close,dxfattribs={'layer':layer,'linetype':'DASHED' if dash else 'BYLAYER','ltscale':13 if dash else 1})
def box(x,y,w,d,layer='A-FURN',c=sub,l=.18,fill=None,dash=0):
 line([(x,y),(x+w,y),(x+w,y+d),(x,y+d)],layer,c,l,dash,fill,True)
def el(x,y,w,d,layer='A-FURN',c=sub,l=.18,fill=None):
 line([(x+w/2*cos(i*pi/18),y+d/2*sin(i*pi/18)) for i in range(36)],layer,c,l,0,fill,True)
def text(x,y,t,h=3.1,c=ink,back=False,f='CN',angle=0,L='A-NOTE'):
 X,Y=xy(x,y);t=str(t)
 if back:
  a=fonts.stringWidth(t,f,h)+1.8;rect(X-a/2,Y-h*.71,a,h*1.48,'#FFFFFF')
 tx(X,Y,t,h,c,f,'mid',angle)
 if L:M.add_text(t,dxfattribs={'layer':L,'height':round(h*scale*.82,3),'style':'CN','rotation':angle}).set_placement(dc(x,y),align=Align.MIDDLE_CENTER)
def dim(vals,u,v=False):
 def pt(a,b):return (b,a) if v else (a,b)
 k=1.75/S
 line([pt(vals[0]-k,u),pt(vals[-1]+k,u)],None,sub,.145)
 for x in vals:
  line([pt(x,u-1.14*k),pt(x,u+1.14*k)],None,sub,.14)
  line([pt(x-.51*k,u-.51*k),pt(x+.51*k,u+.51*k)],None,ink,.35)
 for a,b in zip(vals,vals[1:]):text(*pt((a+b)/2,u+(-1 if v else 1)*1.3*k),round((b-a)*1000),2.67,sub,angle=90 if v else 0,L=None)
 for a,b in zip(vals,vals[1:]):
  delta=1.45*k
  dimline=M.add_linear_dim(base=dc(*pt(a,u)),p1=dc(*pt(a,u-delta)),p2=dc(*pt(b,u-delta)),angle=90 if v else 0,dimstyle='Standard',dxfattribs={'layer':'A-DIMS'},override={'dimdec':0,'dimasz':1.3*scale,'dimtxt':2.2*scale,'dimexe':1.5*scale,'dimexo':.45*scale,'dimtad':1,'dimgap':.69*scale,'dimtsz':.96*scale,'dimtih':0,'dimtoh':0,'dimclrd':256,'dimclre':256,'dimclrt':256})
  dimline.render()
def arrow(p,q,c=accent,L='A-NOTE',w=.34):
 line([p,q],L,c,w)
 a=atan2(p[1]-q[1],p[0]-q[0])
 for s in [-1,1]:line([q,(q[0]+cos(a+s*.45)*3.1/S,q[1]+sin(a+s*.45)*3.1/S)],L,c,w)
def start(no,name,en,sc,ctr,notes,metric,north=True):
 global ox,oy,off,S,scale
 scale=sc;S=1000/sc;ox=146-ctr[0]*S;oy=148-ctr[1]*S;off=(no-1)*50000
 P.scale(mm,mm)
 rect(0,0,420,297,'#FEFEFB');rect(288,13,120,271,'#EFF2ED')
 stroke([(12,284),(276,284)],ink,.5);stroke([(12,13),(276,13)],ink,.33)
 tx(13,276,'庭 序    /    COURTYARD HOUSE',3.55,ink,'BD');tx(276,276,'01  JAN  2027     +     CONCEPT    /    01',2.95,sub,'CN','right')
 tx(13,21,'建筑与庭院概念方案   ·   不可用于施工',3,sub);tx(276,21,'A3   /   1 : '+str(sc)+'    ·    单位 mm    ·    标高 m',3,sub,'CN','right')
 tx(298,270,'A–%02d'%no,6.2,accent,'BD');tx(398,270,en,3.05,teal,'BD','right')
 tx(298,251,name,7.5,ink,'BD')
 stroke([(298,240),(398,240)],light)
 tx(298,227,metric[0],5.6,teal,'BD');tx(298,216,metric[1],3.35,sub)
 y=197
 for j,(head,body) in enumerate(notes):
  tx(298,y,'%02d'%(j+1),3.5,accent,'BD');tx(307,y,head,3.83,ink,'BD');y-=8.5
  for s in body.split('|'):
   while s:
    a=1
    while a<len(s) and fonts.stringWidth(s[:a+1],'CN',3.18)<97:a+=1
    tx(298,y,s[:a],3.18,sub);s=s[a:];y-=5.83
  y-=8.5
 assert y>32,(name,y)
 stroke([(298,40),(398,40)],light);tx(298,31,'用地边界与朝向为假设，须以现场测绘为准。',3.1,ink)
 tx(298,23,'概念阶段   /   业主讨论稿                       R 01',3,teal)
 for j,(head,body) in enumerate(notes):
  M.add_text('%02d  '%(j+1)+head,dxfattribs={'style':'CN','height':scale*3.36,'layer':'A-NOTE'}).set_placement(dc((285-ox)/S,(249-oy-56*j)/S))
  for jj in range(0,len(body),27):
   M.add_text(body[jj:jj+27],dxfattribs={'style':'CN','height':scale*2.42,'layer':'A-NOTE'}).set_placement(dc((285-ox)/S,(240-oy-56*j-6*(jj//27))/S))
 if north:
  M.add_text('N',dxfattribs={'style':'CN','height':scale*3,'layer':'A-NOTE'}).set_placement(dc((260-ox)/S,(261-oy)/S))
  M.add_lwpolyline([dc((a-ox)/S,(b-oy)/S) for a,b in [(258,245),(261,258),(264,245),(261,248),(258,245)]],dxfattribs={'layer':'A-NOTE'})
  stroke([(258,245),(261,258),(264,245),(261,248),(258,245)],ink,.28,fill=ink);tx(261,262,'N',3.5,ink,'BD','mid')
 for i in range(5):rect(22+i*S,34,S,1.5,ink if i%2==0 else '#FFFFFF',ink,.12)
 for i in [0,1,3,5]:tx(22+i*S,39,str(i)+(' m' if i==5 else ''),2.35,sub,'CN','mid')
 box((12-ox)/S,(13-oy)/S,264/S,271/S,'A-FRAME',light,.09)
 X=(144-ox)/S
 M.add_text('A-%02d   '%no+name+'    /    庭序    概念方案    非施工图',dxfattribs={'style':'CN','height':300,'layer':'A-FRAME'}).set_placement(dc(X,(276-oy)/S),align=Align.MIDDLE_CENTER)
def end():P.showPage()
def furnishings(n):
 for lev,x,y,w,d,m,s in symbols:
  if n!=lev:continue
  fc=dict(cab='#E0D6C7',grass='#E1E8D6',water='#AED4CF',flower='#DEE7CA',veg='#D3E1C4',floor='#F8F7F2',pave='#E4E5E2',deck='#EEDFC9',fur='#F5F1EA')[m]
  l='L-PLANT' if m in ('flower','veg') else 'A-FURN'
  if s=='cyl':el(x,y,w,d,l,sub,.18,fc)
  else:box(x-w/2,y-d/2,w,d,l,'#819089',.185,fc)
  if m in ['veg','flower']:
   for a in range(round(w/.33)):
    for b in range(round(d/.35)):
     A=x-w/2+.18+a*.32;B=y-d/2+.17+b*.344
     el(A,B,.212,.21,None,'#76916A',.11,'#E2B598' if m=='flower' and (a+b)%3==0 else '#ACC591')
  if m=='cab':
   line([(x-w/2,y-d/2),(x+w/2,y+d/2)],'A-FURN',light,.12)
  if m=='deck':
   for j in range(1,int(d/.18)):line([(x-w/2,y-d/2+j*.18),(x+w/2,y-d/2+j*.18)],None,'#DCCDBA',.1)
  if n==1 and abs(d-2.12)<.01:
   for i in [-1,1]:box(x+i*w*.245-w*.205,y+.46,w*.41,.48,fill='#FFFFFF')
   line([(x-w/2,y+.32),(x+w/2,y+.32)])
def building(n,notes=True):
 furnishings(n)
 if n==0:
  box(.81,.71,2.04,4.78,'A-FURN',sub,.21,'#E4EBE8')
  for y in [1.48,4.31]:box(.97,y,1.72,.45,fill='#CBD9D6')
  for x in [.7,2.85]:
   for y in [1.33,4.28]:box(x,y,.11,.53)
 if n==2:
  line([(.1,4.6),(.1,.1),(12.4,.1),(12.4,4.6)],'A-GLAZ',teal,.54)

 if n==1:line([(7.36,4.25),(11.58,4.25)],'A-WALL',accent,1)
 for lev,v,u,a,b,t in walls:
  if lev!=n:continue
  x,y,w,d=(u-t/2,a,t,b-a) if v else (a,u-t/2,b-a,t)
  box(x,y,w,d,'A-WALL',ink,.235,ink)
  hatch=M.add_hatch(color=7,dxfattribs={'layer':'A-WALL'})
  hatch.paths.add_polyline_path([dc(x,y),dc(x+w,y),dc(x+w,y+d),dc(x,y+d)],is_closed=True)
  if w>d:
   for f in [.33,.67]:line([(x,y+d*f),(x+w,y+d*f)],'A-WALL',ink,.12)
  else:
   for f in [.33,.67]:line([(x+w*f,y),(x+w*f,y+d)],'A-WALL',ink,.12)
 for lev,v,u,i,j,k,t in openings:
  if lev!=n:continue
  def pt(a,b):return (u+b,a) if v else (a,u+b)
  if k in 'wfs':
   for a in [-.055,.055]:line([pt(i,a),pt(j,a)],'A-GLAZ',teal,.23)
   for a in [i,(i+j)/2,j]:line([pt(a,-t*.5),pt(a,t*.5)],'A-GLAZ',ink,.26)
   if k=='s':arrow(pt(i+.15,.18),pt((i+j)*.5,.18),teal,'A-GLAZ',.16)
  elif k=='g':
   for a in [-.05,.05]:line([pt(i,a),pt(j,a)],'A-DOOR',accent,.4)
   line([pt(i,0),pt(i,2.5),pt(j,2.5),pt(j,0)],'A-DOOR',light,.17,1.4)
  elif k!='x':
   sign=-1 if (v and u<4 and n!=0) or (v and u==2.25) else 1
   if v and u==3.8 and n==2:sign=-1
   if v and n==1 and u==4.47:sign=-1
   if v and n==-1 and u==4:sign=-1
   if v and n==2 and u==6.6:sign=1
   rev=(v and u in [2.25,2.41,2.12,4.47]) or (not v and i in [2.53,2.51,2.47]) or (v and n==0)
   if k=='e' or (not v and i in [7,7.54]):rev=True
   if not v and i==10.42:sign=1;rev=True
   if n==1 and v and u==4.47:rev=False
   r=(j-i)*(.72 if k=='e' else 1);q=j if rev else i
   line([pt(q,0),pt(q,sign*r)],'A-DOOR',accent,.31)
   line([pt(q+r*(-1 if rev else 1)*cos(a*pi/36),sign*r*sin(a*pi/36)) for a in range(19)],'A-DOOR',accent,.165)
   if k=='e':line([pt(i,0),pt(j-r,0)],'A-DOOR',accent,.44)
 for j in [0,1]:
  x=3.86+j*1.38
  box(x,7.82,1.29,2.7,'A-STAIR',sub,.18)
  for a in range(1,10):line([(x,7.82+.27*a),(x+1.29,7.82+.27*a)],'A-STAIR',sub,.15)
 line([(4.51,8.03),(4.51,11.16),(5.89,11.16),(5.89,8.07)],'A-STAIR',accent,.31)
 if n!=2:arrow((5.89,8.64),(5.89,8.06))
 else:arrow((4.51,8.63),(4.51,8.05))
 if notes:
  text(5.2,11.13,'下行' if n==2 else '上行',2.86,accent,True)
  for lev,x,y,t in labels:
   if lev==n:text(x,y,t,3.44 if n!=8 else 2.6,ink,True,'BD')
def garden(detail):
 box(-1.25,-6.5,15,6.5 if detail else 20,'A-SITE',teal,.48,'#E7EDDF')
 furnishings(8)
 for n,x,y,z,h,k in flora:
  if k=='tree':
   d=h*.425
   el(x,y,d,d,'L-PLANT','#78946B',.23,'#C7D7BA')
   for i in range(9):
    a=i*pi*2/9;line([(x,y),(x+cos(a)*d*.48,y+sin(a)*d*.48)],'L-PLANT','#91AC80',.14)
   el(x,y,.16,.16,'L-PLANT',teal,.25,teal)
 for a,b in [(-1.25,.12),(3.76,4.46),(5.61,13.75)]:box(a,-6.5,b-a,.18,'A-SITE',ink,.26,ink)
 for x in [.21,3.67]:line([(x,-6.34),(x,-4.61)],'A-DOOR',ink,.59)
 for y in [-6.06,-.34]:box(.16,y,3.63,.10,'P-STORM',teal,.21,teal)
 if detail:
  for x,y,t in [(7.66,-2,'临池坐凳'),(11,-2.27,'观赏鱼池'),(7.27,-5,'多年生花圃'),(10.35,-5.3,'双畦菜地'),(13.08,-5.92,'工具柜'),(13.07,-4.82,'取水台'),(1.86,-3.38,'直入车道'),(5.02,-3,'步径'),(9,-3.77,'汀步')]:text(x,y,t,2.88,ink,True,'BD')
 else:
  for x,y,t in [(7.65,-1.84,'坐凳'),(11,-2.31,'鱼池'),(7.23,-5.34,'花圃'),(10.5,-5.27,'菜畦'),(12.97,-4.93,'取水')]:text(x,y,t,2.53,teal,True)
 for x,t in [(1.93,'车行'),(5.03,'入户')]:
  arrow((x,-6.97),(x,-5.87));text(x,-7.36,t,2.86,accent)

start(1,'总平面与到达','SITE PLAN',100,(6.25,3.42),[
 ('朝南开门','假设南侧有通行道路。车行门与步行门分开，车库在西，起居在东。来客沿步径进玄关，不穿过车库。'),
 ('地块分配','前院 97.50 ㎡，后院 22.50 ㎡，东西侧通道共 30.00 ㎡。庭院面积含硬地和通道。'),
 ('体量控制','地下及首、二层各 150 ㎡。三层围合 92.50 ㎡。地上合计 392.50 ㎡，含地下合计 542.50 ㎡。按外轮廓估算，未计外挑。'),
 ('先核地界','两侧各留 1.25 m，北侧留 1.50 m。退距、开窗、出檐、层数与地下室可建性均须当地核定。')],('300 ㎡   /   50%','宅基地面积   /   首层占地比例'))
garden(False);building(0,False)
for x,y,t in [(2,3,'车库'),(5.1,1.2,'入口'),(9.5,2.4,'会客'),(5.23,9.41,'楼梯'),(8,9.42,'餐厅'),(2,9.5,'工作室'),(10.9,6.43,'茶室'),(10.94,10.16,'厨房')]:text(x,y,t,2.82,ink,True)
dim([-1.25,0,12.5,13.75],14.15);dim([-1.25,13.75],15.03);dim([-6.5,0,12,13.5],-2.01,True);dim([-6.5,13.5],-2.93,True)
text(9.38,-7.45,'南侧道路  /  宽度待测',3.14,sub);end()
start(2,'南庭院放大平面','GARDEN',65,(6.25,-3.16),[
 ('入户与停车','车行门柱间 3.64 m，图示双扇内开，开启后需扣除门扇厚度。步行门净距 1.15 m。大门前与车库口各设一道截水沟。'),
 ('一条园艺动线','东南角工具柜邻洗手取水台。向西依次是两畦 1.10 × 1.78 m 菜地和花圃。菜畦间留 0.69 m 操作空隙，乔木靠边布置。'),
 ('在水边坐下','木坐凳正对花境，东侧设 2.69 × 1.86 m 抬高式观赏池。预留防护盖网、检修、循环过滤与溢流，池体深度另定。'),
 ('庭院铺装','入口防滑浅色石材，车道耐压铺装。场地坡度应根据院门道路和排水接点实测标高确定。')],('97.50 ㎡','前院   /   15.00 m × 6.50 m'))
old=symbols[:];symbols[:]=[a for a in old if a[0]==8 and a[2]<0];oldf=flora[:];flora[:]=[a for a in oldf if a[2]<0]
garden(True);symbols[:]=old;flora[:]=oldf
line([(0,0),(12.5,0)],'A-WALL',ink,.85)
for x,t in [(1.94,'车库卷门'),(4.92,'玄关'),(9.32,'客厅落地窗')]:text(x,.43,t,3.31,ink)
dim([-1.25,.12,3.76,4.46,5.61,13.75],-8.1);dim([-1.25,13.75],-8.68)
dim([-6.5,0],-1.76,True);dim([-1.25,0,3.8,6.45,12.5,13.75],1.61)
end()
floors=[
('地下层平面','LOWER GROUND','−3.300 m','150.00 ㎡   /   层高 3.30 m',[
('安静的备用空间','手作长桌居中，西侧家用储藏、东侧换季收纳。影音室和设备间各自设门，地下层不安排卧室。'),
('设备与管线','设备间靠近首层客卫一侧，预留集水、排水提升、除湿及新风机位。风井和独立对外进排风口需结合庭院深化。'),
('垂直交通','楼梯贯通四层。图示折返双跑，地下至一层暂按 20 级等分。扶手、平台、净高与疏散须专项复核。'),
('地下工程前提','本层仅为功能预留。实施前先查地下水、地质和邻房基础，确定支护、防水、抗浮及第二疏散条件。')]),
('一层平面','GROUND FLOOR','±0.000 m','150.00 ㎡   /   层高 3.60 m',[
('车与人分流','车库约 3.52 × 6.08 m 净空，门洞 3.15 m。内门通玄关。车库防火分隔、门及独立排风由专项设计确定。'),
('从会客到围桌','玄关借木格栅挡住直视客厅的视线，向北绕过电视墙到餐区。茶室双面移门，开合之间可与客厅连用。'),
('厨房与餐厅','餐区四人桌靠近厨房推拉门。水槽朝北、灶具靠东，南侧设备餐台。设备和冰箱位置待厨电选型后校核。'),
('工作与家务','北侧工作室独立开门，客卫从走道进入。楼梯从内厅起步，暂按 20 级等分。')]),
('二层平面','PRIVATE FLOOR','+3.600 m','150.00 ㎡   /   层高 3.30 m',[
('三间卧室','南向主卧和南次卧共享庭院景观，北次卧留作家人或访客使用。共用卫生间从西侧短廊进入。'),
('主卧套间','入口先到床头背景墙后侧的短廊，沿短廊进入衣帽间和主卫，起夜不用穿过公共区域。'),
('家庭厅','楼梯东侧布置家庭厅，兼作阅读和晚间起居。西南侧书廊布置工作台，立面以竖向格栅遮挡。'),
('设备预留','西侧公卫对位一层客卫。主卫位于茶室上方，预留向东侧设备带排水的空间，排水及降板需专项核对。')]),
('三层与露台平面','ROOF TERRACE','+6.900 m','92.50 ㎡ 围合   /   57.50 ㎡ 露台',[
('把南面留给阳光','建筑退进 4.60 m，保留整面宽的南向露台。西侧摆休闲沙发，东侧放双躺椅，中央保留开阔通道。'),
('动静分区','西侧为电竞房，东南是健身房，东北为避光收藏室，从健身房进入。藏品需控湿、防晒，器械下方需隔振。'),
('露台与洗衣','梯厅西侧设独立通道通往洗衣位，向南直达晾晒区。露台排水设主排和备用溢流，细部与室内完成面统一深化。'),
('结构复核','护栏、栽植池、运动器械、收藏柜和设备荷载均是专项核算项。屋面检修通道及节点未定。')])]
for n,(name,en,z,f,notes) in enumerate(floors,-1):
 start(n+4,name,en,75,(6.25,5.92),notes,(z,f))
 building(n)
 dim([0,3.8,6.6,12.5],12.64);dim([0,12.5],13.35)
 dims=[[0,4,8.7,12.5],[0,3.8,6.45,12.5],[0,4.47,6.6,12.5],[0,3.8,6.6,12.5]][n+1]
 dim(dims,-.85);dim([0,12.5],-1.55)
 dim([[0,5.9,7.8,12],[0,6.36,8.44,12],[0,5.3,8.16,12],[0,4.6,7.8,12]][n+1],-.8,True)
 dim([0,12],-1.52,True);dim([[0,5.9,7.8,12],[0,4.95,8.32,12],[0,5.53,7.6,12],[0,4.6,8.28,12]][n+1],13.41,True)
 if n==0:arrow((4.9,-.65),(4.9,.1));arrow((1.9,-.65),(1.9,.1))
 end()
start(7,'南立面与楼梯剖面','ELEVATION  /  SECTION',125,(6.25,9.2),[
('外立面','暖白石材质感墙面，深灰金属窄边框，木色格栅强调入口。客厅朝南，二层设外侧防护，三层露台退入。'),
('高度关系','标高以首层室内完成面为基准。二层 +3.600 m，三层 +6.900 m，屋面基准 +10.200 m。外檐与女儿墙另计。'),
('折返楼梯','剖面沿进深展开示意。两跑各 10 级，梯段投影约 2.70 m。首层暂按 180 mm 等分，其余按 165 mm 等分，非定型做法。'),
('表达边界','未展开基础、结构梁、保温层和节点。窗高、栏杆、楼梯净空及防水收口应结合所在地要求复核。')],('3 + 1','地上三层   /   地下一层'),False)
def eb(x,y,w,h,fc=sand,l=.24):box(x,y,w,h,'A-ELEV',ink,l,fc)
for n in [0,1,2]:
 z=base[n]+11.35;h=base[n+1]-base[n]
 eb(0,z,12.5,h)
 for lev,v,u,i,j,k,t in openings:
  if lev!=n or v or u>.2+(4.6 if n==2 else 0):continue
  eb(i,z,j-i,2.65 if k=='g' else 2.82,'#C8DBDB' if k in 'ws' else '#AF8C68')
  if k in 'ws':
   for a in range(1,ceil((j-i)/1.42)):line([(i+(j-i)*a/ceil((j-i)/1.42),z),(i+(j-i)*a/ceil((j-i)/1.42),z+2.82)],'A-ELEV')
  if k=='g':
   for a in range(1,21):line([(i,z+a*.125),(j,z+a*.125)],'A-ELEV',sub,.105)
 if n==1:
  for a in range(16):eb(4.31+a*.135,z,.07,3,'#946543',.1)
 if n==2:
  for a in range(11):line([(.12+1.224*a,z),(.12+1.224*a,z+1.25)],'A-ELEV')
  line([(0,z+1.25),(12.5,z+1.25)],'A-ELEV',ink,.45)
 eb(-.12,z+h-.39,12.74,.42,'#F2F1EC')
line([(-2,11.35),(14,11.35)],'A-ELEV',ink,.6);text(-4.91,16.42,'南立面',3.6,accent)
for a in [-1,0,1,2,3]:
 z=base[a]+.24
 line([(-.45,z),(14.95,z)],'A-GRID',light,.15,1.21)
 text(16.43,z,('%+.3f'%base[a]) if a else '±0.000',3.05,ink)
 if a!=3:
  w=base[a+1]-base[a]
  for x in ([0,12] if a!=2 else [4.6,12]):eb(x,z,.2,w,ink)
  for j in range(2):
   for i in range(10):
    h0=z+(j*10+i)*w/20;x=7.82+(.27*(i if not j else 9-i))
    line([(x if not j else x+.27,h0),(x if not j else x+.27,h0+w/20),(x+.27 if not j else x,h0+w/20)],'A-STAIR',teal,.32)
  eb(10.52,z+w/2-.15,1.48,.15,ink)
  if a!= -1:text(3.7 if a!=2 else 6.1,z+1.4,['玄关','书廊','梯厅'][a],2.9,sub)
  else:text(3.7,z+1.36,'手作区',2.9,sub)
 if a==-1 or a==3:eb(0 if a==-1 else 4.6,z-.2,12.2 if a==-1 else 7.6,.2,ink)
 else:eb(0,z-.2,7.82,.2,ink)
text(-4.91,4.51,'南北剖面',3.6,accent);dim([-.0+.24-3.3,.24,3.84,7.14,10.44],-1,True);end()
start(8,'给排水与园艺用水','WATER STRATEGY',100,(6.25,3.42),[
('蓝线   /   给水','假设东南角进水，表后分支。取水台下设独立关断，台旁接软管卷盘，菜地预留滴灌。鱼池补水采用断流隔离。'),
('绿线   /   雨水','屋面和露台分区排水至外侧立管，院面向两道截水沟与雨水口找坡。先沉砂，再接核准雨水去向。鱼池溢流单独核定。'),
('棕线   /   污废水','东西湿区分别汇集。厨房隔油、洗手台存水弯、检查井及清扫口待深化。地下集水须按水质分流，提升与防倒灌另计。'),
('落地条件','先测道路、接管及地下水标高，查明是否有市政管网。无管网须另做合规处理方案。此图不确定管径、坡度及埋深。')],('给水  /  雨水  /  污废水','系统关系示意   ·   不作施工放线'))
garden(False);box(0,0,12.5,12,'A-WALL',ink,.44,'#F6F5F0')
for y in [4.6,8.32]:line([(0,y),(12.5,y)],'A-GRID',light,.22,1.2)
for x,y,w,h in [(.4,6.4,2.2,1.9),(9.5,8.87,2.61,2.69),(9.5,5.35,2.61,2.22),(.4,9,2.36,2.41)]:
 box(x,y,w,h,'A-GRID',light,.22,'#E3E9E3')
def pipe(pts,k):
 L,c=[('P-WATER','#23659E'),('P-STORM','#148576'),('P-WASTE','#B1552B')][k]
 line(pts,L,c,.52,1 if k==1 else 0)
 for x,y in [pts[0],pts[-1]]:el(x,y,.27,.27,L,c,.34,'#FFFFFF')
for pts in [[(13.5,-6.27),(13.5,12.79),(-.4,12.79),(-.4,7.25),(.62,7.25)],[(13.5,10.02),(11.9,10.02)],[(13.5,6.34),(11.94,6.34)],[(13.5,-4.92),(13,-4.92)],[(13.5,-3.57),(11.97,-3.57),(11.97,-4.66)]]:pipe(pts,0)
for pts in [[(12.5,11.88),(12.74,11.88),(12.74,.56),(12.74,-.57),(12.74,-3.98),(6.04,-3.98),(6.04,-6.37)],[(.1,11.87),(-.88,11.87),(-.88,-.34),(3.6,-.34),(3.6,-6.06),(6.04,-6.06)],[(.2,-6.06),(3.6,-6.06)],[(.39,4.6),(-.88,4.6)],[(12.31,4.6),(12.74,4.6)]]:pipe(pts,1)
for pts in [[(.59,7.68),(-.12,7.68),(-.12,-.94),(-.14,-6.21)],[(11.92,10.44),(13.12,10.44),(13.12,-3.29),(12.18,-3.29),(12.18,-6.27)],[(11.86,6.78),(13.12,6.78)],[(12.96,-5.13),(12.18,-5.13)]]:pipe(pts,2)
for x,y,t in [(1.55,6.96,'西湿区'),(1.52,10.25,'地下设备'),(10.58,10.12,'厨房'),(10.59,6.52,'二层主卫'),(6.25,2.44,'露台投影'),(6.28,9.16,'上部屋面'),(6.32,-7.45,'雨水待接'),(12.61,-7.24,'水表与污水井'),(-.13,-7.25,'污水井')]:text(x,y,t,2.82,ink,True)
for x in [2.64,9.85]:
 arrow((5.88 if x<5 else 6.51,3.2),(x,3.2),teal)
end()
P.save();M.dxf.extmin=(-15500,-14000,0);M.dxf.extmax=(380000,24000,0);doc.set_modelspace_vport(height=240000,center=(181000,3800));doc.saveas(D+'Courtyard.dxf')
print('sheets',len(M),'entities',len(doc.audit().errors),'errors')



