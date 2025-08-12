import shlex
import subprocess

from amadeus.runners.runner import Runner
from amadeus.typedefs import ExecutionResult, Outcome


class ProcessRunner(Runner[str]):
    """Runner implementation that uses the input as a command line argument.

    Attributes:
        id (int): The unique identifier of the runner.
        target (str): The executable/command to be invoked.

    Methods:
        run: Executes the system under test with the provided input.

    Example:
        >>> bc_runner = ProcessRunner("node")
        >>> bc_runner.run("path/to/file.js")

        The above example will run the command `node path/to/file.js`.
    """

    def __init__(self, target: str) -> None:  # noqa: D107
        super().__init__(target)

    def run(self, inp: str = "", timeout: int = 5) -> ExecutionResult:  # noqa: D102
        command = self.target + " " + inp

        try:
            process = subprocess.run(
                shlex.split(command),
                timeout=timeout,
                check=True,
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
            return ExecutionResult(
                Outcome.PASS,
                inp,
                process.stdout.rstrip(),
                process,
            )
        except subprocess.TimeoutExpired as e:
            return ExecutionResult(Outcome.TIMEOUT, inp, None, e)
        except subprocess.CalledProcessError as e:
            return ExecutionResult(Outcome.FAIL, inp, e.output, e)
        except OSError as e:
            return ExecutionResult(Outcome.UNKNOWN, inp, None, e)
