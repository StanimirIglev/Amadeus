from amadeus.constants import (
    FOLLOWUP_OUTPUT_NT,
    IO_INPUT_NT,
    IO_OUTPUT_NT,
    SOURCE_OUTPUT_NT,
)
from amadeus.evaluators import (
    CrossOutputEvaluator,
    DifferentialEvaluator,
    IOEvaluator,
    MetamorphicEvaluator,
)
from amadeus.runners import ProcessRunner
from amadeus.typedefs import (
    EvaluationOutcome,
    EvaluationResult,
    Execution,
    ExecutionResult,
    Grammar,
    ISLaFml,
    Outcome,
    ReturnCode,
    TestResults,
)

MOCK_RUNNER = ProcessRunner("whoami")


def test_io_evalutor_positive() -> None:
    input_grammar = {
        "<start>": ["<input>"],
        "<input>": ["4", "6"],
    }
    output_grammar = {
        "<start>": ["<output>"],
        "<output>": ["4", "6"],
    }
    test_results: TestResults = {
        "4": [
            Execution(
                MOCK_RUNNER,
                ExecutionResult(Outcome.PASS, "4", "4", None, "4"),
            ),
        ],
        "6": [
            Execution(
                MOCK_RUNNER,
                ExecutionResult(Outcome.PASS, "6", "6", None, "6"),
            ),
        ],
    }
    semantic_constraints = """
    str.to.int(<output>) = str.to.int("4") 
    or 
    str.to.int(<output>) = str.to.int("6")
    """
    io_constraint = f"str.to.int({IO_INPUT_NT}) = str.to.int({IO_OUTPUT_NT})"
    evaluator = IOEvaluator(
        input_grammar,
        output_grammar,
        semantic_constraints=semantic_constraints,
        io_relations=io_constraint,
    )
    evaluation_results: EvaluationResult = evaluator.evaluate_results(test_results)
    assert evaluation_results.outcome == EvaluationOutcome.PASS
    assert evaluation_results.return_code == ReturnCode.SUCCESS


def test_io_evalutor_negative() -> None:
    input_grammar = {
        "<start>": ["<input>"],
        "<input>": ["4", "6"],
    }
    output_grammar = {
        "<start>": ["<output>"],
        "<output>": ["4", "6"],
    }
    test_results: TestResults = {
        "4": [
            Execution(
                MOCK_RUNNER,
                ExecutionResult(Outcome.PASS, "4", "4", None, "4"),
            ),
        ],
        "6": [
            Execution(
                MOCK_RUNNER,
                ExecutionResult(Outcome.PASS, "6", "4", None, "4"),
            ),
        ],
    }
    semantic_constraints = """
    str.to.int(<output>) = str.to.int("4") 
    or 
    str.to.int(<output>) = str.to.int("6")
    """
    io_constraint = f"str.to.int({IO_INPUT_NT}) = str.to.int({IO_OUTPUT_NT})"
    evaluator = IOEvaluator(
        input_grammar,
        output_grammar,
        semantic_constraints=semantic_constraints,
        io_relations=io_constraint,
    )
    evaluation_results: EvaluationResult = evaluator.evaluate_results(test_results)
    assert evaluation_results.outcome == EvaluationOutcome.FAIL
    assert evaluation_results.return_code == ReturnCode.IO_ERROR


def test_metamorphic_evaluator_positive() -> None:
    output_grammar: Grammar = {
        "<start>": ["<output>"],
        "<output>": ["2", "3", "4"],
    }
    test_results: TestResults = {
        "1+1": [
            Execution(
                MOCK_RUNNER,
                ExecutionResult(Outcome.PASS, "1+1", "2", None, "2"),
            ),
        ],
        "2+0": [
            Execution(
                MOCK_RUNNER,
                ExecutionResult(Outcome.PASS, "2+0", "2", None, "2"),
            ),
        ],
    }
    constraint: ISLaFml = (
        f"str.to.int({SOURCE_OUTPUT_NT}) = str.to.int({FOLLOWUP_OUTPUT_NT})"
    )
    evaluator = MetamorphicEvaluator(output_grammar, metamorphic_relations=constraint)
    evaluation_results: EvaluationResult = evaluator.evaluate_results(test_results)
    assert evaluation_results.outcome == EvaluationOutcome.PASS
    assert evaluation_results.return_code == ReturnCode.SUCCESS


