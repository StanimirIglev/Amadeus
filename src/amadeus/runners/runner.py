from abc import ABC, abstractmethod
from typing import Generic, TypeVar

from amadeus.typedefs import ExecutionResult

T = TypeVar("T")


class Runner(ABC, Generic[T]):
    """Interface for a runner.

    A runner is responsible for executing the system under test with a given
    input.

    Attributes:
        id (int): The unique identifier of the runner.

    Methods:
        run: Executes the system under test with the provided input.
    """

    def __init__(self, target: T) -> None:
        """Initialize a runner.

        Args:
            target (T): The target to be invoked.
        """
        self.id = id(self)
        self.target = target

    def __repr__(self) -> str:
        """Return a string representation of the runner."""
        return f'{type(self).__name__}(target="{self.target}")'

    @abstractmethod
    def run(self, inp: str, timeout: int = 5) -> ExecutionResult:
        """Execute the system under test with the provided input.

        Args:
            inp (str): The input to be provided to the system under test.
            timeout (int, optional): The maximum number of seconds to wait for
                the system under test to complete execution. Defaults to 5.

        Returns:
            ExecutionResult: The result of the execution.
        """
