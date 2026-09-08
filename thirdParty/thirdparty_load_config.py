"""Load machine-local dependency paths from thirdparty-config.py into a dict.

Usage from *-build.py:
    sys.path.insert(0, str(ROOT / 'thirdParty'))
    from thirdparty_load_config import config
"""

import sys
from pathlib import Path

_THIRD_PARTY_DIR = Path(__file__).resolve().parent
_CONFIG_PATH = _THIRD_PARTY_DIR / 'thirdparty-config.py'

if not _CONFIG_PATH.is_file():
    example = _THIRD_PARTY_DIR / 'thirdparty-config.example.py'
    sys.exit(
        f'Missing third-party config: {_CONFIG_PATH}\n'
        f'Copy {example} to {_CONFIG_PATH} and set THIRD_PARTY_* variables.'
    )

_config_module = {}
with open(_CONFIG_PATH, 'r', encoding='utf-8') as _f:
    exec(compile(_f.read(), str(_CONFIG_PATH), 'exec'), _config_module)

config = {
    key.replace('THIRD_PARTY_', ''): _config_module.get(key, '')
    for key in _config_module
    if key.startswith('THIRD_PARTY_')
}
