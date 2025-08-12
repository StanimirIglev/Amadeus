import shlex
import subprocess

from amadeus.runners.runner import Runner
from amadeus.typedefs import ExecutionResult, Outcome
from amadeus.utils import timeout as timeout_module


class InteractiveRunner(Runner[str]):
    """Runner implementation for interactive programs.

    Attributes:
        id (int): The unique identifier of the runner.
        target (str): The executable/command to be invoked.

    Methods:
        run: Executes the system under test with the provided input.

    Example:
        >>> bc_runner = InteractiveRunner("bc")
        >>> bc_runner.run("2+2")

        The above example will run the command `bc <<< "2+2"`.
    """

    def __init__(self, target: str) -> None:  # noqa: D107
        super().__init__(target)

    def run(self, inp: str = "", timeout: int = 5) -> ExecutionResult:  # noqa: D102
        try:
            with subprocess.Popen(
                shlex.split(self.target),
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                universal_newlines=True,
            ) as process:
                assert process.stdin is not None
                assert process.stdout is not None
                assert process.stderr is not None

                process.stdin.write(inp + "\n")
                process.stdin.flush()

                try:
                    with timeout_module.timeout(timeout, "Process timed out!"):
                        pout = process.stdout.readline().rstrip()

                        process.stdin.close()
                        process.wait()
                except TimeoutError as e:
                    process.kill()
                    return ExecutionResult(Outcome.TIMEOUT, inp, None, e)

                cprocess = subprocess.CompletedProcess(
                    process.args,
                    process.returncode,
                    pout,
                    process.stderr.readline().rstrip(),
                )

                return ExecutionResult(Outcome.PASS, inp, pout, cprocess)
        except subprocess.TimeoutExpired as e:
            return ExecutionResult(Outcome.TIMEOUT, inp, None, e)
        except TimeoutError as e:
            return ExecutionResult(Outcome.TIMEOUT, inp, None, e)
        except subprocess.CalledProcessError as e:
            return ExecutionResult(Outcome.FAIL, inp, None, e)
        except OSError as e:
            return ExecutionResult(Outcome.UNKNOWN, inp, None, e)
