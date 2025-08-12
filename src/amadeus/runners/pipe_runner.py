import shlex
import subprocess

from amadeus.runners.runner import Runner
from amadeus.typedefs import ExecutionResult, Outcome


class PipeRunner(Runner[str]):
    """Runner implementation that uses the input as a pipe to the target command.

    Attributes:
        id (int): The unique identifier of the runner.
        target (str): The executable/command to be invoked.

    Methods:
        run: Executes the system under test with the provided input.

    Example:
        >>> pipe_runner = PipeRunner("grep 'pattern'")
        >>> pipe_runner.run("input text")
        The above example will run the command `grep 'pattern'` with the input text piped to it.
    """

    def __init__(self, target: str) -> None:  # noqa: D107
        super().__init__(target)

    def run(self, inp: str = "", timeout: int = 5) -> ExecutionResult:
        try:
            process = subprocess.run(
                shlex.split(self.target),
                input=inp,
                text=True,
                timeout=timeout,
                check=True,
                capture_output=True,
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
            return ExecutionResult(Outcome.FAIL, inp, None, e)
        except OSError as e:
            return ExecutionResult(Outcome.UNKNOWN, inp, None, e)
