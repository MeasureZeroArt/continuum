import OpenEXR,numpy as np,sys
from PIL import Image
n=sys.argv[1];w,h=(1280,360) if n=='Proof' else (12800,3600)
im=Image.open(n+'.png');im.load();assert im.size==(w,h) and open(n+'.png','rb').read(25)[24]==16 and max(im.getextrema()[0])>100
ex=OpenEXR.File(n+'-layers.exr',separate_channels=True);layers={p.name():p.channels for p in ex.parts}
for lab in ('Raw','Denoised'):
 rgb={k:layers[lab][lab+'.'+k].pixels for k in 'RGB'}
 assert all(a.shape==(h,w) and np.isfinite(a).all() and a.max()>0.1 for a in rgb.values());OpenEXR.File({},rgb.copy()).write(n+'-'+lab+'.exr');print(lab, w,h,rgb['G'].max())
assert not np.array_equal(layers['Raw']['Raw.G'].pixels,layers['Denoised']['Denoised.G'].pixels)
if n!='Proof':
 im.resize((2560,720),Image.Resampling.LANCZOS).save('Master-preview.jpg',quality=97,subsampling=0);o=Image.new('RGB',(980,1140))
 for j,(x,y) in enumerate([(4060,655),(5500,1800),(8320,2070)]):o.paste(im.crop((x,y,x+980,y+380)),(0,380*j))
 o.save('Master-detail.png')
print('QA passed')
