"""Command-line workflow for protein–ligand dataset curation."""

import argparse
from pathlib import Path

from protein_ligand_curator.chemistry import DEFAULT_LIGAND_SMILES, parse_smiles
from protein_ligand_curator.dataset import (
    add_ligand_similarities,
    build_dataset,
)
from protein_ligand_curator.plots import (
    plot_ligand_similarity,
    plot_protein_identity,
)
from protein_ligand_curator.provenance import write_run_metadata
from protein_ligand_curator.sequence_search import run_mmseqs


def main():
    """Run the complete command-line protein–ligand curation workflow."""
    parser = argparse.ArgumentParser(
        description="Build an experimental protein-ligand dataset."
    )
    parser.add_argument("--query-fasta", type=Path, required=True)
    parser.add_argument("--database-fasta", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, default=Path("outputs/run"))
    parser.add_argument("--min-identity", type=float, default=0.50)
    parser.add_argument("--min-coverage", type=float, default=0.70)
    parser.add_argument("--threads", type=int, default=2)
    parser.add_argument(
        "--reference-smiles",
        type=str,
        default=DEFAULT_LIGAND_SMILES,
        help="Reference ligand SMILES (default: atorvastatin)",
    )
    parser.add_argument(
        "--reference-label",
        type=str,
        default=None,
        help="Display name for reference ligand in figures",
    )

    args = parser.parse_args()

    if not 0 <= args.min_identity <= 1:
        parser.error("--min-identity must be between 0 and 1")
    if not 0 <= args.min_coverage <= 1:
        parser.error("--min-coverage must be between 0 and 1")
    if args.threads < 1:
        parser.error("--threads must be positive")
    if parse_smiles(args.reference_smiles) is None:
        parser.error("--reference-smiles must be a valid SMILES string")

    for fasta in (args.query_fasta, args.database_fasta):
        if not fasta.is_file():
            parser.error(f"FASTA file not found: {fasta}")

    output = args.output_dir
    output.mkdir(parents=True, exist_ok=True)

    alignments = output / "alignments.tsv"
    raw_dataset = output / "activities.csv"
    enriched_dataset = output / "activities_with_similarity.csv"

    print("1. Searching protein sequences...", flush=True)
    run_mmseqs(
        query_fasta=args.query_fasta,
        database_fasta=args.database_fasta,
        output_path=alignments,
        tmp_dir=output / "mmseqs_tmp",
        threads=args.threads,
    )

    print("2. Retrieving ChEMBL activities...", flush=True)
    count = build_dataset(
        alignment_path=alignments,
        output_path=raw_dataset,
        min_identity=args.min_identity,
        min_query_coverage=args.min_coverage,
    )
    print(f"   Retrieved {count} activity records.", flush=True)

    if count == 0:
        print("No activities found. Raw CSV and alignments saved.")
        return

    print("3. Calculating ligand similarities...", flush=True)
    add_ligand_similarities(
        input_path=raw_dataset,
        output_path=enriched_dataset,
        reference_smiles=args.reference_smiles,
    )

    print("4. Generating figures...", flush=True)
    plot_protein_identity(
        alignments,
        output / "protein_identity.png",
        min_identity=args.min_identity,
    )
    plot_ligand_similarity(
        enriched_dataset,
        output / "ligand_similarity.png",
        reference_label=(
            args.reference_label
            or (
                "atorvastatin"
                if args.reference_smiles == DEFAULT_LIGAND_SMILES
                else "reference ligand"
            )
        ),
    )

    write_run_metadata(
        output_path=output / "run_metadata.json",
        query_fasta=args.query_fasta,
        database_fasta=args.database_fasta,
        reference_smiles=args.reference_smiles,
        min_identity=args.min_identity,
        min_coverage=args.min_coverage,
        threads=args.threads,
        activity_count=count,
    )

    print(f"Pipeline complete. Results: {output.resolve()}")


if __name__ == "__main__":
    main()
