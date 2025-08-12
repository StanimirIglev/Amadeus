from typing import Callable
from amadeus.runners import FunctionRunner, Runner


def get_runner(target_func: Callable[[int, int], int]) -> Runner:
    """Create a runner for a replace function.

    Args:
        target_func (Callable[[int, int], int]): The replace implementation.

    Returns:
        Runner: The runner for the replace function.
    """
    return FunctionRunner(
        target=target_func,
        input_processor=lambda x: x.split(),
        output_processor=str,
    )
