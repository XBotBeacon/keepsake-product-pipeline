"""Source and candidate comparison sheets; never accepts a model automatically."""
import json
import sys
from pathlib import Path
from PIL import Image, ImageOps, ImageDraw, ImageFont
from rebuild_control import MODELS, PROGRESS, snapshot

sources = {x['slug']: x for x in json.loads((MODELS/'_rebuild_sources/source_index.json').read_text())}
state = json.loads(PROGRESS.read_text())
out = MODELS/'_rebuild_sources/session_20261026'
out.mkdir(exist_ok=True)
font = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 22)
for slug in sys.argv[1:] or state['pending_products']:
    canvas = Image.new('RGB', (1400, 1180), 'white')
    draw = ImageDraw.Draw(canvas)
    draw.text((12, 5), slug + ' — main / detail / back / in-use; candidate front / three-quarter', font=font, fill='black')
    cells = [(0,40,700,500),(700,40,350,250),(1050,40,350,250),(700,290,700,250),
             (0,570,700,570),(700,570,700,570)]
    images = [Path(p) for p in sources[slug]['images']] + [MODELS/slug/'_check'/p for p in ('front.png','three-quarter.png')]
    for path,(x,y,w,h) in zip(images,cells):
        if path.exists():
            im = ImageOps.contain(Image.open(path).convert('RGB'),(w,h))
            canvas.paste(im,(x+(w-im.width)//2,y+(h-im.height)//2))
    canvas.save(out/(slug+'.jpg'), quality=92)
    print(slug, state['products'][slug]['status'], 'rounds',state['products'][slug]['rounds'])
