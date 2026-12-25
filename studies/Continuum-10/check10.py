from pathlib import Path
import numpy as np,OpenEXR,png,sys,shutil,subprocess
from PIL import Image
x=sys.argv[1];proof='proof' in sys.argv
w,h=(3840,2400) if x=='A' else (2352,3360)
if proof:w//=4;h//=4
n=('Proof' if proof else 'Continuum')+f'-{x}-{w}x{h}'
def load(p):
 a,b,rows,m=png.Reader(filename=p).read();assert m['bitdepth']==16 and m['planes']==3
 return np.vstack([np.asarray(r,dtype=np.uint16) for r in rows]).reshape(b,a,3)
img=load(n+'.png');assert img.shape==(h,w,3) and img.max()>32000
ex=OpenEXR.File(n+'-layers.exr',separate_channels=True);g=[]
for part in ex.parts:
 lab=part.name();assert lab in ['Raw','Denoised'];ch={k.split('.')[-1]:v.pixels for k,v in part.channels.items() if k.split('.')[-1] in 'RGB'};assert len(ch)==3 and all(a.shape==(h,w) and np.isfinite(a).all() and a.max()>.1 for a in ch.values());g.append(ch['G']);print(n,lab,float(ch['G'].max()));OpenEXR.File({},ch.copy()).write(n+'-'+lab+'.exr')
assert len(g)==2 and not np.array_equal(*g)
Image.open(n+'.png').resize((w//2,h//2),Image.Resampling.LANCZOS).save(n+'-preview.jpg',quality=96,subsampling=0)
for label,a,b in ([('UHD',3840,2160),('14x10',3360,2400),('Duo-inner',2670,1878)] if x=='A' else [('9x16',1890,3360),('9x19.5',1512,3276),('9x20',1512,3360),('9x21',1440,3360),('Duo-cover',1398,2034)]):
 if proof:a,b=a//4,b//4
 z=min(w/a,h/b);dx=(w-z*a)/2;dy=(h-z*b)/2
 if abs(z-1)<1e-8:crop=img[int(dy):int(dy)+b,int(dx):int(dx)+a]
 else:crop=np.stack([np.asarray(Image.fromarray(k.astype('f')).resize((a,b),Image.Resampling.LANCZOS,box=(dx,dy,w-dx,h-dy))).clip(0,65535).astype(np.uint16) for k in img.transpose(2,0,1)],axis=2)
 p=n+f'-{label}-{a}x{b}.png';png.from_array(crop.reshape(b,a*3),'RGB;16').save(p);assert np.array_equal(load(p),crop);print(label,crop.shape)
print('QA passed',n)
if not proof:
 d=Path('/workspace/glass-art/Continuum-10');files=list(Path().glob(n+'*'))+[Path('editions10.py'),Path('check10.py'),Path('run10.sh'),Path(x+'.log')];assert len(files)>=13
 for p in files:
  shutil.copyfile(p,d/p.name);subprocess.run(['cmp',str(p),str(d/p.name)],check=True)
 print('Verified delivery',n,len(files))
