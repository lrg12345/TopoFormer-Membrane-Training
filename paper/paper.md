---
title: 'TopoFormer Membrane Training: Reproducible Analysis of Membrane Transporter-Ligand Affinity Predictions'
authors:
  - name: Logan Garland
    affiliation: '1'
affiliations:
  - name: Michigan State University
    index: 1
---

# Summary

Protein–Ligand Dataset Curator is a Python software package for assembling experimental protein–ligand datasets using protein sequence similarity, biological target annotations, and molecular chemical similarity. The pipeline uses MMseqs2 to identify related proteins, maps UniProt accessions to ChEMBL targets, retrieves experimental activity records, and calculates RDKit Morgan fingerprint similarities relative to a reference ligand. The software provides configurable command-line execution, structured datasets, scientific visualizations, provenance metadata, and automated tests. An example workflow using Organic Anion Transporting Polypeptides (OATPs) demonstrates its application to membrane-transporter research, while a self-contained Jupyter notebook supports independent review and reproduction.

# Statement of need

Experimental protein–ligand measurements are essential for understanding molecular recognition and developing computational prediction models. However, these measurements are often distributed across different proteins, assays, and chemical structures, making it difficult to identify relevant experimental data for a particular protein family. This challenge is particularly important for proteins with limited experimental characterization, where information from related proteins and structurally similar ligands may be useful.

The Protein–Ligand Dataset Curator addresses this problem by integrating protein sequence searching, experimental activity retrieval, and molecular similarity calculations into a single workflow. The software is intended for computational biologists, cheminformaticians, and researchers developing protein–ligand prediction models. Although initially demonstrated using OATPs, the workflow accepts user-supplied protein sequences and reference ligands, allowing it to support other protein systems.

# State of the field

Several established resources support different components of protein–ligand dataset development. UniProt provides protein sequences and annotations, MMseqs2 enables efficient sequence similarity searching, ChEMBL provides curated experimental bioactivity measurements, and RDKit supports molecular representation and chemical similarity calculations.

Existing software such as chembl-downloader also addresses reproducible acquisition of ChEMBL data, particularly through access to versioned database releases. However, these resources do not independently provide the specific sequence-to-experimental-activity-to-chemical-similarity workflow implemented here.

The Protein–Ligand Dataset Curator builds on these existing tools rather than replacing them. Its contribution is the integration of protein similarity filtering, exact-accession ChEMBL target mapping, activity retrieval, and ligand similarity calculations into a reusable research workflow. Unlike tools focused on affinity prediction, the software produces experimental datasets that can support subsequent modeling and analysis.

# Software design

The software is organized as a modular Python package, with separate components for sequence searching, UniProt access, ChEMBL retrieval, molecular similarity, dataset construction, visualization, and provenance tracking. A command-line interface connects these components while allowing researchers to specify input sequences, filtering thresholds, and reference ligands.

An important design decision was to preserve individual ChEMBL activity records rather than combining measurements across different assays or endpoints. This retains experimental context and allows downstream users to determine which measurements are appropriate for their research questions. Target mapping is similarly restricted to exact UniProt accession matches associated with individual proteins to reduce ambiguity.

The workflow exports CSV files and scientific figures, while a small bundled dataset and Jupyter notebook allow reviewers to examine the analysis without performing live database queries. Automated tests verify core functions, and metadata records input checksums, software versions, and execution parameters. These choices prioritize transparency, modularity, and reproducibility over fully automated interpretation of heterogeneous experimental data.

# Research impact

The software has been demonstrated using OATP1B1 and OATP1B3, two related hepatic drug transporters. The validated workflow retrieved 5,268 experimental activity records representing 2,277 distinct ChEMBL molecule identifiers. Chemical similarity scores were successfully calculated for 5,232 activity records, while individual experimental measurements and their identifiers were preserved.

The project also includes 25 automated tests, documented command-line workflows, and a self-contained example notebook. Together, these components provide a foundation for reproducible protein–ligand dataset development without requiring specialized computational resources for reviewing the included demonstration.

The immediate impact is a reusable tool for organizing experimental measurements relevant to selected protein families. Future improvements will focus on comprehensive sequence database searching, versioned ChEMBL acquisition, and expanded data provenance. The resulting datasets may support downstream computational modeling, but the software does not itself establish the biological accuracy or predictive utility of those models.

# Project evolution and lessons learned

Use this section to draft short reflections from each in-class activity. These notes can later be refined into the final report and should connect the course activities to your project.

## Reproducibility and Repository Review

During Milestone 4, I tested the original project in an isolated repository copy with a separately created Conda environment on the MSU HPCC. The workflow successfully generated API documentation, passed all 10 original tests, and reproduced a reference OATP1B3 analysis aggregating 28 structure-level predictions into three ligand-level summaries.

