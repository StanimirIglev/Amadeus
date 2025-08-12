from abc import ABC, abstractmethod
from collections import defaultdict
from pathlib import Path
from typing import Final

from amadeus.typedefs import EvaluationOutcome, EvaluationResult, ReturnCode


class ResultsObserver(ABC):
    """An observer for the evaluation results.

    The observer is notified of the evaluation results and processes them accordingly.


    Methods:
        update: Handle the notification of a new test result.
    """

    FAILURE_MESSAGES: Final[dict[ReturnCode, str]] = {
        ReturnCode.OUTCOME_ERROR: "Outcomes do not match!",
        ReturnCode.VALIDITY_ERROR: (
            "ValidityError: The outputs do not satisfy the specified constraints!"
        ),
        ReturnCode.DIFFERENTIAL_ERROR: (
            "DifferentialError: The outputs differ on syntactic/semantic level!"
        ),
        ReturnCode.METAMORPHIC_ERROR: (
            "MetamorphicError: The specified metamorphic relations do not hold!"
        ),
        ReturnCode.IO_ERROR: (
            "IOError: The IO pairs do not satisfy the specified constraints!"
        ),
    }

    def _formulate_evaluation_message(self, evaluation_result: EvaluationResult) -> str:
        """Return a message based on the evaluation results.

        Args:
            evaluation_result (EvaluationResult): The evaluation result.

        Returns:
            str: A message describing the evaluation result.
        """
        match evaluation_result.outcome:
            case EvaluationOutcome.PASS:
                return "All tests passed!"
            case EvaluationOutcome.FAIL:
                return self.FAILURE_MESSAGES.get(
                    evaluation_result.return_code,
                    "Unknown failure!",
                )
            case EvaluationOutcome.TIMEOUT:
                return "Timeout: Unable to evaluate the results in time!"
            case EvaluationOutcome.UNKNOWN:
                return "Unable to evaluate the results due to an unknown error!"
        return "Unknown evaluation outcome!"

    def _header(self, res: EvaluationResult) -> str:
        """Return a header string for the evaluation results.

        Args:
            res (EvaluationResult): The evaluation result.

        Returns:
            str: A header string.
        """
        return f"Outcome: {res.outcome.value} | Return Code: {res.return_code.value}"

    @abstractmethod
    def update(self, evaluation_result: EvaluationResult) -> None:
        """Handle the notification of a new test result.

        Args:
            evaluation_result (EvaluationResult): The evaluation result.
        """

    @abstractmethod
    def update_completed(self) -> None:
        """Handle any final actions after the test campaign is done."""


class ConsoleResultsObserver(ResultsObserver):
    """An observer that prints the evaluation results to the console.

    Methods:
        update: Handle the notification of a new test result.
    """

    def _print_evaluation_results(self, evaluation_results: EvaluationResult) -> None:
        """Print the evaluation results.

        Args:
            evaluation_results (EvaluationResult): The evaluation results.
        """
        separator = "=" * 80
        print(separator)
        print("Evaluation results:")
        print(self._header(evaluation_results))
        print("Message:", self._formulate_evaluation_message(evaluation_results))
        print("Runs:")
        for run in evaluation_results.runs:
            print(f"{4 * ' '}Runner: {run.runner.id}")
            print(f"{8 * ' '}Input: {run.result.input}")
            print(f"{8 * ' '}Original Output: {run.result.original_output}")
            print(f"{8 * ' '}Processed Output: {run.result.output}")
        print(separator)

    def update(self, evaluation_result: EvaluationResult) -> None:  # noqa: D102
        self._print_evaluation_results(evaluation_result)

    def update_completed(self) -> None:  # noqa: D102
        print("===== Test campaign complete =====")


