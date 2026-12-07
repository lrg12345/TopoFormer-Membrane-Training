# API Documentation

The Protein–Ligand Dataset Curator generates API documentation
using pdoc.

## Generate Documentation Locally

Activate the project environment, then run:

    make docs

This creates HTML documentation in the `docs/` directory.

The `docs/` directory is generated automatically and is not
tracked by Git.

## GitHub Pages

Documentation is published using the GitHub Actions workflow:

    .github/workflows/pages.yml

To enable publication:

1. Open the repository on GitHub.
2. Navigate to Settings > Pages.
3. Set the deployment source to GitHub Actions.
4. Save the configuration.

Documentation builds automatically when changes are pushed
to `master`.

The workflow can also be started manually from the Actions
tab using the "Publish Docs" workflow.

The generated documentation describes the
`protein_ligand_curator` Python package.
