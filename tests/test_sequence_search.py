"""Tests for protein sequence alignment parsing and filtering."""

from pathlib import Path

import pytest

from protein_ligand_curator.sequence_search import (
    filter_alignments,
    load_alignments,
)

EXAMPLE = Path("examples/test_alignments.tsv")


def test_load_alignments():
    """MMseqs2 output should be parsed correctly."""
    hits = load_alignments(EXAMPLE)

    assert len(hits) == 3
    assert hits[0].target == "Q9Y6L6"
    assert hits[0].identity == 1.0
    assert hits[0].query_coverage == 1.0


def test_default_threshold():
    """All three example proteins meet the default thresholds."""
    hits = load_alignments(EXAMPLE)
    selected = filter_alignments(hits)

    assert len(selected) == 3


def test_stricter_identity_threshold():
    """Increasing the identity threshold excludes divergent sequences."""
    hits = load_alignments(EXAMPLE)

    assert len(filter_alignments(hits, min_identity=0.70)) == 2
    assert len(filter_alignments(hits, min_identity=0.90)) == 1


def test_coverage_threshold():
    """Coverage filtering should exclude short alignments."""
    hits = load_alignments(EXAMPLE)
    selected = filter_alignments(
        hits,
        min_query_coverage=1.0,
    )

    assert len(selected) == 1


@pytest.mark.parametrize("threshold", [-0.1, 1.1])
def test_invalid_identity_threshold(threshold):
    """Invalid thresholds should raise meaningful errors."""
    hits = load_alignments(EXAMPLE)

    with pytest.raises(ValueError):
        filter_alignments(hits, min_identity=threshold)
