from __future__ import annotations

from typing import TYPE_CHECKING, Any, Self

from amadeus.framework import TestDirector
from amadeus.managers import GeneralTestManager, TestManager
from amadeus.results import (
    AggregateResultsObserver,
    ConsoleResultsObserver,
    ResultsObserver,
)

if TYPE_CHECKING:
    from collections.abc import Callable, Iterable

    from amadeus.evaluators import Evaluator
    from amadeus.generators import TestCaseGenerator
    from amadeus.runners import Runner


class TestBotBuilder:
    """Builder class for creating instances of TestDirector - Test Bots.

    The TestBotBuilder provides a flexible way to construct a TestDirector
    by allowing step-by-step configuration of its components.

    Methods:
        set_test_case_generator: Sets the test case generator for the TestDirector.
        set_test_manager: Sets the test manager for the TestDirector.
        set_evaluator: Sets the evaluator for the TestDirector.
        set_runner: Adds a runner to the TestManager.
        set_result_observer: Adds a result observer to the TestDirector.
        set_input_processor: Sets a custom input processor function.
        set_output_processor: Sets a custom output processor function.
        build: Constructs and returns the configured TestDirector.
        reset: Resets the builder to its initial state.
    """

    def __init__(self) -> None:
        """Initialize the TestBotBuilder with default values."""
        self.reset()

    def reset(self) -> Self:
        """Reset the builder to its initial state.

        Returns:
            TestBotBuilder: The current builder instance for chaining.
        """
        self._test_case_generator: TestCaseGenerator | None = None
        self._test_manager: TestManager | None = None
        self._runners: list[Runner[Any]] = []
        self._evaluator: Evaluator | None = None
        self._result_observers: list[ResultsObserver] = []
        self._input_processor: Callable[[str], str] = lambda x: x
        self._output_processor: Callable[[str | None], str | None] = lambda x: x
        return self

    def set_test_case_generator(self, generator: TestCaseGenerator) -> Self:
        """Set the test case generator for the TestDirector.

        Args:
            generator (TestCaseGenerator): The test case generator to use.

        Returns:
            TestBotBuilder: The current builder instance for chaining.
        """
        self._test_case_generator = generator
        return self

    def set_input_processor(self, processor: Callable[[str], str]) -> Self:
        """Set a custom input processor function.

        Args:
            processor (Callable[[str], str]): A function to process inputs before a run.

        Returns:
            TestBotBuilder: The current builder instance for chaining.
        """
        self._input_processor = processor
        return self

    def set_test_manager(self, manager: TestManager) -> Self:
        """Set the test manager for the TestDirector.

        Args:
            manager (TestManager): The test manager to use.

        Returns:
            TestBotBuilder: The current builder instance for chaining.
        """
        self._test_manager = manager
        return self

    def set_runner(self, runner: Runner[Any]) -> Self:
        """Add a runner to the TestManager/TestDirector.

        Args:
            runner (Runner): A runner to add.

        Returns:
            TestBotBuilder: The current builder instance for chaining.
        """
        self._runners.append(runner)
        return self

    def set_runners(self, runners: Iterable[Runner[Any]]) -> Self:
        """Extend the set of runners for the TestManager/TestDirector.

        Args:
            runners (Iterable[Runner]): A list of runners to add.

        Returns:
            TestBotBuilder: The current builder instance for chaining.
        """
        self._runners.extend(runners)
        return self

    def set_output_processor(
        self,
        processor: Callable[[str | None], str | None],
    ) -> Self:
        """Set a custom output processor function.

        Args:
            processor (Callable[[str | None], str | None]):
                A function to process outputs before evaluation.

        Returns:
            TestBotBuilder: The current builder instance for chaining.
        """
        self._output_processor = processor
        return self

    def set_evaluator(self, evaluator: Evaluator) -> Self:
        """Set the evaluator for the TestDirector.

        Args:
            evaluator (Evaluator): The evaluator to use.

        Returns:
            TestBotBuilder: The current builder instance for chaining.
        """
        self._evaluator = evaluator
        return self

    def set_result_observer(self, observer: ResultsObserver) -> Self:
        """Add a result observer to the TestDirector.

        Args:
            observer (ResultsObserver): A result observer to add.

        Returns:
            TestBotBuilder: The current builder instance for chaining.
        """
        self._result_observers.append(observer)
        return self

    def build(self) -> TestDirector:
        """Construct and returns the configured TestDirector.

        Raises:
            ValueError: If required components are missing.

        Returns:
            TestDirector: The fully configured TestDirector instance.
        """
        if self._test_case_generator is None:
            raise ValueError("Test case generator is required!")
        if self._evaluator is None:
            raise ValueError("Evaluator is required!")
        if self._test_manager is None:
            if not self._runners:
                raise ValueError("At least one runner is required!")
            self._test_manager = GeneralTestManager(self._runners)
        if not self._test_manager.has_runners():
            for runner in self._runners:
                self._test_manager.register_runner(runner)
        if not self._result_observers:
            self._result_observers = [
                ConsoleResultsObserver(),
                AggregateResultsObserver(),
            ]

        test_bot = TestDirector(
            self._test_case_generator,
            self._test_manager,
            self._evaluator,
            self._input_processor,
            self._output_processor,
            self._result_observers,
        )
        self.reset()
        return test_bot
