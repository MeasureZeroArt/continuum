import bpy as b,sys,math,os
from mathutils import Vector,Matrix
s=b.context.scene;r=s.render;c=s.cycles;a=s.camera
assert len([o for o in s.objects if o.name.startswith('Fin ')])==31
p=b.context.preferences.addons['cycles'].preferences;p.compute_device_type='CUDA';p.get_devices()
for d in p.devices:d.use=d.type=='CUDA' and '4080' in d.name
assert any(d.use for d in p.devices)
c.device='GPU';c.samples=24;c.use_adaptive_sampling=False;c.use_denoising=True;c.use_animated_seed=False;c.seed=12
r.use_compositing=False;r.use_persistent_data=True;r.resolution_percentage=100;r.resolution_x=288;r.resolution_y=512;r.fps=24;r.image_settings.file_format='PNG';r.image_settings.color_depth='8';r.image_settings.color_mode='RGB';r.use_stamp=False
s.frame_start=1;s.frame_end=192;a.data.lens=90;a.data.shift_x=a.data.shift_y=0;a.rotation_mode='QUATERNION'
for i in range(192):
 t=i/191;u=t*t*(3-2*t);v=.25*t+.75*u
 target=Vector((-3.56+3.66*u,0,1.0+.07*u));dist=5.1+17.1*(v**1.5);az=math.radians(-9+23*v);el=math.radians(6+4*v)
 a.location=target+Vector((math.sin(az)*math.cos(el),-math.cos(az)*math.cos(el),math.sin(el)))*dist
 a.rotation_quaternion=((target-a.location).to_track_quat('-Z','Y').to_matrix()@Matrix.Rotation(math.radians(-30-25*v),3,'Z')).to_quaternion()
 for k in ('location','rotation_quaternion'):a.keyframe_insert(data_path=k,frame=i+1)
r.filepath='//frames/move-';s.frame_set(1)
if 'proof' in sys.argv:
 for i in (1,64,128,192):
  s.frame_set(i);r.filepath=os.path.abspath('test%d.png'%i);b.ops.render.render(write_still=True)
else:
 b.ops.wm.save_as_mainfile(filepath=os.path.abspath('Glide-Slow.blend'),compress=True);b.ops.render.render(animation=True)