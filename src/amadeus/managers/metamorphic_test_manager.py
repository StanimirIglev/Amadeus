from amadeus.managers.test_manager import TestManager
from amadeus.typedefs import Execution, ExecutionResult, ImmutableList, TestResults


class MetamorphicTestManager(TestManager):
    """Test manager for metamorphic testing.

    This manager is used to execute metamorphic tests. It uses a single runner
    to execute the tests.

    Methods:
        register_runner: Registers a runner with the manager.
        unregister_runner: Unregisters a runner from the manager.
        run_tests: Executes the provided test inputs using the registered runners.
    """

    def run_tests(self, test_inputs: ImmutableList[str]) -> TestResults:  # noqa: D102
        if not len(self._runners) == 1:
            raise ValueError(
                "Metamorphic testing should have exactly one runner.",
            )

        self.log.debug("Running tests...")
        results: TestResults = {}
        runner = self._runners[0]
        for inp in test_inputs:
            exec_res: ExecutionResult = runner.run(inp, self.timeout)
            results[inp] = [Execution(runner, exec_res)]
        return results
