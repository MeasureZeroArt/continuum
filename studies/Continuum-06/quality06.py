import bpy as b,os,sys,colorsys
from math import *
from mathutils import Vector
L,M,disp,samples,den,name=sys.argv[sys.argv.index('--')+1:];L=int(L);M=int(M);mode='both';form='B';rig='East';w=9216
b.ops.wm.read_factory_settings(use_empty=True);s=b.context.scene;s.render.engine='CYCLES';c=s.cycles;p=b.context.preferences.addons['cycles'].preferences;p.compute_device_type='CUDA';p.get_devices()
for d in p.devices:d.use=d.type=='CUDA'
c.device='GPU';c.samples=int(samples);c.use_denoising=True;c.max_bounces=32;c.transmission_bounces=28;c.glossy_bounces=10;c.diffuse_bounces=3;c.sample_clamp_indirect=30;c.blur_glossy=.025;c.use_adaptive_sampling=False
s.render.resolution_x=w;s.render.resolution_y=w*9//32;s.render.resolution_percentage=100;s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.render.image_settings.color_depth='16';s.render.image_settings.color_mode='RGB';s.world=b.data.worlds.new('Night');s.world.color=(.012,.015,.024)
def mat(n):
 m=b.data.materials.new(n);m.use_nodes=True;return m,m.node_tree.nodes['Principled BSDF'].inputs
