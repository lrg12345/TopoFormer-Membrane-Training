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
    """Parse a SMILES string into an RDKit molecule.

    Parameters
    ----------
    smiles:
        Molecular structure represented as SMILES. May be None.

    Returns
    -------
    rdkit.Chem.Mol or None
        Parsed molecule, or None for an empty, missing, or invalid
        SMILES string.

    Notes
    -----
    RDKit performs its normal parsing and sanitization. This
    function does not remove salts or standardize structures.
    """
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

    Computes fingerprint similarity between a reference molecule
    and a ligand using RDKit. Similarities range from 0 to 1.

    Parameters
    ----------
    reference_smiles:
        Valid SMILES representation of the reference molecule.
    ligand_smiles:
        Ligand SMILES. May be missing or invalid.
    radius:
        Morgan fingerprint radius (default 2).
    fp_size:
        Fingerprint bit-vector length (default 2048).

    Returns
    -------
    float or None
        Tanimoto similarity between 0 and 1, or None when the
        ligand structure cannot be parsed.

    Raises
    ------
    ValueError
        If the reference SMILES is invalid, the radius is negative,
        or the fingerprint size is less than 1.

    Notes
    -----
    Structures are used as supplied, without salt stripping or
    molecular standardization. Fingerprint similarity measures
    structural resemblance, not biological activity.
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
