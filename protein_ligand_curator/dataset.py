"""Construct activity-level protein–ligand datasets."""

import csv
from pathlib import Path

from protein_ligand_curator.chembl import fetch_activities, find_single_protein_targets
from protein_ligand_curator.sequence_search import (
    filter_alignments,
    load_alignments,
)

ACTIVITY_FIELDS = (
    "activity_id",
    "molecule_chembl_id",
    "assay_chembl_id",
    "assay_type",
    "standard_type",
    "standard_relation",
    "standard_value",
    "standard_units",
    "canonical_smiles",
    "target_organism",
)

OUTPUT_FIELDS = (
    "uniprot_accession",
    "sequence_identity",
    "query_coverage",
    "target_coverage",
    "target_chembl_id",
    *ACTIVITY_FIELDS,
)


def build_dataset(
    alignment_path: str | Path,
    output_path: str | Path,
    min_identity: float = 0.50,
    min_query_coverage: float = 0.70,
) -> int:
    """Build an experimental protein–ligand activity dataset.

    Filter MMseqs2 alignment results by sequence identity and query
    coverage, identify matching ChEMBL SINGLE PROTEIN targets using
    UniProt accessions, and retrieve their experimental activities.

    This function requires internet access to the ChEMBL API. It
    preserves individual activity records and missing measurements;
    it does not classify activities as inhibitors or non-inhibitors.

    Parameters
    ----------
    alignment_path:
        Path to the MMseqs2 alignment TSV. Target identifiers must
        correspond to UniProt accessions.
    output_path:
        Destination CSV file. Parent directories are created.
    min_identity:
        Minimum sequence identity as a fraction from 0 to 1.
    min_query_coverage:
        Minimum query coverage as a fraction from 0 to 1.

    Returns
    -------
    int
        Number of experimental activity records exported.
    """
    hits = filter_alignments(
        load_alignments(alignment_path),
        min_identity=min_identity,
        min_query_coverage=min_query_coverage,
    )

    rows = []
    for hit in hits:
        target_ids = find_single_protein_targets(hit.target)

        for target_id in target_ids:
            activities = fetch_activities(target_id, page_size=100)

            for activity in activities:
                row = {
                    "uniprot_accession": hit.target,
                    "sequence_identity": hit.identity,
                    "query_coverage": hit.query_coverage,
                    "target_coverage": hit.target_coverage,
                    "target_chembl_id": target_id,
                }
                row.update({
                    field: activity.get(field)
                    for field in ACTIVITY_FIELDS
                })
                rows.append(row)

    rows.sort(
        key=lambda row: (
            row["uniprot_accession"],
            int(row["activity_id"]),
        )
    )

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=OUTPUT_FIELDS)
        writer.writeheader()
        writer.writerows(rows)

    return len(rows)


def add_ligand_similarities(
    input_path: str | Path,
    output_path: str | Path,
    reference_smiles: str | None = None,
    radius: int = 2,
    fp_size: int = 2048,
) -> int:
    """Add reference-ligand Tanimoto scores to an activity CSV.

    Preserves individual experimental records, including those with
    missing or invalid ligand structures.
    """
    from protein_ligand_curator.chemistry import (
        DEFAULT_LIGAND_SMILES,
        tanimoto_similarity,
    )

    if reference_smiles is None:
        reference_smiles = DEFAULT_LIGAND_SMILES

    input_path = Path(input_path)
    output_path = Path(output_path)

    # Calculate once per distinct supplied SMILES, not per activity.
    similarity_cache = {}

    with input_path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames or "canonical_smiles" not in reader.fieldnames:
            raise ValueError("Input CSV must contain canonical_smiles.")

        fieldnames = [
            *[f for f in reader.fieldnames if f != "tanimoto_similarity"],
            "tanimoto_similarity",
        ]

        rows = []
        for row in reader:
            smiles = row.get("canonical_smiles") or None

            if smiles not in similarity_cache:
                similarity_cache[smiles] = tanimoto_similarity(
                    reference_smiles,
                    smiles,
                    radius=radius,
                    fp_size=fp_size,
                )

            score = similarity_cache[smiles]
            row["tanimoto_similarity"] = (
                "" if score is None else score
            )
            rows.append(row)

    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    return len(rows)


build_demo_dataset = build_dataset
