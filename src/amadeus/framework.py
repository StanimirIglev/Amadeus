import time
from collections.abc import Callable
from pathlib import Path

from amadeus.evaluators.evaluator import Evaluator, MetamorphicEvaluator
from amadeus.generators.metamorphic_test_case_generator import (
    MetamorphicTestCaseGenerator,
)
from amadeus.generators.test_case_generator import TestCaseGenerator
from amadeus.managers.test_manager import TestManager
from amadeus.results import (
    AggregateResultsObserver,
    ConsoleResultsObserver,
    FileResultsObserver,
    ResultsObserver,
)
from amadeus.typedefs import EvaluationResult, ImmutableList, Parser, TestResults
from amadeus.utils import logger


class TestDirector:
    """A test director orchestrates the testing process.

    The test director is responsible for coordinating the test case generation,
    test execution, and evaluation of the test results.

    Attributes:
        test_case_generator (TestCaseGenerator): The test case generator.
        test_manager (TestManager): The test manager.
        evaluator (Evaluator): The evaluator for the test results.
        process_input (Callable[[str], str]): A function to process the inputs
            (one by one) before passing them to the SUT.
        process_output (Callable[[str | None], str | None]): A function to
            process the outputs (one by one) before passing them to the evaluator.
        result_observers (list[ResultsObserver]): A list of result observers.

    Methods:
        test: Runs tests on the system.
    """

    __test__ = False  # pytest magic attribute

    def __init__(
        self,
        test_case_generator: TestCaseGenerator,
        test_manager: TestManager,
        evaluator: Evaluator,
        input_processor: Callable[[str], str] = lambda x: x,
        output_processor: Callable[[str | None], str | None] = lambda x: x,
        result_observers: list[ResultsObserver] | None = None,
    ) -> None:
        """Initialize the test director.

        Args:
            test_case_generator (TestCaseGenerator): The test case generator.
            test_manager (TestManager): The test manager.
            evaluator (Evaluator): The evaluator for the test results.
            input_processor (Callable[[str], str], optional): A function to
                process the inputs (one by one) before passing them to the SUT.
                Defaults to identity function.
            output_processor (Callable[[str | None], str | None], optional):
                A function to process the outputs (one by one) before passing
                them to the evaluator. Defaults to identity function.
            result_observers (list[ResultsObserver], optional): A list of result
                observers. Defaults to None.
        """
        if isinstance(
            test_case_generator,
            MetamorphicTestCaseGenerator,
        ) and not isinstance(evaluator, MetamorphicEvaluator):
            raise TypeError(
                "Metamorphic test case generator requires a metamorphic evaluator.",
            )

        self.log = logger.get_logger(
            type(self).__name__,
        )
        self.log.info("Initializing TestDirector...")
        self.test_case_generator = test_case_generator
        self.process_input = input_processor
        self.test_manager = test_manager
        self.process_output = output_processor
        self.evaluator = evaluator
        self.evaluator.parser = (
            self.input_parser
        )  # TODO: There should be a better way to do this
        if result_observers is None:
            self.result_observers: list[ResultsObserver] = [
                ConsoleResultsObserver(),
                FileResultsObserver(
                    Path(f"campaigns/{time.strftime('%Y-%m-%dT%H:%M:%S')}"),
                ),
                AggregateResultsObserver(),
            ]
        else:
            self.result_observers = result_observers

    @property
    def input_parser(self) -> Parser | None:
        """Get a parser for the system inputs."""
        return getattr(self.test_case_generator, "parser", None)

    def add_result_observer(self, observer: ResultsObserver) -> None:
        """Add a result observer.

        Args:
            observer (ResultsObserver): The observer to add.
        """
        if observer in self.result_observers:
            raise ValueError("Observer already added!")
        self.result_observers.append(observer)

    def remove_result_observer(self, observer: ResultsObserver) -> None:
        """Remove a result observer.

        Args:
            observer (ResultsObserver): The observer to remove.
        """
        if observer not in self.result_observers:
            raise ValueError("Observer not found!")
        self.result_observers.remove(observer)

    def notify_result_observers(self, evaluation_result: EvaluationResult) -> None:
        """Notify all result observers.

        Args:
            evaluation_result (EvaluationResult): The evaluation result.
        """
        for observer in self.result_observers:
            observer.update(evaluation_result)

    def notify_completed(self) -> None:
        """Notify all observers that the test campaign is complete."""
        for observer in self.result_observers:
            observer.update_completed()

    def test(self) -> None:
        """Run a single test case."""
        self.log.info("Generating test case...")
        inputs: ImmutableList[str] = self.test_case_generator.generate_test_case()

        self.log.info("Processing inputs...")
        processed_inputs: ImmutableList[str] = tuple(map(self.process_input, inputs))

        self.log.info("Running the target systems...")
        test_results: TestResults = self.test_manager.run_tests(processed_inputs)

        for executions in test_results.values():
            for execution in executions:
                execution.result.processed_output = self.process_output(
                    execution.result.original_output,
                )

        self.log.info("Evaluating results...")
        evaluation_results: EvaluationResult = self.evaluator.evaluate_results(
            test_results,
        )

        self.log.info("Reporting results...")
        self.notify_result_observers(evaluation_results)

    def run(self, iterations: int | None = None, minutes: int | None = None) -> None:
        """Run tests for a fixed number of iterations or a time limit.

        If both `iterations` and `minutes` are provided, the test campaign
        will run for the specified number of iterations or until the time
        limit is reached, whichever comes first.
        Pass None to disable a limit (e.g., iterations=None to use only the time limit).

        Args:
            iterations (int, optional): The number of test cases to run.
            minutes (int, optional): The time limit for the test campaign in minutes.
        """
        if iterations is None and minutes is None:
            raise ValueError(
                "At least one of 'iterations' or 'minutes' must be provided."
            )
        if iterations is not None and iterations < 0:
            raise ValueError("'iterations' must be >= 0 or None.")
        if minutes is not None and minutes < 0:
            raise ValueError("'minutes' must be >= 0 or None.")

        self.log.info("Starting test campaign...")

        i = 0
        start = time.time()
        deadline = None if minutes is None else start + minutes * 60

        while (iterations is None or i < iterations) and (
            deadline is None or time.time() < deadline
        ):
            if iterations is not None:
                self.log.debug("Running test case %d of %d...", i + 1, iterations)
            else:
                self.log.debug("Running test case %d...", i + 1)

            self.test()
            i += 1

        elapsed = time.time() - start
        self.log.info(
            "Test campaign completed: ran %d iteration(s) in %.2fs.", i, elapsed
        )
        self.notify_completed()