The review also exposed a problem with Ruff scanning dependencies inside the project-local Conda environment. Excluding .envs/ resolved the issue. This experience reinforced the importance of testing installation instructions independently, distributing small example datasets, and providing explicit validation commands.

These lessons informed the later project redesign, which now includes a standalone reviewer notebook, documented installation procedures, and 25 automated tests.

## Modeling Intro

This activity helped me understand how a working script can be developed into reusable research software. I practiced separating functions into Python modules, importing them into notebooks, examining documentation with dir() and help(), and supporting command-line execution through if __name__ == "__main__":.

The most useful techniques were modularizing code, using %autoreload 2 during development, and applying Ruff and Git to manage changes. These practices directly influenced the structure of the Protein–Ligand Dataset Curator, which separates sequence searching, experimental data retrieval, chemical similarity, and visualization into reusable modules.

## Analytical Modeling

The analytical modeling activities demonstrated how symbolic and statistical tools can support the development and evaluation of mathematical models. I explored SymPy for symbolic manipulation and tools such as NumPy, pandas, and statsmodels for parameter estimation, residual analysis, and model comparison.

An important lesson was that a single performance metric does not fully characterize model quality. Examining residuals, parameter recovery, and alternative explanations can reveal problems that summary statistics overlook. This connects to my protein–ligand research, where distinguishing meaningful molecular relationships from noise is essential. I plan to incorporate these diagnostic approaches more deliberately into future computational analyses.

## Physical Modeling

The physical modeling activities introduced numerical methods for solving physical systems, particularly finite-element modeling with MFEM. I worked with the MFEM examples on the MSU HPCC, successfully executing a serial finite-element problem and examining its solver output and generated solution files.

I also explored the additional dependencies and configuration required for parallel execution, including MPI, Hypre, and system-specific library paths. Although the parallel build was not completed, troubleshooting these dependencies demonstrated how strongly scientific software reproducibility depends on the computational environment.

This experience connects to my project through the importance of documenting software dependencies and distinguishing numerical or computational failures from environment-configuration problems. It reinforced my preference for modular workflows that can be tested independently before being deployed at larger scales.

## Data-Driven Modeling

The data-driven modeling activities introduced automated machine-learning pipeline selection using TPOT. I worked with a classification dataset and configured multiple bounded searches using a fixed train/test split, training-only cross-validation, and several random seeds. The searches were executed through HPCC jobs, with results saved for subsequent comparison.

A particularly useful lesson was the importance of separating model selection from final evaluation. Comparing cross-validation performance across random seeds helps reveal sensitivity to stochastic search behavior, while preserving a held-out test set reduces the risk of overly optimistic performance estimates.

These ideas connect directly to protein–ligand modeling, where careful dataset splitting and consistent evaluation criteria are essential. Although my current software focuses on dataset curation rather than model training, these lessons will inform how its outputs are used in subsequent predictive modeling.

# AI usage disclosure

Generative AI tools, primarily ChatGPT, were used to assist with software development, debugging, documentation, and manuscript drafting. Assistance included suggesting Python implementations, identifying potential errors, developing testing procedures, refining command-line workflows, and improving the organization and clarity of written materials.

Generated code and recommendations were reviewed and tested during development. Software behavior was evaluated through automated tests, command-line execution, and inspection of generated datasets and figures. AI-generated suggestions were not treated as independent evidence of software correctness or scientific validity.

# Acknowledgements

The project builds on publicly available scientific software and resources, including UniProt, ChEMBL, MMseqs2, and RDKit.

# References

Steinegger, M., and Söding, J. (2017). MMseqs2 enables sensitive protein sequence searching for the analysis of massive data sets. Nature Biotechnology, 35, 1026–1028. https://doi.org/10.1038/nbt.3988

The UniProt Consortium. (2025). UniProt: the Universal Protein Knowledgebase in 2025. Nucleic Acids Research, 53, D609–D617. https://doi.org/10.1093/nar/gkae1010

Zdrazil, B., et al. (2024). The ChEMBL Database in 2023: a drug discovery platform spanning multiple bioactivity data types and time periods. Nucleic Acids Research, 52, D1180–D1192. https://doi.org/10.1093/nar/gkad1004

RDKit: Open-source cheminformatics. https://www.rdkit.org/

Hoyt, C. T. (2025). Improving reproducibility of cheminformatics workflows with chembl-downloader. Journal of Open Source Software, 10(113), 8844. https://doi.org/10.21105/joss.08844

Olson, R. S., et al. (2016). Automating biomedical data science through tree-based pipeline optimization. In Applications of Evolutionary Computation. https://doi.org/10.1007/978-3-319-31204-0_9

Anderson, R., et al. (2021). MFEM: A modular finite element methods library. Computers & Mathematics with Applications, 81, 42–74. https://doi.org/10.1016/j.camwa.2020.06.009