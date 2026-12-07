"""Molecular fingerprinting and Tanimoto similarity calculations."""

from functools import lru_cache

from rdkit import Chem, DataStructs
from rdkit.Chem import rdFingerprintGenerator

DEFAULT_LIGAND_NAME = "Atorvastatin"
DEFAULT_LIGAND_CHEMBL_ID = "CHEMBL1487"

# Neutral atorvastatin, obtained from ChEMBL CHEMBL1487.
DEFAULT_LIGAND_SMILES = (
    "CC(C)c1c(C(=O)Nc2ccccc2)c(-c2ccccc2)"
    "c(-c2ccc(F)cc2)n1CC[C@@H](O)C[C@@H](O)CC(=O)O"
)


def parse_smiles(smiles: str | None):
    """Parse a SMILES string, returning None if missing or invalid."""
    if not isinstance(smiles, str) or not smiles.strip():
        return None

    return Chem.MolFromSmiles(smiles)


@lru_cache(maxsize=100000)
def _fingerprint(smiles: str, radius: int, fp_size: int):
    """Generate a cached Morgan fingerprint."""
    molecule = parse_smiles(smiles)

    if molecule is None:
        return None

    generator = rdFingerprintGenerator.GetMorganGenerator(
        radius=radius,
        fpSize=fp_size,
    )

    return generator.GetFingerprint(molecule)


def tanimoto_similarity(
    reference_smiles: str,
    ligand_smiles: str | None,
    radius: int = 2,
    fp_size: int = 2048,
) -> float | None:
    """Calculate Morgan fingerprint Tanimoto similarity.

    Both molecules retain their supplied chemical components and
    stereochemical representations. No salt stripping is performed.

    Invalid ligand structures return None.
    Invalid reference structures raise ValueError.
    """
    if radius < 0:
        raise ValueError("Fingerprint radius must be nonnegative.")

    if fp_size < 1:
        raise ValueError("Fingerprint size must be positive.")

    reference = _fingerprint(reference_smiles, radius, fp_size)

    if reference is None:
        raise ValueError("Invalid reference ligand SMILES.")

    if not isinstance(ligand_smiles, str) or not ligand_smiles.strip():
        return None

    ligand = _fingerprint(ligand_smiles, radius, fp_size)

    if ligand is None:
        return None

    return float(DataStructs.TanimotoSimilarity(reference, ligand))
