# YJ Semantic Differential Testing Experiment

This experiment performs semantic differential testing on the `yj` tool, which converts between JSON, YAML, and TOML formats (among others). The test setup generates JSON inputs and compares the outputs of JSON-to-YAML and JSON-to-TOML conversions to verify their semantic equivalence.

## Overview

The experiment uses grammar-based test case generation to create valid JSON inputs and then:

1. Converts JSON to YAML using `yj -jy`
2. Converts JSON to TOML using `yj -jt`
3. Evaluates the semantic equivalence of the outputs using formal grammar specifications

## Prerequisites

- Python 3.12+
- pip package manager

## Installation

### 1. Install YJ Tool

#### macOS (using Homebrew)

```bash
brew install yj
```

#### Linux/Unix (using Go) [Not tested!]

```bash
go install github.com/sclevine/yj/v5@latest
```

#### Alternative: Download Binary

Visit [YJ releases page](https://github.com/sclevine/yj/releases) and download the appropriate binary for your system.

### 2. Verify YJ Installation

```bash
yj --version
```

You should see output similar to:

```
yj version v5.x.x
```

### 3. Install Python Dependencies

Navigate to the project directory and install the required Python packages:

```bash
# Install the testing framework
pip install -e .

# Install additional dependencies for YJ testing
pip install pyyaml faker
```

## Running the Experiment

### Quick Start

Run the main experiment script:

```bash
cd evaluation/system_testing/differential/
python yj.py
```

This will:

- Generate random JSON test cases using grammar-based fuzzing
- Run differential testing for 30 minutes
- Save results to the `results/` directory
- Display progress and results in the console

### Alternative: Custom Generator

You can also run the experiment with a custom Faker-based generator:

```bash
python yj_new_gen.py
```

This version uses the Faker library to generate more realistic JSON data.

### Customizing the Experiment

#### Modify Test Duration

To run for a specific number of iterations instead of time-based:

```python
# In yj.py, change the last line from:
test_bot.run(minutes=30)

# To:
test_bot.run(iterations=1000)
```

## Understanding the Results

### Console Output

The experiment will display:

- Conversion results for each input
- Semantic equivalence evaluation results
- Summary statistics

### File Output

Results are saved to the `results/` directory including:

- Individual test case results
- Aggregate statistics

### Evaluation Criteria

The experiment checks semantic equivalence by verifying that all keys in YAML output have corresponding keys in TOML output, and vice versa.

## Project Structure

```
evaluation/system_testing/differential/
├── yj.py                 # Main experiment script
├── yj_new_gen.py         # Example replacing the generator experiment
├── yj.config.py          # Example configuration for the CLI
└── results/              # Output directory (created automatically)
```

## License

This experiment is part of the Amadeus testing framework evaluation.
