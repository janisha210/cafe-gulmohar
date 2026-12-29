"""Pack the 36 frames of each menu item into one 6 by 6 picture, so the page can turn it by moving a background."""
import os
from PIL import Image
HERE=os.path.dirname(os.path.abspath(__file__));OUT=HERE+'/out';MEDIA=HERE+'/../media'
for k in 'fcoffee cold chai kokum bun wrap toast poha loaf croissant roll cookie'.split():
    F=[f'{OUT}/{k}_{i:02d}.png' for i in range(36)]
    if not all(map(os.path.exists,F)):continue
    I=[Image.open(f).convert('RGBA') for f in F];b=[1e4,1e4,0,0]
    for i in I:q=i.getchannel('A').point(lambda v:255 if v>8 else 0).getbbox();b=[min(b[0],q[0]),min(b[1],q[1]),max(b[2],q[2]),max(b[3],q[3])]
    c=((b[0]+b[2])/2,(b[1]+b[3])/2);h=max(b[2]-b[0],b[3]-b[1])/2*1.16;S=Image.new('RGBA',(6*340,6*340))
    for j,i in enumerate(I):S.paste(i.crop([int(c[0]-h),int(c[1]-h),int(c[0]+h),int(c[1]+h)]).resize((340,340),Image.LANCZOS),(j%6*340,j//6*340))
    S.save(f'{MEDIA}/{k}.webp',quality=82,method=5)
