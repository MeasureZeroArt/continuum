import bpy as b,sys,os
s=b.context.scene;c=s.cycles;r=s.render;i=r.image_settings
edition=sys.argv[sys.argv.index('--')+1]; proof='proof' in sys.argv
assert edition in ('A','F') and os.path.basename(b.data.filepath)==edition+'.blend'
w,h=(3840,2400) if edition=='A' else (2352,3360)
assert r.resolution_x*h==r.resolution_y*w
if proof:w//=4;h//=4
name=('Proof' if proof else 'Continuum')+'-'+edition+f'-{w}x{h}'
assert not os.path.exists(name+'.png')
p=b.context.preferences.addons['cycles'].preferences;p.compute_device_type='CUDA';p.get_devices()
for d in p.devices:d.use=d.type=='CUDA' and '4080' in d.name
assert any(d.use for d in p.devices);c.device='GPU'
fins=[o for o in s.objects if o.name.startswith('Fin ')]
assert len(fins)==31 and all(len(o.data.vertices)==1924 and o.modifiers[0].segments==24 for o in fins)
assert c.use_denoising and not r.use_border
r.resolution_x=w;r.resolution_y=h;r.resolution_percentage=100
c.use_adaptive_sampling=True;c.samples=64 if proof else 8192;c.adaptive_min_samples=16 if proof else 256;c.adaptive_threshold=.035 if proof else .002
c.tile_size=1024;c.use_auto_tile=True
s.view_layers[0].cycles.denoising_store_passes=True
r.filepath='//'+name+'.png';i.file_format='PNG';i.color_mode='RGB';i.color_depth='16';i.compression=18
print('START',name,c.samples,r.resolution_x,r.resolution_y,c.use_denoising,flush=True)
t=b.data.node_groups.new('Master','CompositorNodeTree');s.compositing_node_group=t;r.use_compositing=True;r.compositor_device='CPU'
rl=t.nodes.new('CompositorNodeRLayers');rl.location=(-400,0)
t.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor');out=t.nodes.new('NodeGroupOutput');t.links.new(rl.outputs['Image'],out.inputs[0]);out.location=(100,200)
f=t.nodes.new('CompositorNodeOutputFile');f.directory='//';f.file_name=name+'-layers';f.format.file_format='OPEN_EXR_MULTILAYER';f.format.color_depth='16';f.format.exr_codec='ZIP'
for lab,key in [('Raw','Noisy Image'),('Denoised','Image')]:
 assert rl.outputs[key].enabled;f.file_output_items.new('RGBA',lab);t.links.new(rl.outputs[key],f.inputs[lab])
b.ops.wm.save_as_mainfile(filepath=os.path.abspath(name+'.blend'),compress=True)
b.ops.render.render(write_still=True)
