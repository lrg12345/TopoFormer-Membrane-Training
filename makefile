# Protein-Ligand Dataset Curator
# Run commands from the repository root.

PACKAGE = protein_ligand_curator

.PHONY: help install lint format test check notebook demo docs clean

help:
	@echo "Protein-Ligand Dataset Curator"
	@echo "  make install   Install package in editable mode"
	@echo "  make lint      Run Ruff checks"
	@echo "  make format    Format package and tests"
	@echo "  make test      Run offline tests"
	@echo "  make check     Run lint and tests"
	@echo "  make notebook  Execute the reviewer notebook"
	@echo "  make demo      Run live OATP demonstration (requires MMseqs2)"
	@echo "  make docs      Generate API documentation"
	@echo "  make clean     Remove temporary Python caches"

install:
	python -m pip install -e .

lint:
	ruff check $(PACKAGE)/ tests/

format:
	ruff format $(PACKAGE)/ tests/

test:
	python -m pytest -q

check: lint test

notebook:
	python -m jupyter nbconvert --to notebook --execute notebooks/protein_ligand_curation.ipynb --output /tmp/protein_ligand_curation_executed.ipynb --ExecutePreprocessor.timeout=120

demo:
	python -m $(PACKAGE).cli --query-fasta examples/query.fasta --database-fasta examples/real_oatp_proteins.fasta --output-dir outputs/cli_demo

docs:
	pdoc -o docs $(PACKAGE)

clean:
	rm -rf .pytest_cache .mypy_cache .ruff_cache
