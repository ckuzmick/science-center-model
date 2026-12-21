"""328-2: Cambridge Rindge and Latin School, east block (459 Broadway side, facing Joan Lorentz Park / the CRLS plaza).
Park and Broadway sides: Eduardo Catalano's 1976-77 Brutalist addition (board-formed concrete bands and fins, deep
ribbon windows, recessed ground storey on piers, rounded concrete drums), with the 2011 HMFH glass main entry on the
plaza. Cambridge St side: the 1932-33 Rindge Technical School (Ralph Harrington Doane): limestone ashlar, three storeys
over a stone base, tall grouped windows between pilaster strips, stone cornice and parapet.
Uses the shared CRLS facade kit in b_328_1.py."""
import math
import bldg

K = "b328_1_"


def _kit():
    return bldg.get("328-1")


def materials(M):
    _kit().materials(M)


def build(B, r, P, He, Ht):
    kit = _kit()
    cfg = dict(kit.CFG, He=He, Ht=Ht, seed=3282,
               floors=[0.0, 4.9, 9.1], top=14.9, sill=1.0, head=0.7, par=1.0, bay=3.3,
               mfloors=[0.0, 5.6, 10.6], mtop=14.9, mbay=3.4, mww=1.7, pilasters=True, portal=True, pil_min=16.0,
               nmech=10, nbulk=2, entrance=(472.0, -405.0))
    cfg["style"] = lambda dn, F: "lime" if (dn > -112 and F.n[1] > 0.3) else "conc"
    kit.build_block(B, P, cfg)
