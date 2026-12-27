"""Save a truthful resumable handoff after source inspection, without publishing."""
import importlib.util
import json
import hashlib
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MODELS = ROOT / '05_3D_Models'
OUT = MODELS / '_rebuild_sources'
TOOLS = Path(__file__).resolve().parent


def digest(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def save():
    rows = json.loads((OUT / 'source_index.json').read_text(encoding='utf-8'))
    observations = json.loads((OUT / 'observations.json').read_text(encoding='utf-8'))
    assert set(observations) == {r['slug'] for r in rows}
    baseline = json.loads((OUT / 'preservation_baseline.json').read_text(encoding='utf-8'))
    changed = [p for p, old in baseline.items() if digest(p) != old]
    assert not changed, changed
    backups = {n: digest(TOOLS / n) == digest(TOOLS / '_replaced' / n)
               for n in ('products.py', 'products2.py')}
    assert all(backups.values()), backups
    spec = importlib.util.spec_from_file_location('check_glb_readonly', TOOLS / 'check_glb.py')
    checker = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(checker)
    old_validation = []
    for row in rows:
        slug = row['slug']
        p = MODELS / slug / (slug + '.glb')
        issues, mats, size, draco, images = checker.check(p)
        old_validation.append(dict(slug=slug, existing_only=True, problems=issues,
                                   size_mb=size, draco=draco, images=images))
    verification = dict(checked_at=datetime.now(timezone.utc).isoformat(),
                        preserved_files=len(baseline), changed_preserved_files=changed,
                        definition_backups_match=backups,
                        existing_glbs=old_validation,
                        rebuilt_glbs=0, production_folders_changed=[], site_models_published=[])
    (OUT / 'verification.json').write_text(json.dumps(verification, indent=2), encoding='utf-8')
    progress_path = MODELS / 'REBUILD_PROGRESS.json'
    progress = json.loads(progress_path.read_text(encoding='utf-8'))
    assert progress.get('finished_products') == []
    notes = [
        '# Photo inspection and rebuild decisions', '',
        'Source audit only: no product has been rebuilt or accepted. All 42 remain pending.', '',
        'Main image is the authority; gallery detail/back/in-use images were inspected in seven '
        'contact sheets. Some gallery slots show front/oblique views despite being called back. '
        'Do not treat those as proof of hidden rear construction. Proposed dimensions below are '
        'unimplemented estimates. Preserve existing nominal size unless the main plainly '
        'contradicts its aspect or construction. Full-resolution tracing remains necessary '
        'for detailed lettering/artwork and is specifically called out below.', '',
        'Raw textOnPiece is retained verbatim to avoid silently changing source. Some records '
        'contain mojibake, misspellings, unusual dates, or annotation-like lines. Use actual photo '
        'and verified wording notes below to resolve them. Do not invent missing words. No '
        'photographs are to be textured onto models. Photo areas use plain neutral panels. '
        'Fabric, flowers, cakes, dogs, bowls and other staging props are omitted; missing '
        'prop-dependent appearance should be disclosed as Approximate.', '',
        'Existing engineering files are not cutting approval. Inferred joints, finishes, '
        'material thickness and small hardware need human review before manufacturing.', ''
    ]
    for i, row in enumerate(rows):
        slug = row['slug']
        obs = observations[slug]
        notes += [f'## {slug}', '',
                  f'Source inspection sheet: `_rebuild_sources/sources_{i // 6 + 1:02}.jpg` '
                  f'(row {i % 6 + 1}).', '',
                  f'Main: `{row["images"][0]}`. Gallery: detail/back/in-use in the indexed paths.', '',
                  '**Outline, parts and materials.** ' + obs['outline_parts'], '',
                  '**Text and placement.** ' + obs['text_layout'], '',
                  '**Proposed size decision (not implemented).** ' + obs['size_decision'], '',
                  '**Remaining checks / props / approximation.** ' + obs['human_review'], '',
                  'Raw `textOnPiece`:', '', '```text', row['textOnPiece'], '```', '']
        progress['products'][slug].update(
            status='pending', source_reviewed=True, rounds=0,
            source_sheet=f'_rebuild_sources/sources_{i // 6 + 1:02}.jpg',
            notes='REBUILD_PHOTO_NOTES.md#' + slug,
            product_backup_created=False, regenerated=False, rendered=False,
            validated=False, published=False)
        progress['updated_at'] = datetime.now(timezone.utc).isoformat()
        progress['source_reviewed_count'] = i + 1
        progress_path.write_text(json.dumps(progress, indent=2), encoding='utf-8')
    (MODELS / 'REBUILD_PHOTO_NOTES.md').write_text('\n'.join(notes), encoding='utf-8')
    report = [
        '# Model rebuild report — incomplete / environment blocked', '',
        '42 products pending; 0 rebuilt; 0 published. All five already-good models preserved. '
        'No completion marker created. This report is a resumable handoff, not completion.', '',
        '## Work completed', '',
        '- Read workflow, existing model review/specifications, product definitions, shared data model, '
        'geometry/builders, exporter, Blender builder, validation and specifications generator.',
        '- Backed up `08_Tools/keepsake_gen/products.py` and `products2.py` to '
        '`08_Tools/keepsake_gen/_replaced/`, skipping existing backups. Both backups match originals.',
        '- Inspected main and detail/back/in-use gallery images for all 42 pending products '
        '(168 images); recorded source paths, raw transcriptions, shape/parts/materials/hardware '
        'observations and proposed dimensional decisions.',
        '- Saved resumable `REBUILD_PROGRESS.json`, `REBUILD_PHOTO_NOTES.md`, seven source contact '
        'sheets, structured observations and preservation checks under `_rebuild_sources/`.',
        '- Read-only checked the existing 42 GLBs for material declarations, size and Draco. '
        'These are original models, not rebuilt/visually accepted outputs. Results in '
        '`_rebuild_sources/verification.json`.', '',
        '## Build blocker', '',
        'The available Blender Python is 3.13; Codex runtime Python is 3.12. Neither has the '
        'generator CAD dependencies. Shapely, ezdxf, fontTools and matplotlib were found under '
        '`C:/Users/you/AppData/Roaming/Python/Python314/site-packages`, including CPython 3.14 '
        'binary extensions. The interpreter referenced by their launcher '
        '(`C:/Users/you/AppData/Local/Python/pythoncore-3.14-64/python.exe`) is inaccessible '
        'in this session. A launcher attempt also reported an Application Control policy block. '
        'These packages cannot be loaded into Python 3.12/3.13. A pip install into the brand '
        'workspace failed because socket access is blocked (WinError 10013). No security '
        'policy was changed or bypassed.', '',
        'Needed to resume: an accessible Python environment with compatible shapely, ezdxf, '
        'fontTools, matplotlib, Pillow and NumPy. No user design decisions are required. '
        'Do not replace the production geometry pipeline with hand-modeled Blender-only meshes.', '',
        '## Preservation and changed folders', '',
        f'- SHA-256 verified {len(baseline)} protected model/site files unchanged; details in '
        '`_rebuild_sources/preservation_baseline.json` and `verification.json`.',
        '- Protected model folders: engraved-award, sport-plaque, couples-plaque, '
        'baby-stats-plaque, baby-blessing-plaque. No writes to those folders.',
        '- `06_Production_Files` folders changed: **none**.',
        '- Product model folders overwritten: **none**. Per-product backups have not been needed '
        'yet; create both required model/production backups before each future rebuild.',
        '- Site model copies / READY entries changed: **none**.',
        '- HTML/JS/CSS changes by this run: **none**. Existing user changes were preserved. '
        'No commits, file deletions, generated faces or real-person photo textures.',
        '- `MODEL_REVIEW.md`, `SPECS.md`, `GLB_VALIDATION.md` and '
        '`ALL_PRODUCTS_contact_sheet.jpg` left intact because no models were rebuilt. '
        'Do not confuse the new source inspection sheets with generated model renders.', '',
        '## Per-product result and required changes', '',
        '| Product | Result | Required rebuild (not yet made) |',
        '|---|---|---|'
    ]
    for row in rows:
        slug = row['slug']
        report.append(f'| {slug} | Pending — environment blocked | '
                      + observations[slug]['outline_parts'].replace('|', '/') + ' |')
    report += ['', '## Resume procedure', '',
               '1. Read `REBUILD_PROGRESS.json` first and skip `finished_products` (currently empty). '
               'Read the workflow again and the specific product photo notes; use source images '
               'at full resolution for detailed tracing.',
               '2. Use the compatible Python environment; leave five protected models untouched. '
               'Keep `products.py`/`products2.py` original backup copies; do not overwrite them.',
               '3. Before each product mutation, back up its model folder and production folder '
               'to the workflow `_replaced/<slug>/` locations, once. Redefine the product in the '
               'existing definitions/helpers; regenerate laser files and geometry together.',
               '4. Run generator, Blender builder, check_glb.py, and front/three-quarter renders '
               'in `<slug>/_check/`; compare visually, fixing up to three rounds. Check Draco, '
               '<=3 MB, Y-up, real scale, colors, text, joint contact and manifold meshes.',
               '5. Only accepted Good/Approximate products get a review-row update, site copy and '
               'unique READY line. Record progress after each product. Do not mark photo audit '
               'alone as finished.',
               '6. Once all products are handled, regenerate specs/GLB validation/contact sheet, '
               'replace this incomplete report with final per-product results and cutting '
               'caveats, then create empty `REBUILD_DONE`.', '',
               '## Human review before cutting', '',
               'Per-product concerns and proposed dimension changes are in `REBUILD_PHOTO_NOTES.md`. '
               'Key unresolved details include intricate topper connections, toy-block count and '
               'face assignment, genealogy branch connections, deck-box crest, stand/hinge/stake '
               'joints, actual bowl/cavity dimensions, and ambiguous source punctuation. Existing '
               'review wording is not authoritative: the main shows SARAH ELIZABETH CHEN and '
               'Willa Marie, rather than MARY/Willa Mae stated in the old review.', '']
    (MODELS / 'REBUILD_REPORT.md').write_text('\n'.join(report), encoding='utf-8')
    print(json.dumps(dict(source_reviewed=42, rebuilt=0, published=0,
                          preserved_files_unchanged=len(baseline), backups_match=backups,
                          existing_glb_failures=sum(bool(v['problems']) for v in old_validation),
                          done_marker_exists=(MODELS / 'REBUILD_DONE').exists())))


if __name__ == '__main__':
    save()
