import bpy as b,os,sys,colorsys
from math import *
from mathutils import Vector
rig,width,samples=sys.argv[sys.argv.index("--")+1:]; form="B";mode="both";w=int(width);name=rig+width
b.ops.wm.read_factory_settings(use_empty=True);s=b.context.scene;s.render.engine='CYCLES';c=s.cycles;p=b.context.preferences.addons['cycles'].preferences;p.compute_device_type='CUDA';p.get_devices()
for d in p.devices:d.use=d.type=='CUDA'
c.device='GPU';c.samples=int(samples);c.use_denoising=True;c.max_bounces=32;c.transmission_bounces=28;c.glossy_bounces=10;c.diffuse_bounces=3;c.sample_clamp_indirect=30;c.blur_glossy=.025;c.use_adaptive_sampling=False
s.render.resolution_x=w;s.render.resolution_y=w*9//32;s.render.resolution_percentage=100;s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.render.image_settings.color_depth='16';s.render.image_settings.color_mode='RGB';s.world=b.data.worlds.new('Night');s.world.color=(.012,.015,.024)
def mat(n):
 m=b.data.materials.new(n);m.use_nodes=True;return m,m.node_tree.nodes['Principled BSDF'].inputs
def point(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
b.ops.object.camera_add(location=(0,-23,7.6));cam=b.context.object;point(cam,(0,0,1.26));cam.data.lens=63;s.camera=cam
b.ops.mesh.primitive_plane_add(size=200);floor=b.context.object;m,f=mat('Graphite');f['Base Color'].default_value=(.002,.003,.005,1);f['Roughness'].default_value=.255;floor.data.materials.append(m)
def panel(n,xyz,t,dx,dy,power):
 b.ops.mesh.primitive_plane_add(size=1,location=xyz);o=b.context.object;o.name=n;point(o,t);o.scale=(dx,dy,1);m,_=mat(n);nt=m.node_tree;e=nt.nodes.new('ShaderNodeEmission');e.inputs[1].default_value=power;nt.links.new(e.outputs[0],nt.nodes['Material Output'].inputs[0]);o.data.materials.append(m)
 if n=='Silk':
  tex=nt.nodes.new('ShaderNodeTexCoord');g=nt.nodes.new('ShaderNodeVectorMath');g.operation='DISTANCE';g.inputs[1].default_value=(.5,.5,0);nt.links.new(tex.outputs['UV'],g.inputs[0]);ramp=nt.nodes.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=(1,1,1,1);ramp.color_ramp.elements[1].position=.49;ramp.color_ramp.elements[1].color=(0,0,0,1);ramp.color_ramp.interpolation='EASE';nt.links.new(g.outputs['Value'],ramp.inputs[0]);nt.links.new(ramp.outputs[0],e.inputs[0])
panel('Silk',(-1,7,5.4),(0,0,2),21,5.2,9)
panel('Edge',(-7.9,-1,2.6),(0,0,1),.29,5,29)
panel('Blade',(8.6,1,3),(0,0,1),.5,6,17)
panel('Strip',(-3,-6,5),(0,0,1),7,.12,10)
panel('White line',(-1,4,3.5),(0,0,1),11,.12,35)
if rig=='Opal':
 panel('Key',(-5,1,5),(0,0,1),6,1.6,12)
 panel('Softbox',(12,4,4),(0,0,1),3.5,7,18)
 panel('Spine',(1,-3,6),(0,0,1),10,.48,11)
elif rig=='Silk':
 panel('Key',(-12,4,4),(0,0,1),3,7,12)
 panel('Rear',(4,4,3.6),(1,0,1),7,.65,26)
 panel('Spine',(1,-2,6),(0,0,1),12,.26,14)
 panel('Ribbon',(8,-4,2),(0,0,1),.6,4,12)
else:
 panel('Spine',(-1,1,6),(0,0,0),13,1.6,7)
 panel('Key',(1,2,4),(0,0,1),12,.45,32)
 panel('Edge II',(-9,3,2),(0,0,1),.7,4,24)
 panel('Softbox',(11,4,2),(0,0,1),1.7,5,32)
panel('Long light',(12,-3,3),(0,0,1),1.15,6,2.4)
panel('Bounce',(-12,-2,3),(0,0,1),1.3,6,3)
panel('High',(1,3.5,4.6),(0,0,1),13,.58,7)
def hue(t):
 stops=[(0,.87),(.22,.69),(.40,.55),(.52,.51),(.575,.45),(.62,.195),(.78,.064),(1,-.063)]
 for (a,x),(d,y) in zip(stops,stops[1:]):
  if t<=d:return (x+(y-x)*(t-a)/(d-a))%1

N={'A':39,'B':31,'C':47}[form]
for i in range(N):
 t=i/(N-1);a=2*t-1;u=pi*t;x=5.12*a
 if form=='A':h=.21+2.34*sin(u)**.65*(.74+.26*cos(3.4*u+1.2));y=.57*sin(2*u);k=.62+.23*sin(2*u+.3)
 if form=='B':h=.2+2.44*sin(u)**1.5;y=.2*cos(2*u);k=.48
 if form=='C':h=.26+2.3*sin(u)**.62*(.82+.18*sin(4*u));y=.64*cos(2*u);k=.63
 V=[];F=[];L=60
 for j in range(L+1):
  z=h*j/L;r=j/L
  for sign,side in [(-1,-1),(1,-1),(1,1),(-1,1)]:
   if form=='A':dx=.24*z*z-.24*z;dep=.67*(1-.90*r**3);lean=k+.15*z
   if form=='B':dx=.64*a*z-.10*z*z;dep=.77*(1-.96*r**2);lean=k+.32*z
   if form=='C':dx=.54*sin(2.1*z+.1)-.05;dep=.51*(1-.48*r**4);lean=k-.52*z
   v=side*dep;V.append((x+dx+lean*v+sign*(.049 if form!='C' else .039),y+v,z))
  if j:
   for l in range(4):q=4*(j-1);n=(l+1)%4;F.append((q+l,q+n,q+4+n,q+4+l))
 F.extend([(3,2,1,0),tuple(range(4*L,4*L+4))]);me=b.data.meshes.new('Optical fin');me.from_pydata(V,[],F);me.update();o=b.data.objects.new('Fin %02d'%i,me);s.collection.objects.link(o)
 for face in me.polygons:face.use_smooth=True
 be=o.modifiers.new('Polished perimeter','BEVEL');be.width=min(.016,h/160) if form!='B' else min(.013,h/160);be.use_clamp_overlap=False;be.segments=7;be.angle_limit=.48;be.harden_normals=True
 m,f=mat('Crystal %02d'%i);f['Roughness'].default_value= .008;f['IOR'].default_value=1.58;f['Transmission Weight'].default_value=1;f['Transmission Dispersion Scale'].default_value=int(mode in ('prism','both','flint'));f['Transmission Dispersion Abbe Number'].default_value=18 if mode=='flint' else 39
 if mode in ('ink','both'):
  nt=m.node_tree;v=nt.nodes.new('ShaderNodeVolumeAbsorption');v.inputs['Color'].default_value=(*colorsys.hsv_to_rgb(hue(t),.99,1),1);v.inputs['Density'].default_value=5.7;nt.links.new(v.outputs[0],nt.nodes['Material Output'].inputs['Volume'])
 o.data.materials.append(m)
s.render.filepath='//'+name+'.png';b.ops.wm.save_as_mainfile(filepath=os.path.abspath(name+'.blend'),compress=True);b.ops.render.render(write_still=True)
if w>=1920:
 s.render.image_settings.file_format='OPEN_EXR';s.render.image_settings.color_depth='16';b.data.images['Render Result'].save_render(os.path.abspath(name+'.exr'))