# Mutation Analysis Experiments

This directory contains tools and experiments for performing mutation testing analysis on various target programs using both **differential** and **metamorphic** testing approaches. The framework evaluates how well different testing strategies can detect artificially introduced bugs (mutations) in software.

## Overview

Mutation testing is a fault-based testing technique that evaluates the quality of test suites by introducing small syntactic changes (mutations) to the source code and checking if the tests can detect these changes. This project implements two specialized approaches:

- **Differential Testing**: Compares outputs of original vs. mutated programs on the same inputs
- **Metamorphic Testing**: Evaluates metamorphic relations between output pairs

## Project Structure

```
evaluation/mutation_testing/
├── base_mutation_analyzer.py      # Abstract base class for mutation analysis
├── differential_testing.py        # Differential mutation testing implementation
├── metamorphic_testing.py         # Metamorphic mutation testing implementation
├── extract_mutants.py             # Tool to extract mutants from MutPy HTML reports
├── helpers.py                      # Statistics aggregation and reporting utilities
├── targets/                        # Target programs and their configurations
│   ├── <target_name>/
│   │   ├── <target_name>.py           # Original program
│   │   ├── <target_name>_grammars.py  # Input/output grammars and semantics
│   │   ├── <target_name>_runner.py    # Runner configuration
│   │   ├── metamorphic_relations/     # Metamorphic relations (if applicable)
│   │   └── mutants/                   # Generated mutants
│   │       ├── first-order/
│   │       ├── second-order/
│   │       └── third-order/
└── reports_*/                      # Generated analysis reports
```

## Prerequisites

### Software Requirements

- Python 3.12+
- MutPy (for mutant generation)
- BeautifulSoup4 (for mutant extraction)
- The Amadeus Framework

### Installation

```bash
# Install MutPy for mutant generation
pip install mutpy

# Install BeautifulSoup4 for HTML parsing
pip install beautifulsoup4

# Install the Amadeus framework
pip install -e .
```

## Mutant Generation Process

**Note**: All mutants for existing targets are already generated and included in the repository. This section describes the process for reference or for adding new targets.

### Step 1: Generate Mutations with MutPy

For each target program, generate mutations using MutPy:

```bash
# Generate X-order mutants
mut.py --target targets/<target>/<target>.py \
       --unit-test targets/<target>/test_<target>.py \
       -m --report-html targets/<target>/mutants/first-order/report \
       --order X
```

### Step 2: Extract Mutants from HTML Reports

Convert HTML reports to Python files:

```bash
# Extract X-order mutants, X in (first, second, third)
python extract_mutants.py \
    targets/<target>/mutants/X-order/report/mutants \
    targets/<target>/mutants/X-order/mutants
```

## Running Experiments

### Differential Testing Analysis

Run differential mutation testing on one or more targets:

```bash
# Single target, single run
python differential_testing.py --targets gcd

# Multiple targets, multiple runs
python differential_testing.py \
    --targets gcd binary_search quicksort \
    --num-runs 5 \
    --output-dir my_differential_results
```

### Metamorphic Testing Analysis

Run metamorphic mutation testing (requires metamorphic relations):

```bash
# Single target with metamorphic relations
python metamorphic_testing.py --targets gcd

# Multiple targets, custom configuration
python metamorphic_testing.py \
    --targets gcd binary_search \
    --num-runs 3 \
    --output-dir my_metamorphic_results
```

### Command Line Options

- `--targets`: Names of target programs to analyze (required)
- `--base-dir`: Base directory for target programs (default: `targets`)
- `--inputs`: Number of test inputs per test set (default: 10)
- `--output-dir`: Output directory for reports (default: `reports_differential` or `reports_metamorphic`)
- `--num-runs`: Number of experimental runs (default: 1)
