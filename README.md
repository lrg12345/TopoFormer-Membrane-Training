# Protein–Ligand Dataset Curator

A Python tool for finding experimental protein–ligand measurements using **protein sequence similarity**, **ChEMBL bioactivity data**, and **ligand chemical similarity**.

Developed for CMSE 802 at Michigan State University. The example focuses on organic anion transporting polypeptides (OATPs), but the workflow accepts other protein sequences and reference ligands.

## How it works

1. **Find related proteins:** Using an input protein sequence, search a supplied protein database and filter by sequence identity and query coverage.
2. **Retrieve measurements:** Map qualifying UniProt accessions to exact ChEMBL `SINGLE PROTEIN` targets and retrieve experimental activity records.
3. **Compare ligands:** Using an input ligand SMILES, calculate RDKit Morgan fingerprints and Tanimoto similarity to ligands in the experimental affinity records.
4. **Export results:** Save activity-level CSV files and metadata.

Measurements from different assays and endpoints remain separate rather than being combined into a single affinity value.


## Quick Start

Get started with the Protein–Ligand Dataset Curator in four steps. The included demonstration works on a standard computer without HPC access, a GPU, MMseqs2, or live ChEMBL queries.

### 1. Install prerequisites

Install the following tools if you do not already have them:

- [Git](https://git-scm.com/downloads)
- [Miniforge](https://github.com/conda-forge/miniforge) (Conda environment manager)

Python and the required scientific packages will be installed automatically through Conda.

**Platform compatibility:** The instructions below have been validated on Linux. macOS users can follow the same general procedure, although macOS has not yet been independently tested. Windows users are encouraged to use WSL2.

### 2. Clone and install

Open a terminal (or a WSL2 terminal on Windows) and run:

```bash
git clone https://github.com/lrg12345/TopoFormer-Membrane-Training.git
cd TopoFormer-Membrane-Training

conda env create -f environment.yml
conda activate protein-ligand-curator
python -m pip install -e . --no-deps
```

This creates an isolated Python environment and installs the curator package with its dependencies.

### 3. Verify the installation

Run the automated tests:

```bash
python -m pytest -q
```

Expected result:

```text
25 passed
```

### 4. Run the demonstration notebook

Launch JupyterLab:

```bash
jupyter lab notebooks/protein_ligand_curation.ipynb
```

In JupyterLab, select **Run → Run All Cells**.

The notebook demonstrates:

- Identifying related proteins using sequence similarity.
- Filtering proteins by sequence identity and coverage.
- Summarizing experimental ChEMBL activity measurements.
- Visualizing ligand chemical similarity using RDKit.
- Interpreting the resulting dataset and its limitations.

The example uses included OATP data and does **not** require internet access during notebook execution.

### Next steps

Once the demonstration works, you can generate your own datasets using the command-line interface.

The full workflow requires [MMseqs2](https://github.com/soedinglab/MMseqs2), internet access to ChEMBL, and a protein FASTA database to search.

See the **Live Workflow** section below for instructions on running the curator with your own protein sequences and reference ligands.

## Live data-curation workflow

The complete CLI also requires **MMseqs2** on your `PATH` and an internet connection to ChEMBL. On MSU HPCC, load the tested module with:

```bash
module load MMseqs2/18-8cc5c-gompi-2025b
```

Run the OATP demonstration:

```bash
python -m protein_ligand_curator.cli \
  --query-fasta examples/query.fasta \
  --database-fasta examples/real_oatp_proteins.fasta \
  --output-dir outputs/cli_demo
```

The defaults require **at least 50% sequence identity** and **70% query coverage**, with atorvastatin as the reference ligand. The supplied database contains just three selected OATPs, **not all of UniProtKB**.

To choose another ligand or search threshold, use options such as:

```bash
python -m protein_ligand_curator.cli \
  --query-fasta examples/query.fasta \
  --database-fasta examples/real_oatp_proteins.fasta \
  --min-identity 0.4 \
  --reference-smiles CCO \
  --reference-label ethanol \
  --output-dir outputs/ethanol_demo
```

See `python -m protein_ligand_curator.cli --help` for all options.

## Outputs

| File | Contents |
| --- | --- |
| `alignments.tsv` | MMseqs2 sequence alignments |
| `activities.csv` | ChEMBL activity records with protein metadata |
| `activities_with_similarity.csv` | Activity records with Tanimoto similarity |
| `protein_identity.png` | Protein identity comparison |
| `ligand_similarity.png` | Similarity histogram of distinct ChEMBL molecule IDs |
| `run_metadata.json` | Input checksums, parameters, and software versions |

In the validated OATP live demonstration, the workflow collected **5,268 activity records** covering **2,277 distinct ChEMBL molecule identifiers**; **5,232 records** had calculable Tanimoto similarities. These counts may change when ChEMBL updates its data.

Generated outputs are kept under `outputs/` and are excluded from Git. The notebook defaults to bundled examples; its `USE_FULL_DATASET` option reads previously generated local files from `outputs/cli_demo/`.

## Testing and documentation

From the activated environment:

```bash
make check     # Ruff and offline automated tests
make notebook  # Execute the bundled notebook
make docs      # Generate local pdoc API documentation
```

The current suite has **25 offline tests**. GitHub Actions is configured to test the package and publish API documentation. See [`guides/github-pages.md`](guides/github-pages.md) for documentation setup and [`paper/paper.md`](paper/paper.md) for the scientific rationale and project reflections.

## Notes and Limitations

- Protein search covers only the **FASTA database supplied by the user**; a complete UniProtKB search workflow is not yet included.
- ChEMBL records can have different assay conditions, endpoints, and units. Activity counts are **not** counts of confirmed inhibitors or unique compounds.
- The default molecular similarity measure uses radius-2, 2,048-bit Morgan fingerprints.
- Live ChEMBL queries are **not pinned to a database release**. Input checksums and run metadata improve traceability, but exact reconstruction requires frozen source data.
