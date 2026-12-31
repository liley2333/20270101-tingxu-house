import sys,bpy,os,time
from pathlib import Path
from mathutils import Vector
base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base/'source'))
from rooms import rooms
sc=bpy.context.scene
cam=sc.camera
cam.data.type='PANO';cam.data.panorama_type='EQUIRECTANGULAR'
sc.render.resolution_percentage=100
sc.render.image_settings.quality=92
sc.render.use_persistent_data=True
sc.cycles.max_bounces=4;sc.cycles.diffuse_bounces=2;sc.cycles.glossy_bounces=1
sc.cycles.use_denoising=True
sc.render.image_settings.file_format='JPEG'
args=sys.argv[sys.argv.index('--')+1:]
out=base/'media/tour'
out.mkdir(exist_ok=True)
for key,n,label,x,y,az,el,exp in rooms:
 if key.startswith('p') and len(key)==2:continue
 path=out/(key+'.jpg')
 if args and key not in args:continue
 if not args and path.exists():continue
 print('NODE',key,time.strftime('%H:%M:%S'),flush=True)
 cam.location=(x,y,{-1:-3.3,0:0,1:3.6,2:6.9}[n]+1.5)
 cam.rotation_euler=Vector((0,1,0)).to_track_quat('-Z','Y').to_euler()
 cam.data.shift_y=0
 sc.render.resolution_x=2688;sc.render.resolution_y=1344
 sc.cycles.samples=3
 if n==-1:
  # The surrounding terrain would otherwise cover the recessed lights in the basement.
  bpy.data.collections['Landscape'].hide_render=True
  for light in bpy.data.collections['B1 Store'].objects:
   if light.type=='LIGHT':
    light.data.energy=45 if light.location.x>8 and light.location.y>8 else 156
  exp=.80 if key!='cinema' else 1.15
 sc.view_settings.exposure=exp
 sc.render.filepath=str(path)
 bpy.ops.render.render(write_still=True)


