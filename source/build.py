import bpy,os,sys,mathutils
sys.path.insert(0,os.path.dirname(os.path.realpath(__file__)))
from design import *
from mathutils import Vector as Vec
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.engine='CYCLES';sc.cycles.samples=6;sc.cycles.use_denoising=True;sc.cycles.max_bounces=5;sc.cycles.diffuse_bounces=2;sc.cycles.glossy_bounces=2;sc.cycles.transparent_max_bounces=16;sc.cycles.sample_clamp_indirect=6
bpy.context.preferences.filepaths.save_version=0;sc.render.resolution_percentage=100;sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=96
sc.world=bpy.data.worlds.new('High summer');sc.world.use_nodes=True
nodes=sc.world.node_tree.nodes;sky=nodes.new('ShaderNodeTexSky');sky.sky_type='NISHITA';sky.sun_elevation=radians(33);sky.sun_rotation=radians(145);sky.sun_intensity=.6;sky.air_density=1.1;sky.dust_density=.45
bg=nodes['Background'];sc.world.node_tree.links.new(sky.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=.23
sc.view_settings.look='AgX - Medium High Contrast'
groups={}
for n,s in zip([-1,0,1,2,3,8],['B1 Store','01 Reception','02 Private','03 Terrace','Roof','Landscape']):
 c=bpy.data.collections.new(s);sc.collection.children.link(c);groups[n]=c
def col(h):
 return tuple((int(h[i:i+2],16)/255)**2.2 for i in [0,2,4])+(1,)
palette=dict(stone='e1d7c6',oak='ba8d62',walnut='815036',iron='2d2b28',glass='abc3c5',plaster='f6f0e6',floor='ccc1ad',deck='9f7852',metal='888783',gold='c79955',china='f4f4ef',sage='687160',white='ffefc7',bark='915734',clay='bbad97',soil='342923',marble='c2b59e',cream='f4e9d5',linen='d0c2ae',rug='aea08a',frost='adbfba',marl='8c857a',screen='242525',glow='ffe2ad',neon='ffc077',grass='657045',pave='8c8983',water='29706b',leaf='57804a',coral='ef995a',hill='556863',leaf1='34461c',leaf2='69853c',leaf3='92a64b',leaf4='475b29',leaf5='a4ae63',leaf6='3f652b',pink='ce634c',yellow='edaa2e')
mats={}
for name,h in palette.items():
 m=bpy.data.materials.new(name);m.diffuse_color=col(h);m.use_nodes=True;nt=m.node_tree;N=nt.nodes.new;L=nt.links.new
 p=nt.nodes.get('Principled BSDF');p.inputs[0].default_value=col(h);p.inputs['Roughness'].default_value=.55
 if name in ('glow','neon'):
  p.inputs['Emission Color'].default_value=col(h);p.inputs['Emission Strength'].default_value=6
 if name in ['metal','gold','iron','screen','water']:
  p.inputs['Metallic'].default_value=.62;p.inputs['Roughness'].default_value=.16 if name in ('screen','water') else .32
 if name=='glass':
  mix=N('ShaderNodeMixShader');tr=N('ShaderNodeBsdfTransparent');tr.inputs[0].default_value=(.91,.95,.95,1)
  p.inputs['Metallic'].default_value=.98;p.inputs['Roughness'].default_value=.036
  mix.inputs[0].default_value=.135;L(tr.outputs[0],mix.inputs[1]);L(p.outputs[0],mix.inputs[2]);L(mix.outputs[0],nt.nodes['Material Output'].inputs[0])
 if name in ['stone','floor','oak','deck','walnut','marble','plaster','linen','rug','bark','cream','pave','grass','water','soil']:
  t=N('ShaderNodeTexCoord');vm=N('ShaderNodeVectorMath');vm.operation='MULTIPLY';vm.inputs[1].default_value=(9,8,.65) if name in ['oak','walnut','deck'] else (1,1,1)
  L(t.outputs['Object'],vm.inputs[0]);noise=N('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=1.7 if name=='marble' else 6;noise.inputs['Detail'].default_value=6
  L(vm.outputs[0],noise.inputs[0]);ramp=N('ShaderNodeValToRGB')
  for k,e in enumerate(ramp.color_ramp.elements):
   e.position=.25 if not k else .74;v=.46 if name in ['oak','walnut','marble','deck','grass','water'] else .13
   e.color=tuple(c*(1+(k*2-1)*v) for c in col(h)[:3])+(1,)
  L(noise.outputs[0],ramp.inputs[0]);L(ramp.outputs[0],p.inputs[0]);bump=N('ShaderNodeBump');bump.inputs['Strength'].default_value=.27;bump.inputs['Distance'].default_value=.013 if name=='water' else .002
  L(noise.outputs[0],bump.inputs['Height']);L(bump.outputs[0],p.inputs['Normal'])
 mats[name]=m
batches={}
def geo(n,m,vs,fs,b=0,s=False):
 V,F=batches.setdefault((n,m,b,s),([],[]));i=len(V);V.extend(vs);F.extend([tuple(k+i for k in f) for f in fs])
def rod(n,m,p,q,r,r2=None,K=7):
 if r2==None:r2=r
 u=(q-p).normalized();a=u.orthogonal().normalized();b=u.cross(a)
 vs=[j+(a*cos(i*tau/K)+b*sin(i*tau/K))*w for j,w in [(p,r),(q,r2)] for i in range(K)]
 geo(n,m,vs,[(i,(i+1)%K,K+(i+1)%K,K+i) for i in range(K)]+[list(reversed(range(K))),list(range(K,K*2))])
for n,m,s,x,y,z,w,d,h,b,a in objects:
 if s=='box':
  geo(n,m,[(x+i*w/2,y+j*d/2,z+k*h) for k in [0,1] for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],b)
 else:
  K=24 if s=='ball' else 32;J=12 if s=='ball' else 1
  vs=[]
  for j in range(J+1):
   ang=pi*j/J;f=max(.0001,sin(ang)) if J>1 else 1
   vs.extend([(x+w*.5*cos(i*tau/K)*f,y+d*.5*sin(i*tau/K)*f,z+h*.5*(1-cos(ang))) for i in range(K)])
  fs=[(i+j*K,(i+1)%K+j*K,(i+1)%K+(j+1)*K,i+(j+1)*K) for i in range(K) for j in range(J)]
  if J==1:fs.extend([list(reversed(range(K))),list(range(K,K*2))])
  geo(n,m,vs,fs,b,J>1)
def leaves(n,o,r,count,size,kind):
 for i in range(count):
  a=R(0,tau);v=R(0,1)**.333;u=R(-1,1);k=sqrt(1-u*u)
  pos=o+Vec((cos(a)*k,sin(a)*k,u*.74))*r*v
  t=R(0,tau);sz=R(.5,1.4)*size
  A=Vec((cos(t),sin(t),R(-.75,.96)))*sz;B=Vec((-sin(t),cos(t),.12))*sz*.48
  mat=random.choice(['leaf1','leaf2','leaf3','leaf4','leaf5','leaf6'] if kind!='far' else ['leaf1','leaf4','leaf2'])
  if kind=='flower' and i%5==0:mat=random.choice(['coral','pink','white','yellow'])
  geo(n,mat,[pos-A,pos+B,pos+A,pos-B,pos+Vec((0,0,.19*sz))],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)])