class FileResultsObserver(ResultsObserver):
    """An observer that writes the evaluation results to a file.

    Attributes:
        output_dir (str): The output directory to write the results to.

    Methods:
        update: Handle the notification of a new test result.
    """

    def __init__(self, output_dir: Path) -> None:
        """Initialize the FileResultsObserver.

        Args:
            output_dir (Path): The output directory to write the results to.
        """
        self.output_dir = output_dir
        self._test_count = 0

    def _write_summary(
        self,
        evaluation_results: EvaluationResult,
        test_dir: Path,
    ) -> None:
        """Write the summary of evaluation results to a file.

        Args:
            evaluation_results (EvaluationResult): The evaluation results.
            test_dir (Path): The directory where the summary file will be saved.
        """
        summary_path = test_dir / "results.txt"
        with summary_path.open("w", encoding="utf-8") as f:
            f.write(self._header(evaluation_results) + "\n")
            f.write(
                f"Message: {self._formulate_evaluation_message(evaluation_results)}\n",
            )

    def _write_runs(self, evaluation_results: EvaluationResult, test_dir: Path) -> None:
        """Write details of each run to separate files.

        Args:
            evaluation_results (EvaluationResult): The evaluation results.
            test_dir (Path): The directory where the run files will be saved.
        """
        for i, run in enumerate(evaluation_results.runs):
            execution_dir = test_dir / f"execution_{i + 1}"
            execution_dir.mkdir(parents=True, exist_ok=True)

            self._write_file(run.result.input, execution_dir / "input.txt")
            self._write_file(
                run.result.original_output,
                execution_dir / "original_output.txt",
            )
            self._write_file(
                run.result.output,
                execution_dir / "processed_output.txt",
            )

    def _write_file(self, content: str | None, file_path: Path) -> None:
        """Write content to a file if content is not None.

        Args:
            content (Optional[str]): The content to write to the file.
            file_path (Path): The path to the file where content will be written.
        """
        if content is not None:
            with file_path.open("w", encoding="utf-8") as f:
                f.write(content)

    def _write_evaluation_results(self, evaluation_results: EvaluationResult) -> None:
        """Process the evaluation results.

        Args:
            evaluation_results (EvaluationResult): The evaluation results.
        """
        test_dir = Path(self.output_dir) / str(self._test_count)
        test_dir.mkdir(parents=True, exist_ok=True)

        self._write_summary(evaluation_results, test_dir)
        self._write_runs(evaluation_results, test_dir)

    def update(self, evaluation_result: EvaluationResult) -> None:  # noqa: D102
        self._test_count += 1
        self._write_evaluation_results(evaluation_result)

    def update_completed(self) -> None:  # noqa: D102
        print(f"Results written to {self.output_dir}.")


class AggregateResultsObserver(ResultsObserver):
    """An observer that aggregates evaluation results across multiple test runs.

    Attributes:
        total_tests (int): The total number of tests run.
        passed (int): The number of tests that passed.
        failed (int): The number of tests that failed.
        timeout (int): The number of tests that timed out.
        unknown (int): The number of tests with an unknown outcome.
        failure_details (dict[ReturnCode, int]):
            A dictionary holding counts of each failure type.

    Methods:
        update: Handle the notification of a new test result and update the summary.
        get_summary: Returns a summary of the aggregated results.
        get_failure_details: Returns details of the failures aggregated by return code.
        reset: Resets the summary and failure details to start a new aggregation.
        update_completed: Prints the summary of aggregated results upon completion.
    """

    def __init__(self) -> None:
        """Initialize the AggregateResultsObserver with initial values."""
        self.total_tests: int = 0
        self.passed: int = 0
        self.failed: int = 0
        self.timeout: int = 0
        self.unknown: int = 0
        self.failure_details: defaultdict[ReturnCode, int] = defaultdict(int)
        self.failed_test_ids: set[int] = set()

    def update(self, evaluation_result: EvaluationResult) -> None:
        """Handle the notification of a new test result and update the summary.

        Args:
            evaluation_result (EvaluationResult): The evaluation result.
        """
        self.total_tests += 1

        match evaluation_result.outcome:
            case EvaluationOutcome.PASS:
                self.passed += 1
            case EvaluationOutcome.FAIL:
                self.failed += 1
                self.failure_details[evaluation_result.return_code] += 1
                self.failed_test_ids.add(self.total_tests)
            case EvaluationOutcome.TIMEOUT:
                self.timeout += 1
            case EvaluationOutcome.UNKNOWN:
                self.unknown += 1

    def get_summary(self) -> dict[str, int]:
        """Return a summary of the aggregated results.

        Returns:
            dict[str, int]: A dictionary summarizing the aggregated test results.
        """
        return {
            "total_tests": self.total_tests,
            "passed": self.passed,
            "failed": self.failed,
            "timeout": self.timeout,
            "unknown": self.unknown,
        }

    def get_failure_details(self) -> defaultdict[ReturnCode, int]:
        """Return details of the failures aggregated by return code.

        Returns:
            defaultdict[ReturnCode, int]:
                A dictionary summarizing failure details by return code.
        """
        return self.failure_details

    def reset(self) -> None:
        """Reset the summary and failure details to start a new aggregation."""
        self.total_tests = 0
        self.passed = 0
        self.failed = 0
        self.timeout = 0
        self.unknown = 0
        self.failure_details = defaultdict(int)

    def update_completed(self) -> None:
        """Print the summary of aggregated results after all tests are done."""
        print("Test campaign completed. Aggregated Results Summary:")
        print(f"Total Tests: {self.total_tests}")
        print(f"Passed: {self.passed}")
        print(f"Failed: {self.failed}")
        print(f"Timeouts: {self.timeout}")
        print(f"Unknown: {self.unknown}")
        if self.failed > 0:
            print("Failure Details:")
            for return_code, count in self.failure_details.items():
                print(f"  {return_code.name}: {count}")
        if self.failed_test_ids:
            print(f"Failed Test IDs: {', '.join(map(str, self.failed_test_ids))}")
