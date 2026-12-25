import bpy as b,sys,os
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree
from math import radians
s=b.context.scene;c=s.cycles;r=s.render;cam=s.camera;p=b.context.preferences.addons['cycles'].preferences;p.compute_device_type='CUDA';p.get_devices()
for d in p.devices:d.use=d.type=='CUDA' and '4080' in d.name
assert any(d.use for d in p.devices);c.device='GPU';c.samples=32;c.use_denoising=True;c.use_adaptive_sampling=True;c.adaptive_threshold=.045;c.adaptive_min_samples=12
fins=[o for o in s.objects if o.name.startswith('Fin ')];assert len(fins)==31
for o in s.objects:
 if o not in fins and o.name not in ('Plane','Camera'):o.visible_camera=False
r.use_border=False;r.resolution_percentage=100;r.image_settings.color_depth='16';cam.data.sensor_fit='HORIZONTAL';cam.data.sensor_width=36
# Feather the stage into black beyond the sculpture, both toward camera and horizon.
m=b.data.materials['Graphite'];nt=m.node_tree;nodes=nt.nodes
sep=nodes.new('ShaderNodeSeparateXYZ');nt.links.new(nodes.new('ShaderNodeNewGeometry').outputs['Position'],sep.inputs[0]);ab=nodes.new('ShaderNodeMath');ab.operation='ABSOLUTE';nt.links.new(sep.outputs['Y'],ab.inputs[0]);fade=nodes.new('ShaderNodeMapRange');fade.interpolation_type='SMOOTHERSTEP';fade.inputs[1].default_value=1.05;fade.inputs[2].default_value=4.1;nt.links.new(ab.outputs[0],fade.inputs[0]);mix=nodes.new('ShaderNodeMixShader');nt.links.new(fade.outputs[0],mix.inputs[0]);nt.links.new(nodes['Principled BSDF'].outputs[0],mix.inputs[1]);dark=nodes.new('ShaderNodeEmission');dark.inputs[0].default_value=(.009,.009,.011,1);nt.links.new(dark.outputs[0],mix.inputs[2]);nt.links.new(mix.outputs[0],nodes['Material Output'].inputs[0]);s.world.color=(.009,.009,.011)
b.ops.mesh.primitive_plane_add(size=200,location=(0,16,0),rotation=(radians(90),0,0));wall=b.context.object;wall.name='Backdrop';wm=b.data.materials.new('Velvet');wm.use_nodes=True;wall.data.materials.append(wm);nt=wm.node_tree;em=nt.nodes.new('ShaderNodeEmission');em.inputs[0].default_value=(.009,.009,.011,1);nt.links.new(em.outputs[0],nt.nodes['Material Output'].inputs[0]);wall.visible_glossy=False;wall.visible_transmission=False;wall.visible_diffuse=False
base=cam.matrix_world.copy();scale=1
for name,h,roll,fill,cy,focus in [('A',1,0,.79,.49,False),('B',1.29,0,.79,.49,False),('C',1.53,0,.79,.49,False),('D',1,-76,.64,.526,False),('E',1,67,.93,.52,False),('F',1.18,-34,2.6,.60,True)]:
 if name not in sys.argv:continue
 phone=name in 'DEF';w,y=(560,1200) if phone else (960,600);r.resolution_x=w;r.resolution_y=y
 for o in fins:o.data.transform(Matrix.Diagonal((1,1,h/scale,1)));o.data.update()
 for o in s.objects:
  if o not in fins and o.name not in ('Plane','Camera'):o.location.z*=(h/scale)**(1 if o.name in ("Key","White line","High","Spine") else .28)
 scale=h;cam.matrix_world=base@Matrix.Rotation(radians(roll),4,'Z');b.context.view_layer.update();g=b.context.evaluated_depsgraph_get();trees=[BVHTree.FromObject(o,g) for o in fins];assert not any(t.overlap(a) for i,t in enumerate(trees) for a in trees[:i]);inv=cam.matrix_world.inverted();ps=[inv@v.co for o in fins for v in o.data.vertices];xx=[-v.x/v.z for v in ps];yy=[-v.y/v.z for v in ps];ratio=w/y;k=fill/((max(yy)-min(yy))*ratio if phone and not focus else (max(xx)-min(xx)));cam.data.lens=36*k;cam.data.shift_x=k*(max(xx)+min(xx))/2;cam.data.shift_y=k*(max(yy)+min(yy))/2+(cy-.5)/ratio
 if focus:cam.data.shift_x-=.20
 if phone:r.resolution_x=840;cam.data.lens/=1.5;cam.data.shift_x/=1.5;cam.data.shift_y/=1.5
 print(name,cam.data.lens,cam.data.shift_x,cam.data.shift_y,flush=True);r.filepath='//'+name+'.png';b.ops.wm.save_as_mainfile(filepath=os.path.abspath(name+'.blend'),compress=True);b.ops.render.render(write_still=True)