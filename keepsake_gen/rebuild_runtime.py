"""Run generator scripts with Python 3.12 and the supplied CAD packages.

Two standalone dependency files in _pydeps312 are unreadable in this session.
Use the runtime's already installed copies; no package installation is needed.
PYTHONPATH remains the workflow's _pydeps312 directory.
"""
import sys
import runpy
from pathlib import Path

sys.path.insert(0, str(Path(sys.prefix) / 'Lib/site-packages'))
import typing_extensions
import six
sys.path.pop(0)

if __name__ == '__main__':
    target = Path(__file__).parent / sys.argv[1]
    sys.argv = [str(target), *sys.argv[2:]]
    sys.path.insert(0, str(target.parent))
    runpy.run_path(str(target), run_name='__main__')
