import bpy as b,os,numpy as np
from mathutils.bvhtree import BVHTree
s=b.context.scene;g=b.context.evaluated_depsgraph_get();objs=[o for o in s.objects if o.name.startswith('Fin ')];assert len(objs)==31
trees=[BVHTree.FromObject(o,g) for o in objs];assert not any(t.overlap(other) for i,t in enumerate(trees) for other in trees[:i]);
for o in objs:
 n=o.active_material.node_tree.nodes;p=n['Principled BSDF'].inputs;assert p['Transmission Dispersion Scale'].default_value==1 and p['Transmission Dispersion Abbe Number'].default_value==39 and n.get('Volume Absorption')
p=b.context.preferences.addons['cycles'].preferences;p.compute_device_type='CUDA';p.get_devices()
for d in p.devices:d.use=d.type=='CUDA' and '4080' in d.name
assert any(d.use for d in p.devices)
s.cycles.device='GPU';s.cycles.samples=1024;s.cycles.use_adaptive_sampling=False;s.render.resolution_percentage=100;s.render.resolution_x=9216;s.render.resolution_y=2592
stem='Continuum-East-9216x2592';s.render.filepath='//'+stem+'.png';s.render.image_settings.file_format='PNG';s.render.image_settings.color_depth='16';s.render.image_settings.color_mode='RGB';b.ops.wm.save_as_mainfile(filepath=os.path.abspath(stem+'.blend'),compress=True);b.ops.render.render(write_still=True)
s.render.image_settings.file_format='OPEN_EXR';s.render.image_settings.color_depth='16';s.render.image_settings.exr_codec='ZIP';b.data.images['Render Result'].save_render(os.path.abspath(stem+'.exr'))
for ext in ['.png','.exr']:
 im=b.data.images.load(os.path.abspath(stem+ext));assert im.size[:]==(9216,2592);a=np.empty(len(im.pixels),dtype='f');im.pixels.foreach_get(a);assert np.isfinite(a).all() and a.std()>.01;print('QA passed',ext,im.size[:],im.depth,a.min(),a.max());del a;b.data.images.remove(im)
