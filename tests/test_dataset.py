"""Offline tests for activity dataset construction."""

import csv

from protein_ligand_curator import dataset
from protein_ligand_curator.chemistry import DEFAULT_LIGAND_SMILES


def test_dataset_export(tmp_path, monkeypatch):
    """Preserve activity IDs, metadata, and missing values."""
    alignments = tmp_path / "alignments.tsv"
    alignments.write_text(
        "QUERY\tQ9Y6L6\t0.800\t100\t100\t100\t1.0\t1.0\t1e-20\t90\n"
        "QUERY\tEXCLUDED\t0.200\t100\t100\t100\t1.0\t1.0\t1e-10\t40\n"
    )

    def fake_targets(accession):
        assert accession == "Q9Y6L6"
        return ["CHEMBL_TEST"]

    def fake_activities(target_id, page_size):
        assert target_id == "CHEMBL_TEST"
        return [
            {
                "activity_id": 2,
                "molecule_chembl_id": "CHEMBL2",
                "standard_type": "IC50",
                "standard_value": None,
                "canonical_smiles": None,
            },
            {
                "activity_id": 1,
                "molecule_chembl_id": "CHEMBL1",
                "standard_type": "Inhibition",
                "standard_value": 75.0,
                "standard_units": "%",
                "canonical_smiles": "CCO",
            },
        ]

    monkeypatch.setattr(
        dataset, "find_single_protein_targets", fake_targets
    )
    monkeypatch.setattr(
        dataset, "fetch_activities", fake_activities
    )

    output = tmp_path / "dataset.csv"
    count = dataset.build_dataset(alignments, output)

    with output.open(newline="") as handle:
        rows = list(csv.DictReader(handle))

    assert count == 2
    assert [int(r["activity_id"]) for r in rows] == [1, 2]
    assert all(r["uniprot_accession"] == "Q9Y6L6" for r in rows)
    assert all(r["target_chembl_id"] == "CHEMBL_TEST" for r in rows)
    assert float(rows[0]["sequence_identity"]) == 0.8
    assert rows[0]["standard_value"] == "75.0"
    assert rows[1]["standard_value"] == ""
    assert rows[1]["canonical_smiles"] == ""


def test_similarity_enrichment_preserves_rows(tmp_path):
    """Ensure similarity enrichment keeps every activity."""
    source = tmp_path / "raw.csv"
    output = tmp_path / "enriched.csv"

    with source.open("w", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=["activity_id", "canonical_smiles"],
        )
        writer.writeheader()
        writer.writerows([
            {"activity_id": 1, "canonical_smiles": DEFAULT_LIGAND_SMILES},
            {"activity_id": 2, "canonical_smiles": ""},
            {"activity_id": 3, "canonical_smiles": "CCO"},
        ])

    count = dataset.add_ligand_similarities(source, output)

    with output.open(newline="") as handle:
        rows = list(csv.DictReader(handle))

    assert count == 3
    assert [int(r["activity_id"]) for r in rows] == [1, 2, 3]
    assert float(rows[0]["tanimoto_similarity"]) == 1.0
    assert rows[1]["tanimoto_similarity"] == ""
    assert 0 < float(rows[2]["tanimoto_similarity"]) < 1
