from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics as fonts
from reportlab.lib.colors import HexColor
from reportlab.lib.units import mm
from pypdf import PdfWriter,PdfReader
from pathlib import Path
from PIL import Image
fonts.registerFont(TTFont('CN','C:/Windows/Fonts/msyh.ttc'))
fonts.registerFont(TTFont('BD','C:/Windows/Fonts/msyhbd.ttc'))
fonts.registerFont(TTFont('ST','C:/Windows/Fonts/simsun.ttc'))
P=Canvas('Portfolio-pages.pdf',pagesize=(420*mm,297*mm))
ink='#173831';cream='#FAF9F3';sub='#496159';rust='#97532B';brass='#D6B889'
def t(x,y,s,h=4,c=ink,f='CN'):
 P.setFillColor(HexColor(c));P.setFont(f,h);P.drawString(x,y,s)
def q(x,y,w,h,c):
 P.setFillColor(HexColor(c));P.rect(x,y,w,h,stroke=0,fill=1)
def photo(file,x,y,w,h):
 src='House/media/'+file+('.png' if file.startswith('ax') else '.jpg')
 sw,sh=Image.open(src).size;s=max(w/sw,h/sh)
 P.saveState();p=P.beginPath();p.rect(x,y,w,h);P.clipPath(p,stroke=0);P.drawImage(src,x+(w-sw*s)/2,y+(h-sh*s)/2,sw*s,sh*s,mask='auto');P.restoreState()
def page(i,section,title):
 P.scale(mm,mm);q(0,0,420,297,cream)
 q(14,273,392,.27,ink);t(14,279,'庭 序     /     COURTYARD HOUSE',3.65,ink,'BD');t(324,279,section,3.33,sub)
 t(14,12,title,3.46,sub);t(356,12,'CONCEPT     /     %02d'%i,3.48,rust)
P.scale(mm,mm);q(0,0,420,297,ink)
photo('front',0,67,420,230)
t(19,31,'庭 序',22,cream,'ST');t(20,15,'COURTYARD   HOUSE    /    01',3.89,brass)
t(124,36,'一半是家，一半是庭院。',8.3,cream,'ST');t(125,18,'宅基地 300 ㎡     /     建筑占地 150 ㎡     /     地上三层与地下一层',4.1,cream)
t(353,35,'2027 . 01 . 01',4.6,brass);t(353,18,'建筑与景观概念方案',4.23,cream)
P.showPage()
def spread(i,a,b,cat,head,kicker,lines):
 page(i,cat,head)
 photo(a,14,49,245,213);photo(b,266,145,140,117)
 t(266,124,head,10.4,ink,'ST');t(266,111,kicker,4,rust,'BD')
 for j,s in enumerate(lines):t(266,94-j*9.2,s,4.18,sub)
 t(14,31,'庭序    /    空间研究',3.65,sub);q(59,32,200,.25,'#A1ADA1')
 P.showPage()
spread(2,'aerial','court','SITE    /    LANDSCAPE','把日常留在院子里','南庭院    97.50 ㎡',[
'从南边的步行门进来，左手是车道，右手是花圃。',
'汀步沿着菜地伸向水池，尽头放取水台和工具柜。',
'紧挨客厅的长凳让人坐下歇脚，也能照看院子。',
'两侧通道连到北院，给日常维护留出空间。'])
spread(3,'living','tea','GROUND    /    HOSPITALITY','有分寸的会客空间','一层    ±0.000 m',[
'屏风和电视墙分隔入户与会客动线，沙发面向西侧。',
'茶室的两道玻璃移门连通内厅与客厅。门合上时，',
'窗外的树影仍能进入室内。餐厅靠近北侧厨房，',
'工作室安排在车库后方，中间用客卫与走道过渡。'])
spread(4,'master','roof','LIVING    /    TERRACE','给休息留出尺度','二层与三层    +3.600 m   /   +6.900 m',[
'主卧把衣帽间与主卫安排在床头墙后。',
'另两间卧室分居南北，楼梯旁的家庭厅可供共用。',
'再上一层，南向露台留出躺椅、盆栽和晾晒空间。',
'西侧坐区远离运动器械，午后也能安静读书。'])
spread(5,'game','gym','LEISURE    /    SPORTS','专注与活动','三层    两间兴趣空间',[
'电竞桌嵌入西侧凹位，层架承担收纳与局部照明。',
'洗衣位独立开门，日常家务无需穿过电竞房。',
'健身带布置在东南角，面向露台。室内使用器械，',
'天气好时可打开移门，把拉伸与休息移到户外。'])
spread(6,'collection','cinema','COLLECTING    /    MEDIA','静下来的两处空间','三层收藏室    /    地下影音室',[
'收藏室从健身房北侧进入。中央展台与两侧层架',
'之间留出走道，陈列品仅作尺度示意。',
'影音室远离卧室，低位照明减弱屏幕反光。',
'音响、吸声构造和新风系统需按设备条件深化。'])
for z in [0,2]:
 page(7+z//2,'AXONOMETRIC    /    STUDY','轴测为分层示意，墙体截低，楼梯压缩表达。尺寸以附后平面图为准。')
 for j in range(2):
  x=14+199*j;i=z+j
  h,k,a,b=[('地下层','B1     /     150.00 ㎡','设备与储藏分区，手作长桌位于中央。','本层无卧室，通风与疏散条件待核。'),('首层','01     /     150.00 ㎡','西侧停车与办公，东侧会客与餐厨。','门厅连接贯通四层的折返楼梯。'),('二层','02     /     150.00 ㎡','一间套房、两间次卧、家庭厅与书廊。','主卧设独立衣帽间和卫生间。'),('三层','03     /     92.50 ㎡ + 57.50 ㎡','电竞、健身与收藏围绕楼梯厅展开。','南侧整面宽为开敞露台。')][i]
  q(x,87,193,172,'#E9E9DE');photo('ax'+str(i),x,87,193,172)
  t(x,68,h,9.5,ink,'ST');t(x+42,69,k,4.1,rust,'BD');t(x,52,a,4.35,sub);t(x,42,b,4.35,sub)
 P.showPage()
P.save();out=PdfWriter()
for fn in ['Portfolio-pages.pdf','House/drawings/Atlas.pdf']:out.append(fn)
for i,name in enumerate(['庭序','庭院','会客与茶室','主卧与露台','电竞与健身','收藏与影音','轴测 · 地下与首层','轴测 · 二层与三层','总平面','庭院放大','地下层','首层','二层','三层','立面剖面','给排水']):out.add_outline_item(name,i)
out.add_metadata({'/Title':'庭序 · 现代乡宅建筑与庭院概念设计','/Author':'Courtyard House'})
out.write('House/drawings/Portfolio.pdf')
print(len(PdfReader('House/drawings/Portfolio.pdf').pages))

