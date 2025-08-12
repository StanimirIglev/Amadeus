from collections.abc import Callable, Iterable
from typing import Any

from amadeus.runners.runner import Runner
from amadeus.typedefs import ExecutionResult, Outcome
from amadeus.utils import timeout as timeout_module


class FunctionRunner(Runner[Callable[..., Any]]):
    """Runner implementation that runs the provided function with the passed input.

    Attributes:
        id (int): The unique identifier of the runner.
        target (Callable[..., Any]): The function to be invoked.
        input_processor (Callable[[str], Iterable[Any]]): Input preprocessor function.
        output_processor (Callable[[Any], str]): Output postprocessor function.

    Methods:
        run: Executes the system under test with the provided input.

    Example:
        >>> def add(a, b):
        ...     return a + b
        >>> add_runner = FunctionRunner(add, lambda x: map(int, x.split()), str)
        >>> add_runner.run("1 2")

        The above example will run the function `add(1, 2)`
        and convert the output to string.
    """

    def __init__(
        self,
        target: Callable[..., Any],
        input_processor: Callable[[str], Iterable[Any]] = lambda x: [x],
        output_processor: Callable[[Any], str] = lambda x: x,
    ) -> None:
        """Initialize a function runner.

        Args:
            target (Callable[..., Any]): The function to be invoked.
            input_processor (Callable[[str], Iterable[Any]], optional):
                An optional function to process the input. Defaults to lambda x: [x].
            output_processor (Callable[[Any], str], optional):
                An optional function to process the output. Defaults to lambda x:x.
        """
        super().__init__(target)
        self.input_processor = input_processor
        self.output_processor = output_processor

    def __repr__(self) -> str:
        """Return a string representation of the function runner."""
        return f'{type(self).__name__}(target="{self.target.__name__}")'

    def run(self, inp: str, timeout: int = 5) -> ExecutionResult:  # noqa: D102
        try:
            with timeout_module.timeout(
                seconds=timeout,
                error_message="Execution timed out.",
            ):
                output: Any = self.target(*self.input_processor(inp))
        except TimeoutError as e:
            return ExecutionResult(Outcome.TIMEOUT, inp, None, e)
        except Exception as e:
            return ExecutionResult(Outcome.FAIL, inp, None, e)
        return ExecutionResult(
            outcome=Outcome.PASS,
            input=inp,
            original_output=self.output_processor(output),
            process_outcome=None,
        )
