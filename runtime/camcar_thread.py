"""Thread designations sent to SolidCraft's `solid.thread` for the Camcar screws.

The Camcar catalogue (S1/S2024 p.12 Table I-1) prints #0-80 in its UNC column. ASME B1.1 has no UNC
#0: #0-80 is in the UNF series, and SolidCraft 0.59.0 refuses `#0-80 UNC`
("`#0-80 UNC` names no UNC size: its size and pitch are `#0-80 UNF`"). House rule: printed labels
win, so part codes, descriptions and the data/ tables keep the catalogue's `UNC`; only the
designation handed to `solid.thread` goes through `solid_thread_designation`. Releases 0.50 to
0.57 accept the ASME designation too.
"""

# catalogue designation -> ASME B1.1 designation
ASME_DESIGNATION = {'#0-80 UNC': '#0-80 UNF'}


def solid_thread_designation(catalogue):
    """The designation SolidCraft's solid.thread accepts for a catalogue thread designation."""
    return ASME_DESIGNATION.get(catalogue, catalogue)
