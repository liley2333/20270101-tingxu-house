import bpy,os,sys,bmesh
from mathutils import Vector
sc=bpy.context.scene;cam=sc.camera
cam.data.type='ORTHO';cam.data.ortho_scale=18.95
sc.render.resolution_x=1440;sc.render.resolution_y=1280;sc.render.film_transparent=True;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA';sc.cycles.samples=5;sc.view_settings.exposure=-.3
for i,(label,z) in enumerate([('B1',-3.3),('01',0),('02',3.6),('03',6.9)]):

 for c in bpy.data.collections:
  c.hide_render=not c.name.startswith(label)
  if c.hide_render:continue
  for ob in c.objects:
   if ob.type!='MESH':ob.hide_render=True;continue
   if ob.name.startswith(('glow','neon')):ob.hide_render=True;continue
   bm=bmesh.new();bm.from_mesh(ob.data);drop=[]
   for v in bm.verts:
    if v.tag:continue
    v.tag=True;part=[v]
    for vv in part:
     for e in vv.link_edges:
      nxt=e.other_vert(vv)
      if not nxt.tag:nxt.tag=True;part.append(nxt)
    low=min(vv.co.z for vv in part)
    stair=all(3.81<vv.co.x<6.59 and 7.75<vv.co.y<11.85 for vv in part)
    if not stair and low>=z+1.3:drop.extend(part);continue
    for vv in part:
     if stair:vv.co.z=z+(vv.co.z-z)*.38
     else:vv.co.z=min(vv.co.z,z+1.32)
   bmesh.ops.delete(bm,geom=drop,context='VERTS')
   bm.to_mesh(ob.data);bm.free()
 cam.location=(12.25,-10,z+27);cam.rotation_euler=(Vector((6.25,5.88,z+.52))-cam.location).to_track_quat('-Z','Y').to_euler()
 sc.render.filepath=os.path.abspath('House/media/ax%d.png'%i);bpy.ops.render.render(write_still=True)



