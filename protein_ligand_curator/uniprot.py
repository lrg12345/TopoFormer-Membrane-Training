"""Retrieve protein sequences and metadata from UniProtKB."""

from dataclasses import dataclass

import requests

UNIPROT_API = "https://rest.uniprot.org/uniprotkb"
DEFAULT_PROTEIN = "Q9Y6L6"


@dataclass(frozen=True)
class Protein:
    """A UniProt protein record."""

    accession: str
    name: str
    organism: str
    sequence: str
    length: int


def fetch_protein(
    accession: str = DEFAULT_PROTEIN,
    timeout: int = 30,
) -> Protein:
    """Retrieve a protein sequence and metadata from UniProtKB.

    Parameters
    ----------
    accession:
        UniProt accession, defaulting to human OATP1B1.
    timeout:
        Maximum duration in seconds for the HTTP request.

    Returns
    -------
    Protein
        Protein accession, name, organism, sequence, and length.

    Raises
    ------
    ValueError
        If the accession is empty or UniProt cannot find the record.
    requests.RequestException
        If a network or server error occurs.
    """
    accession = accession.strip().upper()

    if not accession:
        raise ValueError("UniProt accession cannot be empty.")

    response = requests.get(
        f"{UNIPROT_API}/{accession}.json",
        timeout=timeout,
    )

    if response.status_code == 404:
        raise ValueError(f"UniProt accession not found: {accession}")

    response.raise_for_status()
    record = response.json()

    description = record.get("proteinDescription", {})
    recommended = description.get("recommendedName", {})
    name = (
        recommended.get("fullName", {}).get("value")
        or record.get("uniProtkbId", accession)
    )

    organism = record.get("organism", {}).get(
        "scientificName", "Unknown organism"
    )
    sequence = record["sequence"]["value"]

    return Protein(
        accession=record["primaryAccession"],
        name=name,
        organism=organism,
        sequence=sequence,
        length=len(sequence),
    )
