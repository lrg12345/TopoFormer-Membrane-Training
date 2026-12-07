"""Record the inputs and environment used for dataset curation."""

import hashlib
import json
from datetime import UTC, datetime
from importlib.metadata import version
from pathlib import Path

from rdkit import rdBase


def sha256_file(path):
    """Calculate a file checksum for provenance tracking.

    Parameters
    ----------
    path:
        Path to the file to hash.

    Returns
    -------
    str
        SHA-256 checksum as a hexadecimal string.

    Notes
    -----
    Files are read in chunks to avoid loading them entirely
    into memory.
    """
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_run_metadata(
    output_path,
    query_fasta,
    database_fasta,
    reference_smiles,
    min_identity,
    min_coverage,
    threads,
    activity_count,
):
    """Save input provenance and software metadata as JSON.

    Records input FASTA paths and SHA-256 checksums, reference
    ligand SMILES, sequence-selection thresholds, thread count,
    activity count, software versions, and data-source information.

    Parameters
    ----------
    output_path:
        Destination JSON path. Parent directories are created.
    query_fasta:
        FASTA file containing the query protein.
    database_fasta:
        Protein FASTA database used for sequence searching.
    reference_smiles:
        SMILES representation of the reference ligand.
    min_identity:
        Minimum sequence identity as a fraction from 0 to 1.
    min_coverage:
        Minimum query coverage as a fraction from 0 to 1.
    threads:
        Number of MMseqs2 CPU threads requested.
    activity_count:
        Number of experimental activity records exported.

    Returns
    -------
    dict
        Metadata dictionary written to the JSON file.

    Notes
    -----
    The metadata records that ChEMBL data were retrieved through
    the live API. It does not pin a specific ChEMBL release.
    """
    metadata = {
        "created_utc": datetime.now(UTC).isoformat(),
        "query_fasta": {
            "path": str(Path(query_fasta).resolve()),
            "sha256": sha256_file(query_fasta),
        },
        "database_fasta": {
            "path": str(Path(database_fasta).resolve()),
            "sha256": sha256_file(database_fasta),
        },
        "reference_smiles": reference_smiles,
        "min_identity": min_identity,
        "min_query_coverage": min_coverage,
        "threads": threads,
        "activity_count": activity_count,
        "software": {
            "protein_ligand_curator": version("protein-ligand-curator"),
            "rdkit": rdBase.rdkitVersion,
            "pandas": version("pandas"),
            "requests": version("requests"),
        },
        "data_sources": {
            "uniprot": "UniProtKB sequence data supplied as FASTA",
            "chembl": "Live ChEMBL REST API; release not pinned",
        },
    }

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(metadata, indent=2) + "\n",
        encoding="utf-8",
    )

    return metadata
