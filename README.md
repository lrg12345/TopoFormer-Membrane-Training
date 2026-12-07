# Protein–Ligand Dataset Curator

A Python research software project for assembling experimental protein–ligand datasets using protein sequence similarity, ChEMBL activity measurements, and molecular fingerprints.

Developed as part of CMSE 802 at Michigan State University.

## Scientific Motivation

Experimental protein–ligand measurements are distributed across many proteins, assays, and chemical structures. Identifying measurements relevant to a protein of interest requires linking sequence similarity, experimental target annotations, and ligand chemical similarity.

This software constructs traceable experimental datasets for downstream computational modeling. The demonstration focuses on organic anion transporting polypeptides (OATPs), but the core workflow supports user-supplied protein sequences, sequence databases, and reference ligands.

**This repository does not train or evaluate TopoFormer.** Dataset curation is its primary purpose; predictive models are potential downstream applications.

## Scientific Workflow

The curator integrates three types of information:

1. **Protein sequence similarity:** Search a supplied protein FASTA database with MMseqs2 and filter alignments by sequence identity and query coverage.
2. **Experimental interaction data:** Map qualifying UniProt accessions to ChEMBL targets and retrieve experimental activity records.
3. **Ligand chemical similarity:** Calculate RDKit Morgan fingerprints and Tanimoto similarity relative to a reference ligand.

The pipeline exports activity-level CSV datasets, scientific figures, and provenance metadata. Only exact-accession ChEMBL `SINGLE PROTEIN` targets are included by default; protein-family targets are excluded. Each ChEMBL activity retains its activity identifier. Assays, endpoints, and units are preserved rather than automatically merged.

## Installation

### Requirements

- Python 3.11 or 3.12
- Conda or Miniforge (recommended)
- Git and Make for the documented development commands
- MMseqs2 for live sequence searches
- Internet access for live ChEMBL retrieval

Clone the repository:

```bash
git clone https://github.com/lrg12345/TopoFormer-Membrane-Training.git
cd TopoFormer-Membrane-Training
```

Create and activate the environment:

```bash
conda env create --prefix ./.envs -f environment.yml
conda activate ./.envs
python -m pip install -e . --no-deps
```

MMseqs2 must be available on `PATH` to run the live CLI. On MSU HPCC, use the tested module:

```bash
module load MMseqs2/18-8cc5c-gompi-2025b
command -v mmseqs
```

The offline reviewer demonstration does not require MMseqs2 or HPCC access.

Verify the installation:

```bash
make help
make check
```

The validated development environment passes 25 offline automated tests.

## Offline Reviewer Demonstration

The repository includes a small, frozen example for reviewers who do not have access to HPCC or the live ChEMBL API.

| File | Description |
| --- | --- |
| `examples/reviewer_alignments.tsv` | Alignments for three selected human OATP proteins |
| `examples/reviewer_activities.csv` | 80 sampled ChEMBL activity records |
| `notebooks/protein_ligand_curation.ipynb` | Guided scientific analysis notebook |

The activity fixture includes 40 OATP1B1 and 40 OATP1B3 measurements, spanning 77 distinct ChEMBL molecule identifiers; 79 records have calculable Tanimoto similarity scores. OATP2B1 is represented in the alignment fixture but fails the default identity threshold.

**The reviewer fixture is a demonstration sample, not a representative sample of ChEMBL.**

Open the notebook:

```bash
jupyter lab notebooks/protein_ligand_curation.ipynb
```

Alternatively, run `make notebook` to execute it. By default, the notebook uses bundled inputs. Set `USE_FULL_DATASET = True` in the notebook to analyze a previously generated local full dataset.

## Live End-to-End Workflow

The CLI searches a supplied FASTA database, maps UniProt accessions to ChEMBL targets, retrieves activities, computes ligand similarities, and creates figures.

```bash
python -m protein_ligand_curator.cli \
  --query-fasta examples/query.fasta \
  --database-fasta examples/real_oatp_proteins.fasta \
  --output-dir outputs/cli_demo
```

Default protein filtering uses **50% minimum sequence identity** and **70% minimum query coverage**. The demonstrated three-protein search yielded:

| Protein | UniProt accession | Sequence identity | Selected |
| --- | --- | ---: | --- |
| OATP1B1 | Q9Y6L6 | 100.0% | Yes |
| OATP1B3 | Q9NPD5 | 79.8% | Yes |
| OATP2B1 | O94956 | 32.2% | No |

This is a demonstration against a supplied three-protein FASTA file, **not an exhaustive UniProtKB search**. Input FASTA identifiers must be suitable for mapping UniProt accessions to ChEMBL.

Customize the protein thresholds and reference ligand:

```bash
python -m protein_ligand_curator.cli \
  --query-fasta examples/query.fasta \
  --database-fasta examples/real_oatp_proteins.fasta \
  --min-identity 0.40 \
  --min-coverage 0.80 \
  --threads 4 \
  --reference-smiles CCO \
  --reference-label ethanol \
  --output-dir outputs/ethanol_demo
```

