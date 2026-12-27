"""Save the partial collar-tag definition checkpoint without accepting old GLBs.

Standard-library only: can run even when the CAD environment is unavailable.
Does not regenerate, publish, or mark any product finished.
"""
import ast
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parents[1]
MODELS = ROOT / '05_3D_Models'
AUDIT = MODELS / '_rebuild_sources'
SLUG = 'custom-collar-tag'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    timestamp = datetime.now(timezone.utc).isoformat()
    # Verify that every other definition, including all five good ones, is intact.
    original = ast.parse((TOOLS / '_replaced/products2.py').read_text(encoding='utf-8'))
    updated = ast.parse((TOOLS / 'products2.py').read_text(encoding='utf-8'))
    for tree in (original, updated):
        tree.body = [node for node in tree.body
                     if not isinstance(node, ast.FunctionDef) or node.name != 'custom_collar_tag']
    assert ast.dump(original) == ast.dump(updated), 'Unrelated product definitions changed'
    assert digest(TOOLS / 'products.py') == digest(TOOLS / '_replaced/products.py')
    compile((TOOLS / 'products2.py').read_text(encoding='utf-8'), 'products2.py', 'exec')

    baseline = json.loads((AUDIT / 'preservation_baseline.json').read_text(encoding='utf-8'))
    changed = [path for path, old in baseline.items() if digest(Path(path)) != old]
    assert not changed, changed
    backup_checks = {}
    for folder in ('05_3D_Models', '06_Production_Files'):
        source = ROOT / folder / SLUG
        backup = ROOT / folder / '_replaced' / SLUG
        source_hashes = {str(p.relative_to(source)): digest(p) for p in source.rglob('*') if p.is_file()}
        backup_hashes = {str(p.relative_to(backup)): digest(p) for p in backup.rglob('*') if p.is_file()}
        assert source_hashes == backup_hashes, folder
        backup_checks[folder] = {'files': len(source_hashes), 'identical_to_current': True}

    blocker = ('Blender Python 3.13 cannot import shapely; run_all.py custom-collar-tag exits at '
               'products.py import before export. Python 3.14 path remains access-denied. '
               'Ordinary, explicit-index and isolated pip attempts found no shapely distribution. '
               'A compatible accessible CAD environment is required to regenerate and validate.')
    progress_path = MODELS / 'REBUILD_PROGRESS.json'
    progress = json.loads(progress_path.read_text(encoding='utf-8'))
    assert SLUG not in progress.get('finished_products', [])
    progress.update(updated_at=timestamp, status='blocked_environment', current_product=SLUG,
                    blocker=blocker)
    progress['products'][SLUG].update(
        status='definition_ready_blocked', source_reviewed=True, full_resolution_reviewed=True,
        product_backup_created=True, definition_updated=True, syntax_checked=True,
        regenerated=False, rendered=False, validated=False, published=False, rounds=0,
        next_step='Restore compatible CAD dependencies, run run_all.py custom-collar-tag, then '
                  'Blender build, check_glb.py, front/three-quarter renders and visual comparison.',
        assumptions=['44 mm width retained; photo ~1.28:1 outline requires height 34.5 mm instead of 25.',
                     '1 mm brass blank; 4 mm corner radii; centered 3.5 mm hole 4 mm below top.',
                     'Black bold sans lettering, exact record wording; font is approximate.',
                     'Silver split ring approximated by two torus turns; collar D-ring is a prop.',
                     'No rear lettering inferred from gallery back slot, which shows oblique front.'])
    progress['notes'] = [
        'No rebuilt or published products. Do not add this draft to finished_products.',
        'Original product-definition backups remain in keepsake_gen/_replaced; only collar-tag function changed.',
        'Both collar-tag model and production folders backed up and hash-verified; original outputs unchanged.',
        'Resume current_product custom-collar-tag at regeneration, then remaining pending products.',
        'Do not run rebuild_save_audit.py: its old source-audit routine resets product progress and asserts original definitions.',
        'Do not create REBUILD_DONE until all 42 products complete the workflow.',
    ]
    progress_path.write_text(json.dumps(progress, indent=2) + '\n', encoding='utf-8')

    notes_path = MODELS / 'REBUILD_PHOTO_NOTES.md'
    notes = notes_path.read_text(encoding='utf-8')
    heading = '## Resume checkpoint: custom-collar-tag definition'
    if heading not in notes:
        notes += ('\n\n' + heading + '\n\n'
                  'Main and all three gallery images re-inspected at full resolution. Implemented '
                  'the progress-file assumptions in products2.py; syntax checked only. The brass '
                  'rounded rectangle, centered upper hole, three bold black centered lines and '
                  'perpendicular silver split-ring approximation replace the bone-shaped design. '
                  'No dog/collar image is used as a texture. Existing model is unchanged; definition '
                  'awaits generation and visual review. Width 44 mm retained, height changed from '
                  '25 to 34.5 mm because the source is plainly taller. Blank thickness, font, '
                  'corner radius, hole and ring dimensions are estimates needing physical review.\n')
        notes_path.write_text(notes, encoding='utf-8')

    review_path = MODELS / 'MODEL_REVIEW.md'
    review = review_path.read_text(encoding='utf-8')
    review = '\n'.join(
        '| custom-collar-tag | Still wrong | Existing GLB remains bone-shaped. Photo-based rounded brass '
        'rectangle definition prepared and syntax checked; regeneration blocked by missing shapely. '
        'No rendered comparison, acceptance or publication yet. |'
        if line.startswith('| custom-collar-tag |') else line for line in review.splitlines()) + '\n'
    review_path.write_text(review, encoding='utf-8')

    observations = json.loads((AUDIT / 'observations.json').read_text(encoding='utf-8'))
    report = [
        '# Model rebuild report — incomplete; CAD environment blocked', '',
        f'Checkpoint: {timestamp}', '',
        '0 of 42 models rebuilt, validated or published. One photo-based definition prepared '
        '(custom-collar-tag). All 42 remain unfinished. All five already-good models preserved. '
        'REBUILD_DONE has not been created because required regeneration and visual checks are incomplete.', '',
        '## This continuation', '',
        '- Read existing progress first; no finished products existed to redo.',
        '- Rechecked tools: Blender Python 3.13 lacks shapely; Python 3.14 remains access-denied. '
        'Pip attempts could not obtain a compatible distribution. No application-control or network policy changed.',
        '- Re-inspected the collar main and detail/back/in-use gallery at full resolution and used the exact textOnPiece record.',
        '- Backed up both collar model/production folders to their required _replaced/custom-collar-tag paths '
        'and verified every file hash. Original products.py/products2.py backups retained. '
        'Prior progress/report/notes/review preserved under _rebuild_sources/resume_20261026/.',
        '- Updated only custom_collar_tag() in products2.py: rounded brass rectangle, centered top hole, '
        'three black bold lines, upright orientation, perpendicular silver split-ring approximation. '
        'Width 44 mm retained; height 25 -> 34.5 mm to match the clearly taller source. '
        'Dog, fabric collar and collar D-ring omitted as props.',
        '- Python syntax passed; AST comparison confirms every other definition unchanged. '
        'All 90 original preservation-baseline file hashes passed. This is not geometry or visual acceptance.',
        '- run_all.py custom-collar-tag failed at missing shapely before export. '
        'Blender build, GLB validation and front/three-quarter renders therefore remain pending. '
        'The old bone-shaped GLB remains in place and its review row is Still wrong.', '',
        '## Changed production folders and publication', '',
        '- 06_Production_Files folders changed: none. Only backup copies were added.',
        '- Product model outputs overwritten: none. Site GLBs and READY.txt unchanged.',
        '- No HTML/JS/CSS edits, commits, file deletions or real-person photo textures.',
        '- SPECS.md, GLB_VALIDATION.md and ALL_PRODUCTS_contact_sheet.jpg remain unchanged; '
        'regenerate them after completed builds, not from this unvalidated definition.', '',
        '## Per-product result', '',
        '| Product | Result | Change or required rebuild |', '|---|---|---|',
    ]
    for slug in progress['pending_products']:
        status = 'Still wrong; definition prepared, build blocked' if slug == SLUG else 'Pending; environment blocked'
        detail = ('Definition changed as described above; current GLB not regenerated.' if slug == SLUG
                  else observations[slug]['outline_parts'])
        report.append(f'| {slug} | {status} | {detail.replace(chr(124), chr(47))} |')
    report += ['', '## Resume and cutting review', '',
               'Use an accessible interpreter with compatible shapely (including constrained Delaunay), '
               'ezdxf, fontTools, matplotlib, Pillow and NumPy. Resume custom-collar-tag at regeneration; '
               'do not rewrite its definition or backups blindly. Perform the required Blender build, '
               'Draco/size/Y-up/scale/material checks and front/three-quarter comparison before accepting '
               'or publishing. Keep finished_products empty until a product is actually completed.', '',
               'For the collar, confirm actual brass blank dimensions/thickness, corner radius, hole '
               'position and physical ring fit before manufacture; confirm font/layout in renders. '
               'Two closed ring turns approximate the split hardware. All other products still require '
               'the photo-based rebuild recorded in REBUILD_PHOTO_NOTES.md; those notes remain proposals. '
               'Do not use existing mismatched laser files as approval to cut.', '',
               'Do not run the old rebuild_save_audit.py on this state: it assumes unchanged definitions '
               'and resets statuses. The progress JSON is the resume authority. Finish with regenerated '
               'specs/validation/contact sheet and the completion marker only when all products are handled.', '']
    (MODELS / 'REBUILD_REPORT.md').write_text('\n'.join(report), encoding='utf-8')
    verification = dict(checked_at=timestamp, definition_syntax='pass',
                        unrelated_definitions_unchanged=True,
                        preserved_files=len(baseline), changed_preserved_files=changed,
                        product_backups=backup_checks,
                        regenerated=False, rendered=False, validated=False, published=False,
                        production_folders_changed=[], blocker=blocker)
    (AUDIT / 'resume_verification.json').write_text(json.dumps(verification, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(verification, indent=2))


if __name__ == '__main__':
    main()
