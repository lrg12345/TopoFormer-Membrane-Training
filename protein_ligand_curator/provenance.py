"""Record the inputs and environment used for dataset curation."""

import hashlib
import json
from datetime import UTC, datetime
from importlib.metadata import version
from pathlib import Path

from rdkit import rdBase


def sha256_file(path):
    """Calculate the SHA-256 checksum of an input file."""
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
    """Write reproducibility metadata for a completed CLI run."""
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
