from PIL import Image,ImageDraw,ImageFont
import sys
names=sys.argv[1:];W=384*len(names);im=Image.new('RGB',(W,716),'#16181b');d=ImageDraw.Draw(im)
for i,n in enumerate(names):
 x=i*384+4;d.text((x+5,10),dict(Base='Original   /   1,024',Mesh='Finer mesh   /   1,024',Fine='Finer mesh   /   8,192',Raw='8,192   /   No denoising')[n],fill='white',font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',17))
 for j,l in enumerate(['cyan','violet','amber']):
  a=Image.open(n+'-'+l+'.png');assert a.size==(376,216);im.paste(a,(x,42+224*j))
im.save('Comparison-'+''.join(names)+'.png')
