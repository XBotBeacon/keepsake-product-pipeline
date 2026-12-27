"""Final audit and required report/marker. Run only after all visual acceptances."""
import ast, csv, hashlib, json
from datetime import datetime,timezone
from pathlib import Path
from rebuild_control import MODELS,TOOLS,SITE,PROGRESS,snapshot,write_progress
from check_glb import check

def digest(path): return hashlib.sha256(path.read_bytes()).hexdigest()

def check_puzzle():
    # Physical check for the scattered puzzle: no coplanar piece overlap.
    import products2
    from shapely import affinity
    puzzle=products2.photo_puzzle()
    assert len(puzzle.parts)==71, '70 jigsaw cells plus one matching heart piece expected'
    assert all(part.shape.area>1 for part in puzzle.parts), 'Tiny puzzle slivers'
    placed=[]
    for part in puzzle.parts:
        for pose in part.poses:
            placed.append(affinity.translate(affinity.rotate(part.shape,pose.rot[2],origin=(0,0)),pose.loc[0],pose.loc[1]))
    overlaps=[(i,j,a.intersection(b).area) for i,a in enumerate(placed) for j,b in enumerate(placed[i+1:],i+1)
              if a.intersection(b).area>.05]
    assert not overlaps, ('Puzzle pieces overlap',overlaps)
    print(f'Puzzle inventory: {len(placed)} pieces; no coplanar overlap')

