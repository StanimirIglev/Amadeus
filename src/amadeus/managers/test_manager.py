from abc import ABC, abstractmethod
from typing import Any

from amadeus.runners.runner import Runner
from amadeus.typedefs import Execution, ExecutionResult, ImmutableList, TestResults
from amadeus.utils import logger


class TestManager(ABC):
    """Base class for test managers.

    A test manager is responsible for managing a set of runners and
    the execution of tests using these runners.

    Methods:
        register_runner: Registers a runner with the manager.
        unregister_runner: Unregisters a runner from the manager.
        run_tests: Executes the provided test inputs using the registered runners.
    """

    def __init__(self, runners: list[Runner[Any]], timeout: int = 5) -> None:
        """Initialize the test manager.

        Args:
            runners (list[Runner]): A list of runners to be managed.
            timeout (int, optional): Global timeout for test executions. Defaults to 5.
        """
        self.log = logger.get_logger(type(self).__name__)
        self.log.info("Initializing a %s...", type(self).__name__)
        self._runners = runners
        self.timeout = timeout

    @property
    def timeout(self) -> int:
        """Global timeout for test executions."""
        return self._timeout

    @timeout.setter
    def timeout(self, value: int) -> None:
        if not isinstance(value, int) or value <= 0:
            raise ValueError(f"Timeout must be a positive integer, got {value}")
        self._timeout = value

    def register_runner(self, runner: Runner[Any]) -> None:
        """Register a runner with the manager.

        Args:
            runner (Runner): The runner to be registered.
        """
        if runner in self._runners:
            self.log.warning("Runner %s is already registered.", runner)
            return
        self.log.debug("Registering runner: %s", runner)
        self._runners.append(runner)

    def unregister_runner(self, runner: Runner[Any]) -> None:
        """Unregister a runner from the manager.

        Args:
            runner (Runner): The runner to be unregistered.
        """
        if runner not in self._runners:
            self.log.warning("Runner %s is not registered.", runner)
            return
        self.log.debug("Unregistering runner: %s", runner)
        self._runners.remove(runner)

    def has_runners(self) -> bool:
        """Check if the manager has any registered runners.

        Returns:
            bool: True if the manager has registered runners, False otherwise.
        """
        return len(self._runners) > 0

    @abstractmethod
    def run_tests(self, test_inputs: ImmutableList[str]) -> TestResults:
        """Execute the provided test inputs using the registered runners.

        Args:
            test_inputs (ImmutableList[str]): The test inputs to be used.

        Returns:
            TestResults: A dictionary containing the results of the test
                executions. The keys are the test inputs and the values are
                lists of Execution objects.
        """


class GeneralTestManager(TestManager):
    """A concrete implementation of the TestManager class.

    This implementation simply runs the provided test inputs using the
    registered runners.

    Methods:
        register_runner: Registers a runner with the manager.
        unregister_runner: Unregisters a runner from the manager.
        run_tests: Executes the provided test inputs using the registered runners.
    """

    def run_tests(self, test_inputs: ImmutableList[str]) -> TestResults:  # noqa: D102
        if not self.has_runners():
            self.log.error("No runners available.")
            raise RuntimeError("No runners available.")

        self.log.debug("Running tests...")
        results: TestResults = {}
        for inp in test_inputs:
            results[inp] = []
            for runner in self._runners:
                # TODO: Should we handle runner exceptions here?
                exec_res: ExecutionResult = runner.run(inp, self.timeout)
                results[inp].append(Execution(runner, exec_res))
        return results
