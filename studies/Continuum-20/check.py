import sys,OpenEXR,numpy as np,png,hashlib,shutil,subprocess,tempfile
from pathlib import Path
_,root,n,w,h=sys.argv;root=Path(root);w=int(w);h=int(h);dest=root/n
if dest.exists():subprocess.run(['sha256sum','-c','SHA256SUMS'],cwd=dest,check=True);sys.exit()
work=Path(tempfile.mkdtemp(dir=root,prefix='.'+n));p=Path('stage')/n
for ext in ('.png','-layers.exr'):shutil.copyfile(str(p)+ext,work/(n+ext))
a,b,rows,m=png.Reader(filename=str(work/(n+'.png'))).read();assert (a,b,m['planes'],m['bitdepth'])==(w,h,3,16);img=np.asarray(list(rows));assert img.shape==(h,w*3) and img.max()>8000
ex=OpenEXR.File(str(work/(n+'-layers.exr')),separate_channels=True);g={}
for part in ex.parts:
 lab=part.name();ch={k.split('.')[-1]:v.pixels for k,v in part.channels.items() if k.split('.')[-1] in ('R','G','B')};assert len(ch)==3 and all(a.shape==(h,w) and np.isfinite(a).all() for a in ch.values());assert max(float(a.max()) for a in ch.values())>.02;g[lab]=ch['G'];OpenEXR.File({},ch.copy()).write(str(work/(n+'-'+lab+'.exr')))
assert set(g)=={'Raw','Denoised'} and not np.array_equal(*g)
files=sorted(work.iterdir());assert len(files)==4
(work/'SHA256SUMS').write_text(''.join(hashlib.sha256(x.read_bytes()).hexdigest()+'  '+x.name+'\n' for x in files));subprocess.run(['sha256sum','-c','SHA256SUMS'],cwd=work,check=True);dest.mkdir();
for x in files:shutil.copyfile(x,dest/x.name)
subprocess.run(['sha256sum','-c',str(work.resolve()/'SHA256SUMS')],cwd=dest,check=True);shutil.copyfile(work/'SHA256SUMS',dest/'SHA256SUMS');shutil.rmtree(work)
