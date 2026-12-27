"""Check a candidate CAD interpreter without changing or accepting any models.

Run with an interpreter that should contain the generator dependencies.
--checkpoint records a failed preflight while preserving the previous checkpoint.
Does not install packages, reset product states, generate, publish, or delete files.
"""
import argparse
import ast
import hashlib
import importlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parents[1]
MODELS = ROOT / '05_3D_Models'
AUDIT = MODELS / '_rebuild_sources'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--checkpoint', action='store_true')
    args = parser.parse_args()
    now = datetime.now(timezone.utc)
    dependencies = {}
    for name in ('shapely', 'ezdxf', 'fontTools', 'matplotlib', 'PIL', 'numpy'):
        try:
            module = importlib.import_module(name)
            dependencies[name] = {'available': True, 'version': getattr(module, '__version__', '?')}
            if name == 'shapely':
                assert hasattr(module, 'constrained_delaunay_triangles'), 'constrained_delaunay_triangles unavailable'
        except Exception as error:
            dependencies[name] = {'available': False, 'error': str(error)}
    missing = [name for name, result in dependencies.items() if not result['available']]
    result = {'checked_at': now.isoformat(), 'interpreter': sys.executable,
              'python_version': sys.version, 'dependencies': dependencies,
              'ready': not missing}
    if args.checkpoint and missing:
        progress_path = MODELS / 'REBUILD_PROGRESS.json'
        progress = json.loads(progress_path.read_text(encoding='utf-8'))
        # This checkpoint is for the unchanged, blocked collar build only.
        assert progress['current_product'] == 'custom-collar-tag'
        assert not progress['finished_products'], 'Do not replace a newer successful checkpoint'
        baseline = json.loads((AUDIT / 'preservation_baseline.json').read_text(encoding='utf-8'))
        changed = [path for path, old in baseline.items() if digest(Path(path)) != old]
        assert not changed, f'Preserved files changed: {changed}'
        result['preserved_files_verified'] = len(baseline)
        result['changed_preserved_files'] = changed
        for filename in ('products.py', 'products2.py'):
            current = ast.parse((TOOLS / filename).read_text(encoding='utf-8'))
            original = ast.parse((TOOLS / '_replaced' / filename).read_text(encoding='utf-8'))
            for tree in (current, original):
                tree.body = [node for node in tree.body
                             if not isinstance(node, ast.FunctionDef) or node.name != 'custom_collar_tag']
            assert ast.dump(current) == ast.dump(original), filename
        result['unrelated_definitions_unchanged'] = True
        backups = {}
        for folder in ('05_3D_Models', '06_Production_Files'):
            source = ROOT / folder / 'custom-collar-tag'
            backup = ROOT / folder / '_replaced' / 'custom-collar-tag'
            source_hashes = {str(p.relative_to(source)): digest(p) for p in source.rglob('*') if p.is_file()}
            backup_hashes = {str(p.relative_to(backup)): digest(p) for p in backup.rglob('*') if p.is_file()}
            assert source_hashes == backup_hashes, folder
            backups[folder] = {'files': len(source_hashes), 'original_outputs_unchanged': True}
        result['product_backups_verified'] = backups
        stamp = now.strftime('%Y%m%dT%H%M%S%fZ')
        snapshot = AUDIT / ('preflight_' + stamp)
        snapshot.mkdir(parents=True, exist_ok=False)
        for filename in ('REBUILD_PROGRESS.json', 'REBUILD_REPORT.md'):
            source = MODELS / filename
            if source.exists():
                (snapshot / filename).write_bytes(source.read_bytes())
        blocker = ('CAD preflight failed: ' + ', '.join(missing) + ' unavailable in Blender Python 3.13. '
                   'run_all.py custom-collar-tag fails importing shapely before export. '
                   'Direct HTTPS to pypi.org fails with WinError 10013 (socket permission denied); '
                   'pip cannot obtain dependencies. The previous Python 3.14 interpreter path is '
                   'not callable in this session. No policy was changed or bypassed.')
        result['blocker'] = blocker
        progress.update(updated_at=now.isoformat(), status='blocked_environment', blocker=blocker)
        progress['environment_preflight'] = str((snapshot / 'environment.json').relative_to(MODELS))
        progress['products']['custom-collar-tag']['last_build_attempt_at'] = now.isoformat()
        progress['products']['custom-collar-tag']['last_build_error'] = "ModuleNotFoundError: No module named 'shapely' (before export)"
        note = ('Run rebuild_preflight.py with a candidate CAD interpreter before retrying generation. '
                'A pass requires Shapely with constrained Delaunay, ezdxf, fontTools, matplotlib, Pillow and NumPy. '
                'This script does not generate, accept or publish products.')
        if note not in progress['notes']:
            progress['notes'].append(note)
        (snapshot / 'environment.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
        progress_path.write_text(json.dumps(progress, indent=2) + '\n', encoding='utf-8')
        report_path = MODELS / 'REBUILD_REPORT.md'
        previous = (snapshot / 'REBUILD_REPORT.md').read_text(encoding='utf-8')
        summary = [
            '# Model rebuild report — latest continuation remains blocked', '',
            'Checkpoint: ' + now.isoformat(), '',
            '0 of 42 models completed; all 42 remain pending. No product was marked finished or published. '
            'The five already-good models are untouched. REBUILD_DONE is absent because the required '
            'generation, rendering, comparison and validation have not completed.', '',
            '## Current continuation', '',
            '- Read REBUILD_PROGRESS.json first and followed the resume point: custom-collar-tag regeneration.',
            '- Retried run_all.py custom-collar-tag; it failed importing Shapely before writing outputs.',
            '- Confirmed missing Shapely, ezdxf, fontTools, matplotlib and Pillow in Blender Python. NumPy is available.',
            '- Confirmed package downloads are blocked by socket permissions (WinError 10013). '
            'The previous Python 3.14 path cannot be invoked. No further repeated download attempts are needed '
            'until environment access changes.',
            f'- Verified all {len(baseline)} preservation-baseline hashes, unchanged unrelated product definitions, '
            'and both collar backup folders against their untouched originals.',
            '- Added rebuild_preflight.py for a quick dependency check with the next candidate interpreter. '
            'Its --checkpoint option is limited to this original blocked collar state and cannot reset a successful run.',
            '- Backed up the preceding report and progress before updating them. Diagnostic evidence: '
            '`' + str((snapshot / 'environment.json').relative_to(MODELS)).replace('\\', '/') + '`.', '',
            '## Decisions and next action', '',
            'Keep the prepared collar definition and existing source-photo notes. Do not publish the old bone-shaped '
            'GLB or count source review as a completed rebuild. Do not prepare more untestable definitions while '
            'the first resumed product cannot be regenerated. Use an accessible CAD interpreter that passes '
            'rebuild_preflight.py, then resume workflow step 3 for custom-collar-tag. No design answer is needed.', '',
            'Production folders changed this continuation: none. No model, production file, site GLB, READY.txt, '
            'HTML, JS or CSS was edited. No commits, deletions or real-person photo textures.', '',
            'The earlier per-product results, photo-based decisions and cutting-review notes follow unchanged.', '',
            '---', '', previous,
        ]
        report_path.write_text('\n'.join(summary), encoding='utf-8')
    print(json.dumps(result, indent=2))
    return 2 if missing else 0


if __name__ == '__main__':
    raise SystemExit(main())
