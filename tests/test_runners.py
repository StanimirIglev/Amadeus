from amadeus.runners import (
    EchoPipeRunner,
    FunctionRunner,
    InteractiveRunner,
    ProcessRunner,
)
from amadeus.typedefs import ExecutionResult, Outcome


def test_process_runner_simple() -> None:
    process_runner = ProcessRunner("echo")
    result: ExecutionResult = process_runner.run("Hello, World!")
    assert result.outcome == Outcome.PASS
    assert result.input == "Hello, World!"
    assert result.original_output == "Hello, World!"


def test_echo_pass_runner_simple() -> None:
    echo_pass_runner = EchoPipeRunner("bc")
    result: ExecutionResult = echo_pass_runner.run("1+1")
    assert result.outcome == Outcome.PASS
    assert result.input == "1+1"
    assert result.original_output == "2"


def test_interactive_runner_simple() -> None:
    interactive_runner = InteractiveRunner("bc")
    result: ExecutionResult = interactive_runner.run("1+1")
    assert result.outcome == Outcome.PASS
    assert result.input == "1+1"
    assert result.original_output == "2"


def test_function_runner_simple() -> None:
    def nothing(inp: str) -> str:
        return inp

    function_runner = FunctionRunner(target=nothing)
    result: ExecutionResult = function_runner.run("Hello, World!")
    assert result.outcome == Outcome.PASS
    assert result.input == "Hello, World!"
    assert result.original_output == "Hello, World!"


def test_function_runner_with_processors() -> None:
    def add(a: int, b: int) -> int:
        return a + b

    function_runner = FunctionRunner(
        target=add,
        input_processor=lambda x: map(int, x.split()),
        output_processor=str,
    )
    result: ExecutionResult = function_runner.run("1 1")
    assert result.outcome == Outcome.PASS
    assert result.input == "1 1"
    assert result.original_output == "2"


def test_timeout() -> None:
    runner = EchoPipeRunner("sleep 2")
    result = runner.run(inp="test", timeout=1)
    assert result.outcome == Outcome.TIMEOUT

    runner = ProcessRunner("sleep 2")
    result = runner.run(inp="", timeout=1)
    assert result.outcome == Outcome.TIMEOUT

    runner = InteractiveRunner("sleep 2")
    result = runner.run(inp="", timeout=1)
    assert result.outcome == Outcome.TIMEOUT

    def functest(inp: str) -> None:
        from time import sleep

        assert inp == "test"
        sleep(2)

    runner = FunctionRunner(target=functest)
    result = runner.run(inp="test", timeout=1)
    assert result.outcome == Outcome.TIMEOUT