def point(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
angle,height={'Straight':(0,7.6),'Front':(0,7.6),'Low':(0,4.3),'East':(14,5.1),'West':(-14,5.1),'Arc':(0,7.6)}[rig]
rad=radians(angle);b.ops.object.camera_add(location=(23*sin(rad),-23*cos(rad),height));cam=b.context.object;point(cam,(0,0,1.08));cam.data.lens=60;s.camera=cam
b.ops.mesh.primitive_plane_add(size=200);floor=b.context.object;m,f=mat('Graphite');f['Base Color'].default_value=(.002,.003,.005,1);f['Roughness'].default_value=.295;f['Specular IOR Level'].default_value=.14;floor.data.materials.append(m)
def panel(n,xyz,t,dx,dy,power):
 b.ops.mesh.primitive_plane_add(size=1,location=xyz);o=b.context.object;o.name=n;point(o,t);o.scale=(dx,dy,1);m,_=mat(n);nt=m.node_tree;e=nt.nodes.new('ShaderNodeEmission');e.inputs[1].default_value=power;nt.links.new(e.outputs[0],nt.nodes['Material Output'].inputs[0]);o.data.materials.append(m)
 if n=='Silk':
  tex=nt.nodes.new('ShaderNodeTexCoord');g=nt.nodes.new('ShaderNodeVectorMath');g.operation='DISTANCE';g.inputs[1].default_value=(.5,.5,0);nt.links.new(tex.outputs['UV'],g.inputs[0]);ramp=nt.nodes.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=(1,1,1,1);ramp.color_ramp.elements[1].position=.49;ramp.color_ramp.elements[1].color=(0,0,0,1);ramp.color_ramp.interpolation='EASE';nt.links.new(g.outputs['Value'],ramp.inputs[0]);nt.links.new(ramp.outputs[0],e.inputs[0])
 else:
  tex=nt.nodes.new('ShaderNodeTexCoord');xyz=nt.nodes.new('ShaderNodeSeparateXYZ');nt.links.new(tex.outputs['UV'],xyz.inputs[0]);mul=nt.nodes.new('ShaderNodeMath');mul.operation='MULTIPLY'
  for i in range(2):
   ramp=nt.nodes.new('ShaderNodeValToRGB');r=ramp.color_ramp;r.interpolation='EASE';r.elements[1].color=(0,0,0,1)
   for pos in (.24,.76):r.elements.new(pos).color=(1,1,1,1)
   nt.links.new(xyz.outputs[i],ramp.inputs[0]);nt.links.new(ramp.outputs[0],mul.inputs[i])
  nt.links.new(mul.outputs[0],e.inputs[0]);e.inputs[1].default_value=power*1.62
panel('Silk',(-1,7,5.4),(0,0,2),21,5.2,9)
panel('Edge',(-10,-1,2.6),(0,0,1),.29,5,29)
panel('Blade',(11,1,3),(0,0,1),.5,6,17)
panel('Strip',(-3,-6,5),(0,0,1),7,.12,10)
panel('White line',(-1,4,3.5),(0,0,1),11,.12,35)
panel('Spine',(-1,1,6),(0,0,0),13,1.6,5)
panel('Key',(1,2,4),(0,0,1),12,.45,20)
panel('Edge II',(-12,3,3),(0,0,1),.7,4,24)
panel('Softbox',(13,4,3),(0,0,1),2.4,6,38)
panel('Long light',(12,-3,3),(0,0,1),1.15,6,2.4)
panel('Bounce',(-12,-2,3),(0,0,1),1.3,6,3)
panel('High',(1,3.5,4.6),(0,0,1),13,.58,7)
def hue(t):
 stops=[(0,.87),(.22,.69),(.40,.55),(.52,.51),(.56,.46),(.60,.195),(.78,.064),(1,-.063)]
 for (a,x),(d,y) in zip(stops,stops[1:]):
  if t<=d:return (x+(y-x)*(t-a)/(d-a))%1

N={'A':39,'B':31,'C':47}[form]
for i in range(N):
 t=i/(N-1);a=2*t-1;u=pi*t;x=5.12*a
 h=.2+2.39*sin(u+.21*sin(u))**1.52+.035*a;y=0;k=.48
 R=14 if rig=='Arc' else 23
 V=[];F=[];K=2*(M+1)
 for j in range(L+1):
  z=h*j/L;r=j/L;dx=.64*a*z-.10*z*z;dep=.77*(1-.96*r**2);lean=k+.32*z
  for sign,side in [(-1,-1)]+[(1,-1+2*q/M) for q in range(M+1)]+[(-1,1-2*q/M) for q in range(M)]:
   v=side*dep;theta=(x+dx+lean*v+sign*.049)/R;V.append(((R+v)*sin(theta),(R+v)*cos(theta)-R,z))
  if j:
   for l in range(K):q=K*(j-1);n=(l+1)%K;F.append((q+l,q+n,q+K+n,q+K+l))
 F.extend([tuple(reversed(range(K))),tuple(range(K*L,K*L+K))]);me=b.data.meshes.new('Optical fin');me.from_pydata(V,[],F);me.update();o=b.data.objects.new('Fin %02d'%i,me);s.collection.objects.link(o)
 for face in me.polygons:face.use_smooth=True
 be=o.modifiers.new('Polished perimeter','BEVEL');be.width=min(.016,h/160) if form!='B' else min(.013,h/160);be.use_clamp_overlap=False;be.segments=24 if L>60 else 7;be.angle_limit=.48;be.harden_normals=True
 m,f=mat('Crystal %02d'%i);f['Roughness'].default_value= .008;f['IOR'].default_value=1.58;f['Transmission Weight'].default_value=1;f['Transmission Dispersion Scale'].default_value=int(mode in ('prism','both','flint'));f['Transmission Dispersion Abbe Number'].default_value=18 if mode=='flint' else 39
 if mode in ('ink','both'):
  nt=m.node_tree;v=nt.nodes.new('ShaderNodeVolumeAbsorption');v.inputs['Color'].default_value=(*colorsys.hsv_to_rgb(hue(t),.99,1),1);v.inputs['Density'].default_value=5.7;nt.links.new(v.outputs[0],nt.nodes['Material Output'].inputs['Volume'])
 f['Transmission Dispersion Scale'].default_value=float(disp);o.data.materials.append(m)
c.device='GPU' if any(d.use for d in p.devices) else 'CPU';c.use_denoising=bool(int(den));R=s.render;R.use_border=True;R.use_crop_to_border=True
assert c.device=='GPU'
from mathutils.bvhtree import BVHTree
b.context.view_layer.update();g=b.context.evaluated_depsgraph_get();trees=[BVHTree.FromObject(o,g) for o in s.objects if o.name.startswith('Fin ')];assert len(trees)==31 and not any(tree.overlap(prev) for i,tree in enumerate(trees) for prev in trees[:i]);print('Clearance OK')
R.use_border=False;R.use_crop_to_border=False;R.filepath='//'+name+'.png';b.ops.wm.save_as_mainfile(filepath=os.path.abspath(name+'.blend'),compress=True);R.use_border=True;R.use_crop_to_border=True
for label,x,y in [('cyan',4070,1300),('violet',3010,520),('amber',6110,1520)]:
 ww,hh=376,216
 R.border_min_x=(x+.1)/9216;R.border_max_x=(x+ww+.1)/9216;R.border_min_y=(2592-y-hh+.1)/2592;R.border_max_y=(2592-y+.1)/2592;R.filepath=os.path.abspath(name+'-'+label+'.png');b.ops.render.render(write_still=True)
