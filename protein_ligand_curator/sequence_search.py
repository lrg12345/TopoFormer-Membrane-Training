"""Parse and filter MMseqs2 protein sequence alignments."""

import csv
import math
from dataclasses import dataclass
from pathlib import Path

FIELDS = (
    "query", "target", "fident", "alnlen", "qlen",
    "tlen", "qcov", "tcov", "evalue", "bits",
)


@dataclass(frozen=True)
class SequenceHit:
    """A protein alignment reported by MMseqs2."""

    query: str
    target: str
    identity: float
    query_coverage: float
    target_coverage: float
    alignment_length: int
    evalue: float
    bit_score: float


def load_alignments(path: str | Path) -> list[SequenceHit]:
    """Read MMseqs2 alignment results from a tab-separated file.

    The input must contain the columns defined by FIELDS, in their
    expected order, without a header row. Identity and coverage
    are represented as fractions between 0 and 1.

    Parameters
    ----------
    path:
        Path to the MMseqs2 alignment TSV.

    Returns
    -------
    list[SequenceHit]
        Parsed alignment records in their original file order.

    Raises
    ------
    ValueError
        If an identity or coverage value is nonfinite or outside
        the interval [0, 1].
    FileNotFoundError
        If the input file does not exist.
    """
    hits = []

    with open(path, newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(
            handle, fieldnames=FIELDS, delimiter="\t"
        )

        for row in reader:
            hit = SequenceHit(
                query=row["query"],
                target=row["target"],
                identity=float(row["fident"]),
                query_coverage=float(row["qcov"]),
                target_coverage=float(row["tcov"]),
                alignment_length=int(row["alnlen"]),
                evalue=float(row["evalue"]),
                bit_score=float(row["bits"]),
            )

            values = (
                hit.identity,
                hit.query_coverage,
                hit.target_coverage,
            )
            if not all(math.isfinite(v) and 0 <= v <= 1 for v in values):
                raise ValueError("Invalid sequence identity or coverage.")

            hits.append(hit)

    return hits


def filter_alignments(
    hits: list[SequenceHit],
    min_identity: float = 0.50,
    min_query_coverage: float = 0.70,
) -> list[SequenceHit]:
    """Filter sequence alignments by identity and query coverage.

    Both thresholds are inclusive and expressed as fractions from
    0 to 1 rather than percentages. The original hit order is preserved.

    Parameters
    ----------
    hits:
        SequenceHit records to evaluate.
    min_identity:
        Minimum sequence identity (default 0.50).
    min_query_coverage:
        Minimum fraction of the query sequence aligned (default 0.70).

    Returns
    -------
    list[SequenceHit]
        Hits meeting both thresholds.

    Raises
    ------
    ValueError
        If either threshold is outside the interval [0, 1].
    """
    if not 0 <= min_identity <= 1:
        raise ValueError("min_identity must be between 0 and 1.")

    if not 0 <= min_query_coverage <= 1:
        raise ValueError("min_query_coverage must be between 0 and 1.")

    return [
        hit for hit in hits
        if hit.identity >= min_identity
        and hit.query_coverage >= min_query_coverage
    ]


def run_mmseqs(
    query_fasta: str | Path,
    database_fasta: str | Path,
    output_path: str | Path,
    tmp_dir: str | Path,
    threads: int = 2,
    sensitivity: float = 5.7,
) -> Path:
    """Run MMseqs2 against a protein sequence database.

    Parameters
    ----------
    query_fasta:
        FASTA containing the query protein.
    database_fasta:
        Target protein FASTA file or MMseqs2 sequence database.
    output_path:
        Destination for tab-separated alignment results.
    tmp_dir:
        Temporary working directory.
    threads:
        Number of CPU threads.
    sensitivity:
        MMseqs2 search sensitivity.
    """
    import shutil
    import subprocess

    executable = shutil.which("mmseqs")
    if executable is None:
        raise RuntimeError(
            "MMseqs2 executable not found. Install MMseqs2 "
            "or load the appropriate HPC module."
        )

    output_path = Path(output_path)
    tmp_dir = Path(tmp_dir)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_dir.mkdir(parents=True, exist_ok=True)

    command = [
        executable,
        "easy-search",
        str(query_fasta),
        str(database_fasta),
        str(output_path),
        str(tmp_dir),
        "--format-output",
        ",".join(FIELDS),
        "--alignment-mode",
        "3",
        "-s",
        str(sensitivity),
        "--threads",
        str(threads),
    ]

    subprocess.run(command, check=True)

    return output_path
