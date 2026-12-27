"""Refresh required summaries with no product regeneration, then audit and finish."""
import json,subprocess,sys
from rebuild_control import MODELS,TOOLS,PROGRESS,snapshot
p=json.loads(PROGRESS.read_text(encoding='utf-8'))
assert len(p['finished_products'])==42 and not p['pending_products']
for name in ('SPECS.md','GLB_VALIDATION.md','ALL_PRODUCTS_contact_sheet.jpg'):
    snapshot(MODELS/name)
out=MODELS/'_rebuild_sources/session_20261026'
for script,logname in [('make_specs.py','specs.log'),('check_glb.py','glb_validation.log')]:
    log=out/logname
    snapshot(log)
    with log.open('w',encoding='utf-8') as stream:
        result=subprocess.run([sys.executable,str(TOOLS/'rebuild_runtime.py'),script],stdout=stream,stderr=subprocess.STDOUT)
    print(log.read_text(encoding='utf-8')[-1800:])
    assert result.returncode==0,(script,log)
import rebuild_session_finish
rebuild_session_finish.main()
