# Project Proposal

By Logan Garland

## Summary

This project will develop a reproducible software workflow for curating experimental protein–ligand interaction datasets using protein sequence similarity, experimental activity measurements, and ligand chemical similarity. The pipeline will integrate MMseqs2, UniProt, ChEMBL, and RDKit to identify proteins related to a user-supplied sequence, retrieve associated experimental measurements, and characterize ligands relative to a reference compound. The project is motivated by Organic Anion Transporting Polypeptides (OATPs), but the software will be designed for broader applications. Success will be evaluated through automated testing, dataset integrity, and reproducibility of the workflow using documented commands and example data.

## Overview

Experimental protein–ligand interaction data are essential for computational biology and drug discovery, but relevant measurements are often distributed across different proteins, assays, and chemical structures. Assembling datasets for a particular protein family can therefore require substantial manual searching, filtering, and organization.

This project is motivated by OATPs, a family of membrane transporters involved in the uptake of endogenous compounds and clinically relevant drugs. Their ability to recognize structurally diverse ligands makes them challenging systems for computational modeling. By combining sequence similarity with experimental activity measurements and chemical similarity, researchers may identify useful data from related proteins and ligands. The central goal of this project is to automate this process through a reproducible and generalizable software workflow.

## Software or Project Description

The primary software goal is to develop a Python pipeline that identifies and organizes experimental protein–ligand measurements relevant to a protein of interest. The workflow will use MMseqs2 to identify related proteins, map their UniProt accessions to ChEMBL targets, retrieve associated experimental activity records, and calculate ligand chemical similarity using RDKit molecular fingerprints.

The resulting datasets will preserve protein identifiers, experimental measurements, assay information, molecular structures, and similarity metrics. The software will include a command-line interface, configurable filtering thresholds, scientific visualizations, automated tests, and an example Jupyter notebook.

The intended users are researchers interested in assembling experimental interaction datasets for specific proteins or protein families. Although initially demonstrated with OATPs, the software will support broader protein–ligand research and downstream machine-learning applications.

## Project Goals and Timeline

The project will begin by establishing the software environment and implementing methods for protein sequence searching and experimental data retrieval. The next phase will integrate UniProt-to-ChEMBL target mapping, activity record acquisition, and molecular similarity calculations. During the final phase, these components will be combined into a complete pipeline, with automated testing, documentation, and a reproducible example workflow.

By the first milestone, the repository will contain the project structure, proposal, README, and initial software components. By the end of the semester, the goal is to provide a functioning Python package that can generate experimental protein–ligand datasets using configurable sequence and chemical similarity criteria, accompanied by documentation and example data for independent reproduction.

## Methods and Workflow

The workflow will begin with a reference protein sequence and a user-supplied FASTA database. MMseqs2 will identify related proteins, which will be filtered using configurable sequence identity and coverage thresholds. Qualifying UniProt accessions will then be mapped to individual ChEMBL protein targets, and available experimental activity records will be retrieved through the ChEMBL REST API.

RDKit will be used to calculate Morgan fingerprints and Tanimoto similarity scores relative to a user-selected reference ligand. Experimental measurements will be preserved as individual records rather than combining different assay endpoints or units. The pipeline will export structured CSV files, scientific figures, and metadata describing the computational workflow. Development will be managed through GitHub, with automated tests, documented dependencies, and a small example dataset to support reproducibility.

## Anticipated Challenges

A primary challenge will be accurately matching protein sequences to experimental targets, particularly when databases contain annotations for protein families, complexes, or related isoforms. Restricting target assignments to specific UniProt accessions and individual protein targets will help reduce ambiguity.

Another challenge will be the heterogeneity of ChEMBL measurements, which may include different experimental endpoints, units, and assay conditions. Preserving the original activity records and their metadata will allow researchers to apply application-specific filtering rather than making potentially inappropriate comparisons.

Finally, live database updates and differences in sequence database coverage may affect reproducibility. Recording software versions, input parameters, and file checksums, alongside providing a fixed demonstration dataset, will help address these limitations.

## Expected Outcomes
By the end of the semester, I expect to have a functional and documented Python package for curating experimental protein–ligand interaction datasets. The software will integrate protein sequence similarity, ChEMBL activity retrieval, and ligand chemical similarity into a single workflow capable of generating structured datasets and scientific visualizations.

Success will be evaluated through automated tests, validation of experimental record preservation, and successful reproduction of the included demonstration. The OATP example will illustrate how measurements from related transporters can be collected and characterized systematically.

The broader outcome will be a reusable research tool that reduces the manual effort required to assemble protein–ligand datasets and supports future computational modeling of diverse protein families.