"""Visualizations for curated protein–ligand datasets."""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

from protein_ligand_curator.sequence_search import load_alignments


def plot_protein_identity(
    alignment_path,
    output_path,
    min_identity=0.50,
):
    """Plot sequence identity for proteins in the search results."""
    hits = sorted(
        load_alignments(alignment_path),
        key=lambda hit: hit.identity,
        reverse=True,
    )

    if not hits:
        raise ValueError("No protein alignments available.")

    labels = [hit.target for hit in hits]
    identities = [hit.identity for hit in hits]

    fig, ax = plt.subplots(figsize=(7, 4))
    ax.barh(labels, identities, color="#4779A8")
    ax.axvline(
        min_identity,
        linestyle="--",
        color="#B34B42",
        label=f"Identity threshold ({min_identity:.0%})",
    )

    ax.set_xlim(0, 1.05)
    ax.invert_yaxis()
    ax.set_xlabel("Sequence identity to query")
    ax.set_title("Protein sequence similarity")
    ax.legend()
    fig.tight_layout()

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, dpi=200)
    plt.close(fig)


def plot_ligand_similarity(
    input_path,
    output_path,
    reference_label="atorvastatin",
):
    """Plot Tanimoto scores across distinct ChEMBL molecules."""
    df = pd.read_csv(input_path)

    required = {"molecule_chembl_id", "tanimoto_similarity"}
    if not required.issubset(df.columns):
        raise ValueError("Missing required ligand similarity columns.")

    molecules = (
        df.dropna(
            subset=["molecule_chembl_id", "tanimoto_similarity"]
        )
        .drop_duplicates("molecule_chembl_id")
    )

    similarities = molecules["tanimoto_similarity"]

    fig, ax = plt.subplots(figsize=(7, 4))
    ax.hist(
        similarities,
        bins=40,
        range=(0, 1),
        color="#4779A8",
        edgecolor="white",
    )

    ax.set_xlim(0, 1)
    ax.set_xlabel("Morgan fingerprint Tanimoto similarity")
    ax.set_ylabel("Number of unique ChEMBL molecules")
    ax.set_title(f"Chemical similarity to {reference_label}")

    fig.tight_layout()

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output_path, dpi=200)
    plt.close(fig)

    return len(molecules)
