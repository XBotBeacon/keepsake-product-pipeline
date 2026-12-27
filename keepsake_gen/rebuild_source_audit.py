"""Prepare read-only visual source evidence; does not generate or publish models.

Uses only Pillow and the standard library, so it also runs when the CAD
generator's shapely/ezdxf environment is unavailable.
"""
import hashlib
import json
import re
import shutil
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import unquote

from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parents[2]
SITE = ROOT.parent / 'keepsake-site'
MODELS = ROOT / '05_3D_Models'
TOOLS = Path(__file__).resolve().parent
GOOD = {'engraved-award', 'sport-plaque', 'couples-plaque',
        'baby-stats-plaque', 'baby-blessing-plaque'}
OUT = MODELS / '_rebuild_sources'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def prepare():
    OUT.mkdir(exist_ok=True)
    catalog = (SITE / 'products.js').read_text(encoding='utf-8')
    products = json.JSONDecoder().raw_decode(catalog.split('window.PRODUCTS =', 1)[1].lstrip())[0]
    review = (MODELS / 'MODEL_REVIEW.md').read_text(encoding='utf-8')
    pending = re.findall(r'^\| ([\w-]+) \| Needs remodel \|', review, re.M)
    assert len(pending) == 42
    baseline = OUT / 'preservation_baseline.json'
    if not baseline.exists():
        paths = [p for slug in sorted(GOOD) for p in (MODELS / slug).rglob('*') if p.is_file()]
        paths += [SITE / f for f in ('index.html', 'product.html', 'products.js')]
        paths += list(SITE.rglob('*.css'))
        baseline.write_text(json.dumps({str(p): sha(p) for p in paths}, indent=2), encoding='utf-8')
    backup = TOOLS / '_replaced'
    backup.mkdir(exist_ok=True)
    for name in ('products.py', 'products2.py'):
        if not (backup / name).exists():
            shutil.copy2(TOOLS / name, backup / name)
    rows = []
    for slug in pending:
        p = next(p for p in products if p['slug'] == slug)
        record_path = SITE / 'photos/gallery/records' / (slug + '.json')
        record = json.loads(record_path.read_text(encoding='utf-8')) if record_path.exists() else {}
        images = [SITE / unquote(p['img'])] + [SITE / 'photos/gallery' / slug / n
                                    for n in ('detail.jpg', 'back.jpg', 'in-use.jpg')]
        assert all(i.exists() for i in images), (slug, images)
        rows.append(dict(slug=slug, name=p['name'], images=[str(i) for i in images],
                         textOnPiece=record.get('textOnPiece', ''),
                         construction=record.get('construction', ''),
                         staging=record.get('staging', ''),
                         previous_review=next(l for l in review.splitlines() if l.startswith('| ' + slug + ' |'))))
    (OUT / 'source_index.json').write_text(json.dumps(rows, indent=2, ensure_ascii=False), encoding='utf-8')
    font = ImageFont.truetype(r'C:\Windows\Fonts\arial.ttf', 19)
    small = ImageFont.truetype(r'C:\Windows\Fonts\arial.ttf', 15)
    for start in range(0, len(rows), 6):
        batch = rows[start:start + 6]
        sheet = Image.new('RGB', (1600, len(batch) * 345), '#eeece8')
        draw = ImageDraw.Draw(sheet)
        for r, row in enumerate(batch):
            y = r * 345
            draw.text((8, y + 3), row['slug'], font=font, fill='black')
            for col, path in enumerate(row['images']):
                im = Image.open(path).convert('RGB')
                im = ImageOps.contain(im, (390, 300))
                x = col * 400
                sheet.paste(im, (x + (390 - im.width) // 2, y + 40 + (300 - im.height) // 2))
                draw.text((x + 4, y + 25), ('MAIN', 'DETAIL', 'BACK', 'IN USE')[col], font=small, fill='black')
        sheet.save(OUT / f'sources_{start // 6 + 1:02}.jpg', quality=92)
    (OUT / 'transcriptions.txt').write_text('\n\n'.join(
        r['slug'] + '\nTEXT:\n' + r['textOnPiece'] + '\nCONSTRUCTION: ' + r['construction']
        for r in rows), encoding='utf-8')
    progress_path = MODELS / 'REBUILD_PROGRESS.json'
    if not progress_path.exists():
        progress_path.write_text(json.dumps(dict(
            schema_version=1, updated_at=datetime.now(timezone.utc).isoformat(),
            status='blocked_environment', finished_products=[], preserved_products=sorted(GOOD),
            pending_products=pending, current_product=None,
            blocker='CAD dependencies are installed for Python 3.14, but its interpreter is inaccessible. '
                    'Blender Python 3.13 and Codex Python 3.12 lack shapely/ezdxf/fontTools/matplotlib; '
                    'pip download denied by network policy (WinError 10013).',
            source_audit='05_3D_Models/_rebuild_sources/source_index.json',
            notes=['No products rebuilt or published. No finished products to skip yet.',
                   'Only products.py/products2.py backed up; per-product backups must precede mutations.',
                   'Do not create REBUILD_DONE until all 42 products have completed the workflow.'],
            products={s: {'status': 'pending', 'rounds': 0} for s in pending}
        ), indent=2), encoding='utf-8')
    print(f'Prepared {len(rows)} products / {len(rows) * 4} source images / 7 inspection sheets.')


if __name__ == '__main__':
    prepare()
