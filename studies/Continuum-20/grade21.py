import bpy,sys,os
from pathlib import Path
a=sys.argv[sys.argv.index("--")+1:];frames=[int(x) for x in a[0].split(",")] if "," in a[0] else range(int(a[0].split("-")[0]),int(a[0].split("-")[1])+1)
s=bpy.context.scene;i=s.render.image_settings;i.file_format="PNG";i.color_mode="RGB";i.color_depth="16";i.compression=15
print("DISPLAYS",[x.identifier for x in s.display_settings.bl_rna.properties["display_device"].enum_items],flush=True)
root=Path("/workspace/glass-art/Continuum-20")
sets=[("PQ","Rec.2100-PQ")]
for k,_ in sets:Path(k).mkdir(exist_ok=True)
for n in frames:
 im=bpy.data.images.load(str(root/f"Glide-{n:04}"/f"Glide-{n:04}-Denoised.exr"));im.colorspace_settings.name="Linear Rec.709"
 for k,dev in sets:
  s.display_settings.display_device=dev;s.view_settings.view_transform="AgX - HDR 1000 nits";s.view_settings.look="AgX - Medium High Contrast";s.view_settings.exposure=0;s.view_settings.gamma=1
  t=Path(k)/f".tmp-{n:04}.png";im.save_render(str(t.resolve()),scene=s);os.replace(t,Path(k)/f"Glide-{n:04}.png")
 bpy.data.images.remove(im);print("GRADED",n,flush=True)
