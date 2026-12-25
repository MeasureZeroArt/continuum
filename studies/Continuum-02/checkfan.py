import bpy as b,os
from mathutils.bvhtree import BVHTree
s=b.context.scene;g=b.context.evaluated_depsgraph_get();objs=sorted([o for o in s.objects if o.name.startswith('Fin ')],key=lambda o:o.name);assert len(objs)==31
trees=[BVHTree.FromObject(o,g) for o in objs];hits=[(i,j) for i,t in enumerate(trees) for j in range(i) if t.overlap(trees[j])];print('Fin intersections',hits);assert not hits
for o in objs:
 n=o.active_material.node_tree.nodes;p=n['Principled BSDF'].inputs;assert p['Transmission Dispersion Scale'].default_value==1 and p['Transmission Dispersion Abbe Number'].default_value==39 and n.get('Volume Absorption')
for ext in ('.png','.exr'):
 im=b.data.images.load(os.path.splitext(b.data.filepath)[0]+ext);print(ext,im.size[:],im.depth);assert im.size[:]==(3200,900)
print('Verified 31 materials and shapes')