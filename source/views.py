import bpy,sys,os
from mathutils import Vector
sc=bpy.context.scene;cam=sc.camera
def shot(name,loc,tgt=None,lens=30,e=0,W=1600,H=1000,sam=7,shift=0):
 if 'test' in sys.argv:W=736;H=460;sam=3
 if tgt==None:
  cam.data.type='PANO';cam.data.panorama_type='EQUIRECTANGULAR';tgt=(loc[0],loc[1]+1,loc[2]);W=2688;H=1344;sam=5
 else:cam.data.type='PERSP'
 cam.location=loc;cam.rotation_euler=(Vector(tgt)-cam.location).to_track_quat('-Z','Y').to_euler()
 cam.data.lens=lens;cam.data.shift_y=shift;sc.render.resolution_x=W;sc.render.resolution_y=H;sc.view_settings.exposure=e;sc.cycles.samples=sam
 sc.render.filepath=os.path.abspath(('' if 'test' in sys.argv else 'House/media/')+name+'.jpg')
 print('VIEW',name,flush=True);bpy.ops.render.render(write_still=True)
shots=dict(front=((15.6,-20.7,5.7),(6,1.1,5.7),30,-.52,1920,1200,8,-.05),living=((11.85,4.57,1.42),(7.55,1.44,1.42),20,.62),court=((12.65,-4.28,1.68),(7.06,-.99,1.68),19,-.45,1680,1050,8,-.025),master=((11.86,.65,5.04),(9.11,3.73,5.04),20,.78),tea=((9.65,5.27,1.32),(11.24,7.37,1.32),17,.94),roof=((11.02,.54,8.42),(3.77,3,8.42),21,-.3),aerial=((-6,-17,20),(6,2,2.8),26,-.43),p1=((5.06,-4.15,1.55),None,0,-.33),p2=((8.2,3.65,1.5),None,0,.72),p3=((7.73,1.69,5.1),None,0,.72),p4=((5.48,2.35,8.45),None,0,-.2),p5=((7.61,7.01,1.53),None,0,1.3))
shots.update(game=((2.18,5.01,8.48),(1.04,7.23,8.14),20,.48,1536,960,8),collection=((9.5,8.48,8.56),(9.5,11.77,8.35),16,.59,1536,960,9),cinema=((11.81,8.35,-1.78),(7.83,10.03,-1.82),21,2.36,1536,960,9),gym=((7.02,7.79,8.42),(10.76,6.23,8.1),21,-.18,1536,960,8))
for i in sys.argv[sys.argv.index('--')+1:]:
 for k in (['game','collection','cinema','gym'] if i=='test' else [i]):shot(k,*shots[k])



