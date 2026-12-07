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
    """Save a horizontal bar chart of protein sequence identities.

    All alignment hits are displayed in descending order of
    sequence identity. A dashed line marks the selected identity
    threshold; this function does not filter out lower-scoring hits.

    Parameters
    ----------
    alignment_path:
        Path to the MMseqs2 alignment TSV.
    output_path:
        Destination image path. Parent directories are created.
    min_identity:
        Identity threshold to display as a fraction from 0 to 1.

    Returns
    -------
    None
        Saves the figure to disk without returning a value.

    Raises
    ------
    ValueError
        If the alignment file contains no protein hits.
    """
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
    """Save a histogram of ligand similarities to a reference.

    Reads an activity CSV containing molecule identifiers and
    Tanimoto similarities. Rows missing either value are excluded,
    and only the first occurrence of each molecule identifier
    contributes to the histogram.

    Parameters
    ----------
    input_path:
        CSV containing molecule_chembl_id and tanimoto_similarity.
    output_path:
        Destination image path. Parent directories are created.
    reference_label:
        Reference ligand name displayed in the figure title.

    Returns
    -------
    int
        Number of distinct molecules included in the histogram.

    Raises
    ------
    ValueError
        If either required CSV column is missing.
    """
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
