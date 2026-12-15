"""MEDISCAN CHEM: SMILES parsing, 2D depiction and molecular descriptors with RDKit.

    parsing.py      SMILES text -> RDKit molecule, or a clear InvalidSmilesError
    descriptors.py  formula, molecular weight, LogP, H-bond donors/acceptors, TPSA, ...
    lipinski.py     Lipinski Rule of Five evaluation
    depiction.py    2D structure drawing as SVG
    service.py      puts it all together into the shared ResultEnvelope
"""
