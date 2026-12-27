import sys
from pathlib import Path
from PIL import Image,ImageOps,ImageDraw,ImageFont
root=Path(__file__).resolve().parents[2]/'05_3D_Models'
slugs=sys.argv[2:]
sheet=Image.new('RGB',(1400,555*len(slugs)),'white')
draw=ImageDraw.Draw(sheet)
font=ImageFont.truetype(r'C:\Windows\Fonts\arial.ttf',24)
for i,slug in enumerate(slugs):
    draw.text((12,i*555+5),slug,fill='black',font=font)
    for j,view in enumerate(('front','three-quarter')):
        im=Image.open(root/slug/'_check'/(view+'.png')).convert('RGB')
        sheet.paste(ImageOps.contain(im,(700,520)),(j*700,i*555+34))
out=root/'_rebuild_sources'/sys.argv[1]
sheet.save(out)
print(out)
