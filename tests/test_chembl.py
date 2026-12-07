"""Offline tests for ChEMBL retrieval and target mapping."""

import pytest

from protein_ligand_curator import chembl


class FakeResponse:
    def __init__(self, payload):
        self.payload = payload
        self.status_code = 200

    def raise_for_status(self):
        pass

    def json(self):
        return self.payload


class FakeSession:
    def __init__(self, pages):
        self.pages = pages
        self.calls = []

    def __enter__(self):
        return self

    def __exit__(self, *args):
        pass

    def get(self, url, params, timeout):
        self.calls.append((url, params))
        return FakeResponse(self.pages[params["offset"]])


def test_activity_pagination(monkeypatch):
    pages = {
        0: {
            "activities": [{"activity_id": 1}, {"activity_id": 2}],
            "page_meta": {"next": "next-page"},
        },
        2: {
            "activities": [{"activity_id": 3}],
            "page_meta": {"next": None},
        },
    }
    session = FakeSession(pages)
    monkeypatch.setattr(chembl.requests, "Session", lambda: session)

    records = chembl.fetch_activities("CHEMBL123", page_size=2)

    assert [r["activity_id"] for r in records] == [1, 2, 3]
    assert [call[1]["offset"] for call in session.calls] == [0, 2]


def test_activity_record_limit(monkeypatch):
    pages = {
        0: {
            "activities": [{"activity_id": 1}, {"activity_id": 2}],
            "page_meta": {"next": "next-page"},
        },
    }
    session = FakeSession(pages)
    monkeypatch.setattr(chembl.requests, "Session", lambda: session)

    records = chembl.fetch_activities(
        "CHEMBL123", max_records=2, page_size=2
    )
    assert len(records) == 2
    assert len(session.calls) == 1


@pytest.mark.parametrize(
    "kwargs",
    [{"page_size": 0}, {"page_size": 1001}, {"max_records": 0}],
)
def test_invalid_activity_parameters(kwargs):
    with pytest.raises(ValueError):
        chembl.fetch_activities("CHEMBL123", **kwargs)


def test_exact_single_protein_mapping(monkeypatch):
    pages = {
        0: {
            "targets": [
                {
                    "target_chembl_id": "CHEMBL111",
                    "target_type": "SINGLE PROTEIN",
                    "target_components": [{"accession": "Q9Y6L6"}],
                },
                {
                    "target_chembl_id": "CHEMBL222",
                    "target_type": "PROTEIN FAMILY",
                    "target_components": [
                        {"accession": "Q9Y6L6"},
                        {"accession": "OTHER"},
                    ],
                },
                {
                    "target_chembl_id": "CHEMBL333",
                    "target_type": "SINGLE PROTEIN",
                    "target_components": [{"accession": "OTHER"}],
                },
            ],
            "page_meta": {"next": None},
        }
    }
    session = FakeSession(pages)
    monkeypatch.setattr(chembl.requests, "Session", lambda: session)

    targets = chembl.find_single_protein_targets("q9y6l6")

    assert targets == ["CHEMBL111"]
    assert session.calls[0][1]["target_components__accession"] == "Q9Y6L6"


def test_empty_accession():
    with pytest.raises(ValueError):
        chembl.find_single_protein_targets("  ")
