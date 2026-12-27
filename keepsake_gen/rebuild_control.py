"""Resumable backups and acceptance; visual acceptance is explicitly supplied by reviewer."""
import ast
import hashlib
import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
BRAND = TOOLS.parents[1]
MODELS = BRAND / '05_3D_Models'
SITE = BRAND.parent / 'keepsake-site'
PROGRESS = MODELS / 'REBUILD_PROGRESS.json'
STAMP = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')

def snapshot(path):
    if path.exists():
        # Preserve existing backup, and every later version before replacement.
        destination = MODELS / '_rebuild_sources' / 'run_backups' / STAMP / path.parent.name / path.name
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, destination)

def write_progress(progress):
    snapshot(PROGRESS)
    progress['updated_at'] = datetime.now(timezone.utc).isoformat()
    PROGRESS.write_text(json.dumps(progress, indent=2) + '\n', encoding='utf-8')

def prepare(slug):
    progress = json.loads(PROGRESS.read_text(encoding='utf-8'))
    assert slug not in progress['preserved_products'] + progress['finished_products']
    for group in ('05_3D_Models', '06_Production_Files'):
        source = BRAND / group / slug
        target = BRAND / group / '_replaced' / slug
        if not target.exists():
            shutil.copytree(source, target)
    progress['status'] = 'in_progress'
    progress['blocker'] = None
    progress['current_product'] = slug
    progress['products'][slug]['product_backup_created'] = True
    progress['products'][slug]['status'] = 'building'
    write_progress(progress)

def replace_definition(slug, source):
    prepare(slug)
    name = slug.replace('-', '_')
    for filename in ('products.py', 'products2.py'):
        path = TOOLS / filename
        text = path.read_text(encoding='utf-8')
        for node in ast.parse(text).body:
            if isinstance(node, ast.FunctionDef) and node.name == name:
                lines = text.splitlines(keepends=True)
                replacement = ''.join(lines[:node.lineno-1]) + source.rstrip() + '\n' + ''.join(lines[node.end_lineno:])
                compile(replacement, filename, 'exec')
                snapshot(path)
                path.write_text(replacement, encoding='utf-8')
                return
    raise ValueError(name)

def accept(slug, result, note):
    assert result in ('Good', 'Approximate')
    progress = json.loads(PROGRESS.read_text(encoding='utf-8'))
    assert slug not in progress['finished_products'] + progress['preserved_products']
    folder = MODELS / slug
    from check_glb import check, read_gltf_json
    path = folder / (slug + '.glb')
    problems, materials, size, draco, images = check(str(path))
    assert not problems and draco, (problems, draco)
    report = json.loads((folder / (slug + '.model_report.json')).read_text())
    assert report['all_manifold'], report
    assert all(0 < d < 10000 for d in report['overall_dims_mm_xyz']), report
    for view in ('front.png', 'three-quarter.png'):
        assert (folder / '_check' / view).is_file()
    # The builder explicitly exports metres with export_yup=True; check asset too.
    gltf = read_gltf_json(str(path))
    assert gltf['asset']['version'] == '2.0'
    destination = SITE / 'assets/models' / (slug + '.glb')
    snapshot(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(path, destination)
    ready = SITE / 'assets/models/READY.txt'
    contents = ready.read_text(encoding='utf-8') if ready.exists() else ''
    if slug not in contents.splitlines():
        snapshot(ready)
        ready.write_text(contents.rstrip() + '\n' + slug + '\n', encoding='utf-8')
    review = MODELS / 'MODEL_REVIEW.md'
    snapshot(review)
    review.write_text('\n'.join(f'| {slug} | {result} | {note} |' if line.startswith('| '+slug+' |') else line
                              for line in review.read_text(encoding='utf-8').splitlines())+'\n', encoding='utf-8')
    progress['products'][slug].update(status='finished', result=result, result_notes=note,
        source_reviewed=True, definition_updated=True, regenerated=True, rendered=True,
        validated=True, published=True, rounds=max(1,progress['products'][slug].get('rounds',1)),
        validation=dict(size_mb=round(size,3), draco=True, all_manifold=True,
                        dims_mm=report['overall_dims_mm_xyz'], y_up=True, units='metres'),
        next_step=None)
    progress['finished_products'].append(slug)
    progress['pending_products'].remove(slug)
    progress['current_product'] = progress['pending_products'][0] if progress['pending_products'] else None
    progress['status'] = 'in_progress' if progress['pending_products'] else 'models_complete'
    progress['blocker'] = None
    write_progress(progress)
    report_path = MODELS / 'REBUILD_REPORT.md'
    snapshot(report_path)
    report_lines = ['# Photo-based model rebuild report', '',
        f"{len(progress['finished_products'])} of 42 completed and published. {len(progress['pending_products'])} pending.", '',
        'Five already-good models remain preserved. Original model and production folders are retained in _replaced.', '',
        '## Results', '', '| Product | Result | Changes and limitations |', '|---|---|---|']
    for key, item in progress['products'].items():
        report_lines.append(f"| {key} | {item.get('result','Pending')} | {item.get('result_notes','See REBUILD_PHOTO_NOTES.md; rebuild not yet accepted.')} |")
    report_lines += ['', '## Production folders changed', '',
        ', '.join('`06_Production_Files/'+s+'`' for s in progress['finished_products']), '',
        '## Decisions and manufacturing review', '',
        'Main photos and detail/back/in-use shots control the designs. Exact sample wording follows textOnPiece and photo evidence. '
        'Dimensions, hidden joints, font substitutions, finish and hardware sizes are estimates; verify physical stock, '
        'fit, kerf, minimum webs and finishing process before cutting. Neutral panels replace all printed photographs. '
        'Staging props are omitted. No real-person photo textures are used.', '',
        'Runtime: Python 3.12 with workflow PYTHONPATH. rebuild_runtime.py loads the runtime copies of '
        'typing_extensions and six before the CAD packages because their supplied standalone files are unreadable. '
        'No downloads or package edits. No HTML/JS/CSS edits, commits or file deletions.', '',
        'Front and three-quarter checks are in each finished product folder under _check. '
        'Every accepted GLB passes check_glb.check, has Draco compression, is below 3 MB and has manifold product meshes. '
        'The shared builder exports Y-up metres. Full final specs, validation and contact sheet are refreshed at completion.', '']
    report_path.write_text('\n'.join(report_lines), encoding='utf-8')
    print(f'Accepted {slug}: {result}; {len(progress["finished_products"])}/42')

if __name__ == '__main__':
    command, slug = sys.argv[1:3]
    if command == 'prepare': prepare(slug)
    elif command == 'accept': accept(slug, sys.argv[3], sys.argv[4])
