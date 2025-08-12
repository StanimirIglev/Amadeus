# Import the test bot factory
from amadeus import TestBotFactory
from amadeus.runners import FunctionRunner


# Lets define simple reference and test functions to test
def reference_add(a: int, b: int) -> int:
    return a + b


def faulty_add(a: int, b: int) -> int:
    if b > a:
        return a + b + 1
    return a + b


# ... as well as runner for each of them
add_runner = FunctionRunner(reference_add, lambda x: map(int, x.split()), str)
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
differential_bot = TestBotFactory.create_default_differential_test_bot(
    targets=[add_runner, faulty_add_runner],
    input_grammar=input_grammar,
)


# ... and then run it for, say, 5 iterations
differential_bot.run(iterations=5)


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
mtb = TestBotFactory.create_default_metamorphic_test_bot(
    target=faulty_add_runner,
    input_grammar=input_grammar,
    input_transformation=input_metamorphic_relation,
    output_grammar=output_grammar,
    metamorphic_relations=output_metamorphic_relation,
)

# ... and run it for, say, 3 iterations
mtb.run(3)
