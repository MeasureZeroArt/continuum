import bpy as b,time,os,sys
s=b.context.scene;r=s.render;c=s.cycles;a=s.camera
assert s.frame_end==192 and r.fps==24 and a.animation_data and not r.use_compositing and r.resolution_x*16==r.resolution_y*9
p=b.context.preferences.addons['cycles'].preferences;p.compute_device_type='CUDA';p.get_devices()
for d in p.devices:d.use=d.type=='CUDA' and '4080' in d.name
assert any(d.use for d in p.devices)
r.resolution_x=1080;r.resolution_y=1920;r.resolution_percentage=100;r.image_settings.color_depth='16';r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.use_persistent_data=True;r.use_border=False
c.device='GPU';c.use_denoising=True;c.use_adaptive_sampling=True;c.adaptive_threshold=.01;c.adaptive_min_samples=64;c.use_animated_seed=False;c.seed=12
from pathlib import Path
import subprocess
proof='proof' in sys.argv
assert len([o for o in s.objects if o.name.startswith('Fin ')])==31
c.samples=512
if proof:r.resolution_x=180;r.resolution_y=320;c.samples=8;c.adaptive_min_samples=4
s.view_layers[0].cycles.denoising_store_passes=True
t=b.data.node_groups.new('Master','CompositorNodeTree');s.compositing_node_group=t;r.use_compositing=True;r.compositor_device='CPU'
rl=t.nodes.new('CompositorNodeRLayers');rl.location=(-400,0)
t.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor');out=t.nodes.new('NodeGroupOutput');t.links.new(rl.outputs['Image'],out.inputs[0]);out.location=(100,200)
f=t.nodes.new('CompositorNodeOutputFile');f.directory='//stage';f.file_name='Glide-####-layers';f.format.file_format='OPEN_EXR_MULTILAYER';f.format.color_depth='16';f.format.exr_codec='ZIP'
for lab,key in [('Raw','Noisy Image'),('Denoised','Image')]:
 assert rl.outputs[key].enabled;f.file_output_items.new('RGBA',lab);t.links.new(rl.outputs[key],f.inputs[lab])
r.filepath='//stage/Glide-';s.frame_set(1)
if not Path('Glide.blend').exists():b.ops.wm.save_as_mainfile(filepath=os.path.abspath('Glide.blend'),compress=True)
root=Path('/workspace/glass-art/Continuum-20') if not proof else Path('test')
for i in ([1,2] if proof else range(1,193)):
 n=f'Glide-{i:04}';args=[os.environ['QA'],'check.py',str(root),n,str(r.resolution_x),str(r.resolution_y)]
 if (root/n/'SHA256SUMS').exists():subprocess.run(args,check=True);continue
 s.frame_set(i);r.filepath=os.path.abspath('stage/'+n+'.png');f.directory=os.path.abspath('stage');f.file_name=n+'-layers'
 print('START',i,c.samples,r.resolution_x,r.resolution_y,flush=True);tic=time.monotonic();b.ops.render.render(write_still=True);subprocess.run(args,check=True);print('VERIFIED',i,round(time.monotonic()-tic,2),flush=True)
