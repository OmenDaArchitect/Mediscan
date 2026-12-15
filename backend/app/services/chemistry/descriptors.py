"""Molecular descriptors calculated with RDKit. Every value here is computed, never looked up."""

from dataclasses import dataclass

from rdkit import Chem
from rdkit.Chem import Crippen, Descriptors, rdMolDescriptors
from rdkit.Chem.rdchem import Mol


@dataclass(frozen=True)
class MolecularDescriptors:
    canonical_smiles: str
    formula: str
    molecular_weight: float  # average molecular weight, g/mol
    exact_mass: float  # monoisotopic mass, Da
    logp: float  # Wildman–Crippen LogP estimate
    h_bond_donors: int  # Lipinski definition: number of NH and OH groups
    h_bond_acceptors: int  # Lipinski definition: number of N and O atoms
    tpsa: float  # topological polar surface area, Å²
    rotatable_bonds: int
    ring_count: int
    heavy_atoms: int
    fragment_count: int
    formal_charge: int


def calculate_descriptors(mol: Mol) -> MolecularDescriptors:
    return MolecularDescriptors(
        canonical_smiles=Chem.MolToSmiles(mol),
        formula=rdMolDescriptors.CalcMolFormula(mol),
        molecular_weight=Descriptors.MolWt(mol),
        exact_mass=Descriptors.ExactMolWt(mol),
        logp=Crippen.MolLogP(mol),
        h_bond_donors=rdMolDescriptors.CalcNumLipinskiHBD(mol),
        h_bond_acceptors=rdMolDescriptors.CalcNumLipinskiHBA(mol),
        tpsa=rdMolDescriptors.CalcTPSA(mol),
        rotatable_bonds=rdMolDescriptors.CalcNumRotatableBonds(mol),
        ring_count=rdMolDescriptors.CalcNumRings(mol),
        heavy_atoms=mol.GetNumHeavyAtoms(),
        fragment_count=len(Chem.GetMolFrags(mol)),
        formal_charge=Chem.GetFormalCharge(mol),
    )
