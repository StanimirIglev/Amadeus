import shlex
import subprocess

from amadeus.runners.runner import Runner
from amadeus.typedefs import ExecutionResult, Outcome


class EchoPipeRunner(Runner[str]):
    """Runner implementation that uses the echoes the input to the executable.

    Attributes:
        id (int): The unique identifier of the runner.
        target (str): The executable/command to be invoked.

    Methods:
        run: Executes the system under test with the provided input.

    Example:
        >>> bc_runner = EchoPipeRunner("bc")
        >>> bc_runner.run("2+2")

        The above example will run the command `echo "2+2" | bc`.
    """

    def __init__(self, target: str) -> None:  # noqa: D107
        super().__init__(target)

    def run(self, inp: str = "", timeout: int = 5) -> ExecutionResult:  # noqa: D102
        try:
            with subprocess.Popen(
                shlex.split(f'echo "{inp}"'),
                stdout=subprocess.PIPE,
            ) as echo_ps:
                process = subprocess.run(
                    shlex.split(self.target),
                    stdin=echo_ps.stdout,
                    text=True,
                    timeout=timeout,
                    check=True,
                    capture_output=True,
                )
                echo_ps.wait()  # Ensure the echo process has completed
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
