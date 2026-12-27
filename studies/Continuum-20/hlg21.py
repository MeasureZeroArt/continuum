# PQ master -> HLG (1000 nit nominal). Hue-preserving shoulder: identity below 600 nits, asymptote 1000.
import png,numpy as np,json
from pathlib import Path
from multiprocessing import Pool
m1,m2,c1,c2,c3=2610/16384,2523/32,3424/4096,2413/128,2392/128
W=np.array([.2627,.678,.0593]);A=.17883277;B=1-4*A;C=.5-A*np.log(4*A);K,P=600.,1000.
Path("HLG").mkdir(exist_ok=True)
def rd(p):
 w,h,r,m=png.Reader(filename=str(p)).read();assert m["bitdepth"]==16 and m["planes"]==3
 return np.vstack([np.array(x,dtype=np.uint16) for x in r]).reshape(h,w,3)/65535
def pq(v):
 q=np.clip(v,0,1)**(1/m2);return 1e4*(np.maximum(q-c1,0)/(c2-c3*q))**(1/m1)
def go(p):
 n=pq(rd(p));mx=n.max(2);L=n@W
 t=np.where(mx>K,K+(P-K)*(1-np.exp(-(np.maximum(mx,K)-K)/(P-K))),mx)
 d=n*(t/np.maximum(mx,1e-9))[...,None]/P
 y=d@W;e=d*(np.maximum(y,1e-9)**(-.2/1.2))[...,None]
 v=np.where(e<=1/12,np.sqrt(3*np.maximum(e,0)),A*np.log(np.maximum(12*e-B,1e-9))+C)
 clip=float((v>1).any(2).mean()*100);u=np.round(np.clip(v,0,1)*65535).astype(np.uint16)
 with open(Path("HLG")/p.name,"wb") as f:png.Writer(width=u.shape[1],height=u.shape[0],bitdepth=16,greyscale=False,compression=4).write(f,u.reshape(u.shape[0],-1))
 return dict(f=p.stem,maxcll=float(n.max()),fall=float(L.mean()),p50=float(np.median(L)),over1000=float((mx>1000).mean()*100),rolled=float((mx>K).mean()*100),hlgclip=clip,hlgmaxnits=float(t.max()))
if __name__=="__main__":
 with Pool(6) as p:r=p.map(go,sorted(Path("PQ").glob("Glide-*.png")))
 json.dump(r,open("stats.json","w"),indent=1)
 for k in list(r[0])[1:]:
  a=np.array([x[k] for x in r]);print(k,"min",round(a.min(),4),"max",round(a.max(),4),"at",r[int(a.argmax())]["f"])
 f=np.array([x["fall"] for x in r]);print("largest frame-to-frame FALL step",round(np.abs(np.diff(f)).max(),3),"at",int(np.abs(np.diff(f)).argmax())+1)
