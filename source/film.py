import cv2,numpy as np,subprocess,os,time
from PIL import Image,ImageFont,ImageDraw
from math import *
cv2.setNumThreads(3)
W,H,F=1920,1080,24
D='House/media/'
tours=[
('front','庭序','COURTYARD HOUSE     /     300 m²',5,0,0,0),
('p1','从南院入户','01     /     ARRIVAL',7,-27,53,8),
('court','花木与水庭','02     /     THE GARDEN',4,0,0,0),
('p2','会客厅','03     /     LIVING',8,96,225,-7),
('living','暖木与浅石','04     /     MATERIALS',4,0,0,0),
('p5','餐厅与内厅','05     /     DINING',6,-50,42,-6),
('tea','茶室','06     /     TEA ROOM',4,0,0,0),
('p3','二层主卧','07     /     PRIVATE FLOOR',7,-5,99,-5),
('p4','向阳露台','08     /     SUN TERRACE',8,-82,76,-5),
('aerial','庭序','COURTYARD HOUSE     /     CONCEPT     01',5,0,0,0)]
ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(F),'-i','-','-an','-c:v','libx264','-threads','4','-crf','17','-preset','veryfast','-pix_fmt','yuv420p','-movflags','+faststart',D+'Tour.mp4'],stdin=subprocess.PIPE)
X,Y=np.meshgrid(np.linspace(-1,1,W,dtype='f'),np.linspace(H/W,-H/W,H,dtype='f'))
def compose(k):
 name,title,en,sec,a,b,p=tours[k];N=sec*F
 while not os.path.exists(D+name+'.jpg'):time.sleep(2)
 img=cv2.imread(D+name+'.jpg');h,w=img.shape[:2];print(name,flush=True)
 if a!=b:
  r=radians(p);Z=1/tan(radians(42));f=Z*cos(r)-Y*sin(r)
  U=np.arctan2(X,f)*(w/(2*pi))+w/2
  V=(.5-np.arctan2(Y*cos(r)+Z*sin(r),np.hypot(X,f))/pi)*h
  U=U.astype('f');V=V.astype('f')
 overlay=Image.new('RGBA',(880,204));d=ImageDraw.Draw(overlay)
 d.text((67,35),title,font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',55),fill='white')
 d.line([(70,131),(127,131)],fill='#e2bc84',width=4);d.text((149,118),en,font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',23),fill='#faf5eb')
 al=np.asarray(overlay)[:,:,3:]/255.;rgb=(np.asarray(overlay)[:,:,2::-1]*al).astype('uint8')
 sh=np.tile((np.linspace(0,1,290)**1.7*151).astype('uint8')[:,None,None],(1,W,3))
 alpha=255-sh;alpha[-204:,:880]=(alpha[-204:,:880]*(1-al)).astype('uint8')
 for i in range(N):
  t=i/(N-1);t=t*.46+.54*(3*t*t-2*t**3)
  if a!=b:frame=cv2.remap(img,U+np.float32((a+(b-a)*t)*w/360),V,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
  else:
   z=W/w*(1+.07*(t if k%2==0 else 1-t));A=np.array([[z,0,(W-w*z)/2],[0,z,(H-h*z)*.48]])
   frame=cv2.warpAffine(img,A,(W,H),borderMode=cv2.BORDER_REFLECT)
  frame[-290:]=cv2.multiply(frame[-290:],alpha,scale=1/255)
  cv2.add(frame[-204:,:880],rgb,dst=frame[-204:,:880])
  if k==0 and i<15:frame=cv2.convertScaleAbs(frame,alpha=i/15)
  if k==len(tours)-1 and i>=N-22:frame=cv2.convertScaleAbs(frame,alpha=(N-1-i)/22)
  yield frame
prev=[];K=15
for k in range(len(tours)):
 arr=[];N=tours[k][3]*F
 for i,x in enumerate(compose(k)):
  if i<K and prev:x=cv2.addWeighted(prev[i],1-(i+1)/K,x,(i+1)/K,0)
  if i>=N-K and k!=len(tours)-1:arr.append(x)
  else:ff.stdin.write(memoryview(x))
 prev=arr
ff.stdin.close();assert ff.wait()==0;print('Done')

