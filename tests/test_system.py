import math

from isla.helpers import is_valid_grammar

from amadeus import TestBotFactory
from amadeus.evaluators import CrossOutputEvaluator, MetamorphicEvaluator
from amadeus.framework import TestDirector
from amadeus.generators import (
    MetamorphicTestCaseGenerator,
    SemanticTestCaseGenerator,
)
from amadeus.managers import DifferentialTestManager, MetamorphicTestManager
from amadeus.runners import (
    EchoPipeRunner,
    FunctionRunner,
    ProcessRunner,
)

# -set "decimal comma off" -> use dot as decimal separator
# -t -> reduce output to just the result of the input expression
# +u8 -> disable unicode characters
qalc_runner = ProcessRunner(target='qalc -set "decimal comma off" -t +u8')
# NOTE: Must install Qalculate (https://qalculate.github.io/)
# --mathlib -> use the predefined math routines
bc_runner = EchoPipeRunner(target="bc --mathlib")


def test_differential_system() -> None:
    expression_grammar = {
        "<start>": ["<expr>"],
        "<expr>": ["<term> + <expr>", "<term> - <expr>", "<term>"],
        "<term>": ["<factor> * <term>", "<factor> / <term>", "<factor>"],
        "<factor>": ["<number>", "(<expr>)"],
        "<number>": ["<digit><number>", "<digit>"],
        "<digit>": ["1", "2", "3", "4", "5", "6", "7", "8", "9"],
    }
    assert is_valid_grammar(expression_grammar)

    result_grammar = {
        "<start>": ["<result>"],
        "<result>": ["<sign><digits><frac-part>"],
        "<sign>": ["", "-"],
        "<frac-part>": [".<digits>", ""],
        "<digits>": ["<digit><digits>", "<digit>"],
        "<digit>": ["0", "1", "2", "3", "4", "5", "6", "7", "8", "9"],
    }
    assert is_valid_grammar(result_grammar)

    def _round_output(output: str | None) -> str:
        assert output is not None
        return str(round(float(output), 3))

    diff_test_bot = TestBotFactory.create_default_differential_test_bot(
        targets=[qalc_runner, bc_runner],
        input_grammar=expression_grammar,
        output_processor=_round_output,
    )

    assert isinstance(diff_test_bot, TestDirector)
    diff_test_bot.run(10)


def test_metamorphic_system() -> None:
    less_than_grammar = {
        "<start>": ["<expr>"],
        "<expr>": ["<smaller> <lt> <bigger>"],
        "<smaller>": ["<number>"],
        "<bigger>": ["<number>"],
        "<number>": ["<digit><number>", "<digit>"],
        "<digit>": ["0", "1", "2", "3", "4", "5", "6", "7", "8", "9"],
        "<lt>": ["<"],
    }
    assert is_valid_grammar(less_than_grammar)
    true_false_grammar = {
        "<start>": ["<boolean>"],
        "<boolean>": ["true", "false"],
    }
    assert is_valid_grammar(true_false_grammar)

    metamorphic_test_bot = TestBotFactory.create_default_metamorphic_test_bot(
        target=qalc_runner,
        input_grammar=less_than_grammar,
        output_grammar=true_false_grammar,
        input_constraints="str.to.int(<smaller>) < str.to.int(<bigger>)",
        input_transformation="not(<_inpSource_> = <_inpFollowUp_>)",
        metamorphic_relations="<_outSource_> = <_outFollowUp_>",
    )

    assert isinstance(metamorphic_test_bot, TestDirector)
    metamorphic_test_bot.run(5)


def triangle(a: int, b: int, c: int) -> tuple[str, float, int]:
    perimeter: int = a + b + c
    s: float = perimeter / 2
    area: float = math.sqrt(s * (s - a) * (s - b) * (s - c))
    if a == b:
        if b == c:
            return ("Equilateral", area, perimeter)
        else:
            return ("Isosceles", area, perimeter)
    else:
        if b == c:
            return ("Isosceles", area, perimeter)
        else:
            if a == c:
                return ("Isosceles", area, perimeter)
            else:
                return ("Scalene", area, perimeter)


