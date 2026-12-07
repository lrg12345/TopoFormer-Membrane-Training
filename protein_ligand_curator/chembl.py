"""Retrieve experimental activity records from ChEMBL."""

import time

import requests

CHEMBL_API = "https://www.ebi.ac.uk/chembl/api/data"


def fetch_activities(
    target_id: str,
    max_records: int | None = None,
    page_size: int = 200,
) -> list[dict]:
    """Fetch ChEMBL activity records for a specified target.

    Each activity remains a separate dictionary. Missing experimental
    values are preserved rather than silently removed.

    Parameters
    ----------
    target_id:
        ChEMBL target identifier.
    max_records:
        Maximum number of records to retrieve. None retrieves all
        available pages.
    page_size:
        Number of records requested per API page (1–1000).
    """
    if not 1 <= page_size <= 1000:
        raise ValueError("page_size must be between 1 and 1000.")

    if max_records is not None and max_records < 1:
        raise ValueError("max_records must be positive.")

    records = []
    offset = 0

    with requests.Session() as session:
        while True:
            limit = page_size
            if max_records is not None:
                limit = min(limit, max_records - len(records))

            for attempt in range(4):
                response = session.get(
                    f"{CHEMBL_API}/activity.json",
                    params={
                        "target_chembl_id": target_id,
                        "limit": limit,
                        "offset": offset,
                    },
                    timeout=60,
                )

                if response.status_code not in (429, 500, 502, 503, 504):
                    response.raise_for_status()
                    break

                if attempt == 3:
                    response.raise_for_status()

                delay = 2 ** attempt
                print(
                    f"ChEMBL HTTP {response.status_code}; "
                    f"retrying offset {offset} in {delay}s",
                    flush=True,
                )
                time.sleep(delay)

            data = response.json()
            page = data["activities"]
            records.extend(page)

            if not page or not data["page_meta"].get("next"):
                break

            if max_records is not None and len(records) >= max_records:
                break

            offset += len(page)

    return records


def find_single_protein_targets(accession: str) -> list[str]:
    """Find ChEMBL SINGLE PROTEIN targets for a UniProt accession.

    Queries the live ChEMBL REST API, follows paginated results, and
    requires an exact accession match in the target components.
    Duplicate target identifiers are removed.

    Parameters
    ----------
    accession:
        UniProt accession to search. Leading and trailing whitespace
        is removed, and the identifier is converted to uppercase.

    Returns
    -------
    list[str]
        Sorted unique ChEMBL target identifiers. Returns an empty
        list when no matching SINGLE PROTEIN targets are found.

    Raises
    ------
    ValueError
        If the supplied accession is empty.
    requests.RequestException
        If a network request or HTTP response fails.

    Notes
    -----
    Requires internet access. Results reflect the current ChEMBL
    database and are not tied to a pinned release.
    """
    accession = accession.strip().upper()
    if not accession:
        raise ValueError("UniProt accession cannot be empty.")

    matches = []
    offset = 0

    with requests.Session() as session:
        while True:
            response = session.get(
                f"{CHEMBL_API}/target.json",
                params={
                    "target_components__accession": accession,
                    "limit": 100,
                    "offset": offset,
                },
                timeout=60,
            )
            response.raise_for_status()
            data = response.json()

            for target in data["targets"]:
                components = target.get("target_components") or []
                component_accessions = [
                    component.get("accession")
                    for component in components
                ]

                if (
                    target.get("target_type") == "SINGLE PROTEIN"
                    and component_accessions == [accession]
                ):
                    matches.append(target["target_chembl_id"])

            if not data["page_meta"].get("next"):
                break

            offset += len(data["targets"])

    return sorted(set(matches))
