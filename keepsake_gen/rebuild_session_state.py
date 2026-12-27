import ast, json, hashlib
from pathlib import Path
from urllib.parse import unquote
from rebuild_control import MODELS, TOOLS, SITE, PROGRESS
from rebuild_next import DEFINITIONS
p=json.loads(PROGRESS.read_text(encoding='utf-8'))
catalog_text=(SITE/'products.js').read_text(encoding='utf-8')
catalog=json.loads(catalog_text[catalog_text.index('[',catalog_text.index('window.PRODUCTS')):catalog_text.rindex(']')+1])
catalog={x['slug']:x for x in catalog}
sources=json.loads((MODELS/'_rebuild_sources/source_index.json').read_text(encoding='utf-8'))
differences=[(x['slug'],str(SITE/unquote(catalog[x['slug']]['img'])),x['images'][0]) for x in sources
             if (SITE/unquote(catalog[x['slug']]['img'])).resolve()!=Path(x['images'][0]).resolve()]
print('Source path differences:',differences)
for slug in p['pending_products']:
    for name in ('products.py','products2.py'):
        text=(TOOLS/name).read_text(encoding='utf-8')
        for n in ast.parse(text).body:
            if isinstance(n,ast.FunctionDef) and n.name==slug.replace('-','_'):
                actual=ast.get_source_segment(text,n)
                print(slug, 'current definition',ast.dump(ast.parse(actual))==ast.dump(ast.parse(DEFINITIONS[slug])))
