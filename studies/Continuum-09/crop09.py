from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import sys
font=ImageFont.truetype('DejaVuSans.ttf',18)
def make(name,rows,cols):
 W=sum(c[1]+12 for c in cols)+48;H=len(rows)*(cols[0][2]+14)+50
 board=Image.new('RGB',(W,H),'#20232b');d=ImageDraw.Draw(board);x=48
 for title,w,h in cols:
  d.text((x,10),title,font=font,fill='#dfe5ee');y=44
  for label in rows:
   im=Image.open(label+'.png').convert('RGB');a,b=im.size;factor=min(a/w,b/h);im=im.resize((w,h),Image.Resampling.LANCZOS,box=((a-w*factor)/2,(b-h*factor)/2,(a+w*factor)/2,(b+h*factor)/2));board.paste(im,(x,y));d.text((14,y+6),label,font=font,fill='#96e7de');y+=cols[0][2]+14
  x+=w+12
 board.save(name+'.jpg',quality=96,subsampling=0)
make('Desktop','ABC',[('16:10   /   master',480,300),('16:9   /   UHD',480,270),('14:10   /   tightest',420,300)])
make('Portrait',sys.argv[1] if len(sys.argv)>1 else 'DEF',[('9:20',306,680),('9:19.5',306,663),('9:16',306,544),('Duo cover',466,678)])
make('Duo','ABC',[('Duo   /   2670 × 1878',445,313)])