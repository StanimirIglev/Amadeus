# Non-Functional Metrics Analysis Tool

This script analyzes Python codebases to compute object-oriented design metrics, specifically **LCOM5** (Lack of Cohesion of Methods) and **CBO** (Coupling Between Objects).

## Overview

The analysis tool performs static code analysis on Python files to extract:

- **LCOM5**: Measures class cohesion by analyzing how methods use instance attributes
- **CBO**: Measures coupling by counting dependencies between classes

The tool excludes dataclasses and enums from metrics calculation.

## Usage

### Basic Analysis

```bash
python analyze_metrics.py /path/to/your/python/project
```

### With CSV Output

```bash
python analyze_metrics.py /path/to/project --csv metrics_output.csv
```

### With Summary Report

```bash
python analyze_metrics.py /path/to/project --summary summary_report.txt
```

### Complete Analysis

```bash
python analyze_metrics.py /path/to/project \
    --csv detailed_metrics.csv \
    --summary project_summary.txt
```

## Example Usage

### Analyzing the Amadeus Framework

```bash
# Analyze the main source code
python analyze_metrics.py ../../src/amadeus

# Analyze with outputs
python analyze_metrics.py ../../src/amadeus \
    --csv amadeus_metrics.csv \
    --summary amadeus_summary.txt
```

## License

This tool is part of the Amadeus testing framework evaluation.