triangle_runner = FunctionRunner(
    triangle, lambda x: map(int, x.split()), lambda x: " ".join(map(str, x))
)


triangle_input_grammar = {
    "<start>": ["<triangle>"],
    "<triangle>": ["<a> <b> <c>"],
    "<a>": ["<int>"],
    "<b>": ["<int>"],
    "<c>": ["<int>"],
    "<int>": ["<digit>", "<digit><int>"],
    "<digit>": ["0", "1", "2", "3", "4", "5", "6", "7", "8", "9"],
}

triangle_output_grammar = {
    "<start>": ["<triangle>"],
    "<triangle>": ["<type> <area> <perimeter>"],
    "<type>": ["Equilateral", "Isosceles", "Scalene"],
    "<area>": ["<float>"],
    "<float>": ["<int>.<int>"],
    "<perimeter>": ["<int>"],
    "<int>": ["<digit>", "<digit><int>"],
    "<digit>": ["0", "1", "2", "3", "4", "5", "6", "7", "8", "9"],
}

triangle_input_semantic_constraint = """
    str.to.int(<triangle>.<a>) > 0 and str.to.int(<triangle>.<b>) > 0 and str.to.int(<triangle>.<c>) > 0
    and str.to.int(<triangle>.<a>) + str.to.int(<triangle>.<b>) > str.to.int(<triangle>.<c>)
    and str.to.int(<triangle>.<a>) + str.to.int(<triangle>.<c>) > str.to.int(<triangle>.<b>)
    and str.to.int(<triangle>.<b>) + str.to.int(<triangle>.<c>) > str.to.int(<triangle>.<a>) 
"""


def test_metamorphic_triangle() -> None:
    input_mr = """
    str.to.int(<_inpFollowUp_>.<triangle>.<a>) = str.to.int(<_inpSource_>.<triangle>.<a>) * 2
    and str.to.int(<_inpFollowUp_>.<triangle>.<b>) = str.to.int(<_inpSource_>.<triangle>.<b>) * 2
    and str.to.int(<_inpFollowUp_>.<triangle>.<c>) = str.to.int(<_inpSource_>.<triangle>.<c>) * 2
    """

    output_mr = """
    <_outFollowUp_>.<triangle>.<type> = <_outSource_>.<triangle>.<type>
    and str.to.int(<_outFollowUp_>.<triangle>.<perimeter>) = str.to.int(<_outSource_>.<triangle>.<perimeter>) * 2
    and str.to.int(<_outFollowUp_>.<triangle>.<area>) > str.to.int(<_outSource_>.<triangle>.<area>)
    """

    test_director = TestDirector(
        MetamorphicTestCaseGenerator(
            triangle_input_grammar,
            triangle_input_semantic_constraint,
            input_mr,
        ),
        MetamorphicTestManager([triangle_runner]),
        MetamorphicEvaluator(triangle_output_grammar, metamorphic_relations=output_mr),
    )

    test_director.run(5)


def test_differential_triangle() -> None:
    differential_output_constraint = """
    <_outFollowUp_>.<triangle2>.<type2> = <_outSource_>.<triangle>.<type>
    """

    modified_triangle_output_grammar = {
        "<start>": ["<triangle2>"],
        "<triangle2>": ["<type2> <area2> <perimeter2>"],
        "<type2>": ["Equilateral", "Isosceles", "Scalene"],
        "<area2>": ["<float2>"],
        "<float2>": ["<int2>.<int2>"],
        "<perimeter2>": ["<int2>"],
        "<int2>": ["<digit2>", "<digit2><int2>"],
        "<digit2>": ["0", "1", "2", "3", "4", "5", "6", "7", "8", "9"],
    }

    test_director = TestDirector(
        SemanticTestCaseGenerator(
            triangle_input_grammar, triangle_input_semantic_constraint
        ),
        DifferentialTestManager([triangle_runner, triangle_runner]),
        CrossOutputEvaluator(
            triangle_output_grammar,
            modified_triangle_output_grammar,
            cross_output_relations=differential_output_constraint,
        ),
    )

    test_director.run(5)
