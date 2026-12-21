"""Hand-detailed streetscape modules for the walk from the Science Center to CRLS: walk/w_<segment>.py.
Each module defines
    materials(M)          add its materials to M (keys prefixed w<seg>_ to stay unique)
    build(B, SITE)        add geometry to Builder B; return a list of instanced props (asset, x, y, None, scale, rot, z)
    CAMS = [(name, (x, y, z), (tx, ty, tz), lens_mm, shift_y), ...]   eye-level review cameras, names starting "5"
A module whose import, materials() or build() fails is skipped with a printed error, so one bad file never breaks the build."""
import importlib, os, glob, traceback
HERE = os.path.dirname(os.path.abspath(__file__))
_mods, _ready = None, []

def modules():
    global _mods
    if _mods is None:
        _mods = []
        for f in sorted(glob.glob(os.path.join(HERE, "w_*.py"))):
            n = os.path.basename(f)[:-3]
            try: _mods.append(importlib.import_module("walk." + n))
            except Exception: print("WALK IMPORT FAILED", n); traceback.print_exc()
    return _mods

def materials(M):
    _ready.clear()
    for m in modules():
        try: m.materials(M); _ready.append(m)
        except Exception: print("WALK MATERIALS FAILED", m.__name__); traceback.print_exc()

def build(B, SITE):
    out = []
    for m in list(_ready):
        try: out += list(m.build(B, SITE) or [])
        except Exception: print("WALK BUILD FAILED", m.__name__); traceback.print_exc()
    return out

def cams():
    out = []
    for m in modules(): out += list(getattr(m, "CAMS", []))
    return out