for n,x,y,z,h,k in flora:
 p=Vec((x,y,z))
 if k in ('tree','far','pot'):
  far=k=='far';t=p+Vec((.018,-.023,.43))*h
  rod(n,'walnut',p,t,.028*h,.014*h)
  for i in range(11 if not far else 7):
   a=i*2.4;r=R(.12,.3);z1=R(.62,.95)
   q=p+Vec((r*cos(a),r*sin(a),z1))*h
   rod(n,'walnut',t,q,.013*h,.003*h)
   for j in range(4 if not far else 1):
    u=q+Vec((R(-.12,.12),R(-.12,.12),R(-.075,.113)))*h
    rod(n,'walnut',q,u,.004*h,.001*h)
    leaves(n,u,(.13 if not far else .265)*h,99 if not far else 74,(.019 if not far else .067)*h,k)
 else:leaves(n,p+Vec((0,0,.44*h)),.49*h,117 if k!='bush' else 460,.136*h if k!='bush' else .081*h,k)
for (n,m,b,s),(vs,fs) in batches.items():
 mesh=bpy.data.meshes.new(m);mesh.from_pydata(vs,[],fs);mesh.update();ob=bpy.data.objects.new(m,mesh);groups[n].objects.link(ob);mesh.materials.append(mats[m])
 if s:mesh.polygons.foreach_set('use_smooth',[True]*len(fs))
 if b:
  mod=ob.modifiers.new('Rounded edges','BEVEL');mod.width=b;mod.segments=3;mod.harden_normals=True
for n,x,y,z,w,d,watts in lights:
 data=bpy.data.lights.new('Warm wash','AREA');data.energy=watts;data.shape='RECTANGLE';data.size=w;data.size_y=d;data.color=(1,.81,.61)
 ob=bpy.data.objects.new('Diffuse',data);groups[n].objects.link(ob);ob.location=(x,y,z)
cam=bpy.data.objects.new('Courtyard',bpy.data.cameras.new('Lens'));sc.collection.objects.link(cam);sc.camera=cam
cam.location=(14,-21,7.5);cam.rotation_euler=(Vec((6.2,2,4))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=38
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('House/model/Courtyard.blend'),compress=True)

