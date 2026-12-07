"""Tests for molecular similarity calculations."""

import pytest

from protein_ligand_curator.chemistry import (
    DEFAULT_LIGAND_SMILES,
    parse_smiles,
    tanimoto_similarity,
)


def test_reference_self_similarity():
    score = tanimoto_similarity(
        DEFAULT_LIGAND_SMILES,
        DEFAULT_LIGAND_SMILES,
    )
    assert score == pytest.approx(1.0)


@pytest.mark.parametrize(
    "smiles, expected",
    [
        ("CCO", 0.0678),
        ("c1ccccc1", 0.0526),
    ],
)
def test_known_similarity_values(smiles, expected):
    score = tanimoto_similarity(DEFAULT_LIGAND_SMILES, smiles)
    assert score == pytest.approx(expected, abs=0.0001)


@pytest.mark.parametrize(
    "smiles",
    [None, "", "not_a_valid_smiles"],
)
def test_invalid_ligand_returns_none(smiles):
    assert tanimoto_similarity(DEFAULT_LIGAND_SMILES, smiles) is None


def test_invalid_reference_raises():
    with pytest.raises(ValueError, match="Invalid reference"):
        tanimoto_similarity("not_a_valid_smiles", "CCO")


@pytest.mark.parametrize(
    "kwargs",
    [{"radius": -1}, {"fp_size": 0}],
)
def test_invalid_fingerprint_parameters(kwargs):
    with pytest.raises(ValueError):
        tanimoto_similarity(
            DEFAULT_LIGAND_SMILES,
            "CCO",
            **kwargs,
        )


def test_valid_smiles_parsing():
    assert parse_smiles("CCO") is not None
    assert parse_smiles(None) is None