The default reference ligand is neutral atorvastatin (`CHEMBL1487`). `--reference-label` controls figure labeling, not the fingerprint calculation.

## Output Files

A successful live run writes the following to the chosen output directory:

| File | Description |
| --- | --- |
| `alignments.tsv` | MMseqs2 protein alignment results |
| `activities.csv` | Curated ChEMBL activity records with protein-alignment metadata |
| `activities_with_similarity.csv` | Activity records enriched with Tanimoto similarity |
| `protein_identity.png` | Protein sequence identity comparison |
| `ligand_similarity.png` | Similarity distribution for unique ChEMBL molecule identifiers |
| `run_metadata.json` | Input checksums, settings, software versions, and metadata timestamp |

The enriched dataset preserves the original activity records and adds `tanimoto_similarity`. Generated files under `outputs/` are excluded from Git.

### Validated OATP demonstration

| Metric | Result |
| --- | ---: |
| Experimental activity records | 5,268 |
| OATP1B1 records | 2,717 |
| OATP1B3 records | 2,551 |
| Distinct ChEMBL molecule identifiers | 2,277 |
| Activity records with valid similarity scores | 5,232 |
| Distinct molecules included in the similarity histogram | 2,259 |

All 5,268 activity IDs were unique; similarity enrichment preserved the original activity count. Live ChEMBL results may change over time.

## Chemical Similarity

RDKit computes Morgan bit-vector fingerprints with **radius 2** and **2,048 bits** by default. Tanimoto similarity ranges from 0 to 1; a value of 1 means identical generated fingerprints, which does not necessarily imply identical chemical representations in every respect.

The current implementation does not automatically remove salts or standardize supplied SMILES. Fingerprint chirality is not encoded by default. Missing or invalid ligand SMILES yield missing similarity scores rather than deleted activity records. Repeated structures are cached, and the histogram counts each distinct ChEMBL molecule identifier once.

## Data Provenance

The live CLI writes `run_metadata.json`, including the metadata creation timestamp (UTC), query and database FASTA paths and SHA-256 checksums, reference SMILES, identity and coverage thresholds, thread count, activity count, and relevant software versions.

ChEMBL is accessed through the live REST API rather than a pinned release. This metadata improves traceability but **does not guarantee that a subsequent API run will retrieve identical records**. A versioned ChEMBL snapshot is a future improvement.

## Testing and Development

Run the offline checks:

```bash
make check
```

The current suite contains 25 tests across the following modules:

| Module | Scope |
| --- | --- |
| `test_sequence_search.py` | Alignment parsing and sequence filtering |
| `test_chembl.py` | API pagination, target mapping, and retrieval limits |
| `test_chemistry.py` | SMILES parsing and molecular similarity |
| `test_dataset.py` | Dataset construction and record preservation |

ChEMBL API tests use simulated HTTP responses and do not require an internet connection.

Other commands:

```bash
make help       # Show available commands
make lint       # Run Ruff checks
make format     # Format package and tests
make test       # Run pytest
make notebook   # Execute offline reviewer notebook
make demo       # Run live OATP demonstration
make docs       # Generate pdoc API documentation
```

The live demo requires MMseqs2 and network access. GitHub Actions workflows are configured for CI and documentation publication; hosted workflow success should be verified after pushing the branch.

## Scientific Assumptions and Limitations

- **Sequence search:** The example FASTA contains only three selected proteins. A comprehensive UniProtKB download/indexing workflow has not been implemented. MMseqs2 search settings may limit reported candidates.
- **ChEMBL measurements:** Only exact-accession `SINGLE PROTEIN` targets are selected. Assays, endpoints, units, and experimental conditions may differ; no automatic binary inhibition or interaction labels are assigned.
- **Chemical similarity:** Results depend on fingerprint choices and chemical representations. Structural similarity does not establish equivalent biological activity.
- **Reproducibility:** The reviewer analysis is bundled and offline, but live retrieval depends on a changing ChEMBL API and user-supplied sequence data.

**The resulting dataset is a curation resource, not an automatically validated machine-learning training set.**

## Repository Structure

```text
protein_ligand_curator/  # Python package and CLI
  uniprot.py
  sequence_search.py
  chembl.py
  chemistry.py
  dataset.py
  plots.py
  provenance.py
  cli.py
tests/                  # Offline automated tests
notebooks/              # Reviewer analysis notebook
examples/               # FASTA files and reviewer fixtures
paper/                  # Course/project materials
environment.yml         # Conda dependencies
pyproject.toml          # Python package configuration
makefile                # Development commands
README.md               # This guide
```

## Project Status and Future Development

The repository provides a working installable Python package, configurable end-to-end CLI, automated target mapping and activity retrieval, molecular similarity calculations, dataset exports, figures, provenance metadata, and offline reviewer notebook.

Future priorities include comprehensive UniProtKB searching, versioned ChEMBL snapshots, resumable API retrieval, expanded provenance, and configurable chemical standardization.
