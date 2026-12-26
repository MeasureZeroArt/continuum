from pathlib import Path
import subprocess, json, uuid, shutil
import numpy as np, imagecodecs as ic
out=Path('editions');out.mkdir(exist_ok=True)
M=np.array([[1.660491,-.5876411,-.0728499],[-.1245505,1.1328999,-.0083494],[-.0181508,-.1005789,1.1187297]],'f')
def convert(p,win):
 v=ic.png_decode(p.read_bytes());h,w,c=v.shape;assert c==3 and v.dtype==np.uint16
 peak=0;total=0
 if win: rgba=np.ones((h,w,4),np.float16)
 for y in range(0,h,128):
  t=(v[y:y+128].astype('f')/65535)**(32/2523)
  n=10000*(np.maximum(t-3424/4096,0)/(2413/128-2392/128*t))**(16384/2610)
  peak=max(peak,n.max());total+=(n@np.array([.2627,.678,.0593],'f')).sum(dtype='d')
  if win:rgba[y:y+128,:,:3]=(n@M.T)/80
 if win:
  assert np.isfinite(rgba).all() and rgba.max()>1
  b=ic.jpegxr_encode(rgba,level=1.0);assert str(uuid.UUID(bytes_le=b[8:24]))=='6fddc324-4e03-4bfe-b185-3d77768dc93a'
  assert np.array_equal(ic.jpegxr_decode(b),rgba)
  (out/(name+'-HDR.jxr')).write_bytes(b)
 return round(float(peak)),round(float(total/(w*h)))
for p in sorted(Path().glob('?-*x*-PQ.png')):
 k,size,_=p.stem.split('-');w,h=map(int,size.split('x'));name=f'Continuum-{k}-{size}';win=k=='A';sdr=Path(k+'-'+size+'-SDR.png')
 png=out/(name+'.png');shutil.copyfile(sdr,png);assert png.read_bytes()[24]==16
 peak,avg=convert(p,win);print(name,peak,avg,flush=True)
 for hdr in (True,False):
  f=out/(name+('-HDR' if hdr else '-SDR')+'.avif');cicp='9/16/9' if hdr else '1/13/1'
  if not f.exists():
   temp=f.with_suffix('.tmp.avif');subprocess.run(['avifenc','-j','6','-s','6','-q','93','-d','10','-y','444','-r','full','--ignore-exif','--ignore-xmp','--ignore-icc','--cicp',cicp]+(['--clli',f'{peak},{avg}'] if hdr else [])+[str(p if hdr else sdr),str(temp)],check=True,stdout=subprocess.DEVNULL);temp.replace(f)
  info=subprocess.check_output(['avifdec','--info',str(f)],text=True);assert f'{w}x{h}' in info and '10' in info and '444' in info,info
  b=f.read_bytes();i=b.index(b'nclx');assert b[i+4:i+11]==bytes([0,int(cicp.split('/')[0]),0,16 if hdr else 13,0,9 if hdr else 1,128]);
  if hdr:assert b'clli'+peak.to_bytes(2,'big')+avg.to_bytes(2,'big') in b
  subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(f),'-f','null','-'],check=True)
print('All editions checked',flush=True)