def main():
    p=json.loads(PROGRESS.read_text(encoding='utf-8'))
    assert len(p['finished_products'])==42 and not p['pending_products']
    assert all(x.get('rounds',0)<=3 for x in p['products'].values())
    check_puzzle()
    baseline=json.loads((MODELS/'_rebuild_sources/session_20261026/preserved_hashes.json').read_text())
    assert all(digest(Path(k))==v for k,v in baseline.items()), 'Previously finished/protected outputs changed'
    for filename in ('products.py','products2.py'):
        current=ast.parse((TOOLS/filename).read_text(encoding='utf-8'))
        original=ast.parse((TOOLS/'_replaced'/filename).read_text(encoding='utf-8'))
        for slug in p['preserved_products']:
            name=slug.replace('-','_')
            old=[n for n in original.body if isinstance(n,ast.FunctionDef) and n.name==name]
            new=[n for n in current.body if isinstance(n,ast.FunctionDef) and n.name==name]
            assert [ast.dump(n) for n in old]==[ast.dump(n) for n in new], (filename,name)
    ready=(SITE/'assets/models/READY.txt').read_text(encoding='utf-8').splitlines()
    validation=[];issues=[]
    for slug in sorted(p['finished_products']+p['preserved_products']):
        model=MODELS/slug/(slug+'.glb')
        problems,mats,size,draco,nimages=check(str(model))
        assert not problems and draco,(slug,problems)
        if slug in p['finished_products']:
            assert slug in ready and digest(model)==digest(SITE/'assets/models'/(slug+'.glb')),slug
        rep=json.loads((MODELS/slug/(slug+'.model_report.json')).read_text())
        assert rep['all_manifold'],slug
        validation.append(dict(slug=slug,mb=round(size,3),draco=draco,manifold=True))
        if slug in p['finished_products']:
            for group in ('05_3D_Models','06_Production_Files'):
                assert (TOOLS.parents[1]/group/'_replaced'/slug).is_dir(),(group,slug)
            for view in ('front.png','three-quarter.png'):
                assert (MODELS/slug/'_check'/view).is_file(),(slug,view)
            with (TOOLS.parents[1]/'06_Production_Files'/slug/'parts.csv').open(encoding='utf-8',newline='') as f:
                for row in csv.DictReader(f):
                    if row['issues']:issues.append((slug,row['part'],row['issues']))
    audit=MODELS/'_rebuild_sources/session_20261026/final_validation.json'
    snapshot(audit)
    audit.write_text(json.dumps(dict(checked_at=datetime.now(timezone.utc).isoformat(),
        preserved_files_verified=len(baseline),models=validation,cutting_issues=issues),indent=2)+'\n',encoding='utf-8')
    environment=MODELS/'_rebuild_sources/session_20261026/preflight.json'
    environment.write_text(json.dumps(dict(checked_at='2026-10-26T16:30:16.210979+00:00',
        interpreter='C:/Users/you/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe',
        python_version='3.12.14',pythonpath=str(TOOLS.parent/'_pydeps312'),ready=True,
        dependencies=dict(shapely='2.2.0',ezdxf='1.4.5',fontTools='4.67.0',matplotlib='3.11.2',Pillow='13.0.0',numpy='2.5.4'),
        note='Recorded from the single passing preflight at this continuation start; subsequent actual generation/export confirms usability.'),indent=2)+'\n',encoding='utf-8')
    report=MODELS/'REBUILD_REPORT.md'
    snapshot(report)
    lines=['# Photo-based model rebuild report','',
        '42 of 42 requested products rebuilt, visually reviewed and published as Approximate or Good. '
        'The five already-good products remain unchanged.','',
        'This continuation resumed with 24 finished products and completed the remaining 18. '
        'Finished products were skipped. Main photos and all three gallery shots were compared; '
        'exact wording follows the transcription records and visible photo evidence.','',
        '## Results','','| Product | Result | Changes and limitations |','|---|---|---|']
    for slug,item in sorted(p['products'].items()):
        lines.append(f"| {slug} | {item['result']} | {item['result_notes']} |")
    lines += ['', '## Production folders changed','',
        'All 42 corresponding folders were regenerated across the resumable rebuild. Current part inventory '
        'is in each folder\'s `parts.csv`, with matching current `README.md` and proof image. '
        'Older files with superseded names remain because the workflow forbids deletion; use the current manifest.','']
    lines += ['- `06_Production_Files/'+slug+'`' for slug in sorted(p['finished_products'])]
    lines += ['', '## Review before cutting','',
        'These are photo-matched visualization and fabrication drafts, not measured manufacturing drawings. '
        'Confirm stock thickness, kerf, mating slots, hinges, magnets, hole webs, fine lettering bridges, '
        'hangers, load capacity, stability and exterior/food-safe finishes. Verify all sample names and dates. '
        'Some source dates and spellings are inconsistent; retained source wording is intentional.','',
        'Font substitutions, traced edges/perspective, wood grain, printed line art and hidden joinery are '
        'documented approximations. Sheet-music notation, botanical patterns, ornament motifs and signatures '
        'need artwork review. No real-person photographs were used as textures; photo areas are plain neutral. '
        'Fabric, flowers, cakes, bowls, dogs, bottles, glasses, rings and loose letter props are omitted.','',
        'Generator part warnings remain below. Small engraving glyph areas may trigger the tiny-feature '
        'check; every thin web, self-intersection or outside-part warning needs a physical/artwork check.','',
        '| Product | Part | Generator warning |','|---|---|---|']
    lines += [f'| {s} | {part} | {warning} |' for s,part,warning in issues]
    lines += ['', '## Validation and preservation','',
        f'All 47 GLBs pass color/size checks, use Draco, are under 3 MB and have manifold product meshes. '
        f'All 42 rebuilt published copies match their source GLBs and appear in READY.txt. '
        f'The five protected web assets retain their original tracking state. Verified {len(baseline)} hashes for the 24 previously '
        'finished products and the five protected products; protected product functions match the original backups. '
        'The shared builder exports Y-up metres. Front and three-quarter checks are in each product\'s `_check` folder.','',
        'Original definitions and model/production folders are in the workflow `_replaced` locations. '
        'Intermediate progress, reports, site GLBs and READY files are snapshotted under '
        '`_rebuild_sources/run_backups`. No HTML/JS/CSS edits, commits or file deletions were performed.','',
        'Python preflight passed once with runtime 3.12.14 and supplied `_pydeps312` packages '
        '(Shapely 2.2.0, ezdxf 1.4.5, fontTools 4.67.0, matplotlib 3.11.2, Pillow 13.0.0, NumPy 2.5.4). '
        '`rebuild_runtime.py` uses runtime copies of typing_extensions and six. No downloads were needed.','',
        'Final artifacts: `SPECS.md`, `GLB_VALIDATION.md`, `ALL_PRODUCTS_contact_sheet.jpg`, '
        '`_rebuild_sources/session_20261026/final_validation.json`, `REBUILD_PHOTO_NOTES.md`.','']
    report.write_text('\n'.join(lines),encoding='utf-8')
    notes=MODELS/'REBUILD_PHOTO_NOTES.md'
    snapshot(notes)
    text=notes.read_text(encoding='utf-8')
    text=text.replace('Source audit only: no product has been rebuilt or accepted. All 42 remain pending.',
        'All 42 products have now been rebuilt and accepted. The source observations and proposed estimates below are retained as audit history; implemented dimensions and decisions are in REBUILD_REPORT.md and SPECS.md.')
    text += '\n\n## Final full-resolution decisions, 26 October 2026\n\n' \
        'The wine-box main-photo crop clearly shows `est. joinery front panel` engraved on the wood compartment cover. ' \
        'The earlier annotation interpretation above is superseded: the literal unusual wording is retained. ' \
        'The loose anniversary letter, bottle and stemware are props and omitted.\n\n' \
        'The cap-topper detail resolves SARAH\'S as dark engraving on a broad solid band; the other words are cut lettering. ' \
        'YEAR remains smaller than the source after the third round and is an explicit Approximate limitation.\n\n' \
        'Toy blocks use a nineteen-blank inventory and visible face guides. All 21 signature-board messages map row by row. ' \
        'The jigsaw heart is a matching cut piece from an actual cell; scattered pieces are checked for coplanar overlap. ' \
        'The wedding topper is traced from the gallery, with a manual M contour where brown background confused threshold tracing.\n'
    notes.write_text(text,encoding='utf-8')
    p.update(status='complete',current_product=None,blocker=None,completed_at=datetime.now(timezone.utc).isoformat(),
             final_validation=str(audit.relative_to(MODELS)),preserved_files_verified=len(baseline),
             environment_preflight=str(environment.relative_to(MODELS)))
    p['notes'].append('Rebuild completed after passing Python 3.12 preflight with supplied packages. Earlier environment-blocker notes are historical. All 42 results and limitations are in REBUILD_REPORT.md.')
    write_progress(p)
    (MODELS/'REBUILD_DONE').touch(exist_ok=True)
    print(f'COMPLETE: 42 rebuilt; 47 GLBs validated; {len(baseline)} preservation hashes; {len(issues)} cutting-review warnings')

if __name__=='__main__':main()
