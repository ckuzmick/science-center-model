"""Walk segment C: Broadway from Quincy St east past the Cambridge Public Library to CRLS."""
CAMS = [
    ("54_walk_broadway_west", (180.7, -298.6, 1.65), (242.8, -363.7, 1.65), 24, 0.15),
    ("55_walk_library", (303.3, -418.5, 1.65), (368.0, -481.0, 1.65), 24, 0.15),
    ("55b_walk_lorentz_gate", (424.0, -534.0, 1.65), (405.0, -440.0, 1.65), 24, 0.15),
    ("56_walk_crls", (451.4, -513.5, 1.65), (506.8, -455.7, 1.65), 24, 0.15),
    ("56b_walk_crls_plaza", (512.0, -451.0, 1.65), (472.0, -405.0, 1.65), 24, 0.15),
]
def materials(M): pass
def build(B, SITE): return []
