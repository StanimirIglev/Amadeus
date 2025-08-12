# AMADEUS

**Amadeus** is a framework for _automated metamorphic and differential testing_ of software systems. It leverages context-free grammars and [ISLa](https://github.com/rindPHI/isla) formulas to generate test cases and evaluate the correctness of the system under test.

## Setup

To setup the framework, follow the instructions below:

1. Clone the project:
   ```bash
   git clone https://github.com/StanimirIglev/Amadeus
   cd Amadeus
   ```
2. We recommend running the framework and modules inside a virtual environment. To create a virtual environment and install the dependencies, run the following commands:

   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

3. From here you can either build the source distribution or install it in "editable" mode for development and testing. Note that the framework requires Python 3.10 or higher.
   - To **build** the package, run the following commands:
   ```bash
   python -m pip install build
   python -m build
   ```
   The package installation files will be generated in the `dist/` directory.
   - To **install** the package in "editable" mode, run the following command:
   ```bash
   python -m pip install -e .
   ```
   This will install the package in "editable" mode, meaning that changes to the source code will be reflected in the installed package.

The framework has been developed and tested on Linux/MacOS. Some tests are available under `tests/`. To run them, you should have installed the package locally, then simply execute `pytest` in the terminal.

## Usage

The framework is designed to be used as a library. The main entry point is the `amadeus` module.
Below we provide a few examples of how to use the framework for metamorphic and differential testing.

### Using the default configurations (factory methods)

```python
# Import the creator methods
from amadeus import create_metamorphic_test_bot, create_differential_test_bot
from amadeus.runners import FunctionRunner

# Lets define simple reference and test functions to test
def reference_add(a, b):
    return a + b

def faulty_add(a, b):
    if b > a:
        return a + b + 1
    return a + b

# ... as well as runner for each of them
add_runner = FunctionRunner(add, lambda x: map(int, x.split()), str)
faulty_add_runner = FunctionRunner(
    faulty_add, lambda x: map(int, x.split()), str
)

# Define the input and output grammars
input_grammar = {
    "<start>": ["<add>"],
    "<add>": ["<int> <int>"],
    "<int>": ["<digit>", "<digit><int>"],
    "<digit>": ["0", "1", "2", "3", "4", "5", "6", "7", "8", "9"],
}

output_grammar = {
    "<start>": ["<res>"],
    "<res>": ["<int>"],
    "<int>": ["<digit>", "<digit><int>"],
    "<digit>": ["0", "1", "2", "3", "4", "5", "6", "7", "8", "9"],
}

# To create a test bot for differential testing, we just put everything together
differential_bot = = create_differential_test_bot(
    targets=[add_runner, faulty_add_runner],
    input_grammar=input_grammar,
    output_grammar=output_grammar,
)
# ... and then run it for, say, 5 iterations
differential_bot.run(iterations = 5)


# To create a metamorphic test bot, we also need metamorphic relations over the inputs and outputs, so let us define those using ISLa

# For input relation, we simply state that the sums of a and b should be equal, and that a and b should be different across executions
input_metamorphic_relation = """
    str.to.int(<_inpSource_>.<add>.<int>[1]) + str.to.int(<_inpSource_>.<add>.<int>[2]) =
    str.to.int(<_inpFollowUp_>.<add>.<int>[1]) + str.to.int(<_inpFollowUp_>.<add>.<int>[2])
    and not str.to.int(<_inpSource_>.<add>.<int>[1]) = str.to.int(<_inpFollowUp_>.<add>.<int>[1])
    and not str.to.int(<_inpSource_>.<add>.<int>[2]) = str.to.int(<_inpFollowUp_>.<add>.<int>[2])
"""

# For output relation, we simply state that the results of the reference and test functions should be equal
output_metamorphic_relation = """
    str.to.int(<_outSource_>.<res>) = str.to.int(<_outFollowUp_>.<res>)
"""

# Now we can create a test bot for metamorphic testing
mtb = create_metamorphic_test_bot(
    target=faulty_add_runner,
    input_grammar=input_grammar,
    input_metamorphic_relations=input_metamorphic_relation,
    output_grammar=output_grammar,
    output_metamorphic_relations=output_metamorphic_relation,
)
# ... and run it for, say, 3 iterations
mtb.run(3)
```

This example is available in the `example.py` file.
You can run it by executing `python example.py` in the terminal.

### Using the builder interface for semantic differential testing

Please refer to `evaluation/real_world_systems/differential/yi.py` for a complete example of how to use the builder interface for semantic differential testing. The parent repository also contains a `yj.config.py` file that can be used with the CLI.

### Using the public API

Please refer to the `demo.ipynb` notebook for a complete example of how to use the public API of the framework for metamorphic and differential testing of the triangle classification program. Note that one requires the `jupyterlab` package to run the notebook.