def test_metamorphic_evaluator_negative() -> None:
    output_grammar: Grammar = {
        "<start>": ["<output>"],
        "<output>": ["2", "3", "4"],
    }
    test_results: TestResults = {
        "1+1": [
            Execution(
                MOCK_RUNNER,
                ExecutionResult(Outcome.PASS, "1+1", "2", None, "2"),
            ),
        ],
        "2+0": [
            Execution(
                MOCK_RUNNER,
                ExecutionResult(Outcome.PASS, "2+0", "3", None, "3"),
            ),
        ],
    }
    constraint: ISLaFml = (
        f"str.to.int({SOURCE_OUTPUT_NT}) = str.to.int({FOLLOWUP_OUTPUT_NT})"
    )
    evaluator = MetamorphicEvaluator(output_grammar, metamorphic_relations=constraint)
    evaluation_results: EvaluationResult = evaluator.evaluate_results(test_results)
    assert evaluation_results.outcome == EvaluationOutcome.FAIL
    assert evaluation_results.return_code == ReturnCode.METAMORPHIC_ERROR


def test_differential_evaluator_positive() -> None:
    test_results: TestResults = {
        "1+1": [
            Execution(
                MOCK_RUNNER,
                ExecutionResult(Outcome.PASS, "1+1", "2", None, "2"),
            ),
            Execution(
                MOCK_RUNNER,
                ExecutionResult(Outcome.PASS, "2+0", "2", None, "2"),
            ),
        ],
    }
    evaluator = DifferentialEvaluator()
    evaluation_results: EvaluationResult = evaluator.evaluate_results(test_results)
    assert evaluation_results.outcome == EvaluationOutcome.PASS
    assert evaluation_results.return_code == ReturnCode.SUCCESS


def test_differential_evaluator_negative() -> None:
    test_results: TestResults = {
        "1+1": [
            Execution(
                MOCK_RUNNER,
                ExecutionResult(Outcome.PASS, "1+1", "2", None, "2"),
            ),
            Execution(
                MOCK_RUNNER,
                ExecutionResult(Outcome.PASS, "2+0", "3", None, "3"),
            ),
        ],
    }
    evaluator = DifferentialEvaluator()
    evaluation_results: EvaluationResult = evaluator.evaluate_results(test_results)
    assert evaluation_results.outcome == EvaluationOutcome.FAIL
    assert evaluation_results.return_code == ReturnCode.DIFFERENTIAL_ERROR


def test_cross_output_evaluator_positive() -> None:
    ref_grammar: Grammar = {
        "<start>": ["<output_ref>"],
        "<output_ref>": ["2", "3", "4"],
    }
    test_grammar: Grammar = {
        "<start>": ["<output_test>"],
        "<output_test>": ["The result is: <answer>"],
        "<answer>": ["2", "3", "4"],
    }
    test_results: TestResults = {
        "1+1": [
            Execution(
                MOCK_RUNNER,
                ExecutionResult(Outcome.PASS, "1+1", "2", None, "2"),
            ),
            Execution(
                MOCK_RUNNER,
                ExecutionResult(
                    Outcome.PASS,
                    "2+0",
                    "The result is: 2",
                    None,
                    "The result is: 2",
                ),
            ),
        ],
    }
    cross_output_constraint = f"""
        str.to.int({SOURCE_OUTPUT_NT}.<output_ref>) = 
        str.to.int({FOLLOWUP_OUTPUT_NT}.<output_test>.<answer>)
    """
    evaluator = CrossOutputEvaluator(
        ref_grammar,
        test_grammar,
        cross_output_relations=cross_output_constraint,
    )
    evaluation_results: EvaluationResult = evaluator.evaluate_results(test_results)
    assert evaluation_results.outcome == EvaluationOutcome.PASS
    assert evaluation_results.return_code == ReturnCode.SUCCESS


def test_cross_output_evaluator_negative() -> None:
    ref_grammar: Grammar = {
        "<start>": ["<output_ref>"],
        "<output_ref>": ["2", "3", "4"],
    }
    test_grammar: Grammar = {
        "<start>": ["<output_test>"],
        "<output_test>": ["The result is: <answer>"],
        "<answer>": ["2", "3", "4"],
    }
    test_results: TestResults = {
        "1+1": [
            Execution(
                MOCK_RUNNER,
                ExecutionResult(Outcome.PASS, "1+1", "2", None, "2"),
            ),
            Execution(
                MOCK_RUNNER,
                ExecutionResult(
                    Outcome.PASS,
                    "2+0",
                    "The result is: 3",
                    None,
                    "The result is: 3",
                ),
            ),
        ],
    }
    cross_output_constraint = f"""
        str.to.int({SOURCE_OUTPUT_NT}.<output_ref>) = 
        str.to.int({FOLLOWUP_OUTPUT_NT}.<output_test>.<answer>)
    """
    evaluator = CrossOutputEvaluator(
        ref_grammar,
        test_grammar,
        cross_output_relations=cross_output_constraint,
    )
    evaluation_results: EvaluationResult = evaluator.evaluate_results(test_results)
    assert evaluation_results.outcome == EvaluationOutcome.FAIL
    assert evaluation_results.return_code == ReturnCode.DIFFERENTIAL_ERROR
