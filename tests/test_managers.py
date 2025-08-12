from amadeus.managers import (
    DifferentialTestManager,
    GeneralTestManager,
    MetamorphicTestManager,
)
from amadeus.runners import EchoPipeRunner, InteractiveRunner


def test_differential_simple() -> None:
    runner1 = InteractiveRunner("bc")
    runner2 = EchoPipeRunner("bc")
    test_manager = DifferentialTestManager([runner1], 5)
    test_manager.register_runner(runner2)
    results = test_manager.run_tests(("1+1",))
    assert len(results) == 1
    assert len(results["1+1"]) == 2
    assert results["1+1"][0].runner == runner1
    assert results["1+1"][1].runner == runner2
    # Same outcome
    assert results["1+1"][0].result.outcome == results["1+1"][1].result.outcome
    # Same output
    assert (
        results["1+1"][0].result.original_output
        == results["1+1"][1].result.original_output
    )


def test_metamorphic_simple() -> None:
    runner = EchoPipeRunner("bc")
    test_manager = MetamorphicTestManager([runner], 5)
    inp1 = "1+1"
    inp2 = "2+0"
    results = test_manager.run_tests((inp1, inp2))
    assert len(results) == 2
    assert len(results[inp1]) == 1
    assert len(results[inp2]) == 1
    assert results[inp1][0].runner == runner
    assert results[inp2][0].runner == runner
    # same outcome
    assert results[inp1][0].result.outcome == results[inp2][0].result.outcome
    # same output
    assert (
        results[inp1][0].result.original_output
        == results[inp2][0].result.original_output
    )


def test_combined_test_manager_metamophic_simple() -> None:
    runner = EchoPipeRunner("bc")
    test_manager = GeneralTestManager([runner], 5)
    inp1 = "1+1"
    inp2 = "2+0"
    results = test_manager.run_tests((inp1, inp2))
    assert len(results) == 2
    assert len(results[inp1]) == 1
    assert len(results[inp2]) == 1
    assert results[inp1][0].runner == runner
    assert results[inp2][0].runner == runner
    # same outcome
    assert results[inp1][0].result.outcome == results[inp2][0].result.outcome
    # same output
    assert (
        results[inp1][0].result.original_output
        == results[inp2][0].result.original_output
    )


def test_combined_test_manager_differential_simple() -> None:
    runner1 = InteractiveRunner("bc")
    runner2 = EchoPipeRunner("bc")
    test_manager = GeneralTestManager([runner1], 5)
    test_manager.register_runner(runner2)
    results = test_manager.run_tests(("1+1",))
    assert len(results) == 1
    assert len(results["1+1"]) == 2
    assert results["1+1"][0].runner == runner1
    assert results["1+1"][1].runner == runner2
    # Same outcome
    assert results["1+1"][0].result.outcome == results["1+1"][1].result.outcome
    # Same output
    assert (
        results["1+1"][0].result.original_output
        == results["1+1"][1].result.original_output
    )
