"""Per-building hand-modelled modules: bldg/b_<BldgID with '-' -> '_'>.py, each exposing
    materials(M)                     optional: add materials (keys prefixed 'b<id>_') to dict M
    build(B, r, P, He, Ht)           required: emit the whole building into sc_lib.Builder B
sc_site.buildings() uses the module instead of the generic facade code when one exists."""
import os, importlib.util
DIR = os.path.dirname(os.path.abspath(__file__))
_cache = {}
def get(bid):
    if bid in _cache: return _cache[bid]
    p = os.path.join(DIR, "b_" + bid.replace("-", "_") + ".py"); mod = None
    if os.path.exists(p):
        try:
            spec = importlib.util.spec_from_file_location("b_" + bid.replace("-", "_"), p); mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
        except Exception as e:
            print("BLDG MODULE FAILED", bid, repr(e)); mod = None
    _cache[bid] = mod; return mod
def all_ids():
    return sorted(f[2:-3].replace("_", "-") for f in os.listdir(DIR) if f.startswith("b_") and f.endswith(".py"))
_ready = set()                 # modules whose materials were registered this build (files written later are ignored)
def ready(bid): return bid in _ready and get(bid)
def materials(M):
    for bid in all_ids():
        m = get(bid)
        if m and hasattr(m, "materials"):
            try: m.materials(M)
            except Exception as e: print("BLDG MATERIALS FAILED", bid, repr(e)); continue
        if m: _ready.add(bid)
