"""Generate/build/check selected pending products, recording stages without visual acceptance."""
import json
import os
from pathlib import Path
import subprocess
import sys
from rebuild_control import MODELS, TOOLS, PROGRESS, snapshot, write_progress

BLENDER = r'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe'
for slug in sys.argv[1:]:
    state=json.loads(PROGRESS.read_text(encoding='utf-8'))
    assert slug not in state['finished_products']+state['preserved_products']
    folder=MODELS/slug
    logs=folder/'_check'
    logs.mkdir(exist_ok=True)
    stages=[('generate',[sys.executable,str(TOOLS/'rebuild_runtime.py'),'rebuild_next.py',slug]),
            ('blender',[BLENDER,'-b','--factory-startup','--python',str(TOOLS/'blender_build.py'),
                        '--','--samples','24','--res','1200','900',slug]),
            ('views',[BLENDER,'-b','--factory-startup','--python',str(TOOLS/'rebuild_check_views.py'),'--',slug])]
    for stage,command in stages:
        log=logs/(stage+'.log')
        snapshot(log)
        with log.open('w',encoding='utf-8') as output:
            result=subprocess.run(command,stdout=output,stderr=subprocess.STDOUT)
        if result.returncode:
            print(log.read_text(encoding='utf-8')[-3500:],flush=True)
            raise SystemExit(f'{slug}: {stage} failed; {log}')
        state=json.loads(PROGRESS.read_text(encoding='utf-8'))
        rounds=state['products'][slug].get('rounds',0)+(1 if stage=='generate' else 0)
        state['products'][slug].update(status='awaiting_visual_review',
            regenerated=True,rendered=stage=='views',rounds=rounds)
        write_progress(state)
        print(slug,stage,'complete',flush=True)
    from check_glb import check
    issues,mats,mb,draco,nimages=check(str(folder/(slug+'.glb')))
    rep=json.loads((folder/(slug+'.model_report.json')).read_text())
    print(json.dumps(dict(slug=slug,size_mb=round(mb,3),draco=draco,problems=issues,
                          manifold=rep['all_manifold'],dims=rep['overall_dims_mm_xyz'])),flush=True)
