from pathlib import Path
import sys
root=Path('../editions10')
sets={'A':[(3840,2400),(3840,2160),(3360,2400),(2670,1878),(2560,1600),(2560,1440)],'F':[(2352,3360),(1890,3360),(1680,3360),(1512,3276),(1512,3360),(1440,3360),(1398,2034)]}
if 'bpy' not in sys.modules:
 import numpy as np,OpenEXR
 from PIL import Image
 for k,dims in sets.items():
  rgb=OpenEXR.File(str(next(root.glob('Continuum-'+k+'-*-Denoised.exr')))).channels()['RGB'].pixels.astype('f')
  h,w,_=rgb.shape
  for a,b in dims:
   z=min(w/a,h/b);x=(w-z*a)/2;y=(h-z*b)/2
   if z==1: crop=rgb[int(y):int(y)+b,int(x):int(x)+a].copy()
   else: crop=np.stack([np.asarray(Image.fromarray(c).resize((a,b),Image.Resampling.LANCZOS,box=(x,y,w-x,h-y))) for c in rgb.transpose(2,0,1)],axis=2).clip(0,None)
   assert crop.shape==(b,a,3) and np.isfinite(crop).all()
   OpenEXR.File({},dict(RGB=crop)).write(f'{k}-{a}x{b}.exr')
else:
 import bpy
 s=bpy.context.scene;i=s.render.image_settings;i.file_format='PNG';i.color_mode='RGB';i.color_depth='16';i.compression=15
 for p in sorted(Path().glob('?-*.exr')):
  im=bpy.data.images.load(str(p.resolve()));im.colorspace_settings.name='Linear Rec.709'
  for suffix,device,view in [('PQ','Rec.2100-PQ','AgX - HDR 1000 nits'),('SDR','sRGB','AgX')]:
   s.display_settings.display_device=device;s.view_settings.view_transform=view;s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=0
   im.save_render(str(p.resolve().with_suffix(''))+'-'+suffix+'.png',scene=s)
  bpy.data.images.remove(im);print(p,flush=True)
