from typing import Callable
from amadeus.runners import FunctionRunner, Runner


def get_runner(target_func: Callable[[int, int], int]) -> Runner:
    """Create a runner for a GCD function.

    Args:
        target_func (Callable[[int, int], int]): The GCD implementation.

    Returns:
        Runner: The runner for the GCD function.
    """
    return FunctionRunner(
        target=target_func,
        input_processor=lambda x: map(int, x.split()),
        output_processor=str,
    )
