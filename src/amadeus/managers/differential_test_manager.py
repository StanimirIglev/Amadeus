from amadeus.managers.test_manager import TestManager
from amadeus.typedefs import Execution, ExecutionResult, ImmutableList, TestResults


class DifferentialTestManager(TestManager):
    """Test manager for differential testing.

    This manager is used to execute differential tests. It uses multiple runners
    to execute the tests.

    Methods:
        register_runner: Registers a runner with the manager.
        unregister_runner: Unregisters a runner from the manager.
        run_tests: Executes the provided test inputs using the registered runners.
    """

    MIN_RUNNERS = 2
    NR_INPUTS = 1

    def run_tests(self, test_inputs: ImmutableList[str]) -> TestResults:  # noqa: D102
        if len(self._runners) < self.MIN_RUNNERS:
            raise ValueError(
                "At least two runners are required for differential testing.",
            )
        if len(test_inputs) != self.NR_INPUTS:
            raise ValueError(
                "Differential testing requires exactly one input.",
            )

        self.log.debug("Running tests...")
        results: TestResults = {}
        inp = test_inputs[0]
        results[inp] = []
        for runner in self._runners:
            exec_res: ExecutionResult = runner.run(inp, self.timeout)
            results[inp].append(Execution(runner, exec_res))
        return results
